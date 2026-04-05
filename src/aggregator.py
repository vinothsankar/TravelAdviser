"""
Aggregator: orchestrates all enabled providers, merges, deduplicates,
sorts, and tags travel options.
"""
from __future__ import annotations

import asyncio
import logging
from typing import List, Type

from src.config import AppConfig
from src.models import TravelOption
from src.providers.base import BaseProvider
from src.providers.redbus import RedbusProvider
from src.providers.setc import SetcProvider
from src.providers.irctc import IrctcProvider

logger = logging.getLogger(__name__)

# Registry: provider name → class
_PROVIDER_REGISTRY: dict[str, Type[BaseProvider]] = {
    "redbus": RedbusProvider,
    "setc": SetcProvider,
    "irctc": IrctcProvider,
}


def _dedup_key(opt: TravelOption) -> str:
    """Fingerprint for deduplication across providers."""
    return f"{opt.operator.lower()}|{opt.departure_time}|{opt.arrival_time}"


async def aggregate(
    source: str, destination: str, date: str, config: AppConfig
) -> List[TravelOption]:
    """
    Fetch from all enabled providers concurrently, merge, deduplicate,
    sort by departure time, and tag cheapest + fastest options.
    """
    # Build provider instances for enabled providers
    providers: List[BaseProvider] = []
    for pc in config.enabled_providers:
        cls = _PROVIDER_REGISTRY.get(pc.name)
        if cls:
            providers.append(cls())
        else:
            logger.warning("Unknown provider in config: %s", pc.name)

    if not providers:
        return []

    # Fetch concurrently
    tasks = [p.fetch(source, destination, date) for p in providers]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    merged: List[TravelOption] = []
    seen: set[str] = set()

    for provider, result in zip(providers, results):
        if isinstance(result, Exception):
            logger.error("Provider %s failed: %s", provider.name, result)
            continue
        for opt in result:
            key = _dedup_key(opt)
            if key not in seen:
                seen.add(key)
                merged.append(opt)
            else:
                logger.debug("Duplicate dropped from %s: %s", provider.name, key)

    if not merged:
        return []

    # Sort by departure time (treat as minutes since midnight)
    def _sort_key(o: TravelOption) -> int:
        if o.departure_time == "N/A":
            return 9999
        h, m = map(int, o.departure_time.split(":"))
        return h * 60 + m

    merged.sort(key=_sort_key)

    # Tag cheapest
    min_price = min(o.price for o in merged)
    for o in merged:
        if o.price == min_price:
            o.is_cheapest = True
            break  # tag only the first (earliest) cheapest

    # Tag fastest
    min_duration = min(o.duration_minutes for o in merged if o.duration_minutes > 0)
    for o in merged:
        if o.duration_minutes == min_duration:
            o.is_fastest = True
            break  # tag only the first fastest

    return merged

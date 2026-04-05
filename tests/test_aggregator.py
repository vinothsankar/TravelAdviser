"""Tests for the aggregator."""
import asyncio
import pytest
from unittest.mock import AsyncMock, patch

from src.aggregator import aggregate
from src.config import AppConfig, ProviderConfig
from src.models import TravelOption


def _make_config(providers=("redbus", "setc", "irctc")):
    return AppConfig(
        telegram_token="TEST",
        providers=[
            ProviderConfig(name=p, enabled=True, transport_type="bus")
            for p in providers
        ],
        transport_types=["bus", "train"],
        currency="INR",
        max_message_length=4000,
    )


def _opt(provider, operator, dep, arr, price):
    from src.utils import compute_duration
    return TravelOption(
        provider=provider,
        operator=operator,
        departure_time=dep,
        arrival_time=arr,
        duration_minutes=compute_duration(dep, arr),
        price=price,
        transport_type="bus",
        vehicle_type="AC Sleeper",
        boarding_point="Stop A",
        drop_point="Stop B",
    )


@pytest.mark.asyncio
async def test_results_sorted_by_departure():
    config = _make_config(["redbus"])
    options = await aggregate("Chennai", "Bangalore", "2026-04-10", config)
    times = [o.departure_time for o in options]
    assert times == sorted(times)


@pytest.mark.asyncio
async def test_cheapest_tagged():
    config = _make_config(["redbus", "setc", "irctc"])
    options = await aggregate("Chennai", "Bangalore", "2026-04-10", config)
    cheapest = [o for o in options if o.is_cheapest]
    assert len(cheapest) == 1
    assert cheapest[0].price == min(o.price for o in options)


@pytest.mark.asyncio
async def test_fastest_tagged():
    config = _make_config(["redbus", "setc", "irctc"])
    options = await aggregate("Chennai", "Bangalore", "2026-04-10", config)
    fastest = [o for o in options if o.is_fastest]
    assert len(fastest) == 1
    assert fastest[0].duration_minutes == min(
        o.duration_minutes for o in options if o.duration_minutes > 0
    )


@pytest.mark.asyncio
async def test_deduplication():
    """Same operator+time from two providers → only one result."""
    opt_a = _opt("redbus", "SharedBus co", "22:00", "06:00", 800)
    opt_b = _opt("setc", "SharedBus co", "22:00", "06:00", 800)

    config = _make_config([])  # empty providers, we'll patch directly

    from src import aggregator as agg_module
    with patch.object(
        agg_module, "_PROVIDER_REGISTRY",
        {}
    ):
        # Manually call dedup logic
        from src.aggregator import _dedup_key
        assert _dedup_key(opt_a) == _dedup_key(opt_b)


@pytest.mark.asyncio
async def test_disabled_provider_skipped():
    config = AppConfig(
        telegram_token="TEST",
        providers=[
            ProviderConfig(name="redbus", enabled=False, transport_type="bus"),
            ProviderConfig(name="irctc", enabled=True, transport_type="train"),
        ],
        transport_types=["bus", "train"],
        currency="INR",
        max_message_length=4000,
    )
    options = await aggregate("Chennai", "Bangalore", "2026-04-10", config)
    providers_used = {o.provider for o in options}
    assert "redbus" not in providers_used
    assert "irctc" in providers_used

"""
SETC (State Express Transport Corporation) mock provider.

In production: replace `_mock_data()` with the actual SETC/TNSTC API or scraper.
"""
from __future__ import annotations

import asyncio
from typing import List

from src.models import TravelOption
from src.providers.base import BaseProvider
from src.utils import compute_duration


class SetcProvider(BaseProvider):
    name = "setc"

    async def fetch(
        self, source: str, destination: str, date: str
    ) -> List[TravelOption]:
        await asyncio.sleep(0)
        raw = self._mock_data(source, destination, date)
        return [self._to_option(r) for r in raw]

    def _mock_data(self, source: str, destination: str, date: str) -> list:
        return [
            {
                "operator": "TNSTC Express",
                "departure_time": "21:00",
                "arrival_time": "06:00",
                "price": 520,
                "boarding_point": "Koyambedu",
                "drop_point": "Majestic",
                "bus_type": "Non-AC",
            },
            {
                "operator": "SETC Super Deluxe",
                "departure_time": "20:00",
                "arrival_time": "05:30",
                "price": 650,
                "boarding_point": "CMBT",
                "drop_point": "Bengaluru KSRTC",
                "bus_type": "AC Semi-Sleeper",
            },
        ]

    def _to_option(self, r: dict) -> TravelOption:
        dep = r["departure_time"]
        arr = r["arrival_time"]
        return TravelOption(
            provider=self.name,
            operator=r["operator"],
            departure_time=dep,
            arrival_time=arr,
            duration_minutes=compute_duration(dep, arr),
            price=r["price"],
            transport_type="bus",
            vehicle_type=r.get("bus_type", "N/A"),
            boarding_point=r.get("boarding_point", "N/A"),
            drop_point=r.get("drop_point", "N/A"),
        )

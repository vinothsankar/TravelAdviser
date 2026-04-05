"""
RedBus mock provider.

In production: replace `_mock_data()` with an actual RedBus API call.
The provider contract (BaseProvider.fetch) stays identical.
"""
from __future__ import annotations

import asyncio
from typing import List

from src.models import TravelOption
from src.providers.base import BaseProvider
from src.utils import compute_duration


class RedbusProvider(BaseProvider):
    name = "redbus"

    async def fetch(
        self, source: str, destination: str, date: str
    ) -> List[TravelOption]:
        # Simulate network latency
        await asyncio.sleep(0)
        raw = self._mock_data(source, destination, date)
        return [self._to_option(r) for r in raw]

    def _mock_data(self, source: str, destination: str, date: str) -> list:
        """Realistic mock data. Swap this for a real HTTP call."""
        return [
            {
                "operator": "SRS Travels",
                "departure_time": "22:30",
                "arrival_time": "05:30",
                "price": 850,
                "boarding_point": "Koyambedu Omni Bus Stand",
                "drop_point": "Majestic",
                "bus_type": "AC Sleeper",
            },
            {
                "operator": "VRL Travels",
                "departure_time": "21:00",
                "arrival_time": "04:45",
                "price": 950,
                "boarding_point": "Koyambedu",
                "drop_point": "Shivajinagar",
                "bus_type": "AC Seater",
            },
            {
                "operator": "Orange Travels",
                "departure_time": "23:45",
                "arrival_time": "07:00",
                "price": 720,
                "boarding_point": "Chennai Central",
                "drop_point": "Majestic",
                "bus_type": "Non-AC Sleeper",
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

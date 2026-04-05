"""
IRCTC (Indian Railways) mock provider.

In production: replace `_mock_data()` with the IRCTC API / RailYatri API call.
"""
from __future__ import annotations

import asyncio
from typing import List

from src.models import TravelOption
from src.providers.base import BaseProvider
from src.utils import compute_duration


class IrctcProvider(BaseProvider):
    name = "irctc"

    async def fetch(
        self, source: str, destination: str, date: str
    ) -> List[TravelOption]:
        await asyncio.sleep(0)
        raw = self._mock_data(source, destination, date)
        return [self._to_option(r) for r in raw]

    def _mock_data(self, source: str, destination: str, date: str) -> list:
        return [
            {
                "operator": "Shatabdi Express (12007)",
                "departure_time": "06:00",
                "arrival_time": "11:00",
                "price": 1100,
                "boarding_point": "Chennai Central",
                "drop_point": "KSR Bengaluru",
                "train_class": "AC Chair Car",
            },
            {
                "operator": "Brindavan Express (12639)",
                "departure_time": "07:50",
                "arrival_time": "13:35",
                "price": 290,
                "boarding_point": "Chennai Central",
                "drop_point": "KSR Bengaluru",
                "train_class": "Second Sitting",
            },
            {
                "operator": "Lalbagh Express (12163)",
                "departure_time": "15:25",
                "arrival_time": "21:30",
                "price": 350,
                "boarding_point": "MGR Chennai Central",
                "drop_point": "KSR Bengaluru",
                "train_class": "Sleeper",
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
            transport_type="train",
            vehicle_type=r.get("train_class", "N/A"),
            boarding_point=r.get("boarding_point", "N/A"),
            drop_point=r.get("drop_point", "N/A"),
        )

"""
Pydantic models for travel options.
"""
from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, field_validator


class TravelOption(BaseModel):
    provider: str
    operator: str
    departure_time: str        # HH:MM (24h)
    arrival_time: str          # HH:MM (24h)
    duration_minutes: int      # computed
    price: float               # INR
    transport_type: str        # "bus" or "train"
    vehicle_type: str          # e.g. "AC Sleeper", "Express", "N/A"
    boarding_point: str
    drop_point: str

    # Tags set by aggregator
    is_cheapest: bool = False
    is_fastest: bool = False

    @field_validator("departure_time", "arrival_time", mode="before")
    @classmethod
    def validate_time_format(cls, v: str) -> str:
        """Ensure HH:MM format."""
        if v == "N/A":
            return v
        parts = v.split(":")
        if len(parts) != 2:
            raise ValueError(f"Time must be HH:MM, got: {v}")
        h, m = int(parts[0]), int(parts[1])
        return f"{h:02d}:{m:02d}"

    @property
    def duration_display(self) -> str:
        h, m = divmod(self.duration_minutes, 60)
        return f"{h}h {m:02d}m"

    @property
    def price_display(self) -> str:
        return f"₹{int(self.price)}"

    @property
    def tags(self) -> str:
        parts = []
        if self.is_fastest:
            parts.append("⚡ Fastest")
        if self.is_cheapest:
            parts.append("⭐ Cheapest")
        return " ".join(parts)

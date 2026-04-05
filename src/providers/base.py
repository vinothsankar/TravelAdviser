"""
Abstract base provider.
All providers must implement the fetch() coroutine.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from src.models import TravelOption


class BaseProvider(ABC):
    """Abstract base class for travel data providers."""

    name: str = "base"

    @abstractmethod
    async def fetch(
        self, source: str, destination: str, date: str
    ) -> List[TravelOption]:
        """
        Fetch travel options from this provider.

        Args:
            source: Origin city name (title-cased)
            destination: Destination city name (title-cased)
            date: ISO date string YYYY-MM-DD

        Returns:
            List of TravelOption objects (may be empty)
        """
        ...

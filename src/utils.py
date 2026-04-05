"""
Utility helpers shared across the project.
"""
from __future__ import annotations


def compute_duration(departure: str, arrival: str) -> int:
    """
    Compute travel duration in minutes from HH:MM departure/arrival strings.
    Handles overnight trips (arrival < departure → add 24h).

    Returns 0 if either value is "N/A".
    """
    if departure == "N/A" or arrival == "N/A":
        return 0

    dep_h, dep_m = map(int, departure.split(":"))
    arr_h, arr_m = map(int, arrival.split(":"))

    dep_total = dep_h * 60 + dep_m
    arr_total = arr_h * 60 + arr_m

    duration = arr_total - dep_total
    if duration <= 0:
        duration += 24 * 60  # overnight trip

    return duration

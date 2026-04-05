"""Tests for the formatter."""
import pytest
from src.formatter import format_results
from src.models import TravelOption
from src.utils import compute_duration


def _opt(provider, operator, dep, arr, price, cheapest=False, fastest=False):
    o = TravelOption(
        provider=provider,
        operator=operator,
        departure_time=dep,
        arrival_time=arr,
        duration_minutes=compute_duration(dep, arr),
        price=price,
        transport_type="bus",
        vehicle_type="AC Sleeper",
        boarding_point="Koyambedu",
        drop_point="Majestic",
    )
    o.is_cheapest = cheapest
    o.is_fastest = fastest
    return o


def test_empty_returns_no_results_message():
    result = format_results([], "Chennai", "Bangalore", "2026-04-10")
    assert "No travel options available" in result


def test_header_present():
    opts = [_opt("redbus", "SRS Travels", "22:30", "05:30", 850)]
    result = format_results(opts, "Chennai", "Bangalore", "2026-04-10")
    assert "Chennai" in result
    assert "Bangalore" in result
    assert "2026-04-10" in result


def test_cheapest_tag_included():
    opts = [_opt("setc", "TNSTC", "21:00", "06:00", 520, cheapest=True)]
    result = format_results(opts, "Chennai", "Bangalore", "2026-04-10")
    assert "⭐" in result


def test_fastest_tag_included():
    opts = [_opt("irctc", "Shatabdi", "06:00", "11:00", 1100, fastest=True)]
    result = format_results(opts, "Chennai", "Bangalore", "2026-04-10")
    assert "⚡" in result


def test_output_within_max_length():
    # Generate many options to stress-test truncation
    opts = [
        _opt("redbus", f"Operator {i}", "22:00", "05:00", 500 + i)
        for i in range(50)
    ]
    result = format_results(opts, "Chennai", "Bangalore", "2026-04-10", max_length=4000)
    assert len(result) <= 4000

"""
Formatter: renders a list of TravelOption objects into a
Telegram-friendly Markdown table (≤ max_message_length chars).
"""
from __future__ import annotations

from typing import List

from src.models import TravelOption

# Column widths for the fixed-width table
_COL = {
    "provider":  8,
    "operator":  18,
    "dep":       5,
    "arr":       5,
    "dur":       7,
    "price":     6,
    "type":      14,
    "boarding":  16,
}


def _trunc(s: str, n: int) -> str:
    """Truncate and pad a string to exactly n characters."""
    s = str(s)
    return s[:n].ljust(n) if len(s) <= n else s[: n - 1] + "…"


def format_results(
    options: List[TravelOption],
    source: str,
    destination: str,
    date: str,
    max_length: int = 4000,
) -> str:
    """
    Build a Telegram message with a Markdown code-block table.

    Uses a fixed-width code block so columns align in any font.
    Falls back to truncating rows if the message would exceed max_length.
    """
    if not options:
        return "❌ No travel options available."

    header = (
        f"🚌🚆 *Travel Options: {source} → {destination} on {date}*\n\n"
    )

    # Table header
    sep = (
        "─" * _COL["provider"] + "┼"
        + "─" * _COL["operator"] + "┼"
        + "─" * _COL["dep"] + "┼"
        + "─" * _COL["arr"] + "┼"
        + "─" * _COL["dur"] + "┼"
        + "─" * _COL["price"] + "┼"
        + "─" * _COL["type"] + "┼"
        + "─" * _COL["boarding"]
    )

    col_header = (
        _trunc("Provider", _COL["provider"]) + "│"
        + _trunc("Operator", _COL["operator"]) + "│"
        + _trunc("Dep", _COL["dep"]) + "│"
        + _trunc("Arr", _COL["arr"]) + "│"
        + _trunc("Dur", _COL["dur"]) + "│"
        + _trunc("Price", _COL["price"]) + "│"
        + _trunc("Type", _COL["type"]) + "│"
        + _trunc("Boarding", _COL["boarding"])
    )

    rows = [col_header, sep]

    for opt in options:
        row = (
            _trunc(opt.provider, _COL["provider"]) + "│"
            + _trunc(opt.operator, _COL["operator"]) + "│"
            + _trunc(opt.departure_time, _COL["dep"]) + "│"
            + _trunc(opt.arrival_time, _COL["arr"]) + "│"
            + _trunc(opt.duration_display, _COL["dur"]) + "│"
            + _trunc(opt.price_display, _COL["price"]) + "│"
            + _trunc(opt.vehicle_type, _COL["type"]) + "│"
            + _trunc(opt.boarding_point, _COL["boarding"])
        )
        # Append tag if any
        tag = opt.tags
        if tag:
            row += f"  {tag}"
        rows.append(row)

    table = "```\n" + "\n".join(rows) + "\n```"

    # Legend
    legend = "\n⭐ Cheapest  ⚡ Fastest"

    full = header + table + legend

    # Graceful truncation
    if len(full) > max_length:
        # Drop rows from the end until it fits
        while rows and len(full) > max_length:
            rows.pop()
            table = "```\n" + "\n".join(rows) + "\n```"
            full = header + table + legend + "\n_(results truncated)_"

    return full

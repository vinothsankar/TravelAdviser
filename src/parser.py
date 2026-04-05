"""
Parser for user travel queries.
Supports formats like:
  - "Chennai to Bangalore 2026-04-10"
  - "Chennai -> Bangalore on 2026-04-10"
  - "Chennai bangalore 2026-04-10"
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime


class ParseError(ValueError):
    """Raised when a travel query cannot be parsed."""


@dataclass
class TravelQuery:
    source: str
    destination: str
    date: str  # ISO format: YYYY-MM-DD


# Date pattern: YYYY-MM-DD
_DATE_RE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")

# Separators between source and destination
_SEP_RE = re.compile(
    r"\bto\b|\->|->|→",
    re.IGNORECASE,
)


def parse_query(text: str) -> TravelQuery:
    """
    Parse a free-text travel query into a TravelQuery object.

    Examples:
        "Chennai to Bangalore 2026-04-10"
        "Chennai -> Bangalore 2026-04-10"
        "Chennai → Bangalore on 2026-04-10"
    """
    text = text.strip()

    # Extract date
    date_match = _DATE_RE.search(text)
    if not date_match:
        raise ParseError(
            "Date not found. Please use format YYYY-MM-DD, e.g. `Chennai to Bangalore 2026-04-10`"
        )
    date_str = date_match.group(1)

    # Validate date
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        raise ParseError(f"Invalid date: {date_str}. Use YYYY-MM-DD format.")

    # Remove date from text for location parsing
    location_text = _DATE_RE.sub("", text).strip()
    # Remove filler words
    location_text = re.sub(r"\bon\b", " ", location_text, flags=re.IGNORECASE)

    # Split on separator
    parts = _SEP_RE.split(location_text, maxsplit=1)
    if len(parts) == 2:
        source = parts[0].strip().title()
        destination = parts[1].strip().title()
    else:
        # Fall back: split on whitespace and take first two tokens as city names
        words = location_text.split()
        if len(words) >= 2:
            source = words[0].title()
            destination = words[1].title()
        else:
            raise ParseError(
                "Could not find source and destination. "
                "Try: `Chennai to Bangalore 2026-04-10`"
            )

    if not source or not destination:
        raise ParseError("Source or destination is empty.")

    if source.lower() == destination.lower():
        raise ParseError("Source and destination cannot be the same.")

    return TravelQuery(source=source, destination=destination, date=date_str)

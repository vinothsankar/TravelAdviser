"""Tests for the query parser."""
import pytest
from src.parser import parse_query, ParseError


def test_standard_format():
    q = parse_query("Chennai to Bangalore 2026-04-10")
    assert q.source == "Chennai"
    assert q.destination == "Bangalore"
    assert q.date == "2026-04-10"


def test_arrow_format():
    q = parse_query("Mumbai -> Pune 2026-05-01")
    assert q.source == "Mumbai"
    assert q.destination == "Pune"
    assert q.date == "2026-05-01"


def test_unicode_arrow():
    q = parse_query("Delhi → Agra 2026-06-15")
    assert q.source == "Delhi"
    assert q.destination == "Agra"
    assert q.date == "2026-06-15"


def test_with_on_keyword():
    q = parse_query("Chennai to Bangalore on 2026-04-10")
    assert q.source == "Chennai"
    assert q.destination == "Bangalore"


def test_missing_date_raises():
    with pytest.raises(ParseError, match="Date not found"):
        parse_query("Chennai to Bangalore")


def test_same_source_dest_raises():
    with pytest.raises(ParseError, match="same"):
        parse_query("Chennai to Chennai 2026-04-10")


def test_invalid_date_raises():
    with pytest.raises(ParseError):
        parse_query("Chennai to Bangalore 2026-13-99")

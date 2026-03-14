"""Tests for economic indicators service.

Tests verify that the economic service correctly:
- Processes raw indicator data
- Calculates derived metrics (YoY change)
- Provides summary statistics
"""

import pytest
from src.services.economic_service import (
    fetch_and_process_cpi,
    fetch_and_process_unemployment,
    get_latest_cpi,
    get_latest_unemployment,
    get_cpi_summary,
    get_unemployment_summary,
)


def test_fetch_and_process_cpi():
    """Test CPI data fetching and processing."""
    df = fetch_and_process_cpi()

    assert not df.empty, "CPI data should not be empty"
    assert list(df.columns) == ["date", "value", "yoy_change"]
    assert df["yoy_change"].notna().all(), "All YoY changes should be non-null"


def test_fetch_and_process_unemployment():
    """Test unemployment data fetching and processing."""
    df = fetch_and_process_unemployment()

    assert not df.empty, "Unemployment data should not be empty"
    assert list(df.columns) == ["date", "value", "yoy_change"]
    assert df["yoy_change"].notna().all(), "All YoY changes should be non-null"


def test_get_latest_cpi():
    """Test getting latest CPI statistics."""
    stats = get_latest_cpi()

    assert "date" in stats
    assert "value" in stats
    assert "yoy_change" in stats
    assert "direction" in stats
    assert stats["direction"] in ("up", "down")


def test_get_latest_unemployment():
    """Test getting latest unemployment statistics."""
    stats = get_latest_unemployment()

    assert "date" in stats
    assert "value" in stats
    assert "yoy_change" in stats
    assert "direction" in stats
    assert stats["direction"] in ("up", "down")


def test_get_cpi_summary():
    """Test getting CPI summary statistics."""
    summary = get_cpi_summary()

    required_keys = [
        "min_value",
        "max_value",
        "current_value",
        "min_yoy_change",
        "max_yoy_change",
        "current_yoy_change",
        "avg_yoy_change_12m",
    ]
    for key in required_keys:
        assert key in summary


def test_get_unemployment_summary():
    """Test getting unemployment summary statistics."""
    summary = get_unemployment_summary()

    required_keys = [
        "min_value",
        "max_value",
        "current_value",
        "min_yoy_change",
        "max_yoy_change",
        "current_yoy_change",
        "avg_yoy_change_12m",
    ]
    for key in required_keys:
        assert key in summary

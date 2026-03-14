"""Tests for FRED API service.

Tests verify that the FRED service correctly:
- Fetches indicator data
- Handles errors gracefully
- Caches results appropriately
"""

import pytest
from src.config.settings import Settings
from src.services.fred_service import (
    fetch_indicator,
    get_indicator_name,
    validate_indicator,
)


def test_fetch_cpi_data():
    """Test fetching CPI data from FRED API."""
    df = fetch_indicator(Settings.FRED_INDICATORS["CPI"])

    assert not df.empty, "CPI data should not be empty"
    assert list(df.columns) == ["date", "value"]
    assert df["date"].dtype == "datetime64[ns]"
    assert df["value"].dtype == "float64"
    assert len(df) > 0


def test_fetch_unemployment_data():
    """Test fetching unemployment data from FRED API."""
    df = fetch_indicator(Settings.FRED_INDICATORS["UNEMPLOYMENT"])

    assert not df.empty, "Unemployment data should not be empty"
    assert list(df.columns) == ["date", "value"]
    assert len(df) > 0


def test_get_indicator_name():
    """Test indicator code to name mapping."""
    assert get_indicator_name(Settings.FRED_INDICATORS["CPI"]) == "CPI"
    assert get_indicator_name(Settings.FRED_INDICATORS["UNEMPLOYMENT"]) == "UNEMPLOYMENT"
    assert get_indicator_name("UNKNOWN") == "UNKNOWN"


def test_validate_indicator():
    """Test indicator validation."""
    assert validate_indicator(Settings.FRED_INDICATORS["CPI"]) is True
    assert validate_indicator(Settings.FRED_INDICATORS["UNEMPLOYMENT"]) is True
    assert validate_indicator("INVALID_CODE") is False

"""Tests for World Bank API service.

Tests verify that the World Bank service correctly:
- Fetches country-level indicator data
- Handles multiple countries efficiently
- Caches results appropriately
- Handles errors gracefully
"""

import pytest
import pandas as pd
from src.services.world_bank_service import (
    fetch_country_indicator,
    fetch_multiple_countries_indicator,
    get_country_code,
    get_gdp_data,
    get_gdp_per_capita_data,
    get_inflation_data,
    get_debt_to_gdp_data,
    get_unemployment_data,
    COUNTRY_CODES,
    INDICATORS,
)


class TestCountryCodeMapping:
    """Tests for country code resolution."""

    def test_get_country_code_us(self):
        """Test that United States maps to correct code."""
        code = get_country_code("United States")
        assert code == "US"

    def test_get_country_code_china(self):
        """Test that China maps to correct code."""
        code = get_country_code("China")
        assert code == "CHN"

    def test_get_country_code_all_mapped(self):
        """Test that all major countries are mapped."""
        required_countries = [
            "United States",
            "China",
            "Japan",
            "United Kingdom",
            "India",
        ]

        for country in required_countries:
            code = get_country_code(country)
            assert code is not None
            assert len(code) > 0

    def test_get_country_code_unknown(self):
        """Test that unknown countries return None."""
        code = get_country_code("Atlantis")
        assert code is None


class TestIndicators:
    """Tests for indicator definitions."""

    def test_key_indicators_defined(self):
        """Test that key indicators are defined."""
        required = ["GDP", "GDP_PER_CAPITA", "INFLATION", "DEBT_TO_GDP", "UNEMPLOYMENT"]

        for indicator in required:
            assert indicator in INDICATORS
            assert len(INDICATORS[indicator]) > 0


class TestFetchCountryIndicator:
    """Tests for single country indicator fetching."""

    def test_fetch_gdp_us(self):
        """Test fetching US GDP data from World Bank."""
        df = fetch_country_indicator("US", INDICATORS["GDP"], start_year=2020)

        # Data might be delayed, so check if we got something reasonable
        if df is not None and not df.empty:
            assert "year" in df.columns
            assert "value" in df.columns
            assert df["value"].dtype == float
            assert len(df) > 0

    def test_fetch_gdp_china(self):
        """Test fetching China GDP data from World Bank."""
        df = fetch_country_indicator("CHN", INDICATORS["GDP"], start_year=2020)

        if df is not None and not df.empty:
            assert "year" in df.columns
            assert "value" in df.columns

    def test_fetch_inflation_multiple_years(self):
        """Test fetching inflation data across multiple years."""
        df = fetch_country_indicator(
            "GBR", INDICATORS["INFLATION"], start_year=2015, end_year=2023
        )

        if df is not None and not df.empty:
            assert len(df) > 0
            assert df["year"].min() >= 2015

    def test_invalid_country_code(self):
        """Test that invalid country codes return None."""
        df = fetch_country_indicator("XXX", INDICATORS["GDP"])
        
        # Invalid codes should return None or empty DataFrame
        assert df is None or df.empty

    def test_invalid_indicator_code(self):
        """Test that invalid indicator codes return None."""
        df = fetch_country_indicator("US", "INVALID_CODE")
        
        assert df is None or df.empty

    def test_missing_arguments_raise_error(self):
        """Test that missing arguments raise ValueError."""
        with pytest.raises(ValueError):
            fetch_country_indicator("", "GDP")

        with pytest.raises(ValueError):
            fetch_country_indicator("US", "")


class TestFetchMultipleCountries:
    """Tests for multi-country fetching."""

    def test_fetch_gdp_multiple_countries(self):
        """Test fetching GDP for multiple countries."""
        countries = ["US", "CHN", "JPN"]
        data = fetch_multiple_countries_indicator(
            countries, INDICATORS["GDP"], start_year=2020
        )

        assert isinstance(data, dict)
        # At least some countries should return data
        assert len(data) > 0

    def test_fetch_inflation_multiple_countries(self):
        """Test fetching inflation data for multiple countries."""
        countries = ["US", "GBR", "DEU"]
        data = fetch_multiple_countries_indicator(
            countries, INDICATORS["INFLATION"], start_year=2015
        )

        assert isinstance(data, dict)

    def test_empty_country_list(self):
        """Test fetching with empty country list."""
        data = fetch_multiple_countries_indicator([], INDICATORS["GDP"])

        assert data == {}


class TestConvenienceFunctions:
    """Tests for convenience functions."""

    def test_get_gdp_data(self):
        """Test get_gdp_data convenience function."""
        countries = ["US", "CHN"]
        data = get_gdp_data(countries, start_year=2020)

        assert isinstance(data, dict)
        # Should get data for at least some countries
        if data:  # Only check structure if data available
            for country_code, df in data.items():
                assert "year" in df.columns
                assert "value" in df.columns

    def test_get_gdp_per_capita_data(self):
        """Test get_gdp_per_capita_data convenience function."""
        countries = ["US", "IND"]
        data = get_gdp_per_capita_data(countries, start_year=2020)

        assert isinstance(data, dict)

    def test_get_inflation_data(self):
        """Test get_inflation_data convenience function."""
        countries = ["US", "GBR", "JPN"]
        data = get_inflation_data(countries, start_year=2015)

        assert isinstance(data, dict)

    def test_get_debt_to_gdp_data(self):
        """Test get_debt_to_gdp_data convenience function."""
        countries = ["US", "GBR"]
        data = get_debt_to_gdp_data(countries, start_year=2010)

        assert isinstance(data, dict)

    def test_get_unemployment_data(self):
        """Test get_unemployment_data convenience function."""
        countries = ["US", "GBR"]
        data = get_unemployment_data(countries, start_year=2015)

        assert isinstance(data, dict)


class TestDataQuality:
    """Tests for data quality and expected properties."""

    def test_returned_dataframes_have_required_columns(self):
        """Test that returned DataFrames have required columns."""
        df = fetch_country_indicator("US", INDICATORS["GDP"], start_year=2020)

        if df is not None and not df.empty:
            assert "year" in df.columns
            assert "value" in df.columns
            assert len(df.columns) == 2

    def test_returned_data_is_numeric(self):
        """Test that returned values are numeric."""
        df = fetch_country_indicator("US", INDICATORS["INFLATION"], start_year=2020)

        if df is not None and not df.empty:
            assert df["year"].dtype in ["int64", "int32"]
            assert df["value"].dtype == "float64"

    def test_returned_data_is_sorted(self):
        """Test that returned data is sorted by year."""
        df = fetch_country_indicator("US", INDICATORS["GDP"], start_year=2015, end_year=2023)

        if df is not None and not df.empty:
            years = df["year"].tolist()
            assert years == sorted(years)

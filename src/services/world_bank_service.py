"""World Bank API service for fetching country-level economic data.

This service handles all communication with the World Bank API for:
- GDP data (nominal and per capita)
- Inflation rates
- Debt levels
- Population

Responsibilities:
- Authenticate with World Bank API (no API key required)
- Fetch time series data by country and indicator
- Handle API errors gracefully
- Provide caching layer
"""

from datetime import datetime, timedelta
from typing import Optional
import pandas as pd
import requests
import streamlit as st

# World Bank API endpoint
WORLD_BANK_BASE_URL = "https://api.worldbank.org/v2"

# Country codes mapping
COUNTRY_CODES = {
    "United States": "US",
    "China": "CHN",
    "Japan": "JPN",
    "Germany": "DEU",
    "United Kingdom": "GBR",
    "India": "IND",
    "France": "FRA",
    "Italy": "ITA",
    "Canada": "CAN",
    "South Korea": "KOR",
}

# World Bank indicator codes
INDICATORS = {
    "GDP": "NY.GDP.MKTP.CD",  # GDP (current US$)
    "GDP_PER_CAPITA": "NY.GDP.PCAP.CD",  # GDP per capita (current US$)
    "INFLATION": "FP.CPI.TOTL.ZG",  # Inflation, consumer prices (annual %)
    "POPULATION": "SP.POP.TOTL",  # Total population
    "DEBT_TO_GDP": "GC.DOD.TOTL.GD.ZS",  # Central government debt (% of GDP)
    "UNEMPLOYMENT": "SL.UEM.TOTL.ZS",  # Unemployment rate (% of labor force)
}


def get_country_code(country_name: str) -> Optional[str]:
    """Convert country name to World Bank country code.

    Args:
        country_name: Country name (e.g., "United States")

    Returns:
        str: World Bank country code, or None if not found
    """
    return COUNTRY_CODES.get(country_name)


@st.cache_data(ttl=86400)  # 24-hour cache for World Bank data
def fetch_country_indicator(
    country_code: str,
    indicator_code: str,
    start_year: int = 2015,
    end_year: Optional[int] = None,
) -> Optional[pd.DataFrame]:
    """Fetch economic indicator data for a specific country.

    Args:
        country_code: World Bank country code (e.g., 'US', 'CHN')
        indicator_code: World Bank indicator code
        start_year: Starting year for data (default: 2015)
        end_year: Ending year for data (default: current year)

    Returns:
        pd.DataFrame: Data with columns ['year', 'value'], or None if fetch fails
        
    Raises:
        ValueError: If country_code or indicator_code is invalid
    """
    if not country_code or not indicator_code:
        raise ValueError("country_code and indicator_code are required")

    if end_year is None:
        end_year = datetime.now().year

    try:
        # World Bank API endpoint
        url = f"{WORLD_BANK_BASE_URL}/country/{country_code}/indicator/{indicator_code}"
        
        params = {
            "format": "json",
            "per_page": 100,
            "date": f"{start_year}:{end_year}",
        }

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()

        # Check if API returned valid data
        if not data or len(data) < 2:
            return None

        # Extract indicator data (second element in response)
        records = data[1]

        if not records:
            return None

        # Convert to DataFrame
        df_data = {
            "year": [],
            "value": [],
        }

        for record in records:
            if record.get("value") is not None:
                try:
                    df_data["year"].append(int(record["date"]))
                    df_data["value"].append(float(record["value"]))
                except (ValueError, TypeError):
                    continue

        if not df_data["year"]:
            return None

        df = pd.DataFrame(df_data)
        df = df.sort_values("year").reset_index(drop=True)

        return df

    except requests.RequestException as e:
        print(f"Error fetching World Bank data: {e}")
        return None


@st.cache_data(ttl=86400)
def fetch_multiple_countries_indicator(
    country_codes: list[str],
    indicator_code: str,
    start_year: int = 2015,
    end_year: Optional[int] = None,
) -> dict[str, pd.DataFrame]:
    """Fetch indicator data for multiple countries.

    Args:
        country_codes: List of World Bank country codes
        indicator_code: World Bank indicator code
        start_year: Starting year for data
        end_year: Ending year for data

    Returns:
        dict: Mapping of country_code -> DataFrame with data
    """
    results = {}

    for country_code in country_codes:
        try:
            df = fetch_country_indicator(
                country_code, indicator_code, start_year, end_year
            )
            if df is not None and not df.empty:
                results[country_code] = df
        except Exception as e:
            print(f"Error fetching data for {country_code}: {e}")
            continue

    return results


def get_gdp_data(
    country_codes: list[str],
    start_year: int = 2015,
) -> dict[str, pd.DataFrame]:
    """Fetch GDP (nominal) data for multiple countries.

    Args:
        country_codes: List of country codes
        start_year: Starting year

    Returns:
        dict: Country code -> GDP DataFrame
    """
    return fetch_multiple_countries_indicator(
        country_codes, INDICATORS["GDP"], start_year
    )


def get_gdp_per_capita_data(
    country_codes: list[str],
    start_year: int = 2015,
) -> dict[str, pd.DataFrame]:
    """Fetch GDP per capita data for multiple countries.

    Args:
        country_codes: List of country codes
        start_year: Starting year

    Returns:
        dict: Country code -> GDP per capita DataFrame
    """
    return fetch_multiple_countries_indicator(
        country_codes, INDICATORS["GDP_PER_CAPITA"], start_year
    )


def get_inflation_data(
    country_codes: list[str],
    start_year: int = 2015,
) -> dict[str, pd.DataFrame]:
    """Fetch inflation rate data for multiple countries.

    Args:
        country_codes: List of country codes
        start_year: Starting year

    Returns:
        dict: Country code -> Inflation DataFrame
    """
    return fetch_multiple_countries_indicator(
        country_codes, INDICATORS["INFLATION"], start_year
    )


def get_debt_to_gdp_data(
    country_codes: list[str],
    start_year: int = 2010,
) -> dict[str, pd.DataFrame]:
    """Fetch debt-to-GDP ratio data for multiple countries.

    Args:
        country_codes: List of country codes
        start_year: Starting year (earlier for debt data)

    Returns:
        dict: Country code -> Debt-to-GDP DataFrame
    """
    return fetch_multiple_countries_indicator(
        country_codes, INDICATORS["DEBT_TO_GDP"], start_year
    )


def get_unemployment_data(
    country_codes: list[str],
    start_year: int = 2015,
) -> dict[str, pd.DataFrame]:
    """Fetch unemployment rate data for multiple countries.

    Args:
        country_codes: List of country codes
        start_year: Starting year

    Returns:
        dict: Country code -> Unemployment DataFrame
    """
    return fetch_multiple_countries_indicator(
        country_codes, INDICATORS["UNEMPLOYMENT"], start_year
    )

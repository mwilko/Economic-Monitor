"""FRED API service for fetching economic data.

This service handles all communication with the Federal Reserve Economic Data (FRED) API.

Responsibilities:
- Authenticate with FRED API
- Fetch time series data for indicators
- Handle API errors gracefully
- Provide caching layer
"""

from datetime import datetime, timedelta
from typing import Optional

import pandas as pd
import streamlit as st
from fredapi import Fred

from src.config.settings import Settings


def get_fred_client() -> Fred:
    """Initialize and return a FRED API client.

    Returns:
        Fred: Authenticated FRED API client

    Raises:
        ValueError: If FRED_API_KEY is not configured
    """
    if not Settings.FRED_API_KEY:
        raise ValueError(
            "FRED_API_KEY not configured. "
            "Please set your FRED API key at https://fred.stlouisfed.org/docs/api/api_key.html"
        )
    return Fred(api_key=Settings.FRED_API_KEY)


@st.cache_data(ttl=Settings.CACHE_TTL)
def fetch_indicator(
    indicator_code: str,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> pd.DataFrame:
    """Fetch economic indicator data from FRED API.

    Args:
        indicator_code: FRED indicator code (e.g., "CPIAUCSL")
        start_date: Start date for data retrieval. Defaults to configured history years.
        end_date: End date for data retrieval. Defaults to today.

    Returns:
        pd.DataFrame: Data with columns ['date', 'value']

    Raises:
        Exception: If API call fails
    """
    if not start_date:
        start_date = datetime.now() - timedelta(days=365 * Settings.DATA_HISTORY_YEARS)
    if not end_date:
        end_date = datetime.now()

    try:
        client = get_fred_client()
        series = client.get_series(
            indicator_code,
            observation_start=start_date.date(),
            observation_end=end_date.date(),
        )

        # Convert to DataFrame with clean structure
        df = pd.DataFrame({"value": series})
        df.index.name = "date"
        df = df.reset_index()
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date").reset_index(drop=True)

        return df[["date", "value"]]

    except Exception as e:
        raise Exception(f"Failed to fetch {indicator_code}: {str(e)}") from e


@st.cache_data(ttl=Settings.CACHE_TTL)
def fetch_multiple_indicators(
    indicator_codes: list[str],
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> dict[str, pd.DataFrame]:
    """Fetch multiple economic indicators from FRED API.

    Args:
        indicator_codes: List of FRED indicator codes
        start_date: Start date for data retrieval
        end_date: End date for data retrieval

    Returns:
        dict[str, pd.DataFrame]: Mapping of indicator codes to DataFrames
    """
    results = {}
    for code in indicator_codes:
        try:
            results[code] = fetch_indicator(code, start_date, end_date)
        except Exception as e:
            results[code] = None
            print(f"Warning: Failed to fetch {code}: {str(e)}")

    return results


def get_indicator_name(indicator_code: str) -> str:
    """Get human-readable name for a FRED indicator code.

    Args:
        indicator_code: FRED indicator code

    Returns:
        str: Human-readable name, or the code if not found
    """
    for name, code in Settings.FRED_INDICATORS.items():
        if code == indicator_code:
            return name
    return indicator_code


def validate_indicator(indicator_code: str) -> bool:
    """Validate that an indicator code is supported.

    Args:
        indicator_code: FRED indicator code to validate

    Returns:
        bool: True if supported, False otherwise
    """
    return indicator_code in Settings.FRED_INDICATORS.values()

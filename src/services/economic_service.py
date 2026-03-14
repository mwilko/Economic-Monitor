"""Economic indicators service for processing raw economic data.

This service is responsible for transforming raw API data into analysis-ready format
and calculating derived metrics (YoY change, trends, etc.).

Responsibilities:
- Fetch raw indicator data
- Clean and validate data
- Calculate derived indicators
- Provide business-level queries
"""

import pandas as pd
from src.config.settings import Settings
from src.services.fred_service import fetch_indicator
from src.models.types import LatestIndicatorStats, IndicatorSummaryStats


def _fetch_and_clean_indicator(
    indicator_code: str,
) -> pd.DataFrame:
    """Fetch raw indicator and perform basic cleaning.

    Args:
        indicator_code: FRED indicator code

    Returns:
        pd.DataFrame: Cleaned data with ['date', 'value'] columns
    """
    df = fetch_indicator(indicator_code)
    
    # Forward fill NaN values (common for preliminary releases)
    df["value"] = df["value"].ffill()
    
    return df


def _calculate_yoy_change(df: pd.DataFrame) -> pd.DataFrame:
    """Add year-over-year percentage change to DataFrame.

    Args:
        df: DataFrame with 'value' column

    Returns:
        pd.DataFrame: Original DataFrame with added 'yoy_change' column
    """
    df = df.copy()
    df["yoy_change"] = df["value"].pct_change(periods=12) * 100
    return df.dropna(subset=["yoy_change"]).reset_index(drop=True)


def fetch_and_process_cpi() -> pd.DataFrame:
    """Fetch and process CPI data for analysis.

    Returns:
        pd.DataFrame: CPI data with columns ['date', 'value', 'yoy_change']

    Raises:
        Exception: If FRED API call fails
    """
    df = _fetch_and_clean_indicator(Settings.FRED_INDICATORS["CPI"])
    return _calculate_yoy_change(df)


def fetch_and_process_unemployment() -> pd.DataFrame:
    """Fetch and process unemployment rate data for analysis.

    Returns:
        pd.DataFrame: Unemployment data with columns ['date', 'value', 'yoy_change']

    Raises:
        Exception: If FRED API call fails
    """
    df = _fetch_and_clean_indicator(Settings.FRED_INDICATORS["UNEMPLOYMENT"])
    return _calculate_yoy_change(df)


def _get_latest_stats(df: pd.DataFrame) -> LatestIndicatorStats:
    """Extract latest statistics from indicator DataFrame.

    Args:
        df: DataFrame with ['date', 'value', 'yoy_change'] columns

    Returns:
        LatestIndicatorStats: Latest indicator values and metadata
    """
    if df.empty:
        raise ValueError("No data available")

    latest = df.iloc[-1]

    return {
        "date": latest["date"].strftime("%Y-%m-%d"),
        "value": round(float(latest["value"]), 2),
        "yoy_change": round(float(latest["yoy_change"]), 2),
        "direction": "up" if latest["yoy_change"] > 0 else "down",
    }


def _get_summary_stats(df: pd.DataFrame) -> IndicatorSummaryStats:
    """Extract summary statistics from indicator DataFrame.

    Args:
        df: DataFrame with ['date', 'value', 'yoy_change'] columns

    Returns:
        IndicatorSummaryStats: Summary statistics for the indicator
    """
    if df.empty:
        raise ValueError("No data available")

    return {
        "min_value": round(float(df["value"].min()), 2),
        "max_value": round(float(df["value"].max()), 2),
        "current_value": round(float(df["value"].iloc[-1]), 2),
        "min_yoy_change": round(float(df["yoy_change"].min()), 2),
        "max_yoy_change": round(float(df["yoy_change"].max()), 2),
        "current_yoy_change": round(float(df["yoy_change"].iloc[-1]), 2),
        "avg_yoy_change_12m": round(float(df["yoy_change"].tail(12).mean()), 2),
    }


def get_latest_cpi() -> LatestIndicatorStats:
    """Get the most recent CPI statistics.

    Returns:
        LatestIndicatorStats: Latest CPI data

    Raises:
        ValueError: If no data available
    """
    cpi_df = fetch_and_process_cpi()
    return _get_latest_stats(cpi_df)


def get_cpi_summary() -> IndicatorSummaryStats:
    """Get CPI summary statistics.

    Returns:
        IndicatorSummaryStats: CPI summary data

    Raises:
        ValueError: If no data available
    """
    cpi_df = fetch_and_process_cpi()
    return _get_summary_stats(cpi_df)


def get_latest_unemployment() -> LatestIndicatorStats:
    """Get the most recent unemployment rate statistics.

    Returns:
        LatestIndicatorStats: Latest unemployment data

    Raises:
        ValueError: If no data available
    """
    unemp_df = fetch_and_process_unemployment()
    return _get_latest_stats(unemp_df)


def get_unemployment_summary() -> IndicatorSummaryStats:
    """Get unemployment rate summary statistics.

    Returns:
        IndicatorSummaryStats: Unemployment summary data

    Raises:
        ValueError: If no data available
    """
    unemp_df = fetch_and_process_unemployment()
    return _get_summary_stats(unemp_df)

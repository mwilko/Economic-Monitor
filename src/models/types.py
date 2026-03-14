"""Type definitions and data structures.

Provides TypedDicts and enums for type safety across the application.
"""

from typing import TypedDict
from typing_extensions import NotRequired


class IndicatorValue(TypedDict):
    """A single indicator data point."""

    date: str
    value: float


class LatestIndicatorStats(TypedDict):
    """Latest statistics for an economic indicator."""

    date: str
    value: float
    yoy_change: float
    direction: str  # "up" or "down"


class IndicatorSummaryStats(TypedDict):
    """Summary statistics for an economic indicator."""

    min_value: float
    max_value: float
    current_value: float
    min_yoy_change: float
    max_yoy_change: float
    current_yoy_change: float
    avg_yoy_change_12m: float

"""Chart components for Economic Monitor visualizations.

Provides reusable Plotly chart functions for:
- Time series line charts
- Indicator comparison charts
- Economic metrics cards
"""

from typing import Optional

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from src.visualization.theme import (
    COLORS,
    FONTS,
    get_layout_template,
    get_line_style,
)


def create_time_series_chart(
    df: pd.DataFrame,
    title: str,
    y_column: str = "value",
    y_label: str = "Value",
    source: str = "Federal Reserve Economic Data (FRED)",
) -> go.Figure:
    """Create a time series line chart with dark theme.

    Args:
        df: DataFrame with 'date' column and value column
        title: Chart title
        y_column: Name of the value column to plot
        y_label: Label for the y-axis
        source: Data source attribution

    Returns:
        go.Figure: Plotly figure object

    Raises:
        ValueError: If required columns are missing
    """
    if "date" not in df.columns or y_column not in df.columns:
        raise ValueError(f"DataFrame must contain 'date' and '{y_column}' columns")

    if df.empty:
        raise ValueError("DataFrame is empty")

    # Create figure
    fig = go.Figure()

    # Add main line trace
    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df[y_column],
            mode="lines",
            name=y_label,
            line=get_line_style(0),
            hovertemplate="<b>%{x|%Y-%m-%d}</b><br>" + y_label + ": %{y:.2f}<extra></extra>",
            fill="tozeroy",
            fillcolor=f"rgba(0, 212, 255, 0.1)",
        )
    )

    # Update layout with theme
    layout = get_layout_template()
    layout.update(
        title={
            "text": f"{title}<br><sub style='font-size: 10px; color: {COLORS['text_muted']}'>{source}</sub>",
            "x": 0.02,
            "xanchor": "left",
            "font": {"size": FONTS["size_title"]},
        },
        height=400,
    )

    fig.update_layout(**layout)
    fig.update_xaxes(title_text="Date", showgrid=True, gridwidth=1, gridcolor=COLORS["grid"])
    fig.update_yaxes(title_text=y_label, showgrid=True, gridwidth=1, gridcolor=COLORS["grid"])

    return fig


def create_comparison_chart(
    df: pd.DataFrame,
    title: str,
    columns: list[str],
    labels: Optional[list[str]] = None,
    source: str = "Federal Reserve Economic Data (FRED)",
) -> go.Figure:
    """Create a multi-series comparison chart.

    Args:
        df: DataFrame with 'date' column and multiple value columns
        title: Chart title
        columns: List of column names to plot
        labels: Optional list of labels for each column (defaults to column names)
        source: Data source attribution

    Returns:
        go.Figure: Plotly figure object

    Raises:
        ValueError: If required columns are missing
    """
    if "date" not in df.columns:
        raise ValueError("DataFrame must contain 'date' column")

    missing_cols = [col for col in columns if col not in df.columns]
    if missing_cols:
        raise ValueError(f"DataFrame missing columns: {missing_cols}")

    if df.empty:
        raise ValueError("DataFrame is empty")

    labels = labels or columns

    # Create figure
    fig = go.Figure()

    # Add traces for each column
    for idx, (col, label) in enumerate(zip(columns, labels)):
        fig.add_trace(
            go.Scatter(
                x=df["date"],
                y=df[col],
                mode="lines",
                name=label,
                line=get_line_style(idx),
                hovertemplate="<b>%{x|%Y-%m-%d}</b><br>" + label + ": %{y:.2f}<extra></extra>",
            )
        )

    # Update layout with theme
    layout = get_layout_template()
    layout.update(
        title={
            "text": f"{title}<br><sub style='font-size: 10px; color: {COLORS['text_muted']}'>{source}</sub>",
            "x": 0.02,
            "xanchor": "left",
            "font": {"size": FONTS["size_title"]},
        },
        height=400,
    )

    fig.update_layout(**layout)
    fig.update_xaxes(title_text="Date", showgrid=True, gridwidth=1, gridcolor=COLORS["grid"])
    fig.update_yaxes(title_text="Value", showgrid=True, gridwidth=1, gridcolor=COLORS["grid"])

    return fig


def create_metric_chart(
    df: pd.DataFrame,
    title: str,
    metric_column: str = "value",
    metric_label: str = "Value",
    source: str = "Federal Reserve Economic Data (FRED)",
) -> go.Figure:
    """Create a minimal metric chart (value + trend).

    Args:
        df: DataFrame with 'date' and metric columns
        title: Chart title
        metric_column: Column name for the metric
        metric_label: Label for the metric
        source: Data source attribution

    Returns:
        go.Figure: Plotly figure object showing value and trend
    """
    if df.empty:
        raise ValueError("DataFrame is empty")

    # Get latest value
    latest_value = df[metric_column].iloc[-1]
    latest_date = df["date"].iloc[-1]

    # Calculate trend (comparing to 12 months ago if available)
    if len(df) >= 12:
        prev_value = df[metric_column].iloc[-13]
        change = latest_value - prev_value
        change_pct = (change / prev_value * 100) if prev_value != 0 else 0
        trend_color = COLORS["success"] if change >= 0 else COLORS["danger"]
        trend_text = f"↑ {change_pct:+.2f}%" if change >= 0 else f"↓ {change_pct:.2f}%"
    else:
        trend_color = COLORS["text_muted"]
        trend_text = "N/A"

    # Create figure
    fig = go.Figure()

    fig.add_trace(
        go.Indicator(
            mode="number+delta",
            value=latest_value,
            delta={"reference": df[metric_column].iloc[-13] if len(df) >= 13 else None},
            title=metric_label,
            domain={"x": [0, 1], "y": [0, 1]},
        )
    )

    fig.update_layout(
        title={
            "text": f"{title}<br><sub style='font-size: 10px; color: {COLORS['text_muted']}'>{source}</sub>",
            "x": 0.02,
            "xanchor": "left",
            "font": {"size": FONTS["size_title"]},
        },
        paper_bgcolor=COLORS["paper"],
        font={"color": COLORS["text"], "family": FONTS["family"]},
        height=300,
        margin={"l": 20, "r": 20, "t": 70, "b": 20},
    )

    return fig


def create_sparkline(
    df: pd.DataFrame,
    column: str = "value",
) -> go.Figure:
    """Create a compact sparkline chart (no axes, minimal styling).

    Args:
        df: DataFrame with value column
        column: Column name to plot

    Returns:
        go.Figure: Minimal sparkline figure

    Raises:
        ValueError: If column is missing or data is empty
    """
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found in DataFrame")

    if df.empty:
        raise ValueError("DataFrame is empty")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            y=df[column],
            mode="lines",
            line={"color": COLORS["series_1"], "width": 1},
            fill="tozeroy",
            fillcolor=f"rgba(0, 212, 255, 0.2)",
            hoverinfo="none",
        )
    )

    fig.update_layout(
        paper_bgcolor=COLORS["paper"],
        plot_bgcolor=COLORS["background"],
        showlegend=False,
        hovermode=False,
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
        xaxis={"showgrid": False, "zeroline": False, "showticklabels": False},
        yaxis={"showgrid": False, "zeroline": False, "showticklabels": False},
        height=40,
    )

    return fig

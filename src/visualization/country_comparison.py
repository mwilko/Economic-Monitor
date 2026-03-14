"""Country comparison visualization components.

Provides charts and visual components for comparing economic indicators
across multiple countries.
"""

from typing import Optional, Dict
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.visualization.theme import COLORS, FONTS, get_layout_template


def create_country_comparison_chart(
    data: Dict[str, pd.DataFrame],
    title: str,
    y_label: str = "Value",
    source: str = "World Bank",
) -> go.Figure:
    """Create a multi-country comparison chart.

    Args:
        data: Dictionary mapping country_code -> DataFrame with ['year', 'value']
        title: Chart title
        y_label: Y-axis label
        source: Data source attribution

    Returns:
        go.Figure: Plotly figure object with multi-country lines

    Raises:
        ValueError: If data is empty or missing required columns
    """
    if not data:
        raise ValueError("data cannot be empty")

    fig = go.Figure()

    # Color palette for countries
    colors = [
        COLORS["series_1"],
        COLORS["series_2"],
        COLORS["series_3"],
        COLORS["series_4"],
        COLORS["series_5"],
    ]

    for idx, (country_code, df) in enumerate(data.items()):
        if df.empty:
            continue

        # Add trace for this country
        color = colors[idx % len(colors)]

        fig.add_trace(
            go.Scatter(
                x=df["year"],
                y=df["value"],
                name=country_code,
                mode="lines+markers",
                line=dict(color=color, width=2),
                marker=dict(size=4),
                hovertemplate=(
                    f"<b>{country_code}</b><br>"
                    "Year: %{x}<br>"
                    f"{y_label}: %{{y:.2f}}<br>"
                    "<extra></extra>"
                ),
            )
        )

    # Update layout
    layout = get_layout_template()
    layout.update(
        title=dict(
            text=f"{title}<br><sub>{source}</sub>",
            font=dict(size=FONTS["size_title"], color=COLORS["text"]),
        ),
        xaxis=dict(title="Year", gridcolor=COLORS["grid"]),
        yaxis=dict(title=y_label, gridcolor=COLORS["grid"]),
        hovermode="x unified",
        legend=dict(
            x=0.02,
            y=0.98,
            bgcolor="rgba(0, 0, 0, 0.5)",
            bordercolor=COLORS["grid"],
            borderwidth=1,
        ),
    )

    fig.update_layout(layout)

    return fig


def create_country_heatmap(
    data: Dict[str, pd.DataFrame],
    title: str,
    metric_label: str = "Value",
    source: str = "World Bank",
    recent_years: int = 5,
) -> go.Figure:
    """Create a heatmap showing metric values across countries and years.

    Args:
        data: Dictionary mapping country_code -> DataFrame with ['year', 'value']
        title: Chart title
        metric_label: Label for the metric
        source: Data source attribution
        recent_years: Number of recent years to display

    Returns:
        go.Figure: Plotly heatmap figure

    Raises:
        ValueError: If data is empty
    """
    if not data:
        raise ValueError("data cannot be empty")

    # Create matrix: countries x years
    all_years = set()
    for df in data.values():
        all_years.update(df["year"].unique())

    all_years = sorted(list(all_years))[-recent_years:]

    # Build matrix
    z_values = []
    countries = []
    
    for country_code in sorted(data.keys()):
        df = data[country_code]
        countries.append(country_code)
        
        row = []
        for year in all_years:
            year_data = df[df["year"] == year]["value"]
            if not year_data.empty:
                row.append(year_data.values[0])
            else:
                row.append(None)
        
        z_values.append(row)

    # Create heatmap
    fig = go.Figure(
        data=go.Heatmap(
            z=z_values,
            x=all_years,
            y=countries,
            colorscale="RdYlGn",
            hovertemplate="%{y}: %{x} = %{z:.2f}<extra></extra>",
        )
    )

    layout = get_layout_template()
    layout.update(
        title=dict(
            text=f"{title}<br><sub>{source}</sub>",
            font=dict(size=FONTS["size_title"], color=COLORS["text"]),
        ),
        xaxis=dict(title="Year"),
        yaxis=dict(title="Country"),
        coloraxis=dict(
            colorbar=dict(
                title=metric_label,
                thickness=15,
                len=0.7,
            )
        ),
    )

    fig.update_layout(layout)

    return fig


def create_country_bar_chart(
    data: Dict[str, float],
    title: str,
    y_label: str = "Value",
    source: str = "World Bank",
    show_values: bool = True,
) -> go.Figure:
    """Create a bar chart comparing a metric across countries.

    Args:
        data: Dictionary mapping country_code -> value
        title: Chart title
        y_label: Y-axis label
        source: Data source attribution
        show_values: Whether to show values on bars

    Returns:
        go.Figure: Plotly bar chart figure

    Raises:
        ValueError: If data is empty
    """
    if not data:
        raise ValueError("data cannot be empty")

    countries = list(data.keys())
    values = list(data.values())

    # Determine bar colors based on value
    colors = []
    max_val = max(values)
    min_val = min(values)
    range_val = max_val - min_val if max_val != min_val else 1

    for val in values:
        normalized = (val - min_val) / range_val
        if normalized < 0.5:
            colors.append(COLORS["danger"])
        elif normalized < 0.75:
            colors.append(COLORS["warning"])
        else:
            colors.append(COLORS["success"])

    fig = go.Figure(
        data=go.Bar(
            x=countries,
            y=values,
            marker=dict(color=colors),
            text=[f"{v:.2f}" for v in values] if show_values else None,
            textposition="auto",
            hovertemplate="<b>%{x}</b><br>" + f"{y_label}: %{{y:.2f}}<extra></extra>",
        )
    )

    layout = get_layout_template()
    layout.update(
        title=dict(
            text=f"{title}<br><sub>{source}</sub>",
            font=dict(size=FONTS["size_title"], color=COLORS["text"]),
        ),
        xaxis=dict(title="Country"),
        yaxis=dict(title=y_label, gridcolor=COLORS["grid"]),
    )

    fig.update_layout(layout)

    return fig


def render_country_metric_card(
    country_code: str,
    metric_name: str,
    current_value: float,
    previous_value: Optional[float] = None,
    format_string: str = ".2f",
    unit: str = "",
) -> None:
    """Render a metric card for a single country.

    Args:
        country_code: Country code or name
        metric_name: Name of the metric
        current_value: Current metric value
        previous_value: Previous year value for comparison
        format_string: Format string for values
        unit: Unit of measurement
    """
    col1, col2 = st.columns([3, 1])

    with col1:
        # Calculate change if previous value available
        change_text = ""
        if previous_value is not None and previous_value != 0:
            change = ((current_value - previous_value) / previous_value) * 100
            arrow = "↑" if change >= 0 else "↓"
            change_color = COLORS["success"] if change >= 0 else COLORS["danger"]
            change_text = f"{arrow} {abs(change):.1f}%"

        html_content = f"""
        <div style='
            background-color: {COLORS["paper"]};
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid {COLORS["primary"]};
        '>
            <p style='
                color: {COLORS["text_muted"]};
                margin: 0;
                font-size: 12px;
            '>{country_code}</p>
            <p style='
                color: {COLORS["text"]};
                margin: 5px 0 0 0;
                font-size: 16px;
                font-weight: bold;
            '>{metric_name}</p>
            <p style='
                color: {COLORS["primary"]};
                margin: 5px 0 0 0;
                font-size: 20px;
                font-weight: bold;
            '>{current_value:{format_string}}{unit}</p>
            {f'<p style="color: {COLORS["success"]}; margin: 3px 0 0 0; font-size: 11px;">{change_text}</p>' if change_text else ''}
        </div>
        """

        st.markdown(html_content, unsafe_allow_html=True)


def render_country_comparison_grid(
    countries_data: Dict[str, Dict[str, float]],
    metric_name: str = "Metric",
    columns: int = 3,
) -> None:
    """Render a grid of country metric cards.

    Args:
        countries_data: Dict mapping country_code -> {'current': value, 'previous': value}
        metric_name: Name of the metric being displayed
        columns: Number of columns in grid
    """
    cols = st.columns(columns)

    for idx, (country_code, values) in enumerate(countries_data.items()):
        with cols[idx % columns]:
            render_country_metric_card(
                country_code=country_code,
                metric_name=metric_name,
                current_value=values.get("current", 0),
                previous_value=values.get("previous"),
                unit=values.get("unit", ""),
            )

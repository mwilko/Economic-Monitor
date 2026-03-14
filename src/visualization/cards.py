"""Economic indicator card components for dashboard display.

Provides reusable card components for:
- Metric cards with trend indicators
- KPI cards with detailed statistics
- Summary cards with min/max ranges
"""

from typing import Optional
import pandas as pd
import streamlit as st

from src.visualization.theme import COLORS
from src.visualization.charts import create_sparkline


def render_metric_card(
    title: str,
    value: float,
    value_format: str = ".2f",
    unit: str = "",
    change: Optional[float] = None,
    change_label: str = "YoY",
    sparkline_data: Optional[pd.DataFrame] = None,
    sparkline_column: str = "value",
) -> None:
    """Render a metric card with value, change indicator, and optional sparkline.

    Args:
        title: Card title
        value: Current metric value
        value_format: Python format string for value (e.g., ".2f")
        unit: Unit to display with value (e.g., "%", "pp")
        change: Change value (positive for up, negative for down)
        change_label: Label for change metric (e.g., "YoY", "MoM")
        sparkline_data: DataFrame for sparkline chart
        sparkline_column: Column name in sparkline_data to plot

    Returns:
        None (renders to Streamlit container)
    """
    with st.container():
        # Determine change color
        if change is not None:
            change_color = COLORS["success"] if change >= 0 else COLORS["danger"]
            change_arrow = "↑" if change >= 0 else "↓"
            change_text = f"{change_arrow} {abs(change):.2f}"
        else:
            change_color = COLORS["text_muted"]
            change_text = "N/A"

        # Create columns for layout
        col1, col2 = st.columns([3, 1])

        with col1:
            # Main value display
            st.markdown(f"""
                <div style='background-color: {COLORS["paper"]}; 
                           padding: 20px; 
                           border-radius: 8px;
                           border-left: 4px solid {COLORS["primary"]};'>
                    <p style='color: {COLORS["text_muted"]}; 
                             margin: 0; 
                             font-size: 12px; 
                             text-transform: uppercase;
                             letter-spacing: 1px;'>{title}</p>
                    <p style='color: {COLORS["text"]}; 
                             margin: 10px 0 5px 0; 
                             font-size: 28px; 
                             font-weight: bold;'>
                        {value:{value_format}}{unit}
                    </p>
                    <p style='color: {change_color}; 
                             margin: 0; 
                             font-size: 14px; 
                             font-weight: 500;'>
                        {change_text} {change_label}
                    </p>
                </div>
            """, unsafe_allow_html=True)

        with col2:
            # Sparkline display
            if sparkline_data is not None and not sparkline_data.empty:
                try:
                    fig = create_sparkline(sparkline_data, column=sparkline_column)
                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False}, key=f"sparkline_{title}")
                except Exception as e:
                    st.warning(f"Could not render sparkline: {e}")
            else:
                st.write("")  # Placeholder


def render_kpi_card(
    title: str,
    value: float,
    value_format: str = ".2f",
    unit: str = "",
    subtitle: Optional[str] = None,
    statistics: Optional[dict] = None,
) -> None:
    """Render a large KPI card with detailed statistics.

    Args:
        title: Card title
        value: Current metric value
        value_format: Python format string for value
        unit: Unit to display with value
        subtitle: Optional subtitle/description
        statistics: Dict of statistic name -> value pairs

    Returns:
        None (renders to Streamlit container)
    """
    with st.container():
        st.markdown(f"""
            <div style='background: linear-gradient(135deg, {COLORS["paper"]} 0%, {COLORS["background"]} 100%);
                       padding: 24px;
                       border-radius: 12px;
                       border: 1px solid {COLORS["grid"]};
                       box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);'>
                <p style='color: {COLORS["text_muted"]};
                         font-size: 12px;
                         text-transform: uppercase;
                         letter-spacing: 1px;
                         margin: 0 0 8px 0;'>{title}</p>
                <p style='color: {COLORS["text"]};
                         font-size: 36px;
                         font-weight: bold;
                         margin: 0 0 4px 0;'>{value:{value_format}}{unit}</p>
                {f"<p style='color: {COLORS['text_muted']}; font-size: 13px; margin: 0;'>{subtitle}</p>" if subtitle else ""}
            </div>
        """, unsafe_allow_html=True)

        # Render statistics if provided
        if statistics and isinstance(statistics, dict):
            stat_cols = st.columns(len(statistics))
            for col, (stat_name, stat_value) in zip(stat_cols, statistics.items()):
                with col:
                    st.markdown(f"""
                        <div style='text-align: center;'>
                            <p style='color: {COLORS["text_muted"]};
                                     font-size: 11px;
                                     text-transform: uppercase;
                                     margin: 0;'>{stat_name}</p>
                            <p style='color: {COLORS["text"]};
                                     font-size: 18px;
                                     font-weight: bold;
                                     margin: 5px 0 0 0;'>{stat_value}</p>
                        </div>
                    """, unsafe_allow_html=True)


def render_summary_card(
    title: str,
    current_value: float,
    min_value: float,
    max_value: float,
    avg_value: Optional[float] = None,
    format_string: str = ".2f",
    unit: str = "",
) -> None:
    """Render a summary card showing current, min, max, and average values.

    Args:
        title: Card title
        current_value: Current metric value
        min_value: Minimum value in period
        max_value: Maximum value in period
        avg_value: Optional average value
        format_string: Format string for values
        unit: Unit to display

    Returns:
        None (renders to Streamlit container)
    """
    with st.container():
        st.markdown(f"""
            <div style='background-color: {COLORS["paper"]};
                       padding: 16px;
                       border-radius: 8px;
                       border-left: 4px solid {COLORS["series_2"]};'>
                <p style='color: {COLORS["text_muted"]};
                         margin: 0 0 12px 0;
                         font-size: 11px;
                         text-transform: uppercase;
                         font-weight: 600;'>{title}</p>
                
                <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 12px;'>
                    <div>
                        <p style='color: {COLORS["text_muted"]}; margin: 0; font-size: 10px;'>Current</p>
                        <p style='color: {COLORS["text"]}; margin: 4px 0 0 0; font-size: 16px; font-weight: bold;'>
                            {current_value:{format_string}}{unit}
                        </p>
                    </div>
                    <div>
                        <p style='color: {COLORS["text_muted"]}; margin: 0; font-size: 10px;'>Range</p>
                        <p style='color: {COLORS["text"]}; margin: 4px 0 0 0; font-size: 12px;'>
                            {min_value:{format_string}} → {max_value:{format_string}}{unit}
                        </p>
                    </div>
                </div>
        """, unsafe_allow_html=True)
        
        if avg_value is not None:
            st.markdown(f"""
                    <div style='margin-top: 12px; padding-top: 12px; border-top: 1px solid {COLORS["grid"]};'>
                        <p style='color: {COLORS["text_muted"]}; margin: 0; font-size: 10px;'>Average</p>
                        <p style='color: {COLORS["series_3"]}; margin: 4px 0 0 0; font-size: 14px; font-weight: 600;'>
                            {avg_value:{format_string}}{unit}
                        </p>
                    </div>
            """, unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)


def render_indicator_grid(
    indicators: dict,
    columns: int = 3,
) -> None:
    """Render multiple indicator cards in a responsive grid.

    Args:
        indicators: Dict mapping indicator name to dict with keys:
            - value: Current value
            - change: YoY change
            - unit: Unit string
            - sparkline: Optional DataFrame
        columns: Number of columns in grid

    Returns:
        None (renders to Streamlit container)
    """
    cols = st.columns(columns)
    
    for idx, (name, data) in enumerate(indicators.items()):
        with cols[idx % columns]:
            render_metric_card(
                title=name,
                value=data["value"],
                change=data.get("change"),
                unit=data.get("unit", ""),
                sparkline_data=data.get("sparkline"),
            )


def render_two_column_layout(
    left_indicator: dict,
    right_indicator: dict,
    left_title: str = "Left",
    right_title: str = "Right",
) -> None:
    """Render two indicator cards side by side.

    Args:
        left_indicator: Data dict for left card
        right_indicator: Data dict for right card
        left_title: Title for left card
        right_title: Title for right card

    Returns:
        None (renders to Streamlit container)
    """
    col1, col2 = st.columns(2)
    
    with col1:
        render_metric_card(
            title=left_title,
            value=left_indicator["value"],
            change=left_indicator.get("change"),
            unit=left_indicator.get("unit", ""),
            sparkline_data=left_indicator.get("sparkline"),
        )
    
    with col2:
        render_metric_card(
            title=right_title,
            value=right_indicator["value"],
            change=right_indicator.get("change"),
            unit=right_indicator.get("unit", ""),
            sparkline_data=right_indicator.get("sparkline"),
        )

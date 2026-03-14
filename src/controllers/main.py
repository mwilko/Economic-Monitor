"""Main Streamlit application controller.

Entry point for the Economic Monitor dashboard.
"""

import streamlit as st
from src.config.settings import Settings
from src.services.economic_service import (
    fetch_and_process_cpi,
    fetch_and_process_unemployment,
    get_latest_cpi,
    get_latest_unemployment,
    get_cpi_summary,
    get_unemployment_summary,
)
from src.services.world_bank_service import (
    get_gdp_data,
    get_inflation_data,
    get_debt_to_gdp_data,
    COUNTRY_CODES,
)
from src.visualization.charts import (
    create_time_series_chart,
    create_comparison_chart,
    create_sparkline,
)
from src.visualization.cards import (
    render_metric_card,
    render_kpi_card,
    render_indicator_grid,
)
from src.visualization.country_comparison import (
    create_country_comparison_chart,
    create_country_bar_chart,
    create_country_heatmap,
)

# Validate configuration on startup
try:
    Settings.validate()
except ValueError as e:
    st.error(f"Configuration Error: {e}")
    st.stop()


def build_dashboard():
    """Build the main dashboard layout with charts and metrics."""
    
    # Create tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Economic Trends", "Comparison", "Country Comparison"])

    with tab1:
        st.header("Current Economic Indicators")
        
        # Get data
        try:
            cpi_stats = get_latest_cpi()
            cpi_summary = get_cpi_summary()
            cpi_df = fetch_and_process_cpi()
            
            unemp_stats = get_latest_unemployment()
            unemp_summary = get_unemployment_summary()
            unemp_df = fetch_and_process_unemployment()
            
            # Create two-column layout with enhanced cards
            col1, col2 = st.columns(2)
            
            with col1:
                render_kpi_card(
                    title="Inflation (CPI Level)",
                    value=cpi_stats['value'],
                    value_format=".2f",
                    unit="",
                    subtitle="Consumer Price Index",
                    statistics={
                        "Current": f"{cpi_stats['value']:.2f}",
                        "Range": f"{cpi_summary['min_value']:.2f} - {cpi_summary['max_value']:.2f}",
                        "YoY Change": f"{cpi_stats['yoy_change']:+.2f}%",
                    }
                )
            
            with col2:
                render_kpi_card(
                    title="Unemployment Rate",
                    value=unemp_stats['value'],
                    value_format=".1f",
                    unit="%",
                    subtitle="Labor Market indicator",
                    statistics={
                        "Current": f"{unemp_stats['value']:.1f}%",
                        "Range": f"{unemp_summary['min_value']:.1f}% - {unemp_summary['max_value']:.1f}%",
                        "YoY Change": f"{unemp_stats['yoy_change']:+.2f} pp",
                    }
                )
            
            # Additional metrics with sparklines
            st.subheader("Metric Trends (Last 12 Months)")
            
            col1, col2 = st.columns(2)
            
            with col1:
                render_metric_card(
                    title="CPI Index",
                    value=cpi_stats['value'],
                    value_format=".2f",
                    unit="",
                    change=cpi_stats['yoy_change'],
                    change_label="YoY",
                    sparkline_data=cpi_df.tail(12),
                    sparkline_column="value"
                )
            
            with col2:
                render_metric_card(
                    title="Unemployment Rate",
                    value=unemp_stats['value'],
                    value_format=".1f",
                    unit="%",
                    change=unemp_stats['yoy_change'],
                    change_label="YoY",
                    sparkline_data=unemp_df.tail(12),
                    sparkline_column="value"
                )
                
        except Exception as e:
            st.error(f"Error loading economic indicators: {e}")

    with tab2:
        st.header("Economic Trends")
        
        # CPI Chart
        st.subheader("Consumer Price Index (CPI) Over Time")
        try:
            cpi_df = fetch_and_process_cpi()
            cpi_chart = create_time_series_chart(
                cpi_df,
                title="CPI Trend (Last 5 Years)",
                y_label="CPI Level",
                source="Federal Reserve Economic Data (FRED)"
            )
            st.plotly_chart(cpi_chart, use_container_width=True)
        except Exception as e:
            st.error(f"Error rendering CPI chart: {e}")
        
        # Unemployment Chart
        st.subheader("Unemployment Rate Over Time")
        try:
            unemp_df = fetch_and_process_unemployment()
            unemp_chart = create_time_series_chart(
                unemp_df,
                title="Unemployment Rate Trend (Last 5 Years)",
                y_label="Unemployment Rate (%)",
                source="Federal Reserve Economic Data (FRED)"
            )
            st.plotly_chart(unemp_chart, use_container_width=True)
        except Exception as e:
            st.error(f"Error rendering unemployment chart: {e}")

    with tab3:
        st.header("Indicator Comparison")
        
        st.subheader("Normalized Year-over-Year Changes")
        try:
            cpi_df = fetch_and_process_cpi()
            unemp_df = fetch_and_process_unemployment()
            
            # Merge data on date for comparison
            comparison_df = cpi_df[['date', 'yoy_change']].copy()
            comparison_df.rename(columns={'yoy_change': 'CPI YoY %'}, inplace=True)
            
            unemp_comparison = unemp_df[['date', 'yoy_change']].copy()
            unemp_comparison.rename(columns={'yoy_change': 'Unemployment YoY pp'}, inplace=True)
            
            # Merge on date
            merged_df = comparison_df.merge(unemp_comparison, on='date', how='inner')
            
            if not merged_df.empty:
                comparison_chart = create_comparison_chart(
                    merged_df,
                    title="YoY Changes: CPI vs Unemployment",
                    columns=['CPI YoY %', 'Unemployment YoY pp'],
                    labels=['CPI YoY Change (%)', 'Unemployment YoY Change (pp)'],
                    source="Federal Reserve Economic Data (FRED)"
                )
                st.plotly_chart(comparison_chart, use_container_width=True)
        except Exception as e:
            st.error(f"Error rendering comparison chart: {e}")

    with tab4:
        st.header("Country Comparison")
        st.markdown("Compare economic indicators across multiple countries using World Bank data.")
        
        # Country selector
        st.subheader("Select Countries")
        available_countries = list(COUNTRY_CODES.keys())
        selected_countries = st.multiselect(
            "Choose countries to compare:",
            available_countries,
            key="country_comparison_selector",
        )
        
        # Set default countries if nothing selected
        if not selected_countries:
            selected_countries = ["United States", "China", "Japan"]
        
        if not selected_countries:
            st.info("👈 Select at least one country to view comparisons")
        else:
            # Get country codes
            country_codes = [COUNTRY_CODES[country] for country in selected_countries]
            
            # Metric selector
            metric = st.radio(
                "Select metric:",
                ["GDP (Current US$)", "Inflation Rate (%)", "Debt-to-GDP (%)"],
                horizontal=True,

            )
            
            try:
                st.subheader("Historical Trend")
                
                if metric == "GDP (Current US$)":
                    data = get_gdp_data(country_codes, start_year=2015)
                    chart = create_country_comparison_chart(
                        data,
                        title="Gross Domestic Product Comparison",
                        y_label="GDP (Billions USD)",
                        source="World Bank"
                    )
                    
                elif metric == "Inflation Rate (%)":
                    data = get_inflation_data(country_codes, start_year=2015)
                    chart = create_country_comparison_chart(
                        data,
                        title="Inflation Rate Comparison",
                        y_label="Inflation (%)",
                        source="World Bank"
                    )
                    
                elif metric == "Debt-to-GDP (%)":
                    data = get_debt_to_gdp_data(country_codes, start_year=2010)
                    chart = create_country_comparison_chart(
                        data,
                        title="Debt-to-GDP Ratio Comparison",
                        y_label="Debt-to-GDP (%)",
                        source="World Bank"
                    )
                
                if 'data' in locals() and data:
                    st.plotly_chart(chart, use_container_width=True)
                    
                    # Show latest values
                    st.subheader("Latest Values")
                    latest_values = {}
                    for country_code, df in data.items():
                        if not df.empty:
                            latest_row = df.iloc[-1]
                            latest_values[country_code] = latest_row["value"]
                    
                    if latest_values:
                        latest_chart = create_country_bar_chart(
                            latest_values,
                            title=f"Latest {metric}",
                            y_label=metric,
                            source="World Bank"
                        )
                        st.plotly_chart(latest_chart, use_container_width=True)
                else:
                    st.warning("No data available for selected countries and metric")
                    
            except Exception as e:
                st.error(f"Error loading country data: {e}")


# Dashboard is built and rendered by main.py

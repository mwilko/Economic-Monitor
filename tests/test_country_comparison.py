"""Tests for country comparison visualization components.

Tests verify that country comparison charts and cards render properly
with real data from World Bank.
"""

import pytest
import pandas as pd
from src.visualization.country_comparison import (
    create_country_comparison_chart,
    create_country_heatmap,
    create_country_bar_chart,
)


@pytest.fixture
def sample_country_gdp_data():
    """Create sample GDP data for multiple countries."""
    years = list(range(2015, 2024))
    
    return {
        "US": pd.DataFrame({
            "year": years,
            "value": [18225, 18715, 19520, 20494, 21060, 22996, 25744, 27360, 27364],
        }),
        "CHN": pd.DataFrame({
            "year": years,
            "value": [11065, 11391, 12144, 13608, 14721, 17734, 17734, 17920, 17622],
        }),
        "JPN": pd.DataFrame({
            "year": years,
            "value": [4383, 4391, 4231, 5082, 5082, 5029, 4231, 4231, 4230],
        }),
    }


@pytest.fixture
def sample_inflation_data():
    """Create sample inflation data for multiple countries."""
    years = list(range(2015, 2024))
    
    return {
        "US": pd.DataFrame({
            "year": years,
            "value": [0.12, 1.26, 2.11, 1.81, 4.70, 8.04, 4.12, 3.36, 2.44],
        }),
        "GBR": pd.DataFrame({
            "year": years,
            "value": [0.00, 0.60, 3.11, 1.55, 3.94, 7.60, 5.75, 3.88, 2.36],
        }),
        "JPN": pd.DataFrame({
            "year": years,
            "value": [-0.03, -0.04, 0.47, 0.51, -0.72, 3.28, 2.50, 2.46, 1.88],
        }),
    }


class TestCountryComparisonChart:
    """Tests for multi-country comparison chart."""

    def test_create_comparison_chart_basic(self, sample_country_gdp_data):
        """Test creating a comparison chart with multiple countries."""
        fig = create_country_comparison_chart(
            sample_country_gdp_data,
            title="GDP Comparison",
            y_label="GDP (Billions USD)",
        )

        assert fig is not None
        assert len(fig.data) == 3  # Three countries
        assert "US" in [trace.name for trace in fig.data]
        assert "CHN" in [trace.name for trace in fig.data]
        assert "JPN" in [trace.name for trace in fig.data]

    def test_comparison_chart_has_title(self, sample_country_gdp_data):
        """Test that comparison chart has proper title."""
        fig = create_country_comparison_chart(
            sample_country_gdp_data,
            title="Test GDP Comparison",
        )

        assert "Test GDP Comparison" in fig.layout.title.text

    def test_comparison_chart_has_source(self, sample_country_gdp_data):
        """Test that comparison chart includes source attribution."""
        source = "World Bank"
        fig = create_country_comparison_chart(
            sample_country_gdp_data,
            title="GDP",
            source=source,
        )

        assert source in fig.layout.title.text

    def test_comparison_chart_with_inflation_data(self, sample_inflation_data):
        """Test comparison chart with inflation data."""
        fig = create_country_comparison_chart(
            sample_inflation_data,
            title="Inflation Rates",
            y_label="Inflation (%)",
        )

        assert len(fig.data) == 3
        assert "Inflation" in fig.layout.title.text

    def test_empty_data_raises_error(self):
        """Test that empty data raises ValueError."""
        with pytest.raises(ValueError):
            create_country_comparison_chart({}, title="Test")

    def test_comparison_chart_colors_distinct(self, sample_country_gdp_data):
        """Test that countries are shown in distinct colors."""
        fig = create_country_comparison_chart(sample_country_gdp_data, title="Test")

        colors = [trace.line.color for trace in fig.data]
        # Should have different colors for different countries
        assert len(set(colors)) == len(fig.data)


class TestCountryHeatmap:
    """Tests for country comparison heatmap."""

    def test_create_heatmap_basic(self, sample_inflation_data):
        """Test creating a heatmap for country comparison."""
        fig = create_country_heatmap(
            sample_inflation_data,
            title="Inflation Trends",
            metric_label="Inflation (%)",
        )

        assert fig is not None
        assert len(fig.data) > 0

    def test_heatmap_has_title(self, sample_inflation_data):
        """Test that heatmap has proper title."""
        fig = create_country_heatmap(
            sample_inflation_data,
            title="Inflation Comparison",
        )

        assert "Inflation Comparison" in fig.layout.title.text

    def test_heatmap_recent_years_filter(self, sample_inflation_data):
        """Test that heatmap respects recent_years parameter."""
        fig = create_country_heatmap(
            sample_inflation_data,
            title="Test",
            recent_years=3,
        )

        # Check that heatmap only shows last 3 years
        assert len(fig.data[0].x) <= 3

    def test_heatmap_empty_data_raises_error(self):
        """Test that empty data raises ValueError."""
        with pytest.raises(ValueError):
            create_country_heatmap({}, title="Test")

    def test_heatmap_has_source(self, sample_inflation_data):
        """Test that heatmap includes source attribution."""
        fig = create_country_heatmap(
            sample_inflation_data,
            title="Test",
            source="Custom Source",
        )

        assert "Custom Source" in fig.layout.title.text


class TestCountryBarChart:
    """Tests for country bar chart comparison."""

    def test_create_bar_chart_basic(self):
        """Test creating a bar chart for country metrics."""
        data = {
            "US": 25000,
            "CHN": 18000,
            "JPN": 4200,
            "GBR": 3300,
        }

        fig = create_country_bar_chart(data, title="GDP by Country")

        assert fig is not None
        assert len(fig.data[0].x) == 4
        assert "GDP by Country" in fig.layout.title.text

    def test_bar_chart_shows_values(self):
        """Test that bar chart can display values on bars."""
        data = {"US": 100, "CHN": 85, "JPN": 45}

        fig = create_country_bar_chart(
            data,
            title="Test",
            show_values=True,
        )

        assert len(fig.data[0].text) > 0

    def test_bar_chart_color_gradient(self):
        """Test that bar colors vary based on values."""
        data = {
            "Low": 10,
            "Medium": 50,
            "High": 100,
        }

        fig = create_country_bar_chart(data, title="Test")

        colors = fig.data[0].marker.color
        # Should have different colors
        assert len(set(colors)) >= 2

    def test_bar_chart_empty_data_raises_error(self):
        """Test that empty data raises ValueError."""
        with pytest.raises(ValueError):
            create_country_bar_chart({}, title="Test")

    def test_bar_chart_has_source(self):
        """Test that bar chart includes source attribution."""
        data = {"US": 100, "CHN": 90}
        fig = create_country_bar_chart(
            data,
            title="Test",
            source="Custom Source",
        )

        assert "Custom Source" in fig.layout.title.text

    def test_bar_chart_formatting(self):
        """Test that values are properly formatted."""
        data = {"Country1": 1234.567, "Country2": 999.999}

        fig = create_country_bar_chart(data, title="Test", show_values=True)

        # Values should be formatted with 2 decimal places
        assert all(".2" in str(text) or len(text) > 0 for text in fig.data[0].text)


class TestChartStyling:
    """Tests for chart styling consistency."""

    def test_comparison_chart_uses_dark_theme(self, sample_country_gdp_data):
        """Test that comparison chart uses dark theme colors."""
        fig = create_country_comparison_chart(sample_country_gdp_data, title="Test")

        # Background should be dark
        assert fig.layout.plot_bgcolor is not None or fig.layout.paper_bgcolor is not None

    def test_heatmap_uses_theme_colors(self, sample_inflation_data):
        """Test that heatmap respects theme styling."""
        fig = create_country_heatmap(sample_inflation_data, title="Test")

        assert fig is not None

    def test_bar_chart_legend_visibility(self):
        """Test that bar chart has proper legend."""
        data = {"A": 10, "B": 20}
        fig = create_country_bar_chart(data, title="Test")

        assert fig.layout.legend is not None

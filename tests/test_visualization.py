"""Tests for visualization and chart components."""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

from src.visualization.charts import (
    create_time_series_chart,
    create_comparison_chart,
    create_metric_chart,
    create_sparkline,
)


@pytest.fixture
def sample_data():
    """Create sample time series data for testing."""
    dates = pd.date_range(start="2024-01-01", periods=48, freq="M")
    values = np.cumsum(np.random.randn(48)) + 100

    return pd.DataFrame({
        "date": dates,
        "value": values,
        "metric_2": values * 0.8,
    })


class TestTimeSeriesChart:
    """Tests for time series chart creation."""

    def test_create_time_series_chart(self, sample_data):
        """Test basic time series chart creation."""
        fig = create_time_series_chart(sample_data, title="Test Chart")

        assert fig is not None
        assert len(fig.data) > 0
        assert "Test Chart" in fig.layout.title.text

    def test_chart_with_custom_labels(self, sample_data):
        """Test chart with custom axis labels."""
        fig = create_time_series_chart(
            sample_data,
            title="Custom Chart",
            y_label="Custom Label",
        )

        assert "Custom Label" in fig.layout.yaxis.title.text

    def test_chart_with_source_attribution(self, sample_data):
        """Test that source attribution is included."""
        source = "Test Data Source"
        fig = create_time_series_chart(sample_data, title="Test", source=source)

        assert source in fig.layout.title.text

    def test_missing_date_column_raises_error(self):
        """Test that missing date column raises ValueError."""
        df = pd.DataFrame({"value": [1, 2, 3]})

        with pytest.raises(ValueError, match="date"):
            create_time_series_chart(df, title="Test")

    def test_empty_dataframe_raises_error(self):
        """Test that empty DataFrame raises ValueError."""
        df = pd.DataFrame({"date": [], "value": []})

        with pytest.raises(ValueError, match="empty"):
            create_time_series_chart(df, title="Test")


class TestComparisonChart:
    """Tests for multi-series comparison charts."""

    def test_create_comparison_chart(self, sample_data):
        """Test comparison chart with multiple series."""
        fig = create_comparison_chart(
            sample_data,
            title="Comparison Chart",
            columns=["value", "metric_2"],
        )

        assert fig is not None
        assert len(fig.data) == 2  # Should have 2 traces

    def test_comparison_with_custom_labels(self, sample_data):
        """Test comparison chart with custom labels."""
        fig = create_comparison_chart(
            sample_data,
            title="Test",
            columns=["value", "metric_2"],
            labels=["Series 1", "Series 2"],
        )

        assert fig.data[0].name == "Series 1"
        assert fig.data[1].name == "Series 2"

    def test_missing_columns_raises_error(self, sample_data):
        """Test that missing columns raises ValueError."""
        with pytest.raises(ValueError, match="missing"):
            create_comparison_chart(sample_data, title="Test", columns=["missing_col"])


class TestMetricChart:
    """Tests for metric indicator charts."""

    def test_create_metric_chart(self, sample_data):
        """Test metric chart creation."""
        fig = create_metric_chart(sample_data, title="Metric Test")

        assert fig is not None
        assert len(fig.data) > 0

    def test_metric_chart_empty_dataframe_raises_error(self):
        """Test that empty DataFrame raises ValueError."""
        df = pd.DataFrame({"value": []})

        with pytest.raises(ValueError, match="empty"):
            create_metric_chart(df, title="Test")


class TestSparkline:
    """Tests for sparkline charts."""

    def test_create_sparkline(self, sample_data):
        """Test sparkline creation."""
        fig = create_sparkline(sample_data)

        assert fig is not None
        assert len(fig.data) > 0
        assert fig.layout.height == 40  # Minimal height

    def test_sparkline_missing_column_raises_error(self):
        """Test that missing column raises ValueError."""
        df = pd.DataFrame({"other_col": [1, 2, 3]})

        with pytest.raises(ValueError, match="not found"):
            create_sparkline(df, column="missing")

    def test_sparkline_empty_dataframe_raises_error(self):
        """Test that empty DataFrame raises ValueError."""
        df = pd.DataFrame({"value": []})

        with pytest.raises(ValueError, match="empty"):
            create_sparkline(df)


class TestChartStyling:
    """Tests for chart styling and theme consistency."""

    def test_dark_theme_colors(self, sample_data):
        """Test that charts use dark theme colors."""
        fig = create_time_series_chart(sample_data, title="Theme Test")

        # Check that dark background colors are used
        assert fig.layout.paper_bgcolor == "#1a1f29"  # Dark navy
        assert fig.layout.plot_bgcolor == "#0f1419"  # Darker navy

    def test_chart_has_proper_margins(self, sample_data):
        """Test that charts have proper margins."""
        fig = create_time_series_chart(sample_data, title="Margin Test")

        assert fig.layout.margin.l > 0  # Left margin
        assert fig.layout.margin.b > 0  # Bottom margin

    def test_legend_configuration(self, sample_data):
        """Test that legend is properly configured."""
        fig = create_time_series_chart(sample_data, title="Legend Test")

        assert fig.layout.showlegend is not False

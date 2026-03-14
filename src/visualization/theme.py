"""Theme configuration for dark finance dashboard aesthetic.

Provides:
- Color scheme (dark background, accent colors)
- Layout settings (minimal gridlines, font sizes)
- Consistent styling across all charts
"""

# Dark Finance Dashboard Color Scheme
COLORS = {
    # Background
    "background": "#0f1419",  # Dark navy
    "paper": "#1a1f29",       # Slightly lighter navy
    "grid": "#2d333f",        # Subtle gridlines
    
    # Accent colors
    "primary": "#00d4ff",     # Cyan blue
    "success": "#00ff88",     # Bright green
    "danger": "#ff3860",      # Red
    "warning": "#ffb86c",     # Orange
    
    # Text
    "text": "#e8eef2",        # Light gray
    "text_muted": "#8b95a7",  # Muted gray
    
    # Data series
    "series_1": "#00d4ff",    # Cyan
    "series_2": "#00ff88",    # Green
    "series_3": "#ff3860",    # Red
    "series_4": "#ffb86c",    # Orange
    "series_5": "#8b5cf6",    # Purple
}

# Font settings
FONTS = {
    "family": "Arial, sans-serif",
    "size_title": 14,
    "size_label": 11,
    "size_annotation": 10,
}

# Layout settings
LAYOUT_CONFIG = {
    "margin": {"l": 60, "r": 40, "t": 50, "b": 50},
    "hovermode": "x unified",
    "plot_bgcolor": COLORS["background"],
    "paper_bgcolor": COLORS["paper"],
    "font": {"family": FONTS["family"], "color": COLORS["text"]},
    "showlegend": True,
    "legend": {
        "x": 0.01,
        "y": 0.99,
        "bgcolor": "rgba(26, 31, 41, 0.8)",
        "bordercolor": COLORS["grid"],
        "borderwidth": 1,
    },
}

# Grid configuration
GRID_CONFIG = {
    "showgrid": True,
    "gridwidth": 1,
    "gridcolor": COLORS["grid"],
    "zeroline": False,
}


def get_layout_template():
    """Get the base layout template for all charts.

    Returns:
        dict: Base layout configuration
    """
    return {
        "paper_bgcolor": COLORS["paper"],
        "plot_bgcolor": COLORS["background"],
        "font": {"family": FONTS["family"], "color": COLORS["text"]},
        "xaxis": GRID_CONFIG,
        "yaxis": GRID_CONFIG,
        "hovermode": "x unified",
        "margin": LAYOUT_CONFIG["margin"],
        "legend": LAYOUT_CONFIG["legend"],
    }


def get_line_style(series_index: int = 0) -> dict:
    """Get consistent line styling for a data series.

    Args:
        series_index: Index of the series (0-4) for color selection

    Returns:
        dict: Line style configuration
    """
    series_colors = [
        COLORS["series_1"],
        COLORS["series_2"],
        COLORS["series_3"],
        COLORS["series_4"],
        COLORS["series_5"],
    ]
    color = series_colors[series_index % len(series_colors)]

    return {
        "color": color,
        "width": 2,
        "dash": "solid",
    }

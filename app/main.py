"""Main entry point for Economic Monitor Streamlit app.

This module delegates to the refactored application structure.
See src/controllers/main.py for the actual application code.
"""

import streamlit as st
from src.controllers.main import build_dashboard

# Configure Streamlit page FIRST
st.set_page_config(
    page_title="Economic Monitor",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom styling
st.markdown("""
    <style>
    [theme]
    primaryColor = "#00d4ff"
    backgroundColor = "#0f1419"
    secondaryBackgroundColor = "#1a1f29"
    textColor = "#e8eef2"
    font = "sans serif"
    </style>
    """, unsafe_allow_html=True
)

st.title("📊 Global Economic Monitor")

# Build the dashboard
build_dashboard()
# System Architecture

Architecture Type

Simple analytics dashboard.

Stack:

Frontend
Streamlit

Backend
Python data services

Data sources
External APIs


Layers

1 Data Layer

Fetch economic data from APIs.

Modules:

data_fetcher.py
economic_api.py


2 Processing Layer

Transform raw data to structured format.

Responsibilities:

clean data
align time series
calculate derived indicators


3 Visualization Layer

Charts and UI.

Modules:

charts.py
layout.py


4 App Controller

Main entry point:

main.py


Flow

API -> Fetch -> Clean -> Store DataFrame -> Render Chart
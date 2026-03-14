# Development Rules

Always write modular code.

Each module should have a single responsibility.


Example

data_fetcher.py

Responsible for retrieving data from APIs.


charts.py

Responsible for rendering Plotly charts.


Never mix:

data retrieval
visualization
UI layout


Error Handling

Handle API failures gracefully.

Retry logic for HTTP calls.


Testing

Functions must be deterministic and testable.
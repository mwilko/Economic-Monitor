# Copilot Agent Development Instructions

You are building an Economic Monitor application.

Follow specification-driven development.

DO NOT invent features outside the specification.

Process:
1. Read specs in /specs
2. Review roadmap in /tasks
3. Implement one task at a time
4. Write clean modular Python code
5. Prefer small testable functions

Coding principles:

- Python 3.11
- Modular architecture
- Typed functions
- Separation between:
  - data ingestion
  - transformation
  - visualization
- Avoid monolithic files

Preferred stack:

Frontend:
Streamlit

Data:
Pandas
Requests

Visualization:
Plotly

APIs:
FRED
World Bank
OECD

Caching:
Streamlit cache or Redis

Performance rules:

- API calls must be cached
- Avoid repeated HTTP requests
- Use vectorized pandas operations

Visualization rules:

Charts must include:

title
axis labels
source label

Style:

Dark finance dashboard aesthetic
Minimal but professional

Deliver incremental commits aligned with tasks.
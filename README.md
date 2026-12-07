# Aircraft Maintenance BI Pipeline

An end-to-end business intelligence project for aircraft maintenance data: synthetic data generation, an ETL pipeline with validation, a SQL star-schema warehouse, SQL analysis, and an interactive Plotly Dash dashboard.

## Dashboard

![Dashboard](docs/dashboard.png)

## Architecture

Data sources (CSV) -> ETL pipeline (extract, clean, transform, validate) -> SQLite data warehouse (star schema) -> SQL analysis and Dash dashboard

## Tech stack

Python, Pandas, NumPy, SQL (SQLite), SQLAlchemy, Plotly, Dash, pytest, Git

## Project structure

- `data/generate_data.py` - generates synthetic aircraft and maintenance data with deliberate quality problems
- `etl/etl.py` - ETL pipeline with logging and validation checks
- `sql/queries.sql` - analysis queries (joins, CTEs, window functions)
- `sql/run_queries.py` - runs the queries and prints the results
- `app/` - dashboard (`app.py`) and testable calculation logic (`metrics.py`)
- `tests/` - unit tests
- `docs/` - screenshots and saved SQL results

## Data quality handling

The generated data contains duplicate rows, missing costs, and negative or extreme cost values. The ETL pipeline removes duplicates, sets invalid costs to missing, fills them with the median cost of the same task type, flags imputed rows, and validates the data before loading.

## How to run

1. Create the environment and install packages:
   `python3 -m venv .venv`, then `source .venv/bin/activate`, then `pip install -r requirements.txt`
2. Generate the data: `python data/generate_data.py`
3. Run the ETL pipeline: `python etl/etl.py`
4. Run the SQL analysis: `python sql/run_queries.py`
5. Run the tests: `python -m pytest -q`
6. Start the dashboard: `python -m app.app` and open http://127.0.0.1:8050

## SQL results

Saved output of all queries: [docs/sql_results.txt](docs/sql_results.txt)

## KPIs

- Total maintenance cost
- Number of maintenance events
- Cost per flight hour
- Overhaul share of all events

## Next steps

- Dockerize the project
- Add a failure prediction model
- Add a time-series forecast

## Author

Harshith Yarramreddy

## Run with Docker

1. `docker build -t maintenance-bi .`
2. `docker run -p 8050:8050 maintenance-bi`
3. Open http://127.0.0.1:8050

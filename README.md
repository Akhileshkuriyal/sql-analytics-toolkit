# SQL Analytics Toolkit

[![Tests](https://github.com/Akhileshkuriyal/sql-analytics-toolkit/actions/workflows/tests.yml/badge.svg)](https://github.com/Akhileshkuriyal/sql-analytics-toolkit/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A practical Python toolkit for profiling SQLite databases, identifying data-quality issues, inspecting SQL query plans, and generating portable reports. It includes a realistic sample sales database and an optional Streamlit dashboard.

## What it does

- **Database profiling:** list tables, inspect columns and data types, and calculate row counts, nulls, distinct values, and numeric ranges.
- **Data-quality checks:** find missing values, duplicate records, primary-key problems, and foreign-key violations.
- **SQL query analysis:** inspect read-only SELECT queries with SQLite's `EXPLAIN QUERY PLAN`.
- **Reports:** export profile and quality results as JSON.
- **Dashboard:** explore the sample or your own SQLite database in a Streamlit interface.
- **CLI:** run common analysis tasks from the terminal.

The core toolkit uses Python's standard library. Streamlit and pandas are only needed for the optional dashboard.

## Quick start

Requires Python 3.10 or newer.

```bash
git clone https://github.com/Akhileshkuriyal/sql-analytics-toolkit.git
cd sql-analytics-toolkit
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e ".[dev,dashboard]"
```

Create the sample database:

```bash
sql-analytics sample-db --output data/sample_database.db
```

Profile it and run quality checks:

```bash
sql-analytics profile data/sample_database.db
sql-analytics quality data/sample_database.db
sql-analytics analyze data/sample_database.db "SELECT customer_id, COUNT(*) AS orders FROM orders GROUP BY customer_id"
sql-analytics report data/sample_database.db --output reports/database_report.json
```

Launch the dashboard:

```bash
streamlit run dashboard/app.py
```

The dashboard creates the sample database on first launch if the default database file does not exist. You can also enter a path to another SQLite database.

## Python usage

```python
from sql_analytics_toolkit import profile_database, run_quality_checks
from sql_analytics_toolkit.sample_data import create_sample_database

database_path = create_sample_database("data/sample_database.db")
profile = profile_database(database_path)
quality = run_quality_checks(database_path)

print(profile["database"])
print(quality["summary"])
```

Inspect a query plan:

```python
from sql_analytics_toolkit import analyze_query

result = analyze_query(
    "data/sample_database.db",
    "SELECT * FROM orders WHERE customer_id = 1",
)
for step in result["plan"]:
    print(step["detail"])
```

## Project layout

```text
src/sql_analytics_toolkit/   Reusable Python package
dashboard/                   Streamlit dashboard
data/                        Sample-data documentation
examples/                    Small usage examples
tests/                       Automated tests
.github/workflows/           CI workflow
```

## Safety and scope

- Query-plan analysis accepts a single read-only `SELECT` or `WITH` statement.
- The connector supports SQLite database files; it does not connect to production databases or external services.
- Quality checks are diagnostic. They report issues and do not modify source data.
- The sample sales data is synthetic and contains no real customer information.
- Query plans describe how SQLite intends to execute a statement; they are not a benchmark of actual runtime performance.

## Development

```bash
python3 -m pip install -e ".[dev]"
pytest
ruff check .
```

## License

MIT. See [LICENSE](LICENSE).

"""Create and inspect the synthetic sales database."""

from sql_analytics_toolkit import analyze_query, profile_database, run_quality_checks
from sql_analytics_toolkit.sample_data import create_sample_database

db = create_sample_database("data/sample_database.db")
print(profile_database(db))
print(run_quality_checks(db))
print(analyze_query(db, "SELECT * FROM orders WHERE customer_id = ?", (1,)))

import json
import sqlite3
import pytest
from sql_analytics_toolkit import (analyze_query, generate_database_report,
    profile_database, run_quality_checks, save_report)
from sql_analytics_toolkit.sample_data import create_sample_database


@pytest.fixture
def database(tmp_path):
    return create_sample_database(tmp_path / "sample.db")


def test_profile(database):
    result = profile_database(database)
    assert result["table_count"] == 4
    assert result["total_rows"] == 23
    customers = next(t for t in result["tables"] if t["name"] == "customers")
    email = next(c for c in customers["columns"] if c["name"] == "email")
    assert email["null_count"] == 1


def test_quality_finds_nulls(database):
    result = run_quality_checks(database)
    assert result["summary"]["status"] == "issues_found"
    assert any(i["check"] == "null_values" and i["column"] == "city" for i in result["issues"])


def test_query_plan_uses_index(database):
    result = analyze_query(database, "SELECT * FROM orders WHERE customer_id = ?", (1,))
    assert result["plan_steps"] > 0
    assert any("idx_orders_customer_id" in p["detail"] for p in result["plan"])


@pytest.mark.parametrize("query", ["", "DELETE FROM orders", "DROP TABLE orders", "SELECT 1; SELECT 2"])
def test_rejects_non_read_queries(database, query):
    with pytest.raises(ValueError):
        analyze_query(database, query)


def test_json_report(database, tmp_path):
    report = generate_database_report(database)
    path = save_report(report, tmp_path / "reports" / "report.json")
    assert json.loads(path.read_text())["profile"]["table_count"] == 4


def test_missing_database(tmp_path):
    with pytest.raises(FileNotFoundError):
        profile_database(tmp_path / "absent.db")


def test_duplicate_rows_are_detected(tmp_path):
    path = tmp_path / "dupes.db"
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE events (kind TEXT, day TEXT)")
    con.executemany("INSERT INTO events VALUES (?,?)", [("click","today"),("click","today")])
    con.commit()
    con.close()
    assert any(i["check"] == "duplicate_rows" for i in run_quality_checks(path)["issues"])

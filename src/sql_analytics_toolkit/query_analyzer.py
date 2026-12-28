"""Read-only SQLite query-plan analysis."""

from pathlib import Path
from typing import Any
import sqlite3
from .connector import connect_database


def _validate_query(query: str) -> str:
    statement = query.strip()
    if not statement:
        raise ValueError("SQL query cannot be empty.")
    if ";" in statement.rstrip(";"):
        raise ValueError("Only one SQL statement is supported.")
    statement = statement.rstrip(";").strip()
    if statement.split(None, 1)[0].upper() not in {"SELECT", "WITH"}:
        raise ValueError("Only read-only SELECT or WITH queries can be analysed.")
    return statement


def analyze_query(database: str | Path, query: str,
                  parameters: tuple[Any, ...] = ()) -> dict[str, Any]:
    statement = _validate_query(query)
    connection = connect_database(database)
    try:
        rows = connection.execute("EXPLAIN QUERY PLAN " + statement, parameters).fetchall()
        plan = [{"id": int(r["id"]), "parent": int(r["parent"]),
                 "detail": str(r["detail"])} for r in rows]
        return {"database": str(Path(database).expanduser()), "query": statement,
                "plan_steps": len(plan), "plan": plan}
    except sqlite3.Error as exc:
        raise ValueError(f"SQLite could not analyse the query: {exc}") from exc
    finally:
        connection.close()

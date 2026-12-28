"""Database and column profiling."""

from pathlib import Path
from typing import Any
from .connector import connect_database, list_tables, quote_identifier, table_columns


def profile_database(database: str | Path) -> dict[str, Any]:
    connection = connect_database(database)
    try:
        tables = []
        for table in list_tables(connection):
            table_sql = quote_identifier(table)
            columns = []
            row_count = int(connection.execute(f"SELECT COUNT(*) FROM {table_sql}").fetchone()[0])
            for column in table_columns(connection, table):
                name = str(column["name"])
                col_sql = quote_identifier(name)
                stats = connection.execute(
                    f"SELECT COUNT(*) AS total, COUNT({col_sql}) AS populated, "
                    f"COUNT(DISTINCT {col_sql}) AS distinct_values, "
                    f"MIN({col_sql}) AS minimum, MAX({col_sql}) AS maximum FROM {table_sql}"
                ).fetchone()
                columns.append({
                    **column, "total_rows": int(stats["total"]),
                    "non_null_count": int(stats["populated"]),
                    "null_count": int(stats["total"] - stats["populated"]),
                    "distinct_count": int(stats["distinct_values"]),
                    "minimum": stats["minimum"], "maximum": stats["maximum"],
                })
            tables.append({"name": table, "row_count": row_count,
                           "column_count": len(columns), "columns": columns})
        return {"database": str(Path(database).expanduser()), "table_count": len(tables),
                "total_rows": sum(t["row_count"] for t in tables), "tables": tables}
    finally:
        connection.close()

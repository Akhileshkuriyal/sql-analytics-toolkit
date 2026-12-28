"""Non-destructive data-quality checks."""

from pathlib import Path
from typing import Any
from .connector import connect_database, foreign_key_violations, list_tables, quote_identifier, table_columns


def run_quality_checks(database: str | Path) -> dict[str, Any]:
    connection = connect_database(database)
    issues = []
    try:
        tables = list_tables(connection)
        for table in tables:
            table_sql = quote_identifier(table)
            columns = table_columns(connection, table)
            for column in columns:
                name = str(column["name"])
                if column["not_null"] or column["primary_key_position"]:
                    continue
                count = int(connection.execute(
                    f"SELECT COUNT(*) FROM {table_sql} WHERE {quote_identifier(name)} IS NULL"
                ).fetchone()[0])
                if count:
                    issues.append({"table": table, "check": "null_values", "column": name, "count": count})
            pk = sorted((c for c in columns if c["primary_key_position"]),
                        key=lambda c: int(c["primary_key_position"]))
            if pk:
                keys = [quote_identifier(str(c["name"])) for c in pk]
                expr = ", ".join(keys)
                nulls = int(connection.execute(
                    f"SELECT COUNT(*) FROM {table_sql} WHERE " + " OR ".join(f"{k} IS NULL" for k in keys)
                ).fetchone()[0])
                duplicates = int(connection.execute(
                    f"SELECT COUNT(*) FROM (SELECT {expr} FROM {table_sql} "
                    f"GROUP BY {expr} HAVING COUNT(*) > 1)"
                ).fetchone()[0])
                if nulls:
                    issues.append({"table": table, "check": "null_primary_key", "count": nulls})
                if duplicates:
                    issues.append({"table": table, "check": "duplicate_primary_key", "count": duplicates})
            total = int(connection.execute(f"SELECT COUNT(*) FROM {table_sql}").fetchone()[0])
            distinct = int(connection.execute(
                f"SELECT COUNT(*) FROM (SELECT DISTINCT * FROM {table_sql})"
            ).fetchone()[0])
            if total > distinct:
                issues.append({"table": table, "check": "duplicate_rows", "count": total-distinct})
        for item in foreign_key_violations(connection):
            issues.append({"table": item["table"], "check": "foreign_key_violation",
                           "rowid": item["rowid"], "parent_table": item["parent"], "count": 1})
        return {"database": str(Path(database).expanduser()), "issue_count": len(issues),
                "summary": {"tables_checked": len(tables),
                            "checks_with_findings": len({i["check"] for i in issues}),
                            "status": "passed" if not issues else "issues_found"},
                "issues": issues}
    finally:
        connection.close()

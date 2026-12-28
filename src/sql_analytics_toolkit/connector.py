"""Safe SQLite connection and metadata helpers."""

from pathlib import Path
import sqlite3


def connect_database(database: str | Path, *, read_only: bool = True) -> sqlite3.Connection:
    path = Path(database).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"SQLite database not found: {path}")
    if read_only:
        connection = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
    else:
        connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def quote_identifier(value: str) -> str:
    return '"' + value.replace('"', '""') + '"'


def list_tables(connection: sqlite3.Connection) -> list[str]:
    rows = connection.execute(
        "SELECT name FROM sqlite_master WHERE type='table' "
        "AND name NOT LIKE 'sqlite_%' ORDER BY name"
    ).fetchall()
    return [str(row["name"]) for row in rows]


def table_columns(connection: sqlite3.Connection, table: str) -> list[dict[str, object]]:
    rows = connection.execute(f"PRAGMA table_info({quote_identifier(table)})").fetchall()
    return [{
        "name": row["name"], "type": row["type"], "not_null": bool(row["notnull"]),
        "default": row["dflt_value"], "primary_key_position": int(row["pk"])
    } for row in rows]


def foreign_key_violations(connection: sqlite3.Connection) -> list[dict[str, object]]:
    return [dict(row) for row in connection.execute("PRAGMA foreign_key_check").fetchall()]

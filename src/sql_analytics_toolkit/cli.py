"""Command-line interface."""

import argparse
import json
import sys
from typing import Sequence
from .profiler import profile_database
from .quality import run_quality_checks
from .query_analyzer import analyze_query
from .reports import generate_database_report, save_report
from .sample_data import create_sample_database


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sql-analytics",
        description="Profile SQLite databases and inspect data quality and query plans.")
    commands = parser.add_subparsers(dest="command", required=True)
    sample = commands.add_parser("sample-db", help="Create synthetic sales data")
    sample.add_argument("--output", default="data/sample_database.db")
    for name in ("profile", "quality", "report"):
        child = commands.add_parser(name)
        child.add_argument("database")
        if name == "report":
            child.add_argument("--output", default="reports/database_report.json")
    query = commands.add_parser("analyze")
    query.add_argument("database")
    query.add_argument("query")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "sample-db":
            print(f"Sample database created: {create_sample_database(args.output)}")
            return 0
        if args.command == "profile":
            result = profile_database(args.database)
        elif args.command == "quality":
            result = run_quality_checks(args.database)
        elif args.command == "analyze":
            result = analyze_query(args.database, args.query)
        else:
            result = generate_database_report(args.database)
            path = save_report(result, args.output)
            print(f"Report saved: {path}")
            return 0
        print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
        if args.command == "quality" and result["summary"]["status"] != "passed":
            return 1
        return 0
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

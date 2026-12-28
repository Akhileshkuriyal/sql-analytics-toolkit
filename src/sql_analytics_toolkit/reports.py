"""Combined reports and JSON export."""

import json
from pathlib import Path
from typing import Any
from .profiler import profile_database
from .quality import run_quality_checks


def generate_database_report(database: str | Path) -> dict[str, Any]:
    return {"report_version": "1.0", "profile": profile_database(database),
            "quality": run_quality_checks(database)}


def save_report(report: dict[str, Any], output: str | Path) -> Path:
    destination = Path(output).expanduser()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=2, ensure_ascii=False, default=str) + "\n",
                           encoding="utf-8")
    return destination

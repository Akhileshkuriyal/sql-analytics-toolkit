"""SQLite database profiling and analysis utilities."""

from .profiler import profile_database
from .quality import run_quality_checks
from .query_analyzer import analyze_query
from .reports import generate_database_report, save_report

__version__ = "0.1.0"
__all__ = ["profile_database", "run_quality_checks", "analyze_query", "generate_database_report", "save_report"]

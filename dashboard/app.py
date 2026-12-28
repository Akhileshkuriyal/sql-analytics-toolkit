"""Streamlit dashboard for exploring SQLite databases."""

from pathlib import Path
import sys
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from sql_analytics_toolkit.profiler import profile_database
from sql_analytics_toolkit.quality import run_quality_checks
from sql_analytics_toolkit.query_analyzer import analyze_query
from sql_analytics_toolkit.sample_data import create_sample_database

st.set_page_config(page_title="SQL Analytics Toolkit", page_icon="📊", layout="wide")
st.title("SQL Analytics Toolkit")
st.caption("Database profiling · Data quality · SQL query plans")
sample = ROOT / "data" / "sample_database.db"
if not sample.exists():
    create_sample_database(sample)
db = Path(st.sidebar.text_input("SQLite database path", str(sample))).expanduser()
if not db.is_file():
    st.error("Database file not found.")
    st.stop()
try:
    profile = profile_database(db)
    quality = run_quality_checks(db)
except (OSError, ValueError) as exc:
    st.error(str(exc))
    st.stop()
a, b, c = st.columns(3)
a.metric("Tables", profile["table_count"])
b.metric("Rows", profile["total_rows"])
c.metric("Quality findings", quality["issue_count"])
tab1, tab2, tab3 = st.tabs(["Profile", "Data quality", "Query plan"])
with tab1:
    names = [t["name"] for t in profile["tables"]]
    if names:
        name = st.selectbox("Table", names)
        table = next(t for t in profile["tables"] if t["name"] == name)
        st.write(f"{table['row_count']:,} rows · {table['column_count']} columns")
        st.dataframe(pd.DataFrame(table["columns"]), use_container_width=True, hide_index=True)
    else:
        st.info("No user tables found.")
with tab2:
    if quality["issues"]:
        st.warning(f"{quality['issue_count']} finding(s)")
        st.dataframe(pd.DataFrame(quality["issues"]), use_container_width=True, hide_index=True)
    else:
        st.success("No issues found by the configured checks.")
with tab3:
    sql = st.text_area("Read-only SQL", "SELECT customer_id, COUNT(*) AS orders FROM orders GROUP BY customer_id")
    if st.button("Analyse query"):
        try:
            result = analyze_query(db, sql)
            st.dataframe(pd.DataFrame(result["plan"]), use_container_width=True, hide_index=True)
            st.caption("SQLite query plan, not a runtime benchmark.")
        except ValueError as exc:
            st.error(str(exc))

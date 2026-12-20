"""Every business-question query must run on the built database and return rows."""
from pathlib import Path

import subprocess
import sys

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
QUERIES = sorted((ROOT / "sql").glob("q*.sql"))


def test_all_eight_questions_have_a_query():
    assert [q.name.split("_")[0] for q in QUERIES] == [f"q{i}" for i in range(1, 9)]


@pytest.fixture(scope="session")
def con():
    db = ROOT / "shop.duckdb"
    if not db.exists():
        # Build it rather than skip, so a fresh checkout can't pass without running anything.
        subprocess.run([sys.executable, "build_db.py"], cwd=ROOT, check=True)
    with duckdb.connect(str(db), read_only=True) as c:
        yield c


@pytest.mark.parametrize("query", QUERIES, ids=lambda p: p.stem)
def test_query_returns_rows(con, query):
    sql = query.read_text(encoding="utf-8")
    params = {k: v for k, v in {"from_year": 2019, "to_year": 2023}.items() if f"${k}" in sql}
    df = con.execute(sql, params).df()
    assert len(df) > 0


def test_revenue_by_year_matches_readme(con):
    rows = con.execute(
        "SELECT year(order_date) y, SUM(sale_price) r FROM fact_order_items "
        "WHERE is_valid_sale AND year(order_date) IN (2019, 2023) GROUP BY 1 ORDER BY 1"
    ).fetchall()
    revenue = dict(rows)
    assert round(revenue[2019] / 1e6, 2) == 0.17
    assert round(revenue[2023] / 1e6, 2) == 3.84

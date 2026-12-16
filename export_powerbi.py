"""Optional: export the star schema as CSV files for Power BI.

Run after build_db.py:  python export_powerbi.py
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).parent
OUT = ROOT / "powerbi"

TABLES = {
    # 1/0 is easier to filter in DAX than true/false text from a CSV
    "fact_order_items": "SELECT * REPLACE (is_valid_sale::INT AS is_valid_sale) FROM fact_order_items",
    "dim_customers": "SELECT * FROM dim_customers",
    "dim_products": "SELECT * FROM dim_products",
    # Power BI needs one row per day, with no gaps, for year-over-year formulas
    "dim_date": """
        SELECT d::DATE AS date, year(d) AS year, month(d) AS month,
               strftime(d, '%Y-%m') AS year_month
        FROM range(DATE '2019-01-01', DATE '2024-01-01', INTERVAL 1 DAY) AS t(d)""",
}

OUT.mkdir(exist_ok=True)
with duckdb.connect(str(ROOT / "shop.duckdb"), read_only=True) as con:
    for name, sql in TABLES.items():
        df = con.execute(sql).df()
        df.to_csv(OUT / f"{name}.csv", index=False, encoding="utf-8", date_format="%Y-%m-%d")
        print(f"{name}.csv: {len(df):,} rows")

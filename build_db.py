"""Step 1: load the raw CSVs into DuckDB, build the star schema, check it.

Run:  python build_db.py
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).parent
DB_PATH = ROOT / "shop.duckdb"
RAW_TABLES = ["users", "products", "orders", "order_items"]

# Each check counts bad rows, so the expected answer is always 0.
CHECKS = {
    "duplicate order items": """
        SELECT COUNT(*) - COUNT(DISTINCT order_item_id) FROM fact_order_items""",
    "items lost in the join to orders": """
        SELECT (SELECT COUNT(*) FROM raw_order_items i JOIN raw_orders o USING (order_id)
                WHERE o.created_at < '2024-01-01')
             - (SELECT COUNT(*) FROM fact_order_items)
             + (SELECT COUNT(*) FROM raw_order_items
                WHERE order_id NOT IN (SELECT order_id FROM raw_orders))""",
    "items with an unknown customer": """
        SELECT COUNT(*) FROM fact_order_items
        WHERE customer_id NOT IN (SELECT customer_id FROM dim_customers)""",
    "items with an unknown product": """
        SELECT COUNT(*) FROM fact_order_items
        WHERE product_id NOT IN (SELECT product_id FROM dim_products)""",
    "missing or non-positive prices": """
        SELECT COUNT(*) FROM fact_order_items
        WHERE sale_price IS NULL OR sale_price <= 0""",
    "countries still under a local spelling": """
        SELECT COUNT(*) FROM dim_customers
        WHERE country IN ('España', 'Deutschland', 'Brasil')""",
}


def main():
    con = duckdb.connect(str(DB_PATH))
    # Timestamps are in UTC. Without this, dates would depend on the laptop's timezone.
    con.execute("SET TimeZone = 'UTC'")

    for name in RAW_TABLES:
        # sample_size = -1 reads the whole file before choosing column types.
        # By default DuckDB samples the first ~20k rows; in orders.csv those are
        # all gender "F", which it mistakes for a boolean (F = false).
        path = ROOT / "data" / "raw" / f"{name}.csv"
        con.execute(
            f"CREATE OR REPLACE TABLE raw_{name} AS "
            "SELECT * FROM read_csv(?, header = true, sample_size = -1)",
            [str(path)],
        )
        rows = con.execute(f"SELECT COUNT(*) FROM raw_{name}").fetchone()[0]
        print(f"loaded raw_{name}: {rows:,} rows")

    con.execute((ROOT / "sql" / "00_model.sql").read_text(encoding="utf-8"))

    failed = False
    for name, sql in CHECKS.items():
        bad_rows = con.execute(sql).fetchone()[0]
        print(f"{'PASS' if bad_rows == 0 else 'FAIL'}  {name}: {bad_rows}")
        failed = failed or bad_rows != 0

    con.close()
    if failed:
        raise SystemExit("Data quality checks failed.")
    print(f"Database ready: {DB_PATH.name}")


if __name__ == "__main__":
    main()

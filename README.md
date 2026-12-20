# Online Shop Analytics

[![ci](https://github.com/xylona666/E-Commerce-Business-Analys/actions/workflows/ci.yml/badge.svg)](https://github.com/xylona666/E-Commerce-Business-Analys/actions/workflows/ci.yml)

A small end-to-end analytics project: raw CSV files → SQL data model → interactive dashboard.
It answers eight business questions about an online clothing shop, using 180K order items from 2019 to 2023.

**Tech stack:** SQL (DuckDB) · Python · pandas · Streamlit · Plotly · Power BI · pytest · GitHub Actions

![Overview tab](docs/dashboard.png)

![Customers tab](docs/dashboard-customers.png)

## Run it

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt   # app + pytest
python build_db.py        # loads the CSVs, builds the tables, checks the data
streamlit run app.py      # opens the dashboard
pytest -q                 # every query runs and returns rows
```

## What I found

| Question | Answer |
|---|---|
| 1. How is revenue growing? | $0.17M in 2019 to $3.84M in 2023. Average item price stayed at $59–60, so growth came from more orders, not higher prices. |
| 2. Which countries bring in revenue? | China (34%), the United States (23%) and Brazil (14%) make up 71%. |
| 3. Which categories earn the most? | Outerwear & Coats ($907K, 55.5% margin) and Jeans ($878K, but only 46.5% margin). |
| 4. Are customers coming back? | Returning buyers rose from 4.7% of buyers in 2020 to 20.3% in 2023. |
| 5. Are some channels better? | No. Every channel brings in about $120–122 per customer. |
| 6. Which categories get returned most? | Returns are high everywhere (28.5% overall). The gaps between categories are not statistically significant (chi-square 21.2, 25 degrees of freedom, p > 0.05). |
| 7. Do new customers buy again within 180 days? | 13.5% do overall. The rate rose from 8.1% for customers who joined in Q1 2019 to 21.0% for Q2 2023. |
| 8. Which customer groups matter most? | Repeat buyers are 30% of customers but 50% of revenue. Half of them had not ordered in the last 180 days of 2023, which makes them a good target for a win-back campaign. |

## How it works

```
data/raw/*.csv ──build_db.py──> shop.duckdb ──sql/q1..q8──> app.py
   4 files       + 00_model.sql   star schema                dashboard
```

| File | Job |
|---|---|
| `build_db.py` | Loads the CSVs, builds the model, runs 6 data quality checks |
| `sql/00_model.sql` | Cleaning rules and the star schema: one fact table, two dimension tables |
| `sql/q1…q8` | One query per business question |
| `app.py` | Runs the queries and draws the charts, in three tabs: Overview, Products, Customers |
| `tests/` | Runs all eight queries against the built database; CI rebuilds the database on every push |
| `export_powerbi.py` | Optional: exports the star schema as CSV files for Power BI |

## Data issues and decisions

- **Duplicate countries.** Spain and Germany each appear under two spellings. I merged them, and renamed Brasil to Brazil.
- **Unreliable timestamps.** About 20% of order items "ship" before they were created. I use the date from the orders table, where this never happens.
- **Partial year.** January 2024 has only 17 days of data, so the analysis stops at the end of 2023.
- **Wrong type detection.** DuckDB guessed that `gender` was a boolean, because its sample of `orders.csv` contained only "F". I made it read the whole file before choosing types.
- **Revenue** excludes cancelled and returned items. It includes orders still processing or shipped.
- **Return rate** is returned items divided by delivered items (Complete + Returned). The chart shows a 95% margin of error for each category.
- **180-day repeat rate** gives every customer the same amount of time. Customers who joined after June 2023 are left out, because their 180 days are not over.

## Limitations

The data is synthetic, so the findings show the method and are not facts about a real market.
The data also has no marketing costs, so it cannot show which channel is most profitable.

## Credits

The data is theLook eCommerce, a public dataset by Google/Looker. The CSV copies and some of the
business questions come from an existing open-source project (MIT License, see `data/LICENSE`).

"""Step 2: the dashboard. It runs the SQL files and draws the results.

Run:  streamlit run app.py
"""
from pathlib import Path

import duckdb
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).parent
DB_PATH = ROOT / "shop.duckdb"
FIRST_YEAR, LAST_YEAR = 2019, 2023
BLUE, ORANGE, GREY = "#257de0", "#f47230", "#666666"


# ---------- Helpers ----------
@st.cache_data
def run_query(file_name, from_year, to_year):
    """Run one SQL file for the chosen years and return a DataFrame."""
    sql = (ROOT / "sql" / file_name).read_text(encoding="utf-8")
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        return con.execute(sql, {"from_year": from_year, "to_year": to_year}).df()


def get_kpis(from_year, to_year):
    """The four headline numbers for a period."""
    trend = run_query("q1_revenue_trend.sql", from_year, to_year)
    returns = run_query("q6_return_rate.sql", from_year, to_year)
    revenue, orders = trend["revenue"].sum(), trend["orders"].sum()
    return {
        "revenue": revenue,
        "orders": orders,
        "order_value": revenue / orders,
        "return_rate": 100 * returns["returned_items"].sum() / returns["delivered_items"].sum(),
    }


def bar_chart(df, value, label, text_format, hover):
    """Horizontal bar chart, largest value on top."""
    fig = px.bar(df.sort_values(value), x=value, y=label, orientation="h",
                 text=value, hover_data=hover)
    fig.update_traces(marker_color=BLUE, texttemplate=text_format)
    fig.update_xaxes(visible=False)
    return fig


def column_chart(df, x, y, hover):
    """Vertical bar chart of percentages over time."""
    fig = px.bar(df, x=x, y=y, text=y, hover_data=hover)
    fig.update_traces(marker_color=BLUE, texttemplate="%{y:.0f}%")
    fig.update_xaxes(type="category", title=None)
    fig.update_yaxes(visible=False)
    return fig


def card(title, takeaway, fig, df, file_name, height=340):
    """One white card: question, answer, chart, then the data and SQL."""
    fig.update_traces(textposition="outside", cliponaxis=False, selector={"type": "bar"})
    fig.update_layout(
        height=height, margin=dict(l=0, r=45, t=25, b=0), yaxis_title=None, bargap=0.45, bargroupgap=0.04,
        barcornerradius=4, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    )
    with st.container(border=True, key=f"card_{file_name[:2]}"):
        st.markdown(f"##### {title}")
        st.markdown(takeaway)
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        with st.expander("Data and SQL"):
            st.dataframe(df, hide_index=True)
            st.code((ROOT / "sql" / file_name).read_text(encoding="utf-8"), language="sql")


# ---------- Page setup and year filter ----------
st.set_page_config(page_title="Online Shop Analytics", page_icon="🛍️", layout="wide")
st.html("""<style>
    .block-container {padding-top: 3rem; max-width: 1250px;}
    [class*="st-key-card_"], [data-testid="stMetric"] {background: white;}
</style>""")

if not DB_PATH.exists():
    st.error("Database not found. Run `python build_db.py` first.")
    st.stop()

title_col, filter_col = st.columns([1, 1], vertical_alignment="bottom")
title_col.title("Online Shop Analytics")
choice = filter_col.segmented_control(
    "Year", ["All", 2019, 2020, 2021, 2022, 2023], default="All", required=True)
years = (FIRST_YEAR, LAST_YEAR) if choice == "All" else (choice, choice)

# ---------- Headline numbers ----------
now = get_kpis(*years)
# Compare with the year before, when a single year after 2019 is selected.
before = get_kpis(choice - 1, choice - 1) if choice not in ("All", FIRST_YEAR) else None


def change_pct(name):
    return f"{100 * (now[name] / before[name] - 1):+.1f}% vs {choice - 1}" if before else None


points = (f"{now['return_rate'] - before['return_rate']:+.1f} pts vs {choice - 1}"
          if before else None)
k1, k2, k3, k4 = st.columns(4)
k1.metric("Revenue", f"${now['revenue'] / 1e6:.2f}M", change_pct("revenue"), border=True)
k2.metric("Orders", f"{now['orders']:,}", change_pct("orders"), border=True)
k3.metric("Average order value", f"${now['order_value']:.2f}", change_pct("order_value"),
          border=True)
k4.metric("Return rate", f"{now['return_rate']:.1f}%", points, delta_color="inverse",
          border=True)
st.caption("Revenue and orders exclude cancelled and returned items. "
           "Return rate = returned / delivered items.")

overview, products, customers = st.tabs(["Overview", "Products", "Customers"])

# ---------- Tab 1: Overview ----------
with overview:
    df = run_query("q1_revenue_trend.sql", *years)
    best = df.loc[df["revenue"].idxmax()]
    fig = px.area(df, x="month", y="revenue",
                  hover_data=["orders", "avg_order_value", "yoy_growth_pct"])
    fig.update_traces(line=dict(color=BLUE, width=2), fillcolor="rgba(37,125,224,0.10)")
    fig.update_xaxes(title=None)
    fig.update_yaxes(tickprefix="$", rangemode="tozero")
    card("How is revenue growing?",
         f"Best month: **{best['month']:%B %Y}**, with **\\${best['revenue'] / 1000:,.0f}K**.",
         fig, df, "q1_revenue_trend.sql")

    left, right = st.columns(2)
    with left:
        df = run_query("q2_country.sql", *years)
        card("Which countries bring in revenue?",
             f"The top 3 countries make up **{df['revenue_share_pct'].head(3).sum():.0f}%** "
             "of revenue.",
             bar_chart(df.head(8), "revenue_share_pct", "country", "%{x:.1f}%",
                       ["revenue", "customers"]),
             df, "q2_country.sql")
    with right:
        df = run_query("q5_traffic_source.sql", *years)
        low, high = df["revenue_per_customer"].min(), df["revenue_per_customer"].max()
        card("Are some marketing channels better?",
             f"Revenue per customer ranges from **\\${low:.0f}** to **\\${high:.0f}**.",
             bar_chart(df, "revenue_per_customer", "traffic_source", "$%{x:.0f}",
                       ["customers", "orders_per_customer"]),
             df, "q5_traffic_source.sql")

# ---------- Tab 2: Products ----------
with products:
    df = run_query("q3_category_margin.sql", *years)
    # Name only the 5 biggest categories; hover shows the rest.
    labels = [name if i < 5 else "" for i, name in enumerate(df["category"])]
    fig = px.scatter(df, x="margin_pct", y="revenue", text=labels,
                     hover_name="category", hover_data=["items_sold"])
    fig.update_traces(marker=dict(color=BLUE, size=12, line=dict(color="white", width=2)),
                      textposition="top center", cliponaxis=False)
    fig.update_xaxes(title="Margin", ticksuffix="%")
    fig.update_yaxes(tickprefix="$", rangemode="tozero")
    top = df.iloc[0]
    card("Which categories earn the most, and at what margin?",
         f"**{top['category']}** leads on revenue, with a **{top['margin_pct']:.0f}%** margin. "
         "Top right is best: high revenue and high margin.",
         fig, df, "q3_category_margin.sql", height=400)

    df = run_query("q6_return_rate.sql", *years)
    fig = px.scatter(df.iloc[::-1], x="return_rate_pct", y="category", error_x="margin_of_error",
                     hover_data=["delivered_items", "returned_items"])
    fig.update_traces(marker=dict(color=BLUE, size=10),
                      error_x=dict(color="#9dc8f7", thickness=2, width=0))
    fig.update_xaxes(title="Return rate", ticksuffix="%")
    fig.add_vline(x=now["return_rate"], line_width=1.5, line_dash="dash", line_color=GREY,
                  annotation_text=f"Overall {now['return_rate']:.1f}%",
                  annotation_position="top")
    card("Which categories get returned most?",
         "The light bars show the 95% margin of error. If a bar crosses the dashed line, "
         "that category is not clearly different from the overall rate.",
         fig, df, "q6_return_rate.sql", height=680)

# ---------- Tab 3: Customers ----------
with customers:
    df = run_query("q8_customer_segments.sql", *years)
    repeat = df[df["segment"].isin(["Active repeat", "Lapsed repeat"])]
    bars = df.rename(columns={"customer_share_pct": "Share of customers",
                              "revenue_share_pct": "Share of revenue"})
    fig = px.bar(bars, x="segment", y=["Share of customers", "Share of revenue"],
                 barmode="group", text_auto=".0f",
                 color_discrete_sequence=[BLUE, ORANGE],
                 category_orders={"segment": ["Active repeat", "Lapsed repeat",
                                              "Recent one-time", "Lapsed one-time"]})
    fig.update_traces(texttemplate="%{y:.0f}%", hovertemplate="%{x}: %{y:.1f}%")
    fig.update_xaxes(title=None)
    fig.update_yaxes(visible=False)
    fig.update_layout(legend=dict(title=None, orientation="h", y=1.15, x=0))
    card("Which customer groups matter most?",
         f"Repeat buyers are **{repeat['customer_share_pct'].sum():.0f}%** of customers but "
         f"**{repeat['revenue_share_pct'].sum():.0f}%** of revenue. "
         "Lapsed = no order in the last 180 days of the period.",
         fig, df, "q8_customer_segments.sql")

    # These two are about change over time, so they always show every year.
    st.caption("The two charts below always show all years.")
    left, right = st.columns(2)
    with left:
        df = run_query("q4_returning_customers.sql", FIRST_YEAR, LAST_YEAR)
        card("Are customers coming back?",
             "Share of each year's buyers who had bought in an earlier year. "
             "2019 is 0% because the data starts there.",
             column_chart(df, "year", "returning_pct", ["buyers", "returning_buyers"]),
             df, "q4_returning_customers.sql")
    with right:
        df = run_query("q7_repeat_180_days.sql", FIRST_YEAR, LAST_YEAR)
        fig = px.line(df, x="first_quarter", y="repeat_pct", markers=True,
                      hover_data=["new_customers", "repeat_customers"])
        fig.update_traces(line=dict(color=BLUE, width=2), marker=dict(size=8))
        fig.update_xaxes(title=None)
        fig.update_yaxes(ticksuffix="%", rangemode="tozero")
        card("Do new customers buy again within 180 days?",
             "By the quarter of their first order. Stops at June 2023, because later "
             "customers have not had 180 days yet.",
             fig, df, "q7_repeat_180_days.sql")

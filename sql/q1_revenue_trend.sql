-- Q1. How is revenue growing month by month?
WITH monthly AS (
    SELECT
        date_trunc('month', order_date) AS month,
        SUM(sale_price)                 AS revenue,
        COUNT(DISTINCT order_id)        AS orders
    FROM fact_order_items
    WHERE is_valid_sale
    GROUP BY 1
),
with_last_year AS (
    SELECT
        *,
        -- 12 rows back = same month last year (every month has sales)
        LAG(revenue, 12) OVER (ORDER BY month) AS revenue_last_year
    FROM monthly
)
SELECT
    month,
    ROUND(revenue, 2) AS revenue,
    orders,
    ROUND(revenue / orders, 2) AS avg_order_value,
    ROUND(100.0 * (revenue / revenue_last_year - 1), 1) AS yoy_growth_pct
FROM with_last_year
WHERE year(month) BETWEEN $from_year AND $to_year
ORDER BY month;

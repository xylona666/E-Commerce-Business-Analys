-- Q4. Each year, how many buyers had already bought in an earlier year?
WITH first_purchase AS (
    -- Looks at the full history, so the year filter must not go here.
    SELECT customer_id, MIN(year(order_date)) AS first_year
    FROM fact_order_items
    WHERE is_valid_sale
    GROUP BY customer_id
),
buyers_per_year AS (
    SELECT DISTINCT year(order_date) AS year, customer_id
    FROM fact_order_items
    WHERE is_valid_sale
)
SELECT
    b.year,
    COUNT(*) AS buyers,
    COUNT(*) FILTER (WHERE f.first_year < b.year) AS returning_buyers,
    ROUND(100.0 * COUNT(*) FILTER (WHERE f.first_year < b.year) / COUNT(*), 1) AS returning_pct
FROM buyers_per_year AS b
JOIN first_purchase AS f ON f.customer_id = b.customer_id
WHERE b.year BETWEEN $from_year AND $to_year
GROUP BY b.year
ORDER BY b.year;

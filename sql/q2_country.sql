-- Q2. Which countries bring in the revenue?
SELECT
    c.country,
    ROUND(SUM(f.sale_price), 2)   AS revenue,
    COUNT(DISTINCT f.customer_id) AS customers,
    -- SUM(...) OVER () is the grand total across all countries
    ROUND(100.0 * SUM(f.sale_price) / SUM(SUM(f.sale_price)) OVER (), 1) AS revenue_share_pct
FROM fact_order_items AS f
JOIN dim_customers AS c ON c.customer_id = f.customer_id
WHERE f.is_valid_sale
  AND year(f.order_date) BETWEEN $from_year AND $to_year
GROUP BY c.country
ORDER BY revenue DESC;

-- Q5. Do some marketing channels bring in better customers?
SELECT
    c.traffic_source,
    COUNT(DISTINCT f.customer_id) AS customers,
    ROUND(SUM(f.sale_price), 2)   AS revenue,
    ROUND(SUM(f.sale_price) / COUNT(DISTINCT f.customer_id), 2) AS revenue_per_customer,
    ROUND(1.0 * COUNT(DISTINCT f.order_id) / COUNT(DISTINCT f.customer_id), 2) AS orders_per_customer
FROM fact_order_items AS f
JOIN dim_customers AS c ON c.customer_id = f.customer_id
WHERE f.is_valid_sale
  AND year(f.order_date) BETWEEN $from_year AND $to_year
GROUP BY c.traffic_source
ORDER BY revenue_per_customer DESC;

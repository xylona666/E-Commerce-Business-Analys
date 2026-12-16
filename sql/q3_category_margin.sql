-- Q3. Which categories combine high revenue with high margin?
SELECT
    p.category,
    COUNT(*)                    AS items_sold,
    ROUND(SUM(f.sale_price), 2) AS revenue,
    -- Total profit / total revenue, NOT the average of each item's margin
    ROUND(100.0 * SUM(f.sale_price - p.cost) / SUM(f.sale_price), 1) AS margin_pct
FROM fact_order_items AS f
JOIN dim_products AS p ON p.product_id = f.product_id
WHERE f.is_valid_sale
  AND year(f.order_date) BETWEEN $from_year AND $to_year
GROUP BY p.category
ORDER BY revenue DESC;

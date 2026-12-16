-- Q6. Which categories get returned most?
-- Only delivered items can be returned, so the denominator is
-- Complete + Returned, not every item ordered.
WITH by_category AS (
    SELECT
        p.category,
        COUNT(*) AS delivered_items,
        COUNT(*) FILTER (WHERE f.status = 'Returned') AS returned_items,
        1.0 * COUNT(*) FILTER (WHERE f.status = 'Returned') / COUNT(*) AS rate
    FROM fact_order_items AS f
    JOIN dim_products AS p ON p.product_id = f.product_id
    WHERE f.status IN ('Complete', 'Returned')
      AND year(f.order_date) BETWEEN $from_year AND $to_year
    GROUP BY p.category
)
SELECT
    category,
    delivered_items,
    returned_items,
    ROUND(100 * rate, 1) AS return_rate_pct,
    -- 95% margin of error: the fewer the items, the less certain the rate
    ROUND(100 * 1.96 * sqrt(rate * (1 - rate) / delivered_items), 1) AS margin_of_error
FROM by_category
ORDER BY rate DESC;

-- Q8. Which customer groups matter most, and who is slipping away?
-- Two questions put each customer in one of four groups:
--   more than one order?  bought in the last 180 days of the period?
WITH customer_stats AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS orders,
        SUM(sale_price)          AS spend,
        make_date($to_year, 12, 31) - MAX(order_date) AS days_since_last_order
    FROM fact_order_items
    WHERE is_valid_sale
      AND year(order_date) BETWEEN $from_year AND $to_year
    GROUP BY customer_id
),
segmented AS (
    SELECT
        *,
        CASE
            WHEN orders >= 2 AND days_since_last_order <= 180 THEN 'Active repeat'
            WHEN orders >= 2                                  THEN 'Lapsed repeat'
            WHEN days_since_last_order <= 180                 THEN 'Recent one-time'
            ELSE 'Lapsed one-time'
        END AS segment
    FROM customer_stats
)
SELECT
    segment,
    COUNT(*)             AS customers,
    ROUND(SUM(spend), 2) AS revenue,
    ROUND(AVG(spend), 2) AS avg_spend,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)     AS customer_share_pct,
    ROUND(100.0 * SUM(spend) / SUM(SUM(spend)) OVER (), 1) AS revenue_share_pct
FROM segmented
GROUP BY segment
ORDER BY revenue DESC;

-- Q7. What share of new customers buy again within 180 days?
-- Every customer gets the same 180 days, so old and new customers compare fairly.
WITH first_purchase AS (
    SELECT customer_id, MIN(order_date) AS first_date
    FROM fact_order_items
    WHERE is_valid_sale
    GROUP BY customer_id
),
customer_flag AS (
    -- One row per customer: 1 if they bought again in time, otherwise 0
    SELECT
        fp.customer_id,
        fp.first_date,
        MAX(CASE WHEN f.order_date > fp.first_date
                  AND f.order_date <= fp.first_date + 180 THEN 1 ELSE 0 END) AS repeated
    FROM first_purchase AS fp
    JOIN fact_order_items AS f ON f.customer_id = fp.customer_id
    WHERE f.is_valid_sale
    GROUP BY fp.customer_id, fp.first_date
)
SELECT
    date_trunc('quarter', first_date) AS first_quarter,
    COUNT(*)      AS new_customers,
    SUM(repeated)::INT AS repeat_customers,
    ROUND(100.0 * SUM(repeated) / COUNT(*), 1) AS repeat_pct
FROM customer_flag
-- Data ends 2023-12-31. Customers who joined after June 2023
-- have not had a full 180 days yet, so leave them out.
WHERE first_date < DATE '2023-07-01'
  AND year(first_date) BETWEEN $from_year AND $to_year
GROUP BY 1
ORDER BY 1;

-- Turns the 4 raw tables into a small star schema:
--   fact_order_items  (one row per item sold)
--   dim_customers     (one row per customer)
--   dim_products      (one row per product)

CREATE OR REPLACE TABLE dim_customers AS
SELECT
    id AS customer_id,
    age,
    gender,
    -- The same country appears under two spellings, so merge them.
    CASE country
        WHEN 'España'      THEN 'Spain'
        WHEN 'Deutschland' THEN 'Germany'
        WHEN 'Brasil'      THEN 'Brazil'
        ELSE country
    END AS country,
    traffic_source
FROM raw_users;

CREATE OR REPLACE TABLE dim_products AS
SELECT
    id AS product_id,
    COALESCE(name, 'Unknown')  AS product_name,
    COALESCE(brand, 'Unknown') AS brand,
    category,
    department,
    cost
FROM raw_products;

CREATE OR REPLACE TABLE fact_order_items AS
SELECT
    i.id AS order_item_id,
    i.order_id,
    i.user_id AS customer_id,
    i.product_id,
    i.status,
    -- Use the ORDER's date: item-level timestamps are unreliable
    -- (about 20% of items "ship" before they were created).
    CAST(o.created_at AS DATE) AS order_date,
    i.sale_price,
    -- One definition of a valid sale, reused by every revenue query.
    i.status NOT IN ('Cancelled', 'Returned') AS is_valid_sale
FROM raw_order_items AS i
JOIN raw_orders AS o ON o.order_id = i.order_id
-- January 2024 has only 17 days of data, so stop at the last full year.
WHERE o.created_at < '2024-01-01';

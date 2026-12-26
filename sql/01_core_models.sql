
-- ==========================================
-- TOMATO ADS INTELLIGENCE
-- CORE ANALYTICAL DATA MODELS
-- ==========================================

-- 1. Restaurant dimension
CREATE OR REPLACE TABLE dim_restaurants AS
SELECT
    restaurant_id,
    name AS restaurant_name,
    CASE
        WHEN city = 'Bangalore' THEN 'Bengaluru'
        WHEN city = 'Bombay' THEN 'Mumbai'
        WHEN city = 'Calcutta' THEN 'Kolkata'
        WHEN city = 'New Delhi' THEN 'Delhi'
        ELSE city
    END AS city,
    cuisine,
    rating,
    avg_item_price,
    CAST(onboarded_at AS DATE) AS onboarded_date
FROM raw_restaurants;


-- 2. Campaign dimension
CREATE OR REPLACE TABLE dim_campaigns AS
SELECT
    campaign_id,
    restaurant_id,
    CAST(start_date AS DATE) AS start_date,
    CAST(end_date AS DATE) AS end_date,
    cpc_bid_inr,
    daily_budget_inr,
    objective
FROM raw_campaigns;


-- 3. Cleaned order fact table
CREATE OR REPLACE TABLE fact_orders AS
SELECT DISTINCT
    order_id,
    restaurant_id,
    customer_id,
    CASE
        WHEN city = 'Bangalore' THEN 'Bengaluru'
        WHEN city = 'Bombay' THEN 'Mumbai'
        WHEN city = 'Calcutta' THEN 'Kolkata'
        WHEN city = 'New Delhi' THEN 'Delhi'
        ELSE city
    END AS city,
    CAST(order_ts AS TIMESTAMP) AS order_timestamp,
    platform,
    app_version,
    payment_method,
    items_value_inr,
    delivery_fee_inr,
    discount_inr,
    status
FROM raw_orders
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY order_id
    ORDER BY
        CASE WHEN customer_id IS NOT NULL THEN 0 ELSE 1 END,
        order_ts
) = 1;


-- 4. Quick model checks
SELECT 'dim_restaurants' AS table_name,
       COUNT(*) AS row_count
FROM dim_restaurants

UNION ALL

SELECT 'dim_campaigns',
       COUNT(*)
FROM dim_campaigns

UNION ALL

SELECT 'fact_orders',
       COUNT(*)
FROM fact_orders;


-- ==========================================
-- DATA QUALITY TESTS
-- ==========================================

-- TEST 1: Order IDs must be unique
SELECT
    'Unique order IDs' AS test_name,
    COUNT(*) AS failed_records
FROM (
    SELECT order_id
    FROM fact_orders
    GROUP BY order_id
    HAVING COUNT(*) > 1
);


-- TEST 2: Restaurant IDs must be unique
SELECT
    'Unique restaurant IDs' AS test_name,
    COUNT(*) AS failed_records
FROM (
    SELECT restaurant_id
    FROM dim_restaurants
    GROUP BY restaurant_id
    HAVING COUNT(*) > 1
);


-- TEST 3: Campaign IDs must be unique
SELECT
    'Unique campaign IDs' AS test_name,
    COUNT(*) AS failed_records
FROM (
    SELECT campaign_id
    FROM dim_campaigns
    GROUP BY campaign_id
    HAVING COUNT(*) > 1
);


-- TEST 4: Orders must reference valid restaurants
SELECT
    'Valid order restaurant references' AS test_name,
    COUNT(*) AS failed_records
FROM fact_orders o
LEFT JOIN dim_restaurants r
    ON o.restaurant_id = r.restaurant_id
WHERE r.restaurant_id IS NULL;


-- TEST 5: Clicks must reference valid campaigns
SELECT
    'Valid click campaign references' AS test_name,
    COUNT(*) AS failed_records
FROM fact_ad_clicks c
LEFT JOIN dim_campaigns p
    ON c.campaign_id = p.campaign_id
WHERE p.campaign_id IS NULL;


-- TEST 6: Campaigns must reference valid restaurants
SELECT
    'Valid campaign restaurant references' AS test_name,
    COUNT(*) AS failed_records
FROM dim_campaigns c
LEFT JOIN dim_restaurants r
    ON c.restaurant_id = r.restaurant_id
WHERE r.restaurant_id IS NULL;


-- TEST 7: Order amounts must not be negative
SELECT
    'Non-negative item values' AS test_name,
    COUNT(*) AS failed_records
FROM fact_orders
WHERE items_value_inr < 0;


-- TEST 8: Required primary and foreign keys must not be NULL
SELECT 'Non-null order_id' AS test_name, COUNT(*) AS failed_records
FROM fact_orders WHERE order_id IS NULL
UNION ALL
SELECT 'Non-null restaurant_id in dim_restaurants', COUNT(*)
FROM dim_restaurants WHERE restaurant_id IS NULL
UNION ALL
SELECT 'Non-null campaign_id in dim_campaigns', COUNT(*)
FROM dim_campaigns WHERE campaign_id IS NULL
UNION ALL
SELECT 'Non-null restaurant_id in fact_orders', COUNT(*)
FROM fact_orders WHERE restaurant_id IS NULL
UNION ALL
SELECT 'Non-null campaign_id in fact_ad_clicks', COUNT(*)
FROM fact_ad_clicks WHERE campaign_id IS NULL
UNION ALL
SELECT 'Non-null click_id in fact_ad_clicks', COUNT(*)
FROM fact_ad_clicks WHERE click_id IS NULL;

-- TEST 9: Campaign dates must be valid
SELECT 'Campaign start date <= end date' AS test_name, COUNT(*) AS failed_records
FROM dim_campaigns
WHERE start_date IS NULL OR end_date IS NULL OR start_date > end_date;

-- TEST 10: Required order status must be populated
SELECT 'Non-null order status' AS test_name, COUNT(*) AS failed_records
FROM fact_orders WHERE status IS NULL;

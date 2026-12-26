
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

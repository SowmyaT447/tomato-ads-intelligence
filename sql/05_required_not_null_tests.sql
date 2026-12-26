-- Required not-null and relationship checks.
-- Each SELECT returns failed_records; zero means the check passed.

SELECT 'dim_restaurants.restaurant_id not null' AS test_name,
       COUNT(*) AS failed_records
FROM dim_restaurants WHERE restaurant_id IS NULL;

SELECT 'dim_campaigns.campaign_id not null' AS test_name,
       COUNT(*) AS failed_records
FROM dim_campaigns WHERE campaign_id IS NULL;

SELECT 'dim_campaigns.restaurant_id not null' AS test_name,
       COUNT(*) AS failed_records
FROM dim_campaigns WHERE restaurant_id IS NULL;

SELECT 'fact_orders.order_id not null' AS test_name,
       COUNT(*) AS failed_records
FROM fact_orders WHERE order_id IS NULL;

SELECT 'fact_orders.restaurant_id not null' AS test_name,
       COUNT(*) AS failed_records
FROM fact_orders WHERE restaurant_id IS NULL;

SELECT 'fact_orders.status not null' AS test_name,
       COUNT(*) AS failed_records
FROM fact_orders WHERE status IS NULL;

SELECT 'fact_ad_clicks.click_id not null' AS test_name,
       COUNT(*) AS failed_records
FROM fact_ad_clicks WHERE click_id IS NULL;

SELECT 'fact_ad_clicks.campaign_id not null' AS test_name,
       COUNT(*) AS failed_records
FROM fact_ad_clicks WHERE campaign_id IS NULL;

SELECT 'fact_ad_clicks.restaurant_id not null' AS test_name,
       COUNT(*) AS failed_records
FROM fact_ad_clicks WHERE restaurant_id IS NULL;

SELECT 'fact_ad_impressions.campaign_id not null' AS test_name,
       COUNT(*) AS failed_records
FROM fact_ad_impressions WHERE campaign_id IS NULL;

SELECT 'fact_ad_impressions.impression_date not null' AS test_name,
       COUNT(*) AS failed_records
FROM fact_ad_impressions WHERE impression_date IS NULL;

SELECT 'fact_sessions.city not null' AS test_name,
       COUNT(*) AS failed_records
FROM fact_sessions WHERE city IS NULL;

SELECT 'fact_sessions.session_date not null' AS test_name,
       COUNT(*) AS failed_records
FROM fact_sessions WHERE session_date IS NULL;

SELECT 'fact_sessions.sessions not null' AS test_name,
       COUNT(*) AS failed_records
FROM fact_sessions WHERE sessions IS NULL;

SELECT 'fact_orders.restaurant relationship' AS test_name,
       COUNT(*) AS failed_records
FROM fact_orders o LEFT JOIN dim_restaurants r USING (restaurant_id)
WHERE r.restaurant_id IS NULL;

SELECT 'fact_ad_clicks.campaign relationship' AS test_name,
       COUNT(*) AS failed_records
FROM fact_ad_clicks c LEFT JOIN dim_campaigns d USING (campaign_id)
WHERE d.campaign_id IS NULL;

SELECT 'fact_ad_clicks.restaurant relationship' AS test_name,
       COUNT(*) AS failed_records
FROM fact_ad_clicks c LEFT JOIN dim_restaurants r USING (restaurant_id)
WHERE r.restaurant_id IS NULL;

SELECT 'dim_campaigns.restaurant relationship' AS test_name,
       COUNT(*) AS failed_records
FROM dim_campaigns c LEFT JOIN dim_restaurants r USING (restaurant_id)
WHERE r.restaurant_id IS NULL;

-- ==========================================
-- MARKETING FACT MODELS
-- ==========================================

-- 1. Valid advertising clicks
CREATE OR REPLACE TABLE fact_ad_clicks AS
SELECT
    c.click_id,
    c.restaurant_id,
    c.customer_id,
    CAST(c.click_ts AS TIMESTAMP) AS click_timestamp,
    c.campaign_id,
    c.cost_inr,
    c.platform
FROM raw_ad_clicks c
INNER JOIN raw_campaigns p
    ON c.campaign_id = p.campaign_id
WHERE CAST(c.click_ts AS DATE)
    BETWEEN CAST(p.start_date AS DATE)
    AND CAST(p.end_date AS DATE);

-- 2. Advertising impressions
CREATE OR REPLACE TABLE fact_ad_impressions AS
SELECT
    campaign_id,
    CAST(date AS DATE) AS impression_date,
    impressions,
    viewable_impressions
FROM raw_ad_impressions;


-- 3. Daily sessions
CREATE OR REPLACE TABLE fact_sessions AS
SELECT
    city,
    CAST(date AS DATE) AS session_date,
    platform,
    app_version,
    sessions
FROM raw_sessions;


-- 4. Verify models
SELECT 'fact_ad_clicks' AS table_name,
       COUNT(*) AS row_count
FROM fact_ad_clicks

UNION ALL

SELECT 'fact_ad_impressions',
       COUNT(*)
FROM fact_ad_impressions

UNION ALL

SELECT 'fact_sessions',
       COUNT(*)
FROM fact_sessions;

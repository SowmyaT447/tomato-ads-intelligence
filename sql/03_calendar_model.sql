
-- One record per calendar date
CREATE OR REPLACE TABLE dim_calendar AS
SELECT DISTINCT
    CAST(date AS DATE) AS calendar_date,
    EXTRACT(YEAR FROM CAST(date AS DATE)) AS year,
    EXTRACT(MONTH FROM CAST(date AS DATE)) AS month,
    STRFTIME(CAST(date AS DATE), '%B') AS month_name,
    EXTRACT(QUARTER FROM CAST(date AS DATE)) AS quarter,
    EXTRACT(WEEK FROM CAST(date AS DATE)) AS iso_week,
    STRFTIME(CAST(date AS DATE), '%A') AS day_name,
    EXTRACT(DOW FROM CAST(date AS DATE)) AS day_of_week
FROM raw_calendar;


-- One record per city per date
CREATE OR REPLACE TABLE fact_city_calendar AS
SELECT
    city,
    CAST(date AS DATE) AS calendar_date,
    rain_mm,
    is_festival,
    festival_name
FROM raw_calendar;

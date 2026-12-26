
from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "database" / "tomato_ads.duckdb"

con = duckdb.connect(str(DB_PATH), read_only=True)

checks = []

def check(name, actual, expected, tolerance=0.01):
    passed = abs(float(actual) - float(expected)) <= tolerance
    checks.append((name, actual, expected, passed))

# Q1: Total delivered GMV
q1 = con.execute("""
    SELECT SUM(items_value_inr)
    FROM fact_orders
    WHERE status = 'delivered'
""").fetchone()[0]
check("Q1 Total GMV", q1, 440228493)

# Q2: Restaurants with campaigns
q2 = con.execute("""
    SELECT COUNT(DISTINCT restaurant_id)
    FROM raw_campaigns
""").fetchone()[0]
check("Q2 Boost restaurants", q2, 411, 0)

# Q3: CTR
q3 = con.execute("""
    SELECT
        100.0 * (SELECT COUNT(DISTINCT click_id) FROM raw_ad_clicks)
        / SUM(impressions)
    FROM fact_ad_impressions
""").fetchone()[0]
check("Q3 CTR (%)", q3, 2.29, 0.01)

# Q4: 24-hour click conversion
q4 = con.execute("""
    SELECT
        100.0 *
        COUNT(DISTINCT click_id) /
        (SELECT COUNT(DISTINCT click_id) FROM raw_ad_clicks)
    FROM fact_attributed_orders_24h
    WHERE status = 'delivered'
""").fetchone()[0]
check("Q4 Click conversion (%)", q4, 5.24, 0.01)

# Q5: Raw click spend
q5 = con.execute("""
    SELECT SUM(cost_inr)
    FROM raw_ad_clicks
""").fetchone()[0]
check("Q5 Raw ad spend", q5, 7774394.02)

# Q6: 24-hour attributed ROAS
q6 = con.execute("""
    SELECT
        SUM(items_value_inr) /
        (SELECT SUM(cost_inr) FROM raw_ad_clicks)
    FROM fact_attributed_orders_24h
    WHERE status = 'delivered'
""").fetchone()[0]
check("Q6 Attributed ROAS", q6, 3.12, 0.01)

# Q7: Highest CTR city
q7 = con.execute("""
    WITH clicks AS (
        SELECT r.city, COUNT(DISTINCT c.click_id) AS click_count
        FROM raw_ad_clicks c
        JOIN dim_restaurants r USING (restaurant_id)
        GROUP BY r.city
    ),
    impressions AS (
        SELECT
            r.city,
            SUM(i.impressions) AS impression_count
        FROM fact_ad_impressions i
        JOIN raw_campaigns c USING (campaign_id)
        JOIN dim_restaurants r USING (restaurant_id)
        GROUP BY r.city
    )
    SELECT c.city, 100.0 * c.click_count / i.impression_count AS ctr
    FROM clicks c
    JOIN impressions i USING (city)
    ORDER BY ctr DESC
    LIMIT 1
""").fetchone()

check("Q7 Highest CTR city is Ahmedabad",
      1 if q7[0] == "Ahmedabad" else 0, 1, 0)
check("Q7 Ahmedabad CTR (%)", q7[1], 3.33, 0.01)

# Q8: Cuisine conversion using 24-hour attribution
q8 = con.execute("""
    WITH clicks AS (
        SELECT r.cuisine, COUNT(DISTINCT c.click_id) AS total_clicks
        FROM raw_ad_clicks c
        JOIN dim_restaurants r USING (restaurant_id)
        GROUP BY r.cuisine
    ),
    conversions AS (
        SELECT
            r.cuisine,
            COUNT(DISTINCT a.click_id) AS converting_clicks
        FROM fact_attributed_orders_24h a
        JOIN dim_restaurants r USING (restaurant_id)
        WHERE a.status = 'delivered'
        GROUP BY r.cuisine
    )
    SELECT
        c.cuisine,
        100.0 * v.converting_clicks / c.total_clicks AS conversion_rate
    FROM clicks c
    JOIN conversions v USING (cuisine)
    ORDER BY conversion_rate DESC
    LIMIT 1
""").fetchone()

check("Q8 Highest converting cuisine is Pizza",
      1 if q8[0] == "Pizza" else 0, 1, 0)
check("Q8 Pizza conversion (%)", q8[1], 5.96, 0.01)

# Q11: Order failure rates
q11 = con.execute("""
    SELECT
        100.0 * COUNT(*) FILTER (WHERE status = 'cancelled') / COUNT(*),
        100.0 * COUNT(*) FILTER (WHERE status = 'payment_failed') / COUNT(*)
    FROM fact_orders
""").fetchone()

check("Q11 Cancellation rate (%)", q11[0], 3.95, 0.01)
check("Q11 Payment failure rate (%)", q11[1], 1.59, 0.01)

# Q12: Highest spending restaurant
q12 = con.execute("""
    SELECT
        r.restaurant_id,
        SUM(c.cost_inr) AS spend
    FROM raw_ad_clicks c
    JOIN dim_restaurants r USING (restaurant_id)
    GROUP BY r.restaurant_id
    ORDER BY spend DESC
    LIMIT 1
""").fetchone()

check("Q12 Highest spender is RCHE093",
      1 if q12[0] == "RCHE093" else 0, 1, 0)
check("Q12 Highest spend", q12[1], 40783.67)

# Q13: Top 10% advertiser spend share
q13 = con.execute("""
    WITH advertiser_spend AS (
        SELECT restaurant_id, SUM(cost_inr) AS spend
        FROM raw_ad_clicks
        GROUP BY restaurant_id
    ),
    ranked AS (
        SELECT
            *,
            ROW_NUMBER() OVER (ORDER BY spend DESC) AS rank_number,
            COUNT(*) OVER () AS advertiser_count
        FROM advertiser_spend
    )
    SELECT
        100.0 *
        SUM(CASE WHEN rank_number <= CEIL(advertiser_count * 0.10)
                 THEN spend ELSE 0 END)
        / SUM(spend)
    FROM ranked
""").fetchone()[0]

check("Q13 Top 10% spend share (%)", q13, 19.26, 0.05)

# Q14: Dataset-relative week 20 vs week 21
q14 = con.execute("""
    WITH daily AS (
        SELECT
            CAST(order_timestamp AS DATE) AS order_date,
            SUM(items_value_inr) AS gmv
        FROM fact_orders
        WHERE status = 'delivered'
        GROUP BY CAST(order_timestamp AS DATE)
    ),
    weekly AS (
        SELECT
            FLOOR(
                DATE_DIFF('day', DATE '2026-04-06', order_date) / 7
            ) + 1 AS project_week,
            SUM(gmv) AS gmv
        FROM daily
        GROUP BY project_week
    )
    SELECT
        MAX(CASE WHEN project_week = 20 THEN gmv END),
        MAX(CASE WHEN project_week = 21 THEN gmv END)
    FROM weekly
""").fetchone()

q14_change = (q14[1] - q14[0]) / q14[0] * 100
check("Q14 Week 21 GMV change (%)", q14_change, 0.67, 0.01)


# Q10: Kolkata lowest-GMV week and decline
q10 = con.execute("""
    WITH daily AS (
        SELECT
            CAST(order_timestamp AS DATE) AS order_date,
            SUM(items_value_inr) AS gmv
        FROM fact_orders
        WHERE status = 'delivered'
          AND city IN ('Kolkata', 'Calcutta')
        GROUP BY CAST(order_timestamp AS DATE)
    ),
    weekly AS (
        SELECT
            DATE_TRUNC('week', order_date) AS week_start,
            SUM(gmv) AS gmv
        FROM daily
        GROUP BY DATE_TRUNC('week', order_date)
    ),
    ranked AS (
        SELECT *,
            LAG(gmv) OVER (ORDER BY week_start) AS previous_gmv
        FROM weekly
    )
    SELECT
        week_start,
        gmv,
        previous_gmv,
        previous_gmv - gmv AS decline,
        100.0 * (previous_gmv - gmv) / previous_gmv AS decline_pct
    FROM ranked
    WHERE week_start = DATE '2026-08-24'
""").fetchone()

check("Q10 Kolkata GMV decline", q10[3], 396176, 2)
check("Q10 Kolkata decline (%)", q10[4], 20.91, 0.02)

# Q15: Distinct delivered attributed customers
q15 = con.execute("""
    SELECT COUNT(DISTINCT customer_id)
    FROM fact_attributed_orders_24h
    WHERE status = 'delivered'
""").fetchone()[0]

check("Q15 Distinct attributed customers", q15, 34483, 0)


# Q9: AOV comparison between Boost and non-Boost restaurants
q9 = con.execute("""
    WITH classified_orders AS (
        SELECT
            o.order_id,
            o.restaurant_id,
            o.items_value_inr,
            CASE
                WHEN o.city IN ('Bengaluru', 'Bangalore',
                                'Hyderabad', 'Pune', 'Chennai')
                    THEN DATE '2026-06-01'
                WHEN o.city IN ('Ahmedabad', 'Delhi', 'New Delhi',
                                'Jaipur', 'Kolkata', 'Calcutta',
                                'Mumbai', 'Bombay')
                    THEN DATE '2026-07-27'
            END AS launch_date,
            CASE
                WHEN EXISTS (
                    SELECT 1
                    FROM raw_campaigns c
                    WHERE c.restaurant_id = o.restaurant_id
                )
                THEN 'Boost restaurants'
                ELSE 'Non-Boost restaurants'
            END AS cohort
        FROM fact_orders o
        WHERE o.status = 'delivered'
    ),
    aov_summary AS (
        SELECT
            cohort,
            SUM(items_value_inr) /
                COUNT(DISTINCT order_id) AS aov
        FROM classified_orders
        WHERE launch_date IS NOT NULL
          AND CAST(
              (SELECT order_timestamp
               FROM fact_orders f
               WHERE f.order_id = classified_orders.order_id
               LIMIT 1) AS DATE
          ) >= launch_date
        GROUP BY cohort
    )
    SELECT
        MAX(CASE WHEN cohort = 'Boost restaurants'
                 THEN aov END),
        MAX(CASE WHEN cohort = 'Non-Boost restaurants'
                 THEN aov END)
    FROM aov_summary
""").fetchone()

check("Q9 Boost restaurant AOV", q9[0], 573.55, 0.02)
check("Q9 Non-Boost restaurant AOV", q9[1], 573.92, 0.02)

# Print reconciliation results
print("\nM2 SQL RECONCILIATION")
print("=====================")

for name, actual, expected, passed in checks:
    status = "PASS" if passed else "FAIL"
    print(f"{status:5} | {name}")
    print(f"       Actual: {actual} | Expected: {expected}")

passed_count = sum(item[3] for item in checks)

print("\nSUMMARY")
print("-------")
print(f"Passed: {passed_count}/{len(checks)}")
print(f"Failed: {len(checks) - passed_count}/{len(checks)}")

con.close()

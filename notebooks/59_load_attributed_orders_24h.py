
from pathlib import Path

import duckdb
import pandas as pd

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent

CSV_PATH = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "attributed_orders_24h.csv"
)

DB_PATH = (
    PROJECT_DIR
    / "database"
    / "tomato_ads.duckdb"
)

# Load 24-hour attribution data
df = pd.read_csv(CSV_PATH)

# Convert timestamps
df["click_ts"] = pd.to_datetime(df["click_ts"])
df["order_ts"] = pd.to_datetime(df["order_ts"])

# Connect to DuckDB
con = duckdb.connect(str(DB_PATH))

# Register dataframe
con.register("attributed_24h_df", df)

# Create a separate 24-hour attribution table
con.execute("""
    CREATE OR REPLACE TABLE fact_attributed_orders_24h AS
    SELECT
        click_id,
        restaurant_id,
        customer_id,
        click_ts,
        campaign_id,
        cost_inr,
        order_id,
        city,
        order_ts,
        items_value_inr,
        delivery_fee_inr,
        discount_inr,
        status
    FROM attributed_24h_df
""")

print("24-HOUR ATTRIBUTION TABLE CREATED")
print("----------------------------------")

# Total attributed orders
total_orders = con.execute("""
    SELECT COUNT(*)
    FROM fact_attributed_orders_24h
""").fetchone()[0]

# Delivered attributed orders
delivered_orders = con.execute("""
    SELECT COUNT(*)
    FROM fact_attributed_orders_24h
    WHERE status = 'delivered'
""").fetchone()[0]

# Delivered attributed revenue
attributed_revenue = con.execute("""
    SELECT SUM(items_value_inr)
    FROM fact_attributed_orders_24h
    WHERE status = 'delivered'
""").fetchone()[0]

# Raw ad spend
raw_spend = con.execute("""
    SELECT SUM(cost_inr)
    FROM raw_ad_clicks
""").fetchone()[0]

# Distinct converting clicks
converting_clicks = con.execute("""
    SELECT COUNT(DISTINCT click_id)
    FROM fact_attributed_orders_24h
    WHERE status = 'delivered'
""").fetchone()[0]

# Distinct delivered attributed customers
distinct_customers = con.execute("""
    SELECT COUNT(DISTINCT customer_id)
    FROM fact_attributed_orders_24h
    WHERE status = 'delivered'
""").fetchone()[0]

# Calculate metrics
roas = attributed_revenue / raw_spend

print("Total attributed orders:", total_orders)
print("Delivered attributed orders:", delivered_orders)
print("Attributed revenue (INR):", attributed_revenue)
print("Raw ad spend (INR):", raw_spend)
print("Distinct converting clicks:", converting_clicks)
print("Distinct customers:", distinct_customers)
print("Attributed ROAS:", round(roas, 2), "x")

con.close()

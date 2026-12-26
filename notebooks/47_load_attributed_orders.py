
from pathlib import Path

import duckdb
import pandas as pd

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_DIR / "data" / "processed" / "attributed_orders_7d.csv"
DB_PATH = PROJECT_DIR / "database" / "tomato_ads.duckdb"

# Read attribution data
df = pd.read_csv(CSV_PATH)

# Convert timestamp columns
df["click_ts"] = pd.to_datetime(df["click_ts"])
df["order_ts"] = pd.to_datetime(df["order_ts"])

# Connect to DuckDB
con = duckdb.connect(str(DB_PATH))

# Register the dataframe
con.register("attributed_df", df)

# Create attribution fact table
con.execute("""
    CREATE OR REPLACE TABLE fact_attributed_orders AS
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
    FROM attributed_df
""")

# Validate the table
print("Attribution table created successfully!")

print("\nTotal attributed orders:")
print(con.execute("""
    SELECT COUNT(*) FROM fact_attributed_orders
""").fetchone()[0])

print("\nDelivered attributed orders:")
print(con.execute("""
    SELECT COUNT(*)
    FROM fact_attributed_orders
    WHERE status = 'delivered'
""").fetchone()[0])

print("\nDelivered attributed revenue:")
print(con.execute("""
    SELECT SUM(items_value_inr)
    FROM fact_attributed_orders
    WHERE status = 'delivered'
""").fetchone()[0])

print("\nEligible ad spend:")
print(con.execute("""
    SELECT SUM(cost_inr)
    FROM fact_ad_clicks
""").fetchone()[0])

print("\nAttributed ROAS:")
print(con.execute("""
    SELECT
        ROUND(
            SUM(a.items_value_inr) /
            (SELECT SUM(cost_inr) FROM fact_ad_clicks),
            2
        )
    FROM fact_attributed_orders a
    WHERE a.status = 'delivered'
""").fetchone()[0])

con.close()

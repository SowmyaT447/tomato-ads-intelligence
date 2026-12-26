
import duckdb
import os

# Create database folder
os.makedirs("database", exist_ok=True)

# Connect to DuckDB database
con = duckdb.connect("database/tomato_ads.duckdb")

print("Connected to DuckDB successfully!")

# Load all seven raw CSV files into database tables
files = {
    "raw_orders": "data/raw/orders.csv",
    "raw_ad_clicks": "data/raw/ad_clicks.csv",
    "raw_ad_impressions": "data/raw/ad_impressions.csv",
    "raw_campaigns": "data/raw/campaigns.csv",
    "raw_restaurants": "data/raw/restaurants.csv",
    "raw_sessions": "data/raw/sessions.csv",
    "raw_calendar": "data/raw/calendar.csv"
}

for table_name, file_path in files.items():

    con.execute(f"""
        CREATE OR REPLACE TABLE {table_name} AS
        SELECT *
        FROM read_csv_auto('{file_path}')
    """)

    count = con.execute(
        f"SELECT COUNT(*) FROM {table_name}"
    ).fetchone()[0]

    print(f"{table_name}: {count:,} rows loaded")

print("\nDATABASE CREATION COMPLETED!")

con.close()

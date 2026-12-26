
import duckdb
from pathlib import Path

DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "database"
    / "tomato_ads.duckdb"
)

con = duckdb.connect(str(DB_PATH), read_only=True)

print("\n1. Overall delivered attribution")
result = con.execute("""
    SELECT
        COUNT(DISTINCT order_id) AS delivered_orders,
        SUM(items_value_inr) AS attributed_revenue
    FROM fact_attributed_orders
    WHERE status = ?
""", ["delivered"]).fetchdf()

print(result.to_string(index=False))

print("\n2. Delivered attribution by city and cuisine")
result = con.execute("""
    SELECT
        COALESCE(r.city, 'NULL') AS city,
        COALESCE(r.cuisine, 'NULL') AS cuisine,
        COUNT(DISTINCT a.order_id) AS orders,
        SUM(a.items_value_inr) AS revenue
    FROM fact_attributed_orders a
    LEFT JOIN dim_restaurants r
        ON a.restaurant_id = r.restaurant_id
    WHERE a.status = ?
    GROUP BY 1, 2
    ORDER BY orders DESC
""", ["delivered"]).fetchdf()

print(result.to_string(index=False))

print("\n3. Missing restaurant dimension matches")
result = con.execute("""
    SELECT COUNT(*) AS unmatched_orders
    FROM fact_attributed_orders a
    LEFT JOIN dim_restaurants r
        ON a.restaurant_id = r.restaurant_id
    WHERE a.status = ?
      AND r.restaurant_id IS NULL
""", ["delivered"]).fetchdf()

print(result.to_string(index=False))

con.close()

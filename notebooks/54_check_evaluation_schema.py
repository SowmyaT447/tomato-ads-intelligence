import duckdb

con = duckdb.connect(
    "database/tomato_ads.duckdb",
    read_only=True
)

queries = {
    "Restaurant columns": "DESCRIBE dim_restaurants",
    "Restaurant sample": """
        SELECT restaurant_id, restaurant_name, city, cuisine
        FROM dim_restaurants
        LIMIT 5
    """,
    "Attributed customer count": """
        SELECT COUNT(DISTINCT customer_id)
        FROM fact_attributed_orders
        WHERE status = 'delivered'
          AND customer_id IS NOT NULL
    """
}

for title, query in queries.items():
    print(f"\n--- {title} ---")
    print(con.execute(query).fetchdf())

con.close()
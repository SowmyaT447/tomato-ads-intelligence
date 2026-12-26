import duckdb

con = duckdb.connect(
    "database/tomato_ads.duckdb",
    read_only=True
)

result = con.execute("""
    SELECT
        COUNT(*) AS total_rows,
        COUNT(DISTINCT click_id) AS distinct_clicks
    FROM fact_ad_clicks
""").fetchdf()

print("\nCLICK COUNT VALIDATION:")
print(result)

con.close()

import duckdb

con = duckdb.connect("database/tomato_ads.duckdb")

with open("sql/02_marketing_models.sql", "r") as file:
    sql_code = file.read()

con.execute(sql_code)

print("\nMARKETING MODELS CREATED SUCCESSFULLY!")

tables = [
    "fact_ad_clicks",
    "fact_ad_impressions",
    "fact_sessions"
]

for table in tables:
    count = con.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"{table}: {count:,} rows")

con.close()

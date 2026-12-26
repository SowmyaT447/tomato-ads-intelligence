
import duckdb

con = duckdb.connect("database/tomato_ads.duckdb")

# Read and execute our SQL model file
with open("sql/01_core_models.sql", "r") as file:
    sql_code = file.read()

con.execute(sql_code)

print("\nCORE MODELS CREATED SUCCESSFULLY!")

# Verify row counts
tables = [
    "dim_restaurants",
    "dim_campaigns",
    "fact_orders"
]

for table in tables:
    count = con.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"{table}: {count:,} rows")

con.close()


import duckdb

con = duckdb.connect("database/tomato_ads.duckdb")

with open("sql/03_calendar_model.sql", "r") as file:
    sql_code = file.read()

con.execute(sql_code)

for table in ["dim_calendar", "fact_city_calendar"]:
    count = con.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"{table}: {count:,} rows")

print("\nCALENDAR MODEL VALIDATION")

unique_dates = con.execute("""
    SELECT COUNT(DISTINCT calendar_date)
    FROM dim_calendar
""").fetchone()[0]

city_date_pairs = con.execute("""
    SELECT COUNT(DISTINCT (city, calendar_date))
    FROM fact_city_calendar
""").fetchone()[0]

print(f"Unique calendar dates: {unique_dates:,}")
print(f"Unique city-date combinations: {city_date_pairs:,}")

con.close()


from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent

SOURCE_DB = PROJECT_DIR / "database" / "tomato_ads.duckdb"
OUTPUT_DB = PROJECT_DIR / "database" / "tomato_ads_deployment.duckdb"

if OUTPUT_DB.exists():
    raise FileExistsError(
        f"Deployment database already exists: {OUTPUT_DB}"
    )

# Create the new deployment database first.
target = duckdb.connect(str(OUTPUT_DB))

# Attach the original database as read-only.
try:
    target.execute(
        "ATTACH ? AS source_db (READ_ONLY)",
        [str(SOURCE_DB)]
    )

    tables = [
        "dim_calendar",
        "dim_campaigns",
        "dim_restaurants",
        "fact_ad_clicks",
        "fact_ad_impressions",
        "fact_attributed_orders",
        "fact_attributed_orders_24h",
        "fact_city_calendar",
        "fact_orders",
        "fact_sessions",
        "raw_campaigns",
        "raw_ad_clicks",
    ]

    customer_columns = {
        "fact_ad_clicks",
        "fact_attributed_orders",
        "fact_attributed_orders_24h",
        "fact_orders",
        "raw_ad_clicks",
    }

    for table in tables:
        columns = [
            row[0]
            for row in target.execute(
                f'DESCRIBE source_db."{table}"'
            ).fetchall()
        ]

        if table in customer_columns:
            columns = [
                col for col in columns
                if col != "customer_id"
            ]

        column_sql = ", ".join(
            f'"{col}"' for col in columns
        )

        target.execute(
            f"""
            CREATE TABLE "{table}" AS
            SELECT {column_sql}
            FROM source_db."{table}"
            """
        )

        count = target.execute(
            f'SELECT COUNT(*) FROM "{table}"'
        ).fetchone()[0]

        print(f"Created {table}: {count:,} rows")

    print("\nDeployment database created successfully.")

finally:
    target.close()

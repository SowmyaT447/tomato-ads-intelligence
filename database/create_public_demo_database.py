"""
Create a public-demo DuckDB database for the Tomato Ads dashboards.

Run from the project root:
    python database/create_public_demo_database.py

Inputs:
    database/tomato_ads_deployment.duckdb

Output:
    database/tomato_ads_public.duckdb

The source database is opened read-only and is never modified.
The script refuses to overwrite an existing output file.
"""
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DB = ROOT / "database" / "tomato_ads_deployment.duckdb"
OUTPUT_DB = ROOT / "database" / "tomato_ads_public.duckdb"

REQUIRED_COLUMNS = {
    "dim_restaurants": {
        "restaurant_id", "restaurant_name", "city", "cuisine"
    },
    "dim_campaigns": {
        "campaign_id", "restaurant_id", "objective"
    },
    "raw_ad_clicks": {
        "click_id", "restaurant_id", "campaign_id",
        "click_ts", "cost_inr", "platform"
    },
    "fact_ad_clicks": {
        "click_id", "restaurant_id", "campaign_id",
        "click_timestamp", "cost_inr", "platform"
    },
    "fact_ad_impressions": {
        "campaign_id", "impression_date",
        "impressions", "viewable_impressions"
    },
    "fact_attributed_orders": {
        "click_id", "campaign_id", "restaurant_id",
        "order_id", "click_ts", "order_ts",
        "items_value_inr", "status"
    },
}

def main():
    if not SOURCE_DB.exists():
        raise FileNotFoundError(f"Source database not found: {SOURCE_DB}")
    if OUTPUT_DB.exists():
        raise FileExistsError(
            f"Output already exists: {OUTPUT_DB}\n"
            "Rename or remove that file yourself before rerunning. "
            "The script will not overwrite it."
        )

    source = duckdb.connect(str(SOURCE_DB), read_only=True)
    target = None

    try:
        available_tables = {
            row[0] for row in source.execute("SHOW TABLES").fetchall()
        }
        for table, required in REQUIRED_COLUMNS.items():
            if table not in available_tables:
                raise RuntimeError(f"Required source table missing: {table}")
            actual = {
                row[0] for row in source.execute(
                    f"DESCRIBE SELECT * FROM {table}"
                ).fetchall()
            }
            missing = required - actual
            if missing:
                raise RuntimeError(
                    f"{table} is missing required columns: {sorted(missing)}"
                )

        target = duckdb.connect(str(OUTPUT_DB))
        # Attach the source database to this connection as a read-only schema.
        # The separate `source` connection above is used for metadata/validation;
        # SQL statements below read source tables through this attachment.
        source_sql_path = str(SOURCE_DB).replace("'", "''")
        target.execute(
            f"ATTACH '{source_sql_path}' AS source (READ_ONLY)"
        )

        # Public-facing dimensions. Keep restaurant and campaign labels
        # because both dashboards display them; no customer-level fields.
        target.execute("""
            CREATE TABLE dim_restaurants AS
            SELECT restaurant_id, restaurant_name, city, cuisine
            FROM source.dim_restaurants
        """)
        target.execute("""
            CREATE TABLE dim_campaigns AS
            SELECT campaign_id, restaurant_id, objective
            FROM source.dim_campaigns
        """)

        # Replace original click identifiers with sequential surrogate IDs.
        target.execute("""
            CREATE TEMP TABLE click_id_map AS
            SELECT click_id,
                   ROW_NUMBER() OVER (ORDER BY click_id) AS public_click_id
            FROM (
                SELECT DISTINCT click_id
                FROM (
                    SELECT click_id FROM source.raw_ad_clicks
                    UNION
                    SELECT click_id FROM source.fact_ad_clicks
                ) all_click_ids
                WHERE click_id IS NOT NULL
            )
        """)
        # Publish raw clicks for all-click spend and volume metrics.
        # Use the same surrogate ID map as eligible clicks and attributed orders.
        target.execute("""
            CREATE TABLE raw_ad_clicks AS
            SELECT
                m.public_click_id AS click_id,
                r.restaurant_id,
                r.campaign_id,
                r.click_ts,
                r.cost_inr,
                r.platform
            FROM source.raw_ad_clicks r
            LEFT JOIN click_id_map m USING (click_id)
        """)

        target.execute("""
            CREATE TABLE fact_ad_clicks AS
            SELECT
                m.public_click_id AS click_id,
                c.restaurant_id,
                c.campaign_id,
                c.click_timestamp,
                c.cost_inr,
                c.platform
            FROM source.fact_ad_clicks c
            LEFT JOIN click_id_map m USING (click_id)
        """)

        target.execute("""
            CREATE TABLE fact_ad_impressions AS
            SELECT
                campaign_id,
                impression_date,
                impressions,
                viewable_impressions
            FROM source.fact_ad_impressions
        """)

        # Map attributed click IDs to the same surrogate click IDs and
        # map order IDs independently. Repeated order IDs remain repeated
        # in rows but share one surrogate, preserving DISTINCT counts.
        target.execute("""
            CREATE TEMP TABLE order_id_map AS
            SELECT order_id,
                   ROW_NUMBER() OVER (ORDER BY order_id) AS public_order_id
            FROM (
                SELECT DISTINCT order_id
                FROM source.fact_attributed_orders
                WHERE order_id IS NOT NULL
            )
        """)
        target.execute("""
            CREATE TABLE fact_attributed_orders AS
            SELECT
                cm.public_click_id AS click_id,
                a.campaign_id,
                a.restaurant_id,
                om.public_order_id AS order_id,
                a.click_ts,
                a.order_ts,
                a.items_value_inr,
                a.status
            FROM source.fact_attributed_orders a
            LEFT JOIN click_id_map cm USING (click_id)
            LEFT JOIN order_id_map om USING (order_id)
        """)

        # Validate row counts, key distinct counts, and financial totals.
        checks = [
            ("fact_ad_clicks rows",
             "SELECT COUNT(*) FROM fact_ad_clicks",
             "SELECT COUNT(*) FROM fact_ad_clicks"),
            ("fact_ad_impressions rows",
             "SELECT COUNT(*) FROM fact_ad_impressions",
             "SELECT COUNT(*) FROM fact_ad_impressions"),
            ("fact_attributed_orders rows",
             "SELECT COUNT(*) FROM fact_attributed_orders",
             "SELECT COUNT(*) FROM fact_attributed_orders"),
            ("distinct click IDs",
             "SELECT COUNT(DISTINCT click_id) FROM fact_ad_clicks",
             "SELECT COUNT(DISTINCT click_id) FROM fact_ad_clicks"),
            ("distinct attributed order IDs",
             "SELECT COUNT(DISTINCT order_id) FROM fact_attributed_orders",
             "SELECT COUNT(DISTINCT order_id) FROM fact_attributed_orders"),
            ("raw all-click ad spend",
             "SELECT SUM(cost_inr) FROM raw_ad_clicks",
             "SELECT SUM(cost_inr) FROM raw_ad_clicks"),
            ("eligible ad spend",
             "SELECT SUM(cost_inr) FROM fact_ad_clicks",
             "SELECT SUM(cost_inr) FROM fact_ad_clicks"),
            ("impressions",
             "SELECT SUM(impressions) FROM fact_ad_impressions",
             "SELECT SUM(impressions) FROM fact_ad_impressions"),
            ("delivered attributed revenue",
             """SELECT SUM(items_value_inr) FROM fact_attributed_orders
                WHERE status = 'delivered'""",
             """SELECT SUM(items_value_inr) FROM fact_attributed_orders
                WHERE status = 'delivered'"""),
        ]

        print("\nVALIDATION")
        failures = []
        for label, source_sql, target_sql in checks:
            source_value = source.execute(source_sql).fetchone()[0]
            target_value = target.execute(target_sql).fetchone()[0]
            if isinstance(source_value, (int, float)) and isinstance(target_value, (int, float)):
                equal = abs(source_value - target_value) <= 1e-6
            else:
                equal = source_value == target_value
            print(f"{label}: source={source_value} | public={target_value} | {'PASS' if equal else 'FAIL'}")
            if not equal:
                failures.append(label)

        # Confirm that no customer/contact fields have been copied into
        # any public table. Click/order IDs are surrogate identifiers.
        public_columns = {}
        for table in REQUIRED_COLUMNS:
            public_columns[table] = {
                row[0] for row in target.execute(
                    f"DESCRIBE SELECT * FROM {table}"
                ).fetchall()
            }

        forbidden = {
            "customer_id", "customer_name", "email", "phone",
            "mobile", "address"
        }
        found = {
            f"{table}.{column}"
            for table, columns in public_columns.items()
            for column in columns
            if column.lower() in forbidden
        }
        print(f"Customer/contact columns found: {sorted(found)}")
        if found:
            failures.append("customer/contact columns present")

        target.close()
        target = None

        if failures:
            raise RuntimeError(
                "Validation failed: " + ", ".join(failures) +
                f". Review and delete the generated output only after inspection: {OUTPUT_DB}"
            )

        print("\nSUCCESS")
        print(f"Created: {OUTPUT_DB}")
        print("Source database was opened read-only and not modified.")
        print("This is a reduced public-demo database, not a guarantee of anonymisation.")
    finally:
        if target is not None:
            target.close()
        source.close()

if __name__ == "__main__":
    main()

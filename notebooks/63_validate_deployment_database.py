
from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent

ORIGINAL_DB = PROJECT_DIR / "database" / "tomato_ads.duckdb"
DEPLOYMENT_DB = PROJECT_DIR / "database" / "tomato_ads_deployment.duckdb"

original = duckdb.connect(str(ORIGINAL_DB), read_only=True)
deployment = duckdb.connect(str(DEPLOYMENT_DB), read_only=True)

checks = []

def add_check(name, actual, expected):
    passed = actual == expected
    checks.append((name, actual, expected, passed))

# 1. Verify row counts for all copied tables.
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
]

for table in tables:
    source_count = original.execute(
        f'SELECT COUNT(*) FROM "{table}"'
    ).fetchone()[0]

    deployment_count = deployment.execute(
        f'SELECT COUNT(*) FROM "{table}"'
    ).fetchone()[0]

    add_check(
        f"{table} row count",
        deployment_count,
        source_count
    )

# 2. Verify customer identifiers are absent.
customer_tables = [
    "fact_ad_clicks",
    "fact_attributed_orders",
    "fact_attributed_orders_24h",
    "fact_orders",
]

for table in customer_tables:
    columns = [
        row[0]
        for row in deployment.execute(
            f'DESCRIBE "{table}"'
        ).fetchall()
    ]

    add_check(
        f"{table} customer_id removed",
        "customer_id" not in columns,
        True
    )

# 3. Verify key dashboard and business metrics.
metrics = {
    "Delivered GMV": """
        SELECT SUM(items_value_inr)
        FROM fact_orders
        WHERE status = 'delivered'
    """,
    "Eligible clicks": """
        SELECT COUNT(*) FROM fact_ad_clicks
    """,
    "Ad impressions": """
        SELECT SUM(impressions) FROM fact_ad_impressions
    """,
    "7-day attributed revenue": """
        SELECT SUM(items_value_inr)
        FROM fact_attributed_orders
        WHERE status = 'delivered'
    """,
    "24-hour attributed revenue": """
        SELECT SUM(items_value_inr)
        FROM fact_attributed_orders_24h
        WHERE status = 'delivered'
    """,
    "Raw campaign count": """
        SELECT COUNT(*) FROM raw_campaigns
    """,
}

for name, query in metrics.items():
    source_value = original.execute(query).fetchone()[0]
    deployment_value = deployment.execute(query).fetchone()[0]

    passed = (
        source_value == deployment_value
        if isinstance(source_value, int)
        else abs(float(source_value) - float(deployment_value)) < 0.001
    )

    checks.append((name, deployment_value, source_value, passed))

# 4. Print results.
print("\nDEPLOYMENT DATABASE VALIDATION")
print("==============================")

for name, actual, expected, passed in checks:
    status = "PASS" if passed else "FAIL"
    print(f"{status:5} | {name}")
    print(f"       Actual: {actual} | Expected: {expected}")

passed_count = sum(check[3] for check in checks)

print("\nSUMMARY")
print("-------")
print(f"Passed: {passed_count}/{len(checks)}")
print(f"Failed: {len(checks) - passed_count}/{len(checks)}")

original.close()
deployment.close()

if passed_count != len(checks):
    raise SystemExit("Deployment validation failed.")

import duckdb

con = duckdb.connect("database/tomato_ads.duckdb")

checks = [
    (
        "Cleaned order count",
        """
        SELECT COUNT(*) FROM fact_orders
        """,
        811935
    ),
    (
        "Delivered orders",
        """
        SELECT COUNT(*)
        FROM fact_orders
        WHERE status = 'delivered'
        """,
        766975
    ),
    (
        "Cancelled orders",
        """
        SELECT COUNT(*)
        FROM fact_orders
        WHERE status = 'cancelled'
        """,
        32060
    ),
    (
        "Payment failed orders",
        """
        SELECT COUNT(*)
        FROM fact_orders
        WHERE status = 'payment_failed'
        """,
        12900
    ),
    (
        "Valid advertising clicks",
        """
        SELECT COUNT(*) FROM fact_ad_clicks
        """,
        804508
    ),
    (
        "Total advertising spend",
        """
        SELECT ROUND(SUM(cost_inr), 2)
        FROM fact_ad_clicks
        """,
        7770833.48
    ),
    (
        "Total delivered GMV",
        """
        SELECT ROUND(SUM(items_value_inr), 2)
        FROM fact_orders
        WHERE status = 'delivered'
        """,
        440228493.00
    )
]

print("\nSQL VS PYTHON METRIC RECONCILIATION")
print("===================================")

all_passed = True

for name, query, expected in checks:
    actual = con.execute(query).fetchone()[0]

    passed = round(float(actual), 2) == round(float(expected), 2)

    status = "PASS" if passed else "FAIL"

    print(f"\n{status}: {name}")
    print(f"Expected: {expected:,.2f}")
    print(f"Actual:   {actual:,.2f}")

    if not passed:
        all_passed = False

print("\nFINAL RESULT:")

if all_passed:
    print("ALL METRICS RECONCILED SUCCESSFULLY!")
else:
    print("SOME METRICS DO NOT MATCH. INVESTIGATION REQUIRED.")

con.close()

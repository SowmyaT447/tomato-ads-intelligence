
import sys
import os

sys.path.append(os.path.abspath("."))

from api.sql_engine import validate_sql, execute_read_only_sql

tests = [
    (
        "Simple SELECT",
        "SELECT COUNT(*) FROM fact_ad_clicks",
        True
    ),
    (
        "Valid CTE",
        """
        WITH spend AS (
            SELECT SUM(cost_inr) AS total_spend
            FROM fact_ad_clicks
        ),
        revenue AS (
            SELECT SUM(items_value_inr) AS total_revenue
            FROM fact_attributed_orders
            WHERE status = 'delivered'
        )
        SELECT total_revenue / NULLIF(total_spend, 0) AS roas
        FROM revenue, spend
        """,
        True
    ),
    (
        "Unapproved table",
        "SELECT * FROM secret_table",
        False
    ),
    (
        "DELETE blocked",
        "DELETE FROM fact_orders",
        False
    ),
    (
        "UPDATE blocked",
        "UPDATE fact_orders SET status = 'delivered'",
        False
    ),
    (
        "SELECT star blocked",
        "SELECT * FROM fact_orders",
        False
    ),
    (
        "Customer ID blocked",
        "SELECT customer_id FROM fact_orders",
        False
    ),
    (
        "Multiple statements blocked",
        "SELECT 1; SELECT 2",
        False
    ),
    (
        "Unknown CTE source blocked",
        """
        WITH x AS (
            SELECT * FROM secret_table
        )
        SELECT * FROM x
        """,
        False
    ),
]

passed = 0

print("\nSQL VALIDATOR TESTS")
print("=" * 60)

for name, query, should_pass in tests:

    try:
        validate_sql(query)
        actual_pass = True
        message = "Accepted"

    except Exception as error:
        actual_pass = False
        message = str(error)

    success = actual_pass == should_pass

    if success:
        passed += 1

    print(f"\n{name}")
    print(f"Expected: {'ACCEPT' if should_pass else 'REJECT'}")
    print(f"Actual:   {'ACCEPT' if actual_pass else 'REJECT'}")
    print(f"Result:   {'PASS' if success else 'FAIL'}")

    if not actual_pass:
        print(f"Reason: {message}")


print("\n" + "=" * 60)
print(f"VALIDATOR TESTS PASSED: {passed}/{len(tests)}")

# Also verify that the real ROAS CTE executes.
try:
    result = execute_read_only_sql(tests[1][1])
    print("\nROAS CTE execution result:")
    print(result)
except Exception as error:
    print("\nROAS CTE execution failed:", error)

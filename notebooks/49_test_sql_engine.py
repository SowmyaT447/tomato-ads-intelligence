import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from api.sql_engine import execute_read_only_sql, validate_sql
print("TEST 1: Valid SELECT")
print(
    execute_read_only_sql(
        "SELECT COUNT(*) AS total_clicks FROM fact_ad_clicks"
    ).to_string(index=False)
)

print("\nTEST 2: Valid WITH query")
print(
    execute_read_only_sql(
        "WITH x AS (SELECT COUNT(*) AS n FROM fact_orders) "
        "SELECT n FROM x"
    ).to_string(index=False)
)

print("\nTEST 3: Reject DELETE")
try:
    validate_sql("DELETE FROM fact_orders")
    print("FAILED: DELETE was accepted")
except ValueError as e:
    print("PASSED:", e)

print("\nTEST 4: Reject multiple statements")
try:
    validate_sql("SELECT 1; DROP TABLE fact_orders")
    print("FAILED: Multiple statements were accepted")
except ValueError as e:
    print("PASSED:", e)

print("\nTEST 5: Reject UPDATE inside a CTE")
try:
    validate_sql("WITH x AS (UPDATE fact_orders SET status='x') SELECT * FROM x")
    print("FAILED: UPDATE was accepted")
except ValueError as e:
    print("PASSED:", e)
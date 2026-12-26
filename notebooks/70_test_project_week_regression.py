import sys
import os
import math

sys.path.append(os.path.abspath("."))

from api.analyst import ask_analyst
from api.sql_engine import execute_read_only_sql


question = """
For Kolkata, compare project Week 20 (17 August 2026 to 23 August 2026)
with project Week 21 (24 August 2026 to 30 August 2026).

Return exactly these metrics for both weeks:
1. Total sessions from fact_sessions.
2. Delivered orders: COUNT(DISTINCT order_id) from fact_orders,
   filtering status = 'delivered'.
3. GMV: SUM(items_value_inr) from those delivered orders.
4. Average order value: GMV / delivered orders.
5. Conversion rate: delivered orders * 100.0 / sessions.

IMPORTANT SQL RULES:
- Use the exact date ranges stated above.
- For fact_orders.order_timestamp, use
  DATE(order_timestamp) BETWEEN start_date AND end_date.
  Do not compare the timestamp directly with the end date.
- Do not use attributed clicks, eligible clicks, or click conversion
  to calculate conversion rate.
- Conversion rate must use delivered orders divided by sessions.
- Do not join ad-click or attribution tables.
- Return both weeks in the final result.
- Use explicit output columns:
  week_number, sessions, delivered_orders, gmv_inr,
  avg_order_value_inr, conversion_rate_percent.
- Do not use ISO week numbers.
"""

EXPECTED = {
    20: {
        "sessions": 19664,
        "delivered_orders": 3344,
        "gmv_inr": 1895020,
        "avg_order_value_inr": 566.69,
        "conversion_rate_percent": 17.0057,
    },
    21: {
        "sessions": 19382,
        "delivered_orders": 2704,
        "gmv_inr": 1498844,
        "avg_order_value_inr": 554.31,
        "conversion_rate_percent": 13.9511,
    },
}


def close_enough(actual, expected, tolerance=0.02):
    return (
        actual is not None
        and math.isclose(
            float(actual),
            float(expected),
            rel_tol=0,
            abs_tol=tolerance
        )
    )


def main():
    print("=" * 65)
    print("GENAI PROJECT-WEEK REGRESSION TEST")
    print("=" * 65)

    print("\nCalling GenAI analyst...")
    result = ask_analyst(question)

    sql = result.get("sql")

    if not sql:
        raise ValueError("GenAI analyst did not generate SQL.")

    print("\nGenerated SQL:")
    print(sql)

    df = execute_read_only_sql(sql, limit=500)

    if df is None or df.empty:
        raise ValueError("Generated SQL returned no data.")

    print("\nGenerated result:")
    print(df.to_string(index=False))

    required_columns = [
        "week_number",
        "sessions",
        "delivered_orders",
        "gmv_inr",
        "avg_order_value_inr",
        "conversion_rate_percent",
    ]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required result columns: {missing}"
        )

    failures = []

    for week, expected_metrics in EXPECTED.items():
        rows = df[df["week_number"] == week]

        if len(rows) != 1:
            failures.append(
                f"Week {week}: expected exactly one row."
            )
            continue

        row = rows.iloc[0]

        for metric, expected_value in expected_metrics.items():
            actual_value = row[metric]

            if not close_enough(actual_value, expected_value):
                failures.append(
                    f"Week {week} {metric}: "
                    f"expected {expected_value}, got {actual_value}"
                )

    print("\n" + "=" * 65)

    if failures:
        print("REGRESSION TEST: FAIL")
        for failure in failures:
            print("-", failure)
    else:
        print("REGRESSION TEST: PASS")
        print("Both project weeks match the verified reference metrics.")

    print("=" * 65)


if __name__ == "__main__":
    main()

import sys
import os
import json
import math
import hashlib
import duckdb
import pandas as pd

sys.path.append(os.path.abspath("."))

from api.analyst import ask_analyst
from api.sql_engine import execute_read_only_sql


# ============================================================
# CONFIGURATION
# ============================================================

DB_PATH = "database/tomato_ads_deployment.duckdb"
OUTPUT_PATH = "reports/M6_evaluation_results.csv"
CACHE_PATH = "reports/M6_ai_response_cache.json"

TOLERANCE = 0.01
EVALUATION_VERSION = "v2"


# ============================================================
# 20 NUMERICAL EVALUATION TESTS
# ============================================================

tests = [
    {
        "id": 1,
        "question": "How many eligible ad clicks are there?",
        "reference_sql": """
            SELECT COUNT(*) AS value
            FROM fact_ad_clicks
        """,
        "expected_value": 804508
    },
    {
        "id": 2,
        "question": "How many total ad impressions are there?",
        "reference_sql": """
            SELECT SUM(impressions) AS value
            FROM fact_ad_impressions
        """,
        "expected_value": 35090638
    },
    {
        "id": 3,
        "question": "What is the total eligible ad spend in INR?",
        "reference_sql": """
            SELECT SUM(cost_inr) AS value
            FROM fact_ad_clicks
        """,
        "expected_value": 7770833.48
    },
    {
        "id": 4,
        "question": "How many delivered orders were attributed to ads within seven days?",
        "reference_sql": """
            SELECT COUNT(DISTINCT order_id) AS value
            FROM fact_attributed_orders
            WHERE status = 'delivered'
        """,
        "expected_value": 50726
    },
    {
        "id": 5,
        "question": "What is the total seven-day attributed revenue from delivered ad orders in INR?",
        "reference_sql": """
            SELECT SUM(items_value_inr) AS value
            FROM fact_attributed_orders
            WHERE status = 'delivered'
        """,
        "expected_value": 29247342
    },
    {
        "id": 6,
        "question": "What is the overall click-through rate as a percentage?",
        "reference_sql": """
            SELECT
                COUNT(*) * 100.0 /
                (SELECT SUM(impressions)
                 FROM fact_ad_impressions) AS value
            FROM fact_ad_clicks
        """,
        "expected_value": 2.2926570899
    },
    {
        "id": 7,
        "question": "What is the seven-day attributed ROAS using eligible ad spend as the denominator?",
        "reference_sql": """
            SELECT
                (
                    SELECT SUM(items_value_inr)
                    FROM fact_attributed_orders
                    WHERE status = 'delivered'
                )
                /
                NULLIF(
                    (
                        SELECT SUM(cost_inr)
                        FROM fact_ad_clicks
                    ),
                    0
                ) AS value
        """,
        "expected_value": 3.763732
    },
    {
        "id": 8,
        "question": "How many restaurants are there?",
        "reference_sql": """
            SELECT COUNT(DISTINCT restaurant_id) AS value
            FROM dim_restaurants
        """,
        "expected_value": 1080
    },
    {
        "id": 9,
        "question": "How many restaurants have Boost campaigns?",
        "reference_sql": """
            SELECT COUNT(DISTINCT restaurant_id) AS value
            FROM raw_campaigns
        """,
        "expected_value": 411
    },
    {
        "id": 10,
        "question": "What is the overall delivered GMV in INR?",
        "reference_sql": """
            SELECT SUM(items_value_inr) AS value
            FROM fact_orders
            WHERE status = 'delivered'
        """,
        "expected_value": 440228493
    },
    {
        "id": 11,
        "question": "What is the 24-hour attributed ROAS using raw ad spend?",
        "reference_sql": """
            SELECT
                (
                    SELECT SUM(items_value_inr)
                    FROM fact_attributed_orders_24h
                    WHERE status = 'delivered'
                )
                /
                NULLIF(
                    (
                        SELECT SUM(cost_inr)
                        FROM raw_ad_clicks
                    ),
                    0
                ) AS value
        """,
        "expected_value": 3.1242563649
    },
    {
        "id": 12,
        "question": "How many total delivered orders are there?",
        "reference_sql": """
            SELECT COUNT(*) AS value
            FROM fact_orders
            WHERE status = 'delivered'
        """,
        "expected_value": 766975
    },
    {
        "id": 13,
        "question": "How many orders were cancelled?",
        "reference_sql": """
            SELECT COUNT(*) AS value
            FROM fact_orders
            WHERE status = 'cancelled'
        """,
        "expected_value": 32060
    },
    {
        "id": 14,
        "question": "How many orders had payment failures?",
        "reference_sql": """
            SELECT COUNT(*) AS value
            FROM fact_orders
            WHERE status = 'payment_failed'
        """,
        "expected_value": 12900
    },
    {
        "id": 15,
        "question": "How many distinct cities are present in the fact_orders table?",
        "reference_sql": """
            SELECT COUNT(DISTINCT city) AS value
            FROM fact_orders
        """,
        "expected_value": 9
    },
    {
        "id": 16,
        "question": "How many raw ad clicks were recorded, including clicks outside campaign dates?",
        "reference_sql": """
            SELECT COUNT(*) AS value
            FROM raw_ad_clicks
        """,
        "expected_value": 804876
    },
    {
        "id": 17,
        "question": "How many total user sessions are recorded across all cities and platforms?",
        "reference_sql": """
            SELECT SUM(sessions) AS value
            FROM fact_sessions
        """,
        "expected_value": 4520144
    },
    {
        "id": 18,
        "question": "How many distinct restaurant cuisines are represented in the dataset?",
        "reference_sql": """
            SELECT COUNT(DISTINCT cuisine) AS value
            FROM dim_restaurants
        """,
        "expected_value": 8
    },
    {
        "id": 19,
        "question": "What is the average order value of delivered orders in INR?",
        "reference_sql": """
            SELECT
                SUM(items_value_inr) / NULLIF(COUNT(*), 0) AS value
            FROM fact_orders
            WHERE status = 'delivered'
        """,
        "expected_value": 573.98
    },
    {
        "id": 20,
        "question": "What is the highest 24-hour ad click conversion rate across cuisines as a percentage?",
        "reference_sql": """
            WITH eligible AS (
                SELECT
                    dr.cuisine,
                    COUNT(DISTINCT fac.click_id) AS eligible_clicks
                FROM fact_ad_clicks fac
                JOIN dim_restaurants dr
                    ON fac.restaurant_id = dr.restaurant_id
                GROUP BY dr.cuisine
            ),
            converting AS (
                SELECT
                    dr.cuisine,
                    COUNT(DISTINCT fao.click_id) AS converting_clicks
                FROM fact_attributed_orders_24h fao
                JOIN dim_restaurants dr
                    ON fao.restaurant_id = dr.restaurant_id
                WHERE fao.status = 'delivered'
                GROUP BY dr.cuisine
            ),
            rates AS (
                SELECT
                    e.cuisine,
                    COALESCE(c.converting_clicks, 0) * 100.0
                        / NULLIF(e.eligible_clicks, 0)
                        AS conversion_rate
                FROM eligible e
                LEFT JOIN converting c
                    ON e.cuisine = c.cuisine
            )
            SELECT MAX(conversion_rate) AS value
            FROM rates
        """,
        "expected_value": 5.9584859585
    }
]


# ============================================================
# CACHE FUNCTIONS
# ============================================================

def load_cache():
    if not os.path.exists(CACHE_PATH):
        return {}

    try:
        with open(CACHE_PATH, "r", encoding="utf-8") as file:
            cache = json.load(file)

        return cache if isinstance(cache, dict) else {}

    except (json.JSONDecodeError, OSError):
        print("Warning: Cache could not be read. Starting with empty cache.")
        return {}


def save_cache(cache):
    temporary_path = CACHE_PATH + ".tmp"

    with open(temporary_path, "w", encoding="utf-8") as file:
        json.dump(cache, file, indent=4, ensure_ascii=False)

    os.replace(temporary_path, CACHE_PATH)


def make_cache_key(test):
    question = test["question"].strip().lower()
    question_hash = hashlib.sha256(
        question.encode("utf-8")
    ).hexdigest()[:12]

    return f"{EVALUATION_VERSION}:{test['id']}:{question_hash}"


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_reference_value(connection, query):
    result = connection.execute(query).fetchone()
    return result[0] if result else None


def get_numeric_value(value):
    if value is None:
        return None

    try:
        numeric_value = float(value)

        if not math.isfinite(numeric_value):
            return None

        return numeric_value

    except (ValueError, TypeError):
        return None


def get_ai_value(result):
    if not isinstance(result, dict):
        return None

    return get_numeric_value(result.get("value"))



def get_sql_value(sql):
    """
    Execute generated SQL through the application's
    read-only SQL execution and validation function.

    Extract the first numeric value from the first row.
    """

    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("AI did not generate SQL.")

    query_result = execute_read_only_sql(sql, limit=500)

    if query_result is None:
        raise ValueError("SQL execution returned no result.")

    if isinstance(query_result, pd.DataFrame):
        if query_result.empty:
            raise ValueError("Generated SQL returned no rows.")

        for value in query_result.iloc[0]:
            numeric_value = get_numeric_value(value)

            if numeric_value is not None:
                return numeric_value

        raise ValueError("Generated SQL returned no numeric value.")

    raise TypeError(
        "Unexpected SQL execution result. Expected a pandas DataFrame."
    )


def values_match(actual, expected):
    actual_number = get_numeric_value(actual)
    expected_number = get_numeric_value(expected)

    if actual_number is None or expected_number is None:
        return False

    return abs(actual_number - expected_number) <= TOLERANCE


def is_rate_limit_error(error):
    message = str(error).lower()

    return (
        "429" in message
        or "rate_limit" in message
        or "requests per day" in message
        or "quota" in message
    )


# ============================================================
# MAIN EVALUATION
# ============================================================

def main():

    print("\n" + "=" * 70)
    print("TOMATO ADS - GENAI ANALYST EVALUATION")
    print("=" * 70)

    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(
            f"Deployment database not found: {DB_PATH}"
        )

    os.makedirs("reports", exist_ok=True)

    connection = duckdb.connect(DB_PATH, read_only=True)

    cache = load_cache()
    results = []

    cache_hits = 0
    new_api_calls = 0
    rate_limit_reached = False

    try:
        for test in tests:

            test_id = test["id"]
            question = test["question"]
            expected = test["expected_value"]

            print("\n" + "-" * 70)
            print(f"TEST {test_id}: {question}")
            print("-" * 70)

            reference_value = get_reference_value(
                connection,
                test["reference_sql"]
            )

            ai_result = None
            source = "API"
            error_message = ""

            cache_key = make_cache_key(test)

            # ------------------------------------------------
            # CHECK CACHE
            # ------------------------------------------------

            if cache_key in cache:

                ai_result = cache[cache_key]
                source = "CACHE"
                cache_hits += 1

                print("Using cached AI response.")

            else:

                if rate_limit_reached:
                    print("Skipped because the API quota was exhausted.")

                    results.append({
                        "id": test_id,
                        "question": question,
                        "expected_value": expected,
                        "reference_value": reference_value,
                        "ai_value": None,
                        "sql_value": None,
                        "generated_sql": "",
                        "ai_answer": "",
                        "headline_check": "NOT RUN",
                        "source": "NOT RUN",
                        "status": "RATE LIMITED",
                        "error": "Skipped after rate limit."
                    })

                    continue

                try:
                    ai_result = ask_analyst(question)
                    new_api_calls += 1

                    if not isinstance(ai_result, dict):
                        raise ValueError("Invalid AI response format.")

                    if not ai_result.get("sql"):
                        raise ValueError("AI did not return executable SQL.")

                    # Cache the complete response. Numerical correctness
                    # is checked separately below.
                    cache[cache_key] = ai_result
                    save_cache(cache)

                except Exception as error:

                    error_message = str(error)

                    if is_rate_limit_error(error):
                        rate_limit_reached = True
                        status = "RATE LIMITED"
                    else:
                        status = "ERROR"

                    print(f"Status: {status}")
                    print(error_message)

                    results.append({
                        "id": test_id,
                        "question": question,
                        "expected_value": expected,
                        "reference_value": reference_value,
                        "ai_value": None,
                        "sql_value": None,
                        "generated_sql": "",
                        "ai_answer": "",
                        "headline_check": "NOT RUN",
                        "source": source,
                        "status": status,
                        "error": error_message
                    })

                    continue

            # ------------------------------------------------
            # VALIDATE AI RESPONSE
            # ------------------------------------------------

            ai_value = get_ai_value(ai_result)
            ai_answer = str(ai_result.get("answer", ""))
            generated_sql = str(ai_result.get("sql", ""))

            sql_value = None
            headline_check = "MISSING"
            sql_error = ""

            try:
                sql_value = get_sql_value(generated_sql)

                if ai_value is None:
                    headline_check = "MISSING"
                elif values_match(ai_value, sql_value):
                    headline_check = "MATCH"
                else:
                    headline_check = "MISMATCH"

            except Exception as error:
                sql_error = str(error)

            # Numerical accuracy is based on independently executing
            # the AI-generated SQL and comparing it with reference SQL.
            if values_match(sql_value, reference_value):
                status = "PASS"
            else:
                status = "FAIL"

            print(f"Expected value: {expected}")
            print(f"Reference SQL value: {reference_value}")
            print(f"AI headline value: {ai_value}")
            print(f"Generated SQL value: {sql_value}")
            print(f"Headline check: {headline_check}")
            print(f"Response source: {source}")
            print(f"Generated SQL:\n{generated_sql}")
            print(f"Status: {status}")

            if sql_error:
                print(f"SQL execution error: {sql_error}")

            results.append({
                "id": test_id,
                "question": question,
                "expected_value": expected,
                "reference_value": reference_value,
                "ai_value": ai_value,
                "sql_value": sql_value,
                "generated_sql": generated_sql,
                "ai_answer": ai_answer,
                "headline_check": headline_check,
                "source": source,
                "status": status,
                "error": sql_error
            })

    finally:
        connection.close()

    # ========================================================
    # SAVE EVALUATION RESULTS
    # ========================================================

    results_df = pd.DataFrame(results)
    results_df.to_csv(OUTPUT_PATH, index=False)

    passed = (results_df["status"] == "PASS").sum()
    failed = (results_df["status"] == "FAIL").sum()
    rate_limited = (results_df["status"] == "RATE LIMITED").sum()
    errors = (results_df["status"] == "ERROR").sum()

    evaluated = passed + failed

    headline_matches = (
        results_df["headline_check"] == "MATCH"
    ).sum()

    headline_missing = (
        results_df["headline_check"] == "MISSING"
    ).sum()

    headline_mismatches = (
        results_df["headline_check"] == "MISMATCH"
    ).sum()

    print("\n" + "=" * 70)
    print("FINAL EVALUATION SUMMARY")
    print("=" * 70)

    print(f"Tests defined: {len(tests)}")
    print(f"Tests recorded: {len(results_df)}")
    print(f"Passed SQL accuracy tests: {passed}")
    print(f"Failed SQL accuracy tests: {failed}")
    print(f"Rate limited: {rate_limited}")
    print(f"Errors: {errors}")

    print("\nHeadline value validation:")
    print(f"Matched SQL result: {headline_matches}")
    print(f"Missing headline value: {headline_missing}")
    print(f"Headline value mismatch: {headline_mismatches}")

    print("\nAPI usage:")
    print(f"Cache hits: {cache_hits}")
    print(f"New API calls: {new_api_calls}")

    if evaluated:
        accuracy = passed / evaluated * 100
        print(f"\nSQL accuracy: {accuracy:.2f}%")
    else:
        print("\nSQL accuracy: Not available")

    print(f"\nEvaluation CSV: {OUTPUT_PATH}")
    print(f"AI response cache: {CACHE_PATH}")

    print("\nImportant:")
    print("- SQL accuracy is checked against independent reference SQL.")
    print("- Headline value validation is reported separately.")
    print("- Privacy refusal tests are not included in numerical accuracy.")
    print("- A missing headline value does not hide a correct SQL result.")
    print("- Cached responses are reused for this evaluation version.")

    print("=" * 70)


if __name__ == "__main__":
    main()

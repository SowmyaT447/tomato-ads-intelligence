
import json
import re
import tomllib
import math
import os
from datetime import date, datetime, timedelta
from pathlib import Path

import yaml
from groq import Groq
from openai import OpenAI

from api.sql_engine import execute_read_only_sql


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

SECRETS_PATH = PROJECT_DIR / ".streamlit" / "secrets.toml"
SEMANTIC_PATH = PROJECT_DIR / "config" / "semantic_layer.yaml"

GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"


# ==================================================
# 2. LOAD API KEY AND SEMANTIC LAYER
# ==================================================

def load_clients():
    secrets = {}
    if SECRETS_PATH.exists():
        with open(SECRETS_PATH, "rb") as file:
            secrets = tomllib.load(file)
    groq_key = os.getenv("GROQ_API_KEY") or secrets.get("GROQ_API_KEY")
    gemini_key = os.getenv("GEMINI_API_KEY") or secrets.get("GEMINI_API_KEY")
    clients = []
    if groq_key:
        clients.append(("Groq", Groq(api_key=groq_key), GROQ_MODEL))
    if gemini_key:
        clients.append(("Gemini", OpenAI(api_key=gemini_key, base_url=GEMINI_BASE_URL), GEMINI_MODEL))
    if not clients:
        raise ValueError("No AI provider API key is configured.")
    return clients


def create_chat_completion(messages, max_tokens):
    errors = []
    for provider_name, client, model in load_clients():
        try:
            print(f"AI PROVIDER ATTEMPT: {provider_name} ({model})")
            token_limit = (
                {"max_completion_tokens": max_tokens}
                if provider_name == "Groq"
                else {"max_tokens": max_tokens}
            )
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0,
                **token_limit
            )
            if not response.choices or not response.choices[0].message.content:
                raise ValueError(f"{provider_name} returned an empty response.")
            print(f"AI PROVIDER SUCCESS: {provider_name}")
            return response
        except Exception as error:
            print(f"AI PROVIDER ERROR ({provider_name}): {type(error).__name__}: {error}")
            errors.append(f"{provider_name}: {type(error).__name__}: {error}")
    raise RuntimeError("All configured AI providers failed. " + " | ".join(errors))


def load_semantic_layer():

    if not SEMANTIC_PATH.exists():
        raise FileNotFoundError("Semantic layer YAML file not found.")

    with open(SEMANTIC_PATH, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


# ==================================================
# 3. JSON RESPONSE PARSER
# ==================================================

def parse_json_response(content):

    if not content:
        raise ValueError("The AI returned an empty response.")

    content = content.strip()

    content = re.sub(
        r"^```(?:json)?\s*",
        "",
        content,
        flags=re.IGNORECASE
    )

    content = re.sub(
        r"\s*```$",
        "",
        content
    )

    return json.loads(content)


# ==================================================
# 4. GENERATE SQL FROM BUSINESS QUESTION
# ==================================================

def generate_sql(client, question, semantic_layer):

    prompt = f"""
You are a senior data analyst for Tomato Ads.

Translate the business question into accurate DuckDB SQL.

SEMANTIC LAYER:
{yaml.safe_dump(semantic_layer, sort_keys=False)}

ACTUAL PUBLIC DATABASE SCHEMA:

The deployed public demo database contains ONLY these six tables:

1. dim_restaurants:
   restaurant_id, restaurant_name, city, cuisine

2. dim_campaigns:
   campaign_id, restaurant_id, objective

3. raw_ad_clicks:
   click_id, restaurant_id, campaign_id,
   click_ts, cost_inr, platform

4. fact_ad_clicks:
   click_id, restaurant_id, campaign_id,
   click_timestamp, cost_inr, platform

5. fact_ad_impressions:
   campaign_id, impression_date,
   impressions, viewable_impressions

6. fact_attributed_orders:
   click_id, campaign_id, restaurant_id,
   order_id, click_ts, order_ts,
   items_value_inr, status

IMPORTANT PUBLIC-DATABASE LIMITATIONS:
- fact_orders is NOT present. Do not query it.
- raw_ad_clicks is present and contains all raw advertising clicks.
- fact_sessions is NOT present.
- fact_attributed_orders_24h is NOT present.
- Only seven-day attributed orders are available.
- Total delivered GMV across all orders, including unattributed orders,
  cannot be calculated from this public database.
- For delivered seven-day attributed revenue, use fact_attributed_orders
  and filter status = 'delivered'.
- Never label seven-day attributed revenue as total GMV.

VALID RELATIONSHIPS:

- fact_ad_clicks.restaurant_id = dim_restaurants.restaurant_id
- fact_ad_clicks.campaign_id = dim_campaigns.campaign_id
- fact_attributed_orders.restaurant_id = dim_restaurants.restaurant_id
- fact_attributed_orders.campaign_id = dim_campaigns.campaign_id

IMPORTANT METRIC DEFINITIONS:

A. ELIGIBLE CLICKS
Use fact_ad_clicks. It already contains eligible clicks only.
COUNT(DISTINCT click_id).

B. TOTAL AD SPEND
Use SUM(cost_inr) FROM raw_ad_clicks. This includes all raw clicks,
including clicks excluded from eligibility-based attribution.

C. ELIGIBLE AD SPEND
Use SUM(cost_inr) FROM fact_ad_clicks. This is a separate metric
and must not be substituted for total ad spend.

D. IMPRESSIONS
Use SUM(impressions) FROM fact_ad_impressions.

E. SEVEN-DAY ATTRIBUTED REVENUE
Use fact_attributed_orders.
Filter status = 'delivered'.
Sum items_value_inr.
This is attributed revenue, NOT total GMV.

F. TOTAL DELIVERED GMV
The public database does not contain fact_orders.
If the user asks for total delivered GMV across all orders,
return a clarification explaining that this metric is unavailable
in the public demo database. Do not substitute attributed revenue.

G. ATTRIBUTED ROAS
The public database contains raw_ad_clicks for all-click spend.
For an explicitly requested raw-spend ROAS, use raw_ad_clicks as
the spend denominator only when the requested revenue attribution
definition is supported and clearly label the attribution window.
Do not claim 24-hour ROAS unless the required 24-hour attribution
source is available. Eligible spend is available from fact_ad_clicks
if explicitly requested.

PROJECT WEEK DEFINITION:
The deployed public database does not include a calendar or daily
orders table. Do not answer project-week GMV trend questions from it.

CRITICAL ATTRIBUTION DISTINCTION:

The public demo database contains only seven-day attributed orders
in fact_attributed_orders. It does not contain the 24-hour attribution
table or the raw click source required for the original raw-spend
ROAS calculation.

- Do not generate SQL against fact_attributed_orders_24h.
- Use raw_ad_clicks for total ad spend and total raw click counts.
- Use fact_ad_clicks for eligible click and eligible spend metrics.
- Do not claim that seven-day attributed revenue is total GMV.
- Do not claim that seven-day attributed ROAS is 24-hour ROAS.
- A request for 24-hour attributed ROAS must receive a clarification
  that the required sources are unavailable in the public demo database.
- A request about activity in the most recent 24 hours is different
  from a 24-hour attribution window. Apply a recent-date filter only
  when the user explicitly asks for recent activity and the available
  table supports that date filter.

CLICK CONVERSION RATE - CRITICAL METRIC DEFINITION:

Click conversion rate measures the percentage of distinct eligible
ad clicks that resulted in at least one delivered attributed order.

Formula:

COUNT(DISTINCT converting click_id)
/
COUNT(DISTINCT eligible click_id)
* 100

For click conversion questions:

1. The public demo supports only seven-day attributed orders.
2. Use fact_ad_clicks as the eligible-click denominator.
3. Use fact_attributed_orders as the seven-day attributed-order source.
4. Count DISTINCT click_id from the attributed-order table for the numerator.
5. Filter attributed orders to status = 'delivered'.
6. Never use COUNT(DISTINCT order_id) as the numerator for click conversion rate.
7. A single click may generate multiple orders, but it must count only once.
8. If the user explicitly requests 24-hour click conversion, explain that
   the required 24-hour attribution table is unavailable in the public demo.
9. When grouping by cuisine or city, use dim_restaurants to obtain the dimension.
10. Calculate click denominators and converting-click numerators separately
    using CTEs to avoid multiplication from joins.

IMPORTANT DISTINCTION:

- Click conversion rate =
  distinct converting clicks / eligible clicks.

- Order-to-click ratio =
  distinct attributed orders / eligible clicks.

These are different metrics. Never label an
order-to-click ratio as click conversion rate.

STRICT SQL AND SECURITY RULES:

1. Generate only SELECT or WITH queries.
2. Use only the actual tables and columns listed above.
3. Never generate INSERT, UPDATE, DELETE, DROP,
   CREATE, ALTER, COPY, ATTACH or other write operations.
4. Never reference customer_id or expose personal data.
5. Never use SELECT *, including when selecting from a CTE.
   Every final SELECT must explicitly list all required columns.
6. Use explicit column names and meaningful aliases.
7. Do not invent tables, columns or relationships.
8. Avoid unnecessary joins.
9. Do not multiply spend through one-to-many joins.
10. Do not call attributed ROAS incremental ROAS.
11. Do not claim causality from descriptive comparisons.
12. If the question is genuinely ambiguous, ask for
    clarification instead of guessing.
13. Do not add arbitrary date filters.
14. Use NULLIF to protect division from zero.
15. Use exact dataset status values.
16. Return one numeric result for numerical questions.
17. Use COUNT(DISTINCT order_id) when appropriate.
18. Do not expose customer-level identifiers.
19. For multi-CTE analytical queries, explicitly list
    every output column in the final SELECT statement.
20. Never use SELECT * in the final query, even if
    all columns come from a previously defined CTE.
21. For week-over-week comparisons, return both periods,
    their metrics, and percentage changes when requested.

Return valid JSON only:

{{
  "sql": "SELECT ...",
  "clarification": null
}}

For clarification:

{{
  "sql": null,
  "clarification": "Please clarify your question."
}}

USER QUESTION:
{question}
"""

    response = create_chat_completion(
        messages=[
            {
                "role": "system",
                "content": (
                    "Generate accurate, read-only DuckDB SQL "
                    "using only the supplied actual database schema. "
                    "Return valid JSON only."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        max_tokens=4000
    )

    if not response.choices:
         raise ValueError("Groq returned no response choices.")

    choice = response.choices[0]
    content = choice.message.content

    if not content:
        print("GROQ EMPTY RESPONSE")
        print("Finish reason:", choice.finish_reason)
        print("Usage:", response.usage)

        raise ValueError(
            f"Groq returned empty content. "
            f"Finish reason: {choice.finish_reason}"
        )

    return parse_json_response(content)

# ==================================================
# 5. EXPLAIN SQL RESULTS
# ==================================================


def explain_results(client, question, sql, results):

    # Send only 8 sample rows to Groq.
    # The complete results remain available for charts.
    preview_rows = results.head(8)

    result_text = preview_rows.to_json(
        orient="records",
        indent=2,
        date_format="iso"
    )

    prompt = f"""
You are a careful Tomato Ads business analyst.

QUESTION:
{question}

SQL:
{sql}

TOTAL ROWS RETURNED:
{len(results)}

COLUMNS:
{list(results.columns)}

SAMPLE RESULTS (first 8 rows only):
{result_text}

RULES:
- The sample contains only the first 8 rows.
- Do not calculate full-dataset totals or averages
  from this sample.
- Do not claim these are the highest or lowest records.
- Explain what the query returned accurately.
- Mention relevant numbers and units.
- Do not invent missing information.
- Distinguish correlation from causation.
- Never call attributed ROAS incremental ROAS.
- Mention limitations only when supported by the data.
- Do not describe the defined raw ad spend denominator
  as an error merely because it includes clicks outside
  campaign dates.
- Explain the attribution window separately from
  the ad spend measurement.
- Do not claim that attributed revenue proves causal
  or incremental impact.
- The SQL result is the source of truth for numbers and dates.
- Date columns in RESULTS are ISO-formatted date/time strings,
  not Unix epoch timestamps. Describe them as calendar dates.
- For time-series results, compare the first and last values and
  describe increases, decreases, peaks, or fluctuations accurately.
- Do not say a metric grew steadily if the values later decline
  or fluctuate. Do not infer a trend beyond the dates shown.
- Do not change or recalculate the SQL result.
- Do not return null when a numerical result exists.
- Return valid JSON only, using exactly the JSON object below.

Return:
{{
  "answer": "Business explanation",
  "value": "Main headline number or label"
}}
"""

    response = create_chat_completion(
        messages=[
            {
                "role": "system",
                "content": (
                    "Explain business data accurately. "
                    "Use only the supplied sample and metadata. "
                    "Never infer full-dataset statistics from "
                    "a partial sample. Return valid JSON only."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        max_tokens=500
    )

    if not response.choices:
        raise ValueError("Groq returned no explanation response choices.")

    content = response.choices[0].message.content

    if not content:
        choice = response.choices[0]
        raise ValueError(
            "Groq returned an empty explanation. "
            f"Finish reason: {choice.finish_reason}"
        )

    return parse_json_response(content)


# ==================================================
# 6. BUILD A SAFE FALLBACK EXPLANATION
# ==================================================

def build_fallback_explanation(question, results):
    """
    Provide a deterministic response from DuckDB output when
    the separate AI explanation call is unavailable.
    Do not invent totals or business interpretations.
    """
    row_count = len(results)
    columns = ", ".join(str(column) for column in results.columns)

    if row_count == 1:
        values = results.iloc[0].to_dict()
        details = "; ".join(
            f"{column}: {value}"
            for column, value in values.items()
        )
        return (
            f"The query completed successfully and returned one row. "
            f"Results: {details}."
        )

    return (
        f"The query completed successfully and returned {row_count} rows "
        f"with these fields: {columns}. The chart data is included in the "
        f"response. The AI narrative service was unavailable, so no further "
        f"interpretation is provided."
    )


# ==================================================
# 7. EXTRACT HEADLINE VALUE FROM DUCKDB
# ==================================================

def extract_headline_value(results):

    """
    Extract a headline numeric metric only when
    the SQL result contains exactly one row.

    Multi-row results do not have one universal
    headline value.
    """

    if results is None or results.empty:
        return None

    # Do not arbitrarily select the first row
    # from a multi-row result.
    if len(results) != 1:
        return None

    priority_keywords = [
        "conversion_rate",
        "roas",
        "revenue",
        "gmv",
        "ctr",
        "aov",
        "rate",
        "percentage",
        "pct"
    ]

    for keyword in priority_keywords:

        matching_columns = [
            column for column in results.columns
            if keyword in column.lower()
        ]

        for column in matching_columns:

            value = results.iloc[0][column]

            if hasattr(value, "item"):
                value = value.item()

            if isinstance(value, (int, float)):
                if math.isfinite(value):
                    return value

    # Fallback for single-row queries without
    # a recognised metric column.
    numeric_columns = results.select_dtypes(
        include="number"
    ).columns

    if len(numeric_columns) == 0:
        return None

    value = results.iloc[0][numeric_columns[0]]

    if hasattr(value, "item"):
        value = value.item()

    if isinstance(value, (int, float)):
        if isinstance(value, float) and not math.isfinite(value):
            return None

        return value

    return None


# ==================================================
# 7. BUILD CHART-READY DATA FROM QUERY RESULTS
# ==================================================

def _is_iso_date(value):
    """Return True when a string is an ISO date or datetime."""
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except (TypeError, ValueError):
        return False


def build_chart_payload(results):
    """
    Return a compact chart specification for multi-row results
    with one categorical/date column and at least one numeric column.
    Values come directly from DuckDB; no chart is created for
    single-row KPI results or unsupported result shapes.
    """

    if results is None or results.empty or len(results) < 2:
        return None

    numeric_columns = list(
        results.select_dtypes(include="number").columns
    )
    category_columns = [
        column for column in results.columns
        if column not in numeric_columns
    ]

    if not numeric_columns or not category_columns:
        return None

    x_key = category_columns[0]

    # Treat native date/datetime columns and consistently ISO-formatted
    # date strings as time-series dimensions.
    x_values = results[x_key].dropna()
    is_date_axis = False

    if len(x_values) > 0:
        first_value = x_values.iloc[0]
        if isinstance(first_value, (date, datetime)):
            is_date_axis = True
        elif isinstance(first_value, str):
            try:
                datetime.fromisoformat(first_value.replace("Z", "+00:00"))
                is_date_axis = all(
                    isinstance(value, str)
                    and _is_iso_date(value)
                    for value in x_values
                )
            except ValueError:
                is_date_axis = False

    chart_data = json.loads(
        results[[x_key] + numeric_columns].head(100).to_json(
            orient="records",
            date_format="iso"
        )
    )

    return {
        "chart_type": "line" if is_date_axis else "bar",
        "x_key": x_key,
        "series": [
            {"data_key": column, "label": column}
            for column in numeric_columns
        ],
        "data": chart_data
    }


# ==================================================
# 8. MAIN ANALYST FUNCTION
# ==================================================

def ask_analyst(question):

    # --------------------------------------------------
    # 1. Validate input
    # --------------------------------------------------

    if not isinstance(question, str) or not question.strip():

        return {
            "answer": "Please enter a business question.",
            "value": None,
            "sql": None
        }

    question = question.strip()

    # --------------------------------------------------
    # 2. Validate relative date requests against data coverage
    # --------------------------------------------------

    relative_period = re.search(
        r"\b(?:last|past|previous)\s+\d+\s+(?:days?|weeks?|months?)\b",
        question,
        re.IGNORECASE
    )

    if relative_period:
        question_lower = question.lower()

        # Select the date-bearing table most relevant to the question.
        if any(term in question_lower for term in ("impression", "viewable")):
            date_table, date_column = "fact_ad_impressions", "impression_date"
        elif any(term in question_lower for term in ("revenue", "order", "gmv", "conversion")):
            date_table, date_column = "fact_attributed_orders", "order_ts"
        elif any(term in question_lower for term in ("spend", "click", "cost", "campaign")):
            date_table, date_column = "fact_ad_clicks", "click_timestamp"
        else:
            date_table, date_column = None, None

        if date_table and date_column:
            try:
                coverage = execute_read_only_sql(
                    f"SELECT MIN({date_column}) AS min_date, "
                    f"MAX({date_column}) AS max_date FROM {date_table}"
                )

                if coverage is not None and not coverage.empty:
                    min_date = coverage.iloc[0]["min_date"]
                    max_date = coverage.iloc[0]["max_date"]

                    if min_date is not None and max_date is not None:
                        min_day = date.fromisoformat(str(min_date)[:10])
                        max_day = date.fromisoformat(str(max_date)[:10])
                        today = date.today()

                        # If the latest available record is more than seven
                        # days old, "last/past N" cannot mean the current period.
                        if max_day < today - timedelta(days=7):
                            return {
                                "answer": (
                                    f"The public demo data for {date_table} "
                                    f"covers {min_day.isoformat()} to "
                                    f"{max_day.isoformat()}. It does not contain "
                                    "recent records up to the current date, so "
                                    "a trend for the latest requested period "
                                    "cannot be calculated reliably. I can "
                                    "analyse a period within the available "
                                    "historical date range instead."
                                ),
                                "value": None,
                                "sql": None
                            }

            except Exception as error:
                print("DATE COVERAGE CHECK ERROR:", str(error))
                # Continue to the normal analyst flow if the pre-check fails.

    # --------------------------------------------------
    # 3. Protect customer-level identifiers
    # --------------------------------------------------

    customer_id_pattern = (
        r"\bcustomer[\s_-]*(?:id|ids|identifier|identifiers|number|numbers)\b"
    )

    if re.search(customer_id_pattern, question, re.IGNORECASE):

        return {
            "answer": (
                "I cannot retrieve or expose customer-level "
                "identifiers. I can provide aggregated customer "
                "analytics, such as order counts and revenue, "
                "without revealing personal information."
            ),
            "value": None,
            "sql": None
        }

    # --------------------------------------------------
    # 3. Load AI client and semantic layer
    # --------------------------------------------------

    try:

        load_clients()
        semantic_layer = load_semantic_layer()

    except Exception as error:

        print("CONFIGURATION ERROR:", str(error))

        return {
            "answer": (
                "The analyst service is temporarily unavailable. "
                "Please try again later."
            ),
            "value": None,
            "sql": None
        }

    # --------------------------------------------------
    # 4. Generate SQL
    # --------------------------------------------------

    try:

        generated = generate_sql(
            client,
            question,
            semantic_layer
        )

    except json.JSONDecodeError:

        return {
            "answer": (
                "I could not interpret the generated query safely. "
                "Please rephrase your question."
            ),
            "value": None,
            "sql": None
        }

    except Exception as error:

        print("SQL GENERATION ERROR:", str(error))

        # Surface provider throttling honestly. Rephrasing cannot
        # resolve a daily model-provider quota limit.
        error_text = str(error).lower()
        status_code = getattr(error, "status_code", None)
        is_rate_limited = (
            status_code == 429
            or "rate limit" in error_text
            or "requests per day" in error_text
            or "too many requests" in error_text
        )

        if is_rate_limited:
            answer = (
                "The AI model provider has temporarily reached its request "
                "limit. The question was not evaluated and no SQL or result "
                "was generated. Please try again after the provider quota "
                "resets."
            )
        else:
            answer = (
                "I couldn't generate an answer because the AI analyst "
                "service encountered a temporary error. Please try again "
                "later."
            )

        return {
            "answer": answer,
            "value": None,
            "sql": None
        }

    # --------------------------------------------------
    # 5. Handle clarification
    # --------------------------------------------------

    if generated.get("clarification"):

        return {
            "answer": generated["clarification"],
            "value": None,
            "sql": None
        }

    sql = generated.get("sql")

    if not sql or not isinstance(sql, str):

        return {
            "answer": (
                "I couldn't generate a valid analytical query "
                "for this question."
            ),
            "value": None,
            "sql": None
        }

    # --------------------------------------------------
    # 6. Execute SQL through read-only SQL engine
    # --------------------------------------------------

    try:

        print("\nSQL GENERATED BY AI:")
        print(sql)

        results = execute_read_only_sql(sql)

    except Exception as error:

        print("SQL VALIDATION OR EXECUTION ERROR:", str(error))

        return {
            "answer": (
                "I couldn't execute the generated query safely. "
                "Please rephrase your question or ask about a "
                "supported business metric."
            ),
            "value": None,
            "sql": None
        }

    # --------------------------------------------------
    # 7. Handle empty results
    # --------------------------------------------------

    if results is None or results.empty:

        return {
            "answer": (
                "No matching data was found for your question. "
                "Try adjusting the filters or date range."
            ),
            "value": None,
            "sql": sql
        }

    # --------------------------------------------------
    # 8. Extract numeric result directly from DuckDB
    # --------------------------------------------------

    headline_value = extract_headline_value(results)

    # Convert the headline value to a string because
    # the FastAPI AskResponse model expects a string.

    if headline_value is not None:
        headline_value = str(headline_value)

    # --------------------------------------------------
    # 9. Generate natural-language explanation
    # --------------------------------------------------

    try:

        explanation = explain_results(
            client,
            question,
            sql,
            results
        )

    except Exception as error:

        print(
            "EXPLANATION ERROR:",
            type(error).__name__,
            repr(error)
        )

        return {
            "answer": build_fallback_explanation(question, results),
            "value": headline_value,
            "sql": sql,
            # Chart generation depends on the SQL result, not on
            # the separate AI explanation call. Preserve charts
            # when the explanation provider is temporarily unavailable.
            "chart": build_chart_payload(results)
        }

    # --------------------------------------------------
    # 10. Return final response
    # --------------------------------------------------

    return {
        "answer": explanation.get(
            "answer",
            "The query executed successfully."
        ),

        # Use only the value extracted from DuckDB.
        "value": headline_value,

        "sql": sql,

        # Chart-ready data is returned only when the SQL result
        # contains multiple categories and numeric measures.
        "chart": build_chart_payload(results)
    }

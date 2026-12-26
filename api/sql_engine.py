
import re
from pathlib import Path

import duckdb
import sqlglot
from sqlglot import exp


PROJECT_DIR = Path(__file__).resolve().parent.parent
DEPLOYMENT_DB = PROJECT_DIR / "database" / "tomato_ads_deployment.duckdb"
PUBLIC_DB = PROJECT_DIR / "database" / "tomato_ads_public.duckdb"
DB_PATH = DEPLOYMENT_DB if DEPLOYMENT_DB.exists() else PUBLIC_DB

ALLOWED_TABLES = {
   "fact_ad_clicks",
    "raw_ad_clicks",
    "fact_ad_impressions",
    "fact_attributed_orders",
    "fact_attributed_orders_24h",
    "fact_orders",
    "fact_sessions",
    "dim_restaurants",
    "dim_campaigns",
    "raw_campaigns",
    "dim_calendar",
    "fact_city_calendar",
}

FORBIDDEN_KEYWORDS = {
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER",
    "CREATE", "COPY", "ATTACH", "DETACH", "EXPORT",
    "IMPORT", "REPLACE", "TRUNCATE", "MERGE", "CALL",
    "PRAGMA", "INSTALL", "LOAD", "EXECUTE"
}


def validate_sql(sql: str):

    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("SQL query cannot be empty.")

    cleaned = sql.strip()

    # Remove SQL comments before checking the query.
    check = re.sub(
        r"--[^\n]*|/\*.*?\*/",
        " ",
        cleaned,
        flags=re.S
    )

    # Remove string literals for keyword checks.
    keyword_check = re.sub(
        r"'(?:''|[^'])*'",
        "''",
        check
    )

    keyword_check = re.sub(
        r'"(?:""|[^"])*"',
        '""',
        keyword_check
    )

    tokens = set(
        re.findall(r"\b[A-Za-z_]+\b", keyword_check.upper())
    )

    forbidden = tokens.intersection(FORBIDDEN_KEYWORDS)

    if forbidden:
        raise ValueError(
            f"Forbidden SQL operation: {', '.join(sorted(forbidden))}"
        )

    if "CUSTOMER_ID" in tokens:
        raise ValueError("Customer identifiers are not accessible.")

    # Parse using DuckDB SQL dialect.
    try:
        parsed = sqlglot.parse(cleaned, read="duckdb")
    except Exception as error:
        raise ValueError(f"Invalid SQL syntax: {error}")

    # Only one SQL statement is allowed.
    if len(parsed) != 1 or parsed[0] is None:
        raise ValueError("Only one SQL statement is allowed.")

    tree = parsed[0]


    # Block dangerous DuckDB functions that can access
    # external files, execute dynamic SQL or scan filesystems.

    FORBIDDEN_FUNCTIONS = {
        "read_text",
        "read_blob",
        "glob",
        "query",
        "query_table",
        "read_csv",
        "read_csv_auto",
        "read_parquet",
        "read_json",
        "read_json_auto",
        "parquet_scan",
        "csv_scan",
        "sqlite_scan",
        "postgres_scan",
        "mysql_scan",
        "iceberg_scan",
        "delta_scan",
        "read_xlsx",
        "http_get",
        "http_post",
    }

    for function in tree.find_all(exp.Anonymous):

        function_name = function.name.lower()

        if function_name in FORBIDDEN_FUNCTIONS:
            raise ValueError(
                f"Forbidden SQL function: {function_name}"
            )

    # Reject table-valued functions and other non-identifier
    # table sources. Only approved physical tables and CTEs
    # represented by identifiers are permitted.

    for table in tree.find_all(exp.Table):

        if not isinstance(table.this, exp.Identifier):
            raise ValueError(
                "Table functions and dynamic table sources are not allowed."
            )


        # Block customer identifiers, including quoted column names.
    for column in tree.find_all(exp.Column):

        if column.name.lower() == "customer_id":
            raise ValueError(
                "Customer identifiers are not accessible."
            )

    # Only SELECT queries, including SELECT queries with CTEs,
    # are permitted.
    if not isinstance(
        tree,
        (exp.Select, exp.Union, exp.Intersect, exp.Except)
    ):
        raise ValueError("Only SELECT or WITH queries are allowed.")

    # Collect CTE names defined in this query.
    cte_names = {
        cte.alias_or_name.lower()
        for cte in tree.find_all(exp.CTE)
    }

    # Validate every table reference.
    for table in tree.find_all(exp.Table):

        table_name = table.name.lower()

        # Do not allow database/schema-qualified table access.
        if table.db or table.catalog:
            raise ValueError(
                "Schema-qualified or catalog-qualified tables are not allowed."
            )

        if (
            table_name not in ALLOWED_TABLES
            and table_name not in cte_names
        ):
            raise ValueError(
                f"Table is not approved: {table_name}"
            )

    # Reject SELECT * and SELECT table.*.
    # COUNT(*) remains allowed.
    for select in tree.find_all(exp.Select):

        for expression in select.expressions:

            if isinstance(expression, exp.Star):
                raise ValueError("SELECT * is not allowed.")

            if (
                isinstance(expression, exp.Column)
                and isinstance(expression.this, exp.Star)
            ):
                raise ValueError("SELECT table.* is not allowed.")

    return cleaned.rstrip(";").strip()


def execute_read_only_sql(sql: str, limit: int = 500):

    safe_sql = validate_sql(sql)

    if not isinstance(limit, int) or not 1 <= limit <= 5000:
        raise ValueError("Result limit must be between 1 and 5000.")

    con = duckdb.connect(str(DB_PATH), read_only=True)

    try:

        result = con.execute(
            f"""
            SELECT *
            FROM ({safe_sql}) AS analyst_result
            LIMIT {limit}
            """
        ).fetchdf()

        return result

    finally:
        con.close()

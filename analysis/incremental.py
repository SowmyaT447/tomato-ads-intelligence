"""
Incrementality analysis for Tomato Ads Boost rollout.

Run from the repository root:
    python analysis/incremental.py

Uses the project's DuckDB database and actual table/column names.
Outcome definitions:
- GMV: sum of delivered items_value_inr by city-day.
- Orders: count of delivered orders by city-day.
- Spend: ad click cost in early-launch cities during the post period.

The model is observational city-day DiD with city/date fixed effects and
city-clustered standard errors. With only nine city clusters, inference
should be interpreted cautiously.
"""
from pathlib import Path

import duckdb
import pandas as pd
import statsmodels.formula.api as smf


ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "tomato_ads.duckdb"

EARLY_CITIES = ["Bengaluru", "Hyderabad", "Pune", "Chennai"]
CONTROL_CITIES = ["Ahmedabad", "Delhi", "Jaipur", "Kolkata", "Mumbai"]
START_DATE = "2026-04-06"
ROLLOUT_DATE = "2026-06-01"
END_DATE_EXCLUSIVE = "2026-07-27"  # includes 26 July
EXPECTED_POST_DAYS = 56


def load_city_day_data(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    cities = EARLY_CITIES + CONTROL_CITIES
    placeholders = ",".join(["?"] * len(cities))

    query = f"""
        SELECT
            city,
            CAST(order_timestamp AS DATE) AS date,
            SUM(items_value_inr) AS gmv,
            COUNT(*) AS orders
        FROM fact_orders
        WHERE status = 'delivered'
          AND city IN ({placeholders})
          AND order_timestamp >= ?
          AND order_timestamp < ?
        GROUP BY city, CAST(order_timestamp AS DATE)
        ORDER BY city, date
    """
    df = con.execute(
        query, cities + [START_DATE, END_DATE_EXCLUSIVE]
    ).df()

    if df.empty:
        raise RuntimeError("No delivered-order records found for the analysis window.")

    df["date"] = pd.to_datetime(df["date"])
    df["treated_group"] = df["city"].isin(EARLY_CITIES).astype(int)
    df["post"] = (df["date"] >= pd.Timestamp(ROLLOUT_DATE)).astype(int)
    df["did"] = df["treated_group"] * df["post"]
    return df


def load_post_period_spend(con: duckdb.DuckDBPyConnection) -> float:
    placeholders = ",".join(["?"] * len(EARLY_CITIES))
    query = f"""
        SELECT COALESCE(SUM(c.cost_inr), 0)
        FROM fact_ad_clicks c
        INNER JOIN dim_restaurants r USING (restaurant_id)
        WHERE r.city IN ({placeholders})
          AND c.click_timestamp >= ?
          AND c.click_timestamp < ?
    """
    return float(
        con.execute(
            query, EARLY_CITIES + [ROLLOUT_DATE, END_DATE_EXCLUSIVE]
        ).fetchone()[0]
    )


def fit_did(df: pd.DataFrame, outcome: str):
    # Match the supplied model specification: city and date fixed effects,
    # with city-clustered standard errors and the small-sample t correction.
    model = smf.ols(
        f"{outcome} ~ did + C(city) + C(date)",
        data=df
    ).fit(
        cov_type="cluster",
        cov_kwds={"groups": df["city"]},
        use_t=True
    )
    estimate = float(model.params["did"])
    lower, upper = model.conf_int().loc["did"].tolist()
    p_value = float(model.pvalues["did"])
    return model, estimate, float(lower), float(upper), p_value


def main():
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}\n"
            "Run this script from the repository containing database/tomato_ads.duckdb."
        )

    con = duckdb.connect(str(DB_PATH), read_only=True)
    try:
        df = load_city_day_data(con)
        spend = load_post_period_spend(con)
    finally:
        con.close()

    post_treated_rows = int(
        ((df["treated_group"] == 1) & (df["post"] == 1)).sum()
    )
    post_dates = int(
        df.loc[(df["treated_group"] == 1) & (df["post"] == 1), "date"].nunique()
    )
    treated_cities_observed = int(
        df.loc[(df["treated_group"] == 1) & (df["post"] == 1), "city"].nunique()
    )

    print("=" * 72)
    print("TOMATO ADS — INCREMENTALITY ANALYSIS")
    print("=" * 72)
    print(f"Database: {DB_PATH}")
    print(f"Rows: {len(df):,}")
    print(f"Cities: {df['city'].nunique()}")
    print(f"Date range represented: {df['date'].min().date()} to {df['date'].max().date()}")
    print(f"Early-city post-period rows used for scaling: {post_treated_rows}")
    print(f"Early cities observed: {treated_cities_observed}")
    print(f"Post dates observed: {post_dates}")
    print(f"Early-city post-period ad spend: ₹{spend:,.2f}")

    results = {}
    for outcome, label in [("gmv", "Delivered GMV"), ("orders", "Delivered orders")]:
        model, estimate, lower, upper, p_value = fit_did(df, outcome)
        total = estimate * post_treated_rows
        total_lower = lower * post_treated_rows
        total_upper = upper * post_treated_rows
        results[outcome] = (estimate, lower, upper, p_value, total, total_lower, total_upper)

        print(f"\n{label}")
        print("-" * 72)
        print(f"DiD effect per treated city-day: {estimate:,.4f}")
        print(f"95% CI per treated city-day: [{lower:,.4f}, {upper:,.4f}]")
        print(f"p-value: {p_value:.4f}")
        print(f"Scaled post-period estimate: {total:,.2f}")
        print(f"Scaled 95% CI: [{total_lower:,.2f}, {total_upper:,.2f}]")

    gmv = results["gmv"]
    orders = results["orders"]
    if spend > 0:
        iroas = gmv[0] * post_treated_rows / spend
        iroas_lower = gmv[1] * post_treated_rows / spend
        iroas_upper = gmv[2] * post_treated_rows / spend
        print("\nIncremental ROAS (DiD GMV effect × treated post city-days ÷ ad spend)")
        print("-" * 72)
        print(f"Incremental ROAS: {iroas:.2f}x")
        print(f"95% CI: [{iroas_lower:.2f}x, {iroas_upper:.2f}x]")
    else:
        print("\nIncremental ROAS not calculated: post-period spend is zero.")

    print("\nInterpretation")
    print("-" * 72)
    print(
        "These are observational DiD estimates, not randomized experimental effects. "
        "The scaled totals multiply the city-day coefficient and its interval by "
        "the observed number of treated post-period city-day rows. Missing city-days "
        "are not automatically inserted as zeroes in this implementation. Only nine "
        "city clusters are available, so cluster-robust inference is fragile."
    )


if __name__ == "__main__":
    main()

import duckdb
import pandas as pd
import json
from pathlib import Path

DB_PATH = "database/tomato_ads_deployment.duckdb"
OUTPUT_DIR = Path("reports")
OUTPUT_DIR.mkdir(exist_ok=True)

MIN_CLICKS = 100
MIN_DELIVERED_ORDERS = 5
MAX_REALLOCATION = 0.20

con = duckdb.connect(DB_PATH, read_only=True)

query = """
WITH campaign_spend AS (
    SELECT
        campaign_id,
        restaurant_id,
        COUNT(*) AS clicks,
        SUM(cost_inr) AS current_spend_inr
    FROM fact_ad_clicks
    GROUP BY campaign_id, restaurant_id
),
campaign_revenue AS (
    SELECT
        campaign_id,
        restaurant_id,
        COUNT(DISTINCT CASE
            WHEN LOWER(status) = 'delivered' THEN order_id
        END) AS delivered_orders,
        SUM(CASE
            WHEN LOWER(status) = 'delivered' THEN items_value_inr
            ELSE 0
        END) AS attributed_revenue_inr
    FROM fact_attributed_orders
    GROUP BY campaign_id, restaurant_id
)
SELECT
    c.campaign_id,
    c.restaurant_id,
    r.restaurant_name,
    r.city,
    r.cuisine,
    c.daily_budget_inr,
    COALESCE(s.clicks, 0) AS clicks,
    COALESCE(s.current_spend_inr, 0) AS current_spend_inr,
    COALESCE(v.delivered_orders, 0) AS delivered_orders,
    COALESCE(v.attributed_revenue_inr, 0) AS attributed_revenue_inr
FROM dim_campaigns c
LEFT JOIN dim_restaurants r
    ON c.restaurant_id = r.restaurant_id
LEFT JOIN campaign_spend s
    ON c.campaign_id = s.campaign_id
LEFT JOIN campaign_revenue v
    ON c.campaign_id = v.campaign_id
ORDER BY c.campaign_id
"""

df = con.execute(query).df()
con.close()

df["historical_roas"] = (
    df["attributed_revenue_inr"]
    / df["current_spend_inr"].replace(0, pd.NA)
).fillna(0)

df["data_eligible"] = (
    (df["clicks"] >= MIN_CLICKS)
    & (df["delivered_orders"] >= MIN_DELIVERED_ORDERS)
    & (df["current_spend_inr"] > 0)
)

df["recommendation_group"] = "Hold - insufficient data"

eligible = df[df["data_eligible"]].copy()

df["recommended_spend_inr"] = df["current_spend_inr"]

if len(eligible) >= 4:
    low_cutoff = eligible["historical_roas"].quantile(0.25)
    high_cutoff = eligible["historical_roas"].quantile(0.75)

    low_ids = eligible.loc[
        eligible["historical_roas"] <= low_cutoff, "campaign_id"
    ].tolist()

    high_ids = eligible.loc[
        eligible["historical_roas"] >= high_cutoff, "campaign_id"
    ].tolist()

    # Avoid overlapping groups in the unlikely event of tied cutoffs.
    high_ids = [x for x in high_ids if x not in low_ids]

    low_mask = df["campaign_id"].isin(low_ids)
    high_mask = df["campaign_id"].isin(high_ids)

    df.loc[low_mask, "recommendation_group"] = "Reduce allocation"
    df.loc[high_mask, "recommendation_group"] = "Increase allocation"
    df.loc[
        df["data_eligible"]
        & ~low_mask
        & ~high_mask,
        "recommendation_group"
    ] = "Hold - middle performance"

    low_spend = df.loc[low_mask, "current_spend_inr"].sum()
    high_spend = df.loc[high_mask, "current_spend_inr"].sum()

    # Keep the overall budget unchanged and cap each change at 20%.
    transfer_pool = min(
        MAX_REALLOCATION * low_spend,
        MAX_REALLOCATION * high_spend
    )

    if low_spend > 0 and transfer_pool > 0:
        reduction_ratio = transfer_pool / low_spend
        df.loc[low_mask, "recommended_spend_inr"] = (
            df.loc[low_mask, "current_spend_inr"]
            * (1 - reduction_ratio)
        )

    if high_spend > 0 and transfer_pool > 0:
        weights = (
            df.loc[high_mask, "current_spend_inr"]
            * df.loc[high_mask, "historical_roas"].clip(lower=0)
        )

        if weights.sum() == 0:
            weights = df.loc[high_mask, "current_spend_inr"]

        additions = transfer_pool * weights / weights.sum()

        df.loc[high_mask, "recommended_spend_inr"] = (
            df.loc[high_mask, "current_spend_inr"].values
            + additions.values
        )

else:
    print("Not enough eligible campaigns to optimise allocation.")

df["spend_change_inr"] = (
    df["recommended_spend_inr"] - df["current_spend_inr"]
)

df["estimated_revenue_at_current_roas_inr"] = (
    df["current_spend_inr"] * df["historical_roas"]
)

df["estimated_revenue_at_recommended_roas_inr"] = (
    df["recommended_spend_inr"] * df["historical_roas"]
)

df["estimated_revenue_change_inr"] = (
    df["estimated_revenue_at_recommended_roas_inr"]
    - df["estimated_revenue_at_current_roas_inr"]
)

output_file = OUTPUT_DIR / "bonus_budget_optimizer.csv"

df.to_csv(output_file, index=False)

current_budget = df["current_spend_inr"].sum()
recommended_budget = df["recommended_spend_inr"].sum()

summary = {
    "campaigns": int(len(df)),
    "eligible_campaigns": int(df["data_eligible"].sum()),
    "current_total_spend_inr": round(float(current_budget), 2),
    "recommended_total_spend_inr": round(float(recommended_budget), 2),
    "budget_difference_inr": round(
        float(recommended_budget - current_budget), 2
    ),
    "estimated_current_attributed_revenue_inr": round(
        float(df["estimated_revenue_at_current_roas_inr"].sum()), 2
    ),
    "estimated_recommended_attributed_revenue_inr": round(
        float(df["estimated_revenue_at_recommended_roas_inr"].sum()), 2
    ),
    "estimated_revenue_change_inr": round(
        float(df["estimated_revenue_change_inr"].sum()), 2
    ),
    "method": "Historical ROAS-based allocation scenario",
    "max_reallocation_per_group": MAX_REALLOCATION,
    "caveat": (
        "Scenario estimate assumes historical ROAS remains constant. "
        "It is not a causal or incremental revenue forecast."
    )
}

summary_file = OUTPUT_DIR / "bonus_budget_optimizer_summary.json"

with open(summary_file, "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=4)

print("\n===== BUDGET OPTIMISER RESULTS =====")
for key, value in summary.items():
    print(f"{key}: {value}")

print("\nTop 10 campaigns by historical ROAS:")
print(
    df[df["data_eligible"]]
    .sort_values("historical_roas", ascending=False)[
        ["campaign_id", "restaurant_name", "city",
         "clicks", "delivered_orders", "historical_roas",
         "current_spend_inr", "recommended_spend_inr"]
    ]
    .head(10)
    .to_string(index=False)
)

print(f"\nSaved: {output_file}")
print(f"Saved: {summary_file}")

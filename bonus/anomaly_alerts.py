import duckdb
import pandas as pd
import numpy as np
import json
from pathlib import Path

DB_PATH = "database/tomato_ads_deployment.duckdb"
OUTPUT_DIR = Path("reports")
OUTPUT_DIR.mkdir(exist_ok=True)

WINDOW = 28
MIN_PERIODS = 14
Z_THRESHOLD = 3.0
DROP_THRESHOLD = -0.15
INCREASE_THRESHOLD = 0.15

con = duckdb.connect(DB_PATH, read_only=True)

query = """
WITH gmv AS (
    SELECT
        CAST(order_timestamp AS DATE) AS date,
        city,
        SUM(CASE WHEN LOWER(status) = 'delivered'
            THEN items_value_inr ELSE 0 END) AS gmv,
        COUNT(DISTINCT CASE WHEN LOWER(status) = 'delivered'
            THEN order_id END) AS delivered_orders
    FROM fact_orders
    GROUP BY 1, 2
),
sessions AS (
    SELECT
        session_date AS date,
        city,
        SUM(sessions) AS sessions
    FROM fact_sessions
    GROUP BY 1, 2
),
spend AS (
    SELECT
        CAST(click_timestamp AS DATE) AS date,
        restaurant.city,
        SUM(click.cost_inr) AS ad_spend
    FROM fact_ad_clicks click
    JOIN dim_restaurants restaurant
        ON click.restaurant_id = restaurant.restaurant_id
    GROUP BY 1, 2
)
SELECT
    g.date,
    g.city,
    g.gmv,
    g.delivered_orders,
    COALESCE(s.sessions, 0) AS sessions,
    COALESCE(p.ad_spend, 0) AS ad_spend
FROM gmv g
LEFT JOIN sessions s
    ON g.date = s.date AND g.city = s.city
LEFT JOIN spend p
    ON g.date = p.date AND g.city = p.city
ORDER BY g.city, g.date
"""

df = con.execute(query).df()
con.close()

df["date"] = pd.to_datetime(df["date"])

df["conversion_rate"] = np.where(
    df["sessions"] > 0,
    df["delivered_orders"] / df["sessions"],
    np.nan
)

metrics = [
    "gmv",
    "sessions",
    "conversion_rate",
    "ad_spend"
]

results = []

for city, group in df.groupby("city"):
    group = group.sort_values("date").copy()

    for metric in metrics:
        history = group[metric].shift(1)

        baseline = history.rolling(
            WINDOW,
            min_periods=MIN_PERIODS
        ).median()

        rolling_mad = history.rolling(
            WINDOW,
            min_periods=MIN_PERIODS
        ).apply(
            lambda x: np.median(np.abs(x - np.median(x))),
            raw=True
        )

        rolling_std = history.rolling(
            WINDOW,
            min_periods=MIN_PERIODS
        ).std()

        scale = 1.4826 * rolling_mad
        scale = scale.where(scale > 0, rolling_std)

        group[f"{metric}_baseline"] = baseline

        if metric == "ad_spend":
            group["ad_spend_active_days"] = (
                history.gt(0).rolling(
                    WINDOW,
                    min_periods=MIN_PERIODS
                ).sum()
            )

        group[f"{metric}_change_pct"] = np.where(
            baseline.abs() > 1e-9,
            (group[metric] - baseline) / baseline,
            np.nan
        )

        group[f"{metric}_robust_z"] = np.where(
            scale > 1e-9,
            (group[metric] - baseline) / scale,
            np.nan
        )

    results.append(group)

result = pd.concat(results, ignore_index=True)

alerts = []

for _, row in result.iterrows():
    checks = [
        ("GMV_DROP", "gmv", "low"),
        ("SESSION_DROP", "sessions", "low"),
        ("CONVERSION_DROP", "conversion_rate", "low"),
        ("AD_SPEND_SPIKE", "ad_spend", "high")
    ]

    for alert_type, metric, direction in checks:
        z = row[f"{metric}_robust_z"]
        change = row[f"{metric}_change_pct"]

        if pd.isna(z) or pd.isna(change):
            continue

        if (
            metric == "ad_spend"
            and (
                pd.isna(row.get("ad_spend_active_days"))
                or row["ad_spend_active_days"] < 14
            )
        ):
            continue

        if direction == "low":
            triggered = (
                z <= -Z_THRESHOLD
                and change <= DROP_THRESHOLD
            )
        else:
            triggered = (
                z >= Z_THRESHOLD
                and change >= INCREASE_THRESHOLD
            )

        if triggered:
            alerts.append({
                "date": row["date"].date().isoformat(),
                "city": row["city"],
                "alert_type": alert_type,
                "metric": metric,
                "actual_value": round(float(row[metric]), 4),
                "baseline_28d": round(
                    float(row[f"{metric}_baseline"]), 4
                ),
                "change_pct": round(float(change * 100), 2),
                "robust_z_score": round(float(z), 2)
            })

alerts_df = pd.DataFrame(alerts)

if alerts_df.empty:
    alerts_df = pd.DataFrame(columns=[
        "date", "city", "alert_type", "metric",
        "actual_value", "baseline_28d",
        "change_pct", "robust_z_score"
    ])

daily_file = OUTPUT_DIR / "bonus_daily_anomaly_metrics.csv"
alerts_file = OUTPUT_DIR / "bonus_anomaly_alerts.csv"
summary_file = OUTPUT_DIR / "bonus_anomaly_summary.json"

result.to_csv(daily_file, index=False)
alerts_df.to_csv(alerts_file, index=False)

summary = {
    "method": "Trailing 28-day median and MAD anomaly detection",
    "minimum_baseline_days": MIN_PERIODS,
    "robust_z_threshold": Z_THRESHOLD,
    "minimum_drop_percent": abs(DROP_THRESHOLD * 100),
    "minimum_spend_increase_percent": INCREASE_THRESHOLD * 100,
    "cities_analysed": int(result["city"].nunique()),
    "daily_city_records": int(len(result)),
    "total_alerts": int(len(alerts_df)),
    "alert_counts": (
        alerts_df["alert_type"].value_counts().to_dict()
        if len(alerts_df) else {}
    ),
    "limitations": [
        "Alerts identify unusual movements, not their causes.",
        "Rolling baselines can be affected by seasonality and structural changes.",
        "A detected anomaly needs investigation before business action."
    ]
}

with open(summary_file, "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=4)

print("\n===== ANOMALY DETECTION SUMMARY =====")
for key, value in summary.items():
    print(f"{key}: {value}")

print("\n===== LATEST ALERTS =====")
if len(alerts_df):
    print(
        alerts_df.sort_values(
            ["date", "city"],
            ascending=[False, True]
        ).head(30).to_string(index=False)
    )
else:
    print("No anomalies detected with the configured thresholds.")

print("\nSaved:", daily_file)
print("Saved:", alerts_file)
print("Saved:", summary_file)

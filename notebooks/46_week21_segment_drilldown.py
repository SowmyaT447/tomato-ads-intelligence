
import pandas as pd
import numpy as np

# Load source data
orders = pd.read_csv("data/processed/cleaned_orders.csv")
sessions = pd.read_csv("data/raw/sessions.csv")

# Parse dates
orders["order_ts"] = pd.to_datetime(orders["order_ts"])
sessions["date"] = pd.to_datetime(sessions["date"])

orders["date"] = orders["order_ts"].dt.normalize()

# Standardise city names
city_mapping = {
    "Bangalore": "Bengaluru",
    "New Delhi": "Delhi",
    "Bombay": "Mumbai",
    "Calcutta": "Kolkata"
}

for df in [orders, sessions]:
    df["city"] = (
        df["city"]
        .astype(str)
        .str.strip()
        .replace(city_mapping)
    )

# Standardise missing segment labels
for df in [orders, sessions]:
    df["platform"] = df["platform"].fillna("Unknown")
    df["app_version"] = df["app_version"].fillna("Unknown")

# Keep delivered orders only
delivered = orders[
    orders["status"].str.lower() == "delivered"
].copy()

# Assign ISO calendar weeks
delivered["iso_week"] = (
    delivered["date"].dt.isocalendar().week.astype(int)
)
sessions["iso_week"] = (
    sessions["date"].dt.isocalendar().week.astype(int)
)

# Filter weeks 20 and 21
delivered = delivered[
    delivered["iso_week"].isin([20, 21])
].copy()

sessions = sessions[
    sessions["iso_week"].isin([20, 21])
].copy()

# Aggregate delivered orders and GMV
order_metrics = (
    delivered.groupby(
        ["iso_week", "city", "platform", "app_version"],
        dropna=False
    )
    .agg(
        delivered_orders=("order_id", "nunique"),
        gmv=("items_value_inr", "sum")
    )
    .reset_index()
)

# Aggregate sessions
session_metrics = (
    sessions.groupby(
        ["iso_week", "city", "platform", "app_version"],
        dropna=False
    )
    .agg(total_sessions=("sessions", "sum"))
    .reset_index()
)

# Combine sessions and order metrics
segment_data = session_metrics.merge(
    order_metrics,
    on=["iso_week", "city", "platform", "app_version"],
    how="outer"
)

segment_data[
    ["total_sessions", "delivered_orders", "gmv"]
] = segment_data[
    ["total_sessions", "delivered_orders", "gmv"]
].fillna(0)

# Calculate funnel metrics
segment_data["conversion_rate"] = np.where(
    segment_data["total_sessions"] > 0,
    segment_data["delivered_orders"]
    / segment_data["total_sessions"],
    np.nan
)

segment_data["aov"] = np.where(
    segment_data["delivered_orders"] > 0,
    segment_data["gmv"]
    / segment_data["delivered_orders"],
    np.nan
)

# Pivot Week 20 and Week 21 for comparison
metrics = [
    "total_sessions",
    "delivered_orders",
    "gmv",
    "conversion_rate",
    "aov"
]

comparison = segment_data.pivot_table(
    index=["city", "platform", "app_version"],
    columns="iso_week",
    values=metrics,
    aggfunc="sum"
).fillna(0)

comparison.columns = [
    f"{metric}_week{week}"
    for metric, week in comparison.columns
]

comparison = comparison.reset_index()

# Calculate changes
for metric in metrics:
    col20 = f"{metric}_week20"
    col21 = f"{metric}_week21"

    comparison[f"{metric}_change"] = (
        comparison[col21] - comparison[col20]
    )

    comparison[f"{metric}_change_pct"] = np.where(
        comparison[col20] != 0,
        comparison[f"{metric}_change"] / comparison[col20] * 100,
        np.nan
    )

# Sort by largest negative GMV contribution
comparison = comparison.sort_values(
    "gmv_change",
    ascending=True
)

comparison.to_csv(
    "data/processed/week21_city_platform_app_drilldown.csv",
    index=False
)

print("\nWEEK 21 CITY + PLATFORM + APP VERSION DRILLDOWN")
print("================================================")

print(
    comparison[
        [
            "city", "platform", "app_version",
            "gmv_week20", "gmv_week21",
            "gmv_change", "gmv_change_pct",
            "total_sessions_change_pct",
            "conversion_rate_change_pct",
            "aov_change_pct"
        ]
    ].head(20).to_string(index=False)
)

print("\nSaved: data/processed/week21_city_platform_app_drilldown.csv")

# Platform-level summary
platform_summary = (
    segment_data.groupby(["iso_week", "platform"])
    .agg(
        sessions=("total_sessions", "sum"),
        orders=("delivered_orders", "sum"),
        gmv=("gmv", "sum")
    )
    .reset_index()
)

platform_summary["conversion_rate"] = (
    platform_summary["orders"] / platform_summary["sessions"]
)

platform_summary["aov"] = (
    platform_summary["gmv"] / platform_summary["orders"]
)

print("\nPLATFORM-LEVEL COMPARISON")
print("=========================")
print(
    platform_summary.to_string(index=False)
)

# App-version-level summary
app_summary = (
    segment_data.groupby(["iso_week", "app_version"])
    .agg(
        sessions=("total_sessions", "sum"),
        orders=("delivered_orders", "sum"),
        gmv=("gmv", "sum")
    )
    .reset_index()
)

app_summary["conversion_rate"] = (
    app_summary["orders"] / app_summary["sessions"]
)

app_summary["aov"] = (
    app_summary["gmv"] / app_summary["orders"]
)

print("\nAPP VERSION-LEVEL COMPARISON")
print("============================")
print(app_summary.to_string(index=False))

print("\nRECONCILIATION CHECK")
print("====================")

print(
    segment_data.groupby("iso_week")["gmv"].sum()
)

print("\nExpected:")
print("Week 20: 16600390")
print("Week 21: 16482236")

import pandas as pd

orders = pd.read_csv("data/raw/orders.csv")
orders["order_ts"] = pd.to_datetime(orders["order_ts"])
orders["date"] = orders["order_ts"].dt.normalize()

start_date = pd.Timestamp("2026-04-06")
orders["project_week"] = (
    (orders["date"] - start_date).dt.days // 7 + 1
)

kolkata = orders[
    (orders["city"].astype(str).str.lower() == "kolkata")
    & (orders["project_week"] == 21)
].copy()

kolkata["platform"] = kolkata["platform"].astype(str).str.lower()
kolkata["app_version"] = kolkata["app_version"].fillna("Unknown").astype(str)
kolkata["status"] = kolkata["status"].fillna("Unknown").astype(str).str.lower()

print("\nKOLKATA WEEK 21 ORDER STATUS BY PLATFORM / APP VERSION")

status_summary = (
    kolkata.groupby(["platform", "app_version", "status"])
    .agg(order_count=("order_id", "nunique"))
    .reset_index()
)

print(status_summary.to_string(index=False))

print("\nANDROID 7.4.0 DAILY ORDER STATUS")

android_740 = kolkata[
    (kolkata["platform"] == "android")
    & (kolkata["app_version"] == "7.4.0")
]

daily = (
    android_740.groupby(["date", "status"])
    .agg(order_count=("order_id", "nunique"))
    .reset_index()
)

print(daily.to_string(index=False))

print("\nANDROID 7.4.0 TOTAL STATUS COUNTS")
print(android_740["status"].value_counts(dropna=False).to_string())
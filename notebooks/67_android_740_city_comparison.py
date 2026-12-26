import pandas as pd

orders = pd.read_csv("data/raw/orders.csv")
orders["order_ts"] = pd.to_datetime(orders["order_ts"])
orders["date"] = orders["order_ts"].dt.normalize()

start_date = pd.Timestamp("2026-04-06")
orders["project_week"] = (
    (orders["date"] - start_date).dt.days // 7 + 1
)

df = orders[orders["project_week"] == 21].copy()

for col in ["city", "platform", "app_version", "status"]:
    df[col] = df[col].fillna("Unknown").astype(str).str.strip()

df["platform"] = df["platform"].str.lower()
df["status"] = df["status"].str.lower()

android = df[df["platform"] == "android"]

summary = (
    android.groupby(["city", "app_version", "status"])
    .size()
    .unstack(fill_value=0)
    .reset_index()
)

for status in ["delivered", "payment_failed", "cancelled"]:
    if status not in summary.columns:
        summary[status] = 0

summary["total_orders"] = (
    summary["delivered"]
    + summary["payment_failed"]
    + summary["cancelled"]
)

summary["payment_failure_rate"] = (
    summary["payment_failed"] / summary["total_orders"] * 100
)

print("\nANDROID APP VERSION PAYMENT FAILURE COMPARISON — WEEK 21")
print(
    summary.sort_values(
        ["app_version", "city"]
    ).to_string(index=False)
)

print("\nANDROID 7.4.0 BY CITY")
print(
    summary[summary["app_version"] == "7.4.0"]
    .sort_values("payment_failure_rate", ascending=False)
    .to_string(index=False)
)
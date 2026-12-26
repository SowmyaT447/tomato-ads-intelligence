import pandas as pd

orders = pd.read_csv("data/raw/orders.csv")
orders["order_ts"] = pd.to_datetime(orders["order_ts"])
orders["date"] = orders["order_ts"].dt.normalize()

start_date = pd.Timestamp("2026-04-06")
orders["project_week"] = (
    (orders["date"] - start_date).dt.days // 7 + 1
)

df = orders[
    (orders["project_week"] == 21)
    & (orders["city"].astype(str).str.strip().str.lower().isin(
        ["kolkata", "calcutta"]
    ))
    & (orders["platform"].astype(str).str.lower() == "android")
    & (orders["payment_method"].astype(str).str.upper() == "UPI")
].copy()

df["status"] = df["status"].fillna("Unknown").astype(str).str.lower()
df["app_version"] = df["app_version"].fillna("Unknown").astype(str)

print("\nDUPLICATE ORDER ID DETAILS")
duplicates = df[df.duplicated("order_id", keep=False)].sort_values("order_id")
print(duplicates[["order_id", "app_version", "status", "payment_method"]].to_string(index=False))

# Deduplicate only exact repeated records; retain conflicting records for inspection
df = df.drop_duplicates()

print("\nUNIQUE ORDER STATUS BY APP VERSION — UPI")
summary = (
    df.groupby(["app_version", "status"])["order_id"]
    .nunique()
    .unstack(fill_value=0)
)

for status in ["delivered", "payment_failed", "cancelled"]:
    if status not in summary.columns:
        summary[status] = 0

summary["total_unique_orders"] = summary[
    ["delivered", "payment_failed", "cancelled"]
].sum(axis=1)

summary["failure_rate_pct"] = (
    summary["payment_failed"] / summary["total_unique_orders"] * 100
)

print(summary.to_string())
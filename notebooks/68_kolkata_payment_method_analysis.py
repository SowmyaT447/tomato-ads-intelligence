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
    & (orders["app_version"].astype(str).str.strip() == "7.4.0")
].copy()

df["status"] = df["status"].fillna("Unknown").astype(str).str.lower()
df["payment_method"] = (
    df["payment_method"].fillna("Unknown").astype(str).str.strip()
)

print("\nPAYMENT METHOD BY ORDER STATUS — KOLKATA ANDROID 7.4.0")

summary = pd.crosstab(df["payment_method"], df["status"])
print(summary.to_string())

print("\nPAYMENT METHOD FAILURE RATES")

method_summary = (
    df.groupby("payment_method")
    .agg(
        total_rows=("order_id", "size"),
        unique_orders=("order_id", "nunique"),
        payment_failed=("status", lambda x: (x == "payment_failed").sum()),
        delivered=("status", lambda x: (x == "delivered").sum())
    )
    .reset_index()
)

method_summary["failure_rate_pct"] = (
    method_summary["payment_failed"] / method_summary["total_rows"] * 100
)

print(method_summary.to_string(index=False))

print("\nDUPLICATE ORDER ID CHECK")
print("Rows:", len(df))
print("Unique order IDs:", df["order_id"].nunique())
print("Duplicate rows:", df["order_id"].duplicated().sum())
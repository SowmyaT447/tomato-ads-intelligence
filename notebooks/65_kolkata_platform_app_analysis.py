import pandas as pd

sessions = pd.read_csv("data/raw/sessions.csv")
orders = pd.read_csv("data/raw/orders.csv")

sessions["date"] = pd.to_datetime(sessions["date"]).dt.normalize()
orders["order_ts"] = pd.to_datetime(orders["order_ts"])
orders["date"] = orders["order_ts"].dt.normalize()

# Use the same dataset-relative week start as the previous analysis
start_date = sessions["date"].min()

sessions["project_week"] = (
    (sessions["date"] - start_date).dt.days // 7 + 1
)
orders["project_week"] = (
    (orders["date"] - start_date).dt.days // 7 + 1
)

# Normalise segment labels before joining
for df in [sessions, orders]:
    df["city"] = df["city"].astype(str).str.strip()
    df["platform"] = df["platform"].astype(str).str.strip()
    df["app_version"] = (
        df["app_version"].fillna("Unknown").astype(str).str.strip()
    )

# Kolkata sessions in Weeks 20 and 21
s = sessions[
    (sessions["city"].str.lower() == "kolkata")
    & (sessions["project_week"].isin([20, 21]))
].groupby(
    ["project_week", "platform", "app_version"],
    as_index=False
)["sessions"].sum()

# Delivered Kolkata orders in Weeks 20 and 21
o = orders[
    (orders["city"].str.lower() == "kolkata")
    & (orders["project_week"].isin([20, 21]))
].copy()

o["status"] = o["status"].astype(str).str.strip().str.lower()

delivered = o[o["status"] == "delivered"]

o_summary = delivered.groupby(
    ["project_week", "platform", "app_version"],
    as_index=False
).agg(
    delivered_orders=("order_id", "nunique"),
    gmv=("items_value_inr", "sum")
)

# Merge sessions and delivered orders
result = s.merge(
    o_summary,
    on=["project_week", "platform", "app_version"],
    how="outer"
)

for col in ["sessions", "delivered_orders", "gmv"]:
    result[col] = result[col].fillna(0)

result["conversion_rate"] = (
    result["delivered_orders"] / result["sessions"]
).where(result["sessions"] > 0)

# Show segment-level results
print(f"\nDataset-relative Week 1 starts: {start_date.date()}")
print("\nKOLKATA PLATFORM / APP VERSION PERFORMANCE")
print(
    result.sort_values(
        ["platform", "app_version", "project_week"]
    ).to_string(index=False)
)

# Compare week-over-week changes for each segment
pivot = result.pivot_table(
    index=["platform", "app_version"],
    columns="project_week",
    values=["sessions", "delivered_orders", "gmv", "conversion_rate"],
    aggfunc="sum"
).reset_index()

print("\nSEGMENT WEEK 20 VS WEEK 21 COMPARISON")
print(pivot.to_string(index=False))
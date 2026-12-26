
import pandas as pd

# STEP 1: Load the original clicks and cleaned orders
# Use all raw clicks for the 24-hour benchmark analysis.
clicks = pd.read_csv("data/raw/ad_clicks.csv")
orders = pd.read_csv("data/processed/cleaned_orders.csv")

# STEP 2: Convert timestamps
clicks["click_ts"] = pd.to_datetime(clicks["click_ts"])
orders["order_ts"] = pd.to_datetime(orders["order_ts"])

# STEP 3: Remove records without customer IDs
clicks = clicks.dropna(subset=["customer_id"])
orders = orders.dropna(subset=["customer_id"])

# STEP 4: Match using customer and restaurant
matches = clicks.merge(
    orders,
    on=["customer_id", "restaurant_id"],
    how="inner",
    suffixes=("_click", "_order")
)

# STEP 5: Calculate time between click and order
matches["time_after_click"] = (
    matches["order_ts"] - matches["click_ts"]
)

# STEP 6: Keep orders within 24 hours after a click
eligible_matches = matches[
    (matches["time_after_click"] >= pd.Timedelta(0)) &
    (matches["time_after_click"] <= pd.Timedelta(hours=24))
].copy()

# STEP 7: Attribute each order to its most recent eligible click
eligible_matches = eligible_matches.sort_values("click_ts")

attributed_orders = eligible_matches.drop_duplicates(
    subset=["order_id"],
    keep="last"
).copy()

# STEP 8: Keep delivered attributed orders for revenue metrics
delivered_orders = attributed_orders[
    attributed_orders["status"] == "delivered"
].copy()

# STEP 9: Calculate metrics
total_clicks = clicks["click_id"].nunique()

converting_clicks = delivered_orders["click_id"].nunique()

conversion_rate = (
    converting_clicks / total_clicks * 100
    if total_clicks else 0
)

attributed_revenue = delivered_orders["items_value_inr"].sum()
total_click_cost = clicks["cost_inr"].sum()

roas = (
    attributed_revenue / total_click_cost
    if total_click_cost else 0
)

distinct_customers = delivered_orders["customer_id"].nunique()

# STEP 10: Save results separately
attributed_orders.to_csv(
    "data/processed/attributed_orders_24h.csv",
    index=False
)

# STEP 11: Display results
print("24-HOUR ORDER ATTRIBUTION")
print("-------------------------")
print("Total clicks:", total_clicks)
print("Orders attributed:", len(attributed_orders))
print("Delivered attributed orders:", len(delivered_orders))
print("Distinct converting clicks:", converting_clicks)
print("Click conversion rate:", round(conversion_rate, 2), "%")
print("Attributed revenue (INR):", round(attributed_revenue, 2))
print("Total raw click spend (INR):", round(total_click_cost, 2))
print("Attributed ROAS:", round(roas, 2), "x")
print("Distinct delivered attributed customers:", distinct_customers)

print("\nSaved: data/processed/attributed_orders_24h.csv")


import pandas as pd

# STEP 1: Load the cleaned datasets
clicks = pd.read_csv("data/processed/valid_clicks.csv")
orders = pd.read_csv("data/processed/cleaned_orders.csv")

# STEP 2: Convert timestamps into datetime format
clicks["click_ts"] = pd.to_datetime(clicks["click_ts"])
orders["order_ts"] = pd.to_datetime(orders["order_ts"])

# STEP 3: Remove records without customer IDs
clicks = clicks.dropna(subset=["customer_id"])
orders = orders.dropna(subset=["customer_id"])

# STEP 4: Match clicks and orders using customer and restaurant
matches = clicks.merge(
    orders,
    on=["customer_id", "restaurant_id"],
    how="inner",
    suffixes=("_click", "_order")
)

# STEP 5: Calculate the time difference
matches["time_after_click"] = (
    matches["order_ts"] - matches["click_ts"]
)

# STEP 6: Keep orders placed after a click and within 7 days
eligible_matches = matches[
    (matches["time_after_click"] >= pd.Timedelta(0)) &
    (matches["time_after_click"] <= pd.Timedelta(days=7))
].copy()

# STEP 7: Assign each order to its most recent eligible click
eligible_matches = eligible_matches.sort_values(
    "click_ts"
)

attributed_orders = eligible_matches.drop_duplicates(
    subset=["order_id"],
    keep="last"
).copy()

# STEP 8: Count delivered attributed orders
delivered_orders = attributed_orders[
    attributed_orders["status"] == "delivered"
]

# STEP 9: Save attributed orders
attributed_orders.to_csv(
    "data/processed/attributed_orders_7d.csv",
    index=False
)

# STEP 10: Display results
print("7-DAY ORDER ATTRIBUTION")
print("-----------------------")
print("Eligible clicks:", len(clicks))
print("Orders matched to eligible clicks:", len(attributed_orders))
print("Delivered attributed orders:", len(delivered_orders))
print("Cancelled attributed orders:",
      (attributed_orders["status"] == "cancelled").sum())
print("Payment failed attributed orders:",
      (attributed_orders["status"] == "payment_failed").sum())

print("\nSaved: data/processed/attributed_orders_7d.csv")

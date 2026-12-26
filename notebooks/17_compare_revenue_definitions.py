
import pandas as pd

# Load attributed orders
orders = pd.read_csv(
    "data/processed/attributed_orders_7d.csv"
)

# Keep delivered orders only
delivered = orders[
    orders["status"] == "delivered"
].copy()

# Calculate three revenue definitions
item_revenue = delivered["items_value_inr"].sum()

revenue_with_delivery = (
    delivered["items_value_inr"]
    + delivered["delivery_fee_inr"]
).sum()

net_revenue = (
    delivered["items_value_inr"]
    + delivered["delivery_fee_inr"]
    - delivered["discount_inr"]
).sum()

# Load eligible clicks to calculate ad spend
clicks = pd.read_csv(
    "data/processed/valid_clicks.csv"
)

ad_spend = clicks["cost_inr"].sum()

# Calculate ROAS for each definition
print("REVENUE DEFINITION COMPARISON")
print("-----------------------------")

print("Ad spend:", round(ad_spend, 2))

print("\n1. Item value only")
print("Revenue:", round(item_revenue, 2))
print("ROAS:", round(item_revenue / ad_spend, 2), "x")

print("\n2. Item value + delivery fee")
print("Revenue:", round(revenue_with_delivery, 2))
print("ROAS:", round(revenue_with_delivery / ad_spend, 2), "x")

print("\n3. Item value + delivery fee - discount")
print("Revenue:", round(net_revenue, 2))
print("ROAS:", round(net_revenue / ad_spend, 2), "x")

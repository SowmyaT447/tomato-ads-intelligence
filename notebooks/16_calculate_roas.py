
import pandas as pd

# STEP 1: Load datasets
attributed_orders = pd.read_csv(
    "data/processed/attributed_orders_7d.csv"
)

valid_clicks = pd.read_csv(
    "data/processed/valid_clicks.csv"
)

# STEP 2: Keep only delivered orders
delivered = attributed_orders[
    attributed_orders["status"] == "delivered"
].copy()

# STEP 3: Calculate attributed revenue
attributed_revenue = delivered["items_value_inr"].sum()

# STEP 4: Calculate eligible advertising spend
ad_spend = valid_clicks["cost_inr"].sum()

# STEP 5: Calculate ROAS
roas = attributed_revenue / ad_spend

# STEP 6: Calculate average order value
average_order_value = (
    attributed_revenue / len(delivered)
)

# STEP 7: Display results
print("TOMATO ADS - REVENUE AND ROAS")
print("-----------------------------")
print("Delivered attributed orders:", len(delivered))
print("Attributed revenue (INR):", round(attributed_revenue, 2))
print("Eligible ad spend (INR):", round(ad_spend, 2))
print("Attributed ROAS:", round(roas, 2), "x")
print("Average order value (INR):",
      round(average_order_value, 2))

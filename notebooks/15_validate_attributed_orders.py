
import pandas as pd

# Load attributed orders
orders = pd.read_csv(
    "data/processed/attributed_orders_7d.csv"
)

# Convert timestamps
orders["click_ts"] = pd.to_datetime(orders["click_ts"])
orders["order_ts"] = pd.to_datetime(orders["order_ts"])

# Calculate time between click and order
orders["time_after_click"] = (
    orders["order_ts"] - orders["click_ts"]
)

# Check for duplicate order IDs
duplicate_orders = orders["order_id"].duplicated().sum()

# Check whether any order is outside the 7-day window
invalid_time = (
    (orders["time_after_click"] < pd.Timedelta(0)) |
    (orders["time_after_click"] > pd.Timedelta(days=7))
).sum()

print("ATTRIBUTION VALIDATION")
print("----------------------")
print("Total attributed orders:", len(orders))
print("Duplicate order IDs:", duplicate_orders)
print("Orders outside 7-day window:", invalid_time)
print("Delivered orders:",
      (orders["status"] == "delivered").sum())

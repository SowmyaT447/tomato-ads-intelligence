
import pandas as pd

# Load orders data
orders = pd.read_csv("data/raw/orders.csv")

print("========== ORDER INVESTIGATION ==========")

# 1. Count duplicate order IDs
duplicate_ids = orders[
    orders.duplicated(subset=["order_id"], keep=False)
]

print("\nRows with duplicate order IDs:", len(duplicate_ids))

print(
    "Number of duplicated order IDs:",
    duplicate_ids["order_id"].nunique()
)

# 2. Display a few duplicate order IDs
print("\nSample duplicate orders:")
print(
    duplicate_ids
    .sort_values("order_id")
    .head(10)
    .to_string(index=False)
)

# 3. Check missing customer IDs
print("\nOrders with missing customer IDs:")
print(orders["customer_id"].isnull().sum())

# 4. Check order statuses
print("\nOrder status distribution:")
print(orders["status"].value_counts())


# Investigate calendar data
calendar = pd.read_csv("data/raw/calendar.csv")

print("\n========== CALENDAR INVESTIGATION ==========")

print("\nFestival flag and festival name:")
print(
    pd.crosstab(
        calendar["is_festival"],
        calendar["festival_name"].isnull()
    )
)

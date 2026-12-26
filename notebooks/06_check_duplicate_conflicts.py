
import pandas as pd

orders = pd.read_csv("data/raw/orders.csv")

# Find all rows whose order_id appears more than once
duplicate_orders = orders[
    orders.duplicated(subset=["order_id"], keep=False)
]

# Count how many different versions exist for each order_id
different_versions = (
    duplicate_orders
    .groupby("order_id")
    .apply(lambda group: len(group.drop_duplicates()), include_groups=False)
)

# Find order IDs that have conflicting records
conflicting_ids = different_versions[different_versions > 1].index

print("Number of conflicting order IDs:", len(conflicting_ids))

print("\nConflicting records:")

print(
    duplicate_orders[
        duplicate_orders["order_id"].isin(conflicting_ids)
    ]
    .sort_values("order_id")
    .to_string(index=False)
)

# Check missing customer IDs by order status
print("\nMissing customer IDs by order status:")

missing_customers = orders[orders["customer_id"].isnull()]

print(missing_customers["status"].value_counts())

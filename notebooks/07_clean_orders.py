
import pandas as pd
from pathlib import Path

# 1. Load original data
orders = pd.read_csv("data/raw/orders.csv")

print("Original rows:", len(orders))

# 2. Remove exact duplicate rows
orders = orders.drop_duplicates()

print("After removing exact duplicates:", len(orders))

# 3. Standardise city names
orders["city"] = orders["city"].replace({
    "Bangalore": "Bengaluru"
})

# 4. Identify repeated order IDs only
duplicate_mask = orders.duplicated(
    subset=["order_id"],
    keep=False
)

duplicate_orders = orders[duplicate_mask].copy()

print("Rows requiring duplicate investigation:",
      len(duplicate_orders))

# 5. Check for conflicting business information
check_columns = [
    column for column in orders.columns
    if column not in ["order_id", "customer_id"]
]

conflicts = (
    duplicate_orders
    .groupby("order_id")[check_columns]
    .nunique()
    .gt(1)
    .any(axis=1)
)

if conflicts.any():
    raise ValueError("Unexpected conflicting orders found!")

# 6. Get available customer IDs from duplicate records
customer_lookup = (
    duplicate_orders
    .dropna(subset=["customer_id"])
    .drop_duplicates(subset=["order_id"])
    .set_index("order_id")["customer_id"]
)

# Fill missing customer IDs using the lookup
missing_customer = orders["customer_id"].isna()

orders.loc[missing_customer, "customer_id"] = (
    orders.loc[missing_customer, "order_id"]
    .map(customer_lookup)
)

# 7. Keep one record per order ID
orders = orders.drop_duplicates(
    subset=["order_id"],
    keep="first"
)

# 8. Validate cleaned data
print("\nCleaned rows:", len(orders))
print("Unique order IDs:", orders["order_id"].nunique())
print("Remaining duplicate order IDs:",
      orders["order_id"].duplicated().sum())
print("Missing customer IDs:", orders["customer_id"].isna().sum())

# 9. Save cleaned data
output_folder = Path("data/processed")
output_folder.mkdir(parents=True, exist_ok=True)

orders.to_csv(
    output_folder / "cleaned_orders.csv",
    index=False
)

print("\nCleaned orders saved successfully!")

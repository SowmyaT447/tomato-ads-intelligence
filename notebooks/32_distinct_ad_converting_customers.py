
import pandas as pd

attributed = pd.read_csv(
    "data/processed/attributed_orders_7d.csv"
)

# Count distinct customers with an attributed order
distinct_customers = attributed[
    "customer_id"
].nunique()

# Count distinct customers by order status
status_customers = attributed.groupby(
    "status"
)["customer_id"].nunique()

print("\nAD-ATTRIBUTED CUSTOMER ANALYSIS")
print("--------------------------------")
print(
    "Distinct customers who clicked an ad "
    "and subsequently ordered from the same restaurant "
    f"within 7 days: {distinct_customers:,}"
)

print("\nCUSTOMERS BY ORDER STATUS")
print("-------------------------")
print(status_customers.to_string())

print("\nATTRIBUTED ORDER COUNTS")
print("-----------------------")
print(f"Attributed orders: {len(attributed):,}")
print(
    "Distinct attributed restaurants: "
    f"{attributed['restaurant_id'].nunique():,}"
)

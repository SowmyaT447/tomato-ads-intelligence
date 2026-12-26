
import pandas as pd

orders = pd.read_csv(
    "data/processed/cleaned_orders.csv"
)

funnel = pd.read_csv(
    "data/processed/daily_funnel.csv"
)

# Standardise known city aliases
city_mapping = {
    "Bombay": "Mumbai",
    "Calcutta": "Kolkata",
    "New Delhi": "Delhi",
    "Bangalore": "Bengaluru"
}

orders["city"] = orders["city"].replace(city_mapping)

# Keep delivered orders
delivered = orders[
    orders["status"] == "delivered"
].copy()

# Compare city-level order counts
print("DELIVERED ORDERS BY CITY")
print("------------------------")
print(delivered["city"].value_counts(dropna=False))

print("\nTOTAL DELIVERED ORDERS:", len(delivered))

print(
    "DELIVERED ORDERS IN FUNNEL:",
    int(funnel["delivered_orders"].sum())
)

print(
    "DIFFERENCE:",
    len(delivered) - int(funnel["delivered_orders"].sum())
)

# Find cities with no corresponding funnel records
funnel_cities = set(funnel["city"].unique())
order_cities = set(delivered["city"].dropna().unique())

print("\nCities in orders but not funnel:")
print(order_cities - funnel_cities)

print("\nMissing city values:", delivered["city"].isna().sum())

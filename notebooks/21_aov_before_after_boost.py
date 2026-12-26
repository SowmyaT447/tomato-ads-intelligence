
import pandas as pd

# STEP 1: Load datasets
orders = pd.read_csv(
    "data/processed/cleaned_orders.csv"
)

campaigns = pd.read_csv(
    "data/raw/campaigns.csv"
)

# STEP 2: Convert order timestamps
orders["order_ts"] = pd.to_datetime(orders["order_ts"])

# STEP 3: Standardise city names
city_mapping = {
    "Bombay": "Mumbai",
    "Calcutta": "Kolkata",
    "New Delhi": "Delhi",
    "Bangalore": "Bengaluru"
}

orders["city"] = orders["city"].replace(city_mapping)

# STEP 4: Identify restaurants that ran Boost
boost_restaurants = campaigns["restaurant_id"].unique()

orders = orders[
    orders["restaurant_id"].isin(boost_restaurants)
].copy()

# STEP 5: Assign launch dates
early_cities = [
    "Bengaluru", "Hyderabad", "Pune", "Chennai"
]

late_cities = [
    "Ahmedabad", "Delhi", "Jaipur", "Kolkata", "Mumbai"
]

orders["launch_date"] = pd.NaT

orders.loc[
    orders["city"].isin(early_cities),
    "launch_date"
] = pd.Timestamp("2026-06-01")

orders.loc[
    orders["city"].isin(late_cities),
    "launch_date"
] = pd.Timestamp("2026-07-27")

# STEP 6: Check for cities without launch dates
unassigned = orders["launch_date"].isna().sum()

print("Orders without assigned launch date:", unassigned)

# STEP 7: Keep delivered orders with known launch dates
delivered = orders[
    (orders["status"] == "delivered") &
    (orders["launch_date"].notna())
].copy()

# STEP 8: Classify before and after launch
delivered["period"] = "Before Boost"

delivered.loc[
    delivered["order_ts"] >= delivered["launch_date"],
    "period"
] = "After Boost"

# STEP 9: Calculate AOV
aov = delivered.groupby(
    ["city", "period"]
).agg(
    delivered_orders=("order_id", "nunique"),
    total_revenue=("items_value_inr", "sum")
).reset_index()

aov["AOV"] = (
    aov["total_revenue"] /
    aov["delivered_orders"]
)

# STEP 10: Display results
print("\nCORRECTED AOV BEFORE AND AFTER BOOST")
print("------------------------------------")
print(aov.round(2).to_string(index=False))

# Save results
aov.to_csv(
    "data/processed/aov_before_after_boost.csv",
    index=False
)

print("\nSaved: data/processed/aov_before_after_boost.csv")


import pandas as pd

# Load cleaned orders
orders = pd.read_csv("data/processed/cleaned_orders.csv")

# Convert order timestamp
orders["order_ts"] = pd.to_datetime(orders["order_ts"])

# Normalise city names
orders["city"] = orders["city"].replace({
    "Bangalore": "Bengaluru",
    "New Delhi": "Delhi",
    "Calcutta": "Kolkata",
    "Bombay": "Mumbai"
})

# Keep only restaurants that ran Boost at least once
campaigns = pd.read_csv("data/raw/campaigns.csv")

boost_restaurants = campaigns["restaurant_id"].unique()

orders = orders[
    orders["restaurant_id"].isin(boost_restaurants)
].copy()

print("Boost restaurants included:", len(boost_restaurants))

# Define city-specific Boost launch dates
early_launch_cities = [
    "Bengaluru",
    "Hyderabad",
    "Pune",
    "Chennai"
]

late_launch_cities = [
    "Ahmedabad",
    "Delhi",
    "Jaipur",
    "Kolkata",
    "Mumbai"
]

launch_dates = {
    city: pd.Timestamp("2026-06-01")
    for city in early_launch_cities
}

launch_dates.update({
    city: pd.Timestamp("2026-07-27")
    for city in late_launch_cities
})

# Keep delivered orders
orders = orders[
    orders["status"] == "delivered"
].copy()

# Attach each city's launch date
orders["launch_date"] = orders["city"].map(launch_dates)

# Check unmatched cities
unmatched = orders[orders["launch_date"].isna()]["city"].unique()

if len(unmatched) > 0:
    raise ValueError(f"Cities without launch dates: {unmatched}")

# Classify orders before and after city launch
orders["period"] = "Without Boost"

orders.loc[
    orders["order_ts"] >= orders["launch_date"],
    "period"
] = "With Boost"

# Calculate AOV

# Calculate AOV separately for every city and period
city_summary = orders.groupby(
    ["city", "period"]
).agg(
    delivered_orders=("order_id", "nunique"),
    revenue=("items_value_inr", "sum")
).reset_index()

city_summary["aov"] = (
    city_summary["revenue"] /
    city_summary["delivered_orders"]
)

print("\nCITY-WISE AOV")
print("--------------")
print(city_summary.round(2).to_string(index=False))

# Method 1: Weighted overall AOV
weighted_summary = orders.groupby("period").agg(
    delivered_orders=("order_id", "nunique"),
    revenue=("items_value_inr", "sum")
).reset_index()

weighted_summary["aov"] = (
    weighted_summary["revenue"] /
    weighted_summary["delivered_orders"]
)

# Method 2: Unweighted average of city-level AOVs
unweighted_summary = city_summary.groupby("period").agg(
    average_city_aov=("aov", "mean")
).reset_index()

print("\nWEIGHTED OVERALL AOV")
print("--------------------")
print(weighted_summary.round(2).to_string(index=False))

print("\nUNWEIGHTED AVERAGE OF CITY AOVs")
print("--------------------------------")
print(unweighted_summary.round(2).to_string(index=False))

# Save both detailed and summary results
city_summary.to_csv(
    "reports/aov_city_level_comparison.csv",
    index=False
)

weighted_summary.to_csv(
    "reports/aov_weighted_comparison.csv",
    index=False
)

unweighted_summary.to_csv(
    "reports/aov_unweighted_comparison.csv",
    index=False
)

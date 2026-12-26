
import pandas as pd

clicks = pd.read_csv(
    "data/raw/ad_clicks.csv"
)

restaurants = pd.read_csv(
    "data/raw/restaurants.csv"
)

# Calculate advertising spend by restaurant
spending = clicks.groupby(
    "restaurant_id"
).agg(
    total_ad_spend=("cost_inr", "sum"),
    total_clicks=("click_id", "nunique")
).reset_index()

# Add restaurant details
spending = spending.merge(
    restaurants[["restaurant_id", "name", "city"]],
    on="restaurant_id",
    how="left"
)

# Sort from highest to lowest spend
spending = spending.sort_values(
    "total_ad_spend",
    ascending=False
)

print("\nTOP 10 BOOST SPENDING RESTAURANTS")
print("--------------------------------")

print(
    spending[
        [
            "restaurant_id",
            "name",
            "city",
            "total_ad_spend",
            "total_clicks"
        ]
    ].head(10).to_string(index=False)
)

# Highest spender
top = spending.iloc[0]

print("\nHIGHEST SPENDING RESTAURANT")
print("---------------------------")
print(f"Restaurant: {top['name']}")
print(f"Restaurant ID: {top['restaurant_id']}")
print(f"City: {top['city']}")
print(f"Ad spend: ₹{top['total_ad_spend']:,.2f}")
print(f"Clicks: {top['total_clicks']:,}")

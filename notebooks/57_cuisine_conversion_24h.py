
import pandas as pd

# Load datasets using the 24-hour benchmark methodology
clicks = pd.read_csv("data/raw/ad_clicks.csv")
orders = pd.read_csv("data/processed/attributed_orders_24h.csv")
campaigns = pd.read_csv("data/raw/campaigns.csv")
restaurants = pd.read_csv("data/raw/restaurants.csv")

# Attach cuisine to campaigns
campaign_data = campaigns.merge(
    restaurants[["restaurant_id", "cuisine"]],
    on="restaurant_id",
    how="left"
)

# Attach cuisine to all raw clicks
click_data = clicks.merge(
    campaign_data[["campaign_id", "cuisine"]],
    on="campaign_id",
    how="left"
)

# Attach cuisine to delivered attributed orders only
delivered_orders = orders[
    orders["status"] == "delivered"
].copy()

order_data = delivered_orders.merge(
    restaurants[["restaurant_id", "cuisine"]],
    on="restaurant_id",
    how="left"
)

# Count all clicks by cuisine
click_summary = click_data.groupby("cuisine").agg(
    total_clicks=("click_id", "nunique")
).reset_index()

# Count distinct converting clicks by cuisine
conversion_summary = order_data.groupby("cuisine").agg(
    converting_clicks=("click_id", "nunique")
).reset_index()

# Combine summaries
cuisine_performance = click_summary.merge(
    conversion_summary,
    on="cuisine",
    how="left"
)

cuisine_performance["converting_clicks"] = (
    cuisine_performance["converting_clicks"].fillna(0)
)

# Calculate click conversion rate
cuisine_performance["conversion_rate"] = (
    cuisine_performance["converting_clicks"] /
    cuisine_performance["total_clicks"]
) * 100

# Sort highest to lowest
cuisine_performance = cuisine_performance.sort_values(
    "conversion_rate",
    ascending=False
)

print("CUISINE-WISE CONVERSION PERFORMANCE (24 HOURS)")
print("----------------------------------------------")
print(cuisine_performance.round(2).to_string(index=False))

print("\nHighest converting cuisine:")
print(cuisine_performance.iloc[0].to_string())

# Save results
cuisine_performance.to_csv(
    "reports/cuisine_conversion_24h.csv",
    index=False
)

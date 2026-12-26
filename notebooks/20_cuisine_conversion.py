
import pandas as pd

# Load datasets
clicks = pd.read_csv("data/processed/valid_clicks.csv")
orders = pd.read_csv("data/processed/attributed_orders_7d.csv")
campaigns = pd.read_csv("data/raw/campaigns.csv")
restaurants = pd.read_csv("data/raw/restaurants.csv")

# STEP 1: Attach cuisine to each campaign
campaign_data = campaigns.merge(
    restaurants[["restaurant_id", "cuisine"]],
    on="restaurant_id",
    how="left"
)

# STEP 2: Attach cuisine to each eligible click
click_data = clicks.merge(
    campaign_data[["campaign_id", "cuisine"]],
    on="campaign_id",
    how="left"
)

# STEP 3: Attach cuisine to attributed orders
order_data = orders.merge(
    restaurants[["restaurant_id", "cuisine"]],
    on="restaurant_id",
    how="left"
)

# STEP 4: Count eligible clicks by cuisine
click_summary = click_data.groupby("cuisine").agg(
    total_clicks=("click_id", "nunique")
).reset_index()

# STEP 5: Count distinct converting clicks by cuisine
conversion_summary = order_data.groupby("cuisine").agg(
    converting_clicks=("click_id", "nunique")
).reset_index()

# STEP 6: Combine both summaries
cuisine_performance = click_summary.merge(
    conversion_summary,
    on="cuisine",
    how="left"
)

cuisine_performance["converting_clicks"] = (
    cuisine_performance["converting_clicks"].fillna(0)
)

# STEP 7: Calculate conversion rate
cuisine_performance["conversion_rate"] = (
    cuisine_performance["converting_clicks"] /
    cuisine_performance["total_clicks"]
) * 100

# STEP 8: Sort by conversion rate
cuisine_performance = cuisine_performance.sort_values(
    "conversion_rate",
    ascending=False
)

print("CUISINE-WISE CONVERSION PERFORMANCE")
print("-----------------------------------")
print(cuisine_performance.round(2).to_string(index=False))

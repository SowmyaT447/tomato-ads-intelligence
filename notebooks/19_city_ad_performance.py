
import pandas as pd

# Load datasets
clicks = pd.read_csv("data/processed/valid_clicks.csv")
campaigns = pd.read_csv("data/raw/campaigns.csv")
restaurants = pd.read_csv("data/raw/restaurants.csv")
impressions = pd.read_csv("data/raw/ad_impressions.csv")

# STEP 1: Attach restaurant information to campaigns
campaign_data = campaigns.merge(
    restaurants[["restaurant_id", "city"]],
    on="restaurant_id",
    how="left"
)

# STEP 2: Attach city to each click
click_data = clicks.merge(
    campaign_data[["campaign_id", "city"]],
    on="campaign_id",
    how="left"
)

# STEP 3: Aggregate clicks and spend by city
city_clicks = click_data.groupby("city").agg(
    total_clicks=("click_id", "count"),
    ad_spend=("cost_inr", "sum")
).reset_index()

# STEP 4: Attach city to impression records
impression_data = impressions.merge(
    campaign_data[["campaign_id", "city"]],
    on="campaign_id",
    how="left"
)

# STEP 5: Aggregate impressions by city
city_impressions = impression_data.groupby("city").agg(
    total_impressions=("impressions", "sum")
).reset_index()

# STEP 6: Combine both summaries
city_performance = city_clicks.merge(
    city_impressions,
    on="city",
    how="outer"
)

# STEP 7: Calculate CTR
city_performance["CTR"] = (
    city_performance["total_clicks"] /
    city_performance["total_impressions"]
) * 100

# STEP 8: Sort cities by CTR
city_performance = city_performance.sort_values(
    "CTR",
    ascending=False
)

print("CITY-WISE AD PERFORMANCE")
print("------------------------")
print(city_performance.round(2).to_string(index=False))

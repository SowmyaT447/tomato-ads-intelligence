
import pandas as pd

# Load our datasets
restaurants = pd.read_csv("data/raw/restaurants.csv")
campaigns = pd.read_csv("data/raw/campaigns.csv")
clicks = pd.read_csv("data/raw/ad_clicks.csv")
impressions = pd.read_csv("data/raw/ad_impressions.csv")
orders = pd.read_csv("data/processed/cleaned_orders.csv")

print("========== PRIMARY KEY CHECKS ==========")

# Check whether IDs are unique
print(
    "Unique restaurant IDs:",
    restaurants["restaurant_id"].is_unique
)

print(
    "Unique campaign IDs:",
    campaigns["campaign_id"].is_unique
)

print(
    "Unique click IDs:",
    clicks["click_id"].is_unique
)

print("\n========== FOREIGN KEY CHECKS ==========")

# Check campaigns against restaurants
invalid_campaign_restaurants = (
    ~campaigns["restaurant_id"].isin(
        restaurants["restaurant_id"]
    )
).sum()

print(
    "Campaigns with invalid restaurant IDs:",
    invalid_campaign_restaurants
)

# Check clicks against campaigns
invalid_click_campaigns = (
    ~clicks["campaign_id"].isin(
        campaigns["campaign_id"]
    )
).sum()

print(
    "Clicks with invalid campaign IDs:",
    invalid_click_campaigns
)

# Check clicks against restaurants
invalid_click_restaurants = (
    ~clicks["restaurant_id"].isin(
        restaurants["restaurant_id"]
    )
).sum()

print(
    "Clicks with invalid restaurant IDs:",
    invalid_click_restaurants
)

# Check impressions against campaigns
invalid_impression_campaigns = (
    ~impressions["campaign_id"].isin(
        campaigns["campaign_id"]
    )
).sum()

print(
    "Impressions with invalid campaign IDs:",
    invalid_impression_campaigns
)

# Check orders against restaurants
invalid_order_restaurants = (
    ~orders["restaurant_id"].isin(
        restaurants["restaurant_id"]
    )
).sum()

print(
    "Orders with invalid restaurant IDs:",
    invalid_order_restaurants
)

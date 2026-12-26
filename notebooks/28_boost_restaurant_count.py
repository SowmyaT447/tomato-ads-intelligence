import pandas as pd

campaigns = pd.read_csv("data/raw/campaigns.csv")
restaurants = pd.read_csv("data/raw/restaurants.csv")

# Count distinct restaurants that ran at least one campaign
boost_restaurant_ids = campaigns["restaurant_id"].nunique()

total_restaurants = restaurants["restaurant_id"].nunique()

percentage = boost_restaurant_ids / total_restaurants * 100

print("BOOST RESTAURANT ANALYSIS")
print("-------------------------")
print(f"Total restaurants: {total_restaurants:,}")
print(f"Restaurants that ran Boost: {boost_restaurant_ids:,}")
print(f"Percentage using Boost: {percentage:.2f}%")

# Campaign count
print(f"Total Boost campaigns: {campaigns['campaign_id'].nunique():,}")
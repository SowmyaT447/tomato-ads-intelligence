
import pandas as pd

# 1. Load the advertising datasets
clicks = pd.read_csv("data/raw/ad_clicks.csv")
impressions = pd.read_csv("data/raw/ad_impressions.csv")

# 2. Calculate total clicks
total_clicks = len(clicks)

# 3. Calculate total impressions
total_impressions = impressions["impressions"].sum()

# 4. Calculate total advertising spend
total_ad_spend = clicks["cost_inr"].sum()

# 5. Calculate Click-Through Rate
ctr = (total_clicks / total_impressions) * 100

# 6. Display the results
print("TOMATO ADS - BASIC METRICS")
print("--------------------------")
print("Total clicks:", total_clicks)
print("Total impressions:", total_impressions)
print("Total ad spend (INR):", round(total_ad_spend, 2))
print("Overall CTR:", round(ctr, 2), "%")

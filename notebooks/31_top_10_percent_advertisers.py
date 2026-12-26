
import pandas as pd
import math

clicks = pd.read_csv(
    "data/processed/valid_clicks.csv"
)

campaigns = pd.read_csv(
    "data/raw/campaigns.csv"
)

# Start with all restaurants that ran Boost
advertisers = campaigns[
    ["restaurant_id"]
].drop_duplicates()

# Calculate actual spend by restaurant
spending = clicks.groupby(
    "restaurant_id"
).agg(
    ad_spend=("cost_inr", "sum"),
    clicks=("click_id", "nunique")
).reset_index()

# Include advertisers with zero clicks/spend
advertisers = advertisers.merge(
    spending,
    on="restaurant_id",
    how="left"
)

advertisers[["ad_spend", "clicks"]] = advertisers[
    ["ad_spend", "clicks"]
].fillna(0)

# Rank advertisers by spend
advertisers = advertisers.sort_values(
    "ad_spend",
    ascending=False
).reset_index(drop=True)

total_advertisers = len(advertisers)
top_10_count = math.ceil(total_advertisers * 0.10)

top_10 = advertisers.head(top_10_count)

top_10_spend = top_10["ad_spend"].sum()
total_spend = advertisers["ad_spend"].sum()

share = top_10_spend / total_spend * 100

print("\nTOP 10% ADVERTISER ANALYSIS")
print("---------------------------")
print(f"Total Boost advertisers: {total_advertisers}")
print(f"Top 10% advertiser count: {top_10_count}")
print(f"Top 10% advertiser spend: ₹{top_10_spend:,.2f}")
print(f"Total Boost ad spend: ₹{total_spend:,.2f}")
print(f"Top 10% share of ad spend: {share:.2f}%")

print("\nTOP 10% ADVERTISERS")
print("-------------------")
print(top_10.to_string(index=False))

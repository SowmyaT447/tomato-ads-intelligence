
import pandas as pd

campaigns = pd.read_csv("data/raw/campaigns.csv")

# Count campaigns per restaurant
campaign_count = campaigns.groupby(
    "restaurant_id"
).agg(
    campaign_count=("campaign_id", "nunique")
).reset_index()

print("\nCAMPAIGN STRUCTURE VALIDATION")
print("-----------------------------")

print(f"Total campaigns: {campaigns['campaign_id'].nunique():,}")
print(f"Unique advertisers: {campaigns['restaurant_id'].nunique():,}")

print("\nCAMPAIGNS PER RESTAURANT")
print("------------------------")
print(
    campaign_count["campaign_count"]
    .value_counts()
    .sort_index()
    .to_string()
)

print("\nRESTAURANTS WITH MULTIPLE CAMPAIGNS")
print("----------------------------------")

multiple = campaign_count[
    campaign_count["campaign_count"] > 1
]

print(f"Count: {len(multiple):,}")

if len(multiple) > 0:
    print(multiple.head(20).to_string(index=False))
else:
    print("No restaurants have multiple campaigns.")

print("\nDATE VALIDATION")
print("---------------")
print(
    "Campaigns with start date after end date:",
    (pd.to_datetime(campaigns["start_date"]) >
     pd.to_datetime(campaigns["end_date"])).sum()
)

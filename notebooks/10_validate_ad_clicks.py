
import pandas as pd

# Load the datasets
clicks = pd.read_csv("data/raw/ad_clicks.csv")
campaigns = pd.read_csv("data/raw/campaigns.csv")

# Join clicks with campaign information
merged = clicks.merge(
    campaigns[["campaign_id", "restaurant_id"]],
    on="campaign_id",
    how="left",
    suffixes=("_click", "_campaign")
)

# Check whether restaurant IDs match
mismatches = merged[
    merged["restaurant_id_click"] != merged["restaurant_id_campaign"]
]

# Display results
print("AD CLICK VALIDATION")
print("-------------------")
print("Total clicks:", len(clicks))
print("Clicks with mismatched restaurants:", len(mismatches))
print("Clicks with missing campaign restaurant:",
      merged["restaurant_id_campaign"].isna().sum())

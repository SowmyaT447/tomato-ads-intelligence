
import pandas as pd

# Load datasets
clicks = pd.read_csv("data/raw/ad_clicks.csv")
campaigns = pd.read_csv("data/raw/campaigns.csv")

# Convert dates
clicks["click_ts"] = pd.to_datetime(clicks["click_ts"])
campaigns["start_date"] = pd.to_datetime(campaigns["start_date"])
campaigns["end_date"] = pd.to_datetime(campaigns["end_date"])

# Attach campaign dates to clicks
merged = clicks.merge(
    campaigns[["campaign_id", "start_date", "end_date"]],
    on="campaign_id",
    how="left"
)

# Keep clicks within campaign dates
valid_clicks = merged[
    (merged["click_ts"].dt.date >= merged["start_date"].dt.date) &
    (merged["click_ts"].dt.date <= merged["end_date"].dt.date)
].copy()

# Save the eligible clicks
valid_clicks.to_csv(
    "data/processed/valid_clicks.csv",
    index=False
)

print("CLICK CLEANING SUMMARY")
print("----------------------")
print("Original clicks:", len(clicks))
print("Eligible clicks:", len(valid_clicks))
print("Excluded clicks:", len(clicks) - len(valid_clicks))
print("Saved successfully!")

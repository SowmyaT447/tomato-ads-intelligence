
import pandas as pd

# 1. Load clicks and campaigns
clicks = pd.read_csv("data/raw/ad_clicks.csv")
campaigns = pd.read_csv("data/raw/campaigns.csv")

# 2. Convert date columns into proper datetime format
clicks["click_ts"] = pd.to_datetime(clicks["click_ts"])
campaigns["start_date"] = pd.to_datetime(campaigns["start_date"])
campaigns["end_date"] = pd.to_datetime(campaigns["end_date"])

# 3. Connect clicks with campaign dates
merged = clicks.merge(
    campaigns[["campaign_id", "start_date", "end_date"]],
    on="campaign_id",
    how="left"
)

# 4. Check whether each click happened within campaign dates
outside_campaign = merged[
    (merged["click_ts"].dt.date < merged["start_date"].dt.date) |
    (merged["click_ts"].dt.date > merged["end_date"].dt.date)
]

# 5. Display results
print("CAMPAIGN DATE VALIDATION")
print("------------------------")
print("Total clicks:", len(merged))
print("Clicks outside campaign dates:", len(outside_campaign))

print("\nExamples of clicks outside campaign dates:")
print(outside_campaign[
    ["click_id", "campaign_id", "click_ts", "start_date", "end_date"]
].head(10))

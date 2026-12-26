
import pandas as pd

# Load datasets
clicks = pd.read_csv("data/raw/ad_clicks.csv")
campaigns = pd.read_csv("data/raw/campaigns.csv")

# Convert dates
clicks["click_ts"] = pd.to_datetime(clicks["click_ts"])
campaigns["start_date"] = pd.to_datetime(campaigns["start_date"])
campaigns["end_date"] = pd.to_datetime(campaigns["end_date"])

# Join clicks and campaigns
merged = clicks.merge(
    campaigns[["campaign_id", "start_date", "end_date"]],
    on="campaign_id",
    how="left"
)

# Identify clicks before campaign start
before_start = merged[
    merged["click_ts"].dt.date < merged["start_date"].dt.date
]

# Identify clicks after campaign end
after_end = merged[
    merged["click_ts"].dt.date > merged["end_date"].dt.date
]

print("CAMPAIGN DATE INVESTIGATION")
print("---------------------------")

print("Clicks before campaign start:", len(before_start))
print("Clicks after campaign end:", len(after_end))

print("\nNumber of affected campaigns:",
      before_start["campaign_id"].nunique())

print("\nMost affected campaigns:")
print(before_start["campaign_id"].value_counts().head(10))

print("\nDays between click and campaign start:")

before_start["days_early"] = (
    before_start["start_date"].dt.normalize()
    - before_start["click_ts"].dt.normalize()
).dt.days

print(before_start["days_early"].value_counts().sort_index())

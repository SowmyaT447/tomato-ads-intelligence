
import pandas as pd

# Load cleaned orders and campaign data
orders = pd.read_csv(
    "data/processed/cleaned_orders.csv"
)

campaigns = pd.read_csv(
    "data/raw/campaigns.csv"
)

# Convert date columns
orders["order_ts"] = pd.to_datetime(orders["order_ts"])
campaigns["start_date"] = pd.to_datetime(
    campaigns["start_date"]
)

# Find each restaurant's first Boost campaign date
first_campaign = campaigns.groupby(
    "restaurant_id"
)["start_date"].min().reset_index()

first_campaign.rename(
    columns={"start_date": "boost_start_date"},
    inplace=True
)

# Keep delivered orders only
orders = orders[
    orders["status"] == "delivered"
].copy()

# Attach each restaurant's own campaign start date
data = orders.merge(
    first_campaign,
    on="restaurant_id",
    how="inner"
)

# Classify orders before or after Boost started
data["period"] = "Before"

data.loc[
    data["order_ts"] >= data["boost_start_date"],
    "period"
] = "After"

# Overall weighted AOV
overall = data.groupby("period").agg(
    orders=("order_id", "nunique"),
    revenue=("items_value_inr", "sum"),
    restaurants=("restaurant_id", "nunique")
).reset_index()

overall["aov"] = overall["revenue"] / overall["orders"]

print("\nOVERALL AOV: BEFORE VS AFTER BOOST")
print("----------------------------------")
print(overall.to_string(index=False))

before = overall[overall["period"] == "Before"].iloc[0]
after = overall[overall["period"] == "After"].iloc[0]

difference = after["aov"] - before["aov"]
percentage = difference / before["aov"] * 100

print("\nOVERALL AOV CHANGE")
print("------------------")
print(f"Before AOV: ₹{before['aov']:,.2f}")
print(f"After AOV: ₹{after['aov']:,.2f}")
print(f"AOV difference: ₹{difference:,.2f}")
print(f"Percentage change: {percentage:.2f}%")

# Check how many restaurants have orders in both periods
restaurant_periods = data.groupby(
    ["restaurant_id", "period"]
)["order_id"].nunique().unstack(fill_value=0)

matched = restaurant_periods[
    (restaurant_periods.get("Before", 0) > 0) &
    (restaurant_periods.get("After", 0) > 0)
]

print("\nCOMPARABLE RESTAURANT CHECK")
print("---------------------------")
print(f"Boost restaurants: {len(first_campaign):,}")
print(f"Restaurants with orders before and after: {len(matched):,}")

# Recalculate AOV using only restaurants represented in both periods
matched_data = data[
    data["restaurant_id"].isin(matched.index)
]

matched_summary = matched_data.groupby("period").agg(
    orders=("order_id", "nunique"),
    revenue=("items_value_inr", "sum")
).reset_index()

matched_summary["aov"] = (
    matched_summary["revenue"] / matched_summary["orders"]
)

print("\nMATCHED RESTAURANT AOV")
print("----------------------")
print(matched_summary.to_string(index=False))

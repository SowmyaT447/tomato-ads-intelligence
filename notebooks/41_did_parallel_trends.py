
import pandas as pd

# Load validated city-level daily data
df = pd.read_csv(
    "data/processed/daily_funnel.csv"
)

df["date"] = pd.to_datetime(df["date"])

# Define rollout groups
early_cities = [
    "Bengaluru",
    "Hyderabad",
    "Pune",
    "Chennai"
]

late_cities = [
    "Ahmedabad",
    "Delhi",
    "Jaipur",
    "Kolkata",
    "Mumbai"
]

df["group"] = df["city"].apply(
    lambda city:
    "Early launch" if city in early_cities
    else "Later launch"
)

# Pre-treatment period: before 1 June 2026
pre = df[
    df["date"] < "2026-06-01"
].copy()

# Assign ISO calendar weeks
iso = pre["date"].dt.isocalendar()
pre["iso_year"] = iso.year
pre["iso_week"] = iso.week

# Calculate average daily GMV per city for each week
weekly = pre.groupby(
    ["iso_year", "iso_week", "group"]
).agg(
    average_daily_city_gmv=("gmv", "mean"),
    average_daily_sessions=("total_sessions", "mean"),
    average_daily_orders=("delivered_orders", "mean")
).reset_index()

print("\nPRE-TREATMENT WEEKLY TRENDS")
print("===========================")

print(
    weekly.to_string(index=False)
)

# Create an indexed GMV trend
weekly["gmv_index"] = (
    weekly.groupby("group")[
        "average_daily_city_gmv"
    ].transform(
        lambda x: x / x.iloc[0] * 100
    )
)

print("\nNORMALISED GMV TREND (FIRST WEEK = 100)")
print("=======================================")

print(
    weekly[
        [
            "iso_week",
            "group",
            "average_daily_city_gmv",
            "gmv_index"
        ]
    ].to_string(index=False)
)

# Compare pre-treatment group trends
trend_summary = weekly.groupby("group").agg(
    first_week_gmv=("average_daily_city_gmv", "first"),
    last_week_gmv=("average_daily_city_gmv", "last"),
    first_week_index=("gmv_index", "first"),
    last_week_index=("gmv_index", "last")
).reset_index()

trend_summary["pre_period_change_pct"] = (
    (
        trend_summary["last_week_gmv"] /
        trend_summary["first_week_gmv"]
    ) - 1
) * 100

print("\nPRE-TREATMENT TREND SUMMARY")
print("===========================")
print(trend_summary.to_string(index=False))

print("\nPRE-TREATMENT DATE RANGE")
print("========================")
print(f"Start: {pre['date'].min().date()}")
print(f"End: {pre['date'].max().date()}")

print("\nEarly-launch cities:", early_cities)
print("Later-launch cities:", late_cities)

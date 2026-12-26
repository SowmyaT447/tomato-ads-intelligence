
import pandas as pd
from itertools import permutations

df = pd.read_csv("data/processed/daily_funnel.csv")
df["date"] = pd.to_datetime(df["date"])

# Extract ISO calendar week
iso = df["date"].dt.isocalendar()
df["iso_year"] = iso.year
df["iso_week"] = iso.week

# Select week 20 and week 21 of 2026
comparison = df[
    (df["iso_year"] == 2026) &
    (df["iso_week"].isin([20, 21]))
].copy()

# Calculate weekly metrics
weekly = comparison.groupby("iso_week").agg(
    sessions=("total_sessions", "sum"),
    orders=("delivered_orders", "sum"),
    gmv=("gmv", "sum")
).reset_index()

weekly["conversion_rate"] = (
    weekly["orders"] / weekly["sessions"]
)

weekly["aov"] = weekly["gmv"] / weekly["orders"]

print("\nWEEKLY BUSINESS METRICS")
print("-----------------------")
print(weekly.to_string(index=False))

week20 = weekly[weekly["iso_week"] == 20].iloc[0]
week21 = weekly[weekly["iso_week"] == 21].iloc[0]

print("\nWEEK 20 TO WEEK 21 CHANGES")
print("--------------------------")

for metric in [
    "sessions", "orders", "gmv",
    "conversion_rate", "aov"
]:
    change = week21[metric] - week20[metric]
    pct_change = change / week20[metric] * 100

    print(
        f"{metric}: {change:,.4f} "
        f"({pct_change:.2f}%)"
    )

# Shapley decomposition of GMV change
factors = ["sessions", "conversion_rate", "aov"]
contributions = {factor: 0 for factor in factors}

for order in permutations(factors):
    values = {
        "sessions": week20["sessions"],
        "conversion_rate": week20["conversion_rate"],
        "aov": week20["aov"]
    }

    previous_gmv = (
        values["sessions"]
        * values["conversion_rate"]
        * values["aov"]
    )

    for factor in order:
        values[factor] = week21[factor]

        new_gmv = (
            values["sessions"]
            * values["conversion_rate"]
            * values["aov"]
        )

        contributions[factor] += new_gmv - previous_gmv
        previous_gmv = new_gmv

for factor in contributions:
    contributions[factor] /= 6

print("\nGMV CHANGE CONTRIBUTION")
print("-----------------------")

for factor, impact in contributions.items():
    print(f"{factor}: ₹{impact:,.2f}")

print(
    "\nTotal explained change: "
    f"₹{sum(contributions.values()):,.2f}"
)

# City-level analysis
city_weekly = comparison.groupby(
    ["city", "iso_week"]
).agg(
    sessions=("total_sessions", "sum"),
    orders=("delivered_orders", "sum"),
    gmv=("gmv", "sum")
).reset_index()

city_pivot = city_weekly.pivot(
    index="city",
    columns="iso_week",
    values="gmv"
).fillna(0)

city_pivot["gmv_change"] = (
    city_pivot[21] - city_pivot[20]
)

city_pivot["percentage_change"] = (
    city_pivot["gmv_change"] /
    city_pivot[20] * 100
)

print("\nCITY-LEVEL GMV CHANGE")
print("---------------------")
print(city_pivot.sort_values("gmv_change").to_string())

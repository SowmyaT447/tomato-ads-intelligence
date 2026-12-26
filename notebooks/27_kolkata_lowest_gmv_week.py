
import pandas as pd

df = pd.read_csv("data/processed/daily_funnel.csv")

df["date"] = pd.to_datetime(df["date"])

iso = df["date"].dt.isocalendar()
df["iso_year"] = iso.year
df["iso_week"] = iso.week

kolkata = df[df["city"] == "Kolkata"].copy()

weekly = kolkata.groupby(
    ["iso_year", "iso_week"]
).agg(
    gmv=("gmv", "sum"),
    orders=("delivered_orders", "sum"),
    sessions=("total_sessions", "sum")
).reset_index()

weekly = weekly.sort_values(
    ["iso_year", "iso_week"]
).reset_index(drop=True)

# Find the week with the lowest GMV
lowest_index = weekly["gmv"].idxmin()
lowest = weekly.loc[lowest_index]

print("\nKOLKATA WEEKLY GMV")
print("------------------")
print(weekly.to_string(index=False))

print("\nLOWEST GMV WEEK")
print("---------------")
print(f"Year: {lowest['iso_year']}")
print(f"Week: {lowest['iso_week']}")
print(f"GMV: ₹{lowest['gmv']:,.2f}")

# Compare with the previous calendar week
if lowest_index > 0:
    previous = weekly.loc[lowest_index - 1]

    difference = lowest["gmv"] - previous["gmv"]
    percentage = difference / previous["gmv"] * 100

    print("\nCOMPARISON WITH PREVIOUS WEEK")
    print("-----------------------------")
    print(f"Previous week: {int(previous['iso_week'])}")
    print(f"Previous GMV: ₹{previous['gmv']:,.2f}")
    print(f"GMV difference: ₹{difference:,.2f}")
    print(f"Percentage change: {percentage:.2f}%")
else:
    print("No previous week available for comparison.")

import pandas as pd
from itertools import permutations

df = pd.read_csv("data/processed/daily_funnel.csv")
df["date"] = pd.to_datetime(df["date"])

# Dataset-relative weeks
start_date = df["date"].min()
df["project_week"] = (
    ((df["date"] - start_date).dt.days // 7) + 1
)

# Standardise city names
city_mapping = {
    "Bangalore": "Bengaluru",
    "New Delhi": "Delhi",
    "Bombay": "Mumbai",
    "Calcutta": "Kolkata"
}

df["city"] = (
    df["city"].astype(str).str.strip().replace(city_mapping)
)

# Compare project Weeks 20 and 21
weekly = (
    df[df["project_week"].isin([20, 21])]
    .groupby(["city", "project_week"])
    .agg(
        sessions=("total_sessions", "sum"),
        orders=("delivered_orders", "sum"),
        gmv=("gmv", "sum")
    )
    .reset_index()
)

weekly["conversion_rate"] = (
    weekly["orders"] / weekly["sessions"]
)
weekly["aov"] = weekly["gmv"] / weekly["orders"]

print("\nCITY-LEVEL PROJECT WEEK 20 VS 21")
print(weekly.to_string(index=False))

# Kolkata analysis
kolkata = weekly[weekly["city"] == "Kolkata"].set_index("project_week")

w20 = kolkata.loc[20]
w21 = kolkata.loc[21]

print("\nKOLKATA WEEK 20 VS WEEK 21")
for metric in ["sessions", "orders", "gmv", "conversion_rate", "aov"]:
    old = w20[metric]
    new = w21[metric]
    change = new - old
    pct = change / old * 100 if old != 0 else float("nan")
    print(f"{metric}: {old:,.4f} -> {new:,.4f} | Change: {change:,.4f} ({pct:.2f}%)")

# Shapley decomposition
factors = ["sessions", "conversion_rate", "aov"]
contributions = {factor: 0.0 for factor in factors}

for order in permutations(factors):
    values = {factor: w20[factor] for factor in factors}
    previous_gmv = values["sessions"] * values["conversion_rate"] * values["aov"]

    for factor in order:
        values[factor] = w21[factor]
        new_gmv = (
            values["sessions"]
            * values["conversion_rate"]
            * values["aov"]
        )
        contributions[factor] += new_gmv - previous_gmv
        previous_gmv = new_gmv

for factor in contributions:
    contributions[factor] /= 6

print("\nKOLKATA GMV DECLINE DECOMPOSITION")
for factor, value in contributions.items():
    print(f"{factor}: INR {value:,.2f}")

print(f"Total explained change: INR {sum(contributions.values()):,.2f}")
print(f"Actual GMV change: INR {w21['gmv'] - w20['gmv']:,.2f}")

import pandas as pd

# STEP 1: Load daily funnel
df = pd.read_csv(
    "data/processed/daily_funnel.csv"
)

# STEP 2: Convert dates
df["date"] = pd.to_datetime(df["date"])

# STEP 3: Calculate ISO calendar week
df["iso_week"] = df["date"].dt.isocalendar().week.astype(int)
df["iso_year"] = df["date"].dt.isocalendar().year.astype(int)

# STEP 4: Calculate dataset-relative week
start_date = df["date"].min()

df["project_week"] = (
    ((df["date"] - start_date).dt.days // 7) + 1
)

# STEP 5: Aggregate GMV by ISO week
iso_weekly = df.groupby(
    ["iso_year", "iso_week"]
)["gmv"].sum().reset_index()

# STEP 6: Aggregate GMV by project week
project_weekly = df.groupby(
    "project_week"
)["gmv"].sum().reset_index()

print("ISO CALENDAR WEEK 21 VS WEEK 20")
print("--------------------------------")

iso_comparison = iso_weekly[
    (iso_weekly["iso_year"] == 2026) &
    (iso_weekly["iso_week"].isin([20, 21]))
]

print(iso_comparison.to_string(index=False))

print("\nDATASET-RELATIVE WEEK 21 VS WEEK 20")
print("-----------------------------------")

project_comparison = project_weekly[
    project_weekly["project_week"].isin([20, 21])
]

print(project_comparison.to_string(index=False))

# STEP 7: Calculate percentage change
for name, data in [
    ("ISO", iso_comparison),
    ("PROJECT", project_comparison)
]:
    data = data.sort_values(
        "iso_week" if name == "ISO" else "project_week"
    )

    if len(data) == 2:
        week20 = data.iloc[0]["gmv"]
        week21 = data.iloc[1]["gmv"]

        change = week21 - week20
        percentage = change / week20 * 100

        print(f"\n{name} week 20 to week 21 change:")
        print("GMV difference:", round(change, 2))
        print("Percentage change:", round(percentage, 2), "%")


import pandas as pd
import statsmodels.formula.api as smf

df = pd.read_csv(
    "data/processed/daily_funnel.csv"
)

df["date"] = pd.to_datetime(df["date"])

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

df = df[
    df["city"].isin(early_cities + late_cities)
].copy()

df["treated_group"] = df["city"].isin(
    early_cities
).astype(int)

# Use only the pre-treatment period
df = df[df["date"] < "2026-06-01"].copy()

# Create a continuous time index
df["time_index"] = (
    df["date"] - df["date"].min()
).dt.days

# Interaction tests whether the early group has a
# different linear GMV trend from the later group.
model = smf.ols(
    "gmv ~ treated_group + time_index "
    "+ treated_group:time_index",
    data=df
).fit(cov_type="HC3")

print("\nFORMAL PARALLEL TRENDS TEST")
print("===========================")

print(model.summary())

interaction = "treated_group:time_index"

coefficient = model.params[interaction]
p_value = model.pvalues[interaction]

print("\nPRE-TREND INTERACTION")
print("=====================")
print(f"Coefficient: {coefficient:.4f}")
print(f"P-value: {p_value:.4f}")

if p_value < 0.05:
    print(
        "The groups have statistically different "
        "linear pre-treatment trends."
    )
else:
    print(
        "No statistically significant difference "
        "in linear pre-treatment trends was detected."
    )

print(
    "\nIMPORTANT: Failure to detect a difference "
    "does not prove parallel trends."
)

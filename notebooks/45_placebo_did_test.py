
import pandas as pd
import statsmodels.formula.api as smf

df = pd.read_csv("data/processed/daily_funnel.csv")
df["date"] = pd.to_datetime(df["date"])

early = ["Bengaluru", "Hyderabad", "Pune", "Chennai"]
late = ["Ahmedabad", "Delhi", "Jaipur", "Kolkata", "Mumbai"]

# Use only dates before the real 1 June rollout
df = df[
    df["city"].isin(early + late)
    & (df["date"] < "2026-06-01")
].copy()

# Pretend the rollout happened on 1 May
placebo_date = pd.Timestamp("2026-05-01")

df["treated_group"] = df["city"].isin(early).astype(int)
df["post_placebo"] = (df["date"] >= placebo_date).astype(int)
df["placebo_did"] = df["treated_group"] * df["post_placebo"]

model = smf.ols(
    "gmv ~ placebo_did + C(city) + C(date)",
    data=df
).fit(
    cov_type="cluster",
    cov_kwds={"groups": df["city"]}
)

print("\nPLACEBO DID TEST")
print("================")
print("Fake rollout date:", placebo_date.date())
print("Observations:", len(df))
print("Cities:", df["city"].nunique())

print("\nPlacebo effect:", round(model.params["placebo_did"], 2))
print("P-value:", round(model.pvalues["placebo_did"], 4))
print("95% CI:")
print(model.conf_int().loc["placebo_did"])

print(
    "\nInterpretation: a significant placebo effect may indicate "
    "that the model is capturing pre-existing group differences "
    "rather than the actual rollout."
)
print(
    "Caution: inference with only nine city clusters is uncertain."
)

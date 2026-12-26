
import pandas as pd
import statsmodels.formula.api as smf

df = pd.read_csv("data/processed/daily_funnel.csv")
df["date"] = pd.to_datetime(df["date"])

early_cities = [
    "Bengaluru", "Hyderabad", "Pune", "Chennai"
]

late_cities = [
    "Ahmedabad", "Delhi", "Jaipur", "Kolkata", "Mumbai"
]

# Keep the comparison period before the later-city rollout
df = df[
    df["city"].isin(early_cities + late_cities)
    & (df["date"] <= "2026-07-26")
].copy()

# Treatment group indicator
df["treated_group"] = (
    df["city"].isin(early_cities).astype(int)
)

# Post-rollout indicator
df["post"] = (
    df["date"] >= "2026-06-01"
).astype(int)

# Difference-in-Differences interaction
df["did"] = df["treated_group"] * df["post"]

print("DID DATA CHECK")
print("==============")
print("Rows:", len(df))
print("Cities:", df["city"].nunique())
print("Date range:", df["date"].min(), "to", df["date"].max())

# City fixed effects and date fixed effects
model = smf.ols(
    "gmv ~ did + C(city) + C(date)",
    data=df
).fit(
    cov_type="cluster",
    cov_kwds={"groups": df["city"]}
)

print("\nDID REGRESSION RESULTS")
print("======================")
print(model.summary())

effect = model.params["did"]
p_value = model.pvalues["did"]
ci = model.conf_int().loc["did"]

print("\nESTIMATED DID EFFECT")
print("====================")
print(f"Incremental daily GMV per early-launch city: ₹{effect:,.2f}")
print(f"P-value: {p_value:.4f}")
print(
    f"95% confidence interval: "
    f"₹{ci.iloc[0]:,.2f} to ₹{ci.iloc[1]:,.2f}"
)

print("\nINTERPRETATION")
print("==============")
if effect > 0:
    print("The estimated treatment effect is positive.")
else:
    print("The estimated treatment effect is negative.")

if p_value < 0.05:
    print("The estimate is statistically significant at the 5% level.")
else:
    print("The estimate is not statistically significant at the 5% level.")

print(
    "\nCaution: only 9 city clusters are available. "
    "Cluster-robust p-values and confidence intervals may be unreliable "
    "with so few clusters. This is an observational rollout comparison, "
    "not randomized experimentation."
)


import pandas as pd
import statsmodels.formula.api as smf

df = pd.read_csv("data/processed/daily_funnel.csv")
df["date"] = pd.to_datetime(df["date"])

early_cities = ["Bengaluru", "Hyderabad", "Pune", "Chennai"]
late_cities = ["Ahmedabad", "Delhi", "Jaipur", "Kolkata", "Mumbai"]

# Keep only the pre-treatment period
df = df[
    df["city"].isin(early_cities + late_cities)
    & (df["date"] < "2026-06-01")
].copy()

df["group"] = df["city"].apply(
    lambda city: "Early" if city in early_cities else "Later"
)

# Average daily GMV per city in each rollout group
daily = (
    df.groupby(["date", "group"])["gmv"]
    .mean()
    .unstack()
    .reset_index()
)

# Difference between early and later groups
daily["gmv_gap"] = daily["Early"] - daily["Later"]
daily["time_index"] = (
    daily["date"] - daily["date"].min()
).dt.days
daily["day_of_week"] = daily["date"].dt.dayofweek

# Test whether the gap has a linear pre-treatment trend.
# HAC standard errors account for autocorrelation up to 7 daily lags.
model = smf.ols(
    "gmv_gap ~ time_index + C(day_of_week)",
    data=daily
).fit(
    cov_type="HAC",
    cov_kwds={"maxlags": 7}
)

print("\nHAC ROBUST PARALLEL TRENDS TEST")
print("================================")
print(model.summary())

coef = model.params["time_index"]
p_value = model.pvalues["time_index"]
ci = model.conf_int().loc["time_index"]

print("\nPRE-TREND ROBUSTNESS RESULT")
print("===========================")
print(f"Daily gap trend: {coef:.2f} INR")
print(f"P-value: {p_value:.4f}")
print(f"95% confidence interval: {ci.iloc[0]:.2f} to {ci.iloc[1]:.2f}")

if p_value < 0.05:
    print("Evidence of a statistically significant pre-treatment trend difference.")
else:
    print("No statistically significant pre-treatment gap trend detected.")

print("\nThis test is a robustness check, not proof of parallel trends.")

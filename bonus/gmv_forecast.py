import duckdb
import pandas as pd
import numpy as np
import json
from pathlib import Path

DB_PATH = "database/tomato_ads_deployment.duckdb"
OUTPUT_DIR = Path("reports")
OUTPUT_DIR.mkdir(exist_ok=True)

HOLDOUT_DAYS = 28
FORECAST_DAYS = 14
MIN_TRAIN_DAYS = 56

con = duckdb.connect(DB_PATH, read_only=True)

daily = con.execute("""
    SELECT
        CAST(order_timestamp AS DATE) AS date,
        city,
        SUM(
            CASE
                WHEN LOWER(status) = 'delivered'
                THEN items_value_inr
                ELSE 0
            END
        ) AS gmv
    FROM fact_orders
    GROUP BY 1, 2
    ORDER BY 1, 2
""").df()

con.close()

daily["date"] = pd.to_datetime(daily["date"])
daily["gmv"] = daily["gmv"].astype(float)

cities = sorted(daily["city"].dropna().unique())

all_dates = pd.date_range(
    daily["date"].min(),
    daily["date"].max(),
    freq="D"
)

# Create a complete daily city-level panel.
full_index = pd.MultiIndex.from_product(
    [cities, all_dates],
    names=["city", "date"]
)

panel = (
    daily.set_index(["city", "date"])["gmv"]
    .reindex(full_index, fill_value=0)
    .reset_index()
)

panel["weekday"] = panel["date"].dt.dayofweek

cutoff = panel["date"].max() - pd.Timedelta(
    days=HOLDOUT_DAYS - 1
)

train = panel[panel["date"] < cutoff].copy()
test = panel[panel["date"] >= cutoff].copy()

if train["date"].nunique() < MIN_TRAIN_DAYS:
    raise ValueError("Insufficient training history for the forecast.")

# Weekday-average forecast, trained only on pre-holdout data.
weekday_means = (
    train.groupby(["city", "weekday"])["gmv"]
    .mean()
    .to_dict()
)

city_means = train.groupby("city")["gmv"].mean().to_dict()

def predict(row):
    return weekday_means.get(
        (row["city"], row["weekday"]),
        city_means.get(row["city"], 0)
    )

test["predicted_gmv"] = test.apply(predict, axis=1)
test["error"] = test["gmv"] - test["predicted_gmv"]
test["absolute_error"] = test["error"].abs()

# Backtest metrics.
mae = float(test["absolute_error"].mean())

total_actual = float(test["gmv"].sum())
wape = (
    float(test["absolute_error"].sum() / total_actual * 100)
    if total_actual > 0 else None
)

# Error intervals per city, with pooled fallback.
pooled_low = float(test["error"].quantile(0.10))
pooled_high = float(test["error"].quantile(0.90))

city_error_bounds = {}

for city in cities:
    errors = test.loc[test["city"] == city, "error"]

    if len(errors) >= 10:
        city_error_bounds[city] = (
            float(errors.quantile(0.10)),
            float(errors.quantile(0.90))
        )
    else:
        city_error_bounds[city] = (pooled_low, pooled_high)

# Refit weekday averages using all available history.
final_means = (
    panel.groupby(["city", "weekday"])["gmv"]
    .mean()
    .to_dict()
)

final_city_means = panel.groupby("city")["gmv"].mean().to_dict()

future_dates = pd.date_range(
    panel["date"].max() + pd.Timedelta(days=1),
    periods=FORECAST_DAYS,
    freq="D"
)

forecast_rows = []

for city in cities:
    low_error, high_error = city_error_bounds[city]

    for date in future_dates:
        prediction = float(
            final_means.get(
                (city, date.dayofweek),
                final_city_means.get(city, 0)
            )
        )

        lower = max(0, prediction + low_error)
        upper = max(lower, prediction + high_error)

        forecast_rows.append({
            "date": date.date().isoformat(),
            "city": city,
            "forecast_gmv_inr": round(prediction, 2),
            "lower_80_inr": round(lower, 2),
            "upper_80_inr": round(upper, 2),
            "interval_method": "Backtest residual 10th-90th percentiles"
        })

forecast = pd.DataFrame(forecast_rows)

# Add overall business forecast.
overall = (
    forecast.groupby("date", as_index=False)[
        ["forecast_gmv_inr", "lower_80_inr", "upper_80_inr"]
    ].sum()
)

overall["city"] = "ALL CITIES"
overall["interval_method"] = (
    "Sum of city-level residual-based intervals"
)

forecast = pd.concat(
    [forecast, overall[forecast.columns]],
    ignore_index=True
)

backtest_file = OUTPUT_DIR / "bonus_gmv_forecast_backtest.csv"
forecast_file = OUTPUT_DIR / "bonus_gmv_forecast.csv"
summary_file = OUTPUT_DIR / "bonus_gmv_forecast_summary.json"

test.to_csv(backtest_file, index=False)
forecast.to_csv(forecast_file, index=False)

summary = {
    "forecast_method": "City-level weekday historical average",
    "gmv_definition": "Delivered items_value_inr",
    "training_start": str(train["date"].min().date()),
    "training_end": str(train["date"].max().date()),
    "holdout_start": str(test["date"].min().date()),
    "holdout_end": str(test["date"].max().date()),
    "holdout_days": HOLDOUT_DAYS,
    "forecast_days": FORECAST_DAYS,
    "cities": len(cities),
    "backtest_mae_inr_per_city_day": round(mae, 2),
    "backtest_wape_percent": (
        round(wape, 2) if wape is not None else None
    ),
    "interval": "80% empirical residual interval",
    "limitations": [
        "Weekday averages do not explicitly model trend or growth.",
        "Intervals are empirical backtest error ranges, not guaranteed bounds.",
        "Future promotions, weather and market changes may affect actual GMV."
    ]
}

with open(summary_file, "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=4)

print("\n===== GMV FORECAST BACKTEST =====")
for key, value in summary.items():
    print(f"{key}: {value}")

print("\n===== OVERALL 14-DAY FORECAST =====")
print(
    forecast[forecast["city"] == "ALL CITIES"][
        ["date", "forecast_gmv_inr", "lower_80_inr", "upper_80_inr"]
    ].to_string(index=False)
)

print("\n===== CITY FORECAST TOTALS =====")
print(
    forecast[forecast["city"] != "ALL CITIES"]
    .groupby("city")["forecast_gmv_inr"]
    .sum()
    .sort_values(ascending=False)
    .round(2)
    .to_string()
)

print("\nSaved:", backtest_file)
print("Saved:", forecast_file)
print("Saved:", summary_file)

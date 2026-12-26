
import pandas as pd

# STEP 1: Load daily GMV and session data
daily_gmv = pd.read_csv(
    "data/processed/daily_city_gmv.csv"
)

sessions = pd.read_csv(
    "data/raw/sessions.csv"
)

# STEP 2: Standardise city names
city_mapping = {
    "Bombay": "Mumbai",
    "Calcutta": "Kolkata",
    "New Delhi": "Delhi",
    "Bangalore": "Bengaluru"
}

sessions["city"] = sessions["city"].replace(city_mapping)

# STEP 3: Aggregate sessions by date and city
sessions["date"] = pd.to_datetime(
    sessions["date"]
).dt.date

session_summary = sessions.groupby(
    ["date", "city"]
).agg(
    total_sessions=("sessions", "sum")
).reset_index()

# STEP 4: Convert GMV dates
daily_gmv["date"] = pd.to_datetime(
    daily_gmv["date"]
).dt.date

# STEP 5: Combine GMV and traffic
funnel = daily_gmv.merge(
    session_summary,
    on=["date", "city"],
    how="left",
    validate="one_to_one"
)

# STEP 6: Check missing sessions
print("Missing session records:", funnel["total_sessions"].isna().sum())

# STEP 7: Calculate conversion rate
funnel["conversion_rate"] = (
    funnel["delivered_orders"] /
    funnel["total_sessions"]
) * 100

# STEP 8: Calculate average order value
funnel["aov"] = (
    funnel["gmv"] /
    funnel["delivered_orders"]
)

# STEP 9: Verify GMV formula
funnel["recalculated_gmv"] = (
    funnel["total_sessions"] *
    (funnel["conversion_rate"] / 100) *
    funnel["aov"]
)

funnel["gmv_difference"] = (
    funnel["gmv"] - funnel["recalculated_gmv"]
)

# STEP 10: Save final funnel dataset
funnel.to_csv(
    "data/processed/daily_funnel.csv",
    index=False
)

print("\nDAILY FUNNEL ANALYSIS")
print("---------------------")
print("Rows:", len(funnel))
print("Total sessions:", funnel["total_sessions"].sum())
print("Total delivered orders:", funnel["delivered_orders"].sum())
print("Total GMV:", round(funnel["gmv"].sum(), 2))
print("Overall conversion rate:",
      round(
          funnel["delivered_orders"].sum() /
          funnel["total_sessions"].sum() * 100, 2
      ), "%")
print("Overall AOV:",
      round(
          funnel["gmv"].sum() /
          funnel["delivered_orders"].sum(), 2
      ))
print("Maximum GMV reconciliation difference:",
      funnel["gmv_difference"].abs().max())

print("\nSaved: data/processed/daily_funnel.csv")

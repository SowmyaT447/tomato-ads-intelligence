
import pandas as pd

orders = pd.read_csv("data/processed/cleaned_orders.csv")
campaigns = pd.read_csv("data/raw/campaigns.csv")

orders["order_ts"] = pd.to_datetime(orders["order_ts"])

orders["city"] = orders["city"].replace({
    "Bangalore": "Bengaluru",
    "New Delhi": "Delhi",
    "Calcutta": "Kolkata",
    "Bombay": "Mumbai"
})

boost_restaurants = set(campaigns["restaurant_id"].unique())

launch_dates = {
    "Bengaluru": "2026-06-01",
    "Hyderabad": "2026-06-01",
    "Pune": "2026-06-01",
    "Chennai": "2026-06-01",
    "Ahmedabad": "2026-07-27",
    "Delhi": "2026-07-27",
    "Jaipur": "2026-07-27",
    "Kolkata": "2026-07-27",
    "Mumbai": "2026-07-27"
}

orders = orders[orders["status"] == "delivered"].copy()
orders["launch_date"] = pd.to_datetime(
    orders["city"].map(launch_dates)
)

orders = orders.dropna(subset=["launch_date"])

orders["period"] = "Before launch"
orders.loc[
    orders["order_ts"] >= orders["launch_date"],
    "period"
] = "After launch"

orders["cohort"] = "Non-Boost restaurants"
orders.loc[
    orders["restaurant_id"].isin(boost_restaurants),
    "cohort"
] = "Boost restaurants"

# Scenario A: Boost restaurants, before vs after launch
scenario_a = orders[
    orders["cohort"] == "Boost restaurants"
]

# Scenario B: All restaurants, before vs after launch
scenario_b = orders

# Scenario C: Non-Boost restaurants, before vs after launch
scenario_c = orders[
    orders["cohort"] == "Non-Boost restaurants"
]

# Scenario D: Boost vs non-Boost restaurants after launch
scenario_d = orders[
    orders["period"] == "After launch"
]

def show_aov(name, df):
    result = df.groupby(
        ["cohort", "period"]
    ).agg(
        orders=("order_id", "nunique"),
        revenue=("items_value_inr", "sum")
    ).reset_index()

    result["aov"] = result["revenue"] / result["orders"]

    print(f"\n{name}")
    print("-" * len(name))
    print(result.round(2).to_string(index=False))

show_aov("SCENARIO A: BOOST RESTAURANTS", scenario_a)
show_aov("SCENARIO B: ALL RESTAURANTS", scenario_b)
show_aov("SCENARIO C: NON-BOOST RESTAURANTS", scenario_c)
show_aov("SCENARIO D: AFTER LAUNCH COHORT COMPARISON", scenario_d)

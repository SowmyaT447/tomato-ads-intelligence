
import pandas as pd

# STEP 1: Load cleaned orders
orders = pd.read_csv(
    "data/processed/cleaned_orders.csv"
)

# STEP 2: Convert order timestamp
orders["order_ts"] = pd.to_datetime(orders["order_ts"])

# STEP 3: Standardise city names
city_mapping = {
    "Bombay": "Mumbai",
    "Calcutta": "Kolkata",
    "New Delhi": "Delhi",
    "Bangalore": "Bengaluru"
}

orders["city"] = orders["city"].replace(city_mapping)

# STEP 4: Keep delivered orders
delivered = orders[
    orders["status"] == "delivered"
].copy()

# STEP 5: Extract order date
delivered["date"] = delivered["order_ts"].dt.date

# STEP 6: Aggregate daily city-level data
daily_city = delivered.groupby(
    ["date", "city"]
).agg(
    delivered_orders=("order_id", "nunique"),
    gmv=("items_value_inr", "sum"),
    unique_customers=("customer_id", "nunique")
).reset_index()

# STEP 7: Save the dataset
daily_city.to_csv(
    "data/processed/daily_city_gmv.csv",
    index=False
)

print("DAILY CITY DATA CREATED")
print("-----------------------")
print("Rows:", len(daily_city))
print("Cities:", daily_city["city"].nunique())
print("Date range:",
      daily_city["date"].min(),
      "to",
      daily_city["date"].max())

print("\nSample records:")
print(daily_city.head(10).to_string(index=False))

print("\nSaved: data/processed/daily_city_gmv.csv")

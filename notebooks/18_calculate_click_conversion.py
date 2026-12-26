
import pandas as pd

# Load attributed orders and eligible clicks
orders = pd.read_csv(
    "data/processed/attributed_orders_7d.csv"
)

clicks = pd.read_csv(
    "data/processed/valid_clicks.csv"
)

# Count distinct clicks assigned at least one order
converting_clicks = orders["click_id"].nunique()

# Count all eligible clicks
total_clicks = clicks["click_id"].nunique()

# Calculate click-to-order conversion rate
conversion_rate = (
    converting_clicks / total_clicks
) * 100

print("CLICK-TO-ORDER CONVERSION")
print("-------------------------")
print("Eligible clicks:", total_clicks)
print("Distinct converting clicks:", converting_clicks)
print("Clicks without attributed orders:",
      total_clicks - converting_clicks)
print("Conversion rate:", round(conversion_rate, 2), "%")

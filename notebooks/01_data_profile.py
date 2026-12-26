from pathlib import Path
import pandas as pd

DATA = Path("data/raw")
FILES = [
    "orders.csv", "ad_clicks.csv", "ad_impressions.csv",
    "campaigns.csv", "restaurants.csv", "sessions.csv", "calendar.csv"
]

def main():
    for filename in FILES:
        path = DATA / filename
        df = pd.read_csv(path)
        print(f"\\n## {filename}")
        print(f"rows={len(df):,}; columns={len(df.columns)}")
        print("duplicate full rows:", int(df.duplicated().sum()))
        print("missing by column:")
        print(df.isna().sum().to_string())
        print("dtypes:")
        print(df.dtypes.astype(str).to_string())

    orders = pd.read_csv(DATA / "orders.csv")
    print("\\n## Order key checks")
    print("duplicate order_id rows:", int(orders.order_id.duplicated().sum()))
    print("duplicate exact rows:", int(orders.duplicated().sum()))
    print("city labels:", sorted(orders.city.dropna().unique().tolist()))
    print("status counts:")
    print(orders.status.value_counts(dropna=False).to_string())

if __name__ == "__main__":
    main()


import pandas as pd

orders = pd.read_csv(
    "data/processed/cleaned_orders.csv"
)

total_orders = len(orders)

status_counts = orders["status"].value_counts()

delivered = status_counts.get("delivered", 0)
cancelled = status_counts.get("cancelled", 0)
payment_failed = status_counts.get("payment_failed", 0)

failed_orders = cancelled + payment_failed

print("\nORDER STATUS ANALYSIS")
print("---------------------")

print(f"Total orders: {total_orders:,}")
print(f"Delivered: {delivered:,}")
print(f"Cancelled: {cancelled:,}")
print(f"Payment failed: {payment_failed:,}")

print("\nORDER FAILURE METRICS")
print("---------------------")

print(
    f"Cancelled share: "
    f"{cancelled / total_orders * 100:.2f}%"
)

print(
    f"Payment failure share: "
    f"{payment_failed / total_orders * 100:.2f}%"
)

print(
    f"Combined failure share: "
    f"{failed_orders / total_orders * 100:.2f}%"
)

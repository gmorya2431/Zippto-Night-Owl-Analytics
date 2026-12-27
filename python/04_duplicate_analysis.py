
import pandas as pd

file_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data\orders.csv"

orders = pd.read_csv(file_path)

duplicates = orders[
    orders.duplicated(subset=["order_id"], keep=False)
].copy()

print("\nTOTAL ROWS WITH DUPLICATE ORDER IDs:")
print(len(duplicates))

print("\nNUMBER OF DUPLICATE ORDER IDs:")
print(duplicates["order_id"].nunique())

print("\nDUPLICATE FREQUENCY:")
print(duplicates["order_id"].value_counts().value_counts().sort_index())

conflicts = duplicates.groupby("order_id").agg(
    total_rows=("order_id", "size"),
    different_statuses=("status", "nunique"),
    different_gmv=("gmv", "nunique"),
    different_customers=("customer_id", "nunique"),
    different_timestamps=("created_at", "nunique")
)

print("\nDUPLICATE CONFLICT SUMMARY:")
print(conflicts.describe())

print("\nORDERS WITH CONFLICTING STATUSES:")
print(conflicts[conflicts["different_statuses"] > 1].head(10))

duplicates.to_csv(
    r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\duplicate_orders_review.csv",
    index=False
)

print("\nDuplicate investigation completed!")

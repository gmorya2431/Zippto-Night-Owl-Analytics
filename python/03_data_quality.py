
import pandas as pd

file_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data\orders.csv"

orders = pd.read_csv(file_path)

print("\n========== DATA QUALITY REPORT ==========")

print("\n1. Total Raw Records:")
print(len(orders))

print("\n2. Duplicate Order IDs:")
print(orders["order_id"].duplicated().sum())

print("\n3. Duplicate Complete Rows:")
print(orders.duplicated().sum())

print("\n4. City Values:")
print(orders["city"].value_counts(dropna=False))

print("\n5. UTC Timestamp Records:")
print(orders["created_at"].astype(str).str.endswith("Z").sum())

print("\n6. Test Orders:")
print(orders["is_test"].value_counts(dropna=False))

print("\n7. Order Status:")
print(orders["status"].value_counts(dropna=False))

print("\n8. Negative GMV Records:")
print((orders["gmv"] < 0).sum())

print("\n9. Missing Values:")
print(orders.isnull().sum())

print("\n========== INVESTIGATION COMPLETED ==========")

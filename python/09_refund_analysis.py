import pandas as pd

file_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data\orders_deduplicated.csv"

orders = pd.read_csv(file_path)

print("\n========== STATUS DISTRIBUTION ==========")
print(orders["status"].value_counts(dropna=False))

print("\n========== NEGATIVE GMV ANALYSIS ==========")
print("Negative GMV rows:", (orders["gmv"] < 0).sum())
print("Zero GMV rows:", (orders["gmv"] == 0).sum())
print("Positive GMV rows:", (orders["gmv"] > 0).sum())

print("\n========== REFUND STATUS ANALYSIS ==========")

refunded = orders[orders["status"] == "REFUNDED"]

print("Refunded rows:", len(refunded))
print("Refunded rows with negative GMV:", (refunded["gmv"] < 0).sum())
print("Refunded rows with positive GMV:", (refunded["gmv"] > 0).sum())

print("\n========== TEST ORDER ANALYSIS ==========")

print(orders["is_test"].value_counts(dropna=False))

print("\nTest orders by status:")
print(pd.crosstab(orders["status"], orders["is_test"]))

print("\n========== REFUND SAMPLE ==========")

print(
    refunded[
        ["order_id", "customer_id", "city", "status", "gmv",
         "discount", "delivery_fee", "is_test"]
    ].head(10).to_string(index=False)
)

print("\n========== STATUS AND GMV CROSS-CHECK ==========")

print(pd.crosstab(
    orders["status"],
    orders["gmv"] < 0,
    margins=True
))

print("\nRefund investigation completed!")
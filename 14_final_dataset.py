import pandas as pd

file_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data\orders_deduplicated.csv"
output_folder = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data"

orders = pd.read_csv(file_path)

print("\n========== FINAL DATASET PREPARATION ==========")
print("Input records:", len(orders))

refunds = orders[orders["status"] == "REFUNDED"].copy()
originals = orders[orders["status"] != "REFUNDED"].copy()

delivered_orders = originals[
    (originals["status"] == "DELIVERED") &
    (originals["is_test"] == False)
].copy()

print("\n========== DELIVERED ORDERS ==========")
print("Delivered non-test orders:", len(delivered_orders))
print("Remaining test orders:", delivered_orders["is_test"].sum())
print("Remaining non-delivered orders:", 
      (delivered_orders["status"] != "DELIVERED").sum())
print("Duplicate order IDs:", 
      delivered_orders["order_id"].duplicated().sum())
print("Missing IST timestamps:", 
      delivered_orders["created_at_ist"].isna().sum())
print("Missing city values:", 
      delivered_orders["city"].isna().sum())

delivered_path = output_folder + r"\orders_analysis_ready.csv"
delivered_orders.to_csv(delivered_path, index=False)

refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

original_metadata = delivered_orders[
    [
        "order_id",
        "customer_id",
        "store_id",
        "city",
        "created_at_ist",
        "gmv",
        "is_test"
    ]
].copy()

refunds_linked = refunds.merge(
    original_metadata,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original"),
    indicator=True
)

refunds_linked["refund_amount"] = refunds_linked["gmv_refund"].abs()

print("\n========== REFUND DATASET ==========")
print("Refund transactions:", len(refunds_linked))
print("Matched to delivered non-test orders:",
      (refunds_linked["_merge"] == "both").sum())
print("Unmatched refunds:",
      (refunds_linked["_merge"] == "left_only").sum())

refund_path = output_folder + r"\refunds_analysis_ready.csv"
refunds_linked.to_csv(refund_path, index=False)

print("\n========== FINAL SUMMARY ==========")
print("Raw deduplicated records:", len(orders))
print("Delivered non-test orders:", len(delivered_orders))
print("Refund transactions:", len(refunds_linked))
print("Cancelled orders:", (originals["status"] == "CANCELLED").sum())
print("Test orders excluded:", orders["is_test"].sum())

print("\n========== SAVED FILES ==========")
print(delivered_path)
print(refund_path)

print("\nFinal dataset preparation completed!")

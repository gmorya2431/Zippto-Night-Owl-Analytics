import pandas as pd

file_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data\orders_deduplicated.csv"

orders = pd.read_csv(file_path)

refunds = orders[orders["status"] == "REFUNDED"].copy()
originals = orders[orders["status"] != "REFUNDED"].copy()

refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

matched = refunds.merge(
    originals[
        ["order_id", "status", "is_test", "city", "gmv"]
    ],
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original"),
    indicator=True
)

print("\n========== REFUND MATCH VALIDATION ==========")
print("Total refund records:", len(refunds))
print("Matched refunds:", (matched["_merge"] == "both").sum())
print("Unmatched refunds:", (matched["_merge"] == "left_only").sum())

print("\n========== ORIGINAL ORDER TEST STATUS ==========")
print(matched["is_test_original"].value_counts(dropna=False))

print("\n========== ORIGINAL ORDER STATUS ==========")
print(matched["status_original"].value_counts(dropna=False))

print("\n========== REFUNDS LINKED TO TEST ORDERS ==========")
print(
    "Refunds linked to test orders:",
    (matched["is_test_original"] == True).sum()
)

print("\n========== MULTIPLE REFUNDS CHECK ==========")
refund_counts = refunds["original_order_id"].value_counts()

print("Original orders with multiple refunds:", (refund_counts > 1).sum())
print("Maximum refunds for one original order:", refund_counts.max())

print("\nRefund test validation completed!")
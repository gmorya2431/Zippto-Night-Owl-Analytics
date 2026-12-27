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
        ["order_id", "status", "gmv", "customer_id", "city", "is_test"]
    ],
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original"),
    indicator=True
)

print("\n========== REFUND MATCHING ==========")

print("Total refund records:", len(refunds))
print("Matched refunds:", (matched["_merge"] == "both").sum())
print("Unmatched refunds:", (matched["_merge"] == "left_only").sum())

print("\n========== ORIGINAL ORDER STATUS ==========")
print(matched["status_original"].value_counts(dropna=False))

print("\n========== REFUND AMOUNT COMPARISON ==========")

matched["refund_amount"] = matched["gmv_refund"].abs()

matched["amount_difference"] = (
    matched["gmv_original"] - matched["refund_amount"]
)

print("Full GMV refunds:",
      (matched["amount_difference"].abs() < 0.01).sum())

print("Partial or different amount refunds:",
      (matched["amount_difference"].abs() >= 0.01).sum())

print("\n========== UNMATCHED REFUND EXAMPLES ==========")

print(
    matched[matched["_merge"] == "left_only"][
        ["order_id_refund", "original_order_id", "gmv_refund"]
    ].head(10).to_string(index=False)
)

print("\n========== REFUND MATCHING COMPLETED ==========")
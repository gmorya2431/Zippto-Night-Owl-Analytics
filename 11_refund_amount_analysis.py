import pandas as pd

file_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data\orders_deduplicated.csv"

orders = pd.read_csv(file_path)

refunds = orders[orders["status"] == "REFUNDED"].copy()
originals = orders[orders["status"] != "REFUNDED"].copy()

refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

matched = refunds.merge(
    originals[["order_id", "gmv"]],
    left_on="original_order_id",
    right_on="order_id",
    how="inner",
    suffixes=("_refund", "_original")
)

matched["refund_amount"] = matched["gmv_refund"].abs()
matched["original_amount"] = matched["gmv_original"]

matched["refund_percentage"] = (
    matched["refund_amount"] / matched["original_amount"]
) * 100

full = matched["refund_percentage"].between(99.99, 100.01)
less = matched["refund_percentage"] < 99.99
greater = matched["refund_percentage"] > 100.01

print("\n========== REFUND AMOUNT CATEGORIES ==========")
print("Full refunds:", full.sum())
print("Refunds below original GMV:", less.sum())
print("Refunds above original GMV:", greater.sum())

print("\n========== REFUND PERCENTAGE SUMMARY ==========")
print(matched["refund_percentage"].describe())

print("\n========== TOTAL AMOUNTS ==========")
print("Original GMV:", round(matched["original_amount"].sum(), 2))
print("Refunded GMV:", round(matched["refund_amount"].sum(), 2))

print("\n========== REFUND EXAMPLES ==========")
print(
    matched[
        ["original_order_id", "original_amount",
         "refund_amount", "refund_percentage"]
    ].head(10).to_string(index=False)
)

print("\nRefund amount analysis completed!")
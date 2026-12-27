import pandas as pd

file_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data\orders.csv"

orders = pd.read_csv(file_path)

duplicates = orders[
    orders.duplicated(subset=["order_id"], keep=False)
].copy()

columns_to_check = [
    col for col in orders.columns if col != "order_id"
]

conflict_summary = duplicates.groupby("order_id")[columns_to_check].nunique()

print("\n========== CONFLICTS BY COLUMN ==========")

for col in columns_to_check:
    count = (conflict_summary[col] > 1).sum()
    print(f"{col}: {count} order IDs have different values")

timestamp_conflicts = conflict_summary[
    conflict_summary["created_at"] > 1
].index

print("\n========== TIMESTAMP CONFLICT EXAMPLES ==========")

print(
    duplicates[
        duplicates["order_id"].isin(timestamp_conflicts[:5])
    ].sort_values("order_id").to_string(index=False)
)

print("\nInvestigation completed!")
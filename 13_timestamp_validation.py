import pandas as pd

file_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data\orders_deduplicated.csv"

orders = pd.read_csv(file_path)

print("\n========== TIMESTAMP DATASET VALIDATION ==========")

print("\nTotal records:", len(orders))

print("\nSource system distribution:")
print(orders["source_system"].value_counts(dropna=False))

orders["has_utc_marker"] = (
    orders["created_at"].astype(str).str.endswith("Z")
)

print("\n========== UTC MARKER CHECK ==========")
print(orders["has_utc_marker"].value_counts())

print("\n========== SOURCE VS TIMESTAMP FORMAT ==========")
print(
    pd.crosstab(
        orders["source_system"],
        orders["has_utc_marker"]
    )
)

print("\n========== CLEANED TIMESTAMP CHECK ==========")

print(
    "Missing timestamp_utc:",
    orders["timestamp_utc"].isna().sum()
)

print(
    "Missing created_at_ist:",
    orders["created_at_ist"].isna().sum()
)

print("\nSample timestamp comparison:")

print(
    orders[
        [
            "source_system",
            "created_at",
            "timestamp_utc",
            "created_at_ist"
        ]
    ].head(10).to_string(index=False)
)

print("\nTimestamp validation completed!")
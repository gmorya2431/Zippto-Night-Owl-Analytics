import pandas as pd

file_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data\orders.csv"

orders = pd.read_csv(file_path)

# Convert app timestamps from IST to UTC
app_mask = orders["source_system"] == "app"

app_times = (
    pd.to_datetime(
        orders.loc[app_mask, "created_at"],
        format="mixed"
    )
    .dt.tz_localize("Asia/Kolkata")
    .dt.tz_convert("UTC")
)

# Legacy POS timestamps are already in UTC
legacy_mask = orders["source_system"] == "legacy_pos"

legacy_times = pd.to_datetime(
    orders.loc[legacy_mask, "created_at"],
    utc=True,
    format="mixed"
)

# Create one timezone-consistent UTC column
orders["timestamp_utc"] = pd.Series(
    pd.NaT,
    index=orders.index,
    dtype="datetime64[ns, UTC]"
)

orders.loc[app_mask, "timestamp_utc"] = app_times
orders.loc[legacy_mask, "timestamp_utc"] = legacy_times

# Find duplicate order IDs
duplicates = orders[
    orders.duplicated(subset=["order_id"], keep=False)
].copy()

# Validate timestamp consistency
timestamp_check = duplicates.groupby("order_id").agg(
    timestamp_versions=("timestamp_utc", "nunique"),
    source_versions=("source_system", "nunique")
)

print("\n========== TIMESTAMP VALIDATION ==========")

print("Duplicate order IDs:", len(timestamp_check))

print(
    "Matching timestamps:",
    (timestamp_check["timestamp_versions"] == 1).sum()
)

print(
    "Different timestamps:",
    (timestamp_check["timestamp_versions"] > 1).sum()
)

print("\n========== SOURCE SYSTEM VALIDATION ==========")
print(timestamp_check["source_versions"].value_counts())

# Display mismatches
mismatches = timestamp_check[
    timestamp_check["timestamp_versions"] > 1
].index

print("\n========== MISMATCH EXAMPLES ==========")

print(
    duplicates[
        duplicates["order_id"].isin(mismatches[:10])
    ][["order_id", "source_system", "created_at", "timestamp_utc"]]
    .sort_values("order_id")
    .to_string(index=False)
)

print("\nValidation completed!")
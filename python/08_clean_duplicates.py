import pandas as pd

file_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data\orders.csv"

orders = pd.read_csv(file_path)

print("Raw records:", len(orders))

city_map = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

orders["city"] = (
    orders["city"].str.strip().str.lower().map(city_map)
)

app_mask = orders["source_system"] == "app"
legacy_mask = orders["source_system"] == "legacy_pos"

app_times = (
    pd.to_datetime(orders.loc[app_mask, "created_at"], format="mixed")
    .dt.tz_localize("Asia/Kolkata")
    .dt.tz_convert("UTC")
)

legacy_times = pd.to_datetime(
    orders.loc[legacy_mask, "created_at"],
    utc=True,
    format="mixed"
)

orders["timestamp_utc"] = pd.Series(
    index=orders.index,
    dtype="object"
)

orders.loc[app_mask, "timestamp_utc"] = app_times.astype(str)
orders.loc[legacy_mask, "timestamp_utc"] = legacy_times.astype(str)

orders["source_priority"] = orders["source_system"].map({
    "app": 0,
    "legacy_pos": 1
}).fillna(2)

orders = orders.sort_values(
    ["order_id", "source_priority"],
    kind="stable"
)

cleaned = orders.drop_duplicates(
    subset=["order_id"],
    keep="first"
).copy()

cleaned["created_at_ist"] = (
    pd.to_datetime(cleaned["timestamp_utc"], utc=True)
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

cleaned = cleaned.drop(columns=["source_priority"])

output_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data\orders_deduplicated.csv"

cleaned.to_csv(output_path, index=False)

print("\n========== DEDUPLICATION REPORT ==========")
print("Raw records:", len(pd.read_csv(file_path)))
print("Cleaned records:", len(cleaned))
print("Rows removed:", len(orders) - len(cleaned))
print("Remaining duplicate IDs:", cleaned["order_id"].duplicated().sum())
print("Unmapped cities:", cleaned["city"].isna().sum())

print("\nCity distribution:")
print(cleaned["city"].value_counts())

print("\nSaved:", output_path)
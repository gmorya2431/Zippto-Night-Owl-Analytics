import pandas as pd

file_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data\orders.csv"

orders = pd.read_csv(file_path)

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

orders["city_clean"] = (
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
    pd.NaT,
    index=orders.index,
    dtype="datetime64[ns, UTC]"
)

orders.loc[app_mask, "timestamp_utc"] = app_times
orders.loc[legacy_mask, "timestamp_utc"] = legacy_times

duplicates = orders[
    orders.duplicated("order_id", keep=False)
].copy()

fields = [
    "customer_id",
    "store_id",
    "rider_id",
    "city_clean",
    "timestamp_utc",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promo_code",
    "promised_minutes",
    "delivered_minutes",
    "is_test"
]

comparison = duplicates.groupby("order_id")[fields].nunique()

print("\n========== FINAL DUPLICATE CHECK ==========")

for col in fields:
    print(
        f"{col}:",
        (comparison[col] > 1).sum(),
        "conflicting order IDs"
    )

conflict_ids = comparison[
    (comparison > 1).any(axis=1)
].index

print("\nTOTAL ORDER IDs WITH BUSINESS CONFLICTS:")
print(len(conflict_ids))

print("\nCHECK COMPLETED!")
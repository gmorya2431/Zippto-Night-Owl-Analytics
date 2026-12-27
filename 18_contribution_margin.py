import pandas as pd
import os
import json

base = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data"

orders = pd.read_csv(os.path.join(base, "orders_analysis_ready.csv"))
stores = pd.read_csv(os.path.join(base, "stores.csv"))
rider_cost = pd.read_csv(os.path.join(base, "cost_rider_by_hour.csv"))

with open(os.path.join(base, "cost_sheet.json"), "r") as f:
    costs = json.load(f)

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])

for col in ["gmv", "discount", "delivery_fee"]:
    orders[col] = pd.to_numeric(orders[col], errors="coerce")

orders["order_date"] = orders["created_at_ist"].dt.normalize()
orders["hour"] = orders["created_at_ist"].dt.hour

launch_date = pd.Timestamp("2026-09-28")
end_date = orders["order_date"].max()

orders = orders[orders["order_date"] >= launch_date].copy()

orders["hour_band"] = orders["hour"].apply(
    lambda h: "Night" if 0 <= h <= 3 else "Day"
)

orders = orders.merge(
    stores,
    on="store_id",
    how="left",
    suffixes=("", "_store")
)

print("\n========== STORE VALIDATION ==========")
print("Orders without matching store:", orders["night_enabled"].isna().sum())

night_orders = orders[orders["hour_band"] == "Night"]

print(
    "Night orders in non-night-enabled stores:",
    (~night_orders["night_enabled"].fillna(False)).sum()
)

orders = orders.merge(
    rider_cost,
    on="hour",
    how="left"
)

print("Orders without rider cost:", orders["rider_cost_per_order"].isna().sum())

gross_margin = costs["gross_margin_on_goods"]
packaging_cost = costs["packaging_cost_per_order"]
night_store_cost = costs["night_store_cost_per_store_per_night_inr"]

orders["net_revenue"] = (
    gross_margin * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

orders["rider_cost"] = orders["rider_cost_per_order"]
orders["packaging_cost"] = packaging_cost

orders["allocated_store_cost"] = 0.0

night_mask = (
    (orders["hour_band"] == "Night") &
    (orders["night_enabled"] == True)
)

night_store_orders = orders[night_mask].copy()

night_store_orders["orders_in_store_night"] = (
    night_store_orders.groupby(["store_id", "order_date"])["order_id"]
    .transform("count")
)

night_store_orders["allocated_store_cost"] = (
    night_store_cost /
    night_store_orders["orders_in_store_night"]
)

orders.loc[
    night_store_orders.index, "allocated_store_cost"
] = night_store_orders["allocated_store_cost"]

orders["contribution_before_empty_nights"] = (
    orders["net_revenue"]
    - orders["rider_cost"]
    - orders["packaging_cost"]
    - orders["allocated_store_cost"]
)

night_stores = stores[stores["night_enabled"] == True].copy()

night_dates = pd.date_range(
    start=launch_date,
    end=end_date,
    freq="D"
)

store_nights = pd.MultiIndex.from_product(
    [night_stores["store_id"], night_dates],
    names=["store_id", "order_date"]
).to_frame(index=False)

night_counts = (
    night_orders.groupby(["store_id", "order_date"])
    .size()
    .reset_index(name="order_count")
)

store_nights = store_nights.merge(
    night_counts,
    on=["store_id", "order_date"],
    how="left"
)

store_nights["order_count"] = (
    store_nights["order_count"].fillna(0).astype(int)
)

store_nights["store_cost"] = night_store_cost

empty_nights = store_nights[
    store_nights["order_count"] == 0
]

empty_store_cost = empty_nights["store_cost"].sum()

orders["final_contribution"] = (
    orders["contribution_before_empty_nights"]
)

print("\n========== STORE-NIGHT COST VALIDATION ==========")
print("Launch date:", launch_date.date())
print("Last analysis date:", end_date.date())
print("Number of nights:", len(night_dates))
print("Night-enabled stores:", len(night_stores))
print("Total store-nights:", len(store_nights))
print("Store-nights with zero orders:", len(empty_nights))
print("Zero-order store-night costs:", round(empty_store_cost, 2))
print("Total scheduled night store cost:",
      round(store_nights["store_cost"].sum(), 2))

print("\n========== CONTRIBUTION BY CITY AND HOUR BAND ==========")

summary = (
    orders.groupby(["city", "hour_band"])
    .agg(
        orders=("order_id", "count"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        allocated_store_cost=("allocated_store_cost", "sum"),
        contribution=("contribution_before_empty_nights", "sum")
    )
)

for city in summary.index.get_level_values("city").unique():
    summary.loc[(city, "Night"), "contribution"] -= (
        empty_nights.merge(
            night_stores[["store_id", "city"]],
            on="store_id"
        ).query("city == @city")["store_cost"].sum()
    )

summary["contribution_per_order"] = (
    summary["contribution"] / summary["orders"]
)

print(summary.round(2).to_string())

print("\n========== OVERALL NIGHT VS DAY ==========")

overall = (
    orders.groupby("hour_band")
    .agg(
        orders=("order_id", "count"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        allocated_store_cost=("allocated_store_cost", "sum"),
        contribution=("contribution_before_empty_nights", "sum")
    )
)

overall.loc["Night", "contribution"] -= empty_store_cost

overall["contribution_per_order"] = (
    overall["contribution"] / overall["orders"]
)

print(overall.round(2).to_string())

print("\nContribution margin analysis completed!")

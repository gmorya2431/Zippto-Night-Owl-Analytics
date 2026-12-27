import pandas as pd
import os

base_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data"

orders = pd.read_csv(
    os.path.join(base_path, "orders_analysis_ready.csv")
)

refunds = pd.read_csv(
    os.path.join(base_path, "refunds_analysis_ready.csv")
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

refunds["created_at_ist_original"] = pd.to_datetime(
    refunds["created_at_ist_original"]
)

launch_date = pd.Timestamp("2026-09-28")

launch_orders = orders[
    orders["created_at_ist"] >= launch_date
].copy()

launch_orders["hour"] = launch_orders["created_at_ist"].dt.hour

launch_orders["hour_band"] = launch_orders["hour"].apply(
    lambda hour: "Night" if 0 <= hour <= 3 else "Day"
)

print("\n========== QUESTION 1 ==========")
print("Cleaned delivered orders across all 16 weeks:", len(orders))

print("\n========== QUESTION 2 ==========")

gross_gmv = (
    launch_orders.groupby("city")["gmv"]
    .sum()
    .rename("gross_gmv")
)

launch_refunds = refunds[
    (refunds["_merge"] == "both") &
    (refunds["created_at_ist_original"] >= launch_date)
].copy()

refund_gmv = (
    launch_refunds.groupby("city_original")["gmv_refund"]
    .sum()
    .rename("refund_gmv")
)

net_gmv = pd.concat(
    [gross_gmv, refund_gmv], axis=1
).fillna(0)

net_gmv["net_gmv"] = (
    net_gmv["gross_gmv"] + net_gmv["refund_gmv"]
)

net_gmv = net_gmv.sort_values(
    "net_gmv", ascending=False
)

print("Net GMV by city (highest to lowest):")
print(net_gmv.round(2).to_string())

print("\n========== QUESTION 3 ==========")

night_orders = launch_orders[
    launch_orders["hour_band"] == "Night"
]

night_share = (
    len(night_orders) / len(launch_orders) * 100
)

print("Total orders since launch:", len(launch_orders))
print("Night orders:", len(night_orders))
print("Night order share (%):", round(night_share, 2))

print("\n========== QUESTION 4 ==========")

aov = (
    launch_orders.groupby("hour_band")
    .agg(
        total_orders=("order_id", "count"),
        total_gmv=("gmv", "sum")
    )
)

aov["aov"] = aov["total_gmv"] / aov["total_orders"]

print("Night vs Day AOV:")
print(aov.round(2).to_string())

print("\n========== QUESTION 5 ==========")

launch_orders["delivered_minutes"] = pd.to_numeric(
    launch_orders["delivered_minutes"],
    errors="coerce"
)

launch_orders["promised_minutes"] = pd.to_numeric(
    launch_orders["promised_minutes"],
    errors="coerce"
)

valid_delivery = launch_orders.dropna(
    subset=["delivered_minutes", "promised_minutes"]
).copy()

valid_delivery["on_time"] = (
    valid_delivery["delivered_minutes"] <=
    valid_delivery["promised_minutes"]
)

on_time = (
    valid_delivery.groupby("hour_band")
    .agg(
        valid_orders=("order_id", "count"),
        on_time_orders=("on_time", "sum")
    )
)

on_time["on_time_percentage"] = (
    on_time["on_time_orders"] /
    on_time["valid_orders"] * 100
)

print("Missing delivery-time comparisons:",
      len(launch_orders) - len(valid_delivery))

print("On-time delivery results:")
print(on_time.round(2).to_string())

print("\n========== ANALYSIS COVERAGE ==========")
print("All delivered orders:", len(orders))
print("Orders since launch:", len(launch_orders))
print("Night orders since launch:", len(night_orders))
print("Day orders since launch:",
      (launch_orders["hour_band"] == "Day").sum())

print("\nQuestions 1-5 analysis completed!")

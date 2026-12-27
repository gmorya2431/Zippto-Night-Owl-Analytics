import pandas as pd

orders = pd.read_csv("data/orders_analysis_ready.csv")
refunds = pd.read_csv("data/refunds_analysis_ready.csv")

LAUNCH_DATE = pd.Timestamp("2026-09-28")

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
refunds["created_at_ist_original"] = pd.to_datetime(
    refunds["created_at_ist_original"]
)

orders = orders[
    orders["created_at_ist"] >= LAUNCH_DATE
].copy()

orders["hour"] = orders["created_at_ist"].dt.hour
orders["hour_band"] = orders["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

print("\n========== QUESTION 8 ==========")

night_orders = orders[
    orders["hour_band"] == "Night"
].copy()

night_orders_per_customer = (
    night_orders.groupby("customer_id")
    .size()
)

customers_with_night_orders = len(night_orders_per_customer)

repeat_night_customers = (
    night_orders_per_customer >= 2
).sum()

night_repeat_rate = (
    repeat_night_customers / customers_with_night_orders * 100
)

print("Customers with at least one night order:",
      customers_with_night_orders)

print("Customers with 2 or more night orders:",
      repeat_night_customers)

print("Night repeat rate (%):",
      round(night_repeat_rate, 2))

print("\n========== QUESTION 9 ==========")

refunds = refunds[
    refunds["created_at_ist_original"] >= LAUNCH_DATE
].copy()

refunds["hour"] = (
    refunds["created_at_ist_original"].dt.hour
)

refunds["hour_band"] = refunds["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

gmv_by_band = (
    orders.groupby("hour_band")["gmv"]
    .sum()
    .rename("gross_gmv")
)

refunds["refund_amount"] = refunds["gmv_refund"].abs()

refund_by_band = (
    refunds.groupby("hour_band")["refund_amount"]
    .sum()
    .rename("refunded_gmv")
)

refund_summary = pd.concat(
    [gmv_by_band, refund_by_band],
    axis=1
).fillna(0)

refund_summary["refund_rate_percentage"] = (
    refund_summary["refunded_gmv"]
    / refund_summary["gross_gmv"] * 100
)

print("\nNight vs Day refund rate:")
print(refund_summary.round(2))

print("\nQuestions 8 and 9 analysis completed!")

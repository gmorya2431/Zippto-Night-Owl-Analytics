
import pandas as pd
import numpy as np
from scipy import stats

orders = pd.read_csv("data/orders_analysis_ready.csv")
experiment = pd.read_csv("data/experiment_assignment.csv")
stores = pd.read_csv("data/stores.csv")
rider_costs = pd.read_csv("data/cost_rider_by_hour.csv")

import json

with open("data/cost_sheet.json", "r") as f:
    cost_sheet = json.load(f)

LAUNCH_DATE = pd.Timestamp("2026-09-28")

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
experiment["assigned_at"] = pd.to_datetime(experiment["assigned_at"])

orders = orders[
    orders["created_at_ist"] >= LAUNCH_DATE
].copy()

orders["hour"] = orders["created_at_ist"].dt.hour

night = orders[orders["hour"].between(0, 3)].copy()

night = night.merge(
    experiment[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner"
)

night = night[
    night["created_at_ist"] >= night["assigned_at"]
].copy()

night = night.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

night = night.merge(
    rider_costs,
    on="hour",
    how="left"
)

night["order_date"] = night["created_at_ist"].dt.date

counts = (
    night.groupby(["store_id", "order_date"])
    .size()
    .rename("store_night_orders")
    .reset_index()
)

night = night.merge(
    counts,
    on=["store_id", "order_date"],
    how="left"
)

night["net_revenue"] = (
    cost_sheet["gross_margin_on_goods"]
    * (night["gmv"] - night["discount"])
    + night["delivery_fee"]
)

night["contribution"] = (
    night["net_revenue"]
    - night["rider_cost_per_order"]
    - cost_sheet["packaging_cost_per_order"]
    - cost_sheet["night_store_cost_per_store_per_night_inr"]
      / night["store_night_orders"]
)

customer_margin = (
    night.groupby("customer_id")["contribution"]
    .sum()
    .rename("customer_contribution")
)

analysis = experiment[
    ["customer_id", "experiment_group"]
].merge(
    customer_margin,
    left_on="customer_id",
    right_index=True,
    how="left"
)

analysis["customer_contribution"] = (
    analysis["customer_contribution"].fillna(0)
)

free = analysis.loc[
    analysis["experiment_group"] == "free_delivery",
    "customer_contribution"
].to_numpy()

control = analysis.loc[
    analysis["experiment_group"] == "control",
    "customer_contribution"
].to_numpy()

result = stats.ttest_ind(
    free,
    control,
    equal_var=False
)

difference = free.mean() - control.mean()

n1, n2 = len(free), len(control)
v1, v2 = np.var(free, ddof=1), np.var(control, ddof=1)

se = np.sqrt(v1 / n1 + v2 / n2)

df = (
    (v1 / n1 + v2 / n2) ** 2
    / (
        (v1 / n1) ** 2 / (n1 - 1)
        + (v2 / n2) ** 2 / (n2 - 1)
    )
)

critical_t = stats.t.ppf(0.975, df)

ci_low = difference - critical_t * se
ci_high = difference + critical_t * se

print("\n========== CUSTOMER-LEVEL MARGIN TEST ==========")
print("Free delivery assigned users:", n1)
print("Control assigned users:", n2)

print("Free delivery contribution/user:", round(free.mean(), 2))
print("Control contribution/user:", round(control.mean(), 2))

print("Difference (free - control):", round(difference, 2))
print("95% CI:", round(ci_low, 2), "to", round(ci_high, 2))

print("Welch t-statistic:", round(result.statistic, 4))
print("P-value:", result.pvalue)

print("\nMargin significance analysis completed!")

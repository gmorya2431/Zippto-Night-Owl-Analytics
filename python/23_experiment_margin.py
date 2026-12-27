
import pandas as pd
import json

orders = pd.read_csv("data/orders_analysis_ready.csv")
experiment = pd.read_csv("data/experiment_assignment.csv")
stores = pd.read_csv("data/stores.csv")
rider_costs = pd.read_csv("data/cost_rider_by_hour.csv")

with open("data/cost_sheet.json", "r") as f:
    cost_sheet = json.load(f)

LAUNCH_DATE = pd.Timestamp("2026-09-28")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)
experiment["assigned_at"] = pd.to_datetime(
    experiment["assigned_at"]
)

orders = orders[
    orders["created_at_ist"] >= LAUNCH_DATE
].copy()

orders["hour"] = orders["created_at_ist"].dt.hour

night_orders = orders[
    orders["hour"].between(0, 3)
].copy()

night_orders = night_orders.merge(
    experiment[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner"
)

night_orders = night_orders[
    night_orders["created_at_ist"] >= night_orders["assigned_at"]
].copy()

night_orders = night_orders.merge(
    stores[["store_id", "city", "night_enabled"]],
    on="store_id",
    how="left",
    suffixes=("", "_store")
)

night_orders = night_orders.merge(
    rider_costs,
    on="hour",
    how="left"
)

night_orders["order_date"] = (
    night_orders["created_at_ist"].dt.date
)

store_night_counts = (
    night_orders.groupby(["store_id", "order_date"])
    .size()
    .rename("store_night_orders")
    .reset_index()
)

night_orders = night_orders.merge(
    store_night_counts,
    on=["store_id", "order_date"],
    how="left"
)

gross_margin = cost_sheet["gross_margin_on_goods"]
packaging_cost = cost_sheet["packaging_cost_per_order"]
night_store_cost = cost_sheet[
    "night_store_cost_per_store_per_night_inr"
]

night_orders["net_revenue"] = (
    gross_margin *
    (night_orders["gmv"] - night_orders["discount"])
    + night_orders["delivery_fee"]
)

night_orders["packaging_cost"] = packaging_cost

night_orders["allocated_store_cost"] = (
    night_store_cost / night_orders["store_night_orders"]
)

night_orders["contribution"] = (
    night_orders["net_revenue"]
    - night_orders["rider_cost_per_order"]
    - night_orders["packaging_cost"]
    - night_orders["allocated_store_cost"]
)

margin_summary = (
    night_orders.groupby("experiment_group")
    .agg(
        night_orders=("order_id", "count"),
        customers_with_night_orders=("customer_id", "nunique"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost_per_order", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        allocated_store_cost=("allocated_store_cost", "sum"),
        total_contribution=("contribution", "sum")
    )
)

assigned_users = experiment.groupby(
    "experiment_group"
)["customer_id"].nunique()

margin_summary["assigned_users"] = assigned_users

margin_summary["contribution_per_order"] = (
    margin_summary["total_contribution"]
    / margin_summary["night_orders"]
)

margin_summary["contribution_per_assigned_user"] = (
    margin_summary["total_contribution"]
    / margin_summary["assigned_users"]
)

print("\n========== EXPERIMENT CONTRIBUTION MARGIN ==========")
print(margin_summary.round(2).to_string())

print("\n========== VALIDATION ==========")
print("Total eligible night orders:", len(night_orders))
print(
    "Total allocated night store cost:",
    round(night_orders["allocated_store_cost"].sum(), 2)
)

print("\nExperiment margin analysis completed!")

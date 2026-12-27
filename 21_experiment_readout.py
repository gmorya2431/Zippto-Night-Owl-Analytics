import pandas as pd

orders = pd.read_csv("data/orders_analysis_ready.csv")
experiment = pd.read_csv("data/experiment_assignment.csv")
customers = pd.read_csv("data/customers.csv")

LAUNCH_DATE = pd.Timestamp("2026-09-28")

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
experiment["assigned_at"] = pd.to_datetime(experiment["assigned_at"])
customers["signup_date"] = pd.to_datetime(customers["signup_date"])

orders = orders[
    orders["created_at_ist"] >= LAUNCH_DATE
].copy()

orders["hour"] = orders["created_at_ist"].dt.hour

night_orders = orders[
    orders["hour"].between(0, 3)
].copy()

print("\n========== RANDOMIZATION CHECK: CITY ==========")

experiment_customers = experiment.merge(
    customers[["customer_id", "city"]],
    on="customer_id",
    how="left"
)

city_distribution = pd.crosstab(
    experiment_customers["city"],
    experiment_customers["experiment_group"],
    normalize="columns"
) * 100

print("\nCity distribution within each experiment group (%):")
print(city_distribution.round(2))

print("\nAssigned users by group:")
print(
    experiment_customers.groupby("experiment_group")[
        "customer_id"
    ].nunique()
)

print("\n========== NIGHT CUSTOMER PERFORMANCE ==========")

night_orders_per_customer = (
    night_orders.groupby("customer_id")
    .agg(
        night_orders=("order_id", "count"),
        night_gmv=("gmv", "sum")
    )
)

experiment_analysis = experiment.merge(
    night_orders_per_customer,
    left_on="customer_id",
    right_index=True,
    how="left"
)

experiment_analysis["night_orders"] = (
    experiment_analysis["night_orders"].fillna(0)
)

experiment_analysis["night_gmv"] = (
    experiment_analysis["night_gmv"].fillna(0)
)

experiment_summary = (
    experiment_analysis.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "nunique"),
        customers_with_night_orders=(
            "night_orders",
            lambda x: (x > 0).sum()
        ),
        total_night_orders=("night_orders", "sum"),
        total_night_gmv=("night_gmv", "sum")
    )
)

experiment_summary["night_conversion_pct"] = (
    experiment_summary["customers_with_night_orders"]
    / experiment_summary["assigned_users"] * 100
)

experiment_summary["orders_per_assigned_user"] = (
    experiment_summary["total_night_orders"]
    / experiment_summary["assigned_users"]
)

experiment_summary["orders_per_converted_user"] = (
    experiment_summary["total_night_orders"]
    / experiment_summary["customers_with_night_orders"]
)

experiment_summary["night_aov"] = (
    experiment_summary["total_night_gmv"]
    / experiment_summary["total_night_orders"]
)

print("\nExperiment performance:")
print(experiment_summary.round(2))

print("\n========== WEEKLY NIGHT ORDER TREND ==========")

night_orders["week_start"] = (
    night_orders["created_at_ist"]
    .dt.to_period("W")
    .dt.start_time
)

weekly_orders = (
    night_orders.groupby(
        ["week_start", "customer_id"]
    )
    .size()
    .rename("night_orders")
    .reset_index()
)

weekly_orders = weekly_orders.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="left"
)

weekly_summary = (
    weekly_orders.groupby(
        ["week_start", "experiment_group"]
    )["night_orders"]
    .sum()
    .unstack(fill_value=0)
)

assigned_counts = experiment.groupby(
    "experiment_group"
)["customer_id"].nunique()

weekly_summary["free_delivery_per_user"] = (
    weekly_summary["free_delivery"]
    / assigned_counts["free_delivery"]
)

weekly_summary["control_per_user"] = (
    weekly_summary["control"]
    / assigned_counts["control"]
)

weekly_summary["lift_pct"] = (
    (
        weekly_summary["free_delivery_per_user"]
        - weekly_summary["control_per_user"]
    )
    / weekly_summary["control_per_user"]
    * 100
)

print(weekly_summary.round(4))

print("\nExperiment readout completed!")

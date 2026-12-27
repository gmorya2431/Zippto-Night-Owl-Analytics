import pandas as pd

raw_orders = pd.read_csv("data/orders.csv")
orders = pd.read_csv("data/orders_analysis_ready.csv")
experiment = pd.read_csv("data/experiment_assignment.csv")

LAUNCH_DATE = pd.Timestamp("2026-09-28")

print("\n========== QUESTION 10 ==========")

duplicate_rows = raw_orders.duplicated(
    subset=["order_id"]
).sum()

print("Raw order records:", len(raw_orders))
print("Duplicate order rows removed:", duplicate_rows)

print("\n========== QUESTION 11 ==========")

utc_rows = raw_orders["created_at"].astype(str).str.endswith("Z").sum()

print("Raw rows with UTC timestamps:", utc_rows)

print("\n========== QUESTION 12 ==========")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

orders = orders[
    orders["created_at_ist"] >= LAUNCH_DATE
].copy()

orders["hour"] = orders["created_at_ist"].dt.hour

night_orders = orders[
    (orders["hour"] >= 0) &
    (orders["hour"] < 4)
].copy()

night_orders_per_customer = (
    night_orders.groupby("customer_id")
    .size()
    .rename("night_orders")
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

experiment_summary = (
    experiment_analysis.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "nunique"),
        total_night_orders=("night_orders", "sum"),
        users_with_night_orders=(
            "night_orders",
            lambda x: (x > 0).sum()
        )
    )
)

experiment_summary["night_orders_per_user"] = (
    experiment_summary["total_night_orders"]
    / experiment_summary["assigned_users"]
)

print("\nExperiment night-order results:")
print(experiment_summary.round(4))

free_rate = experiment_summary.loc[
    "free_delivery", "night_orders_per_user"
]

control_rate = experiment_summary.loc[
    "control", "night_orders_per_user"
]

lift = (free_rate - control_rate) / control_rate * 100

print("\nFree delivery night orders per user:", round(free_rate, 4))
print("Control night orders per user:", round(control_rate, 4))
print("Percentage lift (%):", round(lift, 2))

print("\nQuestions 10-12 analysis completed!")

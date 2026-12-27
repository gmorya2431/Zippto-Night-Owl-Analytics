import pandas as pd
from scipy import stats

orders = pd.read_csv("data/orders_analysis_ready.csv")
experiment = pd.read_csv("data/experiment_assignment.csv")

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
experiment["assigned_at"] = pd.to_datetime(experiment["assigned_at"])

historical = orders.merge(
    experiment[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner"
)

historical = historical[
    (historical["created_at_ist"] >=
     historical["assigned_at"] - pd.Timedelta(days=28))
    &
    (historical["created_at_ist"] < historical["assigned_at"])
].copy()

historical_counts = (
    historical.groupby("customer_id")
    .size()
    .rename("pre_experiment_orders")
)

analysis = experiment[
    ["customer_id", "experiment_group"]
].merge(
    historical_counts,
    left_on="customer_id",
    right_index=True,
    how="left"
)

analysis["pre_experiment_orders"] = (
    analysis["pre_experiment_orders"].fillna(0)
)

free = analysis.loc[
    analysis["experiment_group"] == "free_delivery",
    "pre_experiment_orders"
]

control = analysis.loc[
    analysis["experiment_group"] == "control",
    "pre_experiment_orders"
]

print("\n========== PRE-EXPERIMENT BALANCE ==========")

print("Free delivery users:", len(free))
print("Control users:", len(control))

print("Free delivery average historical orders:",
      round(free.mean(), 4))

print("Control average historical orders:",
      round(control.mean(), 4))

print("Free delivery users with historical orders:",
      (free > 0).sum())

print("Control users with historical orders:",
      (control > 0).sum())

test = stats.ttest_ind(
    free,
    control,
    equal_var=False
)

print("\nWelch t-statistic:", round(test.statistic, 4))
print("P-value:", test.pvalue)

print("\nPre-experiment balance analysis completed!")

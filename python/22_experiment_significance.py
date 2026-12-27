import pandas as pd
import numpy as np
from scipy import stats

orders = pd.read_csv("data/orders_analysis_ready.csv")
experiment = pd.read_csv("data/experiment_assignment.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

experiment["assigned_at"] = pd.to_datetime(
    experiment["assigned_at"]
)

LAUNCH_DATE = pd.Timestamp("2026-09-28")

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

print("\n========== ASSIGNMENT TIMING VALIDATION ==========")

before_assignment = (
    night_orders["created_at_ist"]
    < night_orders["assigned_at"]
)

print("Night orders since launch:", len(night_orders))
print("Orders before assignment:", before_assignment.sum())
print("Orders on/after assignment:", (~before_assignment).sum())

eligible_orders = night_orders[
    ~before_assignment
].copy()

customer_orders = (
    eligible_orders.groupby("customer_id")
    .size()
    .rename("night_orders")
)

analysis = experiment[
    ["customer_id", "experiment_group"]
].merge(
    customer_orders,
    left_on="customer_id",
    right_index=True,
    how="left"
)

analysis["night_orders"] = (
    analysis["night_orders"].fillna(0)
)

free = analysis[
    analysis["experiment_group"] == "free_delivery"
]["night_orders"].to_numpy()

control = analysis[
    analysis["experiment_group"] == "control"
]["night_orders"].to_numpy()

n_free = len(free)
n_control = len(control)

print("\n========== NIGHT CONVERSION TEST ==========")

success_free = np.sum(free > 0)
success_control = np.sum(control > 0)

p_free = success_free / n_free
p_control = success_control / n_control

difference = p_free - p_control

pooled = (
    success_free + success_control
) / (n_free + n_control)

se_pooled = np.sqrt(
    pooled * (1 - pooled) *
    (1 / n_free + 1 / n_control)
)

z_stat = difference / se_pooled
p_value_conversion = 2 * (
    1 - stats.norm.cdf(abs(z_stat))
)

se_ci = np.sqrt(
    p_free * (1 - p_free) / n_free
    + p_control * (1 - p_control) / n_control
)

ci_low = difference - 1.96 * se_ci
ci_high = difference + 1.96 * se_ci

print("Free delivery conversion (%):", round(p_free * 100, 2))
print("Control conversion (%):", round(p_control * 100, 2))
print("Conversion difference (percentage points):",
      round(difference * 100, 2))
print("95% CI (percentage points):",
      round(ci_low * 100, 2), "to", round(ci_high * 100, 2))
print("Z statistic:", round(z_stat, 4))
print("P-value:", round(p_value_conversion, 6))

print("\n========== NIGHT ORDERS PER USER TEST ==========")

mean_free = np.mean(free)
mean_control = np.mean(control)

mean_difference = mean_free - mean_control

welch = stats.ttest_ind(
    free,
    control,
    equal_var=False
)

var_free = np.var(free, ddof=1)
var_control = np.var(control, ddof=1)

se = np.sqrt(
    var_free / n_free + var_control / n_control
)

df_num = (
    var_free / n_free + var_control / n_control
) ** 2

df_den = (
    (var_free / n_free) ** 2 / (n_free - 1)
    + (var_control / n_control) ** 2 / (n_control - 1)
)

degrees_freedom = df_num / df_den

critical_t = stats.t.ppf(
    0.975,
    degrees_freedom
)

ci_mean_low = mean_difference - critical_t * se
ci_mean_high = mean_difference + critical_t * se

lift = (
    (mean_free - mean_control) / mean_control * 100
    if mean_control != 0 else np.nan
)

print("Free delivery orders per user:", round(mean_free, 4))
print("Control orders per user:", round(mean_control, 4))
print("Absolute difference:", round(mean_difference, 4))
print("Relative lift (%):", round(lift, 2))
print("95% CI for absolute difference:",
      round(ci_mean_low, 4), "to", round(ci_mean_high, 4))
print("Welch t statistic:", round(welch.statistic, 4))
print("P-value:", round(welch.pvalue, 6))

print("\nExperiment significance analysis completed!")

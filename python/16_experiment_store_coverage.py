import pandas as pd
import os

base_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data"

orders = pd.read_csv(
    os.path.join(base_path, "orders_analysis_ready.csv")
)

customers = pd.read_csv(
    os.path.join(base_path, "customers.csv")
)

experiment = pd.read_csv(
    os.path.join(base_path, "experiment_assignment.csv")
)

stores = pd.read_csv(
    os.path.join(base_path, "stores.csv")
)

rider_cost = pd.read_csv(
    os.path.join(base_path, "cost_rider_by_hour.csv")
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

print("\n========== ORDER DATE RANGE ==========")
print("First order:", orders["created_at_ist"].min())
print("Last order:", orders["created_at_ist"].max())

print("\nOrders by city:")
print(orders["city"].value_counts())

print("\n========== EXPERIMENT GROUP DISTRIBUTION ==========")
print(experiment["experiment_group"].value_counts())

print("\nExperiment group percentages:")
print(
    experiment["experiment_group"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)

print("\nDuplicate customer assignments:")
print(experiment["customer_id"].duplicated().sum())

order_customers = set(orders["customer_id"].dropna())
assigned_customers = set(experiment["customer_id"].dropna())

print("\n========== EXPERIMENT CUSTOMER COVERAGE ==========")
print("Unique ordering customers:", len(order_customers))
print("Assigned experiment customers:", len(assigned_customers))
print("Ordering customers assigned:", len(order_customers & assigned_customers))
print("Ordering customers not assigned:", len(order_customers - assigned_customers))

print("\n========== NIGHT-ENABLED STORES BY CITY ==========")
print(
    stores.groupby("city")["night_enabled"]
    .agg(["count", "sum"])
)

print("\nNight-enabled store IDs:")
print(
    stores[stores["night_enabled"] == True]
    [["store_id", "city"]]
    .to_string(index=False)
)

print("\n========== RIDER COST BY ALL 24 HOURS ==========")
print(
    rider_cost.sort_values("hour")
    .to_string(index=False)
)

print("\nStep 19 inspection completed!")

import pandas as pd
import json
import os

base_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data"

print("\n========== COST SHEET JSON ==========")

cost_path = os.path.join(base_path, "cost_sheet.json")

with open(cost_path, "r", encoding="utf-8") as file:
    cost_data = json.load(file)

print(json.dumps(cost_data, indent=4))


files_to_inspect = [
    "cost_rider_by_hour.csv",
    "stores.csv",
    "experiment_assignment.csv",
    "customers.csv",
    "riders.csv"
]

for filename in files_to_inspect:

    print("\n" + "=" * 60)
    print(f"========== {filename.upper()} ==========")

    file_path = os.path.join(base_path, filename)

    df = pd.read_csv(file_path)

    print("\nShape (rows, columns):", df.shape)

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nFirst 5 rows:")
    print(df.head().to_string(index=False))

    print("\nMissing values:")
    print(df.isna().sum().to_string())

print("\nSupporting file inspection completed!")

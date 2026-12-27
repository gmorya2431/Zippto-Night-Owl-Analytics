import pandas as pd
import os
file_path = r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data\orders.csv"
orders= pd.read_csv(file_path)
print("\n--- FIRST FIVE ROWS--")
print(orders.head())

print("\n---DATASET SHAPE---")
print(orders.shape)

print("\n--- COLUMN NAMES ---")
print(orders.columns.tolist())

print("\n--- DATA TYPES ---")
print(orders.dtypes)

print("\n--- MISSING VALUES ---")
print(orders.isnull().sum())

print("\n--- DUPLICATE ROWS ---")
print(orders.duplicated().sum())

print("\n--- STATISTICAL SUMMARY ---")
print(orders.describe(include="all"))

print("\nDATA INSPECTION COMPLETED!")

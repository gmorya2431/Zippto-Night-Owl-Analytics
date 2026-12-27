import pandas as pd
file_path= r"C:\Users\garim\OneDrive\Desktop\Zippto_Night_Owl\data\orders.csv"

orders=pd.read_csv(file_path)

print("\nCOLUMN INFORMATION")
print(orders.info())

print("\nUNIQUE VALUES")
for column in orders.columns:
    print(column, ":", orders[column].nunique())

print("\nMISSING VALUE PERCENTAGE")
missing = orders.isnull().mean() * 100
print(missing.sort_values(ascending=False))

print("\nORDER STATUS")
print(orders["status"].value_counts())

print("\nCITY DISTRIBUTION")
print(orders["city"].value_counts())

print("\nTEST ORDERS")
print(orders["is_test"].value_counts())

print("\nCOLUMN ANALYSIS COMPLETED")
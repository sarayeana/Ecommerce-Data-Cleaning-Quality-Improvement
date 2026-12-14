
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "cleaned" / "ecommerce_text_standardized.csv"

df = pd.read_csv(INPUT_FILE, dtype=str, keep_default_na=False)

print("\n========== STANDARDIZATION VERIFICATION ==========")

print(f"Records: {len(df)}")
print(f"Columns: {len(df.columns)}")
print(f"Exact duplicate rows: {df.duplicated().sum()}")

print("\nRepeated Order IDs:")
print(df["Order_ID"].duplicated().sum())

print("\nRemaining inconsistent values:")

columns = [
    "Product",
    "Category",
    "City",
    "Sales_Channel",
    "Payment_Method",
    "Order_Status"
]

for column in columns:
    print(f"\n{column}:")
    print(df[column].value_counts().to_string())

print("\nUnresolved exceptions:")
print("Other??:", (df["Sales_Channel"] == "Other??").sum())
print("unknown-status:", (df["Order_Status"] == "unknown-status").sum())

print("\nVerification completed.")

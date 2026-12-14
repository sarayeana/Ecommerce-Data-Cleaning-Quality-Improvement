
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "cleaned" / "ecommerce_missing_values_cleaned.csv"
REPORT_DIR = ROOT / "reports"

df = pd.read_csv(INPUT_FILE, dtype=str, keep_default_na=False)

text_columns = [
    "Product",
    "Category",
    "City",
    "Sales_Channel",
    "Payment_Method",
    "Order_Status"
]

for column in text_columns:
    print(f"\n========== {column.upper()} ==========")

    counts = (
        df[column]
        .value_counts(dropna=False)
        .reset_index()
    )

    counts.columns = ["Original_Value", "Record_Count"]

    print(counts.to_string(index=False))

    counts.to_csv(
        REPORT_DIR / f"{column.lower()}_distinct_values.csv",
        index=False,
        encoding="utf-8-sig"
    )

print("\nDistinct-value review completed.")

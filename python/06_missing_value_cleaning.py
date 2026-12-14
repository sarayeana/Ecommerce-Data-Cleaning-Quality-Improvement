
from pathlib import Path
import pandas as pd

# Project paths
ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "cleaned" / "ecommerce_deduplicated.csv"
OUTPUT_FILE = ROOT / "data" / "cleaned" / "ecommerce_missing_values_cleaned.csv"
REPORT_DIR = ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(INPUT_FILE, dtype=str, keep_default_na=False)

# Define missing-value representations
null_tokens = {"null", "none", "n/a", "na", "nan", "nil"}

# Standardize missing values without inventing data
for column in df.columns:
    df[column] = df[column].apply(
        lambda value: ""
        if value.strip().lower() in null_tokens
        else value.strip() if value.strip() == ""
        else value
    )

# Create missing-value flags
missing_flags = []

for index, row in df.iterrows():
    for column in df.columns:
        value = str(row[column]).strip()

        if value == "" or value.lower() in null_tokens:
            missing_flags.append({
                "Dataset_Row": index + 2,
                "Order_ID": row["Order_ID"],
                "Column": column,
                "Issue": "Missing Value",
                "Action": "Left Blank - Requires Review"
            })

# Export cleaned dataset
df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# Export exception report
exceptions = pd.DataFrame(missing_flags)

exceptions.to_csv(
    REPORT_DIR / "missing_value_exceptions.csv",
    index=False,
    encoding="utf-8-sig"
)

# Summary
print("\n========== MISSING VALUE CLEANING ==========")
print(f"Records processed: {len(df)}")
print(f"Missing-value instances flagged: {len(exceptions)}")
print(f"Records retained: {len(df)}")
print("Missing values were not replaced with invented data.")

print("\nCleaned dataset saved:")
print(OUTPUT_FILE)

print("\nException report saved:")
print(REPORT_DIR / "missing_value_exceptions.csv")

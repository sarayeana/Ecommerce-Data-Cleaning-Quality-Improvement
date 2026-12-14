
from pathlib import Path
import pandas as pd
import re

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "cleaned" / "ecommerce_text_standardized.csv"
OUTPUT_FILE = ROOT / "data" / "cleaned" / "ecommerce_numeric_cleaned.csv"
REPORT_DIR = ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE, dtype=str, keep_default_na=False)

numeric_columns = [
    "Quantity",
    "Unit_Price_USD",
    "Discount_Rate",
    "Shipping_Cost_USD",
    "Order_Total_USD"
]

changes = []
exceptions = []

null_tokens = {"null", "none", "n/a", "na", "nan", "nil"}

def clean_numeric(value):
    original = value
    value = value.strip()

    if value.lower() in null_tokens or value == "":
        return "", "Missing"

    # Remove USD suffix and surrounding spaces
    value = re.sub(r"\s*USD\s*$", "", value, flags=re.IGNORECASE)
    value = value.replace(",", "").strip()

    try:
        number = float(value)

        if not number.is_integer():
            return str(number), "Valid"

        return str(int(number)), "Valid"

    except ValueError:
        return "", "Invalid"

for column in numeric_columns:

    for index in df.index:

        original = df.at[index, column]
        if column == "Quantity" and original.strip().lower() == "two":
            cleaned, status = "2", "Valid"
        else:
            cleaned, status = clean_numeric(original)

        if status == "Invalid":
            exceptions.append({
                "Dataset_Row": index + 2,
                "Order_ID": df.at[index, "Order_ID"],
                "Column": column,
                "Original_Value": original,
                "Issue": "Invalid numeric value",
                "Action": "Left blank in cleaned dataset; flagged for review"
            })
            df.at[index, column] = ""

        elif status == "Missing":
            if original != "":
                exceptions.append({
                    "Dataset_Row": index + 2,
                    "Order_ID": df.at[index, "Order_ID"],
                    "Column": column,
                    "Original_Value": original,
                    "Issue": "Missing numeric value",
                    "Action": "Left blank; flagged for review"
                })

            df.at[index, column] = ""

        else:
            if original != cleaned:
                changes.append({
                    "Dataset_Row": index + 2,
                    "Order_ID": df.at[index, "Order_ID"],
                    "Column": column,
                    "Original_Value": original,
                    "Cleaned_Value": cleaned,
                    "Action": "Numeric format standardized"
                })

            df.at[index, column] = cleaned

# Flag negative prices without changing their values
for index in df.index:
    value = df.at[index, "Unit_Price_USD"]

    if value != "" and float(value) < 0:
        exceptions.append({
            "Dataset_Row": index + 2,
            "Order_ID": df.at[index, "Order_ID"],
            "Column": "Unit_Price_USD",
            "Original_Value": value,
            "Issue": "Negative unit price",
            "Action": "Value retained; requires review"
        })

# Validate numeric business ranges
for index in df.index:

    checks = [
        ("Quantity", lambda x: x <= 0, "Quantity must be greater than zero"),
        ("Unit_Price_USD", lambda x: x < 0, "Negative unit price"),
        ("Discount_Rate", lambda x: x < 0 or x > 1, "Discount outside 0 to 1"),
        ("Shipping_Cost_USD", lambda x: x < 0, "Negative shipping cost"),
        ("Order_Total_USD", lambda x: x < 0, "Negative order total")
    ]

    for column, invalid_condition, issue in checks:
        value = df.at[index, column]

        if value != "" and invalid_condition(float(value)):
            if not (
                column == "Unit_Price_USD"
                and issue == "Negative unit price"
            ):
                exceptions.append({
                    "Dataset_Row": index + 2,
                    "Order_ID": df.at[index, "Order_ID"],
                    "Column": column,
                    "Original_Value": value,
                    "Issue": issue,
                    "Action": "Value retained; requires review"
                })

# Export cleaned dataset
df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

# Export numeric exceptions
pd.DataFrame(exceptions).to_csv(
    REPORT_DIR / "numeric_cleaning_exceptions.csv",
    index=False,
    encoding="utf-8-sig"
)

# Summary
print("\n========== NUMERIC CLEANING ==========")
print(f"Records processed: {len(df)}")
print(f"Numeric changes: {len(changes)}")
print(f"Exceptions flagged: {len(exceptions)}")
print(f"Exact duplicate rows: {df.duplicated().sum()}")

print("\nChanges by column:")
if changes:
    print(pd.DataFrame(changes).groupby("Column").size().to_string())

print("\nExceptions by column:")
if exceptions:
    print(pd.DataFrame(exceptions).groupby("Column").size().to_string())

print("\nCleaned dataset:", OUTPUT_FILE)
print("Exception report:", REPORT_DIR / "numeric_cleaning_exceptions.csv")
print("\nNumeric cleaning completed.")

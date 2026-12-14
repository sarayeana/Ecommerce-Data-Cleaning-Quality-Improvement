
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "cleaned" / "ecommerce_missing_values_cleaned.csv"
REPORT_DIR = ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE, dtype=str, keep_default_na=False)

text_columns = [
    "Customer_Name",
    "Product",
    "Category",
    "City",
    "Sales_Channel",
    "Payment_Method",
    "Order_Status"
]

issues = []

for column in text_columns:
    for index, value in df[column].items():

        if value.strip() == "":
            continue

        cleaned = value.strip()

        if value != cleaned:
            issues.append({
                "Dataset_Row": index + 2,
                "Order_ID": df.loc[index, "Order_ID"],
                "Column": column,
                "Original_Value": value,
                "Suggested_Value": cleaned,
                "Issue": "Leading or trailing whitespace"
            })

        if value != value.strip().title() and column in [
            "Category", "City", "Payment_Method", "Order_Status"
        ]:
            issues.append({
                "Dataset_Row": index + 2,
                "Order_ID": df.loc[index, "Order_ID"],
                "Column": column,
                "Original_Value": value,
                "Suggested_Value": value.strip().title(),
                "Issue": "Inconsistent capitalization"
            })

audit = pd.DataFrame(issues)

audit.to_csv(
    REPORT_DIR / "text_standardization_audit.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n========== TEXT STANDARDIZATION AUDIT ==========")
print(f"Records analyzed: {len(df)}")
print(f"Text issues identified: {len(audit)}")

if not audit.empty:
    print("\nIssues by column:")
    print(audit.groupby("Column").size().to_string())

    print("\nSample issues:")
    print(audit.head(30).to_string(index=False))

print("\nAudit saved: reports/text_standardization_audit.csv")

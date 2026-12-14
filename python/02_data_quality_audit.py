
from pathlib import Path
import pandas as pd

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_FILE = PROJECT_ROOT / "data" / "raw" / "Advanced_Messy_Client_Dataset.csv"
REPORT_DIR = PROJECT_ROOT / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load raw data without automatically interpreting missing-value tokens
df = pd.read_csv(RAW_FILE, dtype=str, keep_default_na=False)

# Possible NULL-like text values
null_tokens = {"null", "none", "n/a", "na", "nan", "nil"}

# 1. Detailed missing-value audit
audit_results = []

for column in df.columns:
    values = df[column]

    empty_count = (values == "").sum()

    whitespace_count = values.apply(
        lambda x: x != "" and x.strip() == ""
    ).sum()

    null_text_count = values.apply(
        lambda x: x.strip().lower() in null_tokens
    ).sum()

    audit_results.append({
        "Column": column,
        "Empty_Values": empty_count,
        "Whitespace_Only": whitespace_count,
        "NULL_Like_Text": null_text_count,
        "Total_Potential_Missing": (
            empty_count + whitespace_count + null_text_count
        )
    })

missing_audit = pd.DataFrame(audit_results)

missing_audit.to_csv(
    REPORT_DIR / "detailed_missing_value_audit.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n========== DETAILED MISSING-VALUE AUDIT ==========")
print(missing_audit.to_string(index=False))

# 2. Exact duplicate audit
exact_duplicates = df[df.duplicated(keep=False)]

print("\n========== EXACT DUPLICATES ==========")
print(f"Duplicate rows after first occurrence: {df.duplicated().sum()}")
print(f"Rows involved in duplicate groups: {len(exact_duplicates)}")

exact_duplicates.to_csv(
    REPORT_DIR / "exact_duplicate_records.csv",
    index=False,
    encoding="utf-8-sig"
)

# 3. Repeated Order_ID audit
order_id_counts = df["Order_ID"].value_counts()

repeated_ids = order_id_counts[order_id_counts > 1]

repeated_id_report = repeated_ids.reset_index()
repeated_id_report.columns = ["Order_ID", "Record_Count"]

repeated_records = df[
    df["Order_ID"].isin(repeated_ids.index)
].sort_values("Order_ID")

repeated_id_report.to_csv(
    REPORT_DIR / "repeated_order_ids.csv",
    index=False,
    encoding="utf-8-sig"
)

repeated_records.to_csv(
    REPORT_DIR / "repeated_order_records.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n========== REPEATED ORDER IDS ==========")
print(f"Number of repeated Order_ID values: {len(repeated_ids)}")
print(repeated_id_report.to_string(index=False))

# 4. Overall audit summary
summary = pd.DataFrame({
    "Metric": [
        "Total Records",
        "Total Columns",
        "Exact Duplicate Rows",
        "Repeated Order_ID Values",
        "Rows Involved in Repeated Order_ID Groups"
    ],
    "Value": [
        len(df),
        len(df.columns),
        df.duplicated().sum(),
        len(repeated_ids),
        len(repeated_records)
    ]
})

summary.to_csv(
    REPORT_DIR / "data_quality_audit_summary.csv",
    index=False
)

print("\n========== AUDIT COMPLETED ==========")
print(summary.to_string(index=False))
print(f"\nReports saved in: {REPORT_DIR}")

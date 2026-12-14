
from pathlib import Path
import pandas as pd

# Project paths
ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = ROOT / "data" / "raw" / "Advanced_Messy_Client_Dataset.csv"
FINAL_FILE = ROOT / "data" / "cleaned" / "ecommerce_date_cleaned.csv"
VALIDATION_FILE = ROOT / "reports" / "data_validation_report.csv"

REPORT_DIR = ROOT / "reports"
OUTPUT_FILE = REPORT_DIR / "final_quality_assessment.csv"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load datasets
raw = pd.read_csv(RAW_FILE, dtype=str, keep_default_na=False)
final = pd.read_csv(FINAL_FILE, dtype=str, keep_default_na=False)
validation = pd.read_csv(
    VALIDATION_FILE,
    dtype=str,
    keep_default_na=False
)

null_tokens = {"", "null", "none", "n/a", "na", "nan", "nil"}


def count_missing(data):
    total = 0

    for column in data.columns:
        total += data[column].apply(
            lambda value: str(value).strip().lower() in null_tokens
        ).sum()

    return int(total)


# Original and final dataset metrics
original_rows = len(raw)
final_rows = len(final)

original_columns = len(raw.columns)
final_columns = len(final.columns)

original_duplicates = int(raw.duplicated().sum())
final_duplicates = int(final.duplicated().sum())

original_missing = count_missing(raw)
final_missing = count_missing(final)

original_repeated_ids = int(
    raw["Order_ID"].duplicated(keep=False).sum()
)

final_repeated_ids = int(
    final["Order_ID"].duplicated(keep=False).sum()
)

# Cleaning results
records_removed = original_rows - final_rows
duplicate_reduction = original_duplicates - final_duplicates

# Validation results
validation_issues = len(validation)

if validation.empty:
    issue_types = 0
    affected_rows = 0
else:
    issue_types = validation["Issue"].nunique()
    affected_rows = validation["Dataset_Row"].nunique()

# Quality assessment summary
assessment = [
    {
        "Metric": "Original Records",
        "Original_Value": original_rows,
        "Final_Value": final_rows,
        "Result": "Compared"
    },
    {
        "Metric": "Number of Columns",
        "Original_Value": original_columns,
        "Final_Value": final_columns,
        "Result": "Compared"
    },
    {
        "Metric": "Exact Duplicate Rows",
        "Original_Value": original_duplicates,
        "Final_Value": final_duplicates,
        "Result": "Reduced"
    },
    {
        "Metric": "Missing Value Instances",
        "Original_Value": original_missing,
        "Final_Value": final_missing,
        "Result": "Compared"
    },
    {
        "Metric": "Repeated Order_ID Records",
        "Original_Value": original_repeated_ids,
        "Final_Value": final_repeated_ids,
        "Result": "Reviewed and retained where necessary"
    },
    {
        "Metric": "Records Removed",
        "Original_Value": "",
        "Final_Value": records_removed,
        "Result": "Exact and reviewed duplicate removal"
    },
    {
        "Metric": "Exact Duplicates Removed",
        "Original_Value": "",
        "Final_Value": duplicate_reduction,
        "Result": "Completed"
    },
    {
        "Metric": "Validation Issues",
        "Original_Value": "",
        "Final_Value": validation_issues,
        "Result": "Require review"
    },
    {
        "Metric": "Distinct Validation Issue Types",
        "Original_Value": "",
        "Final_Value": issue_types,
        "Result": "Identified"
    },
    {
        "Metric": "Records with Validation Issues",
        "Original_Value": "",
        "Final_Value": affected_rows,
        "Result": "Require review"
    }
]

report = pd.DataFrame(assessment)

report.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)


# Display final summary
print("\n========== FINAL QUALITY ASSESSMENT ==========")

print("\nDATASET COMPARISON")
print(f"Original records: {original_rows}")
print(f"Final records: {final_rows}")
print(f"Original columns: {original_columns}")
print(f"Final columns: {final_columns}")

print("\nDUPLICATE ASSESSMENT")
print(f"Original exact duplicates: {original_duplicates}")
print(f"Final exact duplicates: {final_duplicates}")
print(f"Exact duplicates removed: {duplicate_reduction}")
print(f"Original repeated Order_ID records: {original_repeated_ids}")
print(f"Final repeated Order_ID records: {final_repeated_ids}")

print("\nMISSING VALUE ASSESSMENT")
print(f"Original missing instances: {original_missing}")
print(f"Final missing instances: {final_missing}")

print("\nVALIDATION RESULTS")
print(f"Total validation issues: {validation_issues}")
print(f"Distinct issue types: {issue_types}")
print(f"Records with validation issues: {affected_rows}")

print("\nFinal assessment report:")
print(OUTPUT_FILE)

print("\nFinal quality assessment completed.")

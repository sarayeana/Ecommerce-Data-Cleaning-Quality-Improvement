
from pathlib import Path
import pandas as pd

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_FILE = PROJECT_ROOT / "data" / "raw" / "Advanced_Messy_Client_Dataset.csv"
REPORT_DIR = PROJECT_ROOT / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load original dataset
df = pd.read_csv(RAW_FILE)

# 1. Dataset overview
print("\n========== DATASET OVERVIEW ==========")
print(f"Rows: {df.shape[0]}")
print(f"Columns: {df.shape[1]}")
print("\nColumn names:")
print(df.columns.tolist())

# 2. Data types
print("\n========== DATA TYPES ==========")
print(df.dtypes)

# 3. Missing values
print("\n========== MISSING VALUES ==========")
missing = df.isna().sum()
missing_report = pd.DataFrame({
    "Missing_Count": missing,
    "Missing_Percentage": (missing / len(df) * 100).round(2)
})
print(missing_report)

# 4. Exact duplicate rows
duplicate_count = df.duplicated().sum()

print("\n========== DUPLICATE RECORDS ==========")
print(f"Exact duplicate rows: {duplicate_count}")

# 5. Summary statistics
print("\n========== SUMMARY STATISTICS ==========")
print(df.describe(include="all").transpose())

# 6. Export inspection reports
missing_report.to_csv(
    REPORT_DIR / "missing_values_initial.csv",
    index=True
)

df.describe(include="all").transpose().to_csv(
    REPORT_DIR / "dataset_summary.csv"
)

overview = pd.DataFrame({
    "Metric": [
        "Total Records",
        "Total Columns",
        "Exact Duplicate Rows"
    ],
    "Value": [
        df.shape[0],
        df.shape[1],
        duplicate_count
    ]
})

overview.to_csv(REPORT_DIR / "dataset_overview.csv", index=False)

print("\nInspection completed successfully.")
print(f"Reports saved in: {REPORT_DIR}")

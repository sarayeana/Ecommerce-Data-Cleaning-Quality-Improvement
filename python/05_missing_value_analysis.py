
from pathlib import Path
import pandas as pd

# Project paths
ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "cleaned" / "ecommerce_deduplicated.csv"
REPORT_DIR = ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load deduplicated dataset
df = pd.read_csv(INPUT_FILE, dtype=str, keep_default_na=False)

# Identify missing-value categories
null_tokens = {"null", "none", "n/a", "na", "nan", "nil"}

results = []

for column in df.columns:
    values = df[column]

    empty = (values == "").sum()

    whitespace = values.apply(
        lambda x: x != "" and x.strip() == ""
    ).sum()

    null_text = values.apply(
        lambda x: x.strip().lower() in null_tokens
    ).sum()

    total = empty + whitespace + null_text

    results.append({
        "Column": column,
        "Empty_Values": empty,
        "Whitespace_Only": whitespace,
        "NULL_Like_Text": null_text,
        "Total_Missing": total,
        "Missing_Percentage": round(total / len(df) * 100, 2)
    })

# Create report
report = pd.DataFrame(results)

report = report.sort_values(
    "Total_Missing",
    ascending=False
)

report.to_csv(
    REPORT_DIR / "missing_value_analysis.csv",
    index=False,
    encoding="utf-8-sig"
)

# Print report
print("\n========== MISSING VALUE ANALYSIS ==========")
print(f"Dataset records: {len(df)}")
print(report.to_string(index=False))

print("\n========== SUMMARY ==========")
print(f"Columns with missing values: {(report['Total_Missing'] > 0).sum()}")
print(f"Total missing-value instances: {report['Total_Missing'].sum()}")

print("\nMissing-value analysis completed.")

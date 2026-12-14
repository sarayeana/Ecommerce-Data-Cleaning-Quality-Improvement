
from pathlib import Path
import pandas as pd

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_FILE = PROJECT_ROOT / "data" / "raw" / "Advanced_Messy_Client_Dataset.csv"
REPORT_DIR = PROJECT_ROOT / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load original data
df = pd.read_csv(RAW_FILE, dtype=str, keep_default_na=False)

# Count exact duplicates
exact_duplicate_count = df.duplicated().sum()

# Remove exact duplicates temporarily for investigation only
df_unique = df.drop_duplicates().copy()

# Identify Order_IDs that still appear more than once
order_counts = df_unique["Order_ID"].value_counts()
repeated_ids = order_counts[order_counts > 1]

# Extract all records with these repeated IDs
repeated_records = df_unique[
    df_unique["Order_ID"].isin(repeated_ids.index)
].sort_values("Order_ID")

# Export investigation records
repeated_records.to_csv(
    REPORT_DIR / "non_exact_repeated_order_records.csv",
    index=False,
    encoding="utf-8-sig"
)

# Create a summary for each repeated Order_ID
summary_rows = []

for order_id, group in repeated_records.groupby("Order_ID"):
    differing_columns = [
        column for column in df_unique.columns
        if group[column].nunique() > 1
    ]

    summary_rows.append({
        "Order_ID": order_id,
        "Record_Count": len(group),
        "Differing_Columns": ", ".join(differing_columns),
        "Classification": "Requires Investigation"
    })

summary = pd.DataFrame(summary_rows)

summary.to_csv(
    REPORT_DIR / "non_exact_repeated_order_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

# Print results
print("\n========== DUPLICATE INVESTIGATION ==========")
print(f"Original records: {len(df)}")
print(f"Exact duplicate rows removed for analysis: {exact_duplicate_count}")
print(f"Records remaining for investigation: {len(df_unique)}")
print(f"Repeated Order_ID values remaining: {len(repeated_ids)}")
print(f"Records involved: {len(repeated_records)}")

print("\n========== REPEATED ORDER_ID SUMMARY ==========")
print(summary.to_string(index=False))

print("\nInvestigation reports generated successfully.")

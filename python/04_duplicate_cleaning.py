
from pathlib import Path
import pandas as pd

# Project paths
ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = ROOT / "data" / "raw" / "Advanced_Messy_Client_Dataset.csv"
CLEANED_DIR = ROOT / "data" / "cleaned"
REPORT_DIR = ROOT / "reports"

CLEANED_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load original dataset
df = pd.read_csv(RAW_FILE, dtype=str, keep_default_na=False)

original_count = len(df)

# Step 1: Remove exact duplicate rows
exact_duplicate_mask = df.duplicated(keep="first")

exact_duplicates_removed = df[exact_duplicate_mask].copy()
df_clean = df[~exact_duplicate_mask].copy()

# Step 2: Review selected repeated Order_ID cases
review_ids = ["ORD20068", "ORD20090", "ORD20197"]

# Calculate completeness score
def completeness_score(row):
    null_tokens = {"null", "none", "n/a", "na", "nan", "nil"}

    return sum(
        1 for value in row
        if str(value).strip().lower() not in null_tokens
    )

df_clean["_completeness_score"] = df_clean.apply(
    completeness_score, axis=1
)

# Select the most complete record for each reviewed ID
excluded_review_records = []

for order_id in review_ids:
    group = df_clean[df_clean["Order_ID"] == order_id]

    if len(group) > 1:
        keep_index = group["_completeness_score"].idxmax()

        exclude_group = group.drop(index=keep_index)
        excluded_review_records.append(exclude_group)

        df_clean = df_clean.drop(index=exclude_group.index)

# Step 3: Remove temporary scoring column
df_clean = df_clean.drop(columns=["_completeness_score"])

# Step 4: Export removed records
exact_duplicates_removed.to_csv(
    REPORT_DIR / "exact_duplicates_removed.csv",
    index=False,
    encoding="utf-8-sig"
)

if excluded_review_records:
    pd.concat(excluded_review_records).drop(
        columns=["_completeness_score"]
    ).to_csv(
        REPORT_DIR / "reviewed_duplicate_records_excluded.csv",
        index=False,
        encoding="utf-8-sig"
    )

# Step 5: Export cleaned dataset
df_clean.to_csv(
    CLEANED_DIR / "ecommerce_deduplicated.csv",
    index=False,
    encoding="utf-8-sig"
)

# Step 6: Create cleaning summary
summary = pd.DataFrame({
    "Metric": [
        "Original Records",
        "Exact Duplicate Rows Removed",
        "Additional Reviewed Records Excluded",
        "Final Records",
        "Conflicting Order_ID Groups Retained"
    ],
    "Value": [
        original_count,
        len(exact_duplicates_removed),
        sum(len(x) for x in excluded_review_records),
        len(df_clean),
        df_clean["Order_ID"].isin([
            "ORD20031", "ORD20032", "ORD20033",
            "ORD20034", "ORD20035", "ORD20036", "ORD20037"
        ]).sum()
    ]
})

summary.to_csv(
    REPORT_DIR / "duplicate_cleaning_summary.csv",
    index=False
)

print("\n========== DUPLICATE CLEANING SUMMARY ==========")
print(summary.to_string(index=False))

print("\nDuplicate cleaning completed successfully.")
print(f"Cleaned dataset: {CLEANED_DIR / 'ecommerce_deduplicated.csv'}")


from pathlib import Path
import pandas as pd
import re
from datetime import datetime

# Project paths
ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "cleaned" / "ecommerce_numeric_cleaned.csv"
OUTPUT_FILE = ROOT / "data" / "cleaned" / "ecommerce_date_cleaned.csv"
REPORT_DIR = ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(INPUT_FILE, dtype=str, keep_default_na=False)

changes = []
exceptions = []

null_tokens = {"null", "none", "n/a", "na", "nan", "nil"}


def parse_date(value):
    value = value.strip()

    # Missing values
    if value.lower() in null_tokens or value == "":
        return "", "Missing"

    # Already standardized ISO dates
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d")
        return parsed.strftime("%Y-%m-%d"), "Valid"
    except ValueError:
        pass

    # Month-name dates: May 25, 2025
    for fmt in ("%B %d, %Y", "%b %d, %Y"):
        try:
            parsed = datetime.strptime(value, fmt)
            return parsed.strftime("%Y-%m-%d"), "Valid"
        except ValueError:
            pass

    # Numeric dates: DD/MM/YYYY, MM/DD/YYYY, DD-MM-YYYY, MM-DD-YYYY
    match = re.fullmatch(
        r"(\d{1,2})[-/](\d{1,2})[-/](\d{4})",
        value
    )

    if match:
        first, second, year = map(int, match.groups())

        # Both first and second values could be months
        if first <= 12 and second <= 12:
            return "", "Ambiguous"

        # First value exceeds 12: DD/MM/YYYY
        if first > 12 and second <= 12:
            try:
                parsed = datetime(year, second, first)
                return parsed.strftime("%Y-%m-%d"), "Valid"
            except ValueError:
                return "", "Invalid"

        # Second value exceeds 12: MM/DD/YYYY
        if second > 12 and first <= 12:
            try:
                parsed = datetime(year, first, second)
                return parsed.strftime("%Y-%m-%d"), "Valid"
            except ValueError:
                return "", "Invalid"

        return "", "Invalid"

    # Unrecognized date formats
    return "", "Invalid"


# Process dates
for index in df.index:

    original = df.at[index, "Order_Date"]

    cleaned, status = parse_date(original)

    if status == "Valid":

        if original != cleaned:
            changes.append({
                "Dataset_Row": index + 2,
                "Order_ID": df.at[index, "Order_ID"],
                "Original_Value": original,
                "Cleaned_Value": cleaned,
                "Action": "Date standardized"
            })

        df.at[index, "Order_Date"] = cleaned

    elif status == "Missing":

        df.at[index, "Order_Date"] = ""

        if original != "":
            exceptions.append({
                "Dataset_Row": index + 2,
                "Order_ID": df.at[index, "Order_ID"],
                "Original_Value": original,
                "Issue": "Missing",
                "Action": "Left blank"
            })

    else:

        exceptions.append({
            "Dataset_Row": index + 2,
            "Order_ID": df.at[index, "Order_ID"],
            "Original_Value": original,
            "Issue": status,
            "Action": "Left blank - requires review"
        })

        df.at[index, "Order_Date"] = ""


# Export cleaned dataset
df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# Export standardization changes
pd.DataFrame(changes).to_csv(
    REPORT_DIR / "date_standardization_changes.csv",
    index=False,
    encoding="utf-8-sig"
)

# Export date exceptions
pd.DataFrame(exceptions).to_csv(
    REPORT_DIR / "date_cleaning_exceptions.csv",
    index=False,
    encoding="utf-8-sig"
)


# Display summary
print("\n========== DATE CLEANING ==========")

print(f"Records processed: {len(df)}")
print(f"Dates standardized: {len(changes)}")
print(f"Date exceptions: {len(exceptions)}")

if exceptions:
    print("\nExceptions by type:")
    print(
        pd.DataFrame(exceptions)["Issue"]
        .value_counts()
        .to_string()
    )

print("\nCleaned dataset:")
print(OUTPUT_FILE)

print("\nStandardization report:")
print(REPORT_DIR / "date_standardization_changes.csv")

print("\nException report:")
print(REPORT_DIR / "date_cleaning_exceptions.csv")

print("\nDate cleaning completed.")

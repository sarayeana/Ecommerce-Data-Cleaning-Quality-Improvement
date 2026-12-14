
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "cleaned" / "ecommerce_missing_values_cleaned.csv"
OUTPUT_FILE = ROOT / "data" / "cleaned" / "ecommerce_text_standardized.csv"
REPORT_DIR = ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE, dtype=str, keep_default_na=False)

# Explicit standardization mappings
standardization_rules = {
    "Product": {
        "water bottle": "Water Bottle",
        "travel mug": "Travel Mug",
        "usb-c cable": "USB-C Cable",
        "laptop stand": "Laptop Stand",
        "power bank": "Power Bank",
        "wireless mouse": "Wireless Mouse",
        "notebook a5": "Notebook A5",
        "desk organizer": "Desk Organizer",
        "ballpoint pen pack": "Ballpoint Pen Pack",
        "keyboard": "Keyboard",
        "led desk lamp": "LED Desk Lamp",
        "phone holder": "Phone Holder"
    },
    "Category": {
        "electronics": "Electronics",
        "lifestyle": "Lifestyle",
        "office": "Office",
        "stationery": "Stationery",
        "accessories": "Accessories"
    },
    "City": {
        "rangpur": "Rangpur",
        "khulna": "Khulna",
        "sylhet": "Sylhet",
        "chattogram": "Chattogram",
        "rajshahi": "Rajshahi",
        "dhaka": "Dhaka",
        "cumilla": "Cumilla",
        "barishal": "Barishal"
    },
    "Sales_Channel": {
        "marketplace": "Marketplace",
        "website": "Website",
        "web site": "Website",
        "mobile app": "Mobile App",
        "facebook": "Facebook"
    },
    "Payment_Method": {
        "card": "Card",
        "bank transfer": "Bank Transfer",
        "mobile banking": "Mobile Banking",
        "cash on delivery": "Cash on Delivery",
        "cod": "Cash on Delivery"
    },
    "Order_Status": {
        "shipped": "Shipped",
        "delivered": "Delivered",
        "processing": "Processing",
        "cancelled": "Cancelled",
        "cancel": "Cancelled",
        "returned": "Returned",
        "return": "Returned",
        "in transit": "In Transit"
    }
}

change_log = []
exceptions = []

# Standardize text fields
for column in df.columns:

    for index in df.index:
        original = df.at[index, column]

        if original.strip() == "":
            continue

        cleaned = original.strip()

        # Remove leading/trailing whitespace
        if original != cleaned:
            change_log.append({
                "Dataset_Row": index + 2,
                "Order_ID": df.at[index, "Order_ID"],
                "Column": column,
                "Original_Value": original,
                "Standardized_Value": cleaned,
                "Action": "Whitespace removed"
            })

        # Apply explicit mappings
        if column in standardization_rules:
            mapping = standardization_rules[column]
            key = cleaned.lower()

            if key in mapping:
                standardized = mapping[key]

                if cleaned != standardized:
                    change_log.append({
                        "Dataset_Row": index + 2,
                        "Order_ID": df.at[index, "Order_ID"],
                        "Column": column,
                        "Original_Value": original,
                        "Standardized_Value": standardized,
                        "Action": "Value standardized"
                    })

                cleaned = standardized

        # Flag unclear values instead of guessing
        if column == "Sales_Channel" and cleaned.lower() == "other??":
            exceptions.append({
                "Dataset_Row": index + 2,
                "Order_ID": df.at[index, "Order_ID"],
                "Column": column,
                "Original_Value": original,
                "Issue": "Unrecognized sales channel",
                "Action": "Flagged for review; value retained"
            })

        if column == "Order_Status" and cleaned.lower() == "unknown-status":
            exceptions.append({
                "Dataset_Row": index + 2,
                "Order_ID": df.at[index, "Order_ID"],
                "Column": column,
                "Original_Value": original,
                "Issue": "Unrecognized order status",
                "Action": "Flagged for review; value retained"
            })

        df.at[index, column] = cleaned

# Export standardized dataset
df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# Export change log
pd.DataFrame(change_log).to_csv(
    REPORT_DIR / "text_standardization_changes.csv",
    index=False,
    encoding="utf-8-sig"
)

# Export exceptions
pd.DataFrame(exceptions).to_csv(
    REPORT_DIR / "text_standardization_exceptions.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n========== TEXT STANDARDIZATION ==========")
print(f"Records processed: {len(df)}")
print(f"Text changes recorded: {len(change_log)}")
print(f"Exceptions flagged: {len(exceptions)}")

print("\nChanges by column:")
if change_log:
    print(
        pd.DataFrame(change_log)
        .groupby("Column")
        .size()
        .to_string()
    )

print("\nExceptions by column:")
if exceptions:
    print(
        pd.DataFrame(exceptions)
        .groupby("Column")
        .size()
        .to_string()
    )

print("\nStandardized dataset:")
print(OUTPUT_FILE)

print("\nChange log:")
print(REPORT_DIR / "text_standardization_changes.csv")

print("\nException report:")
print(REPORT_DIR / "text_standardization_exceptions.csv")

print("\nText standardization completed.")

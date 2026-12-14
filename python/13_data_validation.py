
from pathlib import Path
import pandas as pd
import re
from datetime import datetime

# Project paths
ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "cleaned" / "ecommerce_date_cleaned.csv"
REPORT_DIR = ROOT / "reports"
OUTPUT_FILE = REPORT_DIR / "data_validation_report.csv"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(INPUT_FILE, dtype=str, keep_default_na=False)

issues = []

null_tokens = {"", "null", "none", "n/a", "na", "nan", "nil"}


def is_missing(value):
    return str(value).strip().lower() in null_tokens


def add_issue(row_index, order_id, column, value, issue, action):
    issues.append({
        "Dataset_Row": row_index + 2,
        "Order_ID": order_id,
        "Column": column,
        "Original_Value": value,
        "Issue": issue,
        "Recommended_Action": action
    })


def to_number(value):
    try:
        return float(
            str(value).replace(",", "").replace("$", "").strip()
        )
    except (ValueError, TypeError):
        return None


# 1. Required field validation
required_columns = [
    "Order_ID",
    "Order_Date",
    "Customer_ID",
    "Product",
    "Category",
    "Quantity",
    "Unit_Price_USD",
    "Discount_Rate",
    "Order_Total_USD"
]

for index, row in df.iterrows():

    for column in required_columns:

        value = row[column]

        if is_missing(value):
            add_issue(
                index,
                row["Order_ID"],
                column,
                value,
                "Missing required value",
                "Review and obtain the correct value"
            )


# 2. Duplicate Order_ID validation
duplicate_ids = df[df["Order_ID"].duplicated(keep=False)]

for index, row in duplicate_ids.iterrows():

    add_issue(
        index,
        row["Order_ID"],
        "Order_ID",
        row["Order_ID"],
        "Repeated Order_ID",
        "Review transaction details; do not automatically delete"
    )


# 3. Email validation
email_pattern = (
    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
)

for index, row in df.iterrows():

    value = row["Email"].strip()

    if is_missing(value):
        continue

    if not re.fullmatch(email_pattern, value):
        add_issue(
            index,
            row["Order_ID"],
            "Email",
            value,
            "Invalid email format",
            "Request a corrected email address"
        )


# 4. Bangladesh phone validation
phone_pattern = r"^\+8801[3-9]\d{8}$"

for index, row in df.iterrows():

    value = row["Phone"].strip()

    if is_missing(value):
        continue

    if not re.fullmatch(phone_pattern, value):
        add_issue(
            index,
            row["Order_ID"],
            "Phone",
            value,
            "Invalid phone format",
            "Review and standardize phone number"
        )


# 5. Numeric validation
allowed_discounts = {0, 0.05, 0.10, 0.15, 0.20}

for index, row in df.iterrows():

    order_id = row["Order_ID"]

    quantity = to_number(row["Quantity"])
    unit_price = to_number(row["Unit_Price_USD"])
    discount = to_number(row["Discount_Rate"])
    shipping = to_number(row["Shipping_Cost_USD"])
    order_total = to_number(row["Order_Total_USD"])

    # Quantity validation
    if quantity is not None:

        if (
            quantity <= 0
            or quantity > 6
            or quantity != int(quantity)
        ):
            add_issue(
                index,
                order_id,
                "Quantity",
                row["Quantity"],
                "Invalid quantity",
                "Expected a whole number from 1 to 6"
            )

    # Unit price validation
    if unit_price is not None and unit_price < 0:

        add_issue(
            index,
            order_id,
            "Unit_Price_USD",
            row["Unit_Price_USD"],
            "Negative unit price",
            "Confirm the correct unit price"
        )

    # Discount validation
    if discount is not None:

        if not any(
            abs(discount - allowed) < 0.000001
            for allowed in allowed_discounts
        ):
            add_issue(
                index,
                order_id,
                "Discount_Rate",
                row["Discount_Rate"],
                "Invalid discount rate",
                "Allowed rates: 0%, 5%, 10%, 15%, 20%"
            )

    # Shipping cost validation
    if shipping is not None and shipping < 0:

        add_issue(
            index,
            order_id,
            "Shipping_Cost_USD",
            row["Shipping_Cost_USD"],
            "Negative shipping cost",
            "Confirm shipping cost"
        )

    # Order total validation
    if order_total is not None and order_total < 0:

        add_issue(
            index,
            order_id,
            "Order_Total_USD",
            row["Order_Total_USD"],
            "Negative order total",
            "Confirm order total"
        )

    # Order total calculation
    # Shipping cost is excluded from Order_Total_USD.
    if all(
        value is not None
        for value in [
            quantity,
            unit_price,
            discount,
            order_total
        ]
    ):

        expected_total = (
            quantity * unit_price * (1 - discount)
        )

        if abs(order_total - expected_total) > 0.01:

            add_issue(
                index,
                order_id,
                "Order_Total_USD",
                row["Order_Total_USD"],
                "Order total mismatch",
                f"Expected approximately {expected_total:.2f}; review source values"
            )


# 6. Date validation
for index, row in df.iterrows():

    value = row["Order_Date"].strip()

    if is_missing(value):

        add_issue(
            index,
            row["Order_ID"],
            "Order_Date",
            value,
            "Missing or unresolved date",
            "Review date exception report and confirm original date"
        )

    else:

        try:
            datetime.strptime(value, "%Y-%m-%d")

        except ValueError:

            add_issue(
                index,
                row["Order_ID"],
                "Order_Date",
                value,
                "Invalid or non-standardized date",
                "Use YYYY-MM-DD format with a valid calendar date"
            )


# 7. Unresolved category validation
unresolved_values = {
    "Sales_Channel": {"other??"},
    "Order_Status": {"unknown-status"}
}

for column, invalid_values in unresolved_values.items():

    for index, row in df.iterrows():

        value = row[column].strip().lower()

        if value in invalid_values:

            add_issue(
                index,
                row["Order_ID"],
                column,
                row[column],
                "Unresolved category value",
                "Confirm the correct category with the data owner"
            )


# 8. Create consolidated validation report
report = pd.DataFrame(issues)

if report.empty:

    report = pd.DataFrame(columns=[
        "Dataset_Row",
        "Order_ID",
        "Column",
        "Original_Value",
        "Issue",
        "Recommended_Action"
    ])

report.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)


# 9. Display validation summary
print("\n========== DATA VALIDATION ==========")

print(f"Records checked: {len(df)}")
print(f"Validation issues found: {len(report)}")

if not report.empty:

    print("\nIssues by type:")
    print(
        report["Issue"]
        .value_counts()
        .to_string()
    )

    print("\nIssues by column:")
    print(
        report["Column"]
        .value_counts()
        .to_string()
    )

print("\nValidation report:")
print(OUTPUT_FILE)

print("\nData validation completed.")

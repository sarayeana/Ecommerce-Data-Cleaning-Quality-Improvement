# Dataset Documentation

## 1. Dataset Overview

| Attribute | Details |
|---|---|
| Dataset Name | Advanced_Messy_Client_Dataset |
| Business Domain | E-commerce / Retail |
| Dataset Type | Transactional Order Data |
| Total Records | 672 |
| Total Columns | 18 |
| Data Period | 2025 |
| Currency | USD |
| Data Source | Fictional, simulated business dataset |

## 2. Dataset Purpose

This dataset represents order transactions from a fictional e-commerce business.

It was designed to simulate common data-quality challenges found in real-world business datasets, including missing information, duplicate records, inconsistent formatting, invalid values, and calculation discrepancies.

The dataset serves as the raw input for the E-commerce Data Cleaning & Quality Improvement project.

## 3. Column Reference

| Column | Description | Expected Data Type |
|---|---|---|
| Order_ID | Unique order transaction identifier | Text |
| Order_Date | Date the order was placed | Date |
| Customer_ID | Customer identifier | Text |
| Customer_Name | Customer's name | Text |
| Email | Customer email address | Text |
| Phone | Customer phone number | Text |
| Product | Product name | Text |
| Category | Product category | Text |
| Quantity | Number of units ordered | Integer |
| Unit_Price_USD | Price per unit | Decimal |
| Discount_Rate | Discount applied to the order | Decimal |
| Order_Total_USD | Calculated order amount | Decimal |
| City | Customer city | Text |
| Postal_Code | Customer postal code | Text |
| Sales_Channel | Channel through which the order was placed | Text |
| Payment_Method | Payment method used | Text |
| Order_Status | Current order status | Text |
| Shipping_Cost_USD | Shipping charge | Decimal |

## 4. Identified Data-Quality Risk Areas

The raw dataset is expected to be examined for:

- Exact duplicate records.
- Repeated transaction IDs.
- Missing and whitespace-only values.
- Inconsistent capitalization and spacing.
- Invalid email addresses and phone numbers.
- Inconsistent date formats and invalid dates.
- Non-numeric and negative numerical values.
- Invalid discount, quantity, and shipping values.
- Order-total calculation discrepancies.

These are audit targets, not final findings. Actual results will be documented after inspection and validation.

## 5. Data Handling Guidelines

- Preserve the original raw data.
- Treat identifiers and postal codes as text.
- Apply corrections only when supported by the data or documented business rules.
- Flag ambiguous records for review.
- Keep an audit trail of significant changes.
- Do not invent missing customer or transaction information.

## 6. Intended Output

The final dataset will be standardized, validated, and prepared for analysis in Excel, Python, SQL, and business intelligence tools.

**Documentation Status:** Initial dataset documentation.

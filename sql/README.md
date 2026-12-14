# SQL Data Quality Validation

## Overview

This directory contains SQL scripts for validating the E-commerce Data Cleaning & Quality Improvement dataset.

The purpose is to demonstrate how SQL can be used to identify data-quality issues, verify business rules, and check the integrity of cleaned business data.

## Planned SQL Scripts

| Script | Purpose |
|---|---|
| `01_create_database.sql` | Create the project database and table |
| `02_data_import.sql` | Prepare and import the cleaned dataset |
| `03_duplicate_checks.sql` | Identify duplicate records and repeated order IDs |
| `04_missing_value_checks.sql` | Identify missing and blank values |
| `05_data_validation.sql` | Validate data types, formats, and business rules |
| `06_order_total_validation.sql` | Verify order-total calculations |
| `07_final_quality_checks.sql` | Perform final data-quality checks |

## Validation Areas

- Duplicate records and transaction identifiers
- Missing and blank values
- Invalid numerical values
- Date consistency
- Customer contact information
- Order-total calculations
- Business-rule compliance

## Expected Output

SQL validation results will be documented and compared with the Excel and Python validation results.

## Development Status

**Status:** SQL scripts pending development.
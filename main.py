"""Main entry point for SalesClean Report Generator.

Orchestrates loading, cleaning, validation, reporting, and file exports.
Standard library only (csv, json, pathlib).
"""

import csv
import json
from pathlib import Path
import sys

import cleaning
import reporting
import validation

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "sales_transactions.csv"
OUTPUT_DIR = BASE_DIR / "output"
REPORT_PATH = OUTPUT_DIR / "report.txt"
REJECTED_PATH = OUTPUT_DIR / "rejected_rows.csv"
CLEAN_JSON_PATH = OUTPUT_DIR / "clean_transactions.json"


def load_rows(file_path):
    """Load raw rows from a CSV file using csv.DictReader.

    Args:
        file_path: Path object pointing to the input CSV file.

    Returns:
        List of dictionaries containing raw string values for each row.
    """
    if not file_path.exists():
        print(f"Error: Missing input file '{file_path}'. Please check that the file exists.")
        sys.exit(1)

    with open(file_path, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    return rows


def process_rows(raw_rows):
    """Clean and validate raw rows, segregating valid and rejected records.

    Args:
        raw_rows: List of raw row dictionaries.

    Returns:
        Tuple of (valid_rows, rejected_records).
        rejected_records contains tuples of (row_number, transaction_id, reason).
    """
    valid_rows = []
    rejected_records = []
    seen_ids = set()

    for row_number, raw_row in enumerate(raw_rows, start=1):
        cleaned = cleaning.clean_row(raw_row)
        transaction_id = cleaned.get("transaction_id", "")
        try:
            validated = validation.validate_row(cleaned, seen_ids)
            valid_rows.append(validated)
            seen_ids.add(validated["transaction_id"])
        except ValueError as err:
            rejected_records.append((row_number, transaction_id, str(err)))

    return valid_rows, rejected_records


def write_rejected(file_path, rejected_records):
    """Write rejected records to CSV file.

    Args:
        file_path: Target output path.
        rejected_records: List of tuples (row_number, transaction_id, reason).
    """
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["row_number", "transaction_id", "reason"])
        for record in rejected_records:
            writer.writerow(record)


def write_clean_json(file_path, valid_rows):
    """Write cleaned valid records to a JSON file formatted with indent 2.

    Args:
        file_path: Target output path.
        valid_rows: List of validated transaction dictionaries.
    """
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, mode="w", encoding="utf-8") as f:
        json.dump(valid_rows, f, indent=2, ensure_ascii=False)


def write_report(file_path, stats):
    """Write structured text summary report to file.

    Args:
        file_path: Target output path.
        stats: Dictionary containing precomputed statistics and breakdowns.
    """
    file_path.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "========================================",
        "      SALES SUMMARY REVENUE REPORT      ",
        "========================================",
        f"Rows read: {stats['rows_read']}",
        f"Valid rows: {stats['valid_count']}",
        f"Rejected rows: {stats['rejected_count']}",
        f"Paid transactions: {stats['paid_count']}",
        f"Paid revenue (EGP): {stats['paid_revenue']:.2f}",
        f"Average paid order value (EGP): {stats['average_paid_order']:.2f}",
        f"Largest paid order: {stats['largest_paid_order'][0]} (EGP {stats['largest_paid_order'][1]:.2f})",
        f"Top customer by paid revenue: {stats['top_customer'][0]} (EGP {stats['top_customer'][1]:.2f})",
        f"Distinct customers among valid rows: {stats['distinct_customers']}",
        "",
        "--- Valid Rows by Status ---",
    ]

    for status in sorted(stats["status_counts"]):
        lines.append(f"  {status}: {stats['status_counts'][status]}")

    lines.append("")
    lines.append("--- Paid Revenue by City ---")
    for city in sorted(stats["revenue_by_city"]):
        lines.append(f"  {city}: EGP {stats['revenue_by_city'][city]:.2f}")

    lines.append("")
    lines.append("--- Paid Revenue by Month ---")
    for month in sorted(stats["revenue_by_month"]):
        lines.append(f"  {month}: EGP {stats['revenue_by_month'][month]:.2f}")

    lines.append("")
    lines.append("--- Paid Revenue by Product ---")
    for product in sorted(stats["revenue_by_product"]):
        lines.append(f"  {product}: EGP {stats['revenue_by_product'][product]:.2f}")

    lines.append("========================================")

    content = "\n".join(lines) + "\n"
    with open(file_path, mode="w", encoding="utf-8") as f:
        f.write(content)


def main():
    """Main execution function."""
    print("========================================")
    print("   SalesClean Report Generator v1.0     ")
    print("========================================")

    raw_rows = load_rows(DATA_PATH)
    rows_read = len(raw_rows)
    print(f"Data rows read: {rows_read}")

    valid_rows, rejected_records = process_rows(raw_rows)
    valid_count = len(valid_rows)
    rejected_count = len(rejected_records)

    print(f"Valid transactions: {valid_count}")
    print(f"Rejected transactions: {rejected_count}")

    # Compute figures using pure functions from reporting module
    stats = {
        "rows_read": rows_read,
        "valid_count": valid_count,
        "rejected_count": rejected_count,
        "paid_count": reporting.count_paid_transactions(valid_rows),
        "paid_revenue": reporting.calculate_paid_revenue(valid_rows),
        "average_paid_order": reporting.calculate_average_paid_order(valid_rows),
        "largest_paid_order": reporting.largest_paid_order(valid_rows),
        "top_customer": reporting.top_customer(valid_rows),
        "distinct_customers": reporting.distinct_customers(valid_rows),
        "status_counts": reporting.counts_by_status(valid_rows),
        "revenue_by_city": reporting.revenue_by_field(valid_rows, "city"),
        "revenue_by_month": reporting.revenue_by_field(valid_rows, "month"),
        "revenue_by_product": reporting.revenue_by_field(valid_rows, "product"),
    }

    # Write output files
    write_rejected(REJECTED_PATH, rejected_records)
    write_clean_json(CLEAN_JSON_PATH, valid_rows)
    write_report(REPORT_PATH, stats)

    print(f"\nGenerated report at: {REPORT_PATH}")
    print(f"Generated rejected rows at: {REJECTED_PATH}")
    print(f"Generated clean transactions at: {CLEAN_JSON_PATH}")

    # Display summary figures
    print("\n--- Key Summary Figures ---")
    print(f"Paid revenue: EGP {stats['paid_revenue']:.2f}")
    print(f"Average paid order: EGP {stats['average_paid_order']:.2f}")
    print(f"Largest paid order: {stats['largest_paid_order'][0]} (EGP {stats['largest_paid_order'][1]:.2f})")
    print(f"Top customer: {stats['top_customer'][0]} (EGP {stats['top_customer'][1]:.2f})")
    print("========================================")
    print("Processing completed successfully.")


if __name__ == "__main__":
    main()

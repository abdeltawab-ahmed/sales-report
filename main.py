"""Main entry point for SalesClean Report Generator."""

import csv
from pathlib import Path
import sys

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

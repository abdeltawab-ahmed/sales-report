"""Self-check script to verify all figures against hand-calculated expected values.

Imports functions from main, cleaning, validation, and reporting, computes
all sales metrics on data/sales_transactions.csv, and compares each against
the expected values specified in the project brief.
"""

from pathlib import Path

import main
import reporting

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "sales_transactions.csv"


def run_all_checks():
    """Execute all verification checks against the hand-calculated answer key."""
    # 1. Load and process rows using project pipeline
    raw_rows = main.load_rows(DATA_PATH)
    valid_rows, rejected_records = main.process_rows(raw_rows)

    # 2. Extract metrics
    rows_read = len(raw_rows)
    valid_count = len(valid_rows)
    rejected_count = len(rejected_records)
    paid_count = reporting.count_paid_transactions(valid_rows)
    paid_revenue = reporting.calculate_paid_revenue(valid_rows)
    avg_order = reporting.calculate_average_paid_order(valid_rows)
    largest_order = reporting.largest_paid_order(valid_rows)
    top_cust = reporting.top_customer(valid_rows)
    distinct_cust = reporting.distinct_customers(valid_rows)
    status_counts = reporting.counts_by_status(valid_rows)
    rev_city = reporting.revenue_by_field(valid_rows, "city")
    rev_month = reporting.revenue_by_field(valid_rows, "month")
    rev_product = reporting.revenue_by_field(valid_rows, "product")
    rejected_rows_nums = [record[0] for record in rejected_records]

    # Hand-calculated expected values from project brief:
    # 1. Rows read: 15
    print("Check 01 - Rows read count:", rows_read == 15)

    # 2. Valid rows count: 9
    print("Check 02 - Valid rows count:", valid_count == 9)

    # 3. Rejected rows count: 6
    print("Check 03 - Rejected rows count:", rejected_count == 6)

    # 4. Paid transactions: 6
    print("Check 04 - Paid transactions count:", paid_count == 6)

    # 5. Paid revenue: 900.00 + 220.00 + 3200.50 + 6401.00 + 300.00 + 900.00 = 11921.50
    expected_revenue = 11921.50
    print("Check 05 - Paid revenue:", paid_revenue == expected_revenue)

    # 6. Average paid order: 11921.50 / 6 = 1986.92
    expected_avg = 1986.92
    print("Check 06 - Average paid order:", avg_order == expected_avg)

    # 7. Largest paid order: T009 with 6401.00
    print("Check 07 - Largest paid order:", largest_order == ("T009", 6401.00))

    # 8. Top customer: Ahmed with 6401.00
    print("Check 08 - Top customer:", top_cust == ("Ahmed", 6401.00))

    # 9. Distinct customers among valid rows: 7 (Mona, Karim, Salma, Omar, Laila, Ahmed, Sara)
    print("Check 09 - Distinct customers:", distinct_cust == 7)

    # 10. Status counts: paid 6, refunded 1, pending 1, cancelled 1
    expected_statuses = {"paid": 6, "refunded": 1, "pending": 1, "cancelled": 1}
    print("Check 10 - Valid rows by status:", status_counts == expected_statuses)

    # 11. Revenue by city: Alexandria 3200.50, Cairo 1200.00, Giza 7521.00
    expected_city_rev = {"Alexandria": 3200.50, "Cairo": 1200.00, "Giza": 7521.00}
    print("Check 11 - Revenue by city:", rev_city == expected_city_rev)

    # 12. Revenue by month: 2024-03: 10721.50, 2024-04: 1200.00
    expected_month_rev = {"2024-03": 10721.50, "2024-04": 1200.00}
    print("Check 12 - Revenue by month:", rev_month == expected_month_rev)

    # 13. Revenue by product: Headset 300.00, Keyboard 1800.00, Monitor 9601.50, Mouse 220.00
    expected_product_rev = {
        "Headset": 300.00,
        "Keyboard": 1800.00,
        "Monitor": 9601.50,
        "Mouse": 220.00,
    }
    print("Check 13 - Revenue by product:", rev_product == expected_product_rev)

    # 14. Rejected row positions: 5, 6, 7, 10, 14, 15
    expected_rejected_rows = [5, 6, 7, 10, 14, 15]
    print("Check 14 - Rejected row positions:", rejected_rows_nums == expected_rejected_rows)


if __name__ == "__main__":
    run_all_checks()

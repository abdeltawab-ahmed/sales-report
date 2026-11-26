# SalesClean Report Generator

A pure-Python command-line tool that ingests messy monthly sales exports from an online electronics store, standardizes and validates each transaction against strict business rules, rejects corrupt rows with explicit error messages without crashing, and generates verified multi-dimensional revenue reports and audit artifacts.

## How to Run

To run the main report generator from inside the project directory:

```bash
python main.py
```

To run the self-check suite against the hand-calculated answer key:

```bash
python checks.py
```

The tool uses Python's standard library only (`csv`, `json`, `pathlib`) and resolves file paths relative to `main.py`, so running from the project root or its parent directory produces identical results.

## Project Structure

```text
sales-report/
├── README.md                    # Project documentation and specifications
├── .gitignore                   # Ignores cache and virtual environments
├── cleaning.py                  # Text stripping, casing, and price normalization
├── validation.py                # Type conversions, business rules, and error handling
├── reporting.py                 # Pure calculation functions for metrics and breakdowns
├── main.py                      # Pipeline orchestration, CLI entry point, and file I/O
├── checks.py                    # 14 automated verification checks
├── data/
│   └── sales_transactions.csv   # Raw input dataset (1 header, 15 data rows)
└── output/
    ├── report.txt               # Text summary report with formatted tables
    ├── rejected_rows.csv        # Log of rejected rows with IDs and causes
    └── clean_transactions.json  # Validated transactions exported as formatted JSON
```

## Validation Rules

Each transaction row must satisfy all of the following rules:
1. **Customer**: Must not be empty or whitespace.
2. **Quantity**: Must be a positive integer (`quantity > 0`). Non-integer strings (e.g. `'two'`) and zero/negative numbers are rejected.
3. **Unit Price**: Must be a positive float (`unit_price > 0.0`).
4. **Status**: Must belong to the allowed set `{'paid', 'pending', 'refunded', 'cancelled'}` (case-insensitive).
5. **Uniqueness**: `transaction_id` must be unique across the export. Any subsequent row with a previously accepted ID is rejected as a duplicate.

## Expected Key Figures

- **Rows read**: 15
- **Valid rows**: 9
- **Rejected rows**: 6 (Rows 5, 6, 7, 10, 14, and 15)
- **Paid transactions**: 6
- **Paid revenue**: EGP 11921.50
- **Average paid order value**: EGP 1986.92
- **Largest paid order**: `T009` (EGP 6401.00)
- **Top customer by paid revenue**: Ahmed (EGP 6401.00)
- **Distinct customers among valid rows**: 7

### Revenue Breakdowns (All Reconcile to EGP 11921.50)
- **By City**: Alexandria EGP 3200.50 | Cairo EGP 1200.00 | Giza EGP 7521.00
- **By Month**: 2024-03 EGP 10721.50 | 2024-04 EGP 1200.00
- **By Product**: Headset EGP 300.00 | Keyboard EGP 1800.00 | Monitor EGP 9601.50 | Mouse EGP 220.00

## Hand Calculation of Paid Revenue

Paid revenue is calculated by summing `line_total = quantity * unit_price` exclusively for orders with status `'paid'`:
$$\text{Paid Revenue} = 900.00 (\text{T001}) + 220.00 (\text{T002}) + 3200.50 (\text{T003}) + 6401.00 (\text{T009}) + 300.00 (\text{T011}) + 900.00 (\text{T013}) = 11921.50 \text{ EGP}$$
Valid orders with status `refunded` (T004: 1350.00), `pending` (T008: 1200.00), and `cancelled` (T012: 1100.00) are recognized as valid order events but earn zero revenue.

## Synthetic Data Notice

All customer names, transaction IDs, cities, and amounts in this project are entirely synthetic and created for educational purposes.

## AI Assistant Disclosure

Google Gemini was consulted to review docstring formatting conventions and module separation best practices; all validation rules, calculation logic, and file outputs were verified by hand and confirmed using `checks.py`.

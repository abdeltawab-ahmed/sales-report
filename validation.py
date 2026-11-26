"""Row validation module for sales transactions.

Validates cleaned transaction rows against business rules, converts data types,
checks for duplicates and missing values, and calculates line totals.
"""

VALID_STATUSES = {"paid", "pending", "refunded", "cancelled"}


def validate_row(row, seen_ids):
    """Validate a single cleaned transaction row against business rules.

    Args:
        row: Dictionary with cleaned string fields from cleaning.clean_row.
        seen_ids: Set of transaction_id values that have already been accepted.

    Returns:
        A new dictionary with typed fields (quantity as int, unit_price as float)
        and calculated line_total rounded to 2 decimal places.

    Raises:
        ValueError: If any business rule is violated, with a descriptive message.
    """
    transaction_id = str(row.get("transaction_id", "")).strip()
    if transaction_id in seen_ids:
        raise ValueError(f"duplicate transaction_id: {transaction_id}")

    customer = str(row.get("customer", "")).strip()
    if not customer:
        raise ValueError("missing customer")

    raw_quantity = str(row.get("quantity", "")).strip()
    try:
        quantity = int(raw_quantity)
    except ValueError:
        raise ValueError(f"quantity is not a whole number: {raw_quantity}")

    if quantity <= 0:
        raise ValueError(f"quantity must be positive, got {quantity}")

    raw_price = str(row.get("unit_price", "")).strip()
    try:
        unit_price = float(raw_price)
    except ValueError:
        raise ValueError(f"price is not a valid number: {raw_price}")

    if unit_price <= 0:
        raise ValueError(f"price must be positive, got {unit_price}")

    status = str(row.get("status", "")).strip().lower()
    if status not in VALID_STATUSES:
        raise ValueError(f"unknown status: {status}")

    line_total = round(quantity * unit_price, 2)

    return {
        "transaction_id": transaction_id,
        "date": str(row.get("date", "")).strip(),
        "customer": customer,
        "city": str(row.get("city", "")).strip(),
        "product": str(row.get("product", "")).strip(),
        "quantity": quantity,
        "unit_price": unit_price,
        "status": status,
        "line_total": line_total,
    }

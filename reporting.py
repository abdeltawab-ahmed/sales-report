"""Reporting and summary calculation module for sales transactions.

Provides pure functions to compute sales figures, status breakdowns, and
revenue aggregations without performing I/O or printing.
"""


def calculate_paid_revenue(valid_rows):
    """Calculate the total revenue from orders with status 'paid'.

    Args:
        valid_rows: List of validated transaction dictionaries.

    Returns:
        Float representing total paid revenue rounded to 2 decimal places.
    """
    total = 0.0
    for row in valid_rows:
        if row["status"] == "paid":
            total += row["line_total"]
    return round(total, 2)


def count_paid_transactions(valid_rows):
    """Count the number of orders with status 'paid'.

    Args:
        valid_rows: List of validated transaction dictionaries.

    Returns:
        Integer count of paid transactions.
    """
    count = 0
    for row in valid_rows:
        if row["status"] == "paid":
            count += 1
    return count


def calculate_average_paid_order(valid_rows):
    """Calculate the average value of paid orders.

    Args:
        valid_rows: List of validated transaction dictionaries.

    Returns:
        Float average order value rounded to 2 decimal places (0.0 if no paid orders).
    """
    total_rev = calculate_paid_revenue(valid_rows)
    paid_count = count_paid_transactions(valid_rows)
    if paid_count == 0:
        return 0.0
    return round(total_rev / paid_count, 2)


def largest_paid_order(valid_rows):
    """Identify the largest paid order using the 'best so far' accumulator pattern.

    Args:
        valid_rows: List of validated transaction dictionaries.

    Returns:
        Tuple of (transaction_id, amount) or (None, 0.0) if none found.
    """
    best_id = None
    best_amount = 0.0
    for row in valid_rows:
        if row["status"] == "paid":
            if row["line_total"] > best_amount:
                best_amount = row["line_total"]
                best_id = row["transaction_id"]
    return (best_id, round(best_amount, 2))


def top_customer(valid_rows):
    """Identify the customer with the highest total paid revenue.

    Args:
        valid_rows: List of validated transaction dictionaries.

    Returns:
        Tuple of (customer_name, total_paid_revenue).
    """
    customer_totals = {}
    for row in valid_rows:
        if row["status"] == "paid":
            name = row["customer"]
            customer_totals[name] = customer_totals.get(name, 0.0) + row["line_total"]

    best_customer = None
    best_revenue = 0.0
    for name, rev in customer_totals.items():
        if rev > best_revenue:
            best_revenue = rev
            best_customer = name
    return (best_customer, round(best_revenue, 2))


def distinct_customers(valid_rows):
    """Count unique customer names among all valid rows (regardless of status).

    Args:
        valid_rows: List of validated transaction dictionaries.

    Returns:
        Integer count of unique customers.
    """
    customers = {row["customer"] for row in valid_rows if row.get("customer")}
    return len(customers)


def counts_by_status(valid_rows):
    """Count valid rows for each order status.

    Args:
        valid_rows: List of validated transaction dictionaries.

    Returns:
        Dictionary mapping status name to count.
    """
    counts = {}
    for row in valid_rows:
        st = row["status"]
        counts[st] = counts.get(st, 0) + 1
    return counts


def revenue_by_field(valid_rows, field_name):
    """Reusable aggregator for paid revenue grouped by city, month, or product.

    Args:
        valid_rows: List of validated transaction dictionaries.
        field_name: The grouping key ('city', 'product', or 'month').
                    For 'month', extracts the first 7 characters (YYYY-MM).

    Returns:
        Dictionary mapping group key to accumulated paid revenue.
    """
    totals = {}
    for row in valid_rows:
        if row["status"] == "paid":
            if field_name == "month":
                key = row["date"][:7]
            else:
                key = row[field_name]
            totals[key] = totals.get(key, 0.0) + row["line_total"]

    # Round accumulated totals to 2 decimal places
    return {k: round(v, 2) for k, v in totals.items()}

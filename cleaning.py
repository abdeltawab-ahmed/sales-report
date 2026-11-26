"""Row cleaning module for sales transactions.

Provides functions to clean raw string values from CSV exports before validation.
Standardizes casing, strips whitespace, and normalizes price text without
modifying the original input dictionary.
"""


def clean_price_text(price_str):
    """Normalize a price string by removing currency indicators and extra whitespace.

    Args:
        price_str: Raw price text (e.g., 'EGP 220', '450.00', ' 3200.50 ').

    Returns:
        Cleaned numeric string ready for float conversion (e.g., '220', '450.00').
    """
    if price_str is None:
        return ""
    cleaned = str(price_str).replace("EGP", "").replace("egp", "").strip()
    return cleaned


def clean_row(raw_row):
    """Return a new cleaned dictionary from a raw CSV transaction row.

    Strips leading and trailing whitespace from all string fields, title-cases
    customer and city names, lowercases status codes, and cleans currency text.
    The input dictionary is not modified.

    Args:
        raw_row: Dictionary representing one line from csv.DictReader.

    Returns:
        A new dictionary with cleaned string fields.
    """
    cleaned = {}
    for key, value in raw_row.items():
        cleaned[key] = value.strip() if isinstance(value, str) else value

    # Standardize casing and formatting
    cleaned["customer"] = cleaned.get("customer", "").title()
    cleaned["city"] = cleaned.get("city", "").title()
    cleaned["status"] = cleaned.get("status", "").lower()
    cleaned["unit_price"] = clean_price_text(cleaned.get("unit_price", ""))

    return cleaned

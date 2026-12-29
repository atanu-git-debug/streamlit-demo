"""Electricity billing calculations and consumption categorization."""

METER_CHARGE = 50.0

def calculate_bill(units: float) -> float:
    """Calculate bill using progressive slabs plus the fixed meter charge."""
    units = float(units)
    if units < 0:
        raise ValueError("Units consumed cannot be negative.")

    if units <= 100:
        amount = units * 5
    elif units <= 200:
        amount = (100 * 5) + ((units - 100) * 7)
    else:
        amount = (100 * 5) + (100 * 7) + ((units - 200) * 10)

    return round(amount + METER_CHARGE, 2)


def get_category(units: float) -> str:
    """Return the usage category for the given consumed units."""
    units = float(units)
    if units > 250:
        return "High Usage"
    elif units >= 100:
        return "Moderate Usage"
    return "Low Usage"

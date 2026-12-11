import math

MAX_TRAVELLERS, MAX_DAYS = 50, 30


def to_number(v, name):
    try:
        n = float(str(v).strip())
    except ValueError:
        raise ValueError(f"{name} must be a number")
    if not math.isfinite(n):
        raise ValueError(f"{name} must be a finite number")  # reject nan / inf
    return n


def whole_number(v, name):
    n = to_number(v, name)
    if not n.is_integer():
        raise ValueError(f"{name} must be a whole number")  # 2.9 is not silently cut to 2
    return int(n)


def positive_amount(v, name="Amount"):
    n = to_number(v, name)
    if n <= 0:
        raise ValueError(f"{name} must be greater than zero")
    return n


def non_negative(v, name="Amount"):
    n = to_number(v, name)
    if n < 0:
        raise ValueError(f"{name} cannot be negative")
    return n


def validate_trip(budget, travellers, days, nights):
    b = positive_amount(budget, "Budget")
    t, d, n = (
        whole_number(travellers, "Travellers"),
        whole_number(days, "Days"),
        whole_number(nights, "Nights"),
    )
    if not 1 <= t <= MAX_TRAVELLERS:
        raise ValueError(f"Travellers must be 1-{MAX_TRAVELLERS}")
    if not 1 <= d <= MAX_DAYS:
        raise ValueError(f"Days must be 1-{MAX_DAYS}")
    if n < 0 or n > d:
        raise ValueError("Nights must be between 0 and days")
    return b, t, d, n


def validate_email(e):
    return "@" in e and "." in e.split("@")[-1]

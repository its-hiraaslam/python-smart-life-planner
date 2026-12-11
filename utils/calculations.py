import math

EMERGENCY_PCT = 0.10
CATEGORY_MULT = {"Budget": 0.7, "Standard": 1.0, "Premium": 1.8}
TRANSPORT_MULT = {"Bus": 0.8, "Van": 1.0, "Private Car": 1.6}
ACCOMM_MULT = {"Guest House": 0.8, "Hotel": 1.0, "Resort": 1.6}
DEST_CATEGORIES = ["Any", "Mountains", "Lakes & Nature", "Historical Places"]


def ceil_div(a, b):
    return math.ceil(a / b)


def fmt_pkr(x):
    return f"PKR {x:,.0f}"

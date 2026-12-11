import pytest
from utils.validators import validate_trip, validate_email, positive_amount, non_negative


@pytest.mark.parametrize(
    "a",
    [
        ("", 1, 1, 0),
        ("0", 1, 1, 0),
        ("abc", 1, 1, 0),
        (-5, 1, 1, 0),
        (1000, 0, 1, 0),
        (1000, -2, 1, 0),
        (1000, "x", 1, 0),
        (1000, 1, 0, 0),
        (1000, 1, 2, 3),
        (1000, 1, 2, -1),
        (1000, 51, 2, 1),
        (1000, 1, 31, 1),
    ],
)
def test_invalid_trip_inputs(a):
    with pytest.raises(ValueError):
        validate_trip(*a)


def test_valid_trip_and_limits():
    assert validate_trip("5000", "50", "30", "0") == (5000.0, 50, 30, 0)


def test_amounts():
    assert positive_amount("10") == 10
    for bad in ("0", "-1", "abc", ""):
        with pytest.raises(ValueError):
            positive_amount(bad)
    with pytest.raises(ValueError):
        non_negative("-1")


def test_email():
    assert validate_email("a@b.com") and not validate_email("nope") and not validate_email("a@b")


@pytest.mark.parametrize(
    "a",
    [
        ("nan", 1, 1, 0),
        ("inf", 1, 1, 0),
        (1000, "inf", 1, 0),
        (1000, 2.9, 1, 0),
        (1000, 1, 1.5, 0),
        (1000, 1, 2, 0.5),
    ],
)
def test_non_finite_and_fractional_inputs_rejected(a):
    with pytest.raises(ValueError):
        validate_trip(*a)

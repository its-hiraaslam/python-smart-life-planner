import pytest
from services.feasibility_checker import TripFeasibilityChecker


@pytest.mark.parametrize(
    "budget,status,rem,short",
    [
        (57200, "Exactly Within Budget", 0, 0),
        (57201, "Within Budget", 1, 0),
        (57199, "Over Budget", 0, 1),
    ],
)
def test_boundaries(budget, status, rem, short):
    r = TripFeasibilityChecker().check(57200, budget)
    assert (r["status"], r["remaining"], r["shortage"]) == (status, rem, short)

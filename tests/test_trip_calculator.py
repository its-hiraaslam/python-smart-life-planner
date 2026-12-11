import pytest
from services.trip_calculator import TripCostCalculator
from models.destination import Destination

C = TripCostCalculator()


def test_murree_full_breakdown(dests):
    c = C.calculate(dests["Murree"], 4, 3, 2)
    assert (
        c["transportation"],
        c["accommodation"],
        c["food"],
        c["activities"],
        c["emergency"],
        c["total"],
        c["per_person"],
    ) == (6000, 24000, 18000, 4000, 5200, 57200, 14300)


def test_zero_night_has_zero_accommodation(dests):
    assert C.calculate(dests["Murree"], 4, 3, 0)["accommodation"] == 0


@pytest.mark.parametrize("t,rooms", [(1, 1), (2, 1), (3, 2), (5, 3), (50, 25)])
def test_rooms_ceiling(dests, t, rooms):
    assert C.calculate(dests["Murree"], t, 2, 1)["rooms"] == rooms


def test_category_and_preferences_change_cost(dests):
    m = dests["Murree"]
    std = C.calculate(m, 2, 2, 1)["total"]
    assert (
        C.calculate(m, 2, 2, 1, "Budget")["total"]
        < std
        < C.calculate(m, 2, 2, 1, "Premium")["total"]
    )
    assert (
        C.calculate(m, 2, 2, 1, transport="Bus")["total"] < std
        and C.calculate(m, 2, 2, 1, accommodation="Guest House")["total"] < std
    )


@pytest.mark.parametrize(
    "kw", [{"category": "Gold"}, {"transport": "Jet"}, {"accommodation": "Palace"}]
)
def test_invalid_options_rejected(dests, kw):
    with pytest.raises(ValueError):
        C.calculate(dests["Murree"], 2, 2, 1, **kw)


def test_invalid_destination_cost_data():
    with pytest.raises(ValueError):
        Destination.from_dict({"name": "X"})
    with pytest.raises(ValueError):
        Destination("X", "r", "c", -1, 1, 1, 1, 2)
    with pytest.raises(ValueError):
        Destination("X", "r", "c", 1, 1, 1, 1, 0)

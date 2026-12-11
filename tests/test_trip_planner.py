import pytest
from services.trip_planner import TripPlanner


@pytest.fixture
def tp(dests):
    return TripPlanner(dests.values())


def test_valid_plan_and_itinerary(tp):
    p = tp.plan(100000, 4, 3, 2, "Murree")
    assert p["status"] == "Within Budget" and p["costs"]["total"] == 57200
    assert len(tp.itinerary(p)) == 3 and "return" in tp.itinerary(p)[-1]


def test_itinerary_adapts_to_duration(tp):
    for d in (1, 2, 5, 10):
        assert len(
            tp.plan(1e6, 2, d, 0, "Swat") and tp.itinerary(tp.plan(1e6, 2, d, 0, "Swat"))
        ) == (1 if d == 1 else d)


def test_zero_night_trip(tp):
    assert tp.plan(100000, 2, 2, 0, "Murree")["costs"]["accommodation"] == 0


def test_exact_and_one_rupee_boundaries(tp):
    total = tp.plan(1e6, 4, 3, 2, "Murree")["costs"]["total"]
    assert tp.plan(total, 4, 3, 2, "Murree")["status"] == "Exactly Within Budget"
    assert (
        tp.plan(total - 1, 4, 3, 2, "Murree")["status"] == "Over Budget"
        and tp.plan(total + 1, 4, 3, 2, "Murree")["status"] == "Within Budget"
    )


def test_emergency_allowance_can_make_trip_unaffordable(tp):
    c = tp.plan(1e6, 4, 3, 2, "Murree")["costs"]
    assert tp.plan(c["total"] - c["emergency"], 4, 3, 2, "Murree")["status"] == "Over Budget"


def test_invalid_inputs(tp):
    for a in [
        (1000, 1, 1, 0, "Mars"),
        (-1, 1, 1, 0, "Murree"),
        (1000, 51, 1, 0, "Murree"),
        (1000, 1, 2, 3, "Murree"),
    ]:
        with pytest.raises(ValueError):
            tp.plan(*a)
    with pytest.raises(ValueError):
        tp.plan(1000, 1, 1, 0, "Murree", departure=" ")


def test_one_person_and_max_travellers(tp):
    assert (
        tp.plan(1e6, 1, 1, 0, "Lahore")["costs"]["rooms"] == 1
        and tp.plan(1e7, 50, 2, 1, "Lahore")["costs"]["rooms"] == 25
    )


def test_insufficient_for_one_traveller(tp):
    assert tp.plan(100, 1, 1, 0, "Skardu")["status"] == "Over Budget"


def test_cancel_preserves_confirmed(tp):
    tp.pending = tp.plan(100000, 2, 3, 2, "Murree")
    tp.confirm()
    old = tp.confirmed["costs"]["total"]
    tp.propose(travellers=6)
    tp.cancel()
    assert tp.confirmed["costs"]["total"] == old and tp.pending is None


def test_unconfirmed_changes_do_not_overwrite(tp):
    tp.pending = tp.plan(100000, 2, 3, 2, "Murree")
    tp.confirm()
    tp.propose(destination="Swat")
    assert tp.confirmed["trip"]["destination"] == "Murree"


def test_multi_parameter_change_recalculates_and_saves(tp):
    tp.pending = tp.plan(100000, 2, 3, 2, "Murree")
    tp.confirm()
    new = tp.propose(destination="Skardu", travellers=3, days=4, nights=3, budget=400000)
    assert new["costs"] != tp.confirmed["costs"]
    c = tp.confirm()
    assert c["trip"]["destination"] == "Skardu" and c["id"].startswith("T")


def test_repeated_budget_changes(tp):
    tp.pending = tp.plan(100000, 2, 3, 2, "Murree")
    tp.confirm()
    for b in (50000, 10000, 200000):
        assert tp.propose(budget=b)["trip"]["budget"] == b


def test_modify_without_plan_or_confirm_nothing(tp):
    with pytest.raises(ValueError):
        tp.propose(budget=5)
    with pytest.raises(ValueError):
        tp.confirm()


def test_invalid_change_keeps_state(tp):
    tp.pending = tp.plan(100000, 2, 3, 2, "Murree")
    tp.confirm()
    with pytest.raises(ValueError):
        tp.propose(nights=9)
    assert tp.confirmed["trip"]["nights"] == 2

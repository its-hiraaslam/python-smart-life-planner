from services.trip_optimizer import TripOptimizer
from services.trip_calculator import TripCostCalculator

O = TripOptimizer()


def alt(dests, dest, b, t, d, n, cat="Standard", **kw):
    return O.alternatives(list(dests.values()), dests[dest], b, t, d, n, cat, **kw)


def test_budget_increase_amount(dests):
    r = alt(dests, "Murree", 50000, 4, 3, 2)
    assert r["increase_budget_by"] == 7200 and r["min_budget_needed"] == 57200


def test_all_options_verified_affordable(dests):
    r = alt(dests, "Skardu", 120000, 6, 5, 4, "Premium")
    c = TripCostCalculator()
    assert r["options"]
    for o in r["options"]:
        assert (
            o["total"] <= 120000
            and c.calculate(
                dests[o["destination"]],
                o["travellers"],
                o["days"],
                o["nights"],
                o["category"],
                o["transport"],
                o["accommodation"],
            )["total"]
            == o["total"]
        )


def test_reduce_duration_and_travellers(dests):
    names = {o["option"] for o in alt(dests, "Murree", 70000, 4, 5, 4)["options"]}
    assert "Reduce duration" in names and "Reduce travellers" in names


def test_destination_change(dests):
    assert any(
        o["option"] == "Change destination" and o["destination"] == "Murree"
        for o in alt(dests, "Skardu", 100000, 4, 5, 4)["options"]
    )


def test_transport_and_accommodation_change(dests):
    o = alt(dests, "Murree", 56000, 4, 3, 2)["options"]
    assert any(x["option"] == "Change transportation" and x["total"] == 55880 for x in o)
    assert any(x["option"] == "Change accommodation" and x["total"] == 51920 for x in o)


def test_no_affordable_option(dests):
    assert alt(dests, "Skardu", 100, 2, 2, 1)["options"] == []


def test_destination_category_filter(dests):
    names = {
        o["destination"]
        for o in alt(dests, "Skardu", 150000, 4, 5, 4, dest_category="Historical Places")["options"]
        if o["option"] == "Change destination"
    }
    assert names <= {"Lahore", "Islamabad"}


def test_ranking_prefers_same_destination(dests):
    o = alt(dests, "Murree", 70000, 4, 5, 4)["options"]
    assert o[0]["destination"] == "Murree"

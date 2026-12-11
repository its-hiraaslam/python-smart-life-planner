import pytest
from services.budget_stress_test import BudgetStressTest

S = BudgetStressTest()


def test_hotel_food_transport_increase(base):
    assert (
        S.run(base, 1e6, 4, hotel_pct=10)["additional"] == 2400
        and S.run(base, 1e6, 4, food_pct=50)["additional"] == 9000
        and S.run(base, 1e6, 4, transport_pct=20)["additional"] == 1200
    )


def test_emergency_custom_and_additional_stay(base):
    assert (
        S.run(base, 1e6, 4, emergency=3000)["additional"] == 3000
        and S.run(base, 1e6, 4, custom=700)["additional"] == 700
    )
    assert (
        S.run(base, 1e6, 4, extra_days=2, nightly_hotel=3000, daily_food=1000)["additional"]
        == 20000
    )


def test_multiple_scenarios_together(base):
    r = S.run(base, 1e6, 4, hotel_pct=10, food_pct=50, transport_pct=20, emergency=3000, custom=700)
    assert r["additional"] == 2400 + 9000 + 1200 + 3000 + 700


def test_exact_budget_result(base):
    r = S.run(base, 65200, 4, emergency=8000)
    assert (
        r["exactly_within"]
        and r["remaining"] == 0
        and r["shortage"] == 0
        and r["status"] == "Budget at Risk"
    )


def test_example_from_brief():
    b = {"total": 42000, "accommodation": 0, "food": 0, "transportation": 0, "rooms": 1}
    r = S.run(b, 50000, 2, emergency=8000)
    assert r["updated"] == 50000 and r["remaining"] == 0 and r["exactly_within"]


def test_three_status_labels(base):
    assert S.run(base, 100000, 4, hotel_pct=10)["status"] == "Safe Within Budget"
    assert S.run(base, 60000, 4, emergency=1000)["status"] == "Budget at Risk"
    r = S.run(base, 58000, 4, food_pct=50)
    assert r["status"] == "Over Budget" and r["shortage"] == 8200


def test_presets_combine(base):
    r = S.run_preset(base, 1e6, 4, ["hotel", "food"], pct=10)
    assert r["additional"] == 2400 + 1800
    assert (
        S.run_preset(base, 1e6, 4, ["roadblock"], days=2, nightly_hotel=3000, daily_food=1000)[
            "additional"
        ]
        == 20000
    )
    with pytest.raises(ValueError):
        S.run_preset(base, 1e6, 4, ["meteor"])


def test_reset_and_invalid(base):
    assert set(S.reset().values()) == {0}
    with pytest.raises(ValueError):
        S.run(base, 1e5, 4, emergency=-1)

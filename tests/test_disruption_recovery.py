import pytest
from services.disruption_recovery import DisruptionRecoveryPlanner, SCENARIOS

R = DisruptionRecoveryPlanner()


@pytest.mark.parametrize(
    "name,days",
    [
        ("One-day road blockage", 1),
        ("Two-day road blockage", 2),
        ("Three-day road blockage", 3),
        ("Snowfall-related delay", 2),
        ("Landslide-related delay", 3),
    ],
)
def test_predefined_scenarios(base, name, days):
    r = R.simulate(base, 4, 200000, SCENARIOS[name], 3000, 1000)
    assert (
        r["additional_accommodation"] == 3000 * 2 * days
        and r["additional_food"] == 1000 * 4 * days
        and r["updated_cost"] == 57200 + 6000 * days + 4000 * days
    )


def test_all_cost_components_combined(base):
    r = R.simulate(base, 4, 100000, 1, 3000, 1000, transport=2000, other=1500)
    assert r["total_additional"] == 6000 + 4000 + 2000 + 1500 and r["simulated"] is True


def test_insufficient_reserve_and_shortage(base):
    r = R.simulate(base, 4, 60000, 2, 3000, 1000)
    assert (
        not r["reserve_sufficient"]
        and r["shortage"] == 57200 + 20000 - 60000
        and any("short" in x for x in r["recommendations"])
    )


def test_sufficient_reserve(base):
    assert R.simulate(base, 4, 100000, 1, 500, 100)["reserve_sufficient"]


def test_no_partner_deals_says_so_and_no_invented_discount(base):
    rec = " ".join(R.simulate(base, 4, 100000, 1, 3000, 1000, deals=[])["recommendations"])
    assert "No verified partner" in rec and "discount" not in rec


def test_only_verified_partner_deals_shown(base):
    d = [
        {"name": "Real Inn", "price_per_night": 4000, "discount_pct": 10, "verified": True},
        {"name": "Fake Inn", "price_per_night": 1, "discount_pct": 50, "verified": False},
    ]
    rec = " ".join(R.simulate(base, 4, 100000, 1, 3000, 1000, deals=d)["recommendations"])
    assert "Real Inn" in rec and "Fake Inn" not in rec


def test_cheaper_hotel_saving_calculated(base):
    assert any(
        "saves PKR 4,000" in x
        for x in R.simulate(base, 4, 1e5, 2, 3000, 0, cheaper_hotel=2000)["recommendations"]
    )


@pytest.mark.parametrize(
    "kw",
    [
        {"extra_days": -1},
        {"extra_days": 1, "hotel_night": -5},
        {"extra_days": 1, "food_pp_day": -1},
        {"extra_days": 1, "transport": -1},
        {"extra_days": 1, "other": -1},
        {"extra_days": "x"},
    ],
)
def test_negative_or_invalid_amounts(base, kw):
    with pytest.raises(ValueError):
        R.simulate(base, 4, 1e5, **kw)

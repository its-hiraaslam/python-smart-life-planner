import pytest
from models.budget import MonthlyBudget
from services.budget_manager import MonthlyBudgetManager


@pytest.fixture
def hk():
    return MonthlyBudget("2026-11", "Home & Kitchen", 50000)


def test_both_budget_types_have_default_categories():
    assert (
        "Grocery" in MonthlyBudget("m", "Home & Kitchen", 1).planned
        and "Fitness" in MonthlyBudget("m", "Personal Finance", 1).planned
    )


def test_totals_savings_and_overspending(hk):
    hk.set_planned("Grocery", 10000)
    hk.set_planned("Rent", 25000)
    hk.add_expense("Grocery", 12000)
    hk.add_expense("Rent", 20000)
    s = hk.summary()
    assert (
        (s.planned, s.actual, s.remaining, s.savings, s.savings_pct)
        == (35000, 32000, 18000, 18000, 36.0)
        and hk.overspent() == ["Grocery"]
        and hk.unallocated() == 15000
    )


def test_update_delete_and_missing(hk):
    i = hk.add_expense("Rent", 100)
    hk.update_expense(i, 250)
    assert hk.expenses[0].amount == 250
    hk.delete_expense(i)
    assert hk.expenses == []
    for f in (lambda: hk.delete_expense(99), lambda: hk.update_expense(99, 5)):
        with pytest.raises(ValueError):
            f()


def test_custom_category_rules(hk):
    hk.add_category("Pets", 500)
    hk.add_expense("Pets", 100)
    for bad in ("Pets", "  "):
        with pytest.raises(ValueError):
            hk.add_category(bad)
    with pytest.raises(ValueError):
        hk.add_category("X", -5)
    with pytest.raises(ValueError):
        hk.delete_category("Pets")
    hk.delete_expense(1)
    hk.delete_category("Pets")
    assert "Pets" not in hk.planned


@pytest.mark.parametrize("amt", [0, -5, "abc", ""])
def test_invalid_amounts(hk, amt):
    with pytest.raises(ValueError):
        hk.add_expense("Rent", amt)
    with pytest.raises(ValueError):
        MonthlyBudget("m", "Home & Kitchen", amt)


def test_unknown_type_and_category(hk):
    with pytest.raises(ValueError):
        MonthlyBudget("m", "Fun", 5)
    with pytest.raises(ValueError):
        hk.add_expense("Nope", 5)


def test_empty_budget_zero_savings_and_planned_exceeding(hk):
    assert (
        hk.summary().savings == 50000 and hk.summary().savings_pct == 100.0 and hk.overspent() == []
    )
    hk.add_expense("Rent", 50000)
    assert hk.summary().savings == 0
    hk.set_planned("Rent", 60000)
    assert hk.unallocated() < 0


def test_category_views_and_unique_ids(hk):
    a, b = hk.add_expense("Rent", 1), hk.add_expense("Rent", 2)
    assert a != b and len(hk.by_category()["Rent"]) == 2 and hk.actual_totals()["Rent"] == 3


def test_json_persistence_and_csv(hk, tmp_path):
    hk.add_expense("Rent", 100, "july")
    m = MonthlyBudgetManager(str(tmp_path / "b.json"))
    m.save(hk)
    m.save(hk)
    assert len(m.load_all()) == 1 and m.load_all()[0].summary().actual == 100
    assert "july" in open(m.export_csv(hk, str(tmp_path / "x" / "e.csv"))).read()


def test_corrupted_budget_file_safe(tmp_path):
    p = tmp_path / "b.json"
    p.write_text("{bad")
    assert MonthlyBudgetManager(str(p)).load_all() == []
    p.write_text('[{"month": "m"}]')
    assert MonthlyBudgetManager(str(p)).load_all() == []


@pytest.mark.parametrize("content", ["{bad", '{"month": "m"}', "[1, 2]"])
def test_save_keeps_unreadable_file(hk, tmp_path, content):
    p = tmp_path / "b.json"
    p.write_text(content)
    with pytest.raises(ValueError, match="nothing was saved"):
        MonthlyBudgetManager(str(p)).save(hk)
    assert p.read_text() == content

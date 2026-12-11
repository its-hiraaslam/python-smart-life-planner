import pytest
from pdf.pdf_generator import PDFReportGenerator
from services.trip_planner import TripPlanner
from services.disruption_recovery import DisruptionRecoveryPlanner
from models.budget import MonthlyBudget


def pages(b):
    return (
        b.count(b"/Type /Page\n")
        if b.count(b"/Type /Page\n")
        else b.count(b"/Type /Page") - b.count(b"/Type /Pages")
    )


def test_requires_confirmed_plan(tmp_path, dev):
    with pytest.raises(ValueError):
        PDFReportGenerator(dev, str(tmp_path)).trip_report(None, [])


def test_trip_pdf_content_unique_and_dir_created(tmp_path, dev, dests):
    tp = TripPlanner(dests.values())
    plan = tp.plan(100000, 2, 3, 2, "Murree")
    g = PDFReportGenerator(dev, str(tmp_path / "new"))
    a, b = g.trip_report(plan, tp.itinerary(plan)), g.trip_report(plan, tp.itinerary(plan))
    raw = open(a, "rb").read()
    assert (
        a != b
        and b"gh-user" in raw
        and b"a@b.com" in raw
        and f"{plan['costs']['total']:,}".encode() in raw
        and b"Within Budget" in raw
    )


def test_footer_on_every_page_multi_page(tmp_path, dev, dests):
    tp = TripPlanner(dests.values())
    plan = tp.plan(1e6, 2, 3, 2, "Murree")
    raw = open(
        PDFReportGenerator(dev, str(tmp_path)).trip_report(
            plan, [f"Day {i}: line" for i in range(150)]
        ),
        "rb",
    ).read()
    assert raw.count(b"gh-user") >= 3 and raw.count(b"gh-user") == raw.count(b"Page ")


def test_disruption_in_pdf(tmp_path, dev, dests, base):
    tp = TripPlanner(dests.values())
    plan = tp.plan(100000, 4, 3, 2, "Murree")
    d = DisruptionRecoveryPlanner().simulate(plan["costs"], 4, 100000, 1, 3000, 1000)
    assert (
        b"SIMULATED"
        in open(PDFReportGenerator(dev, str(tmp_path)).trip_report(plan, ["x"], d), "rb").read()
    )


def test_monthly_pdf(tmp_path, dev):
    b = MonthlyBudget("2026-11", "Home & Kitchen", 50000)
    b.set_planned("Grocery", 10000)
    b.add_expense("Grocery", 12000)
    raw = open(PDFReportGenerator(dev, str(tmp_path)).budget_report(b), "rb").read()
    assert b"Grocery" in raw and b"36.0%" not in raw and b"76.0%" in raw and b"gh-user" in raw


def test_invalid_report_data(tmp_path, dev):
    with pytest.raises((ValueError, KeyError, TypeError, AttributeError)):
        PDFReportGenerator(dev, str(tmp_path)).trip_report({"costs": {}}, [])

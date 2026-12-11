import shutil, os, builtins
from main import App
from tests.conftest import ROOT


def run(tmp_path, inputs, capsys):
    for d in ("data", "config"):
        shutil.copytree(os.path.join(ROOT, d), tmp_path / d)
    it = iter(inputs)
    builtins_input = builtins.input
    builtins.input = lambda p="": next(it)
    try:
        App(str(tmp_path)).run()
    finally:
        builtins.input = builtins_input
    return capsys.readouterr().out


def test_menu_invalid_then_exit(tmp_path, capsys):
    out = run(tmp_path, ["9", "4", "5"], capsys)
    assert "Invalid option" in out and "github_username" in out and "Goodbye" in out


def test_full_trip_flow(tmp_path, capsys):
    out = run(
        tmp_path,
        [
            "1",
            "1",
            "100000",
            "4",
            "3",
            "2",
            "Murree",
            "Lahore",
            "",
            "",
            "",
            "y",
            "5",
            "hotel,food",
            "",
            "",
            "",
            "",
            "7",
            "5",
        ],
        capsys,
    )
    assert "PKR 57,200" in out and "Plan confirmed" in out and "Within Budget" in out


def test_budget_flow(tmp_path, capsys):
    out = run(
        tmp_path,
        [
            "2",
            "1",
            "2026-11",
            "Home & Kitchen",
            "50000",
            "5",
            "Rent",
            "20000",
            "d",
            "",
            "10",
            "0",
            "5",
        ],
        capsys,
    )
    assert "Budget created" in out and "Savings PKR 30,000 (60.0%)" in out

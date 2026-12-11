import sys, os, json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from models.destination import Destination
from services.trip_calculator import TripCostCalculator

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEV = {"developer_name": "Test Dev", "github_username": "gh-user", "email": "a@b.com"}


@pytest.fixture
def dests():
    d = json.load(open(os.path.join(ROOT, "data", "destinations.json")))["destinations"]
    return {x["name"]: Destination.from_dict(x) for x in d}


@pytest.fixture
def base(dests):
    return TripCostCalculator().calculate(
        dests["Murree"], 4, 3, 2
    )  # total 57,200, rooms 2, emergency 5,200


@pytest.fixture
def dev():
    return DEV

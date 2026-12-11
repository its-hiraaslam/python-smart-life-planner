import uuid, datetime
from models.trip import Trip
from services.trip_calculator import TripCostCalculator
from services.feasibility_checker import TripFeasibilityChecker
from utils.validators import validate_trip


class TripPlanner:
    def __init__(self, destinations):
        self.dests = {d.name: d for d in destinations}
        self.calc, self.chk = TripCostCalculator(), TripFeasibilityChecker()
        self.confirmed = self.pending = None

    def plan(
        self,
        budget,
        travellers,
        days,
        nights,
        destination,
        category="Standard",
        departure="Lahore",
        transport="Van",
        accommodation="Hotel",
    ):
        b, t, d, n = validate_trip(budget, travellers, days, nights)
        if destination not in self.dests:
            raise ValueError("Unknown destination")
        if not str(departure).strip():
            raise ValueError("Departure city required")
        costs = self.calc.calculate(
            self.dests[destination], t, d, n, category, transport, accommodation
        )
        trip = Trip(
            b, t, d, n, destination, category, str(departure).strip(), transport, accommodation
        ).to_dict()
        return {"trip": trip, "costs": costs, **self.chk.check(costs["total"], b)}

    def propose(self, **changes):
        base = self.pending or self.confirmed
        if base is None:
            raise ValueError("No plan to modify")
        p = {**base["trip"], **changes}
        self.pending = self.plan(
            p["budget"],
            p["travellers"],
            p["days"],
            p["nights"],
            p["destination"],
            p["category"],
            p["departure"],
            p["transport"],
            p["accommodation"],
        )
        return self.pending

    def confirm(self):
        if not self.pending:
            raise ValueError("Nothing to confirm")
        self.confirmed = {
            **self.pending,
            "id": "T" + uuid.uuid4().hex[:8],
            "confirmed_on": str(datetime.date.today()),
        }
        self.pending = None
        return self.confirmed

    def cancel(self):
        self.pending = None

    def itinerary(self, plan):
        t = plan["trip"]
        d, n, dst = t["days"], t["nights"], t["destination"]
        if d == 1:
            return [
                f"Day 1: Depart {t['departure']} by {t['transport']}, sightseeing in {dst}, return journey same day"
            ]
        items = [
            f"Day 1: Depart {t['departure']} by {t['transport']}, arrive {dst}"
            + (f", check in ({t['accommodation']})" if n else "")
        ]
        for i in range(2, d):
            items.append(
                f"Day {i}: Sightseeing and activities in {dst}"
                + (" - overnight stay" if i <= n else "")
            )
        items.append(f"Day {d}: Final sightseeing, return journey to {t['departure']}")
        return items

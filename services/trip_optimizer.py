from services.trip_calculator import TripCostCalculator
from utils.calculations import CATEGORY_MULT, TRANSPORT_MULT, ACCOMM_MULT


class TripOptimizer:
    def __init__(self):
        self.calc = TripCostCalculator()

    def _try(self, label, dest, b, t, d, n, cat, tr, ac):
        if t < 1 or d < 1:
            return None
        n = min(n, d)
        c = self.calc.calculate(dest, t, d, n, cat, tr, ac)
        if c["total"] > b:
            return None  # only verified-affordable options survive
        return {
            "option": label,
            "destination": dest.name,
            "travellers": t,
            "days": d,
            "nights": n,
            "category": cat,
            "transport": tr,
            "accommodation": ac,
            "total": c["total"],
            "remaining": b - c["total"],
        }

    def alternatives(
        self,
        dests,
        dest,
        budget,
        t,
        d,
        n,
        cat,
        transport="Van",
        accommodation="Hotel",
        dest_category="Any",
    ):
        cur = self.calc.calculate(dest, t, d, n, cat, transport, accommodation)["total"]
        out = []
        for x in dests:
            if x.name != dest.name and dest_category in ("Any", x.category):
                out.append(
                    self._try(
                        "Change destination", x, budget, t, d, n, cat, transport, accommodation
                    )
                )
        out += [
            self._try("Change travel category", dest, budget, t, d, n, c, transport, accommodation)
            for c in CATEGORY_MULT
            if c != cat
        ]
        out += [
            self._try("Change transportation", dest, budget, t, d, n, cat, x, accommodation)
            for x in TRANSPORT_MULT
            if x != transport
        ]
        out += [
            self._try("Change accommodation", dest, budget, t, d, n, cat, transport, x)
            for x in ACCOMM_MULT
            if x != accommodation
        ]
        out += [
            self._try("Reduce travellers", dest, budget, tt, d, n, cat, transport, accommodation)
            for tt in range(t - 1, 0, -1)
        ]
        out += [
            self._try("Reduce duration", dest, budget, t, dd, n, cat, transport, accommodation)
            for dd in range(d - 1, 0, -1)
        ]
        ok = [
            o for o in out if o
        ]  # ranked: same destination, travellers kept, days kept, most money left
        ok.sort(
            key=lambda o: (
                o["destination"] != dest.name,
                -o["travellers"],
                -o["days"],
                -o["remaining"],
            )
        )
        return {"min_budget_needed": cur, "increase_budget_by": max(cur - budget, 0), "options": ok}

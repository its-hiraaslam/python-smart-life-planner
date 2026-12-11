from utils.calculations import EMERGENCY_PCT, CATEGORY_MULT, TRANSPORT_MULT, ACCOMM_MULT, ceil_div


class TripCostCalculator:
    """Single source of truth for trip costs (used by planner, emergency support and stress test)."""

    def calculate(
        self,
        dest,
        travellers,
        days,
        nights,
        category="Standard",
        transport="Van",
        accommodation="Hotel",
    ):
        for v, tbl, n in (
            (category, CATEGORY_MULT, "travel category"),
            (transport, TRANSPORT_MULT, "transportation"),
            (accommodation, ACCOMM_MULT, "accommodation"),
        ):
            if v not in tbl:
                raise ValueError(f"Invalid {n}: {v}")
        m, tm, am = CATEGORY_MULT[category], TRANSPORT_MULT[transport], ACCOMM_MULT[accommodation]
        rooms = ceil_div(travellers, dest.room_capacity)
        c = {
            "transportation": round(dest.transport_pp * tm) * travellers,
            "accommodation": round(dest.room_cost * m * am) * rooms * nights,  # nights == 0 -> 0
            "food": round(dest.food_pp * m) * travellers * days,
            "activities": dest.activities_pp * travellers,
        }
        sub = sum(c.values())
        c["emergency"] = round(sub * EMERGENCY_PCT)
        c["total"] = sub + c["emergency"]
        c["rooms"] = rooms
        c["per_person"] = round(c["total"] / travellers, 2)
        return c

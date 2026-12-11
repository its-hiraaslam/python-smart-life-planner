from utils.validators import non_negative

SCENARIOS = {
    "One-day road blockage": 1,
    "Two-day road blockage": 2,
    "Three-day road blockage": 3,
    "Snowfall-related delay": 2,
    "Landslide-related delay": 3,
    "Custom emergency situation": 0,
}


class DisruptionRecoveryPlanner:
    """SIMULATION only. No live road-status data is used or claimed."""

    def simulate(
        self,
        base,
        travellers,
        budget,
        extra_days,
        hotel_night=0,
        food_pp_day=0,
        transport=0,
        other=0,
        cheaper_hotel=None,
        deals=None,
    ):
        days = int(non_negative(extra_days, "Extra days"))
        hotel = non_negative(hotel_night, "Hotel cost")
        food_r = non_negative(food_pp_day, "Food cost")
        tr = non_negative(transport, "Transport")
        ot = non_negative(other, "Other expenses")
        acc, food = hotel * base["rooms"] * days, food_r * travellers * days
        add = acc + food + tr + ot
        new = base["total"] + add
        reserve = base["emergency"]
        rec = []
        real = [x for x in (deals or []) if x.get("verified") is True]
        for x in real:
            rec.append(
                f"Configured partner deal: {x['name']} - PKR {x['price_per_night']:,}/night, {x['discount_pct']}% discount"
            )
        if not real:
            rec.append(
                "No verified partner offers are configured; showing app-based alternatives only."
            )
        if cheaper_hotel is not None and hotel > cheaper_hotel >= 0 and days:
            rec.append(
                f"Move to a guest house at PKR {cheaper_hotel:,.0f}/night: saves PKR {(hotel - cheaper_hotel) * base['rooms'] * days:,.0f}"
            )
        if food:
            rec.append(
                f"Choose lower-cost local meals: a 25% cut saves about PKR {food * 0.25:,.0f}"
            )
        if base["activities"]:
            rec.append(f"Skip optional activities: frees up to PKR {base['activities']:,.0f}")
        rec.append(
            f"Emergency reserve PKR {reserve:,.0f}: "
            + (
                f"covers this (PKR {reserve - add:,.0f} left)"
                if add <= reserve
                else f"short by PKR {add - reserve:,.0f}"
            )
        )
        if new > budget:
            rec.append(
                f"Budget shortfall PKR {new - budget:,.0f}: apply savings above or raise the budget"
            )
        return {
            "simulated": True,
            "additional_accommodation": acc,
            "additional_food": food,
            "additional_transport": tr,
            "other": ot,
            "total_additional": add,
            "original_cost": base["total"],
            "updated_cost": new,
            "emergency_reserve": reserve,
            "reserve_sufficient": add <= reserve,
            "remaining": max(budget - new, 0),
            "shortage": max(new - budget, 0),
            "recommendations": rec,
        }

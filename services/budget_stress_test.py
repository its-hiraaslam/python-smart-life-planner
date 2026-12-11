from utils.validators import non_negative

RISK_MARGIN = 0.05  # remaining < 5% of budget => Budget at Risk
PRESET_NAMES = ["hotel", "food", "transport", "emergency", "duration", "roadblock", "custom"]


class BudgetStressTest:
    def run(
        self,
        base,
        budget,
        travellers,
        hotel_pct=0,
        food_pct=0,
        transport_pct=0,
        emergency=0,
        extra_days=0,
        custom=0,
        nightly_hotel=0,
        daily_food=0,
    ):
        h, f, t, em, xd, cu, nh, df = (
            non_negative(x, "Value")
            for x in (
                hotel_pct,
                food_pct,
                transport_pct,
                emergency,
                extra_days,
                custom,
                nightly_hotel,
                daily_food,
            )
        )
        add = (
            base["accommodation"] * h / 100
            + base["food"] * f / 100
            + base["transportation"] * t / 100
            + em
            + cu
            + xd * (nh * base["rooms"] + df * travellers)
        )
        new = base["total"] + add
        rem = budget - new
        status = (
            "Over Budget"
            if rem < 0
            else ("Budget at Risk" if rem < budget * RISK_MARGIN else "Safe Within Budget")
        )
        recs = (
            []
            if status == "Safe Within Budget"
            else [
                "Reduce optional activities",
                "Choose a cheaper stay or food plan",
                "Increase the budget or keep a larger reserve",
            ]
        )
        return {
            "original": base["total"],
            "additional": add,
            "updated": new,
            "remaining": max(rem, 0),
            "shortage": max(-rem, 0),
            "status": status,
            "exactly_within": rem == 0,
            "suggested_reserve": round(base["total"] * 0.15),
            "recommendations": recs,
        }

    def run_preset(
        self,
        base,
        budget,
        travellers,
        names,
        pct=20,
        days=2,
        emergency=5000,
        custom=0,
        nightly_hotel=0,
        daily_food=0,
    ):
        """Combine any predefined scenarios; unknown names are rejected."""
        bad = [n for n in names if n not in PRESET_NAMES]
        if bad:
            raise ValueError(f"Unknown scenario: {bad[0]}")
        k = dict(
            hotel_pct=pct if "hotel" in names else 0,
            food_pct=pct if "food" in names else 0,
            transport_pct=pct if "transport" in names else 0,
            emergency=emergency if "emergency" in names else 0,
            extra_days=days * (("duration" in names) + ("roadblock" in names)),
            custom=custom if "custom" in names else 0,
            nightly_hotel=nightly_hotel,
            daily_food=daily_food,
        )
        return self.run(base, budget, travellers, **k)

    def reset(self):
        return dict(hotel_pct=0, food_pct=0, transport_pct=0, emergency=0, extra_days=0, custom=0)

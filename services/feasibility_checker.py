class TripFeasibilityChecker:
    def check(self, total, budget):
        if total < budget:
            s = "Within Budget"
        elif total == budget:
            s = "Exactly Within Budget"
        else:
            s = "Over Budget"
        return {
            "status": s,
            "remaining": max(budget - total, 0),
            "shortage": max(total - budget, 0),
        }

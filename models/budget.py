from collections import Counter, defaultdict, deque
from models.expense import Expense, Summary
from utils.validators import positive_amount, non_negative

TYPES = {
    "Home & Kitchen": [
        "Grocery",
        "Electricity",
        "Gas",
        "Water",
        "Internet",
        "Rent",
        "Kitchen supplies",
        "Medical",
        "Transportation",
        "Emergency savings",
        "Other",
    ],
    "Personal Finance": [
        "Personal care",
        "Fitness",
        "Health",
        "Shopping",
        "Clothing",
        "Food",
        "Transportation",
        "Education",
        "Entertainment",
        "Investments & savings",
        "Other",
    ],
}


class MonthlyBudget:
    def __init__(self, month, btype, total):
        if btype not in TYPES:
            raise ValueError("Unknown budget type")
        self.month, self.btype, self.total = month, btype, positive_amount(total, "Monthly amount")
        self.planned = {c: 0.0 for c in TYPES[btype]}
        self.expenses = []
        self.history = deque(maxlen=10)

    def add_category(self, name, planned=0):
        name = name.strip()
        if not name:
            raise ValueError("Category name required")
        if name in self.planned:
            raise ValueError("Duplicate category")
        self.planned[name] = non_negative(planned, "Planned")

    def set_planned(self, name, amt):
        if name not in self.planned:
            raise ValueError("Unknown category")
        self.planned[name] = non_negative(amt, "Planned")

    def delete_category(self, name):
        if any(e.category == name for e in self.expenses):
            raise ValueError("Category has expenses")
        self.planned.pop(name)

    def add_expense(self, category, amount, description="", date=""):
        if category not in self.planned:
            raise ValueError("Unknown category")
        nid = max((e.id for e in self.expenses), default=0) + 1
        self.expenses.append(
            Expense(nid, category, positive_amount(amount, "Expense"), description, date)
        )
        self.history.append(f"added #{nid}")
        return nid

    def _find(self, eid):
        for e in self.expenses:
            if e.id == eid:
                return e
        raise ValueError(f"Expense {eid} not found")

    def update_expense(self, eid, amount):
        self._find(eid).amount = positive_amount(amount, "Expense")

    def delete_expense(self, eid):
        self.expenses.remove(self._find(eid))

    def by_category(self):
        g = defaultdict(list)
        for e in self.expenses:
            g[e.category].append(e)
        return dict(g)

    def actual_totals(self):
        c = Counter()
        for e in self.expenses:
            c[e.category] += e.amount
        return c

    def overspent(self):
        a = self.actual_totals()
        return [c for c, p in self.planned.items() if a[c] > p]

    def summary(self):
        pl, ac = sum(self.planned.values()), sum(e.amount for e in self.expenses)
        sav = self.total - ac
        return Summary(pl, ac, sav, sav, round(sav / self.total * 100, 2))

    def to_dict(self):
        return {
            "month": self.month,
            "type": self.btype,
            "total": self.total,
            "planned": self.planned,
            "expenses": [vars(e) for e in self.expenses],
        }

    @classmethod
    def from_dict(cls, d):
        b = cls(d["month"], d["type"], d["total"])
        b.planned = d["planned"]
        b.expenses = [Expense(**e) for e in d["expenses"]]
        return b

    def unallocated(self):
        return self.total - sum(self.planned.values())

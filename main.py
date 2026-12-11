"""Smart Life Planner - console application."""

import os, uuid, datetime
from collections import deque
from models.destination import Destination
from models.budget import MonthlyBudget, TYPES
from services.trip_planner import TripPlanner
from services.trip_optimizer import TripOptimizer
from services.disruption_recovery import DisruptionRecoveryPlanner, SCENARIOS
from services.budget_stress_test import BudgetStressTest, PRESET_NAMES
from services.budget_manager import MonthlyBudgetManager
from services.report_generator import ReportGenerator
from pdf.pdf_generator import PDFReportGenerator
from utils.data_manager import load_json, save_json
from utils.calculations import fmt_pkr, CATEGORY_MULT, TRANSPORT_MULT, ACCOMM_MULT

BASE = os.path.dirname(os.path.abspath(__file__))


def ask(prompt, fn=lambda s: s.strip()):
    while True:
        try:
            return fn(input(prompt))
        except ValueError as e:
            print("Error:", e)


def num(s, name="Value"):
    from utils.validators import non_negative

    return non_negative(s, name)


def pick(options, label, default=None):
    def f(s):
        s = s.strip() or (default or "")
        for o in options:
            if o.lower() == s.lower():
                return o
        raise ValueError(f"Choose one of: {', '.join(options)}")

    return ask(f"{label} ({'/'.join(options)}){' [' + default + ']' if default else ''}: ", f)


class App:
    def __init__(self, base=BASE):
        self.base = base
        P = self.P = lambda x: os.path.join(base, x)
        self.dev = load_json(
            P("config/developer.json"),
            {"developer_name": "N/A", "github_username": "N/A", "email": "N/A"},
        )
        raw = load_json(P("data/destinations.json"), {"destinations": []}).get("destinations", [])
        dests = []
        for d in raw:
            try:
                dests.append(Destination.from_dict(d))
            except ValueError as e:
                print("Skipping invalid destination:", e)
        self.tp = TripPlanner(dests)
        self.mgr = MonthlyBudgetManager(P("data/budgets.json"))
        self.budget = None
        self.deals = load_json(P("data/partner_deals.json"), {}).get("deals", [])
        self.recent = deque(maxlen=10)
        self.pdf = PDFReportGenerator(self.dev, P("reports"))
        self.last_disruption = None

    # ---------- trip ----------
    def show_plan(self, p):
        print("\n(All costs are ESTIMATES, not live prices)")
        for k in (
            "transportation",
            "accommodation",
            "food",
            "activities",
            "emergency",
            "total",
            "per_person",
        ):
            print(f"  {k:15}{fmt_pkr(p['costs'][k])}")
        print(
            f"  Rooms: {p['costs']['rooms']} | Status: {p['status']} | Remaining: {fmt_pkr(p['remaining'])} | Shortage: {fmt_pkr(p['shortage'])}"
        )

    def alternatives(self, p):
        t = p["trip"]
        r = TripOptimizer().alternatives(
            list(self.tp.dests.values()),
            self.tp.dests[t["destination"]],
            t["budget"],
            t["travellers"],
            t["days"],
            t["nights"],
            t["category"],
            t["transport"],
            t["accommodation"],
            t.get("dest_category", "Any"),
        )
        print(
            f"Minimum budget needed: {fmt_pkr(r['min_budget_needed'])} (increase by {fmt_pkr(r['increase_budget_by'])})"
        )
        for o in r["options"][:8]:
            print(
                f" - {o['option']}: {o['destination']}, {o['travellers']} people, {o['days']}d/{o['nights']}n, {o['category']}/{o['transport']}/{o['accommodation']} = {fmt_pkr(o['total'])}"
            )
        if not r["options"]:
            print(" No affordable alternative found. Increase the budget.")

    def new_plan(self):
        print("Destinations:", ", ".join(self.tp.dests))
        while True:
            a = [
                input(q)
                for q in (
                    "Budget PKR: ",
                    "Travellers: ",
                    "Days: ",
                    "Nights: ",
                    "Destination: ",
                    "Departure city: ",
                )
            ]
            cat = pick(list(CATEGORY_MULT), "Category", "Standard")
            tr = pick(list(TRANSPORT_MULT), "Transport", "Van")
            ac = pick(list(ACCOMM_MULT), "Accommodation", "Hotel")
            try:
                p = self.tp.plan(
                    a[0], a[1], a[2], a[3], a[4].strip().title(), cat, a[5] or "Lahore", tr, ac
                )
                break
            except ValueError as e:
                print("Error:", e)
        self.show_plan(p)
        if p["status"] == "Over Budget":
            self.alternatives(p)
        self.review(p)

    def review(self, p):
        self.tp.pending = p
        if input("Confirm this plan? (y/n): ").strip().lower() == "y":
            c = self.tp.confirm()
            trips = load_json(self.P("data/trips.json"), [])
            trips.append(c)
            save_json(self.P("data/trips.json"), trips)
            self.recent.append(f"Trip confirmed: {c['trip']['destination']}")
            print("Plan confirmed and saved. ID:", c["id"])
        else:
            self.tp.cancel()
            print("Not confirmed; previous confirmed plan unchanged.")

    def modify(self):
        if not self.tp.confirmed:
            return print("No confirmed plan yet.")
        print("Leave blank to keep the current value.")
        t = self.tp.confirmed["trip"]
        ch = {}
        for k in (
            "budget",
            "travellers",
            "days",
            "nights",
            "destination",
            "category",
            "transport",
            "accommodation",
            "departure",
        ):
            v = input(f"{k} [{t[k]}]: ").strip()
            if v:
                ch[k] = v.title() if k == "destination" else v
        try:
            p = self.tp.propose(**ch)
        except ValueError as e:
            return print("Error:", e)
        self.show_plan(p)
        print("Previous confirmed total:", fmt_pkr(self.tp.confirmed["costs"]["total"]))
        self.review(p)

    def need(self):
        if not self.tp.confirmed:
            print("Confirm a trip plan first.")
            return None
        return self.tp.confirmed

    def emergency(self):
        c = self.need()
        if not c:
            return
        names = list(SCENARIOS)
        [print(f"{i+1}. {n}") for i, n in enumerate(names)]
        n = names[
            ask(
                "Scenario: ",
                lambda s: (
                    int(s) - 1
                    if s.isdigit() and 1 <= int(s) <= 6
                    else (_ for _ in ()).throw(ValueError("Choose 1-6"))
                ),
            )
        ]
        days = ask("Extra days: ", num) if SCENARIOS[n] == 0 else SCENARIOS[n]
        hotel = ask("Extra hotel cost per night: ", num)
        food = ask("Extra food per person/day: ", num)
        tr = ask("Extra transport: ", num)
        ot = ask("Other emergency expenses: ", num)
        d = self.tp.dests[c["trip"]["destination"]]
        r = DisruptionRecoveryPlanner().simulate(
            c["costs"],
            c["trip"]["travellers"],
            c["trip"]["budget"],
            days,
            hotel,
            food,
            tr,
            ot,
            round(d.room_cost * CATEGORY_MULT["Budget"] * ACCOMM_MULT["Guest House"]),
            self.deals,
        )
        self.last_disruption = r
        print("SIMULATED scenario (not live road information)")
        for k in ("total_additional", "updated_cost", "remaining", "shortage"):
            print(f"  {k}: {fmt_pkr(r[k])}")
        [print(" -", x) for x in r["recommendations"]]

    def stress(self):
        c = self.need()
        if not c:
            return
        print("Scenarios:", ", ".join(PRESET_NAMES))
        names = [x.strip() for x in input("Choose (comma separated): ").split(",") if x.strip()]
        try:
            pct = num(input("Percentage increase [20]: ") or 20)
            days = num(input("Additional stay days [2]: ") or 2)
            em = num(input("Emergency amount [5000]: ") or 5000)
            cu = num(input("Custom expense [0]: ") or 0)
            r = BudgetStressTest().run_preset(
                c["costs"],
                c["trip"]["budget"],
                c["trip"]["travellers"],
                names,
                pct,
                days,
                em,
                cu,
                3000,
                1000,
            )
        except ValueError as e:
            return print("Error:", e)
        print(
            f"Original {fmt_pkr(r['original'])} | Extra {fmt_pkr(r['additional'])} | Updated {fmt_pkr(r['updated'])}\nRemaining {fmt_pkr(r['remaining'])} | Shortage {fmt_pkr(r['shortage'])} | {r['status']}{' (exactly within budget)' if r['exactly_within'] else ''}\nSuggested reserve {fmt_pkr(r['suggested_reserve'])}"
        )
        [print(" -", x) for x in r["recommendations"]]

    def trip_menu(self):
        items = {
            "1": ("New plan", self.new_plan),
            "2": (
                "View confirmed plan",
                lambda: self.tp.confirmed
                and (
                    self.show_plan(self.tp.confirmed),
                    print(*self.tp.itinerary(self.tp.confirmed), sep="\n"),
                )
                or print("No confirmed plan."),
            ),
            "3": ("Modify plan", self.modify),
            "4": ("Travel Emergency Support", self.emergency),
            "5": ("Budget Stress Test", self.stress),
            "6": ("Generate trip PDF", self.trip_pdf),
            "7": ("Back", None),
        }
        while True:
            [print(f"{k}. {v[0]}") for k, v in items.items()]
            ch = input("Trip> ").strip()
            if ch == "7":
                return
            items[ch][1]() if ch in items else print("Invalid option")

    def trip_pdf(self):
        c = self.need()
        if c and input("Generate PDF report? (y/n): ").lower() == "y":
            print("Saved:", self.pdf.trip_report(c, self.tp.itinerary(c), self.last_disruption))

    # ---------- budget ----------
    def need_budget(self):
        if not self.budget:
            print("Create or load a budget first.")
            return False
        return True

    def budget_menu(self):
        def create():
            month = ask(
                "Month (e.g. 2026-11): ",
                lambda s: s.strip() or (_ for _ in ()).throw(ValueError("Month required")),
            )
            btype = pick(list(TYPES), "Type")
            self.budget = ask("Total amount: ", lambda s: MonthlyBudget(month, btype, s))
            print("Budget created.")

        def cat():
            if self.need_budget():
                try:
                    self.budget.add_category(input("Category name: "), input("Planned amount: "))
                except ValueError as e:
                    print("Error:", e)

        def planned():
            if self.need_budget():
                try:
                    self.budget.set_planned(input("Category: "), input("New planned amount: "))
                except ValueError as e:
                    print("Error:", e)

        def dcat():
            if self.need_budget():
                try:
                    self.budget.delete_category(input("Category: "))
                except (ValueError, KeyError) as e:
                    print("Error:", e)

        def exp():
            if self.need_budget():
                try:
                    print(
                        "Expense ID",
                        self.budget.add_expense(
                            input("Category: "),
                            input("Amount: "),
                            input("Description: "),
                            input("Date: ") or str(datetime.date.today()),
                        ),
                    )
                except ValueError as e:
                    print("Error:", e)

        def upd():
            if self.need_budget():
                try:
                    self.budget.update_expense(int(input("Expense ID: ")), input("New amount: "))
                except ValueError as e:
                    print("Error:", e)

        def dele():
            if self.need_budget():
                try:
                    self.budget.delete_expense(int(input("Expense ID: ")))
                except ValueError as e:
                    print("Error:", e)

        def allx():
            if self.need_budget():
                [print(e) for e in self.budget.expenses] or None
                print("(none)" if not self.budget.expenses else "")

        def bycat():
            if self.need_budget():
                for c, es in self.budget.by_category().items():
                    print(c, fmt_pkr(sum(e.amount for e in es)), [e.id for e in es])

        def summ():
            if self.need_budget():
                s = self.budget.summary()
                print(
                    f"Planned {fmt_pkr(s.planned)} | Actual {fmt_pkr(s.actual)} | Remaining {fmt_pkr(s.remaining)} | Savings {fmt_pkr(s.savings)} ({s.savings_pct}%) | Unallocated {fmt_pkr(self.budget.unallocated())}\nOverspent: {', '.join(self.budget.overspent()) or 'None'}"
                )

        def save():
            if self.need_budget():
                try:
                    self.mgr.save(self.budget)
                except ValueError as e:
                    return print("Error:", e)
                self.recent.append(f"Budget saved: {self.budget.month}")
                print("Saved.")

        def load():
            allb = self.mgr.load_all()
            if not allb:
                return print("No saved budgets.")
            [print(i + 1, b.month, b.btype) for i, b in enumerate(allb)]
            i = input("Number: ")
            if i.isdigit() and 1 <= int(i) <= len(allb):
                self.budget = allb[int(i) - 1]
                print("Loaded.")
            else:
                print("Invalid choice")

        def pdf():
            if self.need_budget() and input("Generate PDF report? (y/n): ").lower() == "y":
                print("Saved:", self.pdf.budget_report(self.budget))

        def csvx():
            if self.need_budget():
                print(
                    "Saved:",
                    self.mgr.export_csv(
                        self.budget, self.P(f"reports/expenses_{uuid.uuid4().hex[:6]}.csv")
                    ),
                )

        items = {
            "1": ("Create budget", create),
            "2": ("Add category", cat),
            "3": ("Edit planned amount", planned),
            "4": ("Delete category", dcat),
            "5": ("Record expense", exp),
            "6": ("Edit expense", upd),
            "7": ("Delete expense", dele),
            "8": ("View all expenses", allx),
            "9": ("Category-wise expenses", bycat),
            "10": ("Summary", summ),
            "11": ("Save", save),
            "12": ("Load", load),
            "13": ("PDF report", pdf),
            "14": ("Export CSV", csvx),
            "0": ("Back", None),
        }
        while True:
            [print(f"{k}. {v[0]}") for k, v in items.items()]
            ch = input("Budget> ").strip()
            if ch == "0":
                return
            items[ch][1]() if ch in items else print("Invalid option")

    def run(self):
        while True:
            ch = input(
                "\n1. Pakistan Trip Planner\n2. Monthly Budget Manager\n3. View Previous Reports\n4. Developer Information\n5. Exit\n> "
            ).strip()
            if ch == "1":
                self.trip_menu()
            elif ch == "2":
                self.budget_menu()
            elif ch == "3":
                print(
                    *(ReportGenerator().list_reports(self.P("reports")) or ["No reports yet."]),
                    sep="\n",
                )
            elif ch == "4":
                print(self.dev)
            elif ch == "5":
                print("Goodbye!")
                return
            else:
                print("Invalid option")


def main(base=BASE):
    try:
        App(base).run()
    except (EOFError, KeyboardInterrupt):
        print("\nExiting.")


if __name__ == "__main__":
    main()

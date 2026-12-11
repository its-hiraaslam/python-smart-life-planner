"""Smart Life Planner - Flask web backend (uses the same services as main.py)."""

import os
from collections import deque
from flask import Flask, jsonify, request, render_template, send_from_directory
from models.destination import Destination
from models.budget import MonthlyBudget, TYPES
from services.trip_planner import TripPlanner
from services.trip_optimizer import TripOptimizer
from services.disruption_recovery import DisruptionRecoveryPlanner, SCENARIOS
from services.budget_stress_test import BudgetStressTest
from services.budget_manager import MonthlyBudgetManager
from services.report_generator import ReportGenerator
from pdf.pdf_generator import PDFReportGenerator
from utils.data_manager import load_json, save_json
from utils.calculations import CATEGORY_MULT, TRANSPORT_MULT, ACCOMM_MULT, DEST_CATEGORIES

B = os.path.dirname(os.path.abspath(__file__))


def create_app(base=B):
    app = Flask(
        __name__,
        template_folder=os.path.join(B, "templates"),
        static_folder=os.path.join(B, "static"),
    )
    P = lambda x: os.path.join(base, x)
    dests = []
    for d in load_json(P("data/destinations.json"), {"destinations": []}).get("destinations", []):
        try:
            dests.append(Destination.from_dict(d))
        except ValueError:
            continue
    tp = TripPlanner(dests)
    mgr = MonthlyBudgetManager(P("data/budgets.json"))
    cur = {"b": None, "dis": None}
    recent = deque(maxlen=8)
    trips = load_json(P("data/trips.json"), [])
    if trips and isinstance(trips[-1], dict) and "costs" in trips[-1]:
        tp.confirmed = trips[-1]
    dev = lambda: load_json(
        P("config/developer.json"),
        {"developer_name": "N/A", "github_username": "N/A", "email": "N/A"},
    )
    deals = lambda: load_json(P("data/partner_deals.json"), {}).get("deals", [])

    def guard(f):
        def w():
            try:
                return jsonify(f())
            except (ValueError, KeyError, TypeError) as e:
                return jsonify(error=str(e)), 400

        w.__name__ = f.__name__
        return w

    def J():
        return request.get_json(silent=True) or {}

    def need_trip():
        if not tp.confirmed:
            raise ValueError("Confirm a trip plan first")
        return tp.confirmed

    def need_b():
        if not cur["b"]:
            raise ValueError("Create or load a monthly budget first")
        return cur["b"]

    def mstate(b):
        s = b.summary()._asdict()
        act = b.actual_totals()
        return {
            **s,
            "month": b.month,
            "type": b.btype,
            "total": b.total,
            "planned": b.planned,
            "actual_by_category": dict(act),
            "overspent": b.overspent(),
            "unallocated": b.unallocated(),
            "expenses": [vars(e) for e in b.expenses],
        }

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/meta")
    def meta():
        return jsonify(
            note="All costs are estimates, not live prices.",
            destinations=[vars(x) for x in dests],
            scenarios=SCENARIOS,
            categories=list(CATEGORY_MULT),
            transports=list(TRANSPORT_MULT),
            accommodations=list(ACCOMM_MULT),
            dest_categories=DEST_CATEGORIES,
            types=TYPES,
        )

    @app.post("/api/plan")
    @guard
    def plan():
        j = J()
        p = tp.plan(
            j.get("budget"),
            j.get("travellers"),
            j.get("days"),
            j.get("nights"),
            j.get("destination"),
            j.get("category", "Standard"),
            j.get("departure", "Lahore"),
            j.get("transport", "Van"),
            j.get("accommodation", "Hotel"),
        )
        tp.pending = p
        p["itinerary"] = tp.itinerary(p)
        p["confirmed_total"] = tp.confirmed["costs"]["total"] if tp.confirmed else None
        if p["status"] == "Over Budget":
            t = p["trip"]
            p["alternatives"] = TripOptimizer().alternatives(
                dests,
                tp.dests[t["destination"]],
                t["budget"],
                t["travellers"],
                t["days"],
                t["nights"],
                t["category"],
                t["transport"],
                t["accommodation"],
                j.get("dest_category", "Any"),
            )
        return p

    @app.post("/api/confirm")
    @guard
    def confirm():
        c = tp.confirm()
        t = load_json(P("data/trips.json"), [])
        t.append(c)
        save_json(P("data/trips.json"), t)
        recent.appendleft(f"Trip confirmed: {c['trip']['destination']} ({c['id']})")
        return c

    @app.post("/api/cancel")
    @guard
    def cancel():
        tp.cancel()
        recent.appendleft("Trip change cancelled")
        return {
            "cancelled": True,
            "confirmed_total": tp.confirmed["costs"]["total"] if tp.confirmed else None,
        }

    @app.get("/api/confirmed")
    @guard
    def confirmed():
        c = need_trip()
        d = tp.dests[c["trip"]["destination"]]
        t = c["trip"]
        return {
            **c,
            "itinerary": tp.itinerary(c),
            "defaults": {
                "hotel": round(
                    d.room_cost * CATEGORY_MULT[t["category"]] * ACCOMM_MULT[t["accommodation"]]
                ),
                "food": round(d.food_pp * CATEGORY_MULT[t["category"]]),
                "cheaper_hotel": round(
                    d.room_cost * CATEGORY_MULT["Budget"] * ACCOMM_MULT["Guest House"]
                ),
            },
        }

    @app.post("/api/disruption")
    @guard
    def disruption():
        j = J()
        c = need_trip()
        t = c["trip"]
        d = tp.dests[t["destination"]]
        r = DisruptionRecoveryPlanner().simulate(
            c["costs"],
            t["travellers"],
            t["budget"],
            j.get("days", 0),
            j.get("hotel", 0),
            j.get("food", 0),
            j.get("transport", 0),
            j.get("other", 0),
            round(d.room_cost * CATEGORY_MULT["Budget"] * ACCOMM_MULT["Guest House"]),
            deals(),
        )
        cur["dis"] = r
        recent.appendleft(f"Emergency simulation: +PKR {r['total_additional']:,.0f}")
        return r

    @app.post("/api/stress")
    @guard
    def stress():
        j = J()
        c = need_trip()
        t = c["trip"]
        r = BudgetStressTest().run_preset(
            c["costs"],
            t["budget"],
            t["travellers"],
            j.get("names", []),
            j.get("pct", 20),
            j.get("days", 2),
            j.get("emergency", 5000),
            j.get("custom", 0),
            j.get("hotel", 0),
            j.get("food", 0),
        )
        recent.appendleft(f"Stress test: {r['status']}")
        return r

    # ----- monthly budget (stateful) -----
    @app.get("/api/month")
    @guard
    def month_get():
        return mstate(need_b())

    @app.post("/api/month/create")
    @guard
    def month_create():
        j = J()
        cur["b"] = MonthlyBudget(
            str(j.get("month", "")).strip() or (_ for _ in ()).throw(ValueError("Month required")),
            j.get("type", ""),
            j.get("total"),
        )
        recent.appendleft(f"Budget created: {cur['b'].month}")
        return mstate(cur["b"])

    @app.post("/api/month/category")
    @guard
    def month_cat():
        b = need_b()
        j = J()
        a = j.get("action")
        if a == "add":
            b.add_category(j.get("name", ""), j.get("planned", 0))
        elif a == "edit":
            b.set_planned(j.get("name"), j.get("planned"))
        elif a == "delete":
            b.delete_category(j.get("name"))
        else:
            raise ValueError("Unknown action")
        return mstate(b)

    @app.post("/api/month/expense")
    @guard
    def month_exp():
        b = need_b()
        j = J()
        a = j.get("action")
        if a == "add":
            b.add_expense(
                j.get("category"), j.get("amount"), j.get("description", ""), j.get("date", "")
            )
        elif a == "edit":
            b.update_expense(int(j.get("id")), j.get("amount"))
        elif a == "delete":
            b.delete_expense(int(j.get("id")))
        else:
            raise ValueError("Unknown action")
        return mstate(b)

    @app.post("/api/month/save")
    @guard
    def month_save():
        b = need_b()
        mgr.save(b)
        recent.appendleft(f"Budget saved: {b.month}")
        return {"saved": True}

    @app.get("/api/month/list")
    def month_list():
        return jsonify([{"month": b.month, "type": b.btype} for b in mgr.load_all()])

    @app.post("/api/month/load")
    @guard
    def month_load():
        j = J()
        for b in mgr.load_all():
            if b.month == j.get("month") and b.btype == j.get("type"):
                cur["b"] = b
                return mstate(b)
        raise ValueError("Saved budget not found")

    # ----- reports -----
    @app.post("/api/pdf/trip")
    @guard
    def pdf_trip():
        c = need_trip()
        f = os.path.basename(
            PDFReportGenerator(dev(), P("reports")).trip_report(c, tp.itinerary(c), cur["dis"])
        )
        recent.appendleft(f"PDF generated: {f}")
        return {"file": f}

    @app.post("/api/pdf/budget")
    @guard
    def pdf_budget():
        f = os.path.basename(PDFReportGenerator(dev(), P("reports")).budget_report(need_b()))
        recent.appendleft(f"PDF generated: {f}")
        return {"file": f}

    @app.get("/api/reports")
    def reports():
        return jsonify(
            reports=ReportGenerator().list_reports(P("reports")),
            trips=load_json(P("data/trips.json"), []),
        )

    @app.get("/reports/<path:name>")
    def dl(name):
        return send_from_directory(P("reports"), name, as_attachment=True)

    @app.get("/api/developer")
    def devi():
        return jsonify(dev())

    @app.get("/api/dashboard")
    def dashboard():
        c = tp.confirmed
        b = cur["b"] or (mgr.load_all() or [None])[-1]
        out = {
            "planned_trips": len(load_json(P("data/trips.json"), [])),
            "recent": list(recent),
            "trip": None,
            "month": None,
        }
        if c:
            t, k, d = c["trip"], c["costs"], tp.dests[c["trip"]["destination"]]
            per_day = (
                round(d.room_cost * CATEGORY_MULT[t["category"]] * ACCOMM_MULT[t["accommodation"]])
                * k["rooms"]
                + round(d.food_pp * CATEGORY_MULT[t["category"]]) * t["travellers"]
            )
            out["trip"] = {
                "destination": t["destination"],
                "budget": t["budget"],
                "total": k["total"],
                "remaining": c["remaining"],
                "shortage": c["shortage"],
                "reserve": k["emergency"],
                "reserve_days": int(k["emergency"] // per_day) if per_day else 0,
                "breakdown": {
                    x: k[x]
                    for x in ("transportation", "accommodation", "food", "activities", "emergency")
                },
            }
        if b:
            s = b.summary()
            out["month"] = {
                "month": b.month,
                "actual": s.actual,
                "savings": s.savings,
                "pct": s.savings_pct,
            }
        return jsonify(out)

    return app


if __name__ == "__main__":
    create_app().run(debug=False)

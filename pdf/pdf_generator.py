import os, uuid, datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from utils.calculations import fmt_pkr


class PDFReportGenerator:
    def __init__(self, dev, out_dir="reports"):
        self.dev, self.out = dev, out_dir

    def _footer(self, c, doc):
        c.setFont("Helvetica", 8)
        c.drawString(
            40,
            25,
            f"{self.dev.get('developer_name', 'N/A')} | GitHub: {self.dev.get('github_username', 'N/A')} | {self.dev.get('email', 'N/A')}",
        )
        c.drawRightString(555, 25, f"Page {doc.page}")

    def _table(self, rows, head=False):
        t = Table(rows, hAlign="LEFT")
        st = [("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("FONTSIZE", (0, 0), (-1, -1), 9)]
        if head:
            st += [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1b4b8a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ]
        t.setStyle(TableStyle(st))
        return t

    def _build(self, prefix, title, story_items):
        os.makedirs(self.out, exist_ok=True)
        rid = uuid.uuid4().hex[:8]
        path = os.path.join(self.out, f"{prefix}_{rid}.pdf")
        s = getSampleStyleSheet()
        story = [
            Paragraph("Smart Life Planner", s["Title"]),
            Paragraph(title, s["Heading2"]),
            Paragraph(f"Report ID: {rid} | Generated: {datetime.date.today()}", s["Normal"]),
            Spacer(1, 10),
        ]
        for it in story_items:
            story.append(Paragraph(it, s["Normal"]) if isinstance(it, str) else it)
        SimpleDocTemplate(path, pagesize=A4, pageCompression=0).build(
            story, onFirstPage=self._footer, onLaterPages=self._footer
        )
        return path

    def trip_report(self, plan, itinerary, disruption=None):
        if not plan:
            raise ValueError("Confirm a trip plan before generating a PDF")
        c, t = plan["costs"], plan["trip"]
        rows = [
            ["Destination", t["destination"]],
            ["Departure city", t["departure"]],
            ["Travellers", t["travellers"]],
            ["Days / Nights", f"{t['days']} / {t['nights']}"],
            ["Travel category", t["category"]],
            ["Transportation", t["transport"]],
            ["Accommodation", t["accommodation"]],
        ]
        rows += [
            [k.title(), fmt_pkr(c[k])]
            for k in ("transportation", "accommodation", "food", "activities", "emergency", "total")
        ]
        rows += [
            ["Cost per person", fmt_pkr(c["per_person"])],
            ["Available budget", fmt_pkr(t["budget"])],
            ["Remaining balance", fmt_pkr(plan["remaining"])],
            ["Shortage", fmt_pkr(plan["shortage"])],
            ["Feasibility status", plan["status"]],
        ]
        items = [
            "Costs are estimates, not guaranteed market prices.",
            self._table(rows),
            Spacer(1, 8),
            "<b>Day-wise itinerary</b>",
        ] + list(itinerary)
        if disruption:
            d = disruption
            items += [
                Spacer(1, 8),
                "<b>Travel Emergency Support (SIMULATED, not live road data)</b>",
                self._table(
                    [
                        ["Additional cost", fmt_pkr(d["total_additional"])],
                        ["Updated trip cost", fmt_pkr(d["updated_cost"])],
                        ["Remaining", fmt_pkr(d["remaining"])],
                        ["Shortage", fmt_pkr(d["shortage"])],
                    ]
                ),
            ]
        return self._build("trip", "Pakistan Trip Plan", items)

    def budget_report(self, b):
        sm = b.summary()
        act = b.actual_totals()
        rows = [["Category", "Planned", "Actual", "Difference"]] + [
            [c, fmt_pkr(p), fmt_pkr(act[c]), fmt_pkr(p - act[c])] for c, p in b.planned.items()
        ]
        rows += [
            ["TOTAL", fmt_pkr(sm.planned), fmt_pkr(sm.actual), fmt_pkr(sm.planned - sm.actual)]
        ]
        items = [
            f"Month: {b.month} | Budget type: {b.btype} | Total available: {fmt_pkr(b.total)}",
            self._table(rows, True),
            Spacer(1, 8),
            f"Remaining balance: {fmt_pkr(sm.remaining)} | Savings: {fmt_pkr(sm.savings)} ({sm.savings_pct}%) | Unallocated: {fmt_pkr(b.unallocated())}",
            "Overspent categories: " + (", ".join(b.overspent()) or "None"),
        ]
        return self._build("budget", f"Monthly Financial Report - {b.month}", items)

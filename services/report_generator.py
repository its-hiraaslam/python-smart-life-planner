import os


class ReportGenerator:
    def list_reports(self, d="reports"):
        return sorted(f for f in os.listdir(d) if f.endswith(".pdf")) if os.path.isdir(d) else []

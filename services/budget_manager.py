import csv, json, os
from models.budget import MonthlyBudget
from utils.data_manager import load_json, save_json


class MonthlyBudgetManager:
    def __init__(self, path="data/budgets.json"):
        self.path = path

    def _read_for_save(self):
        if not os.path.exists(self.path):
            return []
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, list) or not all(isinstance(x, dict) for x in data):
                raise ValueError("not a list of budgets")
        except (OSError, ValueError) as e:
            raise ValueError(
                f"Cannot read {self.path}, so nothing was saved and the file is unchanged. Fix or rename it first. ({e})"
            ) from e
        return data

    def save(self, b):
        data = [
            x
            for x in self._read_for_save()
            if not (x.get("month") == b.month and x.get("type") == b.btype)
        ]
        save_json(self.path, data + [b.to_dict()])

    def load_all(self):
        out = []
        for x in load_json(self.path, []):
            try:
                out.append(MonthlyBudget.from_dict(x))
            except (KeyError, ValueError, TypeError):
                continue  # skip corrupted records
        return out

    def export_csv(self, b, path):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["id", "category", "amount", "description", "date"])
            for e in b.expenses:
                w.writerow([e.id, e.category, e.amount, e.description, e.date])
        return path

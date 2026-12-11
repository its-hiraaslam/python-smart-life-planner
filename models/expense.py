from dataclasses import dataclass
from collections import namedtuple


@dataclass
class Expense:
    id: int
    category: str
    amount: float
    description: str = ""
    date: str = ""


Summary = namedtuple("Summary", "planned actual remaining savings savings_pct")

from dataclasses import dataclass, asdict


@dataclass
class Trip:
    budget: float
    travellers: int
    days: int
    nights: int
    destination: str
    category: str = "Standard"
    departure: str = "Lahore"
    transport: str = "Van"
    accommodation: str = "Hotel"

    def to_dict(self):
        return asdict(self)

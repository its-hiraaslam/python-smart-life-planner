from dataclasses import dataclass


@dataclass(frozen=True)
class Destination:
    name: str
    region: str
    category: str
    transport_pp: int
    room_cost: int
    food_pp: int
    activities_pp: int
    room_capacity: int

    def __post_init__(self):
        for f in ("transport_pp", "room_cost", "food_pp", "activities_pp"):
            if not isinstance(getattr(self, f), (int, float)) or getattr(self, f) < 0:
                raise ValueError(f"Invalid cost: {f}")
        if not isinstance(self.room_capacity, int) or self.room_capacity < 1:
            raise ValueError("Invalid room capacity")

    @classmethod
    def from_dict(cls, d):
        try:
            return cls(**{k: d[k] for k in cls.__dataclass_fields__})
        except KeyError as e:
            raise ValueError(f"Destination missing field {e}")

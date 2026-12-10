"""Room base class with Classroom and Lab subclasses."""

from dataclasses import dataclass, field

from utils import validators as v


@dataclass(frozen=True)
class Room:
    id: str
    capacity: int
    room_type: str = field(init=False, default="")

    def __post_init__(self):
        object.__setattr__(self, "id", v.require_match(self.id, r"[A-Z]\d{3}", "Room ID", "R101"))
        object.__setattr__(self, "capacity", v.require_int(self.capacity, "Capacity", 1, 500))

    @staticmethod
    def create(id, capacity, room_type):
        """Build the right subclass for the given room type."""
        classes = {"classroom": Classroom, "lab": Lab}
        return classes[v.require_choice(room_type, tuple(classes), "Room type")](id, capacity)


@dataclass(frozen=True)
class Classroom(Room):
    room_type: str = field(init=False, default="classroom")


@dataclass(frozen=True)
class Lab(Room):
    room_type: str = field(init=False, default="lab")

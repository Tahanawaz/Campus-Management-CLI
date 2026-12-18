"""A one-off room reservation."""

from dataclasses import dataclass

from models.time_slot import TimeSlot
from utils import validators as v


@dataclass(frozen=True)
class Booking:
    id: int | None
    room_id: str
    day: str
    start: str
    end: str
    booked_by: str
    purpose: str
    attendees: int

    def __post_init__(self):
        clean = {
            "room_id": v.require_match(self.room_id, r"[A-Z]\d{3}", "Room ID", "R101"),
            "booked_by": v.require_text(self.booked_by, "Booked by"),
            "purpose": v.require_text(self.purpose, "Purpose"),
            "attendees": v.require_int(self.attendees, "Attendees", 1, 500),
        }
        slot = TimeSlot(self.day, self.start, self.end)
        clean.update(day=slot.day, start=slot.start, end=slot.end)
        for field, value in clean.items():
            object.__setattr__(self, field, value)

    @property
    def slot(self):
        return TimeSlot(self.day, self.start, self.end)

    @property
    def time(self):
        return f"{self.start}-{self.end}"

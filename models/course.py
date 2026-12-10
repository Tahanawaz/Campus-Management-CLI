"""Course model."""

from dataclasses import dataclass

from utils import validators as v

ROOM_TYPES = ("classroom", "lab")


@dataclass(frozen=True)
class Course:
    code: str
    title: str
    credit_hours: int
    capacity: int
    room_type: str = "classroom"
    faculty_id: str | None = None

    def __post_init__(self):
        clean = {
            "code": v.require_match(self.code, r"[A-Z]{2,4}\d{3}", "Course code", "CS101"),
            "title": v.require_text(self.title, "Title"),
            "credit_hours": v.require_int(self.credit_hours, "Credit hours", 1, 4),
            "capacity": v.require_int(self.capacity, "Capacity", 1, 500),
            "room_type": v.require_choice(self.room_type, ROOM_TYPES, "Room type"),
        }
        if self.faculty_id:
            clean["faculty_id"] = v.require_match(self.faculty_id, r"F\d{3}", "Faculty ID", "F001")
        for field, value in clean.items():
            object.__setattr__(self, field, value)

"""One class in the timetable: a course taught in a room at a time slot."""

from dataclasses import dataclass

from models.time_slot import TimeSlot


@dataclass(frozen=True)
class ScheduledClass:
    id: int
    course_code: str
    room_id: str
    day: str
    start: str
    end: str
    faculty_id: str | None
    teacher_name: str | None = None  # for display; the ID is kept for conflict checks

    @property
    def slot(self):
        return TimeSlot(self.day, self.start, self.end)

    @property
    def time(self):
        return f"{self.start}-{self.end}"

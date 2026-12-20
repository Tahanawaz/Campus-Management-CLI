"""Time slot used by the timetable and booking modules."""

from dataclasses import dataclass
from datetime import datetime

from utils.exceptions import ValidationError

DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def parse_time(value):
    try:
        return datetime.strptime(str(value).strip(), "%H:%M").strftime("%H:%M")
    except ValueError:
        raise ValidationError(f"Invalid time: '{value}' (use HH:MM, e.g. 09:30).") from None


@dataclass(frozen=True)
class TimeSlot:
    day: str
    start: str
    end: str

    def __post_init__(self):
        day = str(self.day).strip().capitalize()
        if day not in DAYS:
            raise ValidationError(f"Day must be one of: {', '.join(DAYS)}.")
        start, end = parse_time(self.start), parse_time(self.end)
        if start >= end:
            raise ValidationError("Start time must be before end time.")
        for field, value in (("day", day), ("start", start), ("end", end)):
            object.__setattr__(self, field, value)

    @property
    def minutes(self):
        """Length of the slot in minutes."""
        start_h, start_m = map(int, self.start.split(":"))
        end_h, end_m = map(int, self.end.split(":"))
        return (end_h * 60 + end_m) - (start_h * 60 + start_m)

    def overlaps(self, other):
        """True if both slots share any time. Back-to-back slots do not overlap."""
        return self.day == other.day and self.start < other.end and other.start < self.end

    def __str__(self):
        return f"{self.day} {self.start}-{self.end}"

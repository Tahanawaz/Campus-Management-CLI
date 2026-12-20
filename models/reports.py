"""Row models and the Report container used by the report service."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Report:
    name: str          # short file-friendly name, e.g. "attendance_CS101"
    title: str
    columns: list      # [(attribute, header)]
    rows: list
    footer: tuple = ()


@dataclass(frozen=True)
class StudentCourseRow:
    course_code: str
    title: str
    present: int
    total: int
    attendance: float | None
    marks: float | None
    grade: str


@dataclass(frozen=True)
class ResultRow:
    rank: int
    student_id: str
    name: str
    marks: float
    grade: str


@dataclass(frozen=True)
class EnrollmentRow:
    course_code: str
    title: str
    faculty_id: str | None
    enrolled: int
    capacity: int

    @property
    def seats_left(self):
        return self.capacity - self.enrolled

    @property
    def status(self):
        if self.enrolled == 0:
            return "EMPTY"
        return "FULL" if self.seats_left <= 0 else "OPEN"


@dataclass(frozen=True)
class RoomUsageRow:
    room_id: str
    room_type: str
    capacity: int
    classes: int
    bookings: int
    hours: float

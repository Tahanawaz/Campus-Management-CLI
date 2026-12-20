"""Grade scale, attendance rule and the result/attendance row models."""

from dataclasses import dataclass

SHORT_ATTENDANCE_BELOW = 75.0

GRADE_SCALE = ((85, "A"), (75, "B"), (65, "C"), (50, "D"))


def grade_for(marks):
    """Letter grade for marks out of 100."""
    for minimum, grade in GRADE_SCALE:
        if marks >= minimum:
            return grade
    return "F"


def attendance_percentage(present, total):
    """Percentage rounded to one decimal; None when no classes were held."""
    if total == 0:
        return None
    return round(present / total * 100, 1)


@dataclass(frozen=True)
class AttendanceRow:
    student_id: str
    name: str
    present: int
    total: int

    @property
    def percentage(self):
        return attendance_percentage(self.present, self.total)

    @property
    def status(self):
        if self.percentage is None:
            return "-"
        return "SHORT" if self.percentage < SHORT_ATTENDANCE_BELOW else "OK"


@dataclass(frozen=True)
class Result:
    student_id: str
    name: str
    course_code: str
    marks: float

    @property
    def grade(self):
        return grade_for(self.marks)

"""Record attendance per class and report attendance percentages."""

from models.grading import SHORT_ATTENDANCE_BELOW, AttendanceRow
from storage.repository import course_repository, student_repository
from utils import validators as v
from utils.exceptions import NotFoundError, ValidationError


class AttendanceService:
    def __init__(self, connection, enrollments):
        self._db = connection
        self._enrollments = enrollments
        self._courses = course_repository(connection)
        self._students = student_repository(connection)

    def mark_class(self, course_code, class_date, absent_ids=()):
        """Mark everyone enrolled present except `absent_ids`. Re-marking a date updates it.

        Returns (present_count, absent_count)."""
        code = self._courses.get(course_code).code
        class_date = v.require_date(class_date, "Class date")
        enrolled = [student.id for student in self._enrollments.students_in(code)]
        if not enrolled:
            raise NotFoundError(f"No students are enrolled in {code}.")
        absent = {value.strip().upper() for value in absent_ids if value.strip()}
        unknown = sorted(absent - set(enrolled))
        if unknown:
            raise ValidationError(f"Not enrolled in {code}: {', '.join(unknown)}.")
        with self._db:
            self._db.executemany(
                "INSERT OR REPLACE INTO attendance (course_code, student_id, class_date, present) "
                "VALUES (?, ?, ?, ?)",
                [(code, sid, class_date, 0 if sid in absent else 1) for sid in enrolled],
            )
        return len(enrolled) - len(absent), len(absent)

    def summary(self, student_id, course_code):
        """Attendance of one enrolled student in one course. Counts only the classes
        that were recorded for that student."""
        student = self._students.get(student_id)
        code = self._courses.get(course_code).code
        if student.id not in [s.id for s in self._enrollments.students_in(code)]:
            raise NotFoundError(f"{student.id} is not enrolled in {code}.")
        return self._row(student, code)

    def course_summary(self, course_code):
        code = self._courses.get(course_code).code
        return [self._row(student, code) for student in self._enrollments.students_in(code)]

    def short_attendance(self, course_code):
        return [row for row in self.course_summary(course_code)
                if row.percentage is not None and row.percentage < SHORT_ATTENDANCE_BELOW]

    def _row(self, student, code):
        record = self._db.execute(
            "SELECT COALESCE(SUM(present), 0) AS present, COUNT(*) AS total "
            "FROM attendance WHERE course_code = ? AND student_id = ?",
            (code, student.id),
        ).fetchone()
        return AttendanceRow(student.id, student.name, record["present"], record["total"])

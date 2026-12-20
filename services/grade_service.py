"""Store marks and report results with letter grades."""

from models.grading import Result
from storage.repository import course_repository, student_repository
from utils import validators as v
from utils.exceptions import NotFoundError


class GradeService:
    def __init__(self, connection, enrollments):
        self._db = connection
        self._enrollments = enrollments
        self._courses = course_repository(connection)
        self._students = student_repository(connection)

    def set_marks(self, student_id, course_code, marks):
        """Save (or update) marks out of 100 for an enrolled student."""
        student = self._students.get(student_id)
        code = self._courses.get(course_code).code
        marks = v.require_number(marks, "Marks", 0, 100)
        if student.id not in [s.id for s in self._enrollments.students_in(code)]:
            raise NotFoundError(f"{student.id} is not enrolled in {code}.")
        with self._db:
            self._db.execute(
                "INSERT OR REPLACE INTO marks (course_code, student_id, marks) VALUES (?, ?, ?)",
                (code, student.id, marks),
            )
        return Result(student.id, student.name, code, marks)

    def student_results(self, student_id):
        student = self._students.get(student_id)
        rows = self._db.execute(
            "SELECT course_code, marks FROM marks WHERE student_id = ? ORDER BY course_code",
            (student.id,),
        ).fetchall()
        return [Result(student.id, student.name, r["course_code"], r["marks"]) for r in rows]

    def course_results(self, course_code):
        code = self._courses.get(course_code).code
        rows = self._db.execute(
            "SELECT s.id, s.name, m.marks FROM marks m JOIN students s ON s.id = m.student_id "
            "WHERE m.course_code = ? ORDER BY m.marks DESC, s.id",
            (code,),
        ).fetchall()
        return [Result(r["id"], r["name"], code, r["marks"]) for r in rows]

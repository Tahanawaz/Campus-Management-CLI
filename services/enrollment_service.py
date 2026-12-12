"""Enroll students in courses, with duplicate and capacity checks."""

from storage.repository import course_repository, student_repository
from utils.exceptions import CapacityError, DuplicateRecordError, NotFoundError


class EnrollmentService:
    def __init__(self, connection):
        self._db = connection
        self._students = student_repository(connection)
        self._courses = course_repository(connection)

    def enroll(self, student_id, course_code):
        student = self._students.get(student_id)
        course = self._courses.get(course_code)
        enrolled = [s.id for s in self.students_in(course.code)]
        if student.id in enrolled:
            raise DuplicateRecordError(f"{student.id} is already enrolled in {course.code}.")
        if len(enrolled) >= course.capacity:
            raise CapacityError(f"{course.code} is full ({course.capacity} seats).")
        with self._db:
            self._db.execute(
                "INSERT INTO enrollments (student_id, course_code) VALUES (?, ?)",
                (student.id, course.code),
            )

    def drop(self, student_id, course_code):
        student = self._students.get(student_id)
        course = self._courses.get(course_code)
        with self._db:
            cursor = self._db.execute(
                "DELETE FROM enrollments WHERE student_id = ? AND course_code = ?",
                (student.id, course.code),
            )
        if cursor.rowcount == 0:
            raise NotFoundError(f"{student.id} is not enrolled in {course.code}.")

    def students_in(self, course_code):
        code = self._courses.get(course_code).code
        rows = self._db.execute(
            "SELECT student_id FROM enrollments WHERE course_code = ? ORDER BY student_id", (code,)
        ).fetchall()
        return [self._students.get(row["student_id"]) for row in rows]

    def courses_of(self, student_id):
        key = self._students.get(student_id).id
        rows = self._db.execute(
            "SELECT course_code FROM enrollments WHERE student_id = ? ORDER BY course_code", (key,)
        ).fetchall()
        return [self._courses.get(row["course_code"]) for row in rows]

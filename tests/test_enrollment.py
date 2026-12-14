import unittest

from services.course_service import CourseService
from services.enrollment_service import EnrollmentService
from storage.database import connect
from storage.repository import course_repository, faculty_repository, student_repository
from models.person import Student
from utils.exceptions import CapacityError, DuplicateRecordError, NotFoundError


class EnrollmentTests(unittest.TestCase):
    def setUp(self):
        db = connect(":memory:")
        self.addCleanup(db.close)
        self.students = student_repository(db)
        for number in (1, 2, 3):
            self.students.add(Student(f"S00{number}", "Ali", "a@uni.edu", "BSSE", 3))
        self.enrollments = EnrollmentService(db)
        self.courses = CourseService(course_repository(db), self.enrollments, faculty_repository(db))
        self.courses.add(code="CS101", title="Programming", credit_hours=3, capacity=2)

    def test_enroll_and_list(self):
        self.enrollments.enroll("s001", "cs101")
        self.assertEqual([s.id for s in self.enrollments.students_in("CS101")], ["S001"])
        self.assertEqual([c.code for c in self.enrollments.courses_of("S001")], ["CS101"])

    def test_duplicate_and_full_course(self):
        self.enrollments.enroll("S001", "CS101")
        with self.assertRaises(DuplicateRecordError):
            self.enrollments.enroll("S001", "CS101")
        self.enrollments.enroll("S002", "CS101")
        with self.assertRaises(CapacityError):
            self.enrollments.enroll("S003", "CS101")

    def test_unknown_student_or_course(self):
        with self.assertRaises(NotFoundError):
            self.enrollments.enroll("S999", "CS101")
        with self.assertRaises(NotFoundError):
            self.enrollments.enroll("S001", "CS999")

    def test_drop(self):
        self.enrollments.enroll("S001", "CS101")
        self.enrollments.drop("S001", "CS101")
        with self.assertRaises(NotFoundError):
            self.enrollments.drop("S001", "CS101")

    def test_capacity_cannot_go_below_enrolled(self):
        self.enrollments.enroll("S001", "CS101")
        self.enrollments.enroll("S002", "CS101")
        with self.assertRaises(CapacityError):
            self.courses.update("CS101", capacity=1)

    def test_removing_student_or_course_removes_enrollment(self):
        self.enrollments.enroll("S001", "CS101")
        self.students.delete("S001")
        self.assertEqual(self.enrollments.students_in("CS101"), [])
        self.enrollments.enroll("S002", "CS101")
        self.courses.remove("CS101")
        self.assertEqual(self.enrollments.courses_of("S002"), [])


if __name__ == "__main__":
    unittest.main()

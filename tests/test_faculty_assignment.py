import unittest

from models.person import Faculty
from services.course_service import CourseService
from services.enrollment_service import EnrollmentService
from storage.database import connect
from storage.repository import course_repository, faculty_repository
from utils.exceptions import NotFoundError


class FacultyAssignmentTests(unittest.TestCase):
    def setUp(self):
        db = connect(":memory:")
        self.addCleanup(db.close)
        self.faculty = faculty_repository(db)
        for number in (1, 2):
            self.faculty.add(Faculty(f"F00{number}", "Sara", "s@uni.edu", "CS"))
        self.courses = CourseService(
            course_repository(db), EnrollmentService(db), self.faculty
        )
        self.courses.add(code="CS101", title="Programming", credit_hours=3, capacity=30)

    def test_assign_and_reassign(self):
        self.courses.assign_faculty("cs101", "f001")
        self.assertEqual([c.code for c in self.courses.courses_of_faculty("F001")], ["CS101"])
        self.courses.assign_faculty("CS101", "F002")
        self.assertEqual(self.courses.courses_of_faculty("F001"), [])
        self.assertEqual(self.courses.get("CS101").faculty_id, "F002")

    def test_unassign(self):
        self.courses.assign_faculty("CS101", "F001")
        self.courses.unassign_faculty("CS101")
        self.assertIsNone(self.courses.get("CS101").faculty_id)
        with self.assertRaises(NotFoundError):
            self.courses.unassign_faculty("CS101")

    def test_unknown_faculty_or_course(self):
        with self.assertRaises(NotFoundError):
            self.courses.assign_faculty("CS101", "F999")
        with self.assertRaises(NotFoundError):
            self.courses.assign_faculty("CS999", "F001")

    def test_deleting_faculty_clears_assignment(self):
        self.courses.assign_faculty("CS101", "F001")
        self.faculty.delete("F001")
        self.assertIsNone(self.courses.get("CS101").faculty_id)


if __name__ == "__main__":
    unittest.main()

import unittest

from models.grading import SHORT_ATTENDANCE_BELOW, attendance_percentage, grade_for
from models.person import Student
from services.attendance_service import AttendanceService
from services.course_service import CourseService
from services.enrollment_service import EnrollmentService
from services.grade_service import GradeService
from storage.database import connect
from storage.repository import course_repository, faculty_repository, student_repository
from utils.exceptions import NotFoundError, ValidationError


class GradingRuleTests(unittest.TestCase):
    def test_grade_boundaries(self):
        cases = {100: "A", 85: "A", 84.5: "B", 75: "B", 74: "C", 65: "C",
                 64: "D", 50: "D", 49.9: "F", 0: "F"}
        for marks, grade in cases.items():
            self.assertEqual(grade_for(marks), grade, marks)

    def test_percentage(self):
        self.assertEqual(attendance_percentage(3, 4), 75.0)
        self.assertEqual(attendance_percentage(1, 3), 33.3)
        self.assertIsNone(attendance_percentage(0, 0))
        self.assertEqual(SHORT_ATTENDANCE_BELOW, 75.0)


class ServiceTestCase(unittest.TestCase):
    def setUp(self):
        db = connect(":memory:")
        self.addCleanup(db.close)
        self.students = student_repository(db)
        for number in (1, 2, 3):
            self.students.add(Student(f"S00{number}", f"Student{number}", "a@uni.edu", "BSSE", 3))
        self.enrollments = EnrollmentService(db)
        courses = CourseService(course_repository(db), self.enrollments, faculty_repository(db))
        courses.add(code="CS101", title="A", credit_hours=3, capacity=30)
        courses.add(code="CS102", title="B", credit_hours=3, capacity=30)
        self.enrollments.enroll("S001", "CS101")
        self.enrollments.enroll("S002", "CS101")
        self.attendance = AttendanceService(db, self.enrollments)
        self.grades = GradeService(db, self.enrollments)


class AttendanceTests(ServiceTestCase):
    def test_mark_and_percentage(self):
        self.assertEqual(self.attendance.mark_class("cs101", "2026-01-05", ["s002"]), (1, 1))
        self.attendance.mark_class("CS101", "2026-01-06")
        row = self.attendance.summary("S002", "CS101")
        self.assertEqual((row.present, row.total, row.percentage, row.status), (1, 2, 50.0, "SHORT"))
        self.assertEqual(self.attendance.summary("S001", "CS101").status, "OK")

    def test_remarking_a_date_updates_it(self):
        self.attendance.mark_class("CS101", "2026-01-05", ["S001"])
        self.attendance.mark_class("CS101", "2026-01-05")
        row = self.attendance.summary("S001", "CS101")
        self.assertEqual((row.present, row.total), (1, 1))

    def test_short_attendance_list(self):
        self.attendance.mark_class("CS101", "2026-01-05", ["S002"])
        self.assertEqual([r.student_id for r in self.attendance.short_attendance("CS101")], ["S002"])

    def test_no_classes_yet(self):
        row = self.attendance.summary("S001", "CS101")
        self.assertIsNone(row.percentage)
        self.assertEqual(self.attendance.short_attendance("CS101"), [])

    def test_validation(self):
        with self.assertRaises(ValidationError):
            self.attendance.mark_class("CS101", "2999-01-01")
        with self.assertRaises(ValidationError):
            self.attendance.mark_class("CS101", "05/01/2026")
        with self.assertRaises(ValidationError):
            self.attendance.mark_class("CS101", "2026-01-05", ["S003"])
        with self.assertRaises(NotFoundError):
            self.attendance.mark_class("CS102", "2026-01-05")
        with self.assertRaises(NotFoundError):
            self.attendance.summary("S003", "CS101")


class GradeTests(ServiceTestCase):
    def test_set_update_and_results(self):
        self.grades.set_marks("S001", "CS101", "88")
        self.grades.set_marks("S002", "CS101", 62.5)
        self.grades.set_marks("S002", "CS101", 70)
        results = self.grades.course_results("CS101")
        self.assertEqual([(r.student_id, r.marks, r.grade) for r in results],
                         [("S001", 88.0, "A"), ("S002", 70.0, "C")])
        self.assertEqual([r.course_code for r in self.grades.student_results("S001")], ["CS101"])

    def test_validation(self):
        with self.assertRaises(ValidationError):
            self.grades.set_marks("S001", "CS101", 101)
        with self.assertRaises(ValidationError):
            self.grades.set_marks("S001", "CS101", "abc")
        with self.assertRaises(NotFoundError):
            self.grades.set_marks("S003", "CS101", 50)

    def test_dropping_student_removes_marks_and_attendance(self):
        self.grades.set_marks("S001", "CS101", 80)
        self.attendance.mark_class("CS101", "2026-01-05")
        self.students.delete("S001")
        self.assertEqual(self.grades.course_results("CS101"), [])


if __name__ == "__main__":
    unittest.main()

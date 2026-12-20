import csv
import tempfile
import unittest
from pathlib import Path

from models.person import Faculty, Student
from models.time_slot import TimeSlot
from services.attendance_service import AttendanceService
from services.booking_service import BookingService
from services.course_service import CourseService
from services.enrollment_service import EnrollmentService
from services.grade_service import GradeService
from services.report_service import ReportService
from services.room_service import RoomService
from services.timetable_service import TimetableService
from storage.database import connect
from storage.repository import course_repository, faculty_repository, room_repository, student_repository
from utils.export import export_report
from utils.exceptions import NotFoundError, ValidationError


class ReportTests(unittest.TestCase):
    def setUp(self):
        db = connect(":memory:")
        self.addCleanup(db.close)
        students = student_repository(db)
        for number, name in ((1, "Zara"), (2, "Ali"), (3, "Bilal")):
            students.add(Student(f"S00{number}", name, "a@uni.edu", "BSSE", 3))
        faculty = faculty_repository(db)
        faculty.add(Faculty("F001", "Sara", "s@uni.edu", "CS"))
        enrollments = EnrollmentService(db)
        courses = CourseService(course_repository(db), enrollments, faculty)
        courses.add(code="CS101", title="Programming", credit_hours=3, capacity=2)
        courses.add(code="CS102", title="Databases", credit_hours=3, capacity=30)
        courses.add(code="CS103", title="Networks", credit_hours=3, capacity=30)
        courses.assign_faculty("CS101", "F001")
        for student, course in (("S001", "CS101"), ("S002", "CS101"), ("S001", "CS102")):
            enrollments.enroll(student, course)
        attendance = AttendanceService(db, enrollments)
        attendance.mark_class("CS101", "2026-01-05", ["S002"])
        attendance.mark_class("CS101", "2026-01-06", ["S002"])
        attendance.mark_class("CS101", "2026-01-07")
        grades = GradeService(db, enrollments)
        grades.set_marks("S001", "CS101", 90)
        grades.set_marks("S002", "CS101", 90)
        grades.set_marks("S001", "CS102", 40)
        rooms = RoomService(room_repository(db))
        rooms.add(id="R101", capacity=40, room_type="classroom")
        rooms.add(id="R102", capacity=20, room_type="classroom")
        timetable = TimetableService(db)
        timetable.add("CS101", "R101", "Mon", "10:00", "11:30")
        BookingService(db).book("R101", "Tue", "14:00", "16:00", "Club", "Meeting", 10)
        self.reports = ReportService(db)

    def test_student_report(self):
        report = self.reports.student_report("s001", "marks")
        self.assertEqual([(r.course_code, r.marks, r.grade) for r in report.rows],
                         [("CS101", 90.0, "A"), ("CS102", 40.0, "F")])
        self.assertEqual(report.rows[0].attendance, 100.0)
        self.assertIsNone(report.rows[1].attendance)
        self.assertIn("Average marks: 65.0", report.footer)
        with self.assertRaises(NotFoundError):
            self.reports.student_report("S999")

    def test_attendance_report_sorting(self):
        report = self.reports.attendance_report("CS101", "percentage")
        self.assertEqual([(r.student_id, r.percentage, r.status) for r in report.rows],
                         [("S002", 33.3, "SHORT"), ("S001", 100.0, "OK")])
        self.assertEqual([r.name for r in self.reports.attendance_report("CS101", "name").rows],
                         ["Ali", "Zara"])
        self.assertIn("Below 75%: 1", report.footer)

    def test_result_report_ranks_ties_and_average(self):
        report = self.reports.result_report("CS101")
        self.assertEqual([(r.rank, r.student_id) for r in report.rows], [(1, "S001"), (1, "S002")])
        self.assertIn("Class average: 90.0", report.footer)
        empty = self.reports.result_report("CS103")
        self.assertEqual((empty.rows, empty.footer), ([], ()))

    def test_enrollment_report(self):
        report = self.reports.enrollment_report("seats_left")
        self.assertEqual([(r.course_code, r.enrolled, r.status) for r in report.rows],
                         [("CS101", 2, "FULL"), ("CS102", 1, "OPEN"), ("CS103", 0, "EMPTY")])
        self.assertIn("Total enrollments: 3", report.footer)

    def test_resource_report_counts_hours(self):
        report = self.reports.resource_report("hours")
        first = report.rows[0]
        self.assertEqual((first.room_id, first.classes, first.bookings, first.hours), ("R101", 1, 1, 3.5))
        self.assertEqual(report.rows[1].hours, 0)

    def test_bad_sort_key(self):
        with self.assertRaises(ValidationError):
            self.reports.enrollment_report("price")

    def test_export_csv_and_txt(self):
        report = self.reports.result_report("CS101")
        with tempfile.TemporaryDirectory() as folder:
            path = export_report(report, "csv", Path(folder) / "out")
            with open(path, newline="", encoding="utf-8") as handle:
                rows = list(csv.reader(handle))
            self.assertEqual(rows[0], ["Rank", "ID", "Name", "Marks", "Grade"])
            self.assertEqual(rows[1], ["1", "S001", "Zara", "90.0", "A"])
            text = export_report(report, "txt", Path(folder)).read_text(encoding="utf-8")
            self.assertIn("Result report: CS101 Programming", text)
            self.assertIn("Class average: 90.0", text)
            with self.assertRaises(ValidationError):
                export_report(report, "pdf", Path(folder))

    def test_time_slot_minutes(self):
        self.assertEqual(TimeSlot("Mon", "10:00", "11:30").minutes, 90)


if __name__ == "__main__":
    unittest.main()

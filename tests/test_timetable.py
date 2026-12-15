import unittest

from models.person import Faculty
from services.course_service import CourseService
from services.enrollment_service import EnrollmentService
from services.room_service import RoomService
from services.timetable_service import TimetableService
from storage.database import connect
from storage.repository import course_repository, faculty_repository, room_repository
from utils.exceptions import CapacityError, ConflictError, NotFoundError, ValidationError


class TimetableTests(unittest.TestCase):
    def setUp(self):
        db = connect(":memory:")
        self.addCleanup(db.close)
        faculty = faculty_repository(db)
        for number in (1, 2):
            faculty.add(Faculty(f"F00{number}", "Sara", "s@uni.edu", "CS"))
        courses = CourseService(course_repository(db), EnrollmentService(db), faculty)
        courses.add(code="CS101", title="A", credit_hours=3, capacity=30)
        courses.add(code="CS102", title="B", credit_hours=3, capacity=30)
        courses.add(code="CS103", title="C", credit_hours=3, capacity=20, room_type="lab")
        courses.add(code="CS104", title="D", credit_hours=3, capacity=30)
        courses.add(code="CS105", title="E", credit_hours=3, capacity=30)
        for code, teacher in (("CS101", "F001"), ("CS102", "F001"), ("CS103", "F002"), ("CS104", "F002")):
            courses.assign_faculty(code, teacher)
        rooms = RoomService(room_repository(db))
        rooms.add(id="R101", capacity=40, room_type="classroom")
        rooms.add(id="R102", capacity=40, room_type="classroom")
        rooms.add(id="R103", capacity=25, room_type="classroom")
        rooms.add(id="L101", capacity=25, room_type="lab")
        self.rooms = rooms
        self.timetable = TimetableService(db)

    def test_add_and_list_sorted(self):
        self.timetable.add("CS102", "R102", "Tue", "09:00", "10:00")
        first = self.timetable.add("cs101", "r101", "mon", "10:00", "11:30")
        self.assertEqual((first.day, first.time), ("Mon", "10:00-11:30"))
        self.assertEqual([e.course_code for e in self.timetable.list_all()], ["CS101", "CS102"])

    def test_room_conflict(self):
        self.timetable.add("CS101", "R101", "Mon", "10:00", "11:30")
        with self.assertRaisesRegex(ConflictError, "Room R101"):
            self.timetable.add("CS104", "R101", "Mon", "11:00", "12:00")

    def test_teacher_conflict(self):
        self.timetable.add("CS101", "R101", "Mon", "10:00", "11:30")
        with self.assertRaisesRegex(ConflictError, "Teacher F001"):
            self.timetable.add("CS102", "R102", "Mon", "11:00", "12:00")

    def test_back_to_back_and_other_day_are_fine(self):
        self.timetable.add("CS101", "R101", "Mon", "10:00", "11:30")
        self.timetable.add("CS102", "R101", "Mon", "11:30", "12:30")
        self.timetable.add("CS104", "R101", "Tue", "10:00", "11:30")

    def test_room_type_and_capacity(self):
        with self.assertRaises(ValidationError):
            self.timetable.add("CS103", "R101", "Mon", "10:00", "11:00")
        with self.assertRaises(CapacityError):
            self.timetable.add("CS101", "R103", "Mon", "10:00", "11:00")
        self.timetable.add("CS103", "L101", "Mon", "10:00", "11:00")

    def test_course_without_teacher_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.timetable.add("CS105", "R101", "Mon", "10:00", "11:00")

    def test_remove_and_views(self):
        entry = self.timetable.add("CS101", "R101", "Mon", "10:00", "11:00")
        self.assertEqual(len(self.timetable.for_faculty("F001")), 1)
        self.assertEqual(len(self.timetable.for_room("R101")), 1)
        self.timetable.remove(entry.id)
        self.assertEqual(self.timetable.list_all(), [])
        with self.assertRaises(NotFoundError):
            self.timetable.remove(entry.id)

    def test_room_update_changes_type(self):
        updated = self.rooms.update("R103", room_type="lab")
        self.assertEqual((updated.room_type, updated.capacity), ("lab", 25))


if __name__ == "__main__":
    unittest.main()

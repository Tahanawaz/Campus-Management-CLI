import unittest

from models.person import Faculty
from models.time_slot import TimeSlot
from services.allocation_service import AllocationService
from services.course_service import CourseService
from services.enrollment_service import EnrollmentService
from services.room_service import RoomService
from services.timetable_service import TimetableService
from storage.database import connect
from storage.repository import course_repository, faculty_repository, room_repository
from utils.exceptions import ConflictError, NotFoundError, ValidationError


class AllocationTests(unittest.TestCase):
    def setUp(self):
        db = connect(":memory:")
        self.addCleanup(db.close)
        faculty = faculty_repository(db)
        for number in (1, 2, 3):
            faculty.add(Faculty(f"F00{number}", "Sara", "s@uni.edu", "CS"))
        courses = CourseService(course_repository(db), EnrollmentService(db), faculty)
        courses.add(code="CS101", title="A", credit_hours=3, capacity=30)
        courses.add(code="CS102", title="B", credit_hours=3, capacity=30)
        courses.add(code="CS103", title="C", credit_hours=3, capacity=20, room_type="lab")
        courses.add(code="CS104", title="D", credit_hours=3, capacity=30)
        courses.add(code="CS105", title="E", credit_hours=3, capacity=30)
        courses.add(code="CS106", title="F", credit_hours=3, capacity=30)
        for code, teacher in (("CS101", "F001"), ("CS102", "F002"), ("CS103", "F003"),
                              ("CS104", "F003"), ("CS106", "F001")):
            courses.assign_faculty(code, teacher)
        rooms = RoomService(room_repository(db))
        for room_id, capacity, kind in (("R101", 60, "classroom"), ("R102", 35, "classroom"),
                                        ("R103", 25, "classroom"), ("L101", 24, "lab"),
                                        ("L102", 50, "lab")):
            rooms.add(id=room_id, capacity=capacity, room_type=kind)
        self.timetable = TimetableService(db)
        self.allocation = AllocationService(db, self.timetable)

    def test_picks_smallest_room_that_fits(self):
        entry = self.allocation.allocate("cs101", "mon", "10:00", "11:00")
        self.assertEqual(entry.room_id, "R102")

    def test_labs_only_for_lab_courses(self):
        self.assertEqual(self.allocation.allocate("CS103", "Mon", "10:00", "11:00").room_id, "L101")

    def test_skips_busy_rooms(self):
        self.allocation.allocate("CS101", "Mon", "10:00", "11:00")
        second = self.allocation.allocate("CS102", "Mon", "10:30", "11:30")
        self.assertEqual(second.room_id, "R101")

    def test_no_room_available(self):
        self.timetable.add("CS101", "R101", "Mon", "10:00", "11:00")
        self.timetable.add("CS102", "R102", "Mon", "10:00", "11:00")
        with self.assertRaisesRegex(NotFoundError, "No free classroom"):
            self.allocation.allocate("CS104", "Mon", "10:00", "11:00")

    def test_teacher_conflict_is_reported(self):
        self.allocation.allocate("CS101", "Mon", "10:00", "11:00")
        with self.assertRaisesRegex(ConflictError, "Teacher F001"):
            self.allocation.allocate("CS106", "Mon", "10:30", "11:30")

    def test_course_without_teacher(self):
        with self.assertRaises(ValidationError):
            self.allocation.allocate("CS105", "Mon", "10:00", "11:00")

    def test_free_rooms_lists_smallest_first(self):
        self.allocation.allocate("CS101", "Mon", "10:00", "11:00")
        ids = [r.id for r in self.timetable.free_rooms(TimeSlot("Mon", "10:30", "11:00"))]
        self.assertEqual(ids, ["L101", "R103", "L102", "R101"])


if __name__ == "__main__":
    unittest.main()

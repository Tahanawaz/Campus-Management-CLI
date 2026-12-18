import unittest

from models.person import Faculty
from models.time_slot import TimeSlot
from services.allocation_service import AllocationService
from services.booking_service import BookingService
from services.course_service import CourseService
from services.enrollment_service import EnrollmentService
from services.room_service import RoomService
from services.timetable_service import TimetableService
from storage.database import connect
from storage.repository import course_repository, faculty_repository, room_repository
from utils.exceptions import CapacityError, ConflictError, NotFoundError, ValidationError


class BookingTests(unittest.TestCase):
    def setUp(self):
        db = connect(":memory:")
        self.addCleanup(db.close)
        faculty = faculty_repository(db)
        faculty.add(Faculty("F001", "Sara", "s@uni.edu", "CS"))
        courses = CourseService(course_repository(db), EnrollmentService(db), faculty)
        courses.add(code="CS101", title="A", credit_hours=3, capacity=30)
        courses.assign_faculty("CS101", "F001")
        rooms = RoomService(room_repository(db))
        rooms.add(id="R101", capacity=40, room_type="classroom")
        rooms.add(id="R102", capacity=40, room_type="classroom")
        self.timetable = TimetableService(db)
        self.allocation = AllocationService(db, self.timetable)
        self.bookings = BookingService(db)

    def book(self, room="R101", day="Mon", start="14:00", end="16:00", people=20):
        return self.bookings.book(room, day, start, end, "Debate Club", "Meeting", people)

    def test_book_and_list(self):
        item = self.book(room="r101", day="mon")
        self.assertEqual((item.room_id, item.day, item.time), ("R101", "Mon", "14:00-16:00"))
        self.assertEqual(len(self.bookings.for_room("R101")), 1)

    def test_overlapping_booking_rejected_back_to_back_ok(self):
        self.book()
        with self.assertRaisesRegex(ConflictError, "booking 1"):
            self.book(start="15:00", end="17:00")
        self.book(start="16:00", end="17:00")
        self.book(room="R102")

    def test_booking_conflicts_with_timetable_class(self):
        self.timetable.add("CS101", "R101", "Mon", "10:00", "11:30")
        with self.assertRaisesRegex(ConflictError, "CS101"):
            self.book(start="11:00", end="12:00")

    def test_class_conflicts_with_existing_booking(self):
        self.book(start="10:00", end="12:00")
        with self.assertRaisesRegex(ConflictError, "booking 1"):
            self.timetable.add("CS101", "R101", "Mon", "11:00", "12:00")

    def test_booked_room_is_not_free_or_allocated(self):
        self.book(start="10:00", end="12:00")
        free = [r.id for r in self.timetable.free_rooms(TimeSlot("Mon", "10:30", "11:00"))]
        self.assertEqual(free, ["R102"])
        self.assertEqual(self.allocation.allocate("CS101", "Mon", "10:30", "11:30").room_id, "R102")

    def test_capacity_and_validation(self):
        with self.assertRaises(CapacityError):
            self.book(people=41)
        with self.assertRaises(ValidationError):
            self.bookings.book("R101", "Mon", "14:00", "16:00", " ", "Meeting", 5)
        with self.assertRaises(NotFoundError):
            self.book(room="R999")

    def test_cancel_frees_the_room(self):
        item = self.book()
        self.bookings.cancel(item.id)
        self.assertEqual(self.bookings.list_all(), [])
        self.book()
        with self.assertRaises(NotFoundError):
            self.bookings.cancel(99)


if __name__ == "__main__":
    unittest.main()

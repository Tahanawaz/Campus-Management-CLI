import unittest

from models.course import Course
from models.person import Faculty, Person, Student
from models.room import Lab, Room
from models.time_slot import TimeSlot
from utils.exceptions import ValidationError


class PersonTests(unittest.TestCase):
    def test_student_and_faculty_inherit_person(self):
        student = Student("s001", "Ali", "ali@uni.edu", "BSSE", "3")
        faculty = Faculty("F001", "Sara", "sara@uni.edu", "CS")
        self.assertIsInstance(student, Person)
        self.assertIsInstance(faculty, Person)
        self.assertEqual((student.id, student.semester), ("S001", 3))

    def test_invalid_values_are_rejected(self):
        with self.assertRaises(ValidationError):
            Student("S001", "Ali", "not-an-email", "BSSE", 3)
        with self.assertRaises(ValidationError):
            Student("S001", "Ali", "ali@uni.edu", "BSSE", 9)
        with self.assertRaises(ValidationError):
            Course("CS101", "Programming", 5, 40)


class RoomTests(unittest.TestCase):
    def test_create_returns_subclass(self):
        self.assertIsInstance(Room.create("L101", 30, "lab"), Lab)


class TimeSlotTests(unittest.TestCase):
    def test_overlap_rules(self):
        base = TimeSlot("mon", "10:00", "11:30")
        self.assertTrue(base.overlaps(TimeSlot("Mon", "11:00", "12:00")))
        self.assertFalse(base.overlaps(TimeSlot("Mon", "11:30", "12:30")))
        self.assertFalse(base.overlaps(TimeSlot("Tue", "10:00", "11:30")))

    def test_end_must_follow_start(self):
        with self.assertRaises(ValidationError):
            TimeSlot("Mon", "12:00", "11:00")


if __name__ == "__main__":
    unittest.main()

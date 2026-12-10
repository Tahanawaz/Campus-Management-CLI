import unittest
from dataclasses import replace

from models.course import Course
from models.person import Student
from models.room import Room
from storage.database import connect
from storage.repository import course_repository, room_repository, student_repository
from utils.exceptions import DuplicateRecordError, NotFoundError, ValidationError


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        self.students = student_repository(self.db)
        self.student = Student("S001", "Ali", "ali@uni.edu", "BSSE", 3)

    def test_add_get_update_delete(self):
        self.students.add(self.student)
        self.assertEqual(self.students.get("s001"), self.student)
        self.students.update(replace(self.student, semester=4))
        self.assertEqual(self.students.get("S001").semester, 4)
        self.students.delete("S001")
        self.assertEqual(self.students.list_all(), [])

    def test_duplicate_and_missing(self):
        self.students.add(self.student)
        with self.assertRaises(DuplicateRecordError):
            self.students.add(self.student)
        with self.assertRaises(NotFoundError):
            self.students.get("S999")

    def test_room_round_trip(self):
        rooms = room_repository(self.db)
        room = Room.create("L101", 30, "lab")
        rooms.add(room)
        self.assertEqual(rooms.get("L101"), room)

    def test_course_needs_existing_faculty(self):
        with self.assertRaises(ValidationError):
            course_repository(self.db).add(Course("CS101", "Programming", 3, 40, faculty_id="F999"))


if __name__ == "__main__":
    unittest.main()

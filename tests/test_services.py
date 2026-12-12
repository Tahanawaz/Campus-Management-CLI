import unittest

from services.faculty_service import FacultyService
from services.student_service import StudentService
from storage.database import connect
from storage.repository import faculty_repository, student_repository
from utils.exceptions import DuplicateRecordError, NotFoundError, ValidationError


class StudentServiceTests(unittest.TestCase):
    def setUp(self):
        db = connect(":memory:")
        self.addCleanup(db.close)
        self.service = StudentService(student_repository(db))
        self.service.add(id="S002", name="Bilal", email="b@uni.edu", program="BSCS", semester=2)
        self.service.add(id="S001", name="Ali", email="a@uni.edu", program="BSSE", semester=3)

    def test_list_sorted_by_id_and_name(self):
        self.assertEqual([s.id for s in self.service.list()], ["S001", "S002"])
        self.assertEqual([s.name for s in self.service.list("semester")], ["Bilal", "Ali"])

    def test_bad_sort_key(self):
        with self.assertRaises(ValidationError):
            self.service.list("password")

    def test_search_matches_any_field(self):
        self.assertEqual([s.id for s in self.service.search("bscs")], ["S002"])
        self.assertEqual([s.id for s in self.service.search("ali")], ["S001"])
        self.assertEqual(self.service.search("zzz"), [])

    def test_update_ignores_none_and_validates(self):
        updated = self.service.update("S001", name="Ali Khan", semester=None)
        self.assertEqual((updated.name, updated.semester), ("Ali Khan", 3))
        with self.assertRaises(ValidationError):
            self.service.update("S001", semester=12)
        self.assertEqual(self.service.get("S001").semester, 3)

    def test_duplicate_and_remove(self):
        with self.assertRaises(DuplicateRecordError):
            self.service.add(id="S001", name="X", email="x@uni.edu", program="P", semester=1)
        self.service.remove("S001")
        with self.assertRaises(NotFoundError):
            self.service.get("S001")


class FacultyServiceTests(unittest.TestCase):
    def setUp(self):
        db = connect(":memory:")
        self.addCleanup(db.close)
        self.service = FacultyService(faculty_repository(db))
        self.service.add(id="F001", name="Sara", email="s@uni.edu", department="Computer Science")
        self.service.add(id="F002", name="Omar", email="o@uni.edu", department="Mathematics")

    def test_search_and_sort(self):
        self.assertEqual([f.id for f in self.service.search("computer")], ["F001"])
        self.assertEqual([f.name for f in self.service.list("department")], ["Sara", "Omar"])

    def test_update_and_remove(self):
        self.assertEqual(self.service.update("F002", department="Physics").department, "Physics")
        self.service.remove("F002")
        with self.assertRaises(NotFoundError):
            self.service.get("F002")

    def test_duplicate_and_invalid_id(self):
        with self.assertRaises(DuplicateRecordError):
            self.service.add(id="F001", name="X", email="x@uni.edu", department="D")
        with self.assertRaises(ValidationError):
            self.service.add(id="S001", name="X", email="x@uni.edu", department="D")


if __name__ == "__main__":
    unittest.main()

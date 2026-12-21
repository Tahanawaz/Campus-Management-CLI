import unittest

import seed_data
from storage.database import connect

TABLES = ("students", "faculty", "courses", "rooms", "enrollments", "timetable", "bookings",
          "attendance", "marks")


def table_counts(db):
    return {name: db.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0] for name in TABLES}


class SeedDataTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)

    def test_every_section_gets_about_ten_records(self):
        counts, skipped = seed_data.seed(self.db)
        self.assertEqual(skipped, [])
        found = table_counts(self.db)
        for section in ("students", "faculty", "courses", "rooms", "timetable", "bookings"):
            self.assertEqual(found[section], 10, section)
        self.assertEqual((found["enrollments"], found["marks"], found["attendance"]), (30, 30, 150))
        self.assertEqual(counts["attendance (class sessions)"], 50)

    def test_running_twice_adds_nothing_new(self):
        seed_data.seed(self.db)
        before = table_counts(self.db)
        _, skipped = seed_data.seed(self.db)
        self.assertEqual(table_counts(self.db), before)
        self.assertTrue(skipped)

    def test_existing_records_are_kept(self):
        self.db.execute("INSERT INTO students VALUES ('S001', 'Mine', 'm@uni.edu', 'BSSE', 1)")
        self.db.commit()
        seed_data.seed(self.db)
        name = self.db.execute("SELECT name FROM students WHERE id = 'S001'").fetchone()[0]
        self.assertEqual(name, "Mine")


if __name__ == "__main__":
    unittest.main()

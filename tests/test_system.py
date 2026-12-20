"""End-to-end tests: drive the real menus with scripted keyboard input."""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import main
from storage.database import connect


def run_app(inputs):
    """Run main.main() on an in-memory database with the given inputs; return its output."""
    answers = iter(inputs)

    def fake_input(prompt=""):
        print(prompt, end="")
        try:
            return next(answers)
        except StopIteration:
            raise EOFError from None

    output = io.StringIO()
    with patch("builtins.input", fake_input), \
            patch.object(main, "connect", lambda: connect(":memory:")), \
            redirect_stdout(output):
        main.main()
    return output.getvalue()


class SystemTests(unittest.TestCase):
    def test_full_workflow_through_all_menus(self):
        out = run_app([
            "2", "1", "F001", "Sara", "sara@uni.edu", "CS", "0",
            "1", "1", "S001", "Ali", "ali@uni.edu", "BSSE", "3", "0",
            "3", "1", "1", "CS101", "Programming", "3", "30", "classroom", "0",
            "2", "S001", "CS101",
            "6", "CS101", "F001", "0",
            "5", "1", "1", "R101", "40", "classroom", "0",
            "2", "CS101", "R101", "mon", "10:00", "11:30", "0",
            "6", "1", "R101", "mon", "11:00", "12:00", "Club", "Meeting", "10", "0",
            "4", "1", "CS101", "2026-01-05", "", "5", "S001", "CS101", "88", "0",
            "7", "3", "CS101", "", "", "0",
            "0",
        ])
        for expected in ("Added F001", "Added S001", "Added CS101", "Enrolled S001 in CS101",
                         "Assigned F001 to CS101", "Added R101", "Added entry 1",
                         "Room R101 is already used by CS101", "1 present, 0 absent",
                         "S001 CS101 = 88 (A)", "Class average: 88.0", "Goodbye!"):
            self.assertIn(expected, out)
        self.assertNotIn("coming soon", out)

    def test_every_main_menu_option_opens(self):
        out = run_app([item for number in "1234567" for item in (number, "0")] + ["0"])
        for title in ("--- Student ---", "--- Faculty ---", "--- Course & Enrollment ---",
                      "--- Attendance & Grades ---", "--- Timetable & Rooms ---",
                      "--- Resource Booking ---", "--- Reports ---"):
            self.assertIn(title, out)

    def test_bad_input_never_crashes(self):
        out = run_app(["abc", "99", "", "²", "-1", "1", "²", "9", "0", "0"])
        self.assertEqual(out.count("Invalid choice"), 7)
        self.assertIn("Goodbye!", out)

    def test_invalid_values_are_asked_again(self):
        out = run_app(["1", "1", "X1", "S001", "", "Ali", "bad", "ali@uni.edu", "BSSE", "9", "3",
                       "0", "0"])
        for message in ("Invalid Student ID", "Name cannot be empty", "Invalid email",
                        "Semester must be between 1 and 8", "Added S001"):
            self.assertIn(message, out)

    def test_ctrl_d_and_unexpected_errors_are_handled(self):
        self.assertIn("Goodbye!", run_app(["1"]))  # input ends mid-menu
        out = io.StringIO()
        with redirect_stdout(out):
            main.run_option(lambda: 1 / 0)
        self.assertIn("Unexpected error (ZeroDivisionError)", out.getvalue())


if __name__ == "__main__":
    unittest.main()

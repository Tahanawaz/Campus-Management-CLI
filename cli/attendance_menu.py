"""Attendance & Grades menu."""

from datetime import date

from cli import style
from cli.helpers import ask, ask_course_code, ask_student_id, print_table, run_menu
from services.attendance_service import AttendanceService
from services.enrollment_service import EnrollmentService
from services.grade_service import GradeService
from utils import validators as v

ATTENDANCE_COLUMNS = [("student_id", "ID"), ("name", "Name"), ("present", "Present"),
                      ("total", "Classes"), ("percentage", "%"), ("status", "Status")]
RESULT_COLUMNS = [("student_id", "ID"), ("name", "Name"), ("course_code", "Course"),
                  ("marks", "Marks"), ("grade", "Grade")]


def build(connection):
    """Return the function that runs the Attendance & Grades menu."""
    enrollments = EnrollmentService(connection)
    attendance = AttendanceService(connection, enrollments)
    grades = GradeService(connection, enrollments)

    def mark_attendance():
        code = ask_course_code()
        class_date = ask(f"Class date (YYYY-MM-DD) [{date.today()}]",
                         lambda s: v.require_date(s or date.today().isoformat(), "Class date"))
        students = enrollments.students_in(code)
        print(style.dim("Enrolled: " + ", ".join(f"{s.id} {s.name}" for s in students)))
        absent = ask("Absent student IDs, comma separated (Enter if nobody)")
        present, away = attendance.mark_class(code, class_date, absent.split(","))
        print(style.ok(f"Saved {code} on {class_date}: {present} present, {away} absent."))

    def student_attendance():
        row = attendance.summary(ask_student_id(), ask_course_code())
        print_table([row], ATTENDANCE_COLUMNS)

    def course_attendance():
        print_table(attendance.course_summary(ask_course_code()), ATTENDANCE_COLUMNS)

    def short_attendance():
        print_table(attendance.short_attendance(ask_course_code()), ATTENDANCE_COLUMNS)

    def enter_marks():
        student_id, code = ask_student_id(), ask_course_code()
        marks = ask("Marks (0-100)", lambda s: v.require_number(s, "Marks", 0, 100))
        result = grades.set_marks(student_id, code, marks)
        print(style.ok(f"Saved: {result.student_id} {result.course_code} = {result.marks:g} ({result.grade})."))

    return lambda: run_menu("Attendance & Grades", [
        ("Mark attendance for a class", mark_attendance),
        ("Attendance of a student in a course", student_attendance),
        ("Attendance of a whole course", course_attendance),
        ("Short attendance list of a course (below 75%)", short_attendance),
        ("Enter or update marks", enter_marks),
        ("Marks and grades of a student", lambda: print_table(
            grades.student_results(ask_student_id()), RESULT_COLUMNS)),
        ("Results of a course", lambda: print_table(
            grades.course_results(ask_course_code()), RESULT_COLUMNS)),
    ])

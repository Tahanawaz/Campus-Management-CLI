"""Course & Enrollment menu."""

from cli.helpers import ask, print_table, run_menu
from cli.record_menu import RecordMenu
from models.course import ROOM_TYPES
from services.course_service import CourseService
from services.enrollment_service import EnrollmentService
from storage.repository import course_repository, faculty_repository
from utils import validators as v

COURSE_COLUMNS = [("code", "Code"), ("title", "Title"), ("credit_hours", "Cr"),
                  ("capacity", "Seats"), ("room_type", "Room"), ("faculty_id", "Faculty")]
STUDENT_COLUMNS = [("id", "ID"), ("name", "Name"), ("program", "Program"), ("semester", "Sem")]


def _ask_student():
    return ask("Student ID (e.g. S001)",
               lambda s: v.require_match(s, r"S\d{3}", "Student ID", "S001"))


def _ask_course():
    return ask("Course code (e.g. CS101)",
               lambda s: v.require_match(s, r"[A-Z]{2,4}\d{3}", "Course code", "CS101"))


def _ask_faculty():
    return ask("Faculty ID (e.g. F001)",
               lambda s: v.require_match(s, r"F\d{3}", "Faculty ID", "F001"))


def build(connection):
    """Return the function that runs the Course & Enrollment menu."""
    enrollments = EnrollmentService(connection)
    course_service = CourseService(
        course_repository(connection), enrollments, faculty_repository(connection)
    )
    courses = RecordMenu(
        title="Course",
        service=course_service,
        id_label="Course code (e.g. CS101)",
        id_check=lambda s: v.require_match(s, r"[A-Z]{2,4}\d{3}", "Course code", "CS101"),
        fields=[
            ("title", "Title", lambda s: v.require_text(s, "Title")),
            ("credit_hours", "Credit hours (1-4)", lambda s: v.require_int(s, "Credit hours", 1, 4)),
            ("capacity", "Capacity", lambda s: v.require_int(s, "Capacity", 1, 500)),
            ("room_type", "Room type (classroom/lab)",
             lambda s: v.require_choice(s, ROOM_TYPES, "Room type")),
        ],
        columns=COURSE_COLUMNS,
        key_field="code",
        name_field="title",
    )

    def enroll():
        student_id, code = _ask_student(), _ask_course()
        enrollments.enroll(student_id, code)
        print(f"Enrolled {student_id} in {code}.")

    def drop():
        student_id, code = _ask_student(), _ask_course()
        enrollments.drop(student_id, code)
        print(f"Dropped {student_id} from {code}.")

    def students_in_course():
        print_table(enrollments.students_in(_ask_course()), STUDENT_COLUMNS)

    def courses_of_student():
        print_table(enrollments.courses_of(_ask_student()), COURSE_COLUMNS)

    def assign():
        code, faculty_id = _ask_course(), _ask_faculty()
        course_service.assign_faculty(code, faculty_id)
        print(f"Assigned {faculty_id} to {code}.")

    def unassign():
        code = _ask_course()
        course_service.unassign_faculty(code)
        print(f"Removed faculty from {code}.")

    def courses_of_faculty():
        print_table(course_service.courses_of_faculty(_ask_faculty()), COURSE_COLUMNS)

    return lambda: run_menu("Course & Enrollment", [
        ("Manage courses", courses.run),
        ("Enroll student", enroll),
        ("Drop student", drop),
        ("Students in a course", students_in_course),
        ("Courses of a student", courses_of_student),
        ("Assign faculty to course", assign),
        ("Remove faculty from course", unassign),
        ("Courses of a faculty member", courses_of_faculty),
    ])

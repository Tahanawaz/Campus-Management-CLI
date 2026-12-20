"""Build student, attendance, result, enrollment and resource reports."""

from models.reports import EnrollmentRow, Report, ResultRow, RoomUsageRow, StudentCourseRow
from models.grading import SHORT_ATTENDANCE_BELOW, grade_for
from services.attendance_service import AttendanceService
from services.booking_service import BookingService
from services.enrollment_service import EnrollmentService
from services.grade_service import GradeService
from services.timetable_service import TimetableService
from storage.repository import course_repository, room_repository, student_repository
from utils.exceptions import ValidationError

STUDENT_SORTS = ("course", "marks", "attendance")
ATTENDANCE_SORTS = ("id", "name", "percentage")
RESULT_SORTS = ("rank", "id", "name")
ENROLLMENT_SORTS = ("code", "enrolled", "seats_left")
RESOURCE_SORTS = ("room", "hours", "capacity")


def _check_sort(sort_by, allowed):
    sort_by = (sort_by or allowed[0]).strip().lower()
    if sort_by not in allowed:
        raise ValidationError(f"Sort by one of: {', '.join(allowed)}.")
    return sort_by


def _average(values):
    return round(sum(values) / len(values), 1) if values else None


class ReportService:
    def __init__(self, connection):
        self._students = student_repository(connection)
        self._courses = course_repository(connection)
        self._rooms = room_repository(connection)
        self._enrollments = EnrollmentService(connection)
        self._attendance = AttendanceService(connection, self._enrollments)
        self._grades = GradeService(connection, self._enrollments)
        self._timetable = TimetableService(connection)
        self._bookings = BookingService(connection)

    def student_report(self, student_id, sort_by=None):
        """Courses, attendance and marks of one student (marks highest first)."""
        sort_by = _check_sort(sort_by, STUDENT_SORTS)
        student = self._students.get(student_id)
        marks = {result.course_code: result.marks for result in self._grades.student_results(student.id)}
        rows = []
        for course in self._enrollments.courses_of(student.id):
            record = self._attendance.summary(student.id, course.code)
            score = marks.get(course.code)
            rows.append(StudentCourseRow(
                course.code, course.title, record.present, record.total, record.percentage,
                score, "-" if score is None else grade_for(score)))
        keys = {
            "course": lambda r: r.course_code,
            "marks": lambda r: (r.marks is None, -(r.marks or 0)),
            "attendance": lambda r: (r.attendance is None, -(r.attendance or 0)),
        }
        rows.sort(key=keys[sort_by])
        scored = [r.marks for r in rows if r.marks is not None]
        footer = (f"Courses: {len(rows)}",
                  f"Average marks: {_average(scored) if scored else '-'}")
        return Report(
            f"student_{student.id}",
            f"Student report: {student.id} {student.name} ({student.program}, semester {student.semester})",
            [("course_code", "Course"), ("title", "Title"), ("present", "Present"),
             ("total", "Classes"), ("attendance", "Att %"), ("marks", "Marks"), ("grade", "Grade")],
            rows, footer)

    def attendance_report(self, course_code, sort_by=None):
        """Attendance of every enrolled student (lowest percentage first when sorted by %)."""
        sort_by = _check_sort(sort_by, ATTENDANCE_SORTS)
        course = self._courses.get(course_code)
        rows = self._attendance.course_summary(course.code)
        keys = {
            "id": lambda r: r.student_id,
            "name": lambda r: r.name.lower(),
            "percentage": lambda r: (r.percentage is None, r.percentage or 0),
        }
        rows.sort(key=keys[sort_by])
        short = sum(1 for r in rows if r.status == "SHORT")
        return Report(
            f"attendance_{course.code}",
            f"Attendance report: {course.code} {course.title}",
            [("student_id", "ID"), ("name", "Name"), ("present", "Present"), ("total", "Classes"),
             ("percentage", "%"), ("status", "Status")],
            rows, (f"Students: {len(rows)}", f"Below {SHORT_ATTENDANCE_BELOW:g}%: {short}"))

    def result_report(self, course_code, sort_by=None):
        """Marks, grades and ranks of a course. Equal marks share the same rank."""
        sort_by = _check_sort(sort_by, RESULT_SORTS)
        course = self._courses.get(course_code)
        results = self._grades.course_results(course.code)  # highest marks first
        rows, previous, rank = [], None, 0
        for position, result in enumerate(results, 1):
            if result.marks != previous:
                rank, previous = position, result.marks
            rows.append(ResultRow(rank, result.student_id, result.name, result.marks, result.grade))
        keys = {"rank": lambda r: (r.rank, r.student_id), "id": lambda r: r.student_id,
                "name": lambda r: r.name.lower()}
        rows.sort(key=keys[sort_by])
        marks = [r.marks for r in rows]
        footer = ()
        if marks:
            passed = sum(1 for r in rows if r.grade != "F")
            footer = (f"Students graded: {len(rows)}", f"Class average: {_average(marks)}",
                      f"Highest: {max(marks):g}   Lowest: {min(marks):g}",
                      f"Passed: {passed} of {len(rows)}")
        return Report(f"results_{course.code}", f"Result report: {course.code} {course.title}",
                      [("rank", "Rank"), ("student_id", "ID"), ("name", "Name"),
                       ("marks", "Marks"), ("grade", "Grade")], rows, footer)

    def enrollment_report(self, sort_by=None):
        """Seats taken and left in every course."""
        sort_by = _check_sort(sort_by, ENROLLMENT_SORTS)
        rows = [EnrollmentRow(c.code, c.title, c.faculty_id,
                              len(self._enrollments.students_in(c.code)), c.capacity)
                for c in self._courses.list_all()]
        keys = {"code": lambda r: r.course_code, "enrolled": lambda r: (-r.enrolled, r.course_code),
                "seats_left": lambda r: (r.seats_left, r.course_code)}
        rows.sort(key=keys[sort_by])
        total = sum(r.enrolled for r in rows)
        footer = (f"Courses: {len(rows)}", f"Total enrollments: {total}",
                  f"Full: {sum(1 for r in rows if r.status == 'FULL')}   "
                  f"Empty: {sum(1 for r in rows if r.status == 'EMPTY')}")
        return Report("enrollment", "Enrollment report: seats per course",
                      [("course_code", "Course"), ("title", "Title"), ("faculty_id", "Teacher"),
                       ("enrolled", "Enrolled"), ("capacity", "Seats"), ("seats_left", "Left"),
                       ("status", "Status")], rows, footer)

    def resource_report(self, sort_by=None):
        """How much each room is used by timetable classes and bookings."""
        sort_by = _check_sort(sort_by, RESOURCE_SORTS)
        rows = []
        for room in self._rooms.list_all():
            classes = self._timetable.for_room(room.id)
            bookings = self._bookings.for_room(room.id)
            minutes = sum(c.slot.minutes for c in classes) + sum(b.slot.minutes for b in bookings)
            rows.append(RoomUsageRow(room.id, room.room_type, room.capacity,
                                     len(classes), len(bookings), round(minutes / 60, 1)))
        keys = {"room": lambda r: r.room_id, "hours": lambda r: (-r.hours, r.room_id),
                "capacity": lambda r: (r.capacity, r.room_id)}
        rows.sort(key=keys[sort_by])
        footer = (f"Rooms: {len(rows)}", f"Total busy hours per week: {round(sum(r.hours for r in rows), 1)}")
        return Report("resources", "Resource report: room usage per week",
                      [("room_id", "Room"), ("room_type", "Type"), ("capacity", "Seats"),
                       ("classes", "Classes"), ("bookings", "Bookings"), ("hours", "Busy hrs")],
                      rows, footer)

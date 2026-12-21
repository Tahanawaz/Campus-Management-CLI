"""Fill the database with sample data: about 10 records in every section.

    python seed_data.py             # add the sample data to data/campus.db
    python seed_data.py --db x.db   # use another database file

Records that already exist are skipped, so running it twice is safe.
Everything goes through the normal services, so all validation and conflict rules apply.
"""

import argparse
import random

from services.attendance_service import AttendanceService
from services.booking_service import BookingService
from services.course_service import CourseService
from services.enrollment_service import EnrollmentService
from services.faculty_service import FacultyService
from services.grade_service import GradeService
from services.room_service import RoomService
from services.student_service import StudentService
from services.timetable_service import TimetableService
from storage.database import DEFAULT_PATH, connect
from storage.repository import (course_repository, faculty_repository, room_repository,
                                student_repository)
from utils.exceptions import CampusError

FACULTY = [
    ("F001", "Dr. Sara Ahmed", "CS"), ("F002", "Dr. Omar Farooq", "CS"),
    ("F003", "Dr. Hina Malik", "CS"), ("F004", "Prof. Imran Shah", "CS"),
    ("F005", "Dr. Ayesha Khan", "Mathematics"), ("F006", "Dr. Bilal Hussain", "Physics"),
    ("F007", "Ms. Zainab Raza", "English"), ("F008", "Mr. Usman Tariq", "CS"),
    ("F009", "Ms. Maria Iqbal", "CS"), ("F010", "Dr. Kamran Ali", "CS"),
]

STUDENTS = [
    ("S001", "Ali Raza", "BSSE", 3), ("S002", "Bilal Ahmed", "BSSE", 3),
    ("S003", "Cara Noor", "BSSE", 3), ("S004", "Danish Iqbal", "BSCS", 4),
    ("S005", "Eman Fatima", "BSCS", 4), ("S006", "Farhan Saeed", "BSCS", 4),
    ("S007", "Hira Aslam", "BSIT", 2), ("S008", "Ibrahim Yousuf", "BSIT", 2),
    ("S009", "Javeria Nadeem", "BSSE", 5), ("S010", "Kashif Mehmood", "BSIT", 2),
]

ROOMS = [
    ("R101", 60, "classroom"), ("R102", 50, "classroom"), ("R103", 40, "classroom"),
    ("R104", 35, "classroom"), ("R105", 30, "classroom"), ("R106", 25, "classroom"),
    ("L101", 30, "lab"), ("L102", 25, "lab"), ("L103", 20, "lab"), ("L104", 35, "lab"),
]

# code, title, credit hours, seats, room type, teacher
COURSES = [
    ("CS101", "Programming Fundamentals", 3, 30, "classroom", "F001"),
    ("CS102", "Data Structures", 3, 30, "classroom", "F002"),
    ("CS103", "Database Systems", 3, 35, "classroom", "F003"),
    ("CS104", "Operating Systems", 3, 40, "classroom", "F004"),
    ("CS105", "Computer Networks", 3, 35, "classroom", "F010"),
    ("CS106", "Programming Lab", 1, 20, "lab", "F008"),
    ("CS107", "Database Lab", 1, 25, "lab", "F009"),
    ("MT101", "Calculus", 3, 50, "classroom", "F005"),
    ("PH101", "Applied Physics", 3, 25, "classroom", "F006"),
    ("EN101", "Communication Skills", 2, 40, "classroom", "F007"),
]

ENROLLMENTS = {
    "S001": ["CS101", "CS102", "CS106"], "S002": ["CS101", "CS103", "CS107"],
    "S003": ["CS101", "MT101", "EN101"], "S004": ["CS102", "CS104", "CS106"],
    "S005": ["CS102", "CS105", "PH101"], "S006": ["CS103", "CS104", "CS107"],
    "S007": ["CS103", "MT101", "PH101"], "S008": ["CS104", "CS105", "EN101"],
    "S009": ["CS105", "MT101", "CS106"], "S010": ["EN101", "PH101", "CS107"],
}

# course, room, day, start, end
TIMETABLE = [
    ("CS101", "R105", "Mon", "09:00", "10:30"), ("CS102", "R104", "Mon", "10:30", "12:00"),
    ("CS103", "R103", "Tue", "09:00", "10:30"), ("CS104", "R102", "Tue", "10:30", "12:00"),
    ("MT101", "R101", "Wed", "09:00", "10:30"), ("PH101", "R106", "Wed", "10:30", "12:00"),
    ("EN101", "R103", "Thu", "09:00", "10:30"), ("CS106", "L103", "Thu", "11:00", "13:00"),
    ("CS107", "L102", "Fri", "09:00", "11:00"), ("CS105", "R104", "Fri", "11:00", "12:30"),
]

# room, day, start, end, booked by, purpose, people
BOOKINGS = [
    ("R101", "Mon", "14:00", "16:00", "Debate Club", "Debate practice", 40),
    ("R102", "Mon", "14:00", "15:30", "CS Society", "Workshop", 35),
    ("R103", "Tue", "13:00", "14:30", "Faculty Office", "Department meeting", 20),
    ("R104", "Tue", "15:00", "17:00", "Sports Committee", "Event planning", 25),
    ("L101", "Wed", "14:00", "16:00", "Dr. Sara Ahmed", "Extra lab session", 25),
    ("L102", "Wed", "12:30", "14:00", "Robotics Club", "Demo preparation", 20),
    ("R105", "Thu", "14:00", "15:00", "Alumni Office", "Career talk", 30),
    ("R106", "Thu", "15:30", "17:00", "Literary Society", "Reading circle", 20),
    ("L104", "Fri", "14:00", "16:00", "Hackathon Team", "Practice round", 30),
    ("R101", "Fri", "16:00", "18:00", "Admissions Office", "Orientation", 55),
]

CLASS_DATES = ["2026-10-05", "2026-10-12", "2026-10-19", "2026-10-26", "2026-11-02"]


def seed(connection):
    """Add the sample data. Returns {section: number added}; skipped records are listed too."""
    counts, skipped = {}, []

    def attempt(section, action, *args, **kwargs):
        try:
            action(*args, **kwargs)
        except CampusError as err:
            skipped.append(f"{section}: {err}")
        else:
            counts[section] = counts.get(section, 0) + 1

    timetable = TimetableService(connection)
    enrollments = EnrollmentService(connection)
    faculty = FacultyService(faculty_repository(connection))
    students = StudentService(student_repository(connection))
    rooms = RoomService(room_repository(connection), timetable)
    courses = CourseService(course_repository(connection), enrollments,
                            faculty_repository(connection), timetable)
    bookings = BookingService(connection)
    attendance = AttendanceService(connection, enrollments)
    grades = GradeService(connection, enrollments)

    for fid, name, department in FACULTY:
        attempt("faculty", faculty.add, id=fid, name=name, department=department,
                email=f"{name.split()[-1].lower()}.{fid.lower()}@campus.edu")
    for sid, name, program, semester in STUDENTS:
        attempt("students", students.add, id=sid, name=name, program=program, semester=semester,
                email=f"{name.split()[0].lower()}.{sid.lower()}@campus.edu")
    for rid, seats, kind in ROOMS:
        attempt("rooms", rooms.add, id=rid, capacity=seats, room_type=kind)
    for code, title, credits, seats, kind, teacher in COURSES:
        attempt("courses", courses.add, code=code, title=title, credit_hours=credits,
                capacity=seats, room_type=kind)
        try:
            courses.assign_faculty(code, teacher)
        except CampusError as err:
            skipped.append(f"teacher of {code}: {err}")
    for sid, codes in ENROLLMENTS.items():
        for code in codes:
            attempt("enrollments", enrollments.enroll, sid, code)
    for course, room, day, start, end in TIMETABLE:
        attempt("timetable classes", timetable.add, course, room, day, start, end)
    for room, day, start, end, who, purpose, people in BOOKINGS:
        attempt("bookings", bookings.book, room, day, start, end, who, purpose, people)

    # Attendance and marks use fixed random seeds, so the sample data is always the same.
    chance = random.Random(7)
    for code, *_ in COURSES:
        enrolled = [s.id for s in enrollments.students_in(code)]
        for class_date in CLASS_DATES:
            absent = [sid for sid in enrolled if chance.random() < (0.55 if sid == "S006" else 0.15)]
            attempt("attendance (class sessions)", attendance.mark_class, code, class_date, absent)
    scores = random.Random(11)
    for sid, codes in ENROLLMENTS.items():
        for code in codes:
            attempt("marks", grades.set_marks, sid, code, scores.randint(38, 98))
    return counts, skipped


def main():
    parser = argparse.ArgumentParser(description="Add sample data to the campus database.")
    parser.add_argument("--db", default=str(DEFAULT_PATH), help="database file (default: data/campus.db)")
    connection = connect(parser.parse_args().db)
    try:
        counts, skipped = seed(connection)
    finally:
        connection.close()
    print("Sample data added or refreshed:")
    for section, number in counts.items():
        print(f"  {section:30} {number}")
    if skipped:
        print(f"\nSkipped {len(skipped)} record(s) that already existed or did not fit:")
        for line in skipped[:10]:
            print(f"  - {line}")
        if len(skipped) > 10:
            print(f"  ... and {len(skipped) - 10} more")


if __name__ == "__main__":
    main()

"""SQLite connection and schema."""

import sqlite3
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "campus.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL,
    program TEXT NOT NULL, semester INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS faculty (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL,
    department TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS courses (
    code TEXT PRIMARY KEY, title TEXT NOT NULL, credit_hours INTEGER NOT NULL,
    capacity INTEGER NOT NULL, room_type TEXT NOT NULL,
    faculty_id TEXT REFERENCES faculty(id) ON DELETE SET NULL
);
CREATE TABLE IF NOT EXISTS rooms (
    id TEXT PRIMARY KEY, capacity INTEGER NOT NULL, room_type TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS enrollments (
    student_id TEXT NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    course_code TEXT NOT NULL REFERENCES courses(code) ON DELETE CASCADE,
    PRIMARY KEY (student_id, course_code)
);
CREATE TABLE IF NOT EXISTS timetable (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_code TEXT NOT NULL REFERENCES courses(code) ON DELETE CASCADE,
    room_id TEXT NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
    day TEXT NOT NULL, start_time TEXT NOT NULL, end_time TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_id TEXT NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
    day TEXT NOT NULL, start_time TEXT NOT NULL, end_time TEXT NOT NULL,
    booked_by TEXT NOT NULL, purpose TEXT NOT NULL, attendees INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS attendance (
    course_code TEXT NOT NULL REFERENCES courses(code) ON DELETE CASCADE,
    student_id TEXT NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    class_date TEXT NOT NULL, present INTEGER NOT NULL,
    PRIMARY KEY (course_code, student_id, class_date)
);
CREATE TABLE IF NOT EXISTS marks (
    course_code TEXT NOT NULL REFERENCES courses(code) ON DELETE CASCADE,
    student_id TEXT NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    marks REAL NOT NULL,
    PRIMARY KEY (course_code, student_id)
);
"""


def connect(path=DEFAULT_PATH):
    """Open the database and create missing tables. Use ':memory:' in tests."""
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA)
    return connection

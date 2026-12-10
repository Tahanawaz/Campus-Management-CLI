# Smart Campus Resource & Academic Management System

A Core Python, command-line application for managing campus academic records and resources.

**Course:** Software Construction & Development
**Team:** Taha Nawaz (015), Zohaib Khan (040)

## Features (planned)
- Student & Faculty management
- Course & enrollment with validation
- Attendance & grade calculation
- Timetable conflict detection
- Automatic room allocation
- Campus resource booking
- Reports (student, attendance, result, enrollment, resource)

## Project Structure
```
main.py        CLI entry point and menu
models/        Domain classes (Person, Student, Faculty, Course, Room, TimeSlot)
services/      Business logic for each module
storage/       Data persistence layer (SQLite)
utils/         Validators and custom exceptions
tests/         Unit tests
docs/          Requirements and design documents
data/          Local database files (git-ignored)
```

## Run
```
python main.py
```
Requires Python 3.10+. No external packages needed.

## Test
```
python -m unittest
```

## Progress
| Day | Step | Status |
|---|---|---|
| 1 | Setup & requirements | Done |
| 2 | Core models & storage | Done |
| 3 | Student & Faculty management | Pending |
| 4 | Course & enrollment | Pending |
| 5 | Timetable conflict detection | Pending |
| 6 | Automatic room allocation | Pending |
| 7 | Resource booking | Pending |
| 8 | Attendance & grades | Pending |
| 9 | Reports & final menu | Pending |
| 10 | Testing, docs, release | Pending |

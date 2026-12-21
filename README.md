# Smart Campus Resource & Academic Management System

A Core Python, command-line application that manages campus academic records and resources:
students, faculty, courses, enrollment, attendance, marks, timetable, rooms, bookings and reports.

**Course:** Software Construction & Development
**Team:** Taha Nawaz (015), Zohaib Khan (040)
**Interface:** Command Line (CLI) · **Storage:** SQLite · **Packages:** none (standard library only)

## Features
| Module | What it does |
|---|---|
| Student Management | Add, update, remove, search and display students (listed in ID order) |
| Faculty Management | Same for faculty members |
| Course & Enrollment | Manage courses; enroll and drop students; duplicate and capacity checks; assign a teacher to a course |
| Attendance & Grades | Mark attendance per class, attendance %, short-attendance list, marks and letter grades |
| Timetable & Rooms | Manage rooms; schedule classes with teacher and room conflict detection |
| Automatic Room Allocation | Picks the smallest free room of the right type that fits the course |
| Resource Booking | Reserve classrooms or labs for a time slot; overlapping bookings are rejected |
| Reports | Student, attendance, result, enrollment and resource reports, shown in a sensible fixed order, with CSV/text export |

## Getting Started
Requires **Python 3.10 or newer**. There is nothing to install.

```
python main.py            # run the application   (on Windows you can also use: py main.py)
python -m unittest        # run all tests
```
Data is saved in `data/campus.db` (created on first run). Exported reports go to `reports/`.
Neither is committed to Git.

## Using the Application
The main menu has seven options. Pick a number, answer the prompts, and use `0` to go back.
Invalid input is explained and asked again; it never closes the program.

```
============================================
  SMART CAMPUS MANAGEMENT SYSTEM
============================================
  1. Student Management
  2. Faculty Management
  3. Course & Enrollment
  4. Attendance & Grades
  5. Timetable & Room Allocation
  6. Resource Booking
  7. Reports
  0. Exit
```

A sensible first run, because each step needs the one before it:
1. **Faculty Management**: add a teacher (`F001`).
2. **Student Management**: add a student (`S001`).
3. **Course & Enrollment**: add a course (`CS101`), enroll `S001`, and assign `F001`.
4. **Timetable & Room Allocation**: add a room (`R101`), then add the class to the timetable, or let the system allocate a room.
5. **Resource Booking**: book a room for a one-off event.
6. **Attendance & Grades**: mark attendance for a class date and enter marks.
7. **Reports**: view or save any report.

Example of a conflict being caught (Timetable & Room Allocation > Add class to timetable):
```
Course code (e.g. CS101): CS101
Room ID (e.g. R101): R101
Day (Mon/Tue/Wed/Thu/Fri/Sat/Sun): mon
Start time (HH:MM): 10:00
End time (HH:MM): 11:30
Added entry 1: CS101 in R101, Mon 10:00-11:30.

Course code (e.g. CS101): CS102
Room ID (e.g. R101): R101
Day (Mon/Tue/Wed/Thu/Fri/Sat/Sun): mon
Start time (HH:MM): 11:00
End time (HH:MM): 12:00
Error: Room R101 is already used by CS101 at Mon 10:00-11:30.
```

## Rules
| Topic | Rule |
|---|---|
| IDs | Student `S001`, faculty `F001`, course `CS101`, room `R101`. Unique. |
| Time | `Mon`-`Sun`, 24-hour `HH:MM`. Back-to-back slots do not conflict. |
| Enrollment | No duplicate enrollment; a full course rejects new students. |
| Timetable | A teacher or room cannot have two overlapping classes. Room type must match the course (classroom or lab) and room capacity must cover the course. |
| Allocation | Smallest free room that fits; labs only for lab courses. |
| Booking | Room must be free of classes and other bookings; attendees must fit the room. |
| Attendance | % = present ÷ classes recorded for that student × 100. Below 75% is flagged SHORT. |
| Grades | Marks out of 100: A ≥ 85, B ≥ 75, C ≥ 65, D ≥ 50, otherwise F. |

Changing a room, course or teacher is rejected if it would break a class that is already scheduled.
Full details: [docs/requirements.md](docs/requirements.md).

## Project Structure
```
main.py        CLI entry point and main menu
cli/           Menus and console helpers (input, tables)
models/        Domain classes: Person > Student/Faculty, Room > Classroom/Lab, Course,
               TimeSlot, ScheduledClass, Booking, grading rules, report rows
services/      Business logic for each module (validation rules, conflicts, reports)
storage/       SQLite connection, schema and a generic repository
utils/         Validators, custom exceptions, table formatting, report export
tests/         Unit and end-to-end tests (unittest)
docs/          Requirements, design notes and presentation outline
```
Layers: `cli` → `services` → `storage` → SQLite, with `models` shared by all layers.
See [docs/design.md](docs/design.md) for diagrams.

## Software Construction Concepts
- **Classes and objects, inheritance:** `Person` → `Student`, `Faculty`; `Room` → `Classroom`, `Lab`.
- **Encapsulation:** models are frozen dataclasses that validate themselves, so an invalid object cannot exist.
- **Exception handling:** custom hierarchy in `utils/exceptions.py`; menus show errors instead of crashing.
- **Input validation:** `utils/validators.py`, used by both prompts and models.
- **Searching and sorting:** `services/base.py` (search, sort) and `services/report_service.py`.
- **File and data handling:** SQLite storage; CSV and text export.
- **Modular programming:** one responsibility per module; shared code reused (`RecordService`, `RecordMenu`).

## Testing
`python -m unittest` runs 75 tests: models, storage, every service, reports and file export,
plus end-to-end tests that drive the real menus with scripted keyboard input.

## Team and Contributions
- **Taha Nawaz (015):** project structure, CLI menu, student management, course and enrollment,
  timetable conflict detection, integration and system testing.
- **Zohaib Khan (040):** faculty management (including course assignments), attendance and grades,
  automatic room allocation, resource booking, reports, validation and module testing.
- Both: requirements, OOP design, debugging, documentation and presentation.

**About the Git history:** Taha and Zohaib are roommates and worked on the same laptop, so every
commit was made from one Git account (`Tahanawaz`) and GitHub shows a single author. To keep the
work traceable, each commit message names the team member whose module it contains
(for example "...by Zohaib khan").

## Development Log
Built in ten planned steps, one feature at a time. All commits were made from one Git account
(`Tahanawaz`) because the team shares one laptop. The last column shows whose module each commit
contains, following the commit messages and the project proposal.

| Step | Date | Commit | What was built | Module of |
|---|---|---|---|---|
| 1 | 2026-12-06 | `538b5d7` | Project start: folder structure, README, requirements, CLI menu skeleton | Taha |
| 2 | 2026-12-10 | `85a7a1a` | Validators, models (Person, Student, Faculty, Course, Room, TimeSlot), SQLite storage layer, tests | Both |
| 3 | 2026-12-12 | `788b82a` | Student management: service with search and sort, menu | Taha |
| 3-4 | 2026-12-12 | `48755ef` | Faculty management (service, menu, tests); course and enrollment management with duplicate and capacity checks | Zohaib (faculty), Taha (courses, enrollment) |
| 4 | 2026-12-14 | `3af01b9` | Assign faculty to courses; list a teacher's courses | Zohaib |
| 5 | 2026-12-15 | `999fd19` | Timetable and rooms, teacher and room conflict detection | Taha |
| 6 | 2026-12-18 | `6705988` | Automatic room allocation (smallest free room that fits) | Zohaib |
| 7 | 2026-12-18 | `59c1a4a` | Resource booking with conflict detection against classes and other bookings | Zohaib |
| 8 | 2026-12-20 | `8b5420e` | Attendance and grades: grading rules, attendance %, marks, menu | Zohaib |
| 9 | 2026-12-20 | `dfef436` | Reports (student, attendance, result, enrollment, resource), sorting, CSV/text export | Zohaib |
| 9 | 2026-12-20 | `be0262d` | Final menu integration, input-handling fix, safety net, end-to-end tests | Taha |
| 10 | 2026-12-21 | `9499220` | System testing, fixes for changes that broke scheduled classes, documentation (README, requirements, design, presentation outline); tagged `v1.0` | Both |

Run `git log --stat` for the full detail of each commit.

A detailed day-by-day task list for each team member is in [docs/work-breakdown.md](docs/work-breakdown.md).

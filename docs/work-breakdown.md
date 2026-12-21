# Work Breakdown: Day-by-Day Tasks

**Project:** Smart Campus Resource & Academic Management System
**Team:** Taha Nawaz (015) and Zohaib Khan (040)

Ownership follows section 6 of the project proposal. Taha and Zohaib share one laptop and one Git
account (`Tahanawaz`), so GitHub shows a single author; each commit message names the member whose
module it contains. See `README.md` for the full commit log.

## 1. Who owns what (from the proposal)
| Taha Nawaz (015) | Zohaib Khan (040) |
|---|---|
| Project structure and CLI menu | Faculty management |
| Student management | Attendance and grade management |
| Course and enrollment management | Automatic room allocation |
| Timetable conflict detection | Campus resource booking |
| Module integration and system testing | Reports, validation and module testing |

**Both:** requirements, OOP design, debugging, documentation, Git/GitHub and the final presentation.

## 2. Summary table
| Day | Step | Taha | Zohaib |
|---|---|---|---|
| 1 | Setup and requirements | Project structure, CLI menu skeleton | Requirements rules (grades, attendance, time format) |
| 2 | Core models and storage | Base models, storage layer | Faculty and room models, validators |
| 3 | Student and faculty management | **Student management** | **Faculty management** |
| 4 | Course and enrollment | **Courses and enrollment** | **Assign faculty to courses** |
| 5 | Timetable | **Timetable and conflict detection** | Tests for conflicts |
| 6 | Room allocation | Review and integration | **Automatic room allocation** |
| 7 | Resource booking | Shared availability check | **Resource booking** |
| 8 | Attendance and grades | Link to enrollment | **Attendance and grades** |
| 9 | Reports and final menu | **Final menu integration** | **Reports** |
| 10 | Testing, docs, release | **System testing** | **Module testing** |

## 3. Detailed tasks

### Day 1: Setup and requirements (2026-12-06)
**Owner:** Taha (structure, menu), both (requirements)
- Created the folder structure: `cli/`, `models/`, `services/`, `storage/`, `utils/`, `tests/`, `docs/`, `data/`.
- Wrote `README.md`, `.gitignore` and `docs/requirements.md` (ID formats, time format, grade scale, 75% attendance rule).
- Built the `main.py` menu skeleton and `utils/exceptions.py` (custom exception hierarchy).

### Day 2: Core models and storage (2026-12-10)
**Owner:** both (shared foundation)
- `utils/validators.py`: reusable input validation.
- Models: `Person` with `Student` and `Faculty` (inheritance), `Course`, `Room` with `Classroom` and `Lab`, `TimeSlot` (overlap rule).
- `storage/database.py` (SQLite schema) and `storage/repository.py` (generic add, get, update, delete).
- Tests: `test_models.py`, `test_storage.py`.

### Day 3: Student and faculty management (2026-12-12)
| Taha: Student management | Zohaib: Faculty management |
|---|---|
| `services/student_service.py` | `services/faculty_service.py` |
| `cli/student_menu.py` | `cli/faculty_menu.py` |
| Add, update, remove, search, sort, display | Same operations for faculty |

Shared code written here and reused by every later module: `services/base.py` (search, sort),
`cli/record_menu.py` (generic menu) and `cli/helpers.py` (prompts, tables). Tests: `test_services.py`.

### Day 4: Course and enrollment (2026-12-12 and 2026-12-14)
| Taha: Courses and enrollment | Zohaib: Faculty assignment |
|---|---|
| `services/course_service.py`, `services/enrollment_service.py`, `cli/course_menu.py` | `assign_faculty`, `unassign_faculty`, `courses_of_faculty` in the course service |
| Course CRUD; enroll and drop students | Assign or replace a course's teacher; list a teacher's courses |
| Duplicate enrollment and full-course checks | Unknown teacher or course rejected |
| `enrollments` table; cascade delete | Deleting a teacher clears the assignment |
| `tests/test_enrollment.py` | `tests/test_faculty_assignment.py` |

### Day 5: Timetable and conflict detection (2026-12-15)
**Owner:** Taha
- `models/scheduled_class.py`, `services/timetable_service.py`, `services/room_service.py`, `cli/timetable_menu.py`, `timetable` table.
- Rejects a teacher or room with two overlapping classes; back-to-back slots allowed.
- Room type must match the course; room capacity must cover the course; the course must have a teacher.
- Room management (add, update, remove, search) and timetable views by teacher or room.
- Tests: `tests/test_timetable.py`.

### Day 6: Automatic room allocation (2026-12-18)
**Owner:** Zohaib
- `services/allocation_service.py` and `free_rooms()` in the timetable service.
- Picks the smallest free room of the right type that fits; clear message if none is free.
- Menu options: auto-allocate a room, show available rooms for a time.
- Tests: `tests/test_allocation.py`.

### Day 7: Resource booking (2026-12-18)
**Owner:** Zohaib
- `models/booking.py`, `services/booking_service.py`, `cli/booking_menu.py`, `bookings` table.
- `services/availability.py`: one place that says when a room is busy (classes and bookings together), so booking, timetable and allocation always agree.
- Rejects bookings that overlap a class or another booking, or exceed the room's capacity; bookings can be cancelled.
- Tests: `tests/test_booking.py`.

### Day 8: Attendance and grades (2026-12-20)
**Owner:** Zohaib
- `models/grading.py` (grade scale, attendance rule), `services/attendance_service.py`, `services/grade_service.py`, `cli/attendance_menu.py`, `attendance` and `marks` tables.
- Mark attendance per class date (everyone present except those listed absent); attendance %; short-attendance list below 75%.
- Marks out of 100 for enrolled students; grades A, B, C, D, F.
- `require_number` and `require_date` validators (no future dates).
- Tests: `tests/test_attendance_grades.py`.

### Day 9: Reports and final menu (2026-12-20)
| Zohaib: Reports | Taha: Final menu integration |
|---|---|
| `services/report_service.py`, `models/reports.py`, `cli/report_menu.py` | `main.py`: removed the "coming soon" stub, added a safety net for unexpected errors |
| Student, attendance, result, enrollment and resource reports, each in a fixed default order | Fixed a crash on unusual digit input (for example `²`) |
| `utils/export.py`, `utils/table.py`: save as CSV or text | `tests/test_system.py`: end-to-end tests driving all menus with scripted input |
| `tests/test_reports.py` | |

### Day 10: Testing, documentation and release (2026-12-21)
| Taha: System testing | Zohaib: Module testing |
|---|---|
| Walked through every menu option (about 60 actions) on a fresh database | Unit tests for every module (75 tests in total across 11 test files) |
| Found and fixed bugs: changing a room, a course's capacity or room type, or a teacher no longer breaks classes already scheduled | Edge cases: empty data, deleting records that others depend on |
| Checked data survives a restart | Confirmed validation on every input |

**Both:** `README.md`, `docs/requirements.md`, `docs/design.md` (class and flow diagrams),
`docs/presentation.md` (slides and viva questions), tag `v1.0`.

### After v1.0: output polish
**Owner:** Taha. Console design: boxed main menu, `[n]` option labels, coloured success, error and
warning messages, aligned tables with coloured status words (`cli/style.py`). Colours appear only in a
real terminal, so exports and tests stay plain text.
Commits: `ea66e7b` (colour helpers), `8a19122` (menus, tables and messages), 2026-12-21.

## 4. Files by owner
| Owner | Files |
|---|---|
| Taha | `main.py`, `cli/helpers.py`, `cli/record_menu.py`, `cli/student_menu.py`, `cli/course_menu.py`, `cli/timetable_menu.py`, `cli/style.py`, `services/student_service.py`, `services/course_service.py`, `services/enrollment_service.py`, `services/timetable_service.py`, `services/room_service.py`, `models/scheduled_class.py`, `tests/test_enrollment.py`, `tests/test_timetable.py`, `tests/test_system.py` |
| Zohaib | `cli/faculty_menu.py`, `cli/attendance_menu.py`, `cli/booking_menu.py`, `cli/report_menu.py`, `services/faculty_service.py`, `services/allocation_service.py`, `services/availability.py`, `services/booking_service.py`, `services/attendance_service.py`, `services/grade_service.py`, `services/report_service.py`, `models/booking.py`, `models/grading.py`, `models/reports.py`, `utils/export.py`, `utils/table.py`, `tests/test_faculty_assignment.py`, `tests/test_allocation.py`, `tests/test_booking.py`, `tests/test_attendance_grades.py`, `tests/test_reports.py` |
| Both | `models/person.py`, `models/course.py`, `models/room.py`, `models/time_slot.py`, `storage/`, `utils/validators.py`, `utils/exceptions.py`, `services/base.py`, `tests/test_models.py`, `tests/test_storage.py`, `tests/test_services.py`, `docs/`, `README.md` |

## 5. Before the viva
Each member should be able to open their own files and explain how they work, and run the app live.
- **Taha:** how conflict detection works (`TimeSlot.overlaps`, `TimetableService`), enrollment rules, the menu structure.
- **Zohaib:** how room allocation picks a room (`free_rooms`), how `availability.py` combines classes and bookings, how grades and attendance are calculated, how reports are built and exported.
- **Both:** the layers (`cli` → `services` → `storage`), inheritance (`Person`, `Room`), encapsulation (frozen dataclasses), exceptions.

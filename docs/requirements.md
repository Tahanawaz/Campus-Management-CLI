# Requirements Specification

## 1. Scope
CLI-only Core Python application. Storage: SQLite (`data/campus.db`). No GUI. Standard library only.

## 2. Data Rules
- **Student:** ID `S` + 3 digits (`S001`); name, email, program, semester (1-8).
- **Faculty:** ID `F` + 3 digits (`F001`); name, email, department.
- **Course:** code `CS101` (2-4 letters + 3 digits); title, credit hours (1-4), capacity (1-500),
  room type (`classroom` | `lab`), teacher (optional, assigned later).
- **Room:** ID `R101` (letter + 3 digits); type (`classroom` | `lab`), capacity (1-500).
- **Booking:** room, day, start, end, booked by, purpose, expected attendees.
- IDs are unique; duplicates are rejected. Deleting a student, course or room also deletes the
  records that depend on it (enrollments, attendance, marks, classes, bookings).
  Deleting a teacher leaves their courses without a teacher.

## 3. Time Slots
- `day` (Mon-Sun) + `start` + `end` in 24-hour `HH:MM`, for example `Mon 10:00-11:30`.
- Two slots conflict if they are on the same day and `start1 < end2 and start2 < end1`.
- Back-to-back slots (end equals start) do not conflict. End must be after start.

## 4. Module Rules
**Enrollment:** a student cannot enroll twice in a course; a full course rejects new students;
capacity cannot be lowered below the number already enrolled.

**Faculty assignment:** a course has at most one teacher; assigning another replaces the first.
Rejected if the new teacher already teaches at a time the course is scheduled.

**Timetable:** a teacher or a room cannot have two overlapping classes. The course needs a teacher.
The room type must match the course and the room capacity must be at least the course capacity.
Changing a room, a course's capacity or room type, or a teacher is rejected if it would break a
class that is already scheduled.

**Room allocation:** choose the smallest free room of the right type with capacity >= course
capacity (ties by room ID). A free room has no class and no booking at that time.
A clear error is shown when none is available.

**Booking:** a room can be booked only when free of classes and other bookings; attendees must not
exceed room capacity; bookings can be cancelled. Booked rooms are not offered by allocation.

**Attendance:** per class date, everyone enrolled is present unless listed as absent;
re-marking a date updates it; dates cannot be in the future.
Percentage = present / classes recorded for that student x 100. Below 75% is flagged SHORT.

**Grades:** marks 0-100 for enrolled students; updating replaces the old marks.

| Marks | Grade |
|---|---|
| 85-100 | A |
| 75-84 | B |
| 65-74 | C |
| 50-64 | D |
| below 50 | F |

**Reports:** printed to the console and optionally saved as CSV or text in `reports/`.
| Report | Order |
|---|---|
| Student (courses, attendance, marks, grades) | by course code |
| Attendance (one course) | by student ID |
| Result (one course; ranks, average, highest, lowest) | by rank (highest marks first) |
| Enrollment (all courses; seats taken and left) | by course code |
| Resource (all rooms; classes, bookings, busy hours) | by room ID |

Lists (students, faculty, courses, rooms) are shown in ID or code order. The user is never asked how to
sort: every screen uses one fixed, sensible order. The services still accept other sort keys
(`sort_by`) and these are covered by tests.

## 5. Non-functional
- Input validation on every prompt; invalid input is explained and asked again, never a crash.
- Unexpected errors are caught at the main menu and the user returns to it.
- Custom exceptions: `ValidationError`, `DuplicateRecordError`, `NotFoundError`, `ConflictError`,
  `CapacityError` (all subclasses of `CampusError`).
- Modular code with OOP (inheritance, encapsulation) and tests written with `unittest`.

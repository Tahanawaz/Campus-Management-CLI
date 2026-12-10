# Requirements Specification

## 1. Scope
CLI-only Core Python application. Storage: SQLite (`data/campus.db`). No GUI.

## 2. Data Rules
- **Student ID:** `S` + 3 digits (e.g. `S001`). Fields: id, name, program, semester (1-8), email.
- **Faculty ID:** `F` + 3 digits. Fields: id, name, department, email.
- **Course code:** e.g. `CS101`. Fields: code, title, credit hours (1-4), capacity, room type (`classroom` | `lab`), faculty_id (optional).
- **Room ID:** e.g. `R101`. Fields: id, type (`classroom` | `lab`), capacity.
- IDs must be unique; duplicates are rejected.

## 3. Time Slots
- Format: `day` (Mon-Sun) + `start` + `end` in 24h `HH:MM`, e.g. `Mon 10:00-11:30`.
- Two slots conflict if same day and `start1 < end2 and start2 < end1`.
- Back-to-back slots (end == start) do not conflict.

## 4. Module Rules
**Enrollment:** a student cannot enroll twice in the same course; enrollment fails when course capacity is full.
**Timetable:** a teacher or a room cannot be assigned two overlapping slots.
**Room allocation:** choose the smallest available room with capacity >= class size; lab courses need a lab.
**Booking:** a room can be booked only for a free slot; overlapping bookings are rejected; bookings can be cancelled.
**Attendance:** percentage = present / total classes x 100. Below 75% is flagged as short attendance.
**Grades:** total marks out of 100.

| Marks | Grade |
|---|---|
| 85-100 | A |
| 75-84 | B |
| 65-74 | C |
| 50-64 | D |
| below 50 | F |

**Reports:** printed to console, with optional export to text/CSV; support sorting (name, ID, marks).

## 5. Non-functional
- Input validation on every prompt; invalid input never crashes the program.
- Custom exceptions: `ValidationError`, `DuplicateRecordError`, `ConflictError`, `CapacityError`, `NotFoundError`.
- Modular code, OOP (inheritance, encapsulation), unit tests with `unittest`.

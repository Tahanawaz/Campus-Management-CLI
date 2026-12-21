# Presentation Outline (about 10 minutes)

| # | Slide | Key points |
|---|---|---|
| 1 | Title | Smart Campus Resource & Academic Management System; team and roll numbers |
| 2 | Problem | Duplicate records, scheduling clashes, hard-to-find information |
| 3 | Objectives | Modular OOP app, conflict detection, room allocation, grades, reports |
| 4 | Features | The 8 modules and the main menu |
| 5 | Architecture | cli → services → storage → SQLite; models shared (docs/design.md) |
| 6 | OOP concepts | Inheritance, encapsulation, exceptions, validation, reuse |
| 7 | Live demo | Faculty, student, course, enroll, room, class, conflict, booking, attendance, marks, report |
| 8 | Testing | 75 tests, in-memory database, end-to-end tests with scripted input |
| 9 | Git history | 10-day plan, small commits, one feature per day |
| 10 | Future work | Login with roles, weighted marks, recurring bookings, GUI or web front end |

## Demo script (order matters)
1. Faculty `F001`, student `S001`. 2. Course `CS101` (30 seats), enroll `S001`, assign `F001`.
3. Room `R101` (40 seats). 4. Add the class Mon 10:00-11:30 in `R101`.
5. Try a second class at 11:00 in `R101`: show the conflict error.
6. Auto-allocate another course: show it choosing the smallest room that fits.
7. Book `R101` Tue 14:00-16:00; try an overlapping booking.
8. Mark attendance, enter marks (88 gives an A), open the result report and save it as CSV.

## Likely viva questions
| Question | Answer and where to show it |
|---|---|
| Where is inheritance? | `Person` → `Student`, `Faculty` in `models/person.py`; `Room` → `Classroom`, `Lab` in `models/room.py` |
| Where is encapsulation? | Frozen dataclasses that validate in `__post_init__`; the repository hides SQL |
| How is exception handling done? | `utils/exceptions.py` hierarchy; `run_menu` and `main.run_option` catch and report |
| How do you detect a timetable conflict? | `TimeSlot.overlaps`: same day and `start1 < end2 and start2 < end1`; used in `services/timetable_service.py` |
| How does room allocation choose? | `free_rooms` filters by type, capacity and free time, sorted smallest first; allocation takes the first |
| Why SQLite? | Enrollments, bookings and attendance reference other records; foreign keys keep them consistent |
| How is validation done? | `utils/validators.py` for prompts and models, so bad data is rejected everywhere |
| Where are searching and sorting? | `RecordService.search` and `.list(sort_by)`; report sorting in `ReportService` |
| How did you test it? | `python -m unittest`: unit tests per module and end-to-end tests that script the menus |
| What would you add next? | Login and roles, weighted marks, recurring bookings |

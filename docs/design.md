# Design Notes

## Layers
```
cli/       menus and prompts        (what the user sees)
services/  business rules           (conflicts, capacity, reports)
storage/   repository + SQLite      (saving and loading)
models/    validated domain objects (used by every layer)
```
A menu never touches SQL, and a service never prints. This keeps each layer testable on its own;
the tests use an in-memory SQLite database.

## Class diagram
```mermaid
classDiagram
    class Person { id; name; email }
    class Student { program; semester }
    class Faculty { department }
    Person <|-- Student
    Person <|-- Faculty

    class Room { id; capacity; room_type }
    class Classroom
    class Lab
    Room <|-- Classroom
    Room <|-- Lab

    class Course { code; title; credit_hours; capacity; room_type; faculty_id }
    class TimeSlot { day; start; end; overlaps(other); minutes }
    class ScheduledClass { id; course_code; room_id; slot }
    class Booking { id; room_id; slot; booked_by; purpose; attendees }

    Faculty "1" --> "0..*" Course : teaches
    Student "0..*" --> "0..*" Course : enrolled in
    Course "1" --> "0..*" ScheduledClass
    Room "1" --> "0..*" ScheduledClass
    Room "1" --> "0..*" Booking
    ScheduledClass --> TimeSlot
    Booking --> TimeSlot
```

## Services and how they depend on each other
```mermaid
flowchart LR
    Enrollment --> Attendance
    Enrollment --> Grades
    Course --> Timetable
    Room --> Timetable
    Timetable --> Allocation
    Availability[availability: classes + bookings] --> Timetable
    Availability --> Booking
    Attendance --> Reports
    Grades --> Reports
    Timetable --> Reports
    Booking --> Reports
```
`services/availability.py` is the single place that says when a room is busy, so the timetable,
automatic allocation and booking can never disagree.

## Database tables
`students`, `faculty`, `courses`, `rooms`, `enrollments`, `timetable`, `bookings`, `attendance`,
`marks`. Foreign keys cascade on delete, so no record is left pointing at something that is gone.

## Key design decisions
- **Frozen dataclasses** as models: validated once in `__post_init__`, immutable afterwards.
  Updates build a new object with `dataclasses.replace`, which validates again.
- **One generic `Repository`** for the simple tables, and one generic `RecordMenu` / `RecordService`
  for add, update, remove, search and sort. Students, faculty, courses and rooms reuse them.
- **One overlap rule:** `TimeSlot.overlaps` is used by the timetable, booking and allocation.
- **SQLite** instead of JSON because enrollments, bookings and attendance reference other records.

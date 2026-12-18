"""Timetable & Rooms menu."""

from cli.helpers import ask, print_table, run_menu
from cli.record_menu import RecordMenu
from models.room import Room
from models.time_slot import DAYS, parse_time
from models.time_slot import TimeSlot
from services.allocation_service import AllocationService
from services.room_service import RoomService
from services.timetable_service import TimetableService
from storage.repository import room_repository
from utils import validators as v

ROOM_TYPES = ("classroom", "lab")
ROOM_COLUMNS = [("id", "Room"), ("room_type", "Type"), ("capacity", "Seats")]
TIMETABLE_COLUMNS = [("id", "No"), ("day", "Day"), ("time", "Time"), ("room_id", "Room"),
                     ("course_code", "Course"), ("faculty_id", "Teacher")]


def _room_id(s):
    return v.require_match(s, r"[A-Z]\d{3}", "Room ID", "R101")


def build(connection):
    """Return the function that runs the Timetable & Rooms menu."""
    timetable = TimetableService(connection)
    allocation = AllocationService(connection, timetable)
    rooms = RecordMenu(
        title="Room",
        service=RoomService(room_repository(connection)),
        id_label="Room ID (e.g. R101)",
        id_check=_room_id,
        fields=[
            ("capacity", "Capacity", lambda s: v.require_int(s, "Capacity", 1, 500)),
            ("room_type", "Room type (classroom/lab)",
             lambda s: v.require_choice(s, ROOM_TYPES, "Room type")),
        ],
        columns=ROOM_COLUMNS,
        name_field="room_type",
    )

    def add_class():
        code = ask("Course code (e.g. CS101)",
                   lambda s: v.require_match(s, r"[A-Z]{2,4}\d{3}", "Course code", "CS101"))
        room_id = ask("Room ID (e.g. R101)", _room_id)
        day = ask(f"Day ({'/'.join(DAYS)})",
                  lambda s: v.require_choice(s, tuple(d.lower() for d in DAYS), "Day"))
        start = ask("Start time (HH:MM)", parse_time)
        end = ask("End time (HH:MM)", parse_time)
        entry = timetable.add(code, room_id, day, start, end)
        print(f"Added entry {entry.id}: {entry.course_code} in {entry.room_id}, {entry.day} {entry.time}.")

    def _ask_slot():
        day = ask(f"Day ({'/'.join(DAYS)})",
                  lambda s: v.require_choice(s, tuple(d.lower() for d in DAYS), "Day"))
        start = ask("Start time (HH:MM)", parse_time)
        end = ask("End time (HH:MM)", parse_time)
        return day, start, end

    def auto_allocate():
        code = ask("Course code (e.g. CS101)",
                   lambda s: v.require_match(s, r"[A-Z]{2,4}\d{3}", "Course code", "CS101"))
        entry = allocation.allocate(code, *_ask_slot())
        print(f"Allocated room {entry.room_id} to {entry.course_code} "
              f"({entry.day} {entry.time}), entry {entry.id}.")

    def available_rooms():
        day, start, end = _ask_slot()
        print_table(timetable.free_rooms(TimeSlot(day, start, end)), ROOM_COLUMNS)

    def remove_class():
        timetable.remove(ask("Entry number"))
        print("Removed.")

    def by_faculty():
        key = ask("Faculty ID (e.g. F001)",
                  lambda s: v.require_match(s, r"F\d{3}", "Faculty ID", "F001"))
        print_table(timetable.for_faculty(key), TIMETABLE_COLUMNS)

    def by_room():
        print_table(timetable.for_room(ask("Room ID (e.g. R101)", _room_id)), TIMETABLE_COLUMNS)

    return lambda: run_menu("Timetable & Rooms", [
        ("Manage rooms", rooms.run),
        ("Add class to timetable", add_class),
        ("Auto-allocate room for a course", auto_allocate),
        ("Show available rooms for a time", available_rooms),
        ("Remove class from timetable", remove_class),
        ("View full timetable", lambda: print_table(timetable.list_all(), TIMETABLE_COLUMNS)),
        ("View timetable of a teacher", by_faculty),
        ("View timetable of a room", by_room),
    ])

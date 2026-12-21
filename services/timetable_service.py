"""Timetable with teacher and room conflict detection."""

from models.scheduled_class import ScheduledClass
from models.time_slot import DAYS, TimeSlot
from services.availability import occupancy
from storage.repository import course_repository, faculty_repository, room_repository
from utils import validators as v
from utils.exceptions import CapacityError, ConflictError, NotFoundError, ValidationError

_SELECT = """
    SELECT t.id, t.course_code, t.room_id, t.day, t.start_time, t.end_time,
           c.faculty_id, f.name AS teacher_name
    FROM timetable t
    JOIN courses c ON c.code = t.course_code
    LEFT JOIN faculty f ON f.id = c.faculty_id
"""


class TimetableService:
    def __init__(self, connection):
        self._db = connection
        self._courses = course_repository(connection)
        self._rooms = room_repository(connection)
        self._faculty = faculty_repository(connection)

    def add(self, course_code, room_id, day, start, end):
        course = self._courses.get(course_code)
        room = self._rooms.get(room_id)
        slot = TimeSlot(day, start, end)
        self._check_fit(course, room)
        self._check_conflicts(course, room, slot)
        with self._db:
            cursor = self._db.execute(
                "INSERT INTO timetable (course_code, room_id, day, start_time, end_time) "
                "VALUES (?, ?, ?, ?, ?)",
                (course.code, room.id, slot.day, slot.start, slot.end),
            )
        return next(item for item in self.list_all() if item.id == cursor.lastrowid)

    def remove(self, entry_id):
        entry_id = v.require_int(entry_id, "Entry number", 1, 10**9)
        with self._db:
            cursor = self._db.execute("DELETE FROM timetable WHERE id = ?", (entry_id,))
        if cursor.rowcount == 0:
            raise NotFoundError(f"No timetable entry number {entry_id}.")

    def list_all(self):
        rows = self._db.execute(_SELECT).fetchall()
        entries = [
            ScheduledClass(r["id"], r["course_code"], r["room_id"], r["day"],
                           r["start_time"], r["end_time"], r["faculty_id"], r["teacher_name"])
            for r in rows
        ]
        return sorted(entries, key=lambda e: (DAYS.index(e.day), e.start, e.room_id))

    def for_faculty(self, faculty_id):
        key = self._faculty.get(faculty_id).id
        return [e for e in self.list_all() if e.faculty_id == key]

    def for_room(self, room_id):
        key = self._rooms.get(room_id).id
        return [e for e in self.list_all() if e.room_id == key]

    def check_room_change(self, room):
        """Raise if the changed room would no longer suit the classes already scheduled in it."""
        for entry in self.for_room(room.id):
            self._check_fit(self._courses.get(entry.course_code), room)

    def check_course_change(self, course):
        """Raise if the changed course would no longer fit the rooms it is scheduled in."""
        for entry in self.list_all():
            if entry.course_code == course.code:
                self._check_fit(course, self._rooms.get(entry.room_id))

    def check_teacher_change(self, course_code, faculty_id):
        """Raise if the new teacher already teaches at a time this course is scheduled."""
        entries = self.list_all()
        for mine in (e for e in entries if e.course_code == course_code):
            for other in (e for e in entries
                          if e.course_code != course_code and e.faculty_id == faculty_id):
                if mine.slot.overlaps(other.slot):
                    raise ConflictError(
                        f"Teacher {faculty_id} already teaches {other.course_code} "
                        f"at {other.day} {other.time}."
                    )

    def free_rooms(self, slot, room_type=None, min_capacity=1):
        """Rooms with no class overlapping `slot`, smallest first."""
        busy = {item.room_id for item in occupancy(self._db) if item.slot.overlaps(slot)}
        rooms = [
            room for room in self._rooms.list_all()
            if room.id not in busy
            and (room_type is None or room.room_type == room_type)
            and room.capacity >= min_capacity
        ]
        return sorted(rooms, key=lambda room: (room.capacity, room.id))

    @staticmethod
    def _check_fit(course, room):
        if room.room_type != course.room_type:
            raise ValidationError(
                f"{course.code} needs a {course.room_type}, but {room.id} is a {room.room_type}."
            )
        if room.capacity < course.capacity:
            raise CapacityError(
                f"{room.id} seats {room.capacity}, but {course.code} has {course.capacity} seats."
            )

    def _check_conflicts(self, course, room, slot):
        if not course.faculty_id:
            raise ValidationError(f"Assign a faculty member to {course.code} first.")
        for busy in occupancy(self._db):
            if busy.room_id == room.id and busy.slot.overlaps(slot):
                raise ConflictError(
                    f"Room {room.id} is already used by {busy.label} at {busy.slot}."
                )
        for other in self.list_all():
            if other.slot.overlaps(slot) and other.faculty_id == course.faculty_id:
                raise ConflictError(
                    f"Teacher {course.faculty_id} already teaches {other.course_code} "
                    f"at {other.day} {other.time}."
                )

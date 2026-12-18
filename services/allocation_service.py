"""Automatic room allocation: pick the smallest free room that fits a course."""

from models.time_slot import TimeSlot
from storage.repository import course_repository
from utils.exceptions import NotFoundError, ValidationError


class AllocationService:
    def __init__(self, connection, timetable):
        self._courses = course_repository(connection)
        self._timetable = timetable

    def allocate(self, course_code, day, start, end):
        """Add the course to the timetable in the best free room and return the entry."""
        course = self._courses.get(course_code)
        slot = TimeSlot(day, start, end)
        if not course.faculty_id:
            raise ValidationError(f"Assign a faculty member to {course.code} first.")
        rooms = self._timetable.free_rooms(slot, course.room_type, course.capacity)
        if not rooms:
            raise NotFoundError(
                f"No free {course.room_type} for {course.capacity} students on {slot}."
            )
        # Smallest suitable room first; the timetable re-checks the teacher conflict.
        return self._timetable.add(course.code, rooms[0].id, slot.day, slot.start, slot.end)

from dataclasses import replace

from models.course import Course
from services.base import RecordService
from utils.exceptions import CapacityError, NotFoundError


class CourseService(RecordService):
    model = Course
    search_fields = ("code", "title")
    sort_keys = ("code", "title", "credit_hours", "capacity")

    def __init__(self, repository, enrollments, faculty):
        super().__init__(repository)
        self._enrollments = enrollments
        self._faculty = faculty

    def update(self, key, **changes):
        capacity = changes.get("capacity")
        if capacity is not None:
            enrolled = len(self._enrollments.students_in(key))
            if int(capacity) < enrolled:
                raise CapacityError(f"{enrolled} students are already enrolled.")
        return super().update(key, **changes)

    def assign_faculty(self, course_code, faculty_id):
        """Assign or replace the teacher of a course."""
        faculty = self._faculty.get(faculty_id)
        return self._set_faculty(course_code, faculty.id)

    def unassign_faculty(self, course_code):
        if self.get(course_code).faculty_id is None:
            raise NotFoundError("This course has no faculty assigned.")
        return self._set_faculty(course_code, None)

    def courses_of_faculty(self, faculty_id):
        key = self._faculty.get(faculty_id).id
        return [course for course in self.list() if course.faculty_id == key]

    def _set_faculty(self, course_code, faculty_id):
        # RecordService.update skips None values, so replace the field directly.
        course = replace(self.get(course_code), faculty_id=faculty_id)
        self._repo.update(course)
        return course

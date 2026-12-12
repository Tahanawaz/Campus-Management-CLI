from models.course import Course
from services.base import RecordService
from utils.exceptions import CapacityError


class CourseService(RecordService):
    model = Course
    search_fields = ("code", "title")
    sort_keys = ("code", "title", "credit_hours", "capacity")

    def __init__(self, repository, enrollments):
        super().__init__(repository)
        self._enrollments = enrollments

    def update(self, key, **changes):
        capacity = changes.get("capacity")
        if capacity is not None:
            enrolled = len(self._enrollments.students_in(key))
            if int(capacity) < enrolled:
                raise CapacityError(f"{enrolled} students are already enrolled.")
        return super().update(key, **changes)

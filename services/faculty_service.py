from models.person import Faculty
from services.base import RecordService


class FacultyService(RecordService):
    model = Faculty
    search_fields = ("id", "name", "department", "email")
    sort_keys = ("id", "name", "department")

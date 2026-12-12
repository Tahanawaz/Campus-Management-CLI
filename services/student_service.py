from models.person import Student
from services.base import RecordService


class StudentService(RecordService):
    model = Student
    search_fields = ("id", "name", "program", "email")
    sort_keys = ("id", "name", "program", "semester")

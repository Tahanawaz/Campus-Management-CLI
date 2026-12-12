from cli.record_menu import RecordMenu
from services.faculty_service import FacultyService
from storage.repository import faculty_repository
from utils import validators as v


def build(connection):
    return RecordMenu(
        title="Faculty",
        service=FacultyService(faculty_repository(connection)),
        id_label="Faculty ID (e.g. F001)",
        id_check=lambda s: v.require_match(s, r"F\d{3}", "Faculty ID", "F001"),
        fields=[
            ("name", "Name", lambda s: v.require_text(s, "Name")),
            ("email", "Email", v.require_email),
            ("department", "Department", lambda s: v.require_text(s, "Department")),
        ],
        columns=[("id", "ID"), ("name", "Name"), ("department", "Department"), ("email", "Email")],
    )

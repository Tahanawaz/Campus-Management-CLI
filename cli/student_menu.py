from cli.record_menu import RecordMenu
from services.student_service import StudentService
from storage.repository import student_repository
from utils import validators as v


def build(connection):
    return RecordMenu(
        title="Student",
        service=StudentService(student_repository(connection)),
        id_label="Student ID (e.g. S001)",
        id_check=lambda s: v.require_match(s, r"S\d{3}", "Student ID", "S001"),
        fields=[
            ("name", "Name", lambda s: v.require_text(s, "Name")),
            ("email", "Email", v.require_email),
            ("program", "Program (e.g. BSSE)", lambda s: v.require_text(s, "Program")),
            ("semester", "Semester (1-8)", lambda s: v.require_int(s, "Semester", 1, 8)),
        ],
        columns=[("id", "ID"), ("name", "Name"), ("program", "Program"),
                 ("semester", "Sem"), ("email", "Email")],
    )

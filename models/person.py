"""Person base class with Student and Faculty subclasses."""

from dataclasses import dataclass

from utils import validators as v


@dataclass(frozen=True)
class Person:
    """Common fields. Instances are immutable, so data is always validated."""

    id: str
    name: str
    email: str

    def __post_init__(self):
        self._set("name", v.require_text(self.name, "Name"))
        self._set("email", v.require_email(self.email))

    def _set(self, field, value):
        object.__setattr__(self, field, value)


@dataclass(frozen=True)
class Student(Person):
    program: str
    semester: int

    def __post_init__(self):
        super().__post_init__()
        self._set("id", v.require_match(self.id, r"S\d{3}", "Student ID", "S001"))
        self._set("program", v.require_text(self.program, "Program"))
        self._set("semester", v.require_int(self.semester, "Semester", 1, 8))


@dataclass(frozen=True)
class Faculty(Person):
    department: str

    def __post_init__(self):
        super().__post_init__()
        self._set("id", v.require_match(self.id, r"F\d{3}", "Faculty ID", "F001"))
        self._set("department", v.require_text(self.department, "Department"))

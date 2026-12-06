"""Custom exceptions used across the Smart Campus system."""


class CampusError(Exception):
    """Base class for all application errors."""


class ValidationError(CampusError):
    """Raised when user input is invalid."""


class DuplicateRecordError(CampusError):
    """Raised when a record with the same ID already exists."""


class NotFoundError(CampusError):
    """Raised when a requested record does not exist."""


class ConflictError(CampusError):
    """Raised on timetable or booking conflicts."""


class CapacityError(CampusError):
    """Raised when capacity is exceeded or insufficient."""

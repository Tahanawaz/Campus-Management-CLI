"""Generic create/read/update/delete for one table."""

import sqlite3
from dataclasses import asdict

from models.course import Course
from models.person import Faculty, Student
from models.room import Room
from utils.exceptions import DuplicateRecordError, NotFoundError, ValidationError


class Repository:
    def __init__(self, connection, table, key, factory):
        self._db = connection
        self._table = table
        self._key = key
        self._factory = factory

    def add(self, item):
        data = asdict(item)
        columns = ", ".join(data)
        marks = ", ".join("?" for _ in data)
        self._write(f"INSERT INTO {self._table} ({columns}) VALUES ({marks})", list(data.values()))

    def get(self, key):
        row = self._db.execute(
            f"SELECT * FROM {self._table} WHERE {self._key} = ?", (key.strip().upper(),)
        ).fetchone()
        if row is None:
            raise NotFoundError(f"No record '{key}' in {self._table}.")
        return self._factory(**dict(row))

    def list_all(self):
        rows = self._db.execute(f"SELECT * FROM {self._table} ORDER BY {self._key}")
        return [self._factory(**dict(row)) for row in rows]

    def update(self, item):
        data = asdict(item)
        key = data.pop(self._key)
        self.get(key)
        assignments = ", ".join(f"{column} = ?" for column in data)
        self._write(
            f"UPDATE {self._table} SET {assignments} WHERE {self._key} = ?",
            [*data.values(), key],
        )

    def delete(self, key):
        item = self.get(key)
        self._write(f"DELETE FROM {self._table} WHERE {self._key} = ?", [getattr(item, self._key)])

    def _write(self, sql, values):
        try:
            with self._db:
                self._db.execute(sql, values)
        except sqlite3.IntegrityError as err:
            if "UNIQUE" in str(err):
                raise DuplicateRecordError(f"Record already exists in {self._table}.") from err
            raise ValidationError(f"Invalid reference in {self._table}: {err}") from err


def student_repository(connection):
    return Repository(connection, "students", "id", Student)


def faculty_repository(connection):
    return Repository(connection, "faculty", "id", Faculty)


def course_repository(connection):
    return Repository(connection, "courses", "code", Course)


def room_repository(connection):
    return Repository(connection, "rooms", "id", Room.create)

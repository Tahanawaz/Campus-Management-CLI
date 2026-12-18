"""One-off booking of classrooms and labs."""

from models.booking import Booking
from models.time_slot import DAYS
from services.availability import occupancy
from storage.repository import room_repository
from utils import validators as v
from utils.exceptions import CapacityError, ConflictError, NotFoundError


class BookingService:
    def __init__(self, connection):
        self._db = connection
        self._rooms = room_repository(connection)

    def book(self, room_id, day, start, end, booked_by, purpose, attendees):
        room = self._rooms.get(room_id)
        booking = Booking(None, room.id, day, start, end, booked_by, purpose, attendees)
        if booking.attendees > room.capacity:
            raise CapacityError(f"{room.id} seats {room.capacity}, not {booking.attendees}.")
        for busy in occupancy(self._db):
            if busy.room_id == room.id and busy.slot.overlaps(booking.slot):
                raise ConflictError(
                    f"Room {room.id} is already used by {busy.label} at {busy.slot}."
                )
        with self._db:
            cursor = self._db.execute(
                "INSERT INTO bookings (room_id, day, start_time, end_time, booked_by, purpose, attendees) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (booking.room_id, booking.day, booking.start, booking.end,
                 booking.booked_by, booking.purpose, booking.attendees),
            )
        return next(item for item in self.list_all() if item.id == cursor.lastrowid)

    def cancel(self, booking_id):
        booking_id = v.require_int(booking_id, "Booking number", 1, 10**9)
        with self._db:
            cursor = self._db.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
        if cursor.rowcount == 0:
            raise NotFoundError(f"No booking number {booking_id}.")

    def list_all(self):
        rows = self._db.execute(
            "SELECT id, room_id, day, start_time, end_time, booked_by, purpose, attendees FROM bookings"
        ).fetchall()
        bookings = [Booking(*tuple(row)) for row in rows]
        return sorted(bookings, key=lambda b: (DAYS.index(b.day), b.start, b.room_id))

    def for_room(self, room_id):
        key = self._rooms.get(room_id).id
        return [booking for booking in self.list_all() if booking.room_id == key]

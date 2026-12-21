"""Resource Booking menu."""

from cli import style
from cli.helpers import ask, ask_slot, check_room_id, print_table, run_menu
from models.time_slot import TimeSlot
from services.booking_service import BookingService
from services.timetable_service import TimetableService
from utils import validators as v

BOOKING_COLUMNS = [("id", "No"), ("day", "Day"), ("time", "Time"), ("room_id", "Room"),
                   ("booked_by", "Booked by"), ("purpose", "Purpose"), ("attendees", "People")]
ROOM_COLUMNS = [("id", "Room"), ("room_type", "Type"), ("capacity", "Seats")]


def build(connection):
    """Return the function that runs the Resource Booking menu."""
    bookings = BookingService(connection)
    timetable = TimetableService(connection)

    def book():
        room_id = ask("Room ID (e.g. R101)", check_room_id)
        day, start, end = ask_slot()
        booked_by = ask("Booked by", lambda s: v.require_text(s, "Booked by"))
        purpose = ask("Purpose", lambda s: v.require_text(s, "Purpose"))
        attendees = ask("Expected attendees", lambda s: v.require_int(s, "Attendees", 1, 500))
        item = bookings.book(room_id, day, start, end, booked_by, purpose, attendees)
        print(style.ok(f"Booked {item.room_id} on {item.day} {item.time}, booking {item.id}."))

    def cancel():
        bookings.cancel(ask("Booking number"))
        print(style.ok("Booking cancelled."))

    def available():
        day, start, end = ask_slot()
        print_table(timetable.free_rooms(TimeSlot(day, start, end)), ROOM_COLUMNS)

    return lambda: run_menu("Resource Booking", [
        ("Book a room", book),
        ("Cancel a booking", cancel),
        ("View all bookings", lambda: print_table(bookings.list_all(), BOOKING_COLUMNS)),
        ("View bookings of a room",
         lambda: print_table(bookings.for_room(ask("Room ID (e.g. R101)", check_room_id)),
                             BOOKING_COLUMNS)),
        ("Show available rooms for a time", available),
    ])

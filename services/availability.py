"""Which rooms are in use and when: timetable classes and one-off bookings together."""

from dataclasses import dataclass

from models.time_slot import TimeSlot


@dataclass(frozen=True)
class Occupancy:
    room_id: str
    slot: TimeSlot
    label: str


def occupancy(connection):
    """Every time a room is taken, from both the timetable and the bookings."""
    busy = []
    for row in connection.execute(
        "SELECT room_id, day, start_time, end_time, course_code FROM timetable"
    ):
        busy.append(Occupancy(row["room_id"], TimeSlot(row["day"], row["start_time"], row["end_time"]),
                              row["course_code"]))
    for row in connection.execute(
        "SELECT id, room_id, day, start_time, end_time, booked_by FROM bookings"
    ):
        busy.append(Occupancy(row["room_id"], TimeSlot(row["day"], row["start_time"], row["end_time"]),
                              f"booking {row['id']} ({row['booked_by']})"))
    return busy

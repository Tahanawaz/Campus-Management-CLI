from models.room import Room
from services.base import RecordService


class RoomService(RecordService):
    model = staticmethod(Room.create)
    search_fields = ("id", "room_type")
    sort_keys = ("id", "capacity", "room_type")

    def __init__(self, repository, timetable=None):
        super().__init__(repository)
        self._timetable = timetable

    def update(self, key, capacity=None, room_type=None):
        """Rebuild the room, because the room type is fixed by its subclass."""
        room = self._repo.get(key)
        updated = Room.create(
            room.id,
            room.capacity if capacity is None else capacity,
            room.room_type if room_type is None else room_type,
        )
        if self._timetable:
            self._timetable.check_room_change(updated)
        self._repo.update(updated)
        return updated

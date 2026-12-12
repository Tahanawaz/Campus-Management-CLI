"""Shared add / update / remove / search / sort logic for simple records."""

from dataclasses import replace

from utils.exceptions import ValidationError


class RecordService:
    """Subclasses set `model`, `search_fields` and `sort_keys`."""

    model = None
    search_fields = ()
    sort_keys = ("id",)

    def __init__(self, repository):
        self._repo = repository

    def add(self, **data):
        item = self.model(**data)
        self._repo.add(item)
        return item

    def get(self, key):
        return self._repo.get(key)

    def update(self, key, **changes):
        """Apply the given changes; None values are ignored. The ID cannot change."""
        item = self._repo.get(key)
        changes = {name: value for name, value in changes.items() if value is not None}
        updated = replace(item, **changes)
        self._repo.update(updated)
        return updated

    def remove(self, key):
        self._repo.delete(key)

    def list(self, sort_by=None):
        sort_by = sort_by or self.sort_keys[0]
        if sort_by not in self.sort_keys:
            raise ValidationError(f"Sort by one of: {', '.join(self.sort_keys)}.")
        return sorted(self._repo.list_all(), key=lambda item: _sortable(getattr(item, sort_by)))

    def search(self, query):
        """Case-insensitive substring match on any of the search fields."""
        query = query.strip().lower()
        if not query:
            raise ValidationError("Search text cannot be empty.")
        return [
            item
            for item in self.list()
            if any(query in str(getattr(item, field)).lower() for field in self.search_fields)
        ]


def _sortable(value):
    return value.lower() if isinstance(value, str) else value

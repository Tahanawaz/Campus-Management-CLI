"""Add / update / remove / search / list menu for any RecordService."""

from cli import style
from cli.helpers import ask, confirm, print_table, run_menu


class RecordMenu:
    """`fields` is a list of (attribute, label, check) for everything except the key."""

    def __init__(self, title, service, id_label, id_check, fields, columns,
                 key_field="id", name_field="name"):
        self.title = title
        self.service = service
        self.id_label = id_label
        self.id_check = id_check
        self.fields = fields
        self.columns = columns
        self.key_field = key_field
        self.name_field = name_field

    def run(self):
        singular = self.title.lower()
        run_menu(self.title, [
            (f"Add {singular}", self.add),
            (f"Update {singular}", self.update),
            (f"Remove {singular}", self.remove),
            (f"Search {singular}s", self.search),
            (f"Display all {singular}s", self.show_all),
        ])

    def add(self):
        data = {self.key_field: ask(self.id_label, self.id_check)}
        for attr, label, check in self.fields:
            data[attr] = ask(label, check)
        item = self.service.add(**data)
        print(style.ok(f"Added {getattr(item, self.key_field)}."))

    def update(self):
        key = ask(self.id_label, self.id_check)
        current = self.service.get(key)
        print(style.dim("Press Enter to keep the current value."))
        changes = {}
        for attr, label, check in self.fields:
            changes[attr] = ask(f"{label} [{getattr(current, attr)}]", check, blank_ok=True)
        self.service.update(key, **changes)
        print(style.ok(f"Updated {getattr(current, self.key_field)}."))

    def remove(self):
        key = ask(self.id_label, self.id_check)
        item = self.service.get(key)
        if confirm(f"Remove {getattr(item, self.key_field)} ({getattr(item, self.name_field)})?"):
            self.service.remove(key)
            print(style.ok("Removed."))
        else:
            print(style.dim("Cancelled."))

    def search(self):
        query = ask("Search text (ID, name, etc.)")
        print_table(self.service.search(query), self.columns)

    def show_all(self):
        options = ", ".join(self.service.sort_keys)
        sort_by = input(f"Sort by ({options}) [{self.service.sort_keys[0]}]: ").strip().lower() or None
        print_table(self.service.list(sort_by), self.columns)

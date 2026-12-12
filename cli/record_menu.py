"""Add / update / remove / search / list menu for any RecordService."""

from cli.helpers import ask, confirm, print_table, run_menu


class RecordMenu:
    """`fields` is a list of (attribute, label, check) for everything except the ID."""

    def __init__(self, title, service, id_label, id_check, fields, columns):
        self.title = title
        self.service = service
        self.id_label = id_label
        self.id_check = id_check
        self.fields = fields
        self.columns = columns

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
        data = {"id": ask(self.id_label, self.id_check)}
        for attr, label, check in self.fields:
            data[attr] = ask(label, check)
        item = self.service.add(**data)
        print(f"Added {item.id}.")

    def update(self):
        key = ask(self.id_label, self.id_check)
        current = self.service.get(key)
        print("Press Enter to keep the current value.")
        changes = {}
        for attr, label, check in self.fields:
            changes[attr] = ask(f"{label} [{getattr(current, attr)}]", check, blank_ok=True)
        self.service.update(key, **changes)
        print(f"Updated {current.id}.")

    def remove(self):
        key = ask(self.id_label, self.id_check)
        item = self.service.get(key)
        if confirm(f"Remove {item.id} ({item.name})?"):
            self.service.remove(key)
            print("Removed.")
        else:
            print("Cancelled.")

    def search(self):
        query = ask("Search text (ID, name, etc.)")
        print_table(self.service.search(query), self.columns)

    def show_all(self):
        options = ", ".join(self.service.sort_keys)
        sort_by = input(f"Sort by ({options}) [{self.service.sort_keys[0]}]: ").strip().lower() or None
        print_table(self.service.list(sort_by), self.columns)

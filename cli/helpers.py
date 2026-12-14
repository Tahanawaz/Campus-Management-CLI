"""Console input/output helpers shared by all menus."""

from utils.exceptions import CampusError


def ask(label, check=None, blank_ok=False):
    """Prompt until the input passes `check`. With blank_ok, an empty answer returns None."""
    while True:
        raw = input(f"{label}: ").strip()
        if blank_ok and not raw:
            return None
        try:
            return check(raw) if check else raw
        except CampusError as err:
            print(f"  ! {err}")


def confirm(question):
    return input(f"{question} (y/n): ").strip().lower() == "y"


def print_table(items, columns):
    """Print dataclass items. `columns` is a list of (attribute, header)."""
    if not items:
        print("  No records found.")
        return
    rows = [["-" if getattr(item, attr) is None else str(getattr(item, attr))
             for attr, _ in columns] for item in items]
    widths = [max(len(header), *(len(row[i]) for row in rows)) for i, (_, header) in enumerate(columns)]
    line = "  ".join(header.ljust(width) for (_, header), width in zip(columns, widths))
    print("\n" + line)
    print("-" * len(line))
    for row in rows:
        print("  ".join(cell.ljust(width) for cell, width in zip(row, widths)))
    print(f"\n{len(rows)} record(s).")


def run_menu(title, actions):
    """Show numbered `actions` ([(label, function)]) until the user picks Back."""
    while True:
        print(f"\n--- {title} ---")
        for number, (label, _) in enumerate(actions, 1):
            print(f"  {number}. {label}")
        print("  0. Back")
        choice = input("Select an option: ").strip()
        if choice == "0":
            return
        if not choice.isdigit() or not 1 <= int(choice) <= len(actions):
            print("Invalid choice, please try again.")
            continue
        try:
            actions[int(choice) - 1][1]()
        except CampusError as err:
            print(f"Error: {err}")

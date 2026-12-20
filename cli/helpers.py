"""Console input/output helpers shared by all menus."""

from models.time_slot import DAYS, parse_time
from utils import validators as v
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


def ask_student_id():
    return ask("Student ID (e.g. S001)",
               lambda s: v.require_match(s, r"S\d{3}", "Student ID", "S001"))


def ask_course_code():
    return ask("Course code (e.g. CS101)",
               lambda s: v.require_match(s, r"[A-Z]{2,4}\d{3}", "Course code", "CS101"))


def check_room_id(value):
    return v.require_match(value, r"[A-Z]\d{3}", "Room ID", "R101")


def ask_slot():
    """Ask for a day and start/end time; returns (day, start, end)."""
    day = ask(f"Day ({'/'.join(DAYS)})",
              lambda s: v.require_choice(s, tuple(d.lower() for d in DAYS), "Day"))
    start = ask("Start time (HH:MM)", parse_time)
    end = ask("End time (HH:MM)", parse_time)
    return day, start, end

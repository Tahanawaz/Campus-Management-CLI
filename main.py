"""Smart Campus Resource & Academic Management System - CLI entry point."""

from cli import (attendance_menu, booking_menu, course_menu, faculty_menu, report_menu,
                 student_menu, timetable_menu)
from storage.database import connect
from utils.exceptions import CampusError


def build_menu(connection):
    return {
        "1": ("Student Management", student_menu.build(connection).run),
        "2": ("Faculty Management", faculty_menu.build(connection).run),
        "3": ("Course & Enrollment", course_menu.build(connection)),
        "4": ("Attendance & Grades", attendance_menu.build(connection)),
        "5": ("Timetable & Room Allocation", timetable_menu.build(connection)),
        "6": ("Resource Booking", booking_menu.build(connection)),
        "7": ("Reports", report_menu.build(connection)),
    }


def print_menu(menu):
    print("\n" + "=" * 44)
    print("  SMART CAMPUS MANAGEMENT SYSTEM")
    print("=" * 44)
    for key, (label, _) in menu.items():
        print(f"  {key}. {label}")
    print("  0. Exit")


def run_option(action):
    """Run one menu action. Errors are reported and the user returns to the main menu."""
    try:
        action()
    except CampusError as err:
        print(f"Error: {err}")
    except Exception as err:  # last line of defence: never crash on a menu action
        print(f"Unexpected error ({type(err).__name__}): {err}. Returning to the main menu.")


def main():
    connection = connect()
    menu = build_menu(connection)
    try:
        while True:
            print_menu(menu)
            choice = input("Select an option: ").strip()
            if choice == "0":
                break
            if choice not in menu:
                print("Invalid choice, please try again.")
                continue
            run_option(menu[choice][1])
    except (EOFError, KeyboardInterrupt):
        print()
    finally:
        connection.close()
    print("Goodbye!")


if __name__ == "__main__":
    main()

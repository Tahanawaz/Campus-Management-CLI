"""Smart Campus Resource & Academic Management System - CLI entry point."""

from utils.exceptions import CampusError


def student_menu():
    print("\n[Student Management] - coming soon")


def faculty_menu():
    print("\n[Faculty Management] - coming soon")


def course_menu():
    print("\n[Course & Enrollment] - coming soon")


def attendance_menu():
    print("\n[Attendance & Grades] - coming soon")


def timetable_menu():
    print("\n[Timetable & Room Allocation] - coming soon")


def booking_menu():
    print("\n[Resource Booking] - coming soon")


def report_menu():
    print("\n[Reports] - coming soon")


MENU = {
    "1": ("Student Management", student_menu),
    "2": ("Faculty Management", faculty_menu),
    "3": ("Course & Enrollment", course_menu),
    "4": ("Attendance & Grades", attendance_menu),
    "5": ("Timetable & Room Allocation", timetable_menu),
    "6": ("Resource Booking", booking_menu),
    "7": ("Reports", report_menu),
}


def print_menu():
    print("\n" + "=" * 44)
    print("  SMART CAMPUS MANAGEMENT SYSTEM")
    print("=" * 44)
    for key, (label, _) in MENU.items():
        print(f"  {key}. {label}")
    print("  0. Exit")


def main():
    while True:
        print_menu()
        choice = input("Select an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        if choice not in MENU:
            print("Invalid choice, please try again.")
            continue
        try:
            MENU[choice][1]()
        except CampusError as err:
            print(f"Error: {err}")


if __name__ == "__main__":
    main()

"""Reports menu: print a report, then optionally save it to a file."""

from cli import style
from cli.helpers import ask_course_code, ask_student_id, print_table, run_menu
from services import report_service as rs
from services.report_service import ReportService
from utils.export import FORMATS, export_report


def _ask_sort(options):
    return input(f"Sort by ({', '.join(options)}) [{options[0]}]: ").strip().lower() or None


def _show(report):
    print("\n" + style.heading(report.title))
    print(style.dim("=" * len(report.title)))
    print_table(report.rows, report.columns)
    for line in report.footer:
        print(style.dim(f"  {line}"))
    if not report.rows:
        return
    choice = input(f"Save to file? ({'/'.join(FORMATS)}, Enter to skip): ").strip().lower()
    if choice:
        print(style.ok(f"Saved: {export_report(report, choice)}"))


def build(connection):
    """Return the function that runs the Reports menu."""
    reports = ReportService(connection)

    def student():
        key = ask_student_id()
        _show(reports.student_report(key, _ask_sort(rs.STUDENT_SORTS)))

    def attendance():
        code = ask_course_code()
        _show(reports.attendance_report(code, _ask_sort(rs.ATTENDANCE_SORTS)))

    def results():
        code = ask_course_code()
        _show(reports.result_report(code, _ask_sort(rs.RESULT_SORTS)))

    return lambda: run_menu("Reports", [
        ("Student report", student),
        ("Attendance report (a course)", attendance),
        ("Result report (a course)", results),
        ("Enrollment report (all courses)",
         lambda: _show(reports.enrollment_report(_ask_sort(rs.ENROLLMENT_SORTS)))),
        ("Resource report (all rooms)",
         lambda: _show(reports.resource_report(_ask_sort(rs.RESOURCE_SORTS)))),
    ])

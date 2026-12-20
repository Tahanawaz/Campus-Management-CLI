"""Save a Report to the reports/ folder as CSV or plain text."""

import csv
from datetime import datetime
from pathlib import Path

from utils import validators as v
from utils.table import format_table

REPORT_DIR = Path(__file__).resolve().parent.parent / "reports"
FORMATS = ("csv", "txt")


def export_report(report, fmt, folder=REPORT_DIR, now=None):
    """Write the report and return the file path."""
    fmt = v.require_choice(fmt, FORMATS, "Format")
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    stamp = (now or datetime.now()).strftime("%Y%m%d_%H%M%S")
    path = folder / f"{report.name}_{stamp}.{fmt}"
    if fmt == "csv":
        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(header for _, header in report.columns)
            for row in report.rows:
                writer.writerow("" if getattr(row, attr) is None else getattr(row, attr)
                                for attr, _ in report.columns)
    else:
        lines = [report.title, "=" * len(report.title), ""]
        lines += format_table(report.rows, report.columns) if report.rows else ["No records."]
        if report.footer:
            lines += ["", *report.footer]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path

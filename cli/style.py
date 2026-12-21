"""Terminal colours. Colours are used only on a real terminal (and never if NO_COLOR is set),
so piped output, tests and exported files stay plain text."""

import os
import re
import sys

_CODES = {"bold": "1", "dim": "2", "red": "31", "green": "32", "yellow": "33", "cyan": "36"}

_STATUS_COLOURS = (
    (re.compile(r"\b(SHORT|FULL)\b"), "red"),
    (re.compile(r"\b(OK|OPEN)\b"), "green"),
    (re.compile(r"\b(EMPTY)\b"), "yellow"),
)


def enabled():
    if "NO_COLOR" in os.environ:
        return False
    return bool(os.environ.get("FORCE_COLOR")) or sys.stdout.isatty()


def enable_windows_colours():
    """Turn on ANSI colour support in the Windows console (no effect elsewhere)."""
    if os.name != "nt":
        return
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    except (AttributeError, OSError):
        pass


def paint(text, *styles):
    if not enabled():
        return text
    start = "".join(f"\x1b[{_CODES[name]}m" for name in styles)
    return f"{start}{text}\x1b[0m"


def ok(text):
    return paint(text, "green")


def error(text):
    return paint(text, "red", "bold")


def warn(text):
    return paint(text, "yellow")


def heading(text):
    return paint(text, "bold", "cyan")


def dim(text):
    return paint(text, "dim")


def highlight_status(line):
    """Colour status words such as SHORT, FULL, OK, OPEN and EMPTY inside a table row."""
    for pattern, colour in _STATUS_COLOURS:
        line = pattern.sub(lambda match: paint(match.group(0), colour), line)
    return line

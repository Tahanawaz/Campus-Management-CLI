"""Plain-text table formatting, shared by the console and the text export."""


def format_table(items, columns):
    """Return table lines for dataclass items. `columns` is a list of (attribute, header)."""
    rows = [["-" if getattr(item, attr) is None else str(getattr(item, attr))
             for attr, _ in columns] for item in items]
    widths = [max([len(header), *(len(row[i]) for row in rows)])
              for i, (_, header) in enumerate(columns)]
    line = "  ".join(header.ljust(width) for (_, header), width in zip(columns, widths))
    body = ["  ".join(cell.ljust(width) for cell, width in zip(row, widths)) for row in rows]
    return [line, "-" * len(line), *body]

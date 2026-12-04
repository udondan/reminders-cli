#!/usr/bin/env python3
"""Remove DA lines from an LCOV file for source lines annotated with
LCOV_EXCL_LINE, or within LCOV_EXCL_START / LCOV_EXCL_STOP blocks.

Usage: filter-lcov.py <input.info> <output.info>
"""

import sys


def excluded_lines(source_path):
    """Return the set of 1-based line numbers excluded in source_path."""
    try:
        with open(source_path, encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
    except OSError:
        return set()

    excluded = set()
    inside = False
    for lineno, text in enumerate(lines, start=1):
        stripped = text.rstrip()
        if "LCOV_EXCL_START" in stripped:
            inside = True
        if inside:
            excluded.add(lineno)
        if "LCOV_EXCL_STOP" in stripped:
            inside = False
        if "LCOV_EXCL_LINE" in stripped:
            excluded.add(lineno)
    return excluded


def filter_lcov(in_path, out_path):
    with open(in_path, encoding="utf-8") as fh:
        raw = fh.read()

    out_lines = []
    current_source = None
    excl = set()

    for line in raw.splitlines(keepends=True):
        if line.startswith("SF:"):
            current_source = line[3:].rstrip()
            excl = excluded_lines(current_source)
            out_lines.append(line)
        elif line.startswith("DA:"):
            parts = line[3:].split(",", 1)
            lineno = int(parts[0])
            if lineno not in excl:
                out_lines.append(line)
        else:
            out_lines.append(line)

    with open(out_path, "w", encoding="utf-8") as fh:
        fh.writelines(out_lines)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <input.info> <output.info>", file=sys.stderr)
        sys.exit(1)
    filter_lcov(sys.argv[1], sys.argv[2])

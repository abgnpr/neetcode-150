#!/usr/bin/env python3
"""Collapse all Tests and Timeit code cells in one or more Jupyter notebooks.

Usage:
    uv run python collapse_tests_timeits.py "notebooks/Binary Search.java.ipynb"
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

import nbformat

SECTION_HEADING_RE = re.compile(r"^###\s+(?:tests|timeits?)$", re.IGNORECASE)


def is_target_heading(cell: nbformat.NotebookNode) -> bool:
    if cell.cell_type != "markdown":
        return False
    lines = cell.source.strip().splitlines()
    return bool(lines) and bool(SECTION_HEADING_RE.fullmatch(lines[0].strip()))


def collapse_cell(cell: nbformat.NotebookNode) -> bool:
    meta = dict(cell.metadata)
    jupyter = dict(meta.get("jupyter", {}))
    changed = meta.get("collapsed") is not True or jupyter.get("source_hidden") is not True
    if not changed:
        return False
    meta["collapsed"] = True
    jupyter["source_hidden"] = True
    meta["jupyter"] = jupyter
    cell.metadata = meta
    return True


def collapse_notebook(path: Path) -> list[tuple[int, str, str]]:
    nb = nbformat.read(path, as_version=4)
    updated: list[tuple[int, str, str]] = []

    i = 0
    while i < len(nb.cells):
        cell = nb.cells[i]
        if is_target_heading(cell):
            heading = cell.source.strip().splitlines()[0].strip()
            j = i + 1
            while j < len(nb.cells) and nb.cells[j].cell_type == "code":
                target = nb.cells[j]
                if collapse_cell(target):
                    updated.append((j, target.get("id", ""), heading))
                j += 1
            i = j
        else:
            i += 1

    if updated:
        nbformat.validate(nb)
        nbformat.write(nb, path)

    return updated


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Collapse all Tests and Timeit code cells in a Jupyter notebook."
    )
    parser.add_argument(
        "notebooks",
        nargs="+",
        type=Path,
        help="Path(s) to .ipynb notebook file(s).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    exit_code = 0

    for path in args.notebooks:
        if not path.is_file():
            print(f"Error: file not found: {path}", file=sys.stderr)
            exit_code = 1
            continue
        if path.suffix != ".ipynb":
            print(f"Error: not an .ipynb file: {path}", file=sys.stderr)
            exit_code = 1
            continue

        updated = collapse_notebook(path)
        if not updated:
            print(f"No changes needed: {path}")
            continue

        print(f"Collapsed {len(updated)} cell(s) in {path}:")
        for index, cell_id, heading in updated:
            label = f" ({cell_id})" if cell_id else ""
            print(f"  - cell {index}{label}: {heading}")

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())

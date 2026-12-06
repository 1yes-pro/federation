#!/usr/bin/env python3
"""Отпечаток редакции конституции и законов (protocols/edition.md).

    python3 tools/edition.py            # отпечаток рабочего дерева
    python3 tools/edition.py --list     # и список файлов с отпечатками
"""
import hashlib
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PARTS = ["constitution.md", "laws", "jurisdictions"]


def files():
    for part in PARTS:
        p = ROOT / part
        if p.is_file():
            yield p
        elif p.is_dir():
            yield from (f for f in p.rglob("*") if f.is_file())


def edition(show=False):
    lines = sorted(f"{f.relative_to(ROOT).as_posix()}\t{hashlib.sha256(f.read_bytes()).hexdigest()}"
                   for f in files())
    if show:
        print("\n".join(lines))
    return "edition:sha256:" + hashlib.sha256("\n".join(lines).encode()).hexdigest()


if __name__ == "__main__":
    print(edition("--list" in sys.argv))

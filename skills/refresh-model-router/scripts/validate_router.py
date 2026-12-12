#!/usr/bin/env python3
"""Check that every tuple used in the routing table exists in data/tuples.csv.

Cells in model-router/SKILL.md and references/categories.md are written as
`SURFACE model@effort`, optionally joined with ' + ' for a panel. This script finds every
backticked cell of that form and fails if the (surface, model, effort) is not a CSV row, and
checks that SKILL.md's routing table has exactly one row per category in categories.md.

Usage: python3 validate_router.py   (exit code 1 on problems)
"""
import csv
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2] / "model-router"
CELL = re.compile(r"`((?:CC|CX|CG|AG|GA|FL|CA) [^`]+)`")
ONE = re.compile(r"^(CC|CX|CG|AG|GA|FL|CA) ([a-z0-9.\-]+)@([a-z\-]+)$")


def main():
    known = {(r["surface"], r["model"], r["effort"]) for r in csv.DictReader((ROOT / "data" / "tuples.csv").open())}
    problems = []
    for f in (ROOT / "SKILL.md", ROOT / "references" / "categories.md"):
        for n, line in enumerate(f.read_text().splitlines(), 1):
            for cell in CELL.findall(line):
                for part in cell.split(" + "):
                    m = ONE.match(part.strip())
                    if not m:
                        problems.append(f"{f.name}:{n}: unparseable cell `{part}`")
                    elif m.groups() not in known:
                        problems.append(f"{f.name}:{n}: `{part}` is not in tuples.csv")

    skill_ids = re.findall(r"^\| *(\d+) *\| *`([a-z\-]+)`", (ROOT / "SKILL.md").read_text(), re.M)
    cat_ids = re.findall(r"^### (\d+)\. `([a-z\-]+)`", (ROOT / "references" / "categories.md").read_text(), re.M)
    if skill_ids != cat_ids:
        problems.append(f"category mismatch: SKILL.md has {len(skill_ids)}, categories.md has {len(cat_ids)}: "
                        f"{set(skill_ids) ^ set(cat_ids)}")

    for p in problems:
        print(p)
    print(f"{'FAIL' if problems else 'OK'}: {len(skill_ids)} categories checked")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()

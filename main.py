#!/usr/bin/env python3
"""The Cold-Email Subject Line Formula.

Writes one reusable fill-in subject-line formula plus one filled
example, fewer than 40 words in total. The slots force specificity:
a named recipient, a measured result, a peer company they recognize,
and a timeframe that makes the result feel achievable.

Usage:
    python3 main.py           print the entry and write entry.txt
    python3 main.py --check   validate the entry against the rules
"""

import os
import sys

ENTRY = (
    "Formula: [first name], [metric improvement] for [peer company] "
    "in [timeframe] \u2014 open to details?\n"
    "Example: Maya, 18% fewer checkout drop-offs for Loopwear "
    "in 6 weeks \u2014 open to details?"
)

MAX_WORDS = 39  # contest says fewer than 40 words total
MAX_CHARS = 280  # sealed gate: 1 to 280 characters


def validate(text: str) -> list[str]:
    """Return rule violations; an empty list means the entry is legal."""
    problems: list[str] = []
    words = text.split()
    if not text.strip():
        problems.append("entry is empty or only whitespace")
    if len(words) > MAX_WORDS:
        problems.append(f"{len(words)} words, over the under-40 limit")
    if len(text) > MAX_CHARS:
        problems.append(f"{len(text)} characters, over the {MAX_CHARS} gate")
    lines = text.splitlines()
    if len(lines) != 2:
        problems.append("entry must be exactly two lines: formula, example")
    else:
        formula, example = lines
        if not formula.startswith("Formula: "):
            problems.append("first line must start with 'Formula: '")
        if not example.startswith("Example: "):
            problems.append("second line must start with 'Example: '")
        # Reusability check: the formula needs obvious fill-in slots,
        # and the example must fill them, not repeat the placeholders.
        if formula.count("[") < 3 or formula.count("[") != formula.count("]"):
            problems.append("formula needs at least three balanced [slots]")
        if "[" in example or "]" in example:
            problems.append("example still contains unfilled placeholders")
        # Specificity check: a real example carries a number.
        if not any(char.isdigit() for char in example):
            problems.append("example must contain a concrete number")
    if text != text.strip():
        problems.append("entry has leading or trailing whitespace")
    return problems


def write_entry(text: str) -> str:
    """Write entry.txt to /output if writable, else ./output."""
    for directory in ("/output", os.path.join(".", "output")):
        try:
            os.makedirs(directory, exist_ok=True)
            path = os.path.join(directory, "entry.txt")
            with open(path, "w", encoding="utf-8", newline="") as handle:
                handle.write(text)
            os.chmod(path, 0o644)
            return path
        except OSError:
            continue
    raise OSError("could not write entry.txt to /output or ./output")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if "--check" in args:
        problems = validate(ENTRY)
        if problems:
            for problem in problems:
                print(f"FAIL: {problem}", file=sys.stderr)
            return 1
        print(f"OK: {len(ENTRY.split())} words, {len(ENTRY)} characters, two lines")
        return 0
    print(ENTRY)
    write_entry(ENTRY)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

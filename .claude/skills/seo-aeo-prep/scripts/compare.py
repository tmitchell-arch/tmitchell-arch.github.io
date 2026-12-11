#!/usr/bin/env python3
"""Compare two audit.py reports and show what got fixed.

Usage:
  compare.py audit-before.md audit-after.md

Prints markdown: score before and after, fixed items, still-open items,
and anything new that the fixes introduced. Numbers inside an item
("30 images have no alt") are ignored when matching, so a partial fix
shows as still open with the new count.
"""
import re
import sys


def items(path):
    """Return {key: (section, text)} for every unchecked '- [ ]' line."""
    found, section = {}, "Site"
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip()
            if line.startswith("### "):
                section = line[4:].strip()
            elif line.startswith("## "):
                section = line[3:].strip()
            elif line.startswith("- [ ] "):
                text = line[6:]
                key = (normalize(section), re.sub(r"\d+(\.\d+)?", "#", re.sub(r'"[^"]*"', '""', text)))
                found[key] = (section, text)
    return found


def normalize(section):
    # Treat https://site.com and https://site.com/ as the same page.
    return section.rstrip("/")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    before, after = items(sys.argv[1]), items(sys.argv[2])
    fixed = [before[k] for k in before if k not in after]
    still = [(before[k], after[k]) for k in before if k in after]
    new = [after[k] for k in after if k not in before]

    nb, na = len(before), len(after)
    pct = round(100 * (nb - na) / nb) if nb else 0
    print("# Before and after\n")
    print("| | Before | After |\n|---|---:|---:|")
    print(f"| Open issues | {nb} | {na} |")
    print(f"| Fixed | | {len(fixed)} |")
    print(f"| New | | {len(new)} |")
    print(f"\n**{pct}% fewer open issues.**\n")

    def block(title, rows):
        if not rows:
            return
        print(f"## {title} ({len(rows)})")
        last = None
        for section, text in rows:
            if section != last:
                print(f"\n**{section}**")
                last = section
            print(f"- {text}")
        print()

    block("Fixed", fixed)
    block("Still open", [(a[0], a[1] if a[1] == b[1] else f"{a[1]}  (was: {b[1]})") for b, a in still])
    block("New since the fixes (check these)", new)


if __name__ == "__main__":
    main()

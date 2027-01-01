#!/usr/bin/env python3
"""Heading-order check for the BUILT site (nothing here is published).

A page must not skip a heading level when going down (h1 -> h3 is a skip, h3 -> h2 is
not). Live audit 2026-12-31: the 15 /cover-letter/* and 15 /expertise/* index pages went
from h1 straight to h3, because the only other heading in the page is the download
dialog title in _layouts/default.html.

  python3 _tests/heading_order.py --selftest
  python3 _tests/heading_order.py --root _site      # the built site (site-build output)

Exit 0 = no skip, 1 = finding, 2 = could not run (never a pass).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HEADING = re.compile(r"<h([1-6])\b", re.I)
STRIP = re.compile(r"<(script|style)\b.*?</\1>|<!--.*?-->", re.I | re.S)


def skips(html: str) -> list[tuple[int, int]]:
    """(from_level, to_level) for every downward step larger than one level."""
    levels = [int(m) for m in HEADING.findall(STRIP.sub("", html))]
    return [(a, b) for a, b in zip(levels, levels[1:]) if b > a + 1]


def check_tree(root: Path) -> tuple[int, int, list[str]]:
    pages = bad = 0
    findings: list[str] = []
    for p in sorted(root.rglob("*.html")):
        text = p.read_text(encoding="utf-8", errors="replace")
        if "<html" not in text[:4000].lower() or not HEADING.search(text):
            continue  # fragments (articles/) carry no document chrome
        pages += 1
        s = skips(text)
        if s:
            bad += 1
            findings.append(f"{p.relative_to(root)}: h{s[0][0]} -> h{s[0][1]}")
    return pages, bad, findings


def selftest() -> int:
    cases = [
        ("<h1>a</h1><h2>b</h2><h3>c</h3>", False),
        ("<h1>a</h1><h3>c</h3>", True),                       # the defect
        ("<h1>a</h1><h2>b</h2><h3>c</h3><h2>d</h2>", False),  # stepping up is fine
        ("<h1>a</h1><script>'<h3>'</script><h2>b</h2>", False),  # script text ignored
        ("<h1>a</h1><!-- <h4> --><h2>b</h2>", False),
        ("<h2>a</h2><h4>b</h4>", True),
    ]
    fails = [c for c, want in cases if bool(skips(c)) != want]
    for c in fails:
        print(f"SELFTEST FAIL: {c}")
    print(f"selftest: {len(cases) - len(fails)}/{len(cases)} cases ok")
    return 1 if fails else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--root", type=Path)
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.root or not a.root.is_dir():
        print("COULD NOT RUN: --root must be a built site directory")
        return 2
    pages, bad, findings = check_tree(a.root)
    if pages == 0:
        print(f"COULD NOT RUN: no HTML documents under {a.root}")
        return 2
    for f in findings:
        print("FINDING", f)
    print(f"heading order: {pages} pages, {bad} with a skipped level")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

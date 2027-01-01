#!/usr/bin/env python3
"""Heading-order check: a heading may be at most one level deeper than the one before it (h1 -> h3 is a skip).

Found by the 2026-12-31 live audit: the 15 /cover-letter/* and 15 /expertise/* index pages went h1 -> h3, because the
hidden download dialog at the end of _layouts/default.html titled itself with an <h3>.

Usage:
  python3 _tests/heading_order.py --dir _site [path ...]          rendered tree (default: the 30 index pages)
  python3 _tests/heading_order.py --base https://milosvasic.ru [path ...]   live, at most 4 requests per second
  python3 _tests/heading_order.py --selftest
Exit: 0 no skip, 1 a skip found, 2 a page could not be read (never a pass). Nothing here ships to the site.
"""
import argparse
import os
import sys
import time
import urllib.request
from html.parser import HTMLParser

LANGS = "ar be de es fa fr hi ja kk ko ru sr tr zh".split()
DEFAULT_PATHS = [f"/{a}/" + (f"{l}/" if l else "") for a in ("cover-letter", "expertise") for l in [""] + LANGS]


class _Levels(HTMLParser):
    def __init__(self):
        super().__init__()
        self.levels = []

    def handle_starttag(self, tag, attrs):
        if len(tag) == 2 and tag[0] == "h" and tag[1] in "123456":
            self.levels.append(int(tag[1]))


def skips(html):
    """[(from_level, to_level)] for every heading that is more than one level below its predecessor."""
    p = _Levels()
    p.feed(html)
    prev, out = 0, []
    for lv in p.levels:
        if lv > prev + 1:
            out.append((prev, lv))
        prev = lv
    return out


def _read(args, path):
    if args.dir:
        f = os.path.join(args.dir, path.strip("/"), "index.html")
        with open(f, encoding="utf-8") as fh:
            return fh.read()
    time.sleep(0.25)
    with urllib.request.urlopen(args.base.rstrip("/") + path, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir")
    ap.add_argument("--base")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("paths", nargs="*")
    a = ap.parse_args(argv)
    if a.selftest:
        assert skips("<h1>a</h1><h3>b</h3>") == [(1, 3)]
        assert skips("<h1>a</h1><h2>b</h2><h3>c</h3><h2>d</h2>") == []
        assert skips("<h2>x</h2>") == [(0, 2)]
        print("selftest ok")
        return 0
    if bool(a.dir) == bool(a.base):
        print("give exactly one of --dir / --base", file=sys.stderr)
        return 2
    bad = cannot = 0
    for path in a.paths or DEFAULT_PATHS:
        try:
            s = skips(_read(a, path))
        except (OSError, ValueError) as e:
            print(f"UNDET {path}: {e}")
            cannot += 1
            continue
        print(("FAIL " if s else "PASS ") + path + (f" heading skips {s}" if s else ""))
        bad += bool(s)
    print(f"{'FAIL' if bad else 'UNDETERMINED' if cannot else 'PASS'}: {bad} page(s) with a skip, {cannot} unreadable")
    return 1 if bad else 2 if cannot else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

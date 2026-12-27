#!/usr/bin/env python3
"""Footer "أهم الروابط" column: the three city pages only.

Ahmed asked (2026-12-27) for the column to point at the city hubs rather
than at five Yanbu services; the service links live in the
"كل صفحات الخدمات" block just below, which this leaves untouched.

Run from the repo root:  python3 scripts/footer-city-links.py
Idempotent: a footer that already holds exactly these three is left alone.
"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

COLUMN = (
    '<li><a href="/yanbu/">شركة تنظيف بينبع</a></li>'
    '<li><a href="/rabigh/">شركة تنظيف برابغ</a></li>'
    '<li><a href="/hail/">شركة تنظيف بحائل</a></li>'
)
PATTERN = re.compile(r'(<h2>أهم الروابط</h2><ul>)(.*?)(</ul>)', re.S)


# Pages another agent owns: it publishes service cards and menu entries into them, and
# any write from here erases its work. Changes there are requested through main instead.
OWNED = {"index.html", "menu.js", "yanbu/index.html", "rabigh/index.html", "hail/index.html"}


def main():
    changed = []
    listed = subprocess.check_output(['git', 'ls-files', '-z', '*.html'], cwd=ROOT)
    for rel in [r for r in listed.decode('utf-8').split('\0') if r and r not in OWNED]:
        path = ROOT / rel
        if not path.is_file():
            continue
        s = path.read_text(encoding='utf-8')
        m = PATTERN.search(s)
        if not m or m.group(2) == COLUMN:
            continue
        s = s[:m.start(2)] + COLUMN + s[m.end(2):]
        path.write_text(s, encoding='utf-8')
        changed.append(rel)
    print('footer column rewritten on %d pages' % len(changed))
    for rel in changed[:10]:
        print('  ' + rel)
    return 0


if __name__ == '__main__':
    sys.exit(main())

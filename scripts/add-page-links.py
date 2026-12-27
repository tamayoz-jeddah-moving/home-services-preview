#!/usr/bin/env python3
"""Keep the footer link to /expectations/ on every page.

New pages are usually copied from an existing one, so they normally arrive
with the link already in the footer. This puts it back if a page was built
from an older copy: one <li> in the "عن سكن" column (Arabic) or the
"About Sakan" column (English), right after "من نحن" / "About us".

Run from the repo root:  python3 scripts/add-page-links.py
Idempotent: a page that already links there is left alone.
"""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = {'404.html'}
# Pages another agent owns: it publishes service cards and menu entries into them, and
# any write from here erases its work. Changes there are requested through main instead.
OWNED = {"index.html", "menu.js", "yanbu/index.html", "rabigh/index.html", "hail/index.html"}

AR_LINK = '<li><a href="/expectations/">ما تشمله الخدمة وما لا تشمله</a></li>'
EN_LINK = '<li><a href="/en/expectations/">What the service includes</a></li>'


def main():
    changed = []
    listed = subprocess.check_output(['git', 'ls-files', '-z', '*.html'], cwd=ROOT)
    for rel in [r for r in listed.decode('utf-8').split('\0') if r]:
        if rel in SKIP or rel in OWNED:
            continue
        path = ROOT / rel
        s = path.read_text(encoding='utf-8')
        orig = s
        if '<h2>عن سكن</h2>' in s and 'href="/expectations/"' not in s:
            anchor = '<li><a href="/about/">من نحن</a></li>'
            if anchor in s:
                s = s.replace(anchor, anchor + AR_LINK, 1)
        if '<h2>About Sakan</h2>' in s and 'href="/en/expectations/"' not in s:
            anchor = '<li><a href="/en/about/">About us</a></li>'
            if anchor in s:
                s = s.replace(anchor, anchor + EN_LINK, 1)
        if s != orig:
            path.write_text(s, encoding='utf-8')
            changed.append(rel)
    print('footer link added to %d pages' % len(changed))
    for rel in changed:
        print('  ' + rel)
    return 0


if __name__ == '__main__':
    sys.exit(main())

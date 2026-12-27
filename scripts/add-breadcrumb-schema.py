#!/usr/bin/env python3
"""Add a BreadcrumbList to every page that shows a breadcrumb.

The visible crumb (nav.crumb) is the source of truth: the JSON-LD is built
from exactly the links and the last item it shows, so the two can never
drift. Pages that already carry a BreadcrumbList are left alone, so this is
safe to run again after new pages land.

Run from the repo root:  python3 scripts/add-breadcrumb-schema.py
"""
import html as htmlmod
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://sakanservice.com'
SKIP = {'404.html'}
# Pages another agent owns: it publishes service cards and menu entries into them, and
# any write from here erases its work. Changes there are requested through main instead.
OWNED = {"index.html", "menu.js", "yanbu/index.html", "rabigh/index.html", "hail/index.html"}


NAV = re.compile(r'<nav class="crumb"[^>]*>(.*?)</nav>', re.S)
ANCHOR = re.compile(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', re.S)
SPAN = re.compile(r'<span[^>]*>(.*?)</span>', re.S)
CANON = re.compile(r'<link rel="canonical" href="([^"]+)"')
TAGS = re.compile(r'<[^>]+>')


def text(raw):
    return re.sub(r'\s+', ' ', htmlmod.unescape(TAGS.sub('', raw))).strip()


def url_of(href):
    href = htmlmod.unescape(href)
    if href.startswith('http'):
        return href
    return SITE + ('' if href.startswith('/') else '/') + href


def main():
    added, skipped = 0, []
    for path in sorted(ROOT.rglob('*.html')):
        rel = path.relative_to(ROOT).as_posix()
        if '.git' in rel or rel in SKIP or rel in OWNED or not path.is_file():
            continue
        s = path.read_text(encoding='utf-8')
        m = NAV.search(s)
        if not m:
            continue
        if 'BreadcrumbList' in s:
            continue
        nav = m.group(1)
        items = [(url_of(h), text(t)) for h, t in ANCHOR.findall(nav)]
        spans = [text(t) for t in SPAN.findall(nav)]
        canon = CANON.search(s)
        last_url = canon.group(1) if canon else SITE + '/' + rel.replace('index.html', '')
        if spans:
            items.append((last_url, spans[-1]))
        else:
            items[-1] = (items[-1][0], items[-1][1])
        items = [(u, n) for u, n in items if n]
        if len(items) < 2:
            skipped.append(rel)
            continue
        data = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": n, "item": u}
                for i, (u, n) in enumerate(items)
            ],
        }
        block = ('<script type="application/ld+json">'
                 + json.dumps(data, ensure_ascii=False) + '</script>')
        s = s.replace('</body>', block + '\n</body>', 1)
        path.write_text(s, encoding='utf-8')
        added += 1
    print('breadcrumb schema added to %d pages' % added)
    if skipped:
        print('too short to build a trail:', skipped)
    return 0


if __name__ == '__main__':
    sys.exit(main())

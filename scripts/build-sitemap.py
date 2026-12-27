#!/usr/bin/env python3
"""Regenerate sitemap.xml from the pages that actually exist in the repo.

Two publishing agents keep overwriting each other's sitemap commits, so the
file is built here from the repo itself instead of being edited by hand:

  - every real HTML page, Arabic and English, gets one <url> entry
  - pages that only redirect somewhere else, 404.html and the search pages
    are left out
  - lastmod is the date of the last commit that touched that page
  - no duplicates, and entries for pages that no longer exist are dropped

Entries already in the file keep their order and priority, so the diff only
shows what really changed. New pages take the priority of a sibling with the
same shape, or one by depth.

Run from the repo root:  python3 scripts/build-sitemap.py
"""
import datetime
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://sakanservice.com"
SITEMAP = ROOT / "sitemap.xml"
HEADER = "---\nlayout: null\n---\n"
SKIP_URLS = {"/404/", "/404.html", "/search/", "/en/search/"}


def is_stub(raw: str) -> bool:
    return ("انتقلت هذه الصفحة" in raw or "This page has moved" in raw
            or '<meta http-equiv="refresh"' in raw)


def url_for(page: pathlib.Path) -> str:
    rel = page.relative_to(ROOT).as_posix()
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


def last_commit_date(page: pathlib.Path) -> str:
    rel = page.relative_to(ROOT).as_posix()
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", rel],
                             cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except Exception:
        out = ""
    return out or datetime.date.today().isoformat()


def priority_for(url: str, by_shape: dict) -> str:
    shape = re.sub(r"/(yanbu|rabigh|hail)(?=/|$)", "/<city>", url)
    if shape in by_shape:
        return by_shape[shape]
    depth = len([p for p in url.strip("/").split("/") if p])
    if depth == 0:
        return "1.0"
    if depth == 1:
        return "0.9"
    if depth == 2:
        return "0.8"
    return "0.6"


def main() -> int:
    src = SITEMAP.read_text(encoding="utf-8") if SITEMAP.exists() else HEADER
    existing = [(m.group(1), m.group(2), m.group(3)) for m in re.finditer(
        r"<url><loc>" + re.escape(SITE) + r"([^<]*)</loc><lastmod>([^<]*)</lastmod><priority>([^<]*)</priority></url>",
        src)]
    have = {u for u, _, _ in existing}
    by_shape = {}
    for u, _, prio in existing:
        by_shape.setdefault(re.sub(r"/(yanbu|rabigh|hail)(?=/|$)", "/<city>", u), prio)

    pages, seen = [], set()
    for page in sorted(ROOT.rglob("*.html")):
        rel = page.relative_to(ROOT).as_posix()
        if rel.startswith("scripts/") or ".git" in rel:
            continue
        url = url_for(page)
        if not page.is_file() or " " in rel or "(" in rel:
            continue
        if url in SKIP_URLS or url in seen:
            continue
        if is_stub(page.read_text(encoding="utf-8")):
            continue
        seen.add(url)
        pages.append((url, page))

    entries, used = [], set()
    for url, _, prio in existing:          # keep the current order and priority
        match = next((p for u, p in pages if u == url), None)
        if match is None:
            continue                        # page is gone
        entries.append((url, last_commit_date(match), prio))
        used.add(url)
    for url, page in pages:                 # then whatever is new
        if url in used:
            continue
        entries.append((url, last_commit_date(page), priority_for(url, by_shape)))

    body = "".join("<url><loc>%s%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>\n"
                   % (SITE, u, lm, pr) for u, lm, pr in entries)
    out = HEADER + '<?xml version="1.0" encoding="UTF-8"?>\n' \
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n"

    if out != src:
        SITEMAP.write_text(out, encoding="utf-8")
        print("sitemap rewritten: %d urls (%d before)" % (len(entries), len(existing)))
    else:
        print("sitemap unchanged: %d urls" % len(entries))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Rebuild the site-search entries from the pages themselves.

search-index.js and search-index-en.js hold one entry per page: u (url),
t (title), d (description), h (keywords) and, on some pages, b (body text).
The pages get edited and the index drifts, so site search keeps answering
with text that is no longer on the page. This script puts each entry back in
step with its page:

  t  <- the page's <title>
  d  <- the page's meta description
  b  <- the page's visible text, capped at 6000 characters, on entries that
        already carry b
  h  <- only for the home page entry, from its headings and service names

Order and the set of pages are left alone; nothing is added or removed.

Run from the repo root:  python3 scripts/build-search-index.py
"""
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = ["search-index.js", "search-index-en.js"]
BODY_CAP = 6000


def page_for(url: str) -> pathlib.Path:
    if url == "/":
        return ROOT / "index.html"
    rel = url.strip("/")
    return ROOT / rel if url.endswith(".html") else ROOT / rel / "index.html"


def visible_text(raw: str) -> str:
    raw = re.sub(r"\A\s*---.*?---\s*", "", raw, flags=re.S)  # Jekyll front matter
    raw = re.sub(r"<script.*?</script>|<style.*?</style>|<noscript.*?</noscript>", "", raw, flags=re.S)
    raw = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", html.unescape(raw)).strip()


def title_and_desc(raw: str):
    m = re.search(r"<title>(.*?)</title>", raw, re.S)
    title = html.unescape(m.group(1)).strip() if m else ""
    m = re.search(r'<meta name="description" content="(.*?)"', raw, re.S)
    desc = html.unescape(m.group(1)).strip() if m else ""
    return title, desc


def home_keywords(raw: str) -> str:
    """Keywords for the home entry: what the page is about, section by section."""
    raw = re.sub(r"\A\s*---.*?---\s*", "", raw, flags=re.S)  # Jekyll front matter
    raw = raw.split("<footer")[0]  # the footer repeats on every page; not this page's subject
    parts = []
    for lvl in (1, 2, 3):
        for h in re.findall(r"<h%d[^>]*>(.*?)</h%d>" % (lvl, lvl), raw, re.S):
            parts.append(re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", h))).strip())
    # the service and city links the page offers, so a search for a service finds the home page too
    for a in re.findall(r'<a[^>]+href="(/(?:yanbu|rabigh|hail)/[^"]*)"[^>]*>(.*?)</a>', raw, re.S):
        parts.append(re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", a[1]))).strip())
    seen, out = set(), []
    for p in parts:
        if p and p not in seen:
            seen.add(p)
            out.append(p)
    return " ".join(out)


def rebuild(path: pathlib.Path) -> int:
    src = path.read_text(encoding="utf-8")
    start, end = src.index("["), src.rindex("]") + 1
    entries = json.loads(src[start:end])
    changed = 0
    for e in entries:
        page = page_for(e["u"])
        if not page.exists():
            continue
        raw = page.read_text(encoding="utf-8")
        title, desc = title_and_desc(raw)
        if title and e.get("t") != title:
            e["t"] = title
            changed += 1
        if desc and e.get("d") != desc:
            e["d"] = desc
            changed += 1
        if "b" in e:
            body = visible_text(raw)[:BODY_CAP]
            if e["b"] != body:
                e["b"] = body
                changed += 1
        if e["u"] == "/" and "h" in e:
            kw = home_keywords(raw)
            if e["h"] != kw:
                e["h"] = kw
                changed += 1
    if changed:
        lines = ",\n".join(json.dumps(e, ensure_ascii=False) for e in entries)
        path.write_text(src[:start] + "[\n" + lines + "\n]" + src[end:], encoding="utf-8")
    print("%s: %d entries, %d fields refreshed" % (path.name, len(entries), changed))
    return changed


def main() -> int:
    total = 0
    for name in FILES:
        p = ROOT / name
        if p.exists():
            total += rebuild(p)
    return 0 if total >= 0 else 1


if __name__ == "__main__":
    sys.exit(main())

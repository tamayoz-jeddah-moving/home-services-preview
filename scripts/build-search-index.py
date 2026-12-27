#!/usr/bin/env python3
"""Rebuild the site-search entries from the pages themselves.

search-index.js holds the Arabic pages and search-index-en.js the English
ones. Each entry is u (url), t (title), d (description), h (keywords) and
b (body text). Pages get edited, added and removed, and the index drifts, so
site search answers with text that is no longer on the page, or misses pages
that exist.

This script puts the indexes back in step with the site:

  t  <- the page's <title>
  d  <- the page's meta description
  h  <- the page's headings, with the footer left out
  b  <- a one or two sentence excerpt of the page's opening paragraph

The index is fetched in the browser the first time someone searches, so it is
kept small on purpose: title, description, headings and an excerpt only. The
full page text is on the page itself.

It also adds an entry for any page that has none, and drops entries whose
page no longer exists. The language of a page decides which index it belongs
to: /en/... goes to search-index-en.js, everything else to search-index.js.

Run from the repo root:  python3 scripts/build-search-index.py
"""
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = ["search-index.js", "search-index-en.js"]
EXCERPT_CAP = 300
HEADINGS_CAP = 400
SKIP = {"/search/", "/en/search/", "/404/", "/404.html"}


def is_stub(raw: str) -> bool:
    """A page that only says the content moved belongs nowhere in the index."""
    return ("انتقلت هذه الصفحة" in raw or "This page has moved" in raw
            or '<meta http-equiv="refresh"' in raw)


def page_for(url: str) -> pathlib.Path:
    if url == "/":
        return ROOT / "index.html"
    rel = url.strip("/")
    return ROOT / rel if url.endswith(".html") else ROOT / rel / "index.html"


def url_for(page: pathlib.Path) -> str:
    rel = page.relative_to(ROOT).as_posix()
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


def strip_front_matter(raw: str) -> str:
    return re.sub(r"\A\s*---.*?---\s*", "", raw, flags=re.S)


def visible_text(raw: str) -> str:
    raw = strip_front_matter(raw)
    raw = re.sub(r"<script.*?</script>|<style.*?</style>|<noscript.*?</noscript>", "", raw, flags=re.S)
    raw = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", html.unescape(raw)).strip()


def title_and_desc(raw: str):
    m = re.search(r"<title>(.*?)</title>", raw, re.S)
    title = html.unescape(m.group(1)).strip() if m else ""
    m = re.search(r'<meta name="description" content="(.*?)"', raw, re.S)
    desc = html.unescape(m.group(1)).strip() if m else ""
    return title, desc


def keywords(raw: str) -> str:
    """What the page is about: its headings, footer left out."""
    raw = strip_front_matter(raw).split("<footer")[0]
    parts = []
    for lvl in (1, 2, 3):
        for h in re.findall(r"<h%d[^>]*>(.*?)</h%d>" % (lvl, lvl), raw, re.S):
            parts.append(re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", h))).strip())
    seen, out = set(), []
    total = 0
    for p in parts:
        if not p or p in seen:
            continue
        if total + len(p) > HEADINGS_CAP:
            break
        seen.add(p)
        out.append(p)
        total += len(p) + 1
    return " ".join(out)


def excerpt(raw: str) -> str:
    """The opening paragraph, one or two sentences: enough to tell the page
    apart in results without carrying the whole page in the index."""
    raw = strip_front_matter(raw).split("<footer")[0]
    for p in re.findall(r"<p[^>]*>(.*?)</p>", raw, re.S):
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", p))).strip()
        if len(text) < 80 or "›" in text:
            continue
        cut = re.split(r"(?<=[.!?؟])\s", text)
        out = " ".join(cut[:2])[:EXCERPT_CAP].strip()
        return out
    return ""


def rebuild(path: pathlib.Path, want_en: bool) -> int:
    src = path.read_text(encoding="utf-8")
    start, end = src.index("["), src.rindex("]") + 1
    entries = [e for e in json.loads(src[start:end])
               if e["u"].startswith("/en/") == want_en]
    changed = 0

    for e in entries:
        page = page_for(e["u"])
        if not page.is_file():
            continue
        raw = page.read_text(encoding="utf-8")
        if is_stub(raw):
            continue
        title, desc = title_and_desc(raw)
        if title and e.get("t") != title:
            e["t"] = title
            changed += 1
        if desc and e.get("d") != desc:
            e["d"] = desc
            changed += 1
        body = excerpt(raw)
        if e.get("b") != body:
            e["b"] = body
            changed += 1
        kw = keywords(raw)
        if kw and e.get("h") != kw:
            e["h"] = kw
            changed += 1

    # pages that have no entry yet
    have = {e["u"] for e in entries}
    for page in sorted(ROOT.rglob("*.html")):
        rel = page.relative_to(ROOT).as_posix()
        if rel.startswith("scripts/") or ".git" in rel:
            continue
        url = url_for(page)
        if not page.is_file() or " " in rel or "(" in rel:
            continue
        if url.startswith("/en/") != want_en or url in SKIP or url in have:
            continue
        raw = page.read_text(encoding="utf-8")
        if is_stub(raw):
            continue
        title, desc = title_and_desc(raw)
        if not title:
            continue
        entries.append({"u": url, "t": title, "d": desc,
                        "h": keywords(raw), "b": excerpt(raw)})
        have.add(url)
        changed += 1
        print("  new entry: %s" % url)

    # entries whose page is gone
    gone = [e["u"] for e in entries
            if not page_for(e["u"]).exists()
            or is_stub(page_for(e["u"]).read_text(encoding="utf-8"))]
    if gone:
        entries = [e for e in entries if e["u"] not in gone]
        changed += len(gone)
        for u in gone:
            print("  dropped, page is a redirect or gone: %s" % u)

    if changed:
        lines = ",\n".join(json.dumps(e, ensure_ascii=False) for e in entries)
        path.write_text(src[:start] + "[\n" + lines + "\n]" + src[end:], encoding="utf-8")
    print("%s: %d entries, %d fields refreshed" % (path.name, len(entries), changed))
    return changed


def main() -> int:
    for name in FILES:
        p = ROOT / name
        if p.exists():
            rebuild(p, want_en=name.endswith("-en.js"))
    return 0


if __name__ == "__main__":
    sys.exit(main())

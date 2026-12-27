#!/usr/bin/env python3
"""Pair every English page with its Arabic page.

Each English page names its Arabic twin in
<link rel="alternate" hreflang="ar" href="..."> and switches to it in the
header. The Arabic side is what falls behind as English pages are added: it
may still send the language switch to the English home, and it may carry no
alternate links of its own.

For every English page this script, on the Arabic page it points at:
  - makes sure it carries hreflang="ar" (itself), hreflang="en" (the English
    page) and hreflang="x-default" (itself), adding whichever are missing
  - points the header's language switch at that English page

It changes nothing else, and it never deletes an English page. An English
page whose Arabic twin is missing is reported, not touched.

Run from the repo root:  python3 scripts/sync-english.py
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://sakanservice.com"


def file_for(url_path: str):
    rel = url_path.strip("/")
    if not rel:
        return ROOT / "index.html"
    cand = ROOT / rel
    if (cand / "index.html").exists():
        return cand / "index.html"
    if cand.with_suffix(".html").exists():
        return cand.with_suffix(".html")
    return None


def alternates(raw: str) -> dict:
    return {m.group(1): m.group(2)
            for m in re.finditer(r'<link rel="alternate" hreflang="([^"]+)" href="' + re.escape(SITE) + r'([^"]*)"', raw)}


# Pages another agent owns: it publishes service cards and menu entries into them, and
# any write from here erases its work. Changes there are requested through main instead.
OWNED = {"index.html", "menu.js", "yanbu/index.html", "rabigh/index.html", "hail/index.html"}


def main() -> int:
    missing, changed = [], 0
    for page in sorted((ROOT / "en").rglob("*.html")):
        rel = page.relative_to(ROOT).as_posix()
        en_url = "/" + (rel[: -len("index.html")] if rel.endswith("/index.html") else rel)
        raw = page.read_text(encoding="utf-8")
        alts = alternates(raw)
        if "ar" not in alts:
            continue
        ar_path = alts["ar"]
        ar = file_for(ar_path)
        if ar is None:
            missing.append((en_url, ar_path))
            continue
        if ar.relative_to(ROOT).as_posix() in OWNED:
            continue
        s = ar.read_text(encoding="utf-8")
        orig = s

        want = [("ar", ar_path), ("en", en_url), ("x-default", ar_path)]
        have = alternates(s)
        add = [(lang, url) for lang, url in want if have.get(lang) != url]
        if add:
            block = "".join('\n<link rel="alternate" hreflang="%s" href="%s%s">' % (lang, SITE, url)
                            for lang, url in add)
            anchor = re.search(r'<link rel="canonical"[^>]*>', s)
            if anchor:
                s = s[:anchor.end()] + block + s[anchor.end():]
            else:
                head = re.search(r"</head>", s)
                if head:
                    s = s[:head.start()] + block + "\n" + s[head.start():]

        sw = re.search(r'<a class="lang" href="([^"]*)"', s)
        if sw and sw.group(1) != en_url:
            s = s[:sw.start(1)] + en_url + s[sw.end(1):]

        if s != orig:
            ar.write_text(s, encoding="utf-8")
            changed += 1
            print("  paired %s -> %s" % (ar_path, en_url))

    print("Arabic pages updated: %d" % changed)
    if missing:
        print("English pages with no Arabic page to pair with (%d):" % len(missing))
        for en_url, ar_path in missing:
            print("  %s wants %s" % (en_url, ar_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())

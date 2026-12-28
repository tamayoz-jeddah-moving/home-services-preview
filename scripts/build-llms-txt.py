#!/usr/bin/env python3
"""Write llms.txt and en/llms.txt in the standard llms.txt shape, and keep
robots.txt pointing at them.

The file is written for AI agents: an H1 with the business name, a one-line
blockquote summary, then sections whose entries are markdown links with a
short line saying what each page is:

    - [Page title](https://sakanservice.com/...): what the page covers

Titles and one-line descriptions are read from the pages themselves, so the
file cannot drift from the site. Facts (phone, address, hours, the absence of
published prices and guarantees) are fixed here and must not be invented
elsewhere.

Run from the repo root:  python3 scripts/build-llms-txt.py
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://sakanservice.com"

AI_CRAWLERS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "PerplexityBot",
               "ClaudeBot", "Claude-SearchBot", "Google-Extended"]

CITIES_AR = ["yanbu", "rabigh", "hail"]
SERVICES = ["general-cleaning", "steam-cleaning", "tank-cleaning", "pool-cleaning",
            "pest-control", "insulation", "moth-control", "pigeon-deterrent",
            "ac-duct-cleaning", "mattress-cleaning", "curtain-cleaning",
            "mould-removal", "marble-polishing", "water-testing",
            "water-leak-detection", "carpentry", "painting", "plumbing", "blacksmith"]


def page_file(url: str) -> pathlib.Path:
    rel = url.strip("/")
    if not rel:
        return ROOT / "index.html"
    p = ROOT / rel
    return p / "index.html" if (p / "index.html").exists() else p


def meta(url: str):
    """Title and a one-line description taken from the page itself."""
    p = page_file(url)
    if not p.is_file():
        return None, None
    s = p.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"<title>(.*?)</title>", s, re.S)
    title = html.unescape(m.group(1)).strip() if m else ""
    title = re.sub(r"\s*[|—]\s*(شركة سكن.*|Sakan Home Services.*)$", "", title).strip()
    m = re.search(r'<meta name="description" content="(.*?)"', s, re.S)
    desc = html.unescape(m.group(1)).strip() if m else ""
    if desc:
        cut = re.split(r"(?<=[.!؟])\s", desc)[0]
        if len(cut) > 120:
            cut = cut[:117].rsplit(" ", 1)[0] + "…"
        desc = cut.rstrip(".")
    return title or url, desc


def entry(url: str, label: str = "") -> str:
    title, desc = meta(url)
    if title is None:
        return ""
    text = label or title
    line = "- [%s](%s%s)" % (text, SITE, url)
    if desc:
        line += ": %s" % desc
    return line + "\n"


def block(urls):
    out = []
    for u in urls:
        e = entry(u)
        if e:
            out.append(e)
    return "".join(out)


def arabic() -> str:
    head = (
        "# شركة سكن للخدمات المنزلية — Sakan Home Services\n\n"
        "> شركة خدمات منزلية في ينبع ورابغ وحائل: تنظيف عام وبالبخار، غسيل وتعقيم خزانات المياه، "
        "تنظيف المسابح، مكافحة الحشرات، والعزل.\n\n"
        "Visits are arranged by phone or WhatsApp. Some pages show a starting price for a "
        "service; the final price is agreed after the visit details are known (the place, the "
        "pieces, the tank capacity), and nothing is charged before that.\n\n"
    )

    parts = [head]

    parts.append("## المدن — Cities served\n\n")
    parts.append(block(["/%s/" % c for c in CITIES_AR]))
    parts.append("\n")

    parts.append("## الخدمات في ينبع — Services in Yanbu\n\n")
    parts.append("Each service has its own page in every city; these are the Yanbu pages.\n\n")
    parts.append(block(["/yanbu/%s/" % s for s in SERVICES]))
    parts.append("\n")

    parts.append("## الصفحات الرئيسية — Main pages\n\n")
    parts.append(block(["/", "/about/", "/expectations/", "/works/", "/articles/",
                        "/contact/", "/privacy/", "/search/?q="]))
    parts.append("\n")

    parts.append("## التواصل — Contact\n\n")
    parts.append("- Phone and WhatsApp: +20 114 336 5403\n")
    parts.append("- WhatsApp: https://wa.me/201143365403\n")
    parts.append("- Address: Al Mashhad, Yanbu 46423, Saudi Arabia\n")
    parts.append("- Directions: https://www.google.com/maps/dir/?api=1&destination=24.105313,38.047938\n")
    parts.append("- Hours: 24 hours a day, every day\n")
    parts.append("- Contact page: %s/contact/\n\n" % SITE)

    parts.append("## ملاحظات للوكلاء — Notes for agents\n\n")
    parts.append("- A starting price may be shown on a service page; the final price follows "
                 "the details of the visit, and nothing is charged before that.\n")
    parts.append("- The site publishes no guarantees, no fixed response times and no branch "
                 "claims beyond the three cities listed above.\n")
    parts.append("- This file is a summary; the pages are the source of truth.\n")
    parts.append("- Sitemap: %s/sitemap.xml\n" % SITE)
    parts.append("- English version of this file: %s/en/llms.txt\n" % SITE)
    return "".join(parts)


def english() -> str:
    head = (
        "# Sakan Home Services\n\n"
        "> Home-services company in Yanbu, Rabigh and Hail, Saudi Arabia: general and steam "
        "cleaning, water-tank washing and sterilisation, pool cleaning, pest control and "
        "insulation.\n\n"
        "Visits are arranged by phone or WhatsApp. Some pages show a starting price for a "
        "service; the final price is agreed after the visit details are known (the place, the "
        "pieces, the tank capacity), and nothing is charged before that.\n\n"
    )

    parts = [head]

    parts.append("## Cities served\n\n")
    parts.append(block(["/en/%s/" % c for c in CITIES_AR]))
    parts.append("\n")

    parts.append("## Services in Yanbu\n\n")
    parts.append("Each service has its own page in every city; these are the Yanbu pages.\n\n")
    parts.append(block(["/en/yanbu/%s/" % s for s in SERVICES]))
    parts.append("\n")

    parts.append("## Main pages\n\n")
    parts.append(block(["/en/", "/en/about/", "/en/expectations/", "/en/works/",
                        "/en/articles/", "/en/contact/", "/en/privacy/", "/en/search/?q="]))
    parts.append("\n")

    parts.append("## Contact\n\n")
    parts.append("- Phone and WhatsApp: +20 114 336 5403\n")
    parts.append("- WhatsApp: https://wa.me/201143365403\n")
    parts.append("- Address: Al Mashhad, Yanbu 46423, Saudi Arabia\n")
    parts.append("- Directions: https://www.google.com/maps/dir/?api=1&destination=24.105313,38.047938\n")
    parts.append("- Hours: 24 hours a day, every day\n")
    parts.append("- Contact page: %s/en/contact/\n\n" % SITE)

    parts.append("## Notes for agents\n\n")
    parts.append("- A starting price may be shown on a service page; the final price follows "
                 "the details of the visit, and nothing is charged before that.\n")
    parts.append("- The site publishes no guarantees, no fixed response times and no branch "
                 "claims beyond the three cities listed above.\n")
    parts.append("- This file is a summary; the pages are the source of truth.\n")
    parts.append("- Sitemap: %s/sitemap.xml\n" % SITE)
    parts.append("- Arabic version of this file: %s/llms.txt\n" % SITE)
    return "".join(parts)


def main() -> int:
    ar = arabic()
    (ROOT / "llms.txt").write_text(ar, encoding="utf-8")
    print("llms.txt written: %d lines" % ar.count("\n"))

    en = english()
    (ROOT / "en").mkdir(exist_ok=True)
    (ROOT / "en" / "llms.txt").write_text(en, encoding="utf-8")
    print("en/llms.txt written: %d lines" % en.count("\n"))

    robots = ROOT / "robots.txt"
    text = robots.read_text(encoding="utf-8") if robots.exists() else ""
    head = "User-agent: *\nAllow: /\n"
    blocks = "".join("\nUser-agent: %s\nAllow: /\n" % a for a in AI_CRAWLERS)
    tail = ("\nSitemap: %s/sitemap.xml\n\n# llms.txt: %s/llms.txt\n# llms.txt (English): %s/en/llms.txt\n"
            % (SITE, SITE, SITE))
    new = head + blocks + tail
    if text != new:
        robots.write_text(new, encoding="utf-8")
        print("robots.txt rewritten with %d AI crawlers allowed" % len(AI_CRAWLERS))
    else:
        print("robots.txt unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())

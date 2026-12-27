#!/usr/bin/env python3
"""Write llms.txt and open robots.txt to the named AI crawlers.

llms.txt is a plain-text summary of the site for AI agents: what the company
does, the cities it serves, the services, the contact routes and the main
URLs. robots.txt keeps normal search crawlers allowed and allows the named AI
crawlers explicitly.

Facts come from the site itself, so nothing here is invented. Run from the
repo root:  python3 scripts/build-llms-txt.py
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://sakanservice.com"

AI_CRAWLERS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "PerplexityBot",
               "ClaudeBot", "Claude-SearchBot", "Google-Extended"]

LLMS = """# Sakan Home Services — شركة سكن للخدمات المنزلية

Sakan Home Services is a home-services company working in Saudi Arabia. It cleans homes,
apartments, villas and commercial buildings, steam-cleans sofas, carpets, moquette and
furniture, washes and sterilises water tanks, cleans pools, controls pests, and carries out
roof and tank insulation. Visits are arranged by phone or WhatsApp, and the price is agreed
before the work starts: the site publishes no price list, because the price depends on the
size and condition of the place, the number of pieces, or the capacity of the tank.

## Cities served

- Yanbu (ينبع) — Madinah region: https://sakanservice.com/yanbu/
- Rabigh (رابغ) — Makkah region: https://sakanservice.com/rabigh/
- Hail (حائل) — Hail region: https://sakanservice.com/hail/

## Services

Each service has a page per city, for example https://sakanservice.com/yanbu/general-cleaning/

- General cleaning of homes, apartments, villas, buildings and facilities — التنظيف العام
- Steam cleaning of sofas, carpets, moquette and furniture — التنظيف بالبخار
- Water-tank washing and sterilisation — غسيل وتعقيم خزانات المياه
- Pool cleaning — تنظيف المسابح
- Pest control: cockroaches, bedbugs, rodents, termites, spraying — مكافحة الحشرات والقوارض
- Moth control — مكافحة العثة
- Pigeon deterrent — تركيب طارد حمام
- AC and duct cleaning — تنظيف المكيفات والدكتات
- Mattress cleaning — تنظيف المراتب
- Curtain cleaning — تنظيف الستائر
- Mould removal — إزالة العفن
- Roof and tank insulation — عزل الأسطح والخزانات
- Water quality testing — اختبار جودة المياه

## Contact

- Phone and WhatsApp: +20 114 336 5403
- WhatsApp: https://wa.me/201143365403
- Contact page: https://sakanservice.com/contact/
- Address: Al Mashhad, Yanbu 46423, Saudi Arabia
- Directions: https://www.google.com/maps/dir/?api=1&destination=24.105313,38.047938
- Hours: 24 hours a day, every day

## Main pages

- Home: https://sakanservice.com/
- What the service includes and what it does not: https://sakanservice.com/expectations/
- Our work: https://sakanservice.com/works/
- Articles: https://sakanservice.com/articles/
- About: https://sakanservice.com/about/
- Site search: https://sakanservice.com/search/?q=
- English: https://sakanservice.com/en/
- Sitemap: https://sakanservice.com/sitemap.xml

## Notes for agents

- Prices are not published. Ask the customer for the place, the service and the preferred
  time, and the price is agreed before the visit.
- The site publishes no guarantees, no fixed response times and no branch claims beyond the
  cities listed above.
- This file is a summary; the pages are the source of truth.
"""


def main() -> int:
    (ROOT / "llms.txt").write_text(LLMS, encoding="utf-8")
    print("llms.txt written")

    robots = ROOT / "robots.txt"
    text = robots.read_text(encoding="utf-8") if robots.exists() else ""
    head = "User-agent: *\nAllow: /\n"
    blocks = "".join("\nUser-agent: %s\nAllow: /\n" % a for a in AI_CRAWLERS)
    tail = ("\nSitemap: %s/sitemap.xml\n\n# llms.txt: %s/llms.txt\n" % (SITE, SITE))
    new = head + blocks + tail
    if text != new:
        robots.write_text(new, encoding="utf-8")
        print("robots.txt rewritten with %d AI crawlers allowed" % len(AI_CRAWLERS))
    else:
        print("robots.txt unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())

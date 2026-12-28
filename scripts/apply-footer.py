#!/usr/bin/env python3
"""Put the Sakan home-page footer on every page and article.

The footer block (brand + social row + two link columns + contact block +
"all service pages" details + copyright) is the one on the home page. This
script copies it onto every other page, with an English twin for /en/.

Run from the repo root:  python3 scripts/apply-footer.py
Idempotent: it replaces whatever <footer>...</footer> is there.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOME = ROOT / "index.html"
SKIP = {"404.html"}
# Pages another agent owns: it publishes service cards and menu entries into them, and
# any write from here erases its work. Changes there are requested through main instead.
OWNED = {"index.html", "menu.js", "yanbu/index.html", "rabigh/index.html", "hail/index.html"}


TEL = "+201143365403"
WA_AR = ("https://wa.me/201143365403?text=%D8%A7%D9%84%D8%B3%D9%84%D8%A7%D9%85%20%D8%B9%D9%84%D9%8A%D9%83%D9%85"
         "%D8%8C%20%D8%A3%D8%B1%D9%8A%D8%AF%20%D8%A7%D9%84%D8%A7%D8%B3%D8%AA%D9%81%D8%B3%D8%A7%D8%B1%20%D8%B9%D9%86"
         "%20%D8%AE%D8%AF%D9%85%D8%A7%D8%AA%20%D8%A7%D9%84%D8%AA%D9%86%D8%B8%D9%8A%D9%81.%20%D8%A7%D9%84%D9%85%D8%AF"
         "%D9%8A%D9%86%D8%A9%20%D9%88%D8%A7%D9%84%D8%AD%D9%8A%3A")
WA_EN = ("https://wa.me/201143365403?text=Hello%2C%20I%20would%20like%20a%20quote%20for%20home%20cleaning."
         "%20My%20city%20and%20neighbourhood%3A")
MAPS = "https://www.google.com/maps/dir/?api=1&amp;destination=24.105313,38.047938"


def home_footer() -> str:
    s = HOME.read_text(encoding="utf-8")
    i = s.index('<footer class="sakan-home-footer">')
    j = s.index("</footer>", i) + len("</footer>")
    return s[i:j]


def details_ar() -> str:
    groups = [
        ("/yanbu/general-cleaning/", "شركة تنظيف منازل وشقق بينبع",
         ["/yanbu/general-cleaning/apartments/|شركة تنظيف الشقق في ينبع",
          "/yanbu/general-cleaning/villas/|شركة تنظيف الفلل في ينبع",
          "/yanbu/general-cleaning/houses/|شركة تنظيف المنازل في ينبع",
          "/yanbu/general-cleaning/commercial-buildings/|شركة تنظيف المنشآت الصحية بينبع"]),
        ("/yanbu/steam-cleaning/", "تنظيف بالبخار في ينبع",
         ["/yanbu/steam-cleaning/sofa/|شركة تنظيف المجالس بينبع",
          "/yanbu/steam-cleaning/carpet/|شركة تنظيف السجاد بينبع",
          "/yanbu/steam-cleaning/moquette/|شركة تنظيف الموكيت بينبع",
          "/yanbu/steam-cleaning/furniture/|شركة تنظيف المفروشات بينبع"]),
        ("/yanbu/tank-cleaning/", "تنظيف خزانات المياه في ينبع",
         ["/yanbu/tank-cleaning/washing/|شركة غسيل الخزانات بينبع",
          "/yanbu/tank-cleaning/sterilization/|شركة تعقيم الخزانات بينبع"]),
        ("/yanbu/pest-control/", "شركة مكافحة حشرات بينبع",
         ["/yanbu/pest-control/cockroaches/|شركة مكافحة الصراصير بينبع",
          "/yanbu/pest-control/bedbugs/|شركة مكافحة البق بينبع",
          "/yanbu/pest-control/rodents/|شركة مكافحة الفئران بينبع",
          "/yanbu/pest-control/termites/|شركة مكافحة النمل الأبيض بينبع",
          "/yanbu/pest-control/spraying/|شركة رش مبيدات بينبع"]),
        ("/yanbu/pool-cleaning/", "شركة تنظيف مسابح بينبع", []),
        ("/hail/", "خدمات سكن في حائل",
         ["/hail/general-cleaning/|شركة تنظيف بحائل",
          "/hail/steam-cleaning/|شركة تنظيف بالبخار بحائل",
          "/hail/tank-cleaning/|شركة تنظيف خزانات بحائل"]),
        ("/rabigh/", "خدمات سكن في رابغ",
         ["/rabigh/general-cleaning/|شركة تنظيف برابغ",
          "/rabigh/general-cleaning/apartments/|تنظيف شقق رابغ",
          "/rabigh/steam-cleaning/|تنظيف بالبخار برابغ",
          "/rabigh/steam-cleaning/sofa/|تنظيف مجالس رابغ",
          "/rabigh/steam-cleaning/carpet/|تنظيف سجاد رابغ",
          "/rabigh/tank-cleaning/|تنظيف خزانات رابغ",
          "/rabigh/tank-cleaning/washing/|غسيل خزانات رابغ",
          "/rabigh/pest-control/|مكافحة حشرات رابغ",
          "/rabigh/pest-control/cockroaches/|مكافحة الصراصير برابغ",
          "/rabigh/pest-control/bedbugs/|مكافحة البق برابغ",
          "/rabigh/pest-control/rodents/|مكافحة القوارض برابغ",
          "/rabigh/pest-control/termites/|مكافحة النمل الأبيض برابغ",
          "/rabigh/pest-control/spraying/|رش مبيدات برابغ",
          "/rabigh/pool-cleaning/|تنظيف مسابح رابغ"]),
    ]
    return details_block(groups, "كل صفحات الخدمات")


def details_en() -> str:
    groups = [
        ("/en/services/general-cleaning/", "Cleaning company in Yanbu",
         ["/en/services/general-cleaning/apartments/|Apartment cleaning in Yanbu",
          "/en/services/general-cleaning/villas/|Villa cleaning in Yanbu",
          "/en/services/general-cleaning/houses/|House cleaning in Yanbu",
          "/en/services/general-cleaning/commercial-buildings/|Building, hotel and clinic cleaning in Yanbu"]),
        ("/en/services/steam-cleaning/", "Steam cleaning in Yanbu",
         ["/en/services/steam-cleaning/sofa/|Sofa steam cleaning in Yanbu",
          "/en/services/steam-cleaning/carpet/|Carpet steam cleaning in Yanbu",
          "/en/services/steam-cleaning/moquette/|Moquette cleaning in Yanbu",
          "/en/services/steam-cleaning/furniture/|Upholstery steam cleaning in Yanbu"]),
        ("/en/services/tank-cleaning/", "Water tank cleaning in Yanbu",
         ["/en/services/tank-cleaning/washing/|Water tank washing in Yanbu",
          "/en/services/tank-cleaning/sterilization/|Water tank sterilisation in Yanbu"]),
    ]
    return details_block(groups, "All our service pages")


def details_block(groups, summary) -> str:
    out = ['<details class="sakan-footer-all"><summary>', summary, '</summary><div class="fgrid">']
    for hub, hub_text, subs in groups:
        part = [f'<div><p class="fh"><a href="{hub}">{hub_text}</a></p>']
        for sub in subs:
            href, text = sub.split("|", 1)
            part.append(f'<a href="{href}">{text}</a>')
        part.append("</div>")
        out.append("".join(part))
    out.append("</div></details>")
    return "".join(out)


def build_ar(base: str) -> str:
    """The Arabic footer is the home page footer as it stands, including its
    "all service pages" block. That block is maintained by
    scripts/footer-services-block.py, so rebuilding it here would undo that work."""
    return base


def build_en(base_ar: str) -> str:
    """English twin of the home footer: same block, same classes, English words."""
    head = base_ar.split('<details class="sakan-footer-all">', 1)[0]

    # brand blurb
    head = head.replace(
        "خدمات تنظيف المنازل والمنشآت والمفروشات والخزانات والمسابح ومكافحة الحشرات في أنحاء المملكة العربية السعودية.",
        "Home cleaning for apartments, villas and buildings, steam cleaning for sofas and carpets, "
        "water-tank cleaning, pool cleaning and pest control across Saudi Arabia.")
    head = head.replace("<strong>شركة سكن للخدمات المنزلية</strong>",
                        "<strong>Sakan Home Services</strong>")
    head = head.replace('aria-label="شركة سكن للخدمات المنزلية، الرئيسية"',
                        'aria-label="Sakan Home Services, home page"')
    # social row
    head = head.replace('aria-label="حسابات سكن على مواقع التواصل"',
                        'aria-label="Sakan on social media"')
    head = head.replace("<span>إنستغرام سكن</span>", "<span>Instagram</span>")
    head = head.replace("<span>يوتيوب سكن</span>", "<span>YouTube</span>")
    head = head.replace("<span>بنترست سكن</span>", "<span>Pinterest</span>")
    # link columns
    head = re.sub(r'<div class="sakan-footer-columns">.*?</div></div>',
                  columns_en(), head, count=1, flags=re.S)
    # contact block
    head = head.replace("<h2>تواصل معنا</h2>", "<h2>Contact us</h2>")
    head = head.replace('aria-label="اتصل بنا"', 'aria-label="Call us"')
    head = head.replace(WA_AR, WA_EN)
    head = head.replace(">راسلنا على واتساب<", ">Message us on WhatsApp<")
    head = head.replace(">المشهد، ينبع 46423، المملكة العربية السعودية<",
                        ">Al Mashhad, Yanbu 46423, Saudi Arabia<")
    return head + details_en() + '<p class="sakan-footer-fine">© Sakan Home Services</p></div></footer>'


def columns_en() -> str:
    key = [("/en/yanbu/", "Cleaning company in Yanbu"),
           ("/en/rabigh/", "Cleaning company in Rabigh"),
           ("/en/hail/", "Cleaning company in Hail")]
    about = [("/en/about/", "About us"),
             ("/en/expectations/", "What the service includes"),
             ("/en/", "Home services in Saudi Arabia"),
             ("/en/works/", "Our work"),
             ("/en/articles/", "Articles"),
             ("/en/privacy/", "Privacy policy")]
    def col(title, links):
        return "<div><h2>%s</h2><ul>%s</ul></div>" % (
            title, "".join('<li><a href="%s">%s</a></li>' % l for l in links))
    return '<div class="sakan-footer-columns">' + col("Key links", key) + col("About Sakan", about) + "</div>"


def main() -> int:
    base_ar = build_ar(home_footer())
    foot_ar = base_ar
    foot_en = build_en(base_ar)

    changed, skipped = [], []
    for path in sorted(ROOT.rglob("*.html")):
        rel = path.relative_to(ROOT).as_posix()
        if ".git" in rel or rel in SKIP or rel in OWNED:
            continue
        s = path.read_text(encoding="utf-8")
        i = s.find("<footer")
        j = s.find("</footer>", i)
        if i < 0 or j < 0:
            skipped.append(rel)
            continue
        j += len("</footer>")
        is_en = re.search(r'<html[^>]*lang="en"', s) is not None
        new = s[:i] + (foot_en if is_en else foot_ar) + s[j:]
        # the stylesheet version is bumped by whoever edits style.css; leave it alone here
        if new != s:
            path.write_text(new, encoding="utf-8")
            changed.append(rel)
    print("updated %d files" % len(changed))
    for c in changed:
        print("  " + c)
    if skipped:
        print("no footer found:", skipped)
    return 0


if __name__ == "__main__":
    sys.exit(main())

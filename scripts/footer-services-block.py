#!/usr/bin/env python3
"""Footer "كل صفحات الخدمات": three equal city columns.

Ahmed asked (2026-12-27) for the block to stop giving Yanbu five family
columns and the other cities one flat list. Each city now carries the same
six families, with their children underneath. A child link is written only
when that page exists on disk, so no URL is ever invented; a city that is
missing a child simply shows the family link.

Run from the repo root:  python3 scripts/footer-services-block.py
"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

CITIES = [
    ('ينبع', 'yanbu', 'خدمات سكن في ينبع'),
    ('رابغ', 'rabigh', 'خدمات سكن في رابغ'),
    ('حائل', 'hail', 'خدمات سكن في حائل'),
]

# family: (path under the city, city-suffixed label, [(child path, label), ...])
FAMILIES = [
    ('general-cleaning', 'شركة تنظيف', [
        ('apartments', 'تنظيف الشقق'),
        ('villas', 'تنظيف الفلل'),
        ('houses', 'تنظيف المنازل'),
        ('commercial-buildings', 'تنظيف العمائر والمنشآت'),
    ]),
    ('steam-cleaning', 'شركة تنظيف بالبخار', [
        ('sofa', 'غسيل الكنب'),
        ('carpet', 'غسيل السجاد'),
        ('moquette', 'غسيل الموكيت'),
        ('furniture', 'تنظيف المفروشات'),
    ]),
    ('tank-cleaning', 'شركة تنظيف خزانات', [
        ('washing', 'غسيل الخزانات'),
        ('sterilization', 'تعقيم الخزانات'),
    ]),
    ('pest-control', 'شركة مكافحة حشرات', [
        ('cockroaches', 'مكافحة الصراصير'),
        ('bedbugs', 'مكافحة البق'),
        ('rodents', 'مكافحة الفئران والقوارض'),
        ('termites', 'مكافحة النمل الأبيض'),
        ('spraying', 'رش المبيدات'),
    ]),
    ('pool-cleaning', 'شركة تنظيف مسابح', []),
    ('insulation', 'شركة عزل', [
        ('roofs', 'عزل الأسطح'),
        ('tanks', 'عزل خزانات المياه'),
    ]),
    ('moth-control', 'شركة مكافحة العثة', []),
]


def exists(path):
    return (ROOT / path / 'index.html').is_file()


def column(city_ar, slug, hub_label):
    out = ['<div><p class="fh"><a href="/%s/">%s</a></p>' % (slug, hub_label)]
    for fam, fam_label, kids in FAMILIES:
        base = '%s/%s' % (slug, fam)
        if not exists(base):
            continue
        out.append('<a href="/%s/"><strong>%s %s</strong></a>' % (base, fam_label, 'بينبع' if slug == 'yanbu' else 'ب' + city_ar))
        for kid, kid_label in kids:
            if exists('%s/%s' % (base, kid)):
                out.append('<a href="/%s/%s/">%s</a>' % (base, kid, kid_label))
    out.append('</div>')
    return ''.join(out)


def block():
    return ('<details class="sakan-footer-all"><summary>كل صفحات الخدمات</summary>'
            '<div class="fgrid">' + ''.join(column(*c) for c in CITIES) + '</div></details>')


# Pages another agent owns: it publishes service cards and menu entries into them, and
# any write from here erases its work. Changes there are requested through main instead.
OWNED = {"index.html", "menu.js", "yanbu/index.html", "rabigh/index.html", "hail/index.html"}


def main():
    new = block()
    print('new block: %d characters' % len(new))
    changed = 0
    listed = subprocess.check_output(['git', 'ls-files', '-z', '*.html'], cwd=ROOT)
    for rel in [r for r in listed.decode('utf-8').split('\0') if r and r not in OWNED]:
        path = ROOT / rel
        s = path.read_text(encoding='utf-8')
        if re.search(r'<html[^>]*lang="en"', s):
            continue  # English pages carry the English block, set by apply-footer.py
        m = re.search(r'<details class="sakan-footer-all">.*?</details>', s, re.S)
        if not m or m.group(0) == new:
            continue
        path.write_text(s[:m.start()] + new + s[m.end():], encoding='utf-8')
        changed += 1
    print('rebuilt on %d pages' % changed)
    return 0


if __name__ == '__main__':
    sys.exit(main())

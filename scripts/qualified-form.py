#!/usr/bin/env python3
"""Turn the quote form into a qualified lead form.

The form used to ask for name, phone, service, one free-text "city and
district" field and a time. It now asks in the order the owner wants:

    region -> city -> district -> service -> preferred time

The city list follows the region, and the district list follows the city, so a
customer cannot send a district that belongs to another city. The WhatsApp
message the form composes carries every answer in that same readable order.

Districts are read from each city's own page ("الأحياء التي نصل إليها"), so
the form only ever offers places the site itself names. The 13 services are
the ones already in the form.

Run from the repo root:  python3 scripts/qualified-form.py
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

REGIONS = [
    ("منطقة المدينة المنورة", "Madinah Region", "yanbu"),
    ("منطقة مكة المكرمة", "Makkah Region", "rabigh"),
    ("منطقة حائل", "Hail Region", "hail"),
]
CITY_AR = {"yanbu": "ينبع", "rabigh": "رابغ", "hail": "حائل"}
CITY_EN = {"yanbu": "Yanbu", "rabigh": "Rabigh", "hail": "Hail"}

SERVICES_AR = ["تنظيف منازل وشقق وفلل", "تنظيف كنب وسجاد وموكيت بالبخار",
               "غسيل وتعقيم خزانات المياه", "تنظيف المسابح", "مكافحة الحشرات والقوارض",
               "مكافحة العثة", "تركيب طارد حمام", "تنظيف المكيفات والدكتات",
               "تنظيف المراتب", "تنظيف الستائر", "إزالة العفن", "عزل الأسطح والخزانات",
               "اختبار جودة المياه", "خدمة أخرى"]
SERVICES_EN = ["Home and apartment cleaning", "Sofa and carpet steam cleaning",
               "Water tank washing and sterilising", "Pool cleaning", "Pest control",
               "Moth control", "Pigeon deterrent", "AC and duct cleaning",
               "Mattress cleaning", "Curtain cleaning", "Mould removal",
               "Roof and tank insulation", "Water quality testing", "Something else"]

FALLBACK = {
    "yanbu": ["العزيزية", "السميري", "الشربتلي", "البندر", "المشهد", "الصواري", "الفهد",
              "الجامعة العربية", "المرجان", "اللؤلؤ", "الياقوت", "المسرّة", "الحوراء",
              "النخيل", "البحيرة", "رضوى"],
    "rabigh": ["الصبوح", "السوق", "الجود", "الفرنيسية الشرقية", "الصليب الشرقي",
               "الصليب الغربي", "الصمد", "النسيم", "النعيم", "الربوة"],
    "hail": ["الجامعيين", "برزان", "مغيضة", "الوسيطاء", "النقرة", "صبابة", "المطار",
             "العزيزية", "المنتزه الغربي", "المنتزه الشرقي", "المصيف", "الزبارة",
             "الزهراء", "السمراء", "الخزامى", "الرصف", "الشفاء", "الوادي", "لبدة",
             "سماح", "المزعبر", "السويفلة", "النسية"],
}


def districts(city: str):
    page = ROOT / city / "index.html"
    try:
        s = page.read_text(encoding="utf-8")
    except OSError:
        return FALLBACK[city]
    m = re.search(r"الأحياء التي ن[^:]{0,20}:(.*?)(?:\.|؛|<)", s, re.S)
    if not m:
        return FALLBACK[city]
    raw = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(1))).strip()
    out = []
    for part in re.split(r"[،,]", raw):
        part = part.strip(" .،")
        part = re.sub(r"^و?(حي\s+)?", "", part).strip()
        for one in re.split(r"\s+و(?=\S)", part):     # "البحيرة ورضوى"
            one = one.strip()
            if one and len(one) < 30 and one not in out:
                out.append(one)
    return out or FALLBACK[city]


def data_js() -> str:
    regions = []
    for ar, en, city in REGIONS:
        regions.append({"ar": ar, "en": en, "cityAr": CITY_AR[city], "cityEn": CITY_EN[city],
                        "districts": districts(city)})
    return json.dumps(regions, ensure_ascii=False, separators=(",", ":"))


def fields(lang: str, kind: str) -> str:
    ar = lang == "ar"
    cls = "hf-field" if kind == "hero" else "cf-row"
    t = {
        "name": "الاسم" if ar else "Name",
        "nameph": "اسمك" if ar else "Your name",
        "phone": "رقم الجوال" if ar else "Mobile number",
        "region": "المنطقة" if ar else "Region",
        "regionph": "اختر المنطقة" if ar else "Choose a region",
        "city": "المدينة" if ar else "City",
        "cityph": "اختر المدينة" if ar else "Choose a city",
        "district": "الحي" if ar else "District",
        "districtph": "اختر الحي" if ar else "Choose a district",
        "service": "الخدمة المطلوبة" if ar else "Service",
        "serviceph": "اختر الخدمة" if ar else "Choose a service",
        "when": "الوقت المناسب" if ar else "Preferred time",
        "other": "حي آخر" if ar else "Another district",
        "msg": "رسالة (اختياري)" if ar else "Message (optional)",
        "msgph": ("تفاصيل المكان أو الموعد أو أي شيء يهمنا معرفته" if ar
                  else "Anything about the place, the time or the job"),
    }
    services = SERVICES_AR if ar else SERVICES_EN
    opts = "".join("<option>%s</option>" % s for s in services)
    out = [
        '<div class="%s"><label for="%%s-name">%s</label><input id="%%s-name" name="name" type="text" '
        'autocomplete="name" required placeholder="%s"></div>' % (cls, t["name"], t["nameph"]),
        '<div class="%s"><label for="%%s-phone">%s</label><input id="%%s-phone" name="phone" type="tel" '
        'inputmode="tel" autocomplete="tel" required placeholder="05X XXX XXXX" dir="ltr"></div>'
        % (cls, t["phone"]),
        '<div class="%s"><label for="%%s-region">%s</label><select id="%%s-region" name="region" required>'
        '<option value="">%s</option>%s</select></div>' % (
            cls, t["region"], t["regionph"],
            "".join("<option>%s</option>" % (r[0] if ar else r[1]) for r in REGIONS)),
        '<div class="%s"><label for="%%s-city">%s</label><select id="%%s-city" name="city" required '
        'disabled><option value="">%s</option></select></div>' % (cls, t["city"], t["cityph"]),
        '<div class="%s"><label for="%%s-district">%s</label><select id="%%s-district" name="district" '
        'required disabled><option value="">%s</option></select></div>' % (cls, t["district"], t["districtph"]),
        '<div class="%s"><label for="%%s-service">%s</label><select id="%%s-service" name="service" required>'
        '<option value="">%s</option>%s</select></div>' % (cls, t["service"], t["serviceph"], opts),
        '<div class="%s"><label for="%%s-when">%s</label><select id="%%s-when" name="when" required>'
        '<option>%s</option><option>%s</option><option>%s</option></select></div>'
        % (cls, t["when"], "الآن" if ar else "Now", "غدًا" if ar else "Tomorrow",
           "هذا الأسبوع" if ar else "This week"),
    ]
    if kind == "contact":
        out.append('<div class="%s"><label for="%%s-msg">%s</label><textarea id="%%s-msg" name="msg" rows="3" '
                   'placeholder="%s"></textarea></div>' % (cls, t["msg"], t["msgph"]))
    prefix = "hf" if kind == "hero" else "cf"
    return "\n".join(out).replace("%s-", prefix + "-")


def script(lang: str, fid: str) -> str:
    ar = lang == "ar"
    labels = {
        "head": "طلب خدمة من موقع سكن" if ar else "Service request from the Sakan website",
        "name": "الاسم" if ar else "Name",
        "phone": "الجوال" if ar else "Mobile",
        "region": "المنطقة" if ar else "Region",
        "city": "المدينة" if ar else "City",
        "district": "الحي" if ar else "District",
        "service": "الخدمة" if ar else "Service",
        "when": "الوقت المناسب" if ar else "Preferred time",
        "msg": "ملاحظات" if ar else "Notes",
        "other": "غير مذكور في القائمة" if ar else "not in the list",
    }
    return r"""<script>(function(){var f=document.getElementById('%s');if(!f)return;
var R=%s;
var rs=f.elements['region'],cs=f.elements['city'],ds=f.elements['district'];
function fill(sel,items,ph){sel.innerHTML='<option value="">'+ph+'</option>'+items.map(function(v){return '<option>'+v+'</option>'}).join('');}
fill(rs,R.map(function(r){return '%s'?r.ar:r.en}),rs.options[0].textContent);
rs.addEventListener('change',function(){var r=R.filter(function(x){return ('%s'?x.ar:x.en)===rs.value})[0];
 cs.disabled=!r;fill(cs,r?[('%s'?r.cityAr:r.cityEn)]:[],cs.options[0].textContent);if(r)cs.selectedIndex=1;
 ds.disabled=true;fill(ds,[],'%s');});
cs.addEventListener('change',function(){var r=R.filter(function(x){return ('%s'?x.cityAr:x.cityEn)===cs.value})[0];
 ds.disabled=!r;fill(ds,r?r.districts.concat(['%s']):[],'%s');});
f.addEventListener('submit',function(e){e.preventDefault();
function v(n){var el=f.elements[n];return el&&el.value?el.value.trim():''}
var msg='%s\\n'+'%s: '+v('name')+'\\n'+'%s: '+v('phone')+'\\n'+'%s: '+v('region')+'\\n'+'%s: '+v('city')+'\\n'+'%s: '+v('district')+'\\n'+'%s: '+v('service')+'\\n'+'%s: '+v('when');
if(v('msg'))msg+='\\n'+'%s: '+v('msg');
window.open('https://wa.me/201143365403?text='+encodeURIComponent(msg),'_blank','noopener');});})();</script>""" % (
        fid, data_js(),
        "true" if ar else "false", "true" if ar else "false", "true" if ar else "false",
        "الحي" if ar else "District", "true" if ar else "false",
        "حي آخر" if ar else "Another district", "الحي" if ar else "District",
        labels["head"], labels["name"], labels["phone"], labels["region"], labels["city"],
        labels["district"], labels["service"], labels["when"], labels["msg"])


# Pages another agent owns: it publishes service cards and menu entries into them, and
# any write from here erases its work. Changes there are requested through main instead.
OWNED = {"index.html", "menu.js", "yanbu/index.html", "rabigh/index.html", "hail/index.html"}


def main() -> int:
    changed = 0
    for page in sorted(ROOT.rglob("*.html")):
        rel = page.relative_to(ROOT).as_posix()
        if rel.startswith("scripts/") or rel in OWNED:
            continue
        s = page.read_text(encoding="utf-8")
        m = re.search(r'<form class="(hero-form|contact-form)" id="(hero-request|contact-form)">(.*?)</form>',
                      s, re.S)
        if not m:
            continue
        kind = "hero" if m.group(1) == "hero-form" else "contact"
        fid = m.group(2)
        lang = "en" if re.search(r'<html[^>]*lang="en"', s) else "ar"
        body = m.group(3)
        # keep the title line and the submit button / note, replace only the fields
        head = re.search(r"^\s*(<p class=\"hf-title\">.*?</p>)", body, re.S)
        tail = re.search(r"(<button.*?</button>\s*<p class=\"[a-z]+-note\">.*?</p>\s*)$", body, re.S)
        new_body = "\n" + (head.group(1) + "\n" if head else "") + \
            '<div class="%s">\n%s\n</div>\n' % ("hf-grid" if kind == "hero" else "", fields(lang, kind)) + \
            (tail.group(1) if tail else "")
        new_form = '<form class="%s" id="%s">%s</form>' % (m.group(1), fid, new_body)
        s2 = s[:m.start()] + new_form + s[m.end():]
        # replace the compose script
        s2 = re.sub(r"<script>\(function\(\)\{var f=document\.getElementById\('%s'\);.*?</script>" % re.escape(fid),
                    script(lang, fid), s2, count=1, flags=re.S)
        if s2 != s:
            page.write_text(s2, encoding="utf-8")
            changed += 1
            print("  form rebuilt: %s (%s, %s)" % (rel, lang, kind))
    print("forms rebuilt: %d" % changed)
    return 0


if __name__ == "__main__":
    sys.exit(main())

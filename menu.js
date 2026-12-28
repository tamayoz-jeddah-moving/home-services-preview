/* Slide-out menu for the Sakan home-services site (2026-12-16).
   Builds the panel, highlights the current page, and handles
   open/close by tap outside, Escape and the close button.
   2026-12-26: services are grouped by city. خدماتنا opens the city,
   the city opens that city's services, so a new city is one more entry. */
(function () {
  var P = '';
  /* The drawer's city-level look ships with this file, so a cached style.css
     can never pair old rules with the new markup. */
  var CSS = '.mn-lbl{padding:13px 18px;font-size:1rem;font-weight:700;color:#08252B;border-bottom:1px solid rgba(6,47,56,.08)}'
    + '.mn-lbl:hover{background:rgba(6,47,56,.05)}'
    + '.mn-lbl:focus-visible{outline:2px solid #0E6E72;outline-offset:-2px;background:transparent}'
    + '.mn-chev{font-size:.9em;opacity:.85}'
    + '.mn-sub .mn-lbl{padding-inline-start:34px;padding-block:12px;font-size:.95rem;font-weight:700;color:#0E6E72;border-bottom:1px solid rgba(6,47,56,.06)}'
    + '.mn-sub .mn-lbl:hover{background:rgba(14,110,114,.08)}'
    + '.mn-sub .mn-sub a{padding-inline-start:50px;font-size:.92rem}';
  if (!document.getElementById('mn-style')) {
    var st = document.createElement('style');
    st.id = 'mn-style';
    st.appendChild(document.createTextNode(CSS));
    document.head.appendChild(st);
  }
  var EN = (document.documentElement.lang || '').slice(0, 2) === 'en';
  var EN_ITEMS = [
    { t: 'link', h: P + '/en/', label: 'Home' },
    { t: 'hr' },
    { t: 'grp', label: 'Services', items: [
      { t: 'grp', label: 'Yanbu', items: [
        { t: 'link', h: P + '/en/services/general-cleaning/', label: 'Cleaning service' },
        { t: 'link', h: P + '/en/services/steam-cleaning/', label: 'Steam cleaning' },
        { t: 'link', h: P + '/en/services/tank-cleaning/', label: 'Tank cleaning' }
      ] }
    ] },
    { t: 'link', h: P + '/en/other-services/', label: 'Other services' },
    { t: 'grp', label: 'Cities', items: [
      { t: 'link', h: P + '/en/yanbu/', label: 'Yanbu' },
      { t: 'link', h: P + '/en/rabigh/', label: 'Rabigh' },
      { t: 'link', h: P + '/en/hail/', label: 'Hail' }
    ] },
    { t: 'hr' },
    { t: 'link', h: P + '/en/works/', label: 'Our work' },
    { t: 'link', h: P + '/en/articles/', label: 'Articles' },
    { t: 'link', h: P + '/en/about/', label: 'About us' },
    { t: 'link', h: P + '/en/contact/', label: 'Contact us' },
    { t: 'link', h: P + '/en/expectations/', label: 'What the service includes' },
    { t: 'link', h: P + '/en/privacy/', label: 'Privacy policy' }
  ];
  var ITEMS = EN ? EN_ITEMS : [
    { t: 'link', h: P + '/', label: 'الرئيسية' },
    { t: 'hr' },
    { t: 'grp', label: 'خدماتنا', items: [
      { t: 'grp', label: 'ينبع', items: [
        { t: 'link', h: P + '/yanbu/general-cleaning/', label: 'خدمة تنظيف' },
        { t: 'link', h: P + '/yanbu/steam-cleaning/', label: 'خدمة تنظيف بالبخار' },
        { t: 'link', h: P + '/yanbu/tank-cleaning/', label: 'خدمة تنظيف خزانات' },
        { t: 'link', h: P + '/yanbu/pest-control/', label: 'مكافحة حشرات' },
        { t: 'link', h: P + '/yanbu/pigeon-deterrent/', label: 'تركيب طارد حمام' },
        { t: 'link', h: P + '/yanbu/moth-control/', label: 'مكافحة العثة' },
        { t: 'link', h: P + '/yanbu/marble-polishing/', label: 'جلي الرخام' },
        { t: 'link', h: P + '/yanbu/plumbing/', label: 'سباك' },
        { t: 'link', h: P + '/yanbu/carpentry/', label: 'نجار' },
        { t: 'link', h: P + '/yanbu/painting/', label: 'دهان' },
        { t: 'link', h: P + '/yanbu/water-leak-detection/', label: 'كشف تسربات المياه' },
        { t: 'link', h: P + '/yanbu/pool-cleaning/', label: 'تنظيف مسابح' },
        { t: 'link', h: P + '/yanbu/ac-duct-cleaning/', label: 'تنظيف المكيفات والدكتات' },
        { t: 'link', h: P + '/yanbu/mattress-cleaning/', label: 'تنظيف المراتب' },
        { t: 'link', h: P + '/yanbu/curtain-cleaning/', label: 'تنظيف الستائر' },
        { t: 'link', h: P + '/yanbu/mould-removal/', label: 'إزالة العفن' },
        { t: 'link', h: P + '/yanbu/insulation/', label: 'عزل الأسطح والخزانات' },
        { t: 'link', h: P + '/yanbu/water-testing/', label: 'اختبار جودة المياه' }
      ] },
      { t: 'grp', label: 'حائل', items: [
        { t: 'link', h: P + '/hail/general-cleaning/', label: 'خدمة تنظيف' },
        { t: 'link', h: P + '/hail/steam-cleaning/', label: 'خدمة تنظيف بالبخار' },
        { t: 'link', h: P + '/hail/tank-cleaning/', label: 'خدمة تنظيف خزانات' },
        { t: 'link', h: P + '/hail/pest-control/', label: 'مكافحة حشرات' },
        { t: 'link', h: P + '/hail/pigeon-deterrent/', label: 'تركيب طارد حمام' },
        { t: 'link', h: P + '/hail/moth-control/', label: 'مكافحة العثة' },
        { t: 'link', h: P + '/hail/marble-polishing/', label: 'جلي الرخام' },
        { t: 'link', h: P + '/hail/plumbing/', label: 'سباك' },
        { t: 'link', h: P + '/hail/carpentry/', label: 'نجار' },
        { t: 'link', h: P + '/hail/painting/', label: 'دهان' },
        { t: 'link', h: P + '/hail/water-leak-detection/', label: 'كشف تسربات المياه' },
        { t: 'link', h: P + '/hail/pool-cleaning/', label: 'تنظيف مسابح' },
        { t: 'link', h: P + '/hail/ac-duct-cleaning/', label: 'تنظيف المكيفات والدكتات' },
        { t: 'link', h: P + '/hail/mattress-cleaning/', label: 'تنظيف المراتب' },
        { t: 'link', h: P + '/hail/curtain-cleaning/', label: 'تنظيف الستائر' },
        { t: 'link', h: P + '/hail/mould-removal/', label: 'إزالة العفن' },
        { t: 'link', h: P + '/hail/insulation/', label: 'عزل الأسطح والخزانات' },
        { t: 'link', h: P + '/hail/water-testing/', label: 'اختبار جودة المياه' }
      ] },
      { t: 'grp', label: 'رابغ', items: [
        { t: 'link', h: P + '/rabigh/general-cleaning/', label: 'خدمة تنظيف' },
        { t: 'link', h: P + '/rabigh/steam-cleaning/', label: 'خدمة تنظيف بالبخار' },
        { t: 'link', h: P + '/rabigh/tank-cleaning/', label: 'خدمة تنظيف خزانات' },
        { t: 'link', h: P + '/rabigh/pest-control/', label: 'مكافحة حشرات' },
        { t: 'link', h: P + '/rabigh/pigeon-deterrent/', label: 'تركيب طارد حمام' },
        { t: 'link', h: P + '/rabigh/moth-control/', label: 'مكافحة العثة' },
        { t: 'link', h: P + '/rabigh/marble-polishing/', label: 'جلي الرخام' },
        { t: 'link', h: P + '/rabigh/plumbing/', label: 'سباك' },
        { t: 'link', h: P + '/rabigh/carpentry/', label: 'نجار' },
        { t: 'link', h: P + '/rabigh/painting/', label: 'دهان' },
        { t: 'link', h: P + '/rabigh/water-leak-detection/', label: 'كشف تسربات المياه' },
        { t: 'link', h: P + '/rabigh/pool-cleaning/', label: 'تنظيف مسابح' },
        { t: 'link', h: P + '/rabigh/ac-duct-cleaning/', label: 'تنظيف المكيفات والدكتات' },
        { t: 'link', h: P + '/rabigh/mattress-cleaning/', label: 'تنظيف المراتب' },
        { t: 'link', h: P + '/rabigh/curtain-cleaning/', label: 'تنظيف الستائر' },
        { t: 'link', h: P + '/rabigh/mould-removal/', label: 'إزالة العفن' },
        { t: 'link', h: P + '/rabigh/insulation/', label: 'عزل الأسطح والخزانات' },
        { t: 'link', h: P + '/rabigh/water-testing/', label: 'اختبار جودة المياه' }
      ] }
    ] },
    { t: 'link', h: P + '/other-services/', label: 'خدمات أخرى' },
    { t: 'hr' },
    { t: 'link', h: P + '/works/', label: 'أعمالنا' },
    { t: 'link', h: P + '/articles/', label: 'المقالات' },
    { t: 'link', h: P + '/about/', label: 'من نحن' },
    { t: 'link', h: P + '/contact/', label: 'اتصل بنا' },
    { t: 'link', h: P + '/expectations/', label: 'ما تشمله الخدمة' },
    { t: 'link', h: P + '/privacy/', label: 'سياسة الخصوصية' }
  ];

  function norm(p) {
    p = (p || '/').replace(/index\.html$/, '');
    if (p.charAt(p.length - 1) !== '/') p += '/';
    return p;
  }
  var here = norm(location.pathname);
  function flat(items, out) {
    out = out || [];
    for (var i = 0; i < items.length; i++) {
      var it = items[i];
      if (it.t === 'link') out.push(it);
      else if (it.t === 'grp') flat(it.items, out);
    }
    return out;
  }
  function current() {
    var exact = null, best = null;
    var all = flat(ITEMS);
    for (var i = 0; i < all.length; i++) {
      var h = norm(all[i].h);
      if (h === here) { exact = h; break; }
      if (h !== norm(P + '/') && here.indexOf(h) === 0 && (!best || h.length > best.length)) best = h;
    }
    return exact || best;
  }
  var CUR = current();
  function holdsCurrent(it) {
    if (it.t === 'link') return norm(it.h) === CUR;
    if (it.t !== 'grp') return false;
    for (var i = 0; i < it.items.length; i++) {
      if (holdsCurrent(it.items[i])) return true;
    }
    return false;
  }

  var btn = document.querySelector('.mnbtn');
  if (!btn || document.getElementById('mn')) return;

  var wrap = document.createElement('div');
  wrap.className = 'mn';
  wrap.id = 'mn';

  var ov = document.createElement('div');
  ov.className = 'mn-ov';
  ov.setAttribute('data-mn-close', '');
  wrap.appendChild(ov);

  var pan = document.createElement('aside');
  pan.className = 'mn-pan';
  pan.setAttribute('role', 'dialog');
  pan.setAttribute('aria-modal', 'true');
  pan.setAttribute('aria-labelledby', 'mn-t');

  var top = document.createElement('div');
  top.className = 'mn-top';
  var brand = document.createElement('span');
  brand.className = 'mn-brand';
  brand.id = 'mn-t';
  brand.appendChild(document.createTextNode(EN ? 'Sakan Home Services' : 'شركة سكن للخدمات المنزلية'));
  var small = document.createElement('small');
  small.textContent = EN ? 'Home services in Yanbu, Rabigh and Hail' : 'خدمات منزلية في ينبع ورابغ وحائل';
  brand.appendChild(small);
  var x = document.createElement('button');
  x.type = 'button';
  x.className = 'mn-x';
  x.setAttribute('data-mn-close', '');
  x.setAttribute('aria-label', EN ? 'Close menu' : 'إغلاق القائمة');
  x.innerHTML = '&#10005;';
  top.appendChild(brand);
  top.appendChild(x);
  pan.appendChild(top);

  var body = document.createElement('div');
  body.className = 'mn-body';
  var nav = document.createElement('nav');
  nav.className = 'mn-nav';
  nav.setAttribute('aria-label', EN ? 'Main menu' : 'القائمة الرئيسية');

  var subId = 0;
  function build(items, host, level) {
    for (var i = 0; i < items.length; i++) {
      var it = items[i];
      if (it.t === 'hr') {
        var hr = document.createElement('div');
        hr.className = 'mn-hr';
        host.appendChild(hr);
        continue;
      }
      if (it.t === 'grp') {
        var sid = 'mn-sub-' + (subId++);
        var lbl = document.createElement('button');
        lbl.type = 'button';
        lbl.className = level > 0 ? 'mn-lbl mn-lbl-city' : 'mn-lbl';
        lbl.setAttribute('aria-expanded', 'false');
        lbl.setAttribute('aria-controls', sid);
        var lt = document.createElement('span');
        lt.className = 'mn-lbl-t';
        lt.textContent = it.label;
        var ch = document.createElement('span');
        ch.className = 'mn-chev';
        ch.setAttribute('aria-hidden', 'true');
        ch.innerHTML = '&#9662;';
        lbl.appendChild(lt);
        lbl.appendChild(ch);
        var sub = document.createElement('div');
        sub.className = 'mn-sub';
        sub.id = sid;
        sub.hidden = true;
        build(it.items, sub, level + 1);
        host.appendChild(lbl);
        host.appendChild(sub);
        if (holdsCurrent(it)) {
          lbl.setAttribute('aria-expanded', 'true');
          sub.hidden = false;
        }
        lbl.addEventListener('click', function () {
          var isOpen = this.getAttribute('aria-expanded') === 'true';
          this.setAttribute('aria-expanded', isOpen ? 'false' : 'true');
          var sw = document.getElementById(this.getAttribute('aria-controls'));
          if (sw) sw.hidden = isOpen;
        });
        continue;
      }
      var a = document.createElement('a');
      a.href = it.h;
      a.textContent = it.label;
      if (norm(it.h) === CUR) a.setAttribute('aria-current', 'page');
      host.appendChild(a);
    }
  }
  build(ITEMS, nav, 0);
  body.appendChild(nav);

  var cta = document.createElement('a');
  cta.className = 'mn-cta';
  cta.href = 'tel:+201143365403';
  cta.appendChild(document.createTextNode(EN ? 'Call now: ' : 'اتصل الآن: '));
  var bdi = document.createElement('bdi');
  bdi.setAttribute('dir', 'ltr');
  bdi.textContent = '+20 114 336 5403';
  cta.appendChild(bdi);
  body.appendChild(cta);
  pan.appendChild(body);
  wrap.appendChild(pan);
  document.body.appendChild(wrap);

  var last = null;
  function open() {
    last = document.activeElement;
    wrap.setAttribute('data-open', 'true');
    wrap.removeAttribute('aria-hidden');
    btn.setAttribute('aria-expanded', 'true');
    document.body.classList.add('mn-lock');
    var f = pan.querySelector('.mn-x');
    if (f) f.focus();
  }
  function close() {
    wrap.removeAttribute('data-open');
    wrap.setAttribute('aria-hidden', 'true');
    btn.setAttribute('aria-expanded', 'false');
    document.body.classList.remove('mn-lock');
    if (last && last.focus) last.focus();
  }
  btn.addEventListener('click', open);
  wrap.addEventListener('click', function (e) {
    var el = e.target;
    while (el && el !== wrap) {
      if (el.hasAttribute && el.hasAttribute('data-mn-close')) { close(); return; }
      el = el.parentNode;
    }
  });
  document.addEventListener('keydown', function (e) {
    if (wrap.getAttribute('data-open') !== 'true') return;
    if (e.key === 'Escape') { e.preventDefault(); close(); return; }
    if (e.key === 'Tab') {
      var f = pan.querySelectorAll('a[href],button');
      if (!f.length) return;
      var first = f[0], lastEl = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); lastEl.focus(); }
      else if (!e.shiftKey && document.activeElement === lastEl) { e.preventDefault(); first.focus(); }
    }
  });

  /* ---- header services dropdown (desktop) ---- */
  var HDMCSS = '.hdm{position:relative;order:2}'
    + '.hdm-btn{display:inline-flex;align-items:center;gap:6px;background:#fff;border:1px solid rgba(6,47,56,.16);border-radius:11px;padding:8px 14px;font:inherit;font-size:.93rem;font-weight:800;color:#0E5C63;cursor:pointer}'
    + '.hdm-btn:hover,.hdm-btn[aria-expanded="true"]{background:#F1F6F6}'
    + '.hdm-btn span{font-size:.8em}'
    + '.hdm-p{position:absolute;top:calc(100% + 10px);inset-inline-start:0;z-index:60;background:#fff;border:1px solid rgba(6,47,56,.12);border-radius:16px;box-shadow:0 26px 54px -26px rgba(6,47,56,.55);padding:16px;width:min(760px,calc(100vw - 48px))}'
    + '.hdm-in{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px 20px}'
    + '.hdm-col{display:flex;flex-direction:column;gap:5px;min-width:0}'
    + '.hdm-h{font-weight:800;color:#08252B;text-decoration:none;font-size:.95rem;border-bottom:1px solid rgba(6,47,56,.10);padding-bottom:6px;margin-bottom:4px}'
    + '.hdm-h:hover{text-decoration:underline}'
    + '.hdm-col a{color:#0E6E72;text-decoration:none;font-size:.88rem;line-height:1.65}'
    + '.hdm-col a:hover{text-decoration:underline}'
    + '.hdm-cities{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:16px;border-top:1px solid rgba(6,47,56,.10);padding-top:12px;margin-top:2px}'
    + '.hdm-cities a{font-weight:800;color:#C9502A;text-decoration:none;font-size:.9rem}'
    + '.hdm-cities a:hover{text-decoration:underline}'
    + '@media(max-width:900px){.hdm{display:none}}';
  if (!document.getElementById('hdm-style')) {
    var hs = document.createElement('style');
    hs.id = 'hdm-style';
    hs.appendChild(document.createTextNode(HDMCSS));
    document.head.appendChild(hs);
  }
  (function buildDropdown() {
    var bar = document.querySelector('header .bar');
    if (!bar || document.getElementById('hdm')) return;
    var ref = bar.querySelector('nav');
    var box = document.createElement('div');
    box.className = 'hdm';
    box.id = 'hdm';
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'hdm-btn';
    b.setAttribute('aria-expanded', 'false');
    b.setAttribute('aria-controls', 'hdm-p');
    b.appendChild(document.createTextNode(EN ? 'Services ' : 'خدماتنا '));
    var chev = document.createElement('span');
    chev.setAttribute('aria-hidden', 'true');
    chev.innerHTML = '&#9662;';
    b.appendChild(chev);
    var panel = document.createElement('div');
    panel.className = 'hdm-p';
    panel.id = 'hdm-p';
    panel.hidden = true;
    var inner = document.createElement('div');
    inner.className = 'hdm-in';
    var groups = EN ? [
      { h: '/en/services/general-cleaning/', t: 'General cleaning', items: [
        ['/en/services/general-cleaning/apartments/', 'Apartment cleaning'],
        ['/en/services/general-cleaning/villas/', 'Villa cleaning'],
        ['/en/services/general-cleaning/houses/', 'House cleaning'],
        ['/en/services/general-cleaning/commercial-buildings/', 'Buildings, hotels, clinics']] },
      { h: '/en/services/steam-cleaning/', t: 'Steam cleaning', items: [
        ['/en/services/steam-cleaning/sofa/', 'Sofa steam cleaning'],
        ['/en/services/steam-cleaning/carpet/', 'Carpet steam cleaning'],
        ['/en/services/steam-cleaning/moquette/', 'Moquette cleaning'],
        ['/en/services/steam-cleaning/furniture/', 'Upholstery cleaning']] },
      { h: '/en/services/tank-cleaning/', t: 'Water tanks', items: [
        ['/en/services/tank-cleaning/washing/', 'Tank washing'],
        ['/en/services/tank-cleaning/sterilization/', 'Tank sterilisation']] }
    ] : [
      { h: '/yanbu/general-cleaning/', t: 'التنظيف العام', items: [
        ['/yanbu/general-cleaning/apartments/', 'تنظيف الشقق'],
        ['/yanbu/general-cleaning/villas/', 'تنظيف الفلل'],
        ['/yanbu/general-cleaning/houses/', 'تنظيف البيوت والمنازل'],
        ['/yanbu/general-cleaning/commercial-buildings/', 'تنظيف العمائر والفنادق'],
        ['/yanbu/pool-cleaning/', 'تنظيف المسابح']] },
      { h: '/yanbu/steam-cleaning/', t: 'التنظيف بالبخار', items: [
        ['/yanbu/steam-cleaning/sofa/', 'غسيل الكنب'],
        ['/yanbu/steam-cleaning/carpet/', 'غسيل السجاد'],
        ['/yanbu/steam-cleaning/moquette/', 'غسيل الموكيت'],
        ['/yanbu/steam-cleaning/furniture/', 'تنظيف المفروشات']] },
      { h: '/yanbu/tank-cleaning/', t: 'خزانات المياه', items: [
        ['/yanbu/tank-cleaning/washing/', 'غسيل الخزانات'],
        ['/yanbu/tank-cleaning/sterilization/', 'تعقيم الخزانات']] },
      { h: '/yanbu/pest-control/', t: 'مكافحة الحشرات', items: [
        ['/yanbu/pest-control/cockroaches/', 'مكافحة الصراصير'],
        ['/yanbu/pest-control/bedbugs/', 'مكافحة البق'],
        ['/yanbu/pest-control/rodents/', 'مكافحة الفئران والقوارض'],
        ['/yanbu/pest-control/termites/', 'مكافحة النمل الأبيض'],
        ['/yanbu/pest-control/spraying/', 'رش المبيدات']] },
      { h: '/yanbu/pigeon-deterrent/', t: 'تركيب طارد الحمام', items: [
        ['/yanbu/pigeon-deterrent/', 'تركيب طارد الحمام في ينبع'],
        ['/hail/pigeon-deterrent/', 'تركيب طارد الحمام في حائل'],
        ['/rabigh/pigeon-deterrent/', 'تركيب طارد الحمام في رابغ']] },
      { h: '/yanbu/moth-control/', t: 'مكافحة العثة', items: [
        ['/yanbu/moth-control/', 'مكافحة العثة في ينبع'],
        ['/hail/moth-control/', 'مكافحة العثة في حائل'],
        ['/rabigh/moth-control/', 'مكافحة العثة في رابغ']] },
      { h: '/yanbu/marble-polishing/', t: 'جلي الرخام', items: [
        ['/yanbu/marble-polishing/', 'جلي الرخام في ينبع'],
        ['/hail/marble-polishing/', 'جلي الرخام في حائل'],
        ['/rabigh/marble-polishing/', 'جلي الرخام في رابغ']] },
      { h: '/yanbu/plumbing/', t: 'سباك', items: [
        ['/yanbu/plumbing/', 'سباك في ينبع'],
        ['/hail/plumbing/', 'سباك في حائل'],
        ['/rabigh/plumbing/', 'سباك في رابغ']] },
      { h: '/yanbu/carpentry/', t: 'نجار', items: [
        ['/yanbu/carpentry/', 'نجار في ينبع'],
        ['/hail/carpentry/', 'نجار في حائل'],
        ['/rabigh/carpentry/', 'نجار في رابغ']] },
      { h: '/yanbu/painting/', t: 'دهان', items: [
        ['/yanbu/painting/', 'دهان في ينبع'],
        ['/hail/painting/', 'دهان في حائل'],
        ['/rabigh/painting/', 'دهان في رابغ']] },
      { h: '/yanbu/water-leak-detection/', t: 'كشف تسربات المياه', items: [
        ['/yanbu/water-leak-detection/', 'كشف تسربات المياه في ينبع'],
        ['/hail/water-leak-detection/', 'كشف تسربات المياه في حائل'],
        ['/rabigh/water-leak-detection/', 'كشف تسربات المياه في رابغ']] },
      { h: '/yanbu/insulation/', t: 'شركة عزل', items: [
        ['/yanbu/insulation/tanks/', 'عزل خزانات المياه'],
        ['/yanbu/insulation/roofs/', 'عزل الأسطح']] }
    ];
    for (var gi = 0; gi < groups.length; gi++) {
      var g = groups[gi];
      var col = document.createElement('div');
      col.className = 'hdm-col';
      var head = document.createElement('a');
      head.className = 'hdm-h';
      head.href = P + g.h;
      head.textContent = g.t;
      col.appendChild(head);
      for (var ii = 0; ii < g.items.length; ii++) {
        var ln = document.createElement('a');
        ln.href = P + g.items[ii][0];
        ln.textContent = g.items[ii][1];
        col.appendChild(ln);
      }
      inner.appendChild(col);
    }
    var cities = document.createElement('div');
    cities.className = 'hdm-cities';
    var c1 = document.createElement('a');
    c1.href = P + '/yanbu/';
    c1.textContent = EN ? 'All Yanbu services' : 'كل خدمات ينبع';
    var c2 = document.createElement('a');
    c2.href = P + '/hail/';
    c2.textContent = EN ? 'All Hail services' : 'كل خدمات حائل';
    var c3 = document.createElement('a');
    c3.href = P + '/rabigh/';
    c3.textContent = EN ? 'All Rabigh services' : 'كل خدمات رابغ';
    cities.appendChild(c1);
    cities.appendChild(c3);
    cities.appendChild(c2);
    inner.appendChild(cities);
    panel.appendChild(inner);
    box.appendChild(b);
    box.appendChild(panel);
    bar.insertBefore(box, ref || null);
    function setOpen(v) {
      panel.hidden = !v;
      b.setAttribute('aria-expanded', v ? 'true' : 'false');
    }
    b.addEventListener('click', function (e) {
      e.stopPropagation();
      setOpen(panel.hidden);
    });
    document.addEventListener('click', function (e) {
      if (!box.contains(e.target)) setOpen(false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !panel.hidden) { setOpen(false); b.focus(); }
    });
  })();

  /* ---- footer: اتصل بنا next to من نحن on every page ---- */
  (function () {
    var cols = document.querySelectorAll('.sakan-footer-columns > div');
    for (var i = 0; i < cols.length; i++) {
      var h = cols[i].querySelector('h2');
      if (!h) continue;
      var txt = h.textContent.trim();
      if (txt !== 'عن سكن' && txt !== 'About Sakan') continue;
      var ul = cols[i].querySelector('ul');
      if (!ul || ul.querySelector('a[href$="/contact/"]')) return;
      var li = document.createElement('li');
      var a = document.createElement('a');
      a.href = P + (EN ? '/en/contact/' : '/contact/');
      a.textContent = EN ? 'Contact us' : 'اتصل بنا';
      li.appendChild(a);
      var first = ul.firstElementChild;
      if (first && first.nextElementSibling) ul.insertBefore(li, first.nextElementSibling);
      else ul.appendChild(li);
      return;
    }
  })();

})();

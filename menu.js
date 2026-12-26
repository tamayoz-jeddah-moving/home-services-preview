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
    { t: 'hr' },
    { t: 'link', h: P + '/en/works/', label: 'Our work' },
    { t: 'link', h: P + '/en/articles/', label: 'Articles' },
    { t: 'link', h: P + '/en/about/', label: 'About us' },
    { t: 'link', h: P + '/en/#contact', label: 'Contact us' },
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
        { t: 'link', h: P + '/yanbu/pest-control/', label: 'مكافحة حشرات' }
      ] },
      { t: 'grp', label: 'حائل', items: [
        { t: 'link', h: P + '/hail/general-cleaning/', label: 'خدمة تنظيف' },
        { t: 'link', h: P + '/hail/steam-cleaning/', label: 'خدمة تنظيف بالبخار' },
        { t: 'link', h: P + '/hail/tank-cleaning/', label: 'خدمة تنظيف خزانات' },
        { t: 'link', h: P + '/hail/pest-control/', label: 'مكافحة حشرات' }
      ] }
    ] },
    { t: 'hr' },
    { t: 'link', h: P + '/works/', label: 'أعمالنا' },
    { t: 'link', h: P + '/articles/', label: 'المقالات' },
    { t: 'link', h: P + '/about/', label: 'من نحن' },
    { t: 'link', h: P + '/#contact', label: 'اتصل بنا' },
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
  small.textContent = EN ? 'Home services in Yanbu' : 'خدمات منزلية في ينبع';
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
})();

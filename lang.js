/* Language stickiness: remembers the visitor's choice between pages.
   Reads localStorage (cookie fallback), and if the stored language differs
   from the page's own language, sends them to the twin page before render.
   The twin URL comes from the hreflang alternate link each page already has. */
(function () {
  var KEY = 'sakan_lang';
  function ua() { return navigator.userAgent || ''; }
  function isBot() {
    if (navigator.webdriver) return true;
    return /bot|crawl|spider|slurp|bingpreview|facebookexternalhit|embedly|headlesschrome|lighthouse|pingdom|uptime/i.test(ua());
  }
  function readCookie() {
    var m = document.cookie.match(/(?:^|;\s*)sakan_lang=(ar|en)\b/);
    return m ? m[1] : '';
  }
  function readStore() {
    try { var v = localStorage.getItem(KEY); if (v === 'ar' || v === 'en') return v; } catch (e) {}
    return readCookie();
  }
  function writeStore(v) {
    try { localStorage.setItem(KEY, v); } catch (e) {}
    document.cookie = KEY + '=' + v + ';path=/;max-age=31536000;samesite=lax';
  }
  function twin(lang) {
    var l = document.querySelector('link[rel="alternate"][hreflang="' + lang + '"]');
    return l ? l.getAttribute('href') : '';
  }
  function norm(u) {
    try { var a = document.createElement('a'); a.href = u; return a.href.replace(/\/$/, ''); } catch (e) { return u; }
  }
  window.SakanLang = { set: writeStore, get: readStore };

  if (isBot()) return;

  var here = (document.documentElement.lang || 'ar').slice(0, 2);
  var want = readStore();
  if (want && want !== here) {
    var t = twin(want);
    if (t && norm(t) !== norm(location.href)) {
      var guard = 'sakan_lang_guard';
      var last = 0;
      try { last = parseInt(sessionStorage.getItem(guard) || '0', 10); } catch (e) {}
      if (Date.now() - last > 4000) {
        try { sessionStorage.setItem(guard, String(Date.now())); } catch (e) {}
        location.replace(t);
        return;
      }
    }
  }


  // Keep the visible language switch pointing at this page's twin. Some pages
  // ship a hardcoded href that goes to the wrong page; prefer the declared
  // hreflang twin, then the same city's index, then the other language's home.
  function fixSwitch() {
    var a = document.querySelector('a.lang');
    if (!a) return;
    var l = a.getAttribute('hreflang');
    if (l !== 'ar' && l !== 'en') return;
    var t = twin(l);
    if (!t) {
      var p = location.pathname.replace(/\/index\.html$/, '/');
      var seg = p.split('/').filter(Boolean);
      var city = /^(yanbu|rabigh|hail)$/.test(seg[0] || '') ? seg[0] : '';
      if (l === 'en') t = city ? '/en/' + city + '/' : '/en/';
      else t = city ? '/' + city + '/' : '/';
    }
    a.setAttribute('href', t);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fixSwitch);
  else fixSwitch();

  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a.lang') : null;
    if (!a) return;
    var l = a.getAttribute('hreflang');
    if (l === 'ar' || l === 'en') writeStore(l);
  }, true);
})();

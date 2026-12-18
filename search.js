/* Site search: client-side. The index (search-index.js) holds each page's
   title, headings and body text. A page is only returned if its own text
   contains what was typed; title matches rank above heading and body matches. */
(function () {
  function nz(s) {
    return (s || '').toString().toLowerCase()
      .replace(/[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]/g, '')
      .replace(/\u0640/g, '')
      .replace(/[\u0623\u0625\u0622\u0671]/g, '\u0627')
      .replace(/[\u0649\u0626]/g, '\u064A')
      .replace(/\u0629/g, '\u0647')
      .replace(/[\u0624]/g, '\u0648')
      .replace(/[\u200B-\u200F\u061C\uFEFF]/g, '')
      .replace(/[^\p{L}\p{N}]+/gu, ' ')
      .trim();
  }
  function esc(s) {
    return (s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }
  /* Normalise while remembering where each normalised character came from,
     so a match can be highlighted in the original text. */
  function normMap(s) {
    var out = '', map = [];
    for (var i = 0; i < s.length; i++) {
      var n = nz(s.charAt(i));
      for (var k = 0; k < n.length; k++) { out += n.charAt(k); map.push(i); }
    }
    return { n: out, map: map };
  }
  function hi(raw, toks) {
    if (!raw) return '';
    var m = normMap(raw), ranges = [];
    toks.forEach(function (tk) {
      if (!tk) return;
      var i = 0;
      while ((i = m.n.indexOf(tk, i)) !== -1) {
        ranges.push([m.map[i], m.map[i + tk.length - 1] + 1]);
        i += tk.length;
      }
    });
    if (!ranges.length) return esc(raw);
    ranges.sort(function (a, b) { return a[0] - b[0]; });
    var merged = [ranges[0]];
    for (var j = 1; j < ranges.length; j++) {
      var last = merged[merged.length - 1];
      if (ranges[j][0] <= last[1]) last[1] = Math.max(last[1], ranges[j][1]);
      else merged.push(ranges[j]);
    }
    var out = '', pos = 0;
    merged.forEach(function (r) {
      out += esc(raw.slice(pos, r[0])) + '<mark>' + esc(raw.slice(r[0], r[1])) + '</mark>';
      pos = r[1];
    });
    return out + esc(raw.slice(pos));
  }

  var IDX = (window.SAKAN_SEARCH || []).map(function (e) {
    return { u: e.u, t: e.t, d: e.d, tn: nz(e.t), hn: nz(e.h), bn: nz(e.b) };
  });
  var isEn = (document.documentElement.lang || 'ar').slice(0, 2) === 'en';
  var T = isEn
    ? { ph: 'Search this site…', none: 'No page on this site contains', open: 'Search the site', close: 'Close search' }
    : { ph: 'ابحث في الموقع…', none: 'لا توجد صفحة تحتوي على', open: 'ابحث في الموقع', close: 'إغلاق البحث' };

  var scrim, box, input, res, btns = [], built = false;

  function score(e, q, toks) {
    var s = 0, found = 0;
    var inT = e.tn.indexOf(q) !== -1, inH = e.hn.indexOf(q) !== -1, inB = e.bn.indexOf(q) !== -1;
    if (inT) s += 1000;
    else if (inH) s += 320;
    else if (inB) s += 130;
    toks.forEach(function (tk) {
      if (!tk) return;
      if (e.tn.indexOf(tk) !== -1) { s += 70; found++; }
      else if (e.hn.indexOf(tk) !== -1) { s += 34; found++; }
      else if (e.bn.indexOf(tk) !== -1) { s += 12; found++; }
    });
    if (found === 0) return 0;
    if (found < toks.length) s = Math.round(s * 0.45);
    if (e.bn.length) s += Math.min(20, Math.round(e.bn.length / 900));
    return s;
  }

  function render() {
    var raw = input.value.trim();
    var q = nz(raw);
    var toks = q ? q.split(' ').filter(Boolean) : [];
    res.innerHTML = '';
    if (!toks.length) return;
    var scored = [];
    for (var i = 0; i < IDX.length; i++) {
      var s = score(IDX[i], q, toks);
      if (s > 0) scored.push({ e: IDX[i], s: s });
    }
    if (!scored.length) {
      var p = document.createElement('div');
      p.className = 'sr-empty';
      p.textContent = T.none + ' «' + raw + '»';
      res.appendChild(p);
      return;
    }
    scored.sort(function (a, b) { return b.s - a.s; });
    scored.slice(0, 10).forEach(function (r) {
      var e = r.e, a = document.createElement('a');
      a.href = e.u;
      a.setAttribute('role', 'option');
      a.innerHTML = '<b>' + hi(e.t, toks) + '</b><span>' + hi(e.d, toks) + '</span>';
      res.appendChild(a);
    });
  }

  function build() {
    scrim = document.createElement('div');
    scrim.className = 'sr-scrim';
    scrim.addEventListener('click', close);

    box = document.createElement('div');
    box.className = 'sr-box';
    box.id = 'sr-dialog';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-modal', 'true');
    box.setAttribute('aria-label', T.open);
    box.innerHTML = '<div class="sr-in"><input type="search" autocomplete="off" enterkeyhint="search" ' +
      'aria-label="' + T.open + '" placeholder="' + T.ph + '">' +
      '<button class="sr-close" type="button" aria-label="' + T.close + '">&times;</button></div>' +
      '<div class="sr-res" role="listbox" aria-live="polite"></div>';
    input = box.querySelector('input');
    res = box.querySelector('.sr-res');
    box.querySelector('.sr-close').addEventListener('click', close);
    input.addEventListener('input', render);
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {
        var a = res.querySelector('a');
        if (a) { e.preventDefault(); location.href = a.getAttribute('href'); }
      } else if (e.key === 'ArrowDown') {
        var a2 = res.querySelector('a');
        if (a2) { e.preventDefault(); a2.focus(); }
      }
    });
    document.body.appendChild(scrim);
    document.body.appendChild(box);
    built = true;
  }

  function open() {
    if (!built) build();
    scrim.classList.add('on');
    box.classList.add('on');
    document.body.classList.add('sr-lock');
    btns.forEach(function (b) { b.setAttribute('aria-expanded', 'true'); });
    input.value = '';
    render();
    setTimeout(function () { input.focus(); }, 30);
  }

  function close() {
    if (!built) return;
    scrim.classList.remove('on');
    box.classList.remove('on');
    document.body.classList.remove('sr-lock');
    btns.forEach(function (b) { b.setAttribute('aria-expanded', 'false'); });
    if (btns[0]) btns[0].focus();
  }

  function ready() {
    btns = [].slice.call(document.querySelectorAll('.srch-btn'));
    btns.forEach(function (b) {
      b.setAttribute('aria-controls', 'sr-dialog');
      b.setAttribute('aria-expanded', 'false');
      b.addEventListener('click', function (e) { e.preventDefault(); open(); });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && built && box.classList.contains('on')) { e.stopPropagation(); close(); }
    }, true);
    if (location.hash === '#search') open();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready);
  else ready();
})();

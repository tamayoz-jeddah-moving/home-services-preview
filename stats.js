/* Numbers strip on the home page: each figure counts up from zero the
   first time the strip comes into view, then stops.
   The final value is already in the HTML, so the strip reads correctly
   with scripts off, for anyone who never scrolls to it, and for visitors
   who asked their system for reduced motion (they get no animation). */
(function () {
  var strip = document.querySelector('.home-stats');
  if (!strip || !window.IntersectionObserver || !window.requestAnimationFrame) return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) return;
  var nums = [].slice.call(strip.querySelectorAll('.num[data-to]'));
  if (!nums.length) return;

  var AR = '\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669';
  function digits(n, ar) {
    var s = String(Math.round(n));
    if (!ar) return s;
    return s.replace(/[0-9]/g, function (d) { return AR.charAt(+d); });
  }
  function render(el, n) {
    el.textContent = (el.getAttribute('data-prefix') || '') +
      digits(n, el.getAttribute('data-digits') === 'ar') +
      (el.getAttribute('data-suffix') || '');
  }

  var done = false;
  function run() {
    if (done) return;
    done = true;
    var start = null, DUR = 900;
    function step(ts) {
      if (start === null) start = ts;
      var p = Math.min(1, (ts - start) / DUR);
      var eased = 1 - Math.pow(1 - p, 3);
      for (var i = 0; i < nums.length; i++) {
        render(nums[i], parseFloat(nums[i].getAttribute('data-to')) * eased);
      }
      if (p < 1) requestAnimationFrame(step);
      else for (var j = 0; j < nums.length; j++) {
        render(nums[j], parseFloat(nums[j].getAttribute('data-to')));
      }
    }
    requestAnimationFrame(step);
  }

  var io = new IntersectionObserver(function (entries) {
    for (var i = 0; i < entries.length; i++) {
      if (entries[i].isIntersecting) { run(); io.disconnect(); return; }
    }
  }, { threshold: 0.35 });
  io.observe(strip);
})();

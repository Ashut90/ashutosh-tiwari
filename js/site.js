/* Shared preferences and navigation; static links work without JS. */
(function () {
  'use strict';
  document.documentElement.classList.add('js');
  var menu = document.getElementById('menu-toggle');
  menu.addEventListener('click', function () { var open = menu.getAttribute('aria-expanded') !== 'true'; menu.setAttribute('aria-expanded', String(open)); document.getElementById('primary-nav').classList.toggle('open', open); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') { menu.click(); menu.focus(); } });
  var preview = document.getElementById('load-cv');
  if (preview) preview.addEventListener('click', function () { var frame = document.createElement('iframe'); frame.title = preview.dataset.title; frame.src = 'https://drive.google.com/file/d/1OAQTz8U2K9yv7TomwkzeROwLyrXAwVQ4/preview'; frame.referrerPolicy = 'no-referrer'; document.getElementById('cv-frame').replaceChildren(frame); });
  var lang = document.documentElement.lang;
  var page = document.body.dataset.page;
  var root = new URL(document.body.dataset.root || './', location.href);
  var languages = ['en', 'zh-Hant', 'zh-Hans', 'ja', 'ko', 'de', 'fr', 'es', 'hi'];
  var selector = document.getElementById('language');
  function localeURL(code) { return new URL((code === 'en' ? '' : 'locales/' + code + '/') + page + '.html' + location.hash, root); }
  selector.addEventListener('change', function () {
    if (!languages.includes(selector.value)) return;
    try { localStorage.setItem('portfolio.language', selector.value); } catch (_) {}
    location.assign(localeURL(selector.value));
  });
  // Respect explicit locale URLs; use the remembered locale on a new root landing visit.
  if (page === 'index' && lang === 'en' && !document.referrer) {
    try {
      var saved = localStorage.getItem('portfolio.language');
      if (!saved) { var preferred = (navigator.language || 'en').toLowerCase(); saved = preferred.startsWith('zh') ? (/tw|hk|hant/.test(preferred) ? 'zh-Hant' : 'zh-Hans') : preferred.split('-')[0]; }
      if (languages.includes(saved) && saved !== lang) location.replace(localeURL(saved));
    } catch (_) {}
  }
  initMatrix(.3);
  var motion = document.getElementById('motion-toggle');
  var paused = false;
  try { paused = localStorage.getItem('portfolio.motion') === 'paused'; } catch (_) {}
  function updateMotion() {
    motion.setAttribute('aria-pressed', String(paused));
    motion.textContent = paused ? motion.dataset.off : motion.dataset.on;
    document.dispatchEvent(new CustomEvent('portfolio:motion', {detail:paused}));
  }
  motion.addEventListener('click', function () {
    paused = !paused;
    try { localStorage.setItem('portfolio.motion', paused ? 'paused' : 'playing'); } catch (_) {}
    updateMotion();
  });
  updateMotion();
  var print = document.getElementById('print-resume');
  if (print) print.addEventListener('click', function () { window.print(); });
}());

/* Home PCB paths: listeners bind once; rebuilds only update geometry. */
(function () {
  'use strict';
  document.addEventListener('DOMContentLoaded', function () {
    var svg = document.getElementById('connectors');
    var origin = document.getElementById('monitor-anchor');
    var cards = Array.from(document.querySelectorAll('.term-card'));
    if (!svg || !origin) return;
    var paths = cards.map(function (card) {
      var path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      path.setAttribute('class', 'circuit-path'); svg.appendChild(path);
      function active() { path.classList.add('active'); }
      function idle() { path.classList.remove('active'); }
      card.addEventListener('pointerenter', active); card.addEventListener('pointerleave', idle);
      card.addEventListener('pointerdown', active); card.addEventListener('pointerup', idle);
      card.addEventListener('focus', active); card.addEventListener('blur', idle);
      return path;
    });
    var pending = 0;
    function draw() {
      pending = 0;
      var o = origin.getBoundingClientRect();
      cards.forEach(function (card, i) {
        var r = card.getBoundingClientRect(), x = o.left + o.width / 2, y = o.bottom;
        var dx = r.left + r.width / 2, dy = r.top, mid = y + (dy - y) * .5;
        paths[i].setAttribute('d', 'M'+x+','+y+' V'+mid+' H'+dx+' V'+dy);
      });
    }
    function schedule() { if (!pending) pending = requestAnimationFrame(draw); }
    window.addEventListener('resize', schedule);
    window.addEventListener('scroll', schedule, {passive:true});
    window.addEventListener('pagehide', function () { cancelAnimationFrame(pending); pending = 0; });
    window.addEventListener('pageshow', schedule);
    if (document.fonts) document.fonts.ready.then(schedule);
    draw();
  });
}());

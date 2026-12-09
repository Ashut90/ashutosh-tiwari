/* Shared rain renderer: one bounded loop, pointer pulses and explicit lifecycle. */
(function () {
  'use strict';
  var dispose;
  window.initMatrix = function (opacity) {
    if (dispose) dispose();
    var canvas = document.getElementById('matrix-canvas');
    if (!canvas) return;
    var ctx = canvas.getContext('2d');
    if (!ctx) return;
    var chars = 'アイウエオカキクケコ0123456789ABCDEF';
    var motion = matchMedia('(prefers-reduced-motion: reduce)');
    var drops = [], pulses = [], frame = 0, last = 0, paused = false;
    var width, height, spacing, pointer = {x:-1000,y:-1000}, speeds = [], brightness = [];
    function resize() {
      width = innerWidth; height = innerHeight;
      var ratio = Math.min(devicePixelRatio || 1, 2);
      canvas.width = width * ratio; canvas.height = height * ratio;
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
      spacing = width < 600 ? 24 : 20;
      drops = Array.from({length: Math.ceil(width / spacing)}, function (_, i) { speeds[i] = 50 + Math.random() * 110; brightness[i] = .15 + Math.random() * .4; return Math.random() * height * 1.3 - height * .3; });
    }
    function enabled() { return !document.hidden && !motion.matches && !paused; }
    function draw(ts) {
      frame = 0;
      if (!enabled()) return;
      frame = requestAnimationFrame(draw);
      if (ts - last < 40) return;
      var delta = Math.min(ts - last, 100) / 1000;
      last = ts;
      ctx.globalAlpha = 1;
      ctx.fillStyle = 'rgba(2,8,3,.13)'; ctx.fillRect(0, 0, width, height);
      ctx.font = '14px monospace';

      drops.forEach(function (y, i) {
        var near = Math.hypot(i * spacing - pointer.x, y - pointer.y) < 95;
        ctx.fillStyle = near ? '#b6ffc5' : 'rgba(0,255,65,' + brightness[i] + ')';
        ctx.fillText(chars[Math.floor(Math.random() * chars.length)], i * spacing, y);
        drops[i] += speeds[i] * delta;
        if (y > height && Math.random() > .975) drops[i] = -20;
      });
      pulses = pulses.filter(function (p) { return ts - p.start < 850; });
      pulses.forEach(function (p) {
        var size = (ts - p.start) / 4;
        ctx.strokeStyle = 'rgba(0,255,65,' + (1 - (ts - p.start) / 850) + ')';
        ctx.lineWidth = 1.5; ctx.beginPath();
        ctx.moveTo(p.x - size, p.y); ctx.lineTo(p.x - size / 2, p.y);
        ctx.lineTo(p.x, p.y - size / 2); ctx.lineTo(p.x + size, p.y - size / 2); ctx.stroke();
      });
    }
    function sync() {
      cancelAnimationFrame(frame); frame = 0; last = 0;
      document.documentElement.classList.toggle('motion-paused', paused || motion.matches || document.hidden);
      if (enabled()) frame = requestAnimationFrame(draw);
      else ctx.clearRect(0, 0, width, height);
    }
    function pulse(e) {
      pointer.x = e.clientX; pointer.y = e.clientY;
      if (enabled() && (e.type === 'pointerdown' || Math.random() > .92)) {
        pulses.push({x:e.clientX, y:e.clientY, start:performance.now()});
        if (pulses.length > 12) pulses.shift();
      }
    }
    function toggle(e) { paused = e.detail; sync(); }
    resize(); sync();
    window.addEventListener('resize', resize);
    document.addEventListener('visibilitychange', sync);
    document.addEventListener('portfolio:motion', toggle);
    document.addEventListener('pointerdown', pulse, {passive:true});
    document.addEventListener('pointermove', pulse, {passive:true});
    motion.addEventListener('change', sync);
    window.addEventListener('pagehide', stop);
    window.addEventListener('pageshow', sync);
    function stop() { cancelAnimationFrame(frame); frame = 0; }
    dispose = function () {
      stop(); window.removeEventListener('resize', resize);
      document.removeEventListener('visibilitychange', sync);
      document.removeEventListener('portfolio:motion', toggle);
      document.removeEventListener('pointerdown', pulse);
      document.removeEventListener('pointermove', pulse);
      motion.removeEventListener('change', sync);
      window.removeEventListener('pagehide', stop); window.removeEventListener('pageshow', sync);
    };
  };
  // Native links preserve modifier keys, downloads and back/forward behavior.
}());

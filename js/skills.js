/* Native details expose skill content to keyboard, touch and no-script visitors. */
(function () {
  'use strict';
  var nodes = Array.from(document.querySelectorAll('.skill-node'));
  var search = document.getElementById('skill-search');
  var category = document.getElementById('skill-category');
  var svg = document.getElementById('pcb-traces');
  var selected = null, frame = 0;
  function draw() {
    frame = 0; svg.replaceChildren();
    nodes.forEach(function (n) { n.classList.remove('highlighted'); });
    if (!selected || selected.hidden) return;
    selected.classList.add('highlighted');
    var start = selected.querySelector('summary').getBoundingClientRect();
    selected.dataset.related.split(' ').forEach(function (id) {
      var target = document.getElementById(id);
      if (!target || target.hidden) return;
      target.classList.add('highlighted');
      var end = target.querySelector('summary').getBoundingClientRect();
      var x = start.left + start.width / 2, y = start.top + start.height / 2;
      var dx = end.left + end.width / 2, dy = end.top + end.height / 2;
      var path = document.createElementNS('http://www.w3.org/2000/svg','path');
      path.setAttribute('d','M'+x+','+y+' H'+((x+dx)/2)+' V'+dy+' H'+dx);
      svg.appendChild(path);
    });
  }
  function schedule() { if (!frame) frame = requestAnimationFrame(draw); }
  function filter() {
    var query = search.value.trim().toLocaleLowerCase();
    nodes.forEach(function (node) { node.hidden = !(node.textContent.toLocaleLowerCase().includes(query) && (category.value === 'all' || node.dataset.category === category.value)); });
    var count = nodes.filter(function (n) { return !n.hidden; }).length;
    document.getElementById('skill-count').textContent = count + ' / ' + nodes.length;
    document.getElementById('skill-empty').hidden = count !== 0;
    schedule();
  }
  function followHash() {
    var node = nodes.find(function (n) { return '#'+n.id === location.hash; });
    if (!node) return;
    search.value = ''; category.value = 'all'; filter();
    node.open = true; selected = node; schedule();
    requestAnimationFrame(function () { node.scrollIntoView(); });
  }
  nodes.forEach(function (node) {
    var summary = node.querySelector('summary');
    function select() { selected = node; schedule(); }
    summary.addEventListener('pointerenter', select); summary.addEventListener('focus', select);
    node.addEventListener('toggle', function () { if (node.open) selected = node; schedule(); });
  });
  search.addEventListener('input', filter); category.addEventListener('change', filter);
  window.addEventListener('resize', schedule); window.addEventListener('scroll', schedule,{passive:true});
  window.addEventListener('hashchange', followHash);
  window.addEventListener('pagehide', function () { cancelAnimationFrame(frame); frame=0; });
  if (document.fonts) document.fonts.ready.then(schedule);
  filter(); followHash();
}());

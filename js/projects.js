/* Public GitHub metadata is optional, anonymous and requested explicitly. */
(function () {
  'use strict';
  var filter = document.getElementById('project-category');
  if (filter) filter.addEventListener('change', function () { document.querySelectorAll('.case-study').forEach(function (card) { card.hidden = filter.value !== 'all' && card.dataset.category !== filter.value; }); });
  window.addEventListener('hashchange', function () { if (filter) { filter.value = 'all'; filter.dispatchEvent(new Event('change')); } });
  document.querySelectorAll('.repo-load').forEach(function (button) {
    button.addEventListener('click', async function () {
      var output = button.parentElement.querySelector('.repo-result');
      button.disabled = true; output.textContent = button.dataset.loading;
      var controller = new AbortController();
      var timeout = setTimeout(function () { controller.abort(); },8000);
      try {
        var allowed = ['eaedk','pdf-tutor','youtube-dubber','mongodb_connectorpkg'];
        if (!allowed.includes(button.dataset.repo)) throw new Error('Unknown repository');
        var response = await fetch('https://api.github.com/repos/Ashut90/'+button.dataset.repo, {signal:controller.signal, credentials:'omit', headers:{Accept:'application/vnd.github+json'}});
        if (!response.ok) throw new Error('Metadata unavailable');
        var data = await response.json();
        var date = new Date(data.pushed_at);
        if (!Number.isFinite(date.getTime())) throw new Error('Invalid date');
        output.textContent = button.dataset.updated + ': ' + date.toLocaleDateString(document.documentElement.lang);
      } catch (_) { output.textContent = button.dataset.error; }
      finally { clearTimeout(timeout); button.disabled = false; }
    });
  });
}());

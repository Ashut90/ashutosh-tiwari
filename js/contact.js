/* Email composition is not message delivery; keep the draft and native fallback link. */
(function () {
  'use strict';
  var form = document.getElementById('contact-form');
  if (!form) return;
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var message = document.getElementById('message').value.trim();
    if (!message) return;
    location.href = 'mailto:ash945512@gmail.com?subject=Portfolio%20Inquiry&body=' + encodeURIComponent(message);
  });
}());

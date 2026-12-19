'use strict';
(() => {
 function update(image) {
  if (!image.matches('[data-widget-cover]')) return;
  const loaded = image.complete && image.naturalWidth > 0;
  image.hidden = !loaded;
  const title = image.parentElement.querySelector('.widget-series-title');
  if (title) title.hidden = loaded && !image.closest('.widget-artist');
 }
 document.addEventListener('load', event => {
  if (event.target instanceof HTMLImageElement) update(event.target);
 }, true);
 document.addEventListener('error', event => {
  if (event.target instanceof HTMLImageElement) update(event.target);
 }, true);
 function refresh() {
  document.querySelectorAll('[data-widget-cover]').forEach(update);
 }
 document.addEventListener('portello:navigated', refresh);
 refresh();
})();

// Filtre des publications (recherche texte, année, membre)
(function () {
  var q = document.getElementById('q');
  if (!q) return;
  var fy = document.getElementById('fy'), fm = document.getElementById('fm'), cnt = document.getElementById('cnt');
  var lbl = (document.getElementById('cntlbl') || {}).textContent || '';
  var items = Array.prototype.slice.call(document.querySelectorAll('#publist .pub'));
  var heads = Array.prototype.slice.call(document.querySelectorAll('#publist h3.yr'));
  var strip = function (s) { return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); };
  items.forEach(function (li) { li._t = strip(li.textContent); });
  function run() {
    var t = strip(q.value.trim()), y = fy.value, m = fm.value, n = 0;
    items.forEach(function (li) {
      var ok = (!t || li._t.indexOf(t) >= 0) && (!y || li.dataset.y === y) &&
               (!m || (' ' + li.dataset.m + ' ').indexOf(' ' + m + ' ') >= 0);
      li.hidden = !ok; if (ok) n++;
    });
    heads.forEach(function (h) {
      var ol = h.nextElementSibling, any = ol && ol.querySelector('.pub:not([hidden])');
      h.hidden = ol.hidden = !any;
    });
    cnt.textContent = n + ' ' + lbl;
  }
  [q, fy, fm].forEach(function (el) { el.addEventListener('input', run); });
  var p = new URLSearchParams(location.search);
  if (p.get('m')) fm.value = p.get('m');
  run();
})();

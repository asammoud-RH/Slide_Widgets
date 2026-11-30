/* Slide widgets, part 1 of 2 (runs first, in <head>, right after the widget list).
   With ?widget=<name> it opens the widget's mode and lesson through the app's own link
   parameters, and it makes sure a widget never saves anything or rewrites its address. */
(function () {
  'use strict';
  var R = window.VZ_WIDGETS || { widgets: [] }, q;
  try { q = new URLSearchParams(location.search); } catch (e) { return; }
  var w = q.get('widget');
  if (!w) return;
  var V = window.VZ_MODE = { name: w, list: w === 'list', data: q.get('format') === 'data', spec: null, query: q };
  for (var i = 0; i < R.widgets.length; i++) if (R.widgets[i].name === w) V.spec = R.widgets[i];
  V.valid = function (p, raw) {   // is this starting value one the widget (and the app) accepts?
    if (raw === null || raw === undefined) return false;
    raw = String(raw);
    if (raw === '') return p['default'] === '' || !!p.blank;
    if (p.options) return p.options.some(function (o) { return String(o.value) === raw; });
    if (p.pattern) return new RegExp('^(?:' + p.pattern + ')$').test(raw);
    var v = Number(raw);
    if (!isFinite(v) || (p.min !== undefined && v < p.min) || (p.max !== undefined && v > p.max)) return false;
    return p.integer === false || Math.round(v) === v;
  };
  try {   // a widget reads and writes no saved progress: the full app keeps the student's own
    var S = Storage.prototype, nop = function () {};
    S.getItem = function () { return null; }; S.setItem = nop; S.removeItem = nop; S.clear = nop;
  } catch (e) { /* storage already blocked */ }
  try {
    var q2 = new URLSearchParams(location.search);
    if (V.spec) (V.spec.params || []).forEach(function (p) {   // a bad value the app reads itself is dropped, so the app uses its default
      if (!p.input && !p.click && q2.get(p.key) !== null && !V.valid(p, q2.get(p.key))) { q2['delete'](p.key); q['delete'](p.key); }
    });
    if (V.spec) { q2.set('mode', V.spec.mode); if (V.spec.lesson) q2.set('lesson', String(V.spec.lesson)); else q2['delete']('lesson'); }
    else q2.set('mode', 'home');
    history.replaceState(null, '', location.pathname + '?' + q2.toString());
  } catch (e) { /* history blocked */ }
  try { history.replaceState = function () {}; history.pushState = function () {}; } catch (e) { /* ignore */ }
  document.documentElement.className += ' vz-w vz-w-loading';
  var st = document.createElement('style');
  st.textContent = 'html.vz-w-loading body{visibility:hidden}';
  (document.head || document.documentElement).appendChild(st);
})();

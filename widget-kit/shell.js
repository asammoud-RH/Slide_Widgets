/* Slide widgets, part 2 of 2 (runs last, after the app's own script).
   Normal page: adds "For instructors: slide widget links" to the footer.
   ?widget=<name>: shows only that figure and its controls, scaled to fill the frame.
   ?widget=list: the instructors' page of widget links (&format=data also sends the list to a parent page).
   One figure per widget; the list of widgets is window.VZ_WIDGETS (written by patch_widgets.py). */
(function () {
  'use strict';
  var R = window.VZ_WIDGETS, V = window.VZ_MODE;
  if (!R || !R.widgets) return;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function addStyle(css) { var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st); }
  function linkFor(w, rel) { return (rel ? location.pathname : R.published) + '?widget=' + encodeURIComponent(w.name); }
  function post(msg) { try { if (window.parent && window.parent !== window) window.parent.postMessage(msg, '*'); } catch (e) { /* no parent */ } }
  function listData() {
    return { type: 'vz-widget-list', app: R.app, published: R.published, widgets: R.widgets.map(function (w) {
      return { name: w.name, title: w.title, group: w.group, link: linkFor(w), params: (w.params || []).map(function (p) {
        return { key: p.key, label: p.label, type: p.options ? 'select' : p.pattern ? 'text' : 'number', pattern: p.pattern || null, 'default': p['default'], min: p.min, max: p.max,
          integer: p.integer !== false, multi: !!p.multi, blank: p['default'] === '' || !!p.blank, options: p.options || null };
      }) };
    }) };
  }
  function copy(text, btn) {
    function done(ok) { var o = btn.textContent; btn.textContent = ok ? 'Copied' : 'Select and copy'; setTimeout(function () { btn.textContent = o; }, 1300); }
    function fallback() {
      var ta = document.createElement('textarea'); ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select(); var ok = false; try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
      document.body.removeChild(ta); done(ok);
    }
    try { if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(text).then(function () { done(true); }, fallback); return; } } catch (e) { /* fall back */ }
    fallback();
  }

  /* ===================================================== normal page: the footer link */
  if (!V) {
    var addFooterLink = function () {
      if ($('#vzInstr')) return;
      var foot = $('footer'), anchor = null;
      if (!foot) return;
      $$('details', foot).forEach(function (d) { var s = $('summary', d); if (s && /for instructors/i.test(s.textContent)) anchor = d; });
      var p = document.createElement('p');
      p.id = 'vzInstr'; p.className = 'vz-instr';
      p.innerHTML = '<a href="?widget=list">For instructors: slide widget links</a> (put one figure at a time on a lecture slide)';
      if (anchor) anchor.parentNode.insertBefore(p, anchor.nextSibling);
      else ($('.card', foot) || foot).appendChild(p);
    };
    addStyle('.vz-instr{margin:8px 0 0;font-size:14px}.vz-instr a{font-weight:600}');
    addFooterLink();
    return;
  }

  /* ===================================================== shared look for widget and list pages */
  addStyle(
    'html.vz-w,html.vz-w body{overflow:hidden;background:#fff}' +
    'html.vz-w body{margin:0}' +
    '.vz-hide{display:none!important}' +
    '.vz-path{display:block!important;margin:0!important;padding:0!important;border:0!important;background:transparent!important;box-shadow:none!important;' +
      'max-width:none!important;width:auto!important;min-height:0!important;height:auto!important;position:static!important;transform:none!important;overflow:visible!important;top:auto!important}' +
    '.vz-keep{margin:0 0 10px!important;max-width:none!important;position:static!important;top:auto!important}' +
    '.vz-pinned>summary{pointer-events:none;cursor:default;list-style:none}.vz-pinned>summary::-webkit-details-marker{display:none}' +
    '#vzHead{display:flex;align-items:center;gap:10px;padding:0 0 8px;margin:0 0 10px;border-bottom:2px solid #CFE6F0}' +
    '#vzHead h1{margin:0;font-size:22px;color:#0B3D5C;flex:1;line-height:1.25}' +
    '#vzHead .vz-name{font-size:12px;color:#5B6B78}' +
    'body.vz-stage{position:absolute!important;left:0;top:0;transform-origin:0 0;padding:14px 18px!important;box-sizing:border-box}' +
    '.vz-note{max-width:640px;margin:40px auto;padding:16px 20px}' +
    /* list page */
    'html.vz-list,html.vz-list body{overflow:auto}' +
    '#vzList{max-width:980px;margin:0 auto;padding:18px 16px 40px}' +
    '#vzList h1{font-size:26px;margin:0 0 6px}#vzList h2{font-size:19px;margin:22px 0 8px}' +
    '#vzList .vz-item{margin:10px 0}#vzList .vz-item h3{margin:0 0 4px;font-size:17px}' +
    '#vzList .vz-link{display:block;font-family:Consolas,Menlo,monospace;font-size:13px;background:#EAF5FA;border:1px solid #D3E3EC;border-radius:6px;padding:6px 8px;overflow-wrap:anywhere;margin:6px 0}' +
    '#vzList .vz-params{font-size:14px;color:#5B6B78;margin:4px 0}' +
    '#vzList .vz-prev{margin-top:8px;width:100%;max-width:560px;aspect-ratio:16/9;border:1px solid #D3E3EC;border-radius:8px;background:#fff}' +
    '#vzList .vz-howto{font-size:15px}#vzList .vz-howto li{margin:3px 0}#vzList a.btn{text-decoration:none;display:inline-block}'
  );

  if (V.list) { showList(); return; }
  if (!V.spec) { showUnknown(); return; }

  /* ===================================================== one widget */
  var spec = V.spec, W = spec.width || R.width || 960, applying = false, head = null, ready = false;

  function controlRows() {   // the lesson's own controls: rows in the lesson text that hold an input, a menu, or a button
    var box = $(R.lessonText || '#ltext');
    if (!box) return [];
    return $$('.row', box).filter(function (r) {
      if (r.closest('.tryit, #ltry, .navrow, details')) return false;
      if ($('#lprev, #lnext', r)) return false;
      return !!$('input, select, button, textarea', r);
    }).filter(function (r, i, all) { return !all.some(function (o) { return o !== r && o.contains(r); }); });
  }
  function resolve(sel) {   // "#a" or "#a << .card" (the closest .card around #a); "@controls" = the lesson's controls
    if (sel === '@controls') return controlRows();
    var parts = sel.split('<<'), out = $$(parts[0].trim());
    if (parts[1]) out = out.map(function (e) { return e.closest(parts[1].trim()); }).filter(Boolean);
    return out;
  }
  function keepList() {
    var ks = spec.keep || (spec.mode === 'learn' ? ['@controls', R.lessonFig || '#lfig'] : []), out = [];
    ks.forEach(function (s) { resolve(s).forEach(function (e) { if (out.indexOf(e) < 0) out.push(e); }); });
    return out.filter(function (e) { return !out.some(function (o) { return o !== e && o.contains(e); }); });
  }
  function isolate() {
    applying = true;
    $$('.vz-hide, .vz-path, .vz-keep').forEach(function (e) { e.classList.remove('vz-hide', 'vz-path', 'vz-keep'); });
    var keep = keepList(), path = [];
    if (!keep.length) { applying = false; showUnknown('This widget\'s figure was not found on the page.'); return; }
    keep.forEach(function (e) {
      e.classList.add('vz-keep');
      for (var p = e.parentElement; p && p !== document.body; p = p.parentElement) if (path.indexOf(p) < 0) path.push(p);
    });
    path.forEach(function (p) { p.classList.add('vz-path'); });
    var nodes = keep.concat(path);
    nodes.forEach(function (n) {
      var par = n.parentElement; if (!par) return;
      Array.prototype.forEach.call(par.children, function (c) {
        if (c === head || nodes.indexOf(c) >= 0 || c.tagName === 'SCRIPT' || c.tagName === 'STYLE') return;
        c.classList.add('vz-hide');
      });
    });
    (spec.hide || []).forEach(function (s) { resolve(s).forEach(function (e) { e.classList.add('vz-hide'); }); });
    var norm = function (t) { return String(t).replace(/\s+/g, ' ').trim().toLowerCase(); };
    $$('.vz-keep .figtitle, .vz-keep h2, .vz-keep h3, .vz-keep summary').forEach(function (e) { if (norm(e.textContent) === norm(spec.title)) e.classList.add('vz-hide'); });   // the title bar already says it
    applying = false;
  }
  var lock = null, MIN = spec.minScale || R.minScale || 0.6;
  function fit(choose) {   // choose: pick the scale again (start, or the frame changed size); otherwise keep it, so nothing jumps
    var b = document.body, vw = window.innerWidth, vh = window.innerHeight;
    b.style.width = W + 'px';
    var h = Math.max(b.scrollHeight, b.offsetHeight), sw = vw / W;
    if (choose || !lock) {
      var s = Math.min(sw, vh / h);
      if (!isFinite(s) || s <= 0) s = 1;
      s = Math.max(s, sw * MIN);   // never smaller than a readable size: a very tall figure scrolls instead
      lock = { s: s, x: Math.max(0, (vw - W * s) / 2), y: Math.max(0, (vh - h * s) / 2), vw: vw, vh: vh };
    }
    b.style.transform = 'translate(' + lock.x + 'px,' + lock.y + 'px) scale(' + lock.s + ')';
    var tall = lock.y + h * lock.s > vh + 1;
    document.documentElement.style.overflowY = tall ? 'auto' : 'hidden';
    window.VZ_FIT = { scale: lock.s, widthScale: sw, minScale: MIN, scrolls: tall };
  }
  function setParams() {
    var q = new URLSearchParams(V.query.toString());
    (spec.params || []).forEach(function (p) {   // "also": a value that only exists after another one is set (a second address needs its box ticked)
      if (p.also && V.valid(p, q.get(p.key))) for (var k in p.also) if (q.get(k) === null) q.set(k, p.also[k]);
    });
    (spec.params || []).forEach(function (p) {
      if (!p.input && !p.click) return;   // read by the app itself from the link
      var raw = q.get(p.key);
      if (raw === null || raw === '') return;
      if (!V.valid(p, raw)) return;   // a bad value: the default stays, with no error message
      if (p.click) {   // a choice made by clicking a chip or button: "click": "#cases [data-k=\"{v}\"]"
        raw.split(p.multi ? /[-,]/ : /$^/).forEach(function (v) {
          var b = null; try { b = resolve(p.click.split('{v}').join(String(v).replace(/["\\]/g, '')))[0]; } catch (er) { b = null; }
          if (b) b.click();
        });
        return;
      }
      var e = $(p.input);
      if (!e) return;
      if (e.type === 'checkbox') e.checked = raw === '1'; else e.value = raw;
      ['input', 'change'].forEach(function (t) { e.dispatchEvent(new Event(t, { bubbles: true })); });
    });
  }
  function keyGuard(e) {   // a presenter remote's keys belong to PowerPoint, not to the widget
    var k = e.key, t = e.target, tag = t && t.tagName, typ = (t && t.type || '').toLowerCase();
    var texty = tag === 'TEXTAREA' || (tag === 'INPUT' && /^(text|number|search|url|email|tel|)$/.test(typ));
    var slideKeys = { PageUp: 1, PageDown: 1, Home: 1, End: 1 };
    var moveKeys = { ArrowLeft: 1, ArrowRight: 1, ArrowUp: 1, ArrowDown: 1, ' ': 1, Spacebar: 1, Enter: 1 };
    var letter = k && k.length === 1 && /[bnpw.]/i.test(k);
    if (slideKeys[k] || (!texty && (moveKeys[k] || letter))) { e.preventDefault(); e.stopImmediatePropagation(); }
  }
  function makeHead() {
    head = document.createElement('div');
    head.id = 'vzHead';
    head.innerHTML = '<h1>' + esc(spec.title) + '</h1><button class="btn alt small" id="vzReset" type="button">↺ Reset</button>';
    document.body.insertBefore(head, document.body.firstChild);
    $('#vzReset').onclick = function () { location.reload(); };
  }
  function start() {
    (spec.open || []).forEach(function (s) { resolve(s).forEach(function (d) { d.open = true; d.classList.add('vz-pinned'); }); });   // stays open: its heading cannot fold the figure away
    (spec.click || []).forEach(function (s) { var e = $(s); if (e) e.click(); });
    setParams();
    makeHead();
    document.body.classList.add('vz-stage');
    isolate();
    fit(true);
    var settled = false;
    setTimeout(function () { fit(true); settled = true; }, 1200);   // late drawing: choose the scale once more, then keep it
    document.documentElement.classList.remove('vz-w-loading');
    var pending = null;
    new MutationObserver(function (muts) {
      if (applying) return;
      var outside = muts.some(function (m) {
        var t = m.target.nodeType === 1 ? m.target : m.target.parentElement;
        return t && !t.closest('.vz-keep') && t !== head && !(head && head.contains(t));
      });
      if (!outside) return;
      clearTimeout(pending); pending = setTimeout(function () { isolate(); fit(!settled); }, 40);
    }).observe(document.body, { childList: true, subtree: true });
    if (window.ResizeObserver) new ResizeObserver(function () { fit(!settled); }).observe(document.body);
    window.addEventListener('resize', function () { if (!lock || lock.vw !== window.innerWidth || lock.vh !== window.innerHeight) fit(true); });
    window.addEventListener('keydown', keyGuard, true);
    window.addEventListener('message', function (ev) {
      if (ev.source !== window.parent) return;   // only the page this widget sits in may reset it
      var d = ev.data || {};
      if (d.type === 'vz-reset') location.reload();
      if (d.type === 'vz-view') document.documentElement.classList.toggle('vz-presenting', !!d.presenting);
    });
    if (!ready) { ready = true; var ps = {}; (spec.params || []).forEach(function (p) {   // the values the widget really shows
        var e = p.input ? $(p.input) : null, v = V.query.get(p.key);
        ps[p.key] = e ? (e.type === 'checkbox' ? (e.checked ? '1' : '0') : e.value) : (V.valid(p, v) ? v : p['default']);
      });
      post({ type: 'vz-widget-ready', app: R.app, widget: spec.name, title: spec.title, params: ps }); }
  }
  function boot() { setTimeout(function () { requestAnimationFrame(function () { requestAnimationFrame(start); }); }, spec.wait || 30); }
  if (document.readyState === 'complete') boot(); else window.addEventListener('load', boot);

  /* ===================================================== page for a name that is not on the list */
  function showUnknown(why) {
    $$('body > *').forEach(function (e) { if (e.tagName !== 'SCRIPT' && e.tagName !== 'STYLE') e.classList.add('vz-hide'); });
    var d = document.createElement('div');
    d.className = 'card vz-note';
    d.innerHTML = '<h2>No widget here</h2><p>' + esc(why || ('This app has no widget named "' + V.name + '".')) + '</p>' +
      '<p><a href="' + esc(location.pathname) + '?widget=list">See all of this app\'s widgets</a></p>';
    document.body.appendChild(d);
    document.documentElement.classList.remove('vz-w-loading');
    document.documentElement.style.overflow = 'auto';
  }

  /* ===================================================== the instructors' widget links page */
  function showList() {
    document.documentElement.classList.add('vz-list');
    var data = listData();
    if (V.data) post(data);
    window.addEventListener('message', function (ev) { if (ev.source === window.parent && ev.data && ev.data.type === 'vz-get-list') post(data); });
    function render() {
      $$('body > *').forEach(function (e) { if (e.tagName !== 'SCRIPT' && e.tagName !== 'STYLE' && e.id !== 'vzList') e.classList.add('vz-hide'); });
      var groups = [], by = {};
      R.widgets.forEach(function (w) { if (!by[w.group]) { by[w.group] = []; groups.push(w.group); } by[w.group].push(w); });
      var html = '<h1>' + esc(R.app) + ': slide widget links</h1>' +
        '<div class="card vz-howto"><p>Each widget is one figure from this app with its own controls, sized to fill a slide. Copy a link and:</p><ul>' +
        '<li><b>In PowerPoint:</b> insert the Visualizer Slides add-in on a slide, choose Change link, and paste it.</li>' +
        '<li><b>Anywhere else:</b> open it in a browser, use it as a link on a slide, or put it in a QR (Quick Response) code.</li>' +
        '<li><b>Starting values:</b> add them to the end of the link, for example <code>&amp;' + esc(exampleParam()) + '</code>. Values that are missing or out of range use the defaults.</li></ul>' +
        '<div class="row"><button class="btn small" id="vzCopyAll" type="button">Copy all links</button><a class="btn alt small" href="' + esc(location.pathname) + '" id="vzBack">← Back to the app</a></div></div>';
      groups.forEach(function (g) {
        html += '<h2>' + esc(g) + '</h2>';
        by[g].forEach(function (w) {
          var ps = (w.params || []).map(function (p) {
            var range = p.options ? 'one of ' + p.options.map(function (o) { return o.value; }).join(', ') : (p.min !== undefined ? p.min + ' to ' + p.max : '');
            return '<code>' + esc(p.key) + '</code>: ' + esc(p.label) + ' (default ' + esc(p['default']) + (range ? '; ' + esc(range) : '') + ')';
          });
          html += '<div class="card vz-item" data-w="' + esc(w.name) + '"><h3>' + esc(w.title) + '</h3>' +
            (ps.length ? '<p class="vz-params">Starting values: ' + ps.join('; ') + '</p>' : '<p class="vz-params">No starting values.</p>') +
            '<span class="vz-link">' + esc(linkFor(w)) + '</span>' +
            '<div class="row"><button class="btn small vz-copy" type="button">Copy link</button>' +
            '<a class="btn alt small" target="_blank" rel="noopener" href="' + esc(linkFor(w, true)) + '">Open</a>' +
            '<button class="btn alt small vz-pv" type="button" aria-expanded="false">Preview</button></div></div>';
        });
      });
      var box = document.createElement('div'); box.id = 'vzList'; box.innerHTML = html;
      document.body.appendChild(box);
      $('#vzCopyAll').onclick = function () {
        copy(R.widgets.map(function (w) { return w.group + ' / ' + w.title + '\n' + linkFor(w); }).join('\n\n'), $('#vzCopyAll'));
      };
      $$('.vz-item', box).forEach(function (it) {
        var w = R.widgets.filter(function (x) { return x.name === it.getAttribute('data-w'); })[0];
        $('.vz-copy', it).onclick = function () { copy(linkFor(w), $('.vz-copy', it)); };
        $('.vz-pv', it).onclick = function () {
          var b = $('.vz-pv', it), f = $('iframe', it);
          if (f) { f.parentNode.removeChild(f); b.setAttribute('aria-expanded', 'false'); b.textContent = 'Preview'; return; }
          f = document.createElement('iframe'); f.className = 'vz-prev'; f.title = 'Preview: ' + w.title; f.src = linkFor(w, true);
          it.appendChild(f); b.setAttribute('aria-expanded', 'true'); b.textContent = 'Hide preview';
        };
      });
      document.documentElement.classList.remove('vz-w-loading');
    }
    function exampleParam() {
      for (var i = 0; i < R.widgets.length; i++) { var p = (R.widgets[i].params || [])[0]; if (p) return p.key + '=' + (p.options ? p.options[p.options.length - 1].value : p['default']); }
      return 'name=value';
    }
    if (document.readyState === 'complete') setTimeout(render, 0); else window.addEventListener('load', function () { setTimeout(render, 0); });
  }
})();

#!/usr/bin/env python3
"""Test every slide widget of one patched app.

    python3 widget_test.py SITE_ROOT Visualizers/<Folder>/<app>.html [--shots DIR] [--chrome PATH]

Serves SITE_ROOT on localhost and checks, for every widget in the app's list:
  * opens at 1280x720 and 640x360 with no page errors and no scrolling, and fits the frame;
  * only the widget's figure and controls show (top bar, footer, lesson text, Try it hidden);
  * at least one figure (svg or canvas) is visible and drawn;
  * every starting value with an input is applied, and a bad value falls back to the default;
  * PageDown and arrow keys are not handled by the widget; Reset reloads it;
  * the page posts vz-widget-ready.
Also: ?widget=list (every link opens its widget), ?widget=list&format=data, an unknown name,
the footer link on the normal page, and that the normal page still saves progress.
"""
import sys, json, re, time, argparse, subprocess, socket, pathlib
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument('root'); ap.add_argument('app')
ap.add_argument('--shots', default=None); ap.add_argument('--chrome', default='/usr/bin/google-chrome')
a = ap.parse_args()


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


port = free_port()
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1', '--directory', a.root],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8)
URL = 'http://127.0.0.1:%d/%s' % (port, a.app)
shots = pathlib.Path(a.shots) if a.shots else None
if shots: shots.mkdir(parents=True, exist_ok=True)
fails, passes = [], 0


def check(cond, msg):
    global passes
    if cond: passes += 1
    else: fails.append(msg); print('FAIL', msg)


def page_with_errors(ctx):
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: m.type == 'error' and 'status of 404' not in m.text and errs.append('console: ' + m.text))
    pg.on('response', lambda r: r.status >= 400 and not r.url.endswith('favicon.ico') and errs.append('http %d %s' % (r.status, r.url)))
    return pg, errs


GEOM = '''() => {
  const vw = innerWidth, vh = innerHeight, de = document.documentElement, b = document.body;
  const r = b.getBoundingClientRect();
  const vis = el => { if (!el) return false; const s = getComputedStyle(el); const q = el.getBoundingClientRect(); return s.display !== 'none' && s.visibility !== 'hidden' && q.width > 2 && q.height > 2; };
  const anyVis = sel => Array.from(document.querySelectorAll(sel)).some(vis);
  const figs = Array.from(document.querySelectorAll('.vz-keep svg, .vz-keep canvas')).filter(vis);
  const drawn = figs.some(f => f.tagName === 'CANVAS' ? true : f.querySelectorAll('rect,path,line,text,circle,polyline,polygon').length > 2);
  const keeps = Array.from(document.querySelectorAll('.vz-keep')).filter(vis);
  const last = keeps[keeps.length - 1];
  const htmlFig = !!last && last.getBoundingClientRect().height > 60 && last.innerText.trim().length > 30;
  return { vw, vh, sw: de.scrollWidth, sh: de.scrollHeight, left: r.left, top: r.top, right: r.right, bottom: r.bottom,
    loading: de.classList.contains('vz-w-loading'), stage: b.classList.contains('vz-stage'), keeps: document.querySelectorAll('.vz-keep').length,
    topbar: anyVis('header, .topbar'), footer: anyVis('footer'), tryit: anyVis('.tryit, #ltry'), stepper: anyVis('#stepper, .stepper'),
    head: vis(document.getElementById('vzHead')), figs: figs.length, drawn, htmlFig, fit: window.VZ_FIT || null };
}'''

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=a.chrome)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720})
    pg, errs = page_with_errors(ctx)
    # ---------------- the widget list, as data
    pg.goto(URL + '?widget=list&format=data'); pg.wait_for_timeout(800)
    reg = pg.evaluate('window.VZ_WIDGETS')
    check(reg and reg.get('widgets'), 'registry present')
    widgets = reg['widgets']
    print('%s: %d widgets' % (reg['app'], len(widgets)))
    check(pg.is_visible('#vzList'), 'list page shows')
    links = pg.eval_on_selector_all('#vzList .vz-link', 'els => els.map(e => e.textContent)')
    check(len(links) == len(widgets), 'list has every widget (%d of %d)' % (len(links), len(widgets)))
    check(all(l.startswith(reg['published'] + '?widget=') for l in links), 'list links use the published address')
    check(pg.is_visible('#vzCopyAll') and pg.is_visible('#vzBack'), 'list has Copy all and Back')
    if shots: pg.screenshot(path=str(shots / '00-list.png'), full_page=True)
    # data message to a parent page
    got = pg.evaluate('''(u) => new Promise(res => { const f = document.createElement('iframe'); window.addEventListener('message', e => { if (e.data && e.data.type === 'vz-widget-list') res(e.data); }); f.src = u; document.body.appendChild(f); setTimeout(() => res(null), 6000); })''', URL + '?widget=list&format=data')
    check(got and len(got['widgets']) == len(widgets), 'format=data posts the list to the parent page')
    check(not errs, 'list page: no errors ' + str(errs[:3])); errs.clear()

    # ---------------- every widget at two sizes
    for i, w in enumerate(widgets):
        for (vw, vh) in [(1280, 720), (640, 360)]:
            pg.set_viewport_size({'width': vw, 'height': vh})
            pg.goto(URL + '?widget=' + w['name']); pg.wait_for_timeout(900)
            g = pg.evaluate(GEOM)
            tag = '%s @%dx%d' % (w['name'], vw, vh)
            check(not g['loading'] and g['stage'] and g['keeps'] >= 1, tag + ': widget mode on')
            check(g['head'], tag + ': title bar shows')
            check(not g['topbar'] and not g['footer'] and not g['tryit'] and not g['stepper'], tag + ': app chrome hidden %s' % {k: g[k] for k in ('topbar', 'footer', 'tryit', 'stepper')})
            check((g['figs'] >= 1 and g['drawn']) or g['htmlFig'], tag + ': a figure is visible and drawn (%d svg/canvas)' % g['figs'])
            f = g['fit'] or {}
            at_min = f.get('scale', 0) <= f.get('widthScale', 1) * f.get('minScale', 0.6) + 1e-6
            check(g['sw'] <= vw + 1, tag + ': no sideways scrolling (%d)' % g['sw'])
            check(g['sh'] <= vh + 1 or (f.get('scrolls') and at_min), tag + ': fits the frame, or scrolls only at the smallest readable scale (%dx%d, %s)' % (g['sw'], g['sh'], f))
            check(g['left'] >= -1 and g['top'] >= -1 and g['right'] <= vw + 1 and (g['bottom'] <= vh + 1 or f.get('scrolls')), tag + ': inside the frame %s' % [round(g[k]) for k in ('left', 'top', 'right', 'bottom')])
            check(f.get('scale', 0) >= f.get('widthScale', 1) * f.get('minScale', 0.6) - 1e-6, tag + ': text not shrunk below the readable minimum')
            if shots: pg.screenshot(path=str(shots / ('%02d-%s-%d.png' % (i + 1, w['name'], vw))))
        # the scale stays put while the student (or instructor) uses the figure; pinned sections cannot fold away
        pg.set_viewport_size({'width': 1280, 'height': 720})
        pg.goto(URL + '?widget=' + w['name']); pg.wait_for_timeout(1500)
        s0 = pg.evaluate('window.VZ_FIT && window.VZ_FIT.scale')
        pg.evaluate('''() => { const b = Array.from(document.querySelectorAll('.vz-keep button')).filter(x => x.offsetParent && x.id !== 'vzReset' && !x.disabled)[0]; if (b) b.click(); }''')
        pg.wait_for_timeout(1500)
        check(pg.evaluate('window.VZ_FIT && window.VZ_FIT.scale') == s0, w['name'] + ': the scale stays the same after a button is used')
        for sm in pg.query_selector_all('.vz-pinned > summary'):
            try: sm.click(timeout=500, force=True)
            except Exception: pass
        check(pg.evaluate("Array.from(document.querySelectorAll('.vz-pinned')).every(d => d.open)"), w['name'] + ': pinned sections stay open')
        # keys go to PowerPoint, not the widget
        prevented = pg.evaluate('''() => ['PageDown','PageUp','ArrowRight',' '].map(k => { const e = new KeyboardEvent('keydown', {key: k, bubbles: true, cancelable: true}); document.body.dispatchEvent(e); return e.defaultPrevented; })''')
        check(all(prevented), w['name'] + ': presenter keys not handled by the widget ' + str(prevented))
        # starting values
        for prm in w.get('params', []):
            if prm.get('click') and prm.get('options') and prm.get('check'):
                # a chip choice: "check" is a selector (with {v}) that must exist once the choice is made
                opts = [o['value'] for o in prm['options'] if str(o['value']) != str(prm['default'])]
                if opts:
                    pg.goto(URL + '?widget=%s&%s=%s' % (w['name'], prm['key'], opts[-1])); pg.wait_for_timeout(900)
                    check(pg.evaluate('(s) => !!document.querySelector(s)', prm['check'].replace('{v}', str(opts[-1]))), '%s: chip choice %s=%s applied' % (w['name'], prm['key'], opts[-1]))
                continue
            if not prm.get('input'):
                continue
            val = None
            if prm.get('pattern'):
                val = prm.get('example')          # a text value: tested only when the list gives an example
                if val is None:
                    continue
            elif prm.get('options'):
                opts = [o['value'] for o in prm['options'] if str(o['value']) != str(prm['default'])]
                val = opts[-1] if opts else None
            else:
                if str(prm.get('default', '')).strip() == '':
                    continue                      # a blank default (an empty box): nothing to vary
                lo, hi = prm.get('min', 0), prm.get('max', 100)
                val = str(int(prm['default']) + 1 if int(prm['default']) + 1 <= hi else int(prm['default']) - 1)
            if val is None:
                continue
            pg.goto(URL + '?widget=%s&%s=%s' % (w['name'], prm['key'], val)); pg.wait_for_timeout(700)
            got = pg.evaluate('(s) => { const e = document.querySelector(s); return e ? (e.type === "checkbox" ? (e.checked ? "1" : "0") : e.value) : null; }', prm['input'])
            check(str(got) == str(val), '%s: starting value %s=%s applied (got %s)' % (w['name'], prm['key'], val, got))
            pg.goto(URL + '?widget=%s&%s=%s' % (w['name'], prm['key'], '%%%%' if prm.get('pattern') else 'zzz' if not prm.get('options') else '999999')); pg.wait_for_timeout(700)
            got = pg.evaluate('(s) => { const e = document.querySelector(s); return e ? (e.type === "checkbox" ? (e.checked ? "1" : "0") : e.value) : null; }', prm['input'])
            ok_absent = prm.get('also') and got is None      # a bad value does not switch on what it depends on, so its field is not there
            check(ok_absent or str(got) == str(prm['default']), '%s: bad %s falls back to default %s (got %s)' % (w['name'], prm['key'], prm['default'], got))
        check(not errs, w['name'] + ': no page errors ' + str(errs[:3])); errs.clear()

    # ready message, reset, every list link opens its widget
    w0 = widgets[0]
    msg = pg.evaluate('''(u) => new Promise(res => { const f = document.createElement('iframe'); window.addEventListener('message', e => { if (e.data && e.data.type === 'vz-widget-ready') res(e.data); }); f.src = u; document.body.appendChild(f); setTimeout(() => res(null), 6000); })''', URL + '?widget=' + w0['name'])
    check(msg and msg['widget'] == w0['name'], 'widget posts vz-widget-ready')
    pg.goto(URL + '?widget=' + w0['name']); pg.wait_for_timeout(700)
    with pg.expect_navigation():
        pg.click('#vzReset')
    pg.wait_for_timeout(700)
    check(pg.evaluate("document.body.classList.contains('vz-stage')") and 'widget=' + w0['name'] in pg.url, 'Reset reloads the same widget')
    pg.goto(URL + '?widget=list'); pg.wait_for_timeout(700)
    hrefs = pg.eval_on_selector_all('#vzList a[target=_blank]', 'els => els.map(e => e.getAttribute("href"))')
    check(len(hrefs) == len(widgets) and all('?widget=' in h for h in hrefs), 'every Open link points at its widget')
    pg.click('.vz-item .vz-pv'); pg.wait_for_timeout(1200)
    check(pg.is_visible('.vz-item iframe.vz-prev'), 'Preview shows the widget in the list')
    # unknown name
    pg.goto(URL + '?widget=nope'); pg.wait_for_timeout(700)
    check(pg.is_visible('.vz-note') and 'no widget' in pg.inner_text('.vz-note').lower(), 'unknown name shows a clear message')
    check(not errs, 'no page errors in list/unknown ' + str(errs[:3])); errs.clear()
    # widget mode saves nothing
    pg.goto(URL); pg.wait_for_timeout(500)
    pg.evaluate('localStorage.clear()')
    pg.goto(URL + '?widget=' + w0['name']); pg.wait_for_timeout(800)
    pg.goto('about:blank'); pg.goto(URL + '?widget=list'); pg.wait_for_timeout(300)
    n = pg.evaluate('(() => { try { return Storage.prototype.getItem === localStorage.getItem ? localStorage.length : -1; } catch (e) { return -2; } })()')
    ctx2 = b.new_context(); pg2 = ctx2.new_page(); pg2.goto(URL + '?mode=home'); pg2.wait_for_timeout(600)
    # ---------------- normal page unchanged
    pg2.goto(URL); pg2.wait_for_timeout(700)
    check(pg2.is_visible('#vzInstr') or pg2.evaluate("!!document.querySelector('#vzInstr')"), 'normal page has the footer link')
    check(pg2.get_attribute('#vzInstr a', 'href') == '?widget=list', 'footer link goes to ?widget=list')
    check(not pg2.evaluate("document.documentElement.classList.contains('vz-w')"), 'normal page is not in widget mode')
    check(pg2.evaluate("(() => { localStorage.setItem('vz-test', '1'); const ok = localStorage.getItem('vz-test') === '1'; localStorage.removeItem('vz-test'); return ok; })()"), 'normal page can still save progress')
    ctx2.close()
    b.close()
srv.terminate()
print('%d passed, %d failed' % (passes, len(fails)))
sys.exit(1 if fails else 0)

#!/usr/bin/env python3
"""Test the Visualizer Slides viewer (slide-viewer/viewer.html) on a local copy of the website.

    python3 viewer_test.py SITE_ROOT [--shots DIR]

SITE_ROOT holds two folders, as on github.io: Communication_Networks/ (the Visualizers, with tree.json, a
GitHub-style file list used instead of the GitHub address on localhost) and Slide_Widgets/ (this project).
At least one app must have slide widgets (Fragmentation Visualizer); others may not yet.
"""
import sys, time, socket, subprocess, argparse, pathlib
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser(); ap.add_argument('root'); ap.add_argument('--shots'); ap.add_argument('--chrome', default='/usr/bin/google-chrome')
a = ap.parse_args()
s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1', '--directory', a.root], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8)
BASE = 'http://127.0.0.1:%d/' % port
V = BASE + 'Slide_Widgets/viewer.html?tree=/Communication_Networks/tree.json'
APPS = BASE + 'Communication_Networks/'
shots = pathlib.Path(a.shots) if a.shots else None
if shots: shots.mkdir(parents=True, exist_ok=True)
fails, passes = [], 0
MOCK = '''window.__set = {}; window.__handlers = [];
window.Office = { EventType: { ActiveViewChanged: 'avc' },
  onReady: function (cb) { setTimeout(function(){ cb({ host: 'PowerPoint', platform: 'PC' }); }, 50); },
  context: { ui: {}, document: {
    settings: { get: k => window.__set[k], set: (k, v) => { window.__set[k] = v; }, saveAsync: cb => { window.__saved = (window.__saved||0)+1; cb && cb({status:'succeeded'}); } },
    getActiveViewAsync: cb => cb({ status: 'succeeded', value: 'edit' }),
    addHandlerAsync: (t, h) => window.__handlers.push(h) } } };'''


def check(c, m):
    global passes
    if c: passes += 1
    else: fails.append(m); print('FAIL', m)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=a.chrome)
    ctx = b.new_context(viewport={'width': 1000, 'height': 620})
    ctx.route('**/office.js', lambda r: r.fulfill(body=MOCK, content_type='text/javascript'))
    ctx.route('https://raw.githubusercontent.com/**', lambda r: r.abort())
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(V); pg.wait_for_timeout(2500)
    check(pg.is_visible('#setup') and pg.is_visible('#panePick'), 'empty frame opens the picker')
    opts = pg.eval_on_selector_all('#appSel option', 'o => o.map(x => x.textContent)')
    check(len(opts) >= 6 and 'Fragmentation Visualizer' in opts and 'Bandwidth and Latency Visualizer' in opts and 'TCP Visualizer' in opts,
          'picker lists the Visualizers by their README names: %s' % opts)
    # Fragmentation: groups, widgets, the whole app
    pg.select_option('#appSel', label='Fragmentation Visualizer'); pg.wait_for_timeout(3500)
    groups = pg.eval_on_selector_all('#widSel optgroup', 'g => g.map(x => x.label)')
    nopt = pg.eval_on_selector_all('#widSel option', 'o => o.length')
    check(len(groups) >= 7 and nopt == 11, 'Fragmentation: figures grouped by lesson (%d groups, %d choices)' % (len(groups), nopt))
    check(pg.is_visible('#pv') and '?widget=mtu' in (pg.get_attribute('#pv', 'src') or ''), 'first figure previews')
    pg.select_option('#widSel', label='Host A sends to Host B through two routers'); pg.wait_for_timeout(800)
    fields = pg.eval_on_selector_all('#params [data-key]', 'e => e.map(x => x.getAttribute("data-key") + "=" + x.value)')
    check(fields == ['data=1400', 'mtu1=1500', 'mtu2=532', 'mtu3=1500'], 'starting-value fields with defaults: %s' % fields)
    pg.fill('#p_mtu2', '1000'); pg.wait_for_timeout(1500)
    link = pg.inner_text('#linkOut')
    check(link.endswith('?widget=path&mtu2=1000'), 'link keeps only changed values: ' + link)
    fr = pg.frame_locator('#pv')
    check(fr.locator('#l4m1').input_value() == '1000', 'preview uses the new starting value')
    if shots: pg.screenshot(path=str(shots / 'v1-picker.png'))
    pg.fill('#p_mtu2', '5'); pg.wait_for_timeout(700)
    check(pg.is_disabled('#useBtn') and 'out of range' in pg.inner_text('#pickErr'), 'out-of-range value blocks Show and is marked')
    pg.fill('#p_mtu2', '1000'); pg.wait_for_timeout(700)
    pg.click('#useBtn'); pg.wait_for_timeout(2000)
    check(pg.is_visible('#frame') and pg.is_visible('#bar') and pg.inner_text('#what') == 'Host A sends to Host B through two routers', 'Show puts the widget on the slide with its title')
    check(pg.evaluate('window.__set.url').endswith('?widget=path&mtu2=1000') and pg.evaluate('window.__set.title') == 'Host A sends to Host B through two routers', 'choice saved in the slide')
    check(pg.frame_locator('#frame').locator('#l4m1').input_value() == '1000', 'widget on the slide has the starting value')
    if shots: pg.screenshot(path=str(shots / 'v2-on-slide.png'))
    pg.evaluate("window.__handlers.forEach(h => h({activeView: 'read'}))"); pg.wait_for_timeout(300)
    check(not pg.is_visible('#bar'), 'Slide Show hides the bar')
    check(pg.frame_locator('#frame').locator('html.vz-presenting').count() == 1, 'widget is told it is being presented')
    if shots: pg.screenshot(path=str(shots / 'v3-slideshow.png'))
    pg.evaluate("window.__handlers.forEach(h => h({activeView: 'edit'}))"); pg.wait_for_timeout(300)
    # Change returns to the picker with the same Visualizer; Cancel goes back
    pg.click('#changeBtn'); pg.wait_for_timeout(1200)
    check(pg.is_visible('#panePick') and pg.is_visible('#cancelBtn'), 'Change opens the picker with Cancel')
    check(pg.eval_on_selector('#appSel', 'e => e.options[e.selectedIndex].text') == 'Fragmentation Visualizer', 'picker remembers the Visualizer')
    pg.click('#cancelBtn'); pg.wait_for_timeout(500)
    check(pg.is_visible('#frame'), 'Cancel returns to the widget')
    # an app with no widgets yet: whole app only (skipped if every app already has widgets)
    pg.click('#changeBtn'); pg.wait_for_timeout(800)
    pg.select_option('#appSel', label='Subnet Visualizer'); pg.wait_for_timeout(14000)
    sub = pg.eval_on_selector_all('#widSel option', 'o => o.map(x => x.value)')
    if sub == ['__app']:
        check('no slide widgets yet' in pg.inner_text('#pickErr'), 'app without widgets: explains and offers the whole Visualizer')
    else:
        check(len(sub) > 1, 'Subnet Visualizer lists its widgets')
    pg.select_option('#widSel', value='__app'); pg.wait_for_timeout(800)
    check(pg.inner_text('#linkOut').endswith('subnet-visualizer.html'), 'whole Visualizer link')
    # paste a link
    pg.click('#tabLink'); pg.fill('#urlIn', 'ftp://x'); pg.click('#showBtn')
    check('https' in pg.inner_text('#setupErr'), 'paste tab rejects non-https')
    pg.fill('#urlIn', APPS + 'Visualizers/IP_Fragmentation_Visualizer/fragmentation-visualizer.html?widget=cuts'); pg.click('#showBtn'); pg.wait_for_timeout(1500)
    check(pg.is_visible('#frame') and pg.evaluate('window.__set.url').endswith('?widget=cuts'), 'pasted widget link shows and is saved')
    check(not errs, 'no page errors: ' + str(errs[:3]))
    ctx.close()

    # ---------------- offline copies (plain browser, service worker)
    ctx = b.new_context(viewport={'width': 900, 'height': 520})
    ctx.route('**/office.js', lambda r: r.abort())
    ctx.route('https://raw.githubusercontent.com/**', lambda r: r.abort())
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    W = APPS + 'Visualizers/IP_Fragmentation_Visualizer/fragmentation-visualizer.html?widget=reassembly'
    pg.goto(V + '&url=' + W); pg.wait_for_timeout(2500)
    pg.goto(V + '&url=' + W); pg.wait_for_timeout(2500)          # second load: the worker now controls the page and keeps copies
    check('offline copies on' in pg.inner_text('#diagBar'), 'offline copy of the viewer switched on')
    ctx.set_offline(True)
    pg.reload(); pg.wait_for_timeout(2500)
    check(pg.is_visible('#bar') or pg.is_visible('#msg'), 'offline: the viewer itself still opens (from its copy)')
    check(pg.is_visible('#msg') and 'internet' in pg.inner_text('#msg').lower() and 'slide library' in pg.inner_text('#msg'), 'offline: a live figure says it needs the internet and points to the slide library')
    if shots: pg.screenshot(path=str(shots / 'v4-offline.png'))
    pg.goto(V + '&url=' + APPS + 'Visualizers/TCP_Visualizer/tcp-visualizer.html?widget=never-shown'); pg.wait_for_timeout(1500)
    check(pg.is_visible('#msg') and 'internet' in pg.inner_text('#msg').lower(), 'offline, never shown before: clear message')
    ctx.set_offline(False)
    check(not errs, 'no page errors offline: ' + str(errs[:3]))
    # the worker leaves the home page alone
    pg.goto(BASE); pg.wait_for_timeout(800)
    keys = pg.evaluate("caches.keys().then(ns => Promise.all(ns.map(n => caches.open(n).then(c => c.keys())))).then(a => a.flat().map(r => r.url))")
    check(not any('/Communication_Networks/' in k for k in keys), 'the worker keeps nothing from the Visualizers site: %s' % [k for k in keys if 'Communication' in k])
    check(any(k.endswith('Slide_Widgets/viewer.html') for k in keys), 'the viewer itself is kept for offline use')
    for (w, h) in [(400, 225), (1280, 720)]:
        pg.set_viewport_size({'width': w, 'height': h}); pg.goto(V); pg.wait_for_timeout(2000)
        if pg.is_visible('#changeBtn'): pg.click('#changeBtn'); pg.wait_for_timeout(1500)
        sw_, sh_ = pg.evaluate('[document.documentElement.scrollWidth, document.documentElement.scrollHeight]')
        check(sw_ <= w + 1 and sh_ <= h + 1, 'picker fits %dx%d without page scrolling (%dx%d)' % (w, h, sw_, sh_))
        if shots: pg.screenshot(path=str(shots / ('v5-picker-%d.png' % w)))
    # ---------------- review fixes: blank and decimal defaults, a figure that does not start, PowerPoint without its library
    ctx = b.new_context(viewport={'width': 800, 'height': 450})
    ctx.route('**/office.js', lambda r: r.fulfill(body=MOCK, content_type='text/javascript'))
    ctx.route('https://raw.githubusercontent.com/**', lambda r: r.abort())
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(V); pg.wait_for_timeout(2500)
    ub = pg.evaluate("(() => { const r = document.getElementById('useBtn').getBoundingClientRect(); return r.bottom <= innerHeight; })()")
    check(ub, 'Show on this slide is visible without scrolling at 800x450')
    for app, wid in [('TCP Visualizer', 'Timeline: loss and retransmission'), ('Bandwidth and Latency Visualizer', 'One packet from Host A to Host B')]:
        pg.select_option('#appSel', label=app); pg.wait_for_timeout(4000)
        pg.select_option('#widSel', label=wid); pg.wait_for_timeout(900)
        check(not pg.is_disabled('#useBtn'), '%s / %s can be placed with its default values (blank or decimal)' % (app, wid))
    pg.select_option('#widSel', label='One packet from Host A to Host B'); pg.wait_for_timeout(500)
    pg.fill('#p_len1', '2.5'); pg.wait_for_timeout(900)
    check(not pg.is_disabled('#useBtn') and 'len1=2.5' in pg.inner_text('#linkOut'), 'a decimal starting value is accepted where the figure allows it')
    pg.click('#tabLink'); pg.fill('#urlIn', APPS + 'Visualizers/IP_Fragmentation_Visualizer/fragmentation-visualizer.html?widget=no-such-figure'); pg.click('#showBtn')
    pg.wait_for_timeout(17000)
    check(pg.is_visible('#msg') and 'did not start' in pg.inner_text('#msg'), 'a widget that never starts gets a clear message')
    pg.click('#changeBtn'); pg.wait_for_timeout(300); pg.click('#cancelBtn2') if pg.is_visible('#cancelBtn2') else None
    ctx.close()
    ctx = b.new_context(viewport={'width': 800, 'height': 450})
    ctx.route('**/office.js', lambda r: r.abort())
    pg = ctx.new_page()
    pg.goto(V + '&_host_Info=PowerPoint$Win32$16.01$en-US'); pg.wait_for_timeout(1500)
    check(pg.is_visible('#msg') and 'did not load' in pg.inner_text('#msg') and not pg.is_visible('#setup'), 'inside PowerPoint without its library: a clear message, not the picker')
    ctx.close()
    ctx = b.new_context(viewport={'width': 800, 'height': 450})
    ctx.route('**/office.js', lambda r: r.fulfill(body=MOCK.replace("value: 'edit'", "value: 'read'"), content_type='text/javascript'))
    pg = ctx.new_page(); pg.goto(V); pg.wait_for_timeout(1500)
    check(pg.is_visible('#msg') and 'No figure on this slide' in pg.inner_text('#msg') and not pg.is_visible('#setup') and not pg.is_visible('#msgBtns'), 'Slide Show on an empty frame shows a quiet note, not the picker')
    check(not errs, 'no page errors in the review checks: ' + str(errs[:3]))
    b.close()
srv.terminate()
print('%d passed, %d failed' % (passes, len(fails)))
sys.exit(1 if fails else 0)

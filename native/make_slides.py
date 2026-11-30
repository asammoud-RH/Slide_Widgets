#!/usr/bin/env python3
"""Turn Visualizer slide widgets into ordinary PowerPoint slides (no add-in, works offline, any PowerPoint).

Each state of a widget becomes one slide: a picture of the widget in that state, a row of buttons that
jump between the states (native PowerPoint hyperlinks, so they work in Slide Show on any computer), and an
"Open live" link to the live widget in a browser. Copy all of a widget's slides together into a lecture
deck and the buttons keep working.

    python make_slides.py APP.html [--widgets all | name,name] [--states auto | states.json] [--out deck.pptx]

APP.html: a Visualizer with slide widgets (a local file path, or an http(s) address).
--states auto (default): the widget at its defaults, plus one slide per choice of its first menu or chip
    starting value (at most --max-states slides per widget). A widget with no such choice but with its own
    Next or Step button gets one slide per step instead (at most --max-steps), so the presenter remote
    walks through the animation slide by slide.
--states FILE.json: {"widgets": [{"name": "cuts", "states": [{"label": "MTU 576", "params": {"mtu": "576"},
    "click": ["#l2step"]}]}]}  (click: buttons pressed, in order, before the picture is taken).
Needs Python 3, `pip install playwright python-pptx`, and Chrome or `python -m playwright install chromium`.
"""
import argparse, io, json, pathlib, re, sys, time, urllib.parse
from playwright.sync_api import sync_playwright
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

NAVY, BRAND, WHITE, INK, MUTED, SOFT = (RGBColor(0x0B, 0x3D, 0x5C), RGBColor(0x00, 0xA2, 0xD7), RGBColor(0xFF, 0xFF, 0xFF),
                                       RGBColor(0x1B, 0x2A, 0x35), RGBColor(0x5B, 0x6B, 0x78), RGBColor(0xEA, 0xF5, 0xFA))
SW, SH = Inches(13.333), Inches(7.5)


def app_address(a):
    if re.match(r'https?://', a):
        return a.split('?')[0]
    return pathlib.Path(a).resolve().as_uri()


def link(base, name, params):
    q = [('widget', name)] + [(k, str(v)) for k, v in (params or {}).items()]
    return base + '?' + urllib.parse.urlencode(q)


def auto_states(w, max_states):
    states = [{'label': 'Default', 'params': {}}]
    for p in w.get('params', []):
        if p.get('options') and len(p['options']) > 1:
            for o in p['options']:
                if str(o['value']) == str(p['default']):
                    states[0]['label'] = str(o.get('label') or o['value'])[:40]
                    continue
                states.append({'label': str(o.get('label') or o['value'])[:40], 'params': {p['key']: str(o['value'])}})
                if len(states) >= max_states:
                    break
            break
    return states


HIDE = "(() => { const r = document.getElementById('vzReset'); if (r) r.style.visibility = 'hidden'; document.documentElement.style.overflow = 'hidden'; })()"
FIND_STEP = r'''() => {   // the widget's own "next step" button, if it has one
  const bs = Array.from(document.querySelectorAll('.vz-keep button')).filter(b => b.offsetParent && !b.disabled && b.id !== 'vzReset');
  const t = b => ((b.textContent || '') + ' ' + (b.getAttribute('aria-label') || '') + ' ' + (b.title || '')).trim();
  const b = bs.find(b => /(^|\s)(next|step)(\s|$|\b)|⏭|▸|›/i.test(t(b)) && !/lesson|back|prev|previous|start over|reset/i.test(t(b)));
  document.querySelectorAll('[data-vz-step]').forEach(x => x.removeAttribute('data-vz-step'));
  if (!b) return null; b.setAttribute('data-vz-step', '1'); return t(b);
}'''


def capture(page, url, clicks, wait_ms):
    page.goto(url)
    page.wait_for_timeout(wait_ms)
    for sel in clicks or []:
        try:
            page.click(sel, timeout=3000)
            page.wait_for_timeout(wait_ms)
        except Exception as e:
            print('   could not click', sel, '-', e, file=sys.stderr)
    page.evaluate(HIDE)
    return page.screenshot(type='jpeg', quality=88)


def capture_steps(page, url, wait_ms, max_steps):
    """The widget at its start, then after each press of its own Next/Step button."""
    page.goto(url); page.wait_for_timeout(wait_ms)
    if not page.evaluate(FIND_STEP):
        return None
    shots, last = [], None
    for k in range(max_steps):
        page.evaluate(HIDE)
        img = page.screenshot(type='jpeg', quality=88)
        if img == last:
            break
        shots.append(img); last = img
        if not page.evaluate(FIND_STEP):
            break
        page.click('[data-vz-step]', timeout=3000)
        page.wait_for_timeout(wait_ms + 700)
    return shots if len(shots) > 1 else None


def add_fade(slide):
    tr = etree.SubElement(slide._element, qn('p:transition'), {'spd': 'fast'})
    etree.SubElement(tr, qn('p:fade'))
    # p:transition must come right after p:clrMapOvr (or p:cSld): move it there
    sld = slide._element
    sld.remove(tr)
    anchor = sld.find(qn('p:clrMapOvr'))
    (anchor if anchor is not None else sld.find(qn('p:cSld'))).addnext(tr)


def clear_fill(shape):
    """A white fill that is fully see-through, so the whole box takes clicks in Slide Show."""
    shape.fill.solid(); shape.fill.fore_color.rgb = WHITE
    clr = shape.fill._xPr.find(qn('a:solidFill'))[0]
    alpha = clr.makeelement(qn('a:alpha'), {'val': '0'})
    clr.append(alpha)


def button(slide, x, y, w, h, text, current=False, fill=None):
    b = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    b.adjustments[0] = 0.3
    b.fill.solid(); b.fill.fore_color.rgb = fill or (NAVY if current else WHITE)
    b.line.color.rgb = NAVY; b.line.width = Pt(1.25)
    b.shadow.inherit = False
    tf = b.text_frame; tf.margin_left = tf.margin_right = Inches(0.06); tf.margin_top = tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text
    r.font.size = Pt(12); r.font.bold = current; r.font.color.rgb = WHITE if (current or fill) else NAVY
    return b


def build(app, widgets, states_for, out, published, wait_ms, chrome, steps=True, max_steps=12):
    prs = Presentation(); prs.slide_width, prs.slide_height = SW, SH
    blank = prs.slide_layouts[6]
    with sync_playwright() as pw:
        kw = {'executable_path': chrome} if chrome else {}
        b = pw.chromium.launch(**kw)
        page = b.new_page(viewport={'width': 1280, 'height': 720}, device_scale_factor=1.5)
        reg = None
        page.goto(app + '?widget=list'); page.wait_for_timeout(800)
        reg = page.evaluate('window.VZ_WIDGETS')
        if not reg:
            sys.exit('This app has no slide widgets (no window.VZ_WIDGETS).')
        pub = published or reg['published']
        names = [w['name'] for w in reg['widgets']] if widgets == 'all' else widgets.split(',')
        # contents slide(s), filled in after the widget slides exist
        todo = [w for w in reg['widgets'] if w['name'] in names]
        n_contents = (len(todo) + 13) // 14
        contents = [prs.slides.add_slide(blank) for _ in range(n_contents)]
        firsts = []
        for w in todo:
            sts = states_for(w)
            imgs = None
            if steps and len(sts) == 1 and not sts[0].get('click'):   # a step-by-step figure: one slide per step
                imgs = capture_steps(page, link(app, w['name'], sts[0].get('params')), wait_ms, max_steps)
                if imgs:
                    sts = [{'label': 'Start' if k == 0 else 'Step %d' % k, 'params': sts[0].get('params')} for k in range(len(imgs))]
            print('%s: %d slide(s)%s' % (w['name'], len(sts), ' (steps)' if imgs else ''))
            slides = [prs.slides.add_slide(blank) for _ in sts]
            firsts.append((w, slides[0]))
            for i, (st, sl) in enumerate(zip(sts, slides)):
                img = imgs[i] if imgs else capture(page, link(app, w['name'], st.get('params')), st.get('click'), wait_ms)
                ph = SH - Inches(0.85)
                pw_ = int(ph * 16 / 9)
                pic = sl.shapes.add_picture(io.BytesIO(img), int((SW - pw_) / 2), Inches(0.05), width=pw_, height=ph)
                pic._element.nvPicPr.cNvPr.set('descr', '%s (%s)' % (w['title'], st['label']))
                y, h = SH - Inches(0.72), Inches(0.5)
                live = link(pub, w['name'], st.get('params'))
                bw = Inches(1.7)
                if len(sts) > 1:
                    bw = min(Inches(1.9), int((SW - Inches(2.4) - Inches(0.1) * len(sts)) / len(sts)))
                    for j, (st2, sl2) in enumerate(zip(sts, slides)):
                        bt = button(sl, Inches(0.25) + j * (bw + Inches(0.1)), y, bw, h, st2['label'], current=(j == i))
                        if j != i:
                            bt.click_action.target_slide = sl2
                lv = button(sl, SW - Inches(2.05), y, Inches(1.8), h, 'Open live ↗', fill=BRAND)
                lv.click_action.hyperlink.address = live
                sl.notes_slide.notes_text_frame.text = '%s: %s\nLive widget: %s' % (w['title'], st['label'], live)
                add_fade(sl)
        # contents
        for k, cs in enumerate(contents):
            tb = cs.shapes.add_textbox(Inches(0.6), Inches(0.35), SW - Inches(1.2), Inches(0.8))
            r = tb.text_frame.paragraphs[0].add_run()
            r.text = '%s: slide widgets%s' % (reg['app'], '' if n_contents == 1 else ' (%d of %d)' % (k + 1, n_contents))
            r.font.size = Pt(30); r.font.bold = True; r.font.color.rgb = NAVY
            note = cs.shapes.add_textbox(Inches(0.6), Inches(1.05), SW - Inches(1.2), Inches(0.5))
            nr = note.text_frame.paragraphs[0].add_run()
            nr.text = 'Click a figure to go to it. To use one in a lecture, copy all of its slides together, so its buttons keep working.'
            nr.font.size = Pt(14); nr.font.color.rgb = MUTED
            for j, (w, first) in enumerate(firsts[k * 14:(k + 1) * 14]):
                col, row = j // 7, j % 7
                t = cs.shapes.add_textbox(Inches(0.6) + col * Inches(6.2), Inches(1.75) + row * Inches(0.75), Inches(6), Inches(0.65))
                t.text_frame.word_wrap = True
                p = t.text_frame.paragraphs[0]
                r1 = p.add_run(); r1.text = w['title']; r1.font.size = Pt(16); r1.font.color.rgb = BRAND; r1.font.bold = True
                t.click_action.target_slide = first
                clear_fill(t)  # PowerPoint ignores clicks on a box with no fill during Slide Show
                p2 = t.text_frame.add_paragraph(); r2 = p2.add_run(); r2.text = w['group']; r2.font.size = Pt(11); r2.font.color.rgb = MUTED
        b.close()
    cp = prs.core_properties
    cp.author = ''; cp.last_modified_by = ''
    prs.save(out)
    print('saved', out)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('app'); ap.add_argument('--widgets', default='all'); ap.add_argument('--states', default='auto')
    ap.add_argument('--out'); ap.add_argument('--max-states', type=int, default=6); ap.add_argument('--wait', type=int, default=2500)
    ap.add_argument('--published', help='address used for the "Open live" links (default: the one in the widget list)')
    ap.add_argument('--chrome', help='path to Chrome or Edge, if Playwright has no browser of its own')
    ap.add_argument('--no-steps', action='store_true', help='do not make one slide per step for step-by-step figures')
    ap.add_argument('--max-steps', type=int, default=12)
    a = ap.parse_args()
    app = app_address(a.app)
    if a.states == 'auto':
        sf = lambda w: auto_states(w, a.max_states)
    else:
        spec = {x['name']: x['states'] for x in json.load(open(a.states, encoding='utf-8'))['widgets']}
        sf = lambda w: spec.get(w['name']) or auto_states(w, a.max_states)
    out = a.out or (pathlib.Path(a.app.split('?')[0]).stem + ' - slide widgets.pptx')
    build(app, a.widgets, sf, out, a.published, a.wait, a.chrome, steps=not a.no_steps, max_steps=a.max_steps)

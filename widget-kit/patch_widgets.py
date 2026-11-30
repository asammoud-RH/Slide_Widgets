#!/usr/bin/env python3
"""Add (or update) slide widgets in a built Visualizer app.

    python3 patch_widgets.py APP.html WIDGETS.json [-o OUT.html]

WIDGETS.json is the app's widget list (see "Slide widgets" in App Requirements.md).
The script inserts three marked blocks and is safe to run again: old blocks are replaced.
  <head>:  the widget list (window.VZ_WIDGETS) and guard.js
  </body>: shell.js
guard.js and shell.js are read from the folder this script is in.
"""
import json, re, sys, pathlib, argparse

HERE = pathlib.Path(__file__).resolve().parent
HEAD_RE = re.compile(r'\n<!-- vz-widgets:begin head -->.*?<!-- vz-widgets:end head -->\n', re.S)
BODY_RE = re.compile(r'\n<!-- vz-widgets:begin body -->.*?<!-- vz-widgets:end body -->\n', re.S)


def safe_js(s):
    return s.replace('</', '<\\/')


def patch(html, reg, guard, shell):
    html = HEAD_RE.sub('', html)
    html = BODY_RE.sub('', html)
    data = safe_js(json.dumps(reg, ensure_ascii=False, separators=(',', ':')))
    head_block = ('\n<!-- vz-widgets:begin head -->\n<script id="vz-registry">window.VZ_WIDGETS = ' + data + ';</script>\n'
                  '<script id="vz-guard">\n' + safe_js(guard) + '</script>\n<!-- vz-widgets:end head -->\n')
    body_block = ('\n<!-- vz-widgets:begin body -->\n<script id="vz-shell">\n' + safe_js(shell) + '</script>\n<!-- vz-widgets:end body -->\n')
    m = re.search(r'<meta charset=[^>]*>', html, re.I) or re.search(r'<head[^>]*>', html, re.I)
    if not m:
        raise SystemExit('no <head> found')
    html = html[:m.end()] + head_block + html[m.end():]
    i = html.lower().rfind('</body>')
    if i < 0:
        raise SystemExit('no </body> found')
    return html[:i] + body_block + html[i:]


def check_registry(reg):
    names = [w['name'] for w in reg['widgets']]
    assert len(names) == len(set(names)), 'duplicate widget names'
    for w in reg['widgets']:
        assert re.fullmatch(r'[a-z0-9][a-z0-9-]*', w['name']) and w['name'] != 'list', 'bad name ' + w['name']
        assert w['mode'] in ('learn', 'calc', 'home'), w['name']
        for p in w.get('params', []):
            assert 'default' in p and p['key'] not in ('widget', 'mode', 'lesson', 'format'), (w['name'], p)
    assert reg['published'].startswith('https://'), 'published address must be https'


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('app'); ap.add_argument('widgets'); ap.add_argument('-o', '--out')
    a = ap.parse_args()
    reg = json.loads(pathlib.Path(a.widgets).read_text(encoding='utf-8'))
    check_registry(reg)
    src = pathlib.Path(a.app).read_text(encoding='utf-8')
    out = patch(src, reg, (HERE / 'guard.js').read_text(encoding='utf-8'), (HERE / 'shell.js').read_text(encoding='utf-8'))
    pathlib.Path(a.out or a.app).write_text(out, encoding='utf-8')
    print('patched', a.out or a.app, '-', len(reg['widgets']), 'widgets')

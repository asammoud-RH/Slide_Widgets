# Slide widgets: how to add them to a Visualizer

Every figure of every app can be opened on its own as a slide widget: `<app>.html?widget=<name>` shows one figure with its own controls, scaled to fill a slide, and `<app>.html?widget=list` lists every widget with its link. This folder holds what any app needs for that: the shared code, the patch script, the test, and one widget list per app.

## The rules a widget meets

- **Every figure is a widget**, in Learn, Calculator, and reference pages (not the start-screen picture or the Challenge). A new figure is a widget from the day it is added.
- **Opened by a link:** `?widget=<name>`, plus starting values (`&mtu=576`). Missing or invalid values fall back to the defaults with no error message, so each starting value's range is no wider than what the app accepts. The widget opens its lesson through the app's own `?mode=` and `?lesson=`.
- **Sized for a slide:** fills any frame from 640 × 360 up, scaled so text grows with the frame; a very tall figure scrolls at a readable minimum scale instead of shrinking; the scale is chosen once and does not jump while the figure animates. A title bar with Reset, the figure, its controls, its color key, and its speed bar.
- **Never disturbs the student's app:** no saved progress is read or written; ignores the presenter-remote keys (Page Up, Page Down, Home, End, and outside text boxes Space, Enter, arrows, B, N, P, W, period).
- **Links page for instructors:** `?widget=list`, reached from the footer's "For instructors: slide widget links"; `&format=data` sends the list to a parent page (how the add-in finds every widget).
- **Messages** (`postMessage`): the widget sends `vz-widget-ready` (app, widget, title, the starting values it really shows); it accepts `vz-reset` and `vz-view` only from the page it sits in.
- **Tested:** `widget_test.py` clean, and a screenshot of every widget looked at.

## Files

- `guard.js`: runs first, in `<head>`. With `?widget=` it opens the widget's mode and lesson through the app's own `?mode=` and `?lesson=`, blocks saved progress, and freezes the address bar.
- `shell.js`: runs last. Shows only the widget's elements, scales them to the frame, adds the title bar and Reset, guards the presenter keys, applies starting values, builds the `?widget=list` page, and adds the footer link on the normal page.
- `patch_widgets.py APP.html widgets/<topic>-visualizer.json [-o OUT.html]`: inserts the list and both scripts into a built app. Safe to run again (it replaces its own marked blocks).
- `widget_test.py SITE_ROOT Visualizers/<Folder>/<file>.html --shots DIR`: tests every widget (see the rule for what it checks). Needs Python Playwright and Chrome.
- `widgets/*.json`: one widget list per app. A list can also be recovered from any patched app: it is its `window.VZ_WIDGETS` block.

## A widget list

```json
{ "app": "Fragmentation Visualizer",
  "published": "https://asammoud-rh.github.io/Communication_Networks/Visualizers/IP_Fragmentation_Visualizer/fragmentation-visualizer.html",
  "width": 960,
  "widgets": [ { "name": "cuts", "title": "Where the cuts fall", "group": "Learn, Lesson 2: Cutting a datagram",
                 "mode": "learn", "lesson": 2,
                 "params": [ { "key": "mtu", "label": "MTU (Maximum Transmission Unit) in bytes", "input": "#l2m", "default": 532, "min": 68, "max": 65535 } ] } ] }
```

Widget fields:
- `name` (lowercase and hyphens, unique, not `list`), `title` (shown in the title bar; spell out acronyms), `group` (the heading on the links page and in the add-in's picker).
- `mode`: `learn` or `calc`; `lesson`: 1-based, for Learn.
- `keep` (optional): what to show, in order. Default for a lesson: `["@controls", "#lfig"]` (the lesson's control rows, then the figure column). A selector, or `"#id << .card"` for the closest `.card` around `#id`.
- `hide`, `open` (opens `<details>`), `click` (buttons to click first): lists of selectors, `<<` allowed.
- `width`: layout width in CSS pixels before scaling (default 960; wider, for example 1280, for side-by-side figures; narrower, for example 760, for tall ones).
- `wait`: extra milliseconds before the widget is shown (for apps that draw late).

Starting values (`params`), each with `key`, `label`, and `default`:
- a number box: `input` selector, `min`, `max`; add `"integer": false` when decimals are allowed, and `"blank": true` (with `"default": ""`) when the box may be left empty;
- a menu or check box: `input` and `options` (`[{ "value": "1", "label": "yes" }]`);
- free text: `input` and `pattern` (a regular expression), plus `example` for the test;
- a chip or button choice: `click` (a selector with `{v}` for the value), `options`, optional `multi: true` for several values joined by `-`, and `check` (a selector with `{v}` that exists once the choice is made, for the test);
- `also`: other starting values this one needs, set automatically when the link gives this one, for example `"also": {"second": "1"}` for a field that only appears once a box is ticked;
- no `input` and no `click`: the app reads the value from the link itself (Calculator link parameters); give its `options`, `min`/`max`, or `pattern` so the add-in can show a field, and keep the range no wider than the app accepts (a value the app rejects shows the app's own error).

## Steps for a new or rebuilt app

1. Write or update `widgets/<topic>-visualizer.json`: one widget for every figure in Learn, Calculator, and reference pages.
2. `python3 patch_widgets.py <topic>-visualizer.html widgets/<topic>-visualizer.json`
3. `python3 widget_test.py SITE_ROOT Visualizers/<Folder>/<topic>-visualizer.html --shots shots/` until it reports 0 failures.
4. Look at every screenshot: nothing clipped or overlapping, no lesson prose or Try it, text readable at 1280 × 720.
5. Record the app's widgets and the test result in `WIDGETS.md` in this folder.
6. To make native slides of the new widgets (no add-in), run `../native/make_slides.py` on the patched app.

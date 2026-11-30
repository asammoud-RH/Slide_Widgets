# Native slides: slide widgets without an add-in

`library/` has one PowerPoint deck per Visualizer. Each figure is a set of ordinary slides:

- one slide per state (each choice of the figure's first menu or chip) or, for a step-by-step figure, one slide per step;
- buttons along the bottom that jump to the other states (native PowerPoint links, so they work in Slide Show on any computer, offline);
- an **Open live** button that opens the live figure in a browser, and the same link in the speaker notes.

The first slide of each deck lists its figures; click one to go to it.

## Use one in a lecture

Select all the slides of one figure (they sit together and share a title), copy them, and paste them into your deck in one go, so the buttons between them keep working. In Slide Show, click a button, or press Next on the presenter remote to go through the states or steps in order.

## Make your own

`make_slides.py` makes a deck from any Visualizer that has slide widgets.

    pip install playwright python-pptx
    python -m playwright install chromium        (or pass --chrome "C:\Program Files\Google\Chrome\Application\chrome.exe")
    python make_slides.py "path\to\Visualizers\TCP_Visualizer\tcp-visualizer.html" --widgets open-timeline,timer --out "TCP handshake.pptx"

- `--widgets all` (default) or a list of widget names (each Visualizer's links page shows the names).
- `--states auto` (default): the defaults plus each choice of the first menu or chip (at most `--max-states`, default 6); a figure with its own Next or Step button gets one slide per step instead (at most `--max-steps`, default 12; `--no-steps` turns this off).
- `--states my-states.json` for your own states:

      {"widgets": [{"name": "cuts", "states": [
          {"label": "MTU 1500", "params": {"mtu": "1500"}},
          {"label": "MTU 576",  "params": {"mtu": "576"}},
          {"label": "After Send", "params": {}, "click": ["#l2send"]}]}]}

  `params` are the widget's starting values (its links page lists them); `click` is a list of buttons (CSS selectors) pressed before the picture is taken.

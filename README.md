# Slide Widgets

Put interactive figures from the Visualizers on PowerPoint slides. Every figure in every Visualizer can be opened on its own as a **slide widget**: one figure with its own controls, sized to fill a slide. There are two ways to put one on a slide.

1. **Live, with the Visualizer Slides add-in.** A free PowerPoint content add-in that shows a live widget on a slide; during Slide Show you can press its buttons and move its sliders. You install it yourself from a folder (no store, no account); see [INSTALL.md](INSTALL.md). Some organizations turn add-ins off; then use option 2.
2. **Native slides, with no add-in at all.** The `native/library/` folder has ready-made PowerPoint decks, one per Visualizer: each figure as ordinary slides, one slide per state or step, with buttons on the slide that jump between them and an "Open live" link. They work in any PowerPoint, offline, with nothing installed. Copy all of a figure's slides together into a lecture deck and the buttons keep working; the presenter remote steps through them. `native/make_slides.py` makes new ones (other states, other figures).

Every widget is also a plain link (`<visualizer>.html?widget=<name>`), so it can be opened in a browser, linked from a slide, or put in a QR (Quick Response) code. Each Visualizer lists its widgets on its "slide widget links" page (footer, "For instructors").

## Folders

- `viewer.html`, `vz-offline.js`, `icon-*.png`, `index.html`: the add-in's page and this site's home page (GitHub Pages serves this folder).
- `addin/manifest.xml`: the add-in file you install. `addin/manifest-test.xml`: an install test that shows one published Visualizer directly.
- `native/`: `make_slides.py` and the slide library.
- `widget-kit/`: how any app gets slide widgets: the shared code (`guard.js`, `shell.js`), `patch_widgets.py`, `widget_test.py`, every app's widget list (`widgets/`), `README.md` (how to write a widget list), and `WIDGETS.md` (every app's widgets and test results).
- `tests/viewer_test.py`: the add-in page's test.

## Publish

This folder is its own GitHub repository, served by GitHub Pages at `https://asammoud-rh.github.io/Slide_Widgets/` (the address the add-in file points to). Create the repository `Slide_Widgets` on GitHub, push this folder, and turn on Pages (Settings, Pages, Deploy from a branch, `main`, `/ (root)`).

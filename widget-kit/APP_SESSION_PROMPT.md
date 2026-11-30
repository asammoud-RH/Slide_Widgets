# Prompt for app sessions: make a Visualizer's figures into slide widgets

Paste the text below into the Claude session that builds a Visualizer.

---

Make every figure in this Visualizer a slide widget, following the "Slide widgets" section of `claude/Interactive tools/App Requirements.md` and the steps in `claude/Interactive tools/slide-widgets/README.md`.

The current tools are in the Slide_Widgets repository (`asammoud-RH/Slide_Widgets` on GitHub, or my local copy of it). Use its `widget-kit/` folder, not the older copies in the Claude project.

1. Write `widget-kit/widgets/<topic>-visualizer.json`: one widget for every figure in Learn, Calculator, and any reference pages, with its starting values. If this app already has a list there, update it.
2. Patch the built app: `python3 widget-kit/patch_widgets.py <topic>-visualizer.html widget-kit/widgets/<topic>-visualizer.json`. Do this on every new build.
3. Run `widget-kit/widget_test.py` until it reports 0 failures. Then look at every widget screenshot: nothing cut off, no lesson text, and readable at 1280 × 720.
4. Record the widgets and the test result in this app's section of `widget-kit/WIDGETS.md`.
5. Make the backup slides: `python3 native/make_slides.py <topic>-visualizer.html`, which writes `native/library/<App> - slide widgets.pptx`.
6. Deliver the patched app as usual to the Communication_Networks site. Commit the widget list, the WIDGETS.md entry, and the new deck to Slide_Widgets.

In Slide_Widgets, change only this app's own files. Don't edit guard.js, shell.js, patch_widgets.py, viewer.html, or any other app's files. If the shared code needs a change, describe it and ask me first. The README does not mention widgets.

---

Before sending it:

- Give the session access to Slide_Widgets: connect that folder to the session, or let it attach the GitHub repository.
- Publish the patched app, not just the deck. The add-in's picker finds widgets only in apps on the site that include the widget patch.

# Visualizer Slides: install and use

Visualizer Slides is a free PowerPoint content add-in that shows a live, clickable figure from any Visualizer (or any secure web page) on a slide. You install it yourself, once per computer: no store, no sign-in, no administrator. If your organization has turned web add-ins off, use the native slides in `native/library/` instead; they need nothing installed.

## Check first (one minute)

In PowerPoint, open File, Options, Trust Center, Trust Center Settings, Trusted Add-in Catalogs.
- "Don't allow any web add-ins to start" must be **unticked**, and the Catalog Url box must not be greyed out. If either is not so, your organization has turned add-ins off: use the native slides.

## Install on Windows

PowerPoint for Windows reads add-in files from a folder given as a network path (`\\computer\folder`). Use either way:

- **No new share (if you are an administrator of your computer):** the drive's built-in share. For a folder `D:\Teaching\Repo\Slide_Widgets\addin`, the path is `\\localhost\D$\Teaching\Repo\Slide_Widgets\addin`.
- **Or share the folder:** right-click the `addin` folder, Properties, Sharing, Share, Share. Copy the network path it shows.

Then:
1. In Trusted Add-in Catalogs, paste the path into Catalog Url, choose Add catalog, tick Show in Menu, choose OK twice, and restart PowerPoint.
2. Open a presentation and choose Home, Add-ins, Advanced (in some versions: Insert, My Add-ins). On the Shared Folder tab, choose **Visualizer Slides** and Add.

**PowerPoint for Mac:** copy `addin/manifest.xml` into `~/Library/Containers/com.microsoft.Powerpoint/Data/Documents/wef` (make the `wef` folder if it is missing), restart PowerPoint, then Home, Add-ins.

**PowerPoint on the web:** Home, Add-ins, More Settings, Upload My Add-in, and pick `addin/manifest.xml` (if uploads are allowed).

`addin/manifest-test.xml` (Visualizer Slides, test) shows one published Visualizer directly. It checks that your PowerPoint accepts and runs the add-in before the Slide_Widgets site is published.

Tested on November 23, 2026 with PowerPoint for Microsoft 365 on Windows 11: the `\\localhost\D$` catalog needed no new share and no approval, the test add-in inserted from the Shared Folder tab, and the live figure took clicks and typing both while editing and in Slide Show. A saved example is `tests/Add-in test - Fragmentation.pptx`.

## Put a figure on a slide

1. Insert Visualizer Slides on a slide and drag its frame to the size you want.
2. On **Choose a Visualizer**, pick a Visualizer and a figure, and set any starting values. The preview shows what the slide will show.
3. Choose **Show on this slide**. The choice is saved inside the presentation.
4. **Paste a link** takes a widget link (from a Visualizer's footer: For instructors, slide widget links), a whole Visualizer, or any https page.

While you edit, a thin bar offers Change, Reload, Zoom, and Open in browser. During Slide Show only the figure shows.

## Good to know

- **Mouse wheel:** during Slide Show the wheel moves to the next slide, even over a figure. Scroll a figure with its scroll bar, or make the frame big enough that it needs no scrolling.
- **Presenter View:** its slide thumbnail is a live copy, but it updates a second or two late. Click in the audience view (or use Display Settings, Duplicate Slide Show) when you want to see your clicks right away.
- **Presenter remote:** after you click inside a figure, click once on the slide outside the frame before you press Next, so the keys go back to PowerPoint.
- **Internet:** a live figure needs the internet. For a room without it, use the native slides.
- **People without the add-in** see a still picture of the frame. Put the widget's link in the speaker notes.
- **Reset** in a figure's title bar puts it back to its starting values.

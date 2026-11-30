# Slide widgets: record for every app

How to add widgets to an app: `README.md` in this folder. Each app's widget list (names, lessons, starting values and their defaults) is in `widgets/<topic>-visualizer.json`; each app's widget links page is `<app>.html?widget=list`.

All tests below: `widget_test.py` (every widget at 1280 × 720 and 640 × 360, every starting value, presenter keys, Reset, links page, footer link, normal page unchanged), November 20 to 23, 2026, on the current versions of the seven apps. Patched with `patch_widgets.py` (shell.js as of November 23). Total: 3627 checks, 0 failed. An independent review of the widgets, the add-in, and the widget lists (November 20 to 23) found problems that are fixed. Tall figures scroll at a readable minimum scale (60 percent of the width scale) instead of shrinking; the scale is chosen once and does not jump while a figure animates.

**Total: 147 widgets in 7 apps.**

## Network Layers Visualizer: 11 widgets, 267 checks passed, 0 failed

- **Learn, Lesson 1: One stack, two models (OSI: Open Systems Interconnection; TCP/IP: Transmission Control Protocol/Internet Protocol):** `models`
- **Learn, Lesson 2: Headers on the way down:** `encapsulation`
- **Learn, Lesson 3: Unwrapping on the way up:** `wireshark`, `wireshark-layer`
- **Learn, Lesson 4: What each device rewrites:** `trip`, `trip-fields`
- **Learn, Lesson 5: Where does it really sit?:** `hourglass`
- **Learn, Lesson 6: Troubleshoot layer by layer:** `ladder`
- **Calculator:** `calc-frame`, `calc-protocol`, `calc-device`
- Notes: version 2.4 (November 24, 2026), tested on the newest copy, patched with this folder's `patch_widgets.py`. Each lesson's controls now sit in a panel (`.figctls`) at the top of its figure card, so the lesson widgets keep `#lfig .figctls` instead of `@controls`; each keeps only its figure, its controls, and its color key, so it fills 1280 × 720 readably (layout width 840 for models, encapsulation, wireshark-layer, and hourglass). `calc-frame` also hides its inner title (`#c_figtitle`). The app auto-plays Lessons 2 and 4 once in view, but not in a widget. Widgets show no glossary underlines or popups. The hourglass was redrawn: a symmetric glass with IP alone in the waist. Hourglass is small at 640 × 360. The native deck uses the default states (36 slides).

## Bandwidth and Latency Visualizer: 22 widgets, 635 checks passed, 0 failed

- **Learn, Lesson 1: A bit is a slice of time:** `bits-time`, `bits-wire`, `units`
- **Learn, Lesson 2: Three parts of latency:** `journey`, `journey-time`, `latency-parts`
- **Learn, Lesson 3: Which part dominates?:** `dominates`
- **Learn, Lesson 4: The pipe: delay × bandwidth:** `pipe`
- **Learn, Lesson 5: Bandwidth is not throughput:** `download`, `rate-time`, `throughput`, `time-split`
- **Learn, Lesson 6: Across a switch and a router:** `path`, `path-time`, `ping`
- **Calculator: one link:** `calc-wire`, `calc-time`, `calc-latency`, `calc-pipe`, `calc-throughput`
- **Calculator: a path of links:** `calc-path`, `calc-path-time`
- Notes: version 2.5 (November 24, 2026), tested on the newest copy. Each lesson's controls now sit in a panel (`#lctl`) at the top of its figure card, so the lesson widgets keep `#lctl` instead of `@controls` and `.links`. Every widget hides the linking sentences (`.relates`); `bits-time` and `bits-wire` hide the view switch; `time-split` keeps the bar with its color key (`#l5bar << .subfig`); `path` hides its two stat tiles and `calc-path` its key results (`#p_key`), so the figure and its color key fit 1280 × 720. The app auto-plays its animations, but not in a widget: there the figure waits at t = 0 for Send (or Next moment); after the presenter's first click or key press, a changed option replays it as in the app. Widgets show no glossary popups. path-time and calc-path-time are tall (three link boxes above a time diagram) and scroll at 1280 × 720; small at 640 × 360. The native deck uses the default states (each first-menu choice, or each Next moment for the paced figures).

## Line Encoding Visualizer: 21 widgets, 501 checks passed, 0 failed

Version 1.13 (November 24, 2026: controls sit in a panel on top of each figure, axis names on every figure, a glossary, figures play once by themselves; not in a widget, where each figure waits at its first frame for Play or Step).

- **Learn, Lesson 1: Bits become a signal (NRZ-L: Non-Return to Zero, Level):** `nrzl`
- **Learn, Lesson 2: Long runs, DC (direct current) and baseline wander:** `lost-clock`, `baseline-wander`
- **Learn, Lesson 3: Differential encoding: NRZI (Non-Return to Zero, Invert on ones):** `nrzi`
- **Learn, Lesson 4: Three levels: AMI and Pseudoternary:** `ami`
- **Learn, Lesson 5: Scrambling: B8ZS (Bipolar with 8-Zeros Substitution) and HDB3 (High-Density Bipolar 3-zeros):** `scrambling`
- **Learn, Lesson 6: Manchester and Differential Manchester:** `manchester`
- **Learn, Lesson 7: Block codes: 4B/5B (4 bits sent as 5) with NRZI:** `block-code`
- **Learn, Lesson 8: How each code works:** `step-by-step`
- **Learn, Lesson 9: Every code side by side:** `all-codes`
- **Learn, Lesson 10: Every code at a glance:** `two-codes`, `code-cards`
- **Key ideas: Rates:** `rates`
- **Key ideas: Spectrum and DC:** `spectrum`
- **Key ideas: Noise and errors:** `noise` (the bit error rate curves), `noise-bits` (new: bits sent through that much noise, with the Eb/N0 slider)
- **Real links:** `real-links` (the chain from block code to signal), `real-links-signal` (new: the signal sketch)
- **Calculator:** `calc-signals`, `calc-receiver`, `calc-decoder`
- Notes: the noise figure and the Real links figure were each split in two so every widget fits 1280 × 720 without scrolling. `two-codes` and `code-cards` keep their own cards (their controls moved into them). all-codes (12 rows) and code-cards (12 cards) are small at 1280 × 720. Backup deck rebuilt with `native/states/line-encoding-visualizer.json`, which steps each animated figure to its end so every slide shows the whole signal.

## Modulation Visualizer: 46 widgets, 1026 checks passed, 0 failed

Version 2.1 (November 23, 2026: twelve lessons, spread spectrum added). Tested with this folder's `widget_test.py`; patching with `patch_widgets.py` gives the same file as the app in the repository.

- **Learn, Lesson 1: A carrier and its symbols:** `carrier`, `symbols`, `bits-per-symbol`
- **Learn, Lesson 2: Analog and digital modulation:** `analog`, `analog-digital-noise`, `family`
- **Learn, Lesson 3: ASK (Amplitude Shift Keying) and FSK (Frequency Shift Keying):** `ask-fsk`
- **Learn, Lesson 4: MFSK (Multiple Frequency Shift Keying): more frequencies:** `mfsk`, `mfsk-labels`, `mfsk-bandwidth`
- **Learn, Lesson 5: PSK (Phase Shift Keying) and the constellation diagram:** `bpsk`, `constellation`, `psk`, `roll-off`
- **Learn, Lesson 6: DPSK (Differential Phase Shift Keying): bits in the phase change:** `dpsk-problem`, `dpsk`, `dpsk-error`
- **Learn, Lesson 7: QAM (Quadrature Amplitude Modulation) and noise:** `qam`, `snr`, `noise`, `three-schemes`
- **Learn, Lesson 8: Bit errors and efficiency:** `energy-per-bit`, `ber`, `efficiency`
- **Learn, Lesson 9: OFDM (Orthogonal Frequency-Division Multiplexing): many subcarriers:** `subcarriers`, `orthogonal`, `wifi-channel`
- **Learn, Lesson 10: OFDM: echoes and Wi-Fi rates:** `echoes`, `guard`, `wifi-rates`
- **Learn, Lesson 11: Spread spectrum:** `dsss`, `cdma`, `hopping`, `chirps`
- **Learn, Lesson 12: All schemes side by side:** `compare-ask-fsk`, `compare-psk`, `compare-qam`, `used-amplitude-frequency`, `used-phase`, `used-dense`, `used-other`
- **Real links (reference page):** `real-links` (entries 1 to 4 of a group), `real-links-2` (entries 5 to 8: Cellular, Short range and Internet of Things, Broadcast and satellite), `real-links-3` (entry 9, Short range)
- **Calculator:** `calc-signal`, `calc-noise`
- Notes: no widget scrolls at 1280 × 720 or 640 × 360, all at or above the readable minimum. To fit, some widgets hide what a presenter can say aloud (the repeated figure title, number tiles, status line, the DPSK bits row, two lines of each comparison card, the Real links "Why this one" text, the Calculator notes and rate row); the figure, its controls, and its color key always show. The app has a widget-only style block (`html.vz-w`) that keeps the wide-screen layout in small frames. Lesson 12 cards and uses are split three per widget. Auto-playing signal plots start empty and draw in. Backup deck: `native/library/Modulation Visualizer - slide widgets.pptx` (143 slides, November 24).

## Subnet Visualizer: 14 widgets, 393 checks passed, 0 failed

- **Learn, Lesson 1: Bits and the mask:** `mask`
- **Learn, Lesson 2: Network, broadcast, hosts:** `binary`, `range`
- **Learn, Lesson 3: Same subnet or not?:** `compare`, `compare-line`
- **Learn, Lesson 4: Overlapping subnets:** `overlap`, `overlap-ranges`, `decide`
- **Learn, Lesson 5: One host, two subnets:** `two-subnets`, `two-subnets-decide`, `two-subnets-ranges`
- **Learn, Lesson 6: Join and leave a subnet:** `commands`
- **Calculator:** `calc-bits`, `calc-overlap`
- Updated November 24, 2026 for app version 3.3, where each lesson's controls sit in its figure card (`.figctls`) and the second figures are their own `<details class="card">`. Keeps changed to match (`range`, `compare-line`, `overlap-ranges`, `two-subnets-ranges` keep `.figctls` plus their card; `overlap` and `two-subnets` keep `#pcard`, which now holds the host editor). The app's own CSS (`html.vz-w`) puts the three hosts side by side and hides the "same as the figure above" sentences in widgets. `overlap`, `two-subnets`, `decide`, and `two-subnets-decide` use the 960-pixel layout, and each fits 1280 × 720 whole; `overlap` and `two-subnets` text is small at 640 × 360. The ping replays from the start when a widget opens (app rule), so a picture taken early may show a packet on its way. Native deck rebuilt: 69 slides.

## Fragmentation Visualizer: 12 widgets, 307 checks passed, 0 failed

- **Learn, Lesson 1: What is an MTU (Maximum Transmission Unit)?:** `mtu`
- **Learn, Lesson 2: Cutting a datagram:** `cuts`
- **Learn, Lesson 3: The header fields:** `fields`
- **Learn, Lesson 4: Across an internetwork:** `path`, `path-arrive`
- **Learn, Lesson 5: Reassembly and loss:** `reassembly`
- **Learn, Lesson 6: Avoid it: DF (Don't Fragment) and path MTU discovery:** `pmtud`, `ping-terminal`
- **Calculator:** `calc-path`, `calc-arrive`, `calc-links`, `calc-ping`
- Notes: version 3.0 (November 24, 2026), tested on the newest copy. Controls now sit in a panel on top of each figure, so the Calculator widgets keep `#c_size << .figctls` and their own folded card. `path-arrive` (Lesson 4's fragment cards) and `ping-terminal` (Lesson 6's terminal) are new. The app auto-plays its animations, but not in a widget: there the figure waits at its first frame for Play or Step. `reassembly`, `pmtud`, and `ping-terminal` take `speed` (0 to 4 for ¼× to 4×). The native deck uses `native/states/fragmentation-visualizer.json`, which presses Deliver them all or Run 3 pings at 4× before each picture (run with `--wait 3500`). calc-links is tall and scrolls; calc-ping shows the terminal output (text).

## TCP Visualizer: 25 widgets, 589 checks passed, 0 failed

- **Learn, Lesson 1: A segment and its header:** `header`, `header-capture`
- **Learn, Lesson 2: Opening a connection:** `open-timeline`, `open-states`, `open-capture`
- **Learn, Lesson 3: Numbering every byte:** `bytes-timeline`, `bytes-capture`
- **Learn, Lesson 4: Flow control: the sliding window:** `window-timeline`, `window-buffers`, `window-capture`
- **Learn, Lesson 5: Loss and retransmission:** `loss-timeline`, `loss-gap`, `loss-capture`
- **Learn, Lesson 6: Setting the timer:** `timer`
- **Learn, Lesson 7: Closing and TIME_WAIT:** `close-timeline`, `close-states`, `close-capture`
- **Learn, Lesson 8: The state diagram, step by step:** `state-diagram` (diagram and timeline side by side), `state-path` (the diagram alone, with its path choices), `state-path-timeline` (the timeline alone)
- **Calculator:** `calc-timeline`, `calc-buffers`, `calc-states`, `calc-capture`, `calc-decode`
- Notes (app version 3.0, November 24, 2026): animated widgets start at their first frame and play once (the app's rule); add `&autoplay=0` to a link to show the whole figure without playing. The native deck uses `native/states/tcp-visualizer.json` (each case with `autoplay=0`; the three Lesson 8 widgets step through the connection, 12 slides each). Lesson 3's timeline shows "?" for the numbers its Try it hides (useful for a predict-then-reveal slide). `state-diagram` is small at 1280 × 720; use `state-path` and `state-path-timeline` on slides. Sentences linking a figure to "the timeline above" are hidden in widgets.

## Socket Programming Visualizer: 15 widgets, 323 checks passed, 0 failed

- **Learn, Lesson 1: What the operating system does:** `idea-process`, `idea-kernel`, `idea-descriptors`, `idea-buffers`, `idea-waiting` (the five idea pictures), `run-os` (Counter and Reader, stepped live)
- **Learn, Lesson 2: A socket is an endpoint:** `run-socket`
- **Learn, Lesson 3: socket, bind, listen:** `idea-byte-order` (C only), `run-server`
- **Learn, Lesson 4: connect and accept:** `run-connect`
- **Learn, Lesson 5: Bytes, not messages:** `run-bytes`
- **Learn, Lesson 6: Blocking:** `run-blocking`
- **Learn, Lesson 7: Several clients:** `run-clients`
- **Learn, Lesson 8: Closing and errors:** `run-closing`
- **Calculator:** `calc-sandbox` (link values `design`, `clients`, `slang`, `clang`, `backlog`)
- Notes (November 24, 2026):
  - Every `run-*` widget takes `case` (its lesson's scenario buttons) and `lang=c|py`. `idea-buffers` and `idea-waiting` take `lang` too.
  - The runs are step-through figures: the presenter (or a student) presses Step or Play. They do not play by themselves, and Reset starts the run over.
  - Runs are tall (figure, code, and terminals), so at 1280 × 720 they scroll at a readable size.
  - The hint lines and the "separate example" sentences are hidden in widgets.
  - The native deck uses the automatic states: one slide per case, in the start state. Use the "Open live" link to step through a case in class.

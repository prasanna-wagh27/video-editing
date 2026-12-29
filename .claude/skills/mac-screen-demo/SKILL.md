---
name: mac-screen-demo
description: Make a product demo that looks like a real macOS screen recording of a web app, with smooth cursor, Screen-Studio-like zooms, click and key sounds and subtitles, 16:9 up to 4K. The real app is driven by Playwright, not redrawn. Use when the user wants a software demo, app walkthrough, SaaS screen recording or "make it look like a real Mac recording".
---

# Mac screen-recording demo

- `outgrid/shared/mac.jsx`: wallpaper, menu bar, Chrome window, cursor, zoom camera, subtitle pill. `outgrid/shared/devices.jsx`: iPhone and iPad frames. Fonts in `outgrid/shared/fonts/mac/`.
- `outgrid/shared/mac-rec/`: the recorder. `lib.mjs` is reusable; `scenes.mjs`, `cues.mjs`, `sfx.mjs`, `times.mjs` are the CrusherDesk versions to copy and rewrite. Read its `README.md`.
- The finished example (84 MB) is only on its branch: `git fetch origin claude/modest-einstein-v89vvy && git checkout FETCH_HEAD -- outgrid-reels/reels/crusherdesk-mac-demo`. It arrives under the old folder name; move it to `outgrid/reels/`.

## Steps
1. Copy `mac-rec/` to `reels/<name>/rec/`. Build and serve the app locally.
2. Align the voice (`scripts/align_whisper.py`) so `T('phrase')` finds the second a phrase is spoken.
3. Script each section with mouse and keyboard. `node scenes.mjs dry` checks selectors fast, then record.
4. Capture is a CDP screencast at 2x DPR while the page runs 3.5x slower, so 30 fps is smooth.
5. Compose at 1920x1080 with `mac.jsx`, render with `SCALE=2` for 4K. `scripts/sfx_mix.py` has `click`, `key` and `printer`.

## Rules
- Record the real app. Draw only what it cannot show: a printer, the customer's phone, devices.
- Zoom keys follow the cursor. The cursor is drawn from the log, never recorded.
- Small real details help: typing in the address bar, page load, Wi-Fi off for offline, the download bubble.
- Use demo data. Never record real customer names or numbers.

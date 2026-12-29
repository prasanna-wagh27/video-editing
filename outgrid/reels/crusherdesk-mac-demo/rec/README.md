# Real screen recording of CrusherDesk

The app inside the Mac/Chrome frame is the real CrusherDesk web app, driven by a script.

1. Build the app (repo `crusherdesk`) with a one-line store hook, then revert it:
   ```bash
   cd crusherdesk && echo 'if (typeof window !== "undefined") (window as unknown as { __app: typeof useApp }).__app = useApp;' >> src/lib/store.ts
   pnpm install && npx next build && git checkout src/lib/store.ts
   mkdir -p /tmp/www && cp -r out /tmp/www/demo && cd /tmp/www && python3 -m http.server 4173 &
   ```
   (`basePath` is `/demo`; the hook lets the recorder toggle offline mode / role / GST settings.)
2. Voice timing: `scripts/align_whisper.py` -> `../captions.js`; `times.mjs` looks phrases up (`T('गाडी नंबरचे')`).
3. `node scenes.mjs dry [section…]` checks every interaction quickly (screenshots in the scratchpad);
   `node scenes.mjs [section…]` records `../public/clips/<section>.mp4` + `.json` (cursor/click/key log) and `../sections.json`.
4. `node cues.mjs` -> `../cues.json` (hook/outro cues, camera keys); `node sfx.mjs` -> `../sfx.json` (clicks, keys, accents).

How the capture works (`lib.mjs`): Chromium at 1500x744 CSS px, 2x DPR (`--force-device-scale-factor=2`), CDP screencast
(every painted frame, timestamped). The page runs K=3.5x slower (timers, Date, performance.now, rAF, CSS animations via
`Animation.setPlaybackRate`) so the capture is smooth; frame times are divided by K and encoded to 30 fps CFR.
The cursor is not in the video: it is drawn in Remotion from the log (`shared/mac.jsx` `Cursor`), at full frame rate.

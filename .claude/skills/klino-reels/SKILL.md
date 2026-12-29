---
name: klino-reels
description: Make 9:16 Marathi reels in the three Klino looks, without a browser or GPU. Light UI style (Pillow), "car format" low-poly 3D cafe and street (OpenGL), and flat 2D cartoon with ink outlines (skia). Use for any Klino (klino.in, QR stamp card, Google review tool) video, and for any other brand when the user wants a cartoon or low-poly 3D story reel with step chips, big counters and word-box subtitles.
---

# Klino reels

Work in `klino/`. Read the README of the style you use before writing scenes: it holds the colours, layout numbers, setup and render commands.

| Style | Code | Example | Pick it for |
|---|---|---|---|
| 2D illustration (chosen by the owner on 22 Dec, default) | `klino/style2d/` | `klino/reels/klino-2d/` | character stories; 0.1 s per frame |
| 3D "car format" | `klino/style3d/` | `klino/reels/klino-car/` | camera moving through a small world; 0.6 s per frame |
| Light UI | `klino/style/` | `klino/reels/klino-intro/` | screens, counters, product steps |

## Steps
1. Copy the example reel folder, replace `public/vo.mp3` and `script.txt`.
2. Put the sentences in `SENT` in `align.py` (from `klino-intro`), run it for `timing.json`.
3. Edit `scenes.py`. Cues use `at(sentence, word)`, so a new voice re-times the reel.
4. `python3 main.py stills 3 15 30 45`, look at every shot's busiest frame, then `main.py video`.

## Rules
- **Finish with a cover and a short caption**, without being asked: `out/<name>_cover.jpg` (1080x1920) and `caption.txt` (at most 4 short lines plus 3 to 5 hashtags, never a full breakdown). Full rule: `CLAUDE.md` at the repo root.
- Brand green is `#1FB551`, sampled from the logo. The brand sheet lists other colours; the logo wins.
- Marathi in Mukta, Latin and numbers in Inter Display. Pillow must have RAQM or conjuncts break.
- Subtitle: one line, at most 4 words, active word in a green box. Centre y 1400-1416, nothing important below y 1550.
- Another brand: swap the colour tokens, logo and handle; keep the engine.
- List invented details (bill, cafe name, review text, counts) for the user.

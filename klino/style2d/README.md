# Klino 2D illustration style (style C, v3)

Flat vector cartoon with ink outlines, drawn with skia-python (no browser, no GPU). Prasanna picked this over the 3D options on Dec 22.

- `kit2d.py`: drawing primitives (paths, limbs with outlines), camera with zoom/pan/rotation and parallax per layer, easing, spring and squash helpers, effects (sparkles, bursts, confetti, motion lines, steam), props (cups, coins, notes, stars, Klino standee) and the two sets: cafe inside (`interior_back`, `counter_front`) and street outside (`street`, `facade`, `tree`, `car`, `scooter`).
- `chars2d.py`: front-view barista and customer with a `Pose` (blink, gaze, talking mouth, smile or sad, brows, head tilt, arm angles) and side-view `Walker`s (6 looks) with a walk cycle, cups, fade in/out at the cafe door.
- Overlays (chips, counters, phone screens, stamp card, subtitles, watermark) still come from `../style3d/ui.py`, and sound effects from `../style3d/sfx.py`.

Reel: `reels/klino-2d/` (`python3 main.py stills ...`, `main.py video`, `main.py audio`), about 0.1 s per frame.

Rules: talking mouths follow the voice loudness (`talk()`), so only animate them on the lines a character "says". Keep speech bubbles below the menu board (y > 470). Keep counters clear of the cafe sign by lowering the camera centre on street shots.

---
name: cgi-reel
description: Make a 9:16 reel in the "CGI Reel" style, real-size photoreal 3D scenes in Blender Cycles with fast cuts on the voice, glowing number signs standing inside the scene, money bundles that shrink as costs are taken away, and one calm subtitle strip. Use when the user says "CGI reel", "cgi style", "like the panipuri reel", or wants a realistic 3D business, hisab or street-food reel that is not miniature and not cartoon. First built for Tarun Udyojak; works for other brands with their own name tag.
---

# CGI Reel

Reference: `tarun-udyojak/reels/panipuri-hisab/` (92 s, 43 shots). The owner rejected a cartoon-like and a miniature version, then called this one "very good". Copy that folder to start a new reel.

General Blender, voice and sound rules: `reel-motion-graphics` (§11, §12). Engineering explainers for Prasanna Explains: `prasanna-explains`.

## 1. The style
- **Real size, real place.** A full street, cart, food and shops at true scale. No miniature, no toys, no cartoon, no people.
- **Photo-scanned materials** (worn paint, rust, steel, cloth, wet road) with bevels. Nothing in one flat colour.
- **Real light that tells the time:** morning sun, hard afternoon, warm bulbs in the evening, rain. Bright, rich, high contrast.
- **Camera** at eye level or close to the food, slow move in every shot, blurred background.
- **Fast cuts:** a new shot about every 2 seconds. One shot = one spoken phrase = one idea.
- **Numbers are signs in the scene** (`tag()`): dark plate, glowing rim. Amber = subject, red = cost or problem, green = what is left, blue = the alternative. They pop in just before the word.
- **Money to scale:** one bundle = one fixed amount (₹10,000 in panipuri), and bundles leave the table as costs are named.
- **Subtitles:** one dark strip, centre y about 1412, key word yellow. Never a second caption.
- **Font:** Anek Devanagari. Small brand tag top right; `अंदाजे आकडे` top left while estimated figures show.
- **Sound:** soft real effects under the voice, -14 LUFS.
- **End card:** a two-way question with both choices as chips.

## 2. Files in the reference reel
| File | Role |
|---|---|
| `script.txt`, `audio/vo.mp3` → `align.py` → `timing.py` | word times → `blender/shots.json`, `captions.json`. The shot list with `*key words*` is in `timing.py` |
| `blender/fetch_real.py` | downloads the CC0 scans into `prasanna-explains/kit/ph` (not in git). Run once per machine |
| `blender/world.py`, `props2.py` | street, cart, food; notes, clock, calendar, signs, flame, steam |
| `blender/scenes.py` | one function per shot; `w('word')` = the second a word starts; `FAST` = render every frame |
| `blender/stills.sh <out> <fracs> "<w h spp>" shots…` | small stills, 4 at a time |
| `blender/render_all.sh <work> [shots…]` | resumable render and grade |
| `overlay/render.cjs <outdir> [f0 f1]` | subtitle PNGs |
| `sound.py`, `assemble.sh <clips> <ov> <out.mp4>` | mix and final encode |
| `blender/cover.py`, `cover/shot.cjs`, `caption.txt` | cover and post text |

Uses code from `prasanna-explains/kit` and `tarun-udyojak/reels/jcb-hisab/blender`, and sounds from `jcb-hisab`, `boring-business` and `bhau-kamavar`: keep those folders.

## 3. Order of work
1. `git fetch origin main` and take the voiceover **and script** from `voiceovers/<reel>/`. Fetch again just before the long render: panipuri's voice was corrected on main after work had started, and the reel went out with the earlier line.
2. Word times, then the shot list.
3. Send 3 sample frames of the look and ask before building everything.
4. Stills of every shot at start, middle and end, **with subtitles and name tag on top**. Fix everything now.
5. Render in the background. Make subtitles, sound and cover meanwhile.
6. Check finished clips early, then assemble and check the final file.
7. Deliver MP4, cover and short caption (`CLAUDE.md`).

**Time:** about 7 s per rendered frame on 4 CPU cores (720x1280, 5 samples, two lanes). A 92 s reel took about 5 hours. Say so before starting. A background job stops after 2 hours: delete the newest EXR of each unfinished shot, then run the same command again.

## 4. Mistakes already made
- **Torn signs:** calculated in-between frames break while a sign pops in. `tag()` records its time in `POPS` and those frames are rendered for real.
- **Dark steel plates look like tyres:** stacks use white plates (`pplate`).
- **Sign under the name tag:** keep signs left of or below the top-right tag.
- **Signs cut at the frame edge:** check the first and last frame, the camera moves.
- White dots on steel, dark dots on blurred rims: handled in `grade_r.py` (despeckle, `CLOSE`).
- Two copies of a surface in the same place render black: draw it once.
- Blender text does not shape Devanagari: use the painted signs.

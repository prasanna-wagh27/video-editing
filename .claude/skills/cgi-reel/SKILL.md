---
name: cgi-reel
description: Make a 9:16 reel in the "CGI Reel" style, real-size photoreal 3D scenes in Blender Cycles with fast cuts on the voice, glowing number signs standing inside the scene, money bundles that shrink as costs are taken away, and one calm subtitle strip. Shot sizes follow the subject, from food close-ups to aerial and long shots of cranes, buildings, bridges and factories. Use when the user says "CGI reel", "cgi style", "like the panipuri reel", or wants a realistic 3D business, hisab, street-food, construction, machine or big-project reel that is not miniature and not cartoon. First built for Tarun Udyojak; works for other brands with their own name tag.
---

# CGI Reel

Reference: `tarun-udyojak/reels/panipuri-hisab/` (92 s, 43 shots). The owner rejected a cartoon-like and a miniature version, then called this one "very good". Copy that folder for its tools, **not for its shots**: section 2 decides the camera, light and scene for each new subject.

General Blender, voice and sound rules: `reel-motion-graphics` (§11, §12). Engineering explainers for Prasanna Explains: `prasanna-explains`.

## 1. The style
- **Real size, real place**, at true scale: the street for a food cart, the whole site and skyline for a tower. No miniature, no toys, no cartoon. No people unless the owner asks.
- **Photo-scanned materials** (worn paint, rust, steel, cloth, wet road) with bevels. Nothing in one flat colour.
- **Real light that tells the time:** morning sun, hard afternoon, warm bulbs in the evening, rain. Bright, rich, high contrast.
- **Camera** chosen by the subject (section 2). Every shot has a slow move.
- **Fast cuts:** a new shot about every 2 seconds; a big reveal may hold 3 to 4. One shot = one spoken phrase = one idea.
- **Numbers are signs in the scene** (`tag()`): dark plate, glowing rim. Amber = subject, red = cost or problem, green = what is left, blue = the alternative. They pop in just before the word.
- **Money to scale:** one bundle = one fixed amount (₹10,000 in panipuri), and bundles leave the table as costs are named. Only for reels about money.
- **Subtitles:** one dark strip, centre y about 1412, key word yellow. Never a second caption.
- **Font:** Anek Devanagari. Small brand tag top right; `अंदाजे आकडे` top left while estimated figures show.
- **Sound:** soft real effects under the voice, -14 LUFS.
- **End card:** a two-way question with both choices as chips.

## 2. Fit the style to the subject (do this before modelling)
The style in section 1 stays. The camera, light, scene and scale change with every topic. Do not reuse the panipuri camera by habit.

**Ask first:** how big is the hero, and what would a film crew bring to shoot it: a macro lens, a tripod or a drone?

| Subject | Main shots | Close-ups for |
|---|---|---|
| Food, small shop, product | close and medium at counter height, a few street wides | most of the reel |
| Shop, factory, warehouse, farm | wide of the whole place, medium along the work line, some top views | the product, hands-on parts, money |
| Vehicle, excavator, crane | full machine from a low angle, long shot at work, tracking shot, view from the cabin or the jib tip | hook, rope, gears, hydraulics |
| Building, bridge, metro, dam | aerial orbit, long shot with skyline, top view of the site, crane-up along the floors, low angle looking up, cutaway | rebar, concrete pour, bolts, one joint |
| Road, rail, route, city | high aerial, fly-along, map or terrain view | surface layers, signs |

Rough mix to start from: small subject 70% close and medium, 30% wide. Big subject 60% aerial, long and wide, 25% medium, 15% close. Then let the script decide shot by shot.

**Choose each shot from the phrase:**
- Place, size, "how big", number of floors → aerial or long shot, with something of known size in frame (truck, bus, door, tree).
- How it works, what is inside → cutaway or medium shot with signs.
- One part, one material, one mistake → close-up.
- Height or danger → low angle looking up, or straight down from the top.
- Time passing → the same long shot, the building rising floor by floor.
- Money → table, bundles and signs, or signs over the site itself.
- Never three shots of the same size in a row. Go wide → medium → close, or cut straight from very wide to very close.

**Make big things look big:**
- Real metres. Camera at drone height (40 to 150 m) or at a person's eye height (1.6 m), not at model height.
- **Deep focus.** Strong background blur on a wide shot makes a building look like a toy. Keep blur for close-ups only.
- Thin haze with distance, small details (railings, scaffolding, windows, cables), and layers behind: site, neighbours, city, hills.
- Slow camera. Big machines also move slowly.
- 24 to 35 mm for scale from the ground, 70 mm and longer for a crane against the skyline.
- 9:16 suits tall subjects: put the tower or mast in the upper two thirds and keep the subtitle strip on ground or sky.
- Signs grow with the distance: judge the size on the phone frame, not in metres. The glowing rim can be a pointer to a floor or part.

**Example, construction reel:** aerial of the empty plot → low angle at the piling rig → cutaway of piles in the ground → close-up of rebar → long shot, floors rising in time-lapse → top view with the tower crane turning → medium at the concrete pump → aerial orbit of the finished tower in evening light → end question.

**Pieces already in the repo** (look here first, build only what is missing):
| Need | Where |
|---|---|
| Sky, haze, forest, cars, concrete, asphalt, scanned materials | `prasanna-explains/kit/` (`pe.py`, `real.py`, `cars.py`) |
| Sea, bridge, girders, ships, coast, drone and chase cameras | `prasanna-explains/reels/atal-setu/blender/` (`sea.py`, `valley.py`, `scenes.py`) |
| Piles, drilling, rebar-like and underground cutaways, tunnels | same folder, `under.py`, `tunnels.py` |
| Terrain and map views, highway, hills | `prasanna-explains/reels/missing-link/blender/` |
| Excavator with working arm, soil, digging | `tarun-udyojak/reels/jcb-hisab/blender/` |
| Dump truck, quarry, gravel, pouring | `tarun-udyojak/reels/hyva-hisab/blender/` |
| Factory, godown, shop, tempo | `tarun-udyojak/reels/boring-business/blender/sets.py` |
| Street, cart, food, notes, signs | `tarun-udyojak/reels/panipuri-hisab/blender/` |

There is no tower crane, scaffolding or high-rise under construction in the repo yet: model these from photos of real ones, and show the owner stills of the hero first.

**Shot plan before the render:** write a table with shot, phrase, size (aerial, long, wide, medium, close, cutaway), camera move and light. Count the sizes against the mix above. The sample frames sent to the owner must include the widest shot and one close-up.

## 3. Files in the reference reel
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

## 4. Order of work
1. `git fetch origin main` and take the voiceover **and script** from `voiceovers/<reel>/`. Fetch again just before the long render: panipuri's voice was corrected on main after work had started, and the reel went out with the earlier line.
2. Word times, then the shot plan from section 2.
3. Send 3 sample frames of the look and ask before building everything.
4. Stills of every shot at start, middle and end, **with subtitles and name tag on top**. Fix everything now.
5. Render in the background. Make subtitles, sound and cover meanwhile.
6. Check finished clips early, then assemble and check the final file.
7. Deliver MP4, cover and short caption (`CLAUDE.md`).

**Time:** about 7 s per rendered frame on 4 CPU cores (720x1280, 5 samples, two lanes). A 92 s reel took about 5 hours. Wide outdoor scenes with trees, crowds of cars or haze can be slower: time one frame of the widest shot first. Say so before starting. A background job stops after 2 hours: delete the newest EXR of each unfinished shot, then run the same command again.

## 5. Mistakes already made
- **Torn signs:** calculated in-between frames break while a sign pops in. `tag()` records its time in `POPS` and those frames are rendered for real.
- **Dark steel plates look like tyres:** stacks use white plates (`pplate`).
- **Sign under the name tag:** keep signs left of or below the top-right tag.
- **Signs cut at the frame edge:** check the first and last frame, the camera moves.
- White dots on steel, dark dots on blurred rims: handled in `grade_r.py` (despeckle, `CLOSE`).
- Two copies of a surface in the same place render black: draw it once.
- Blender text does not shape Devanagari: use the painted signs.

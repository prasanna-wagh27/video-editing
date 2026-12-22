# Klino "car format" (3D story reels)

The car format copies the structure of the reference reel Prasanna sent (a red car in a 3D garage, Dec 22): the product's story told inside a small low-poly 3D world, with the camera moving through it, and flat UI laid over the top. For Klino the world is a cafe and its street.

First reel: `reels/klino-car/` (69.8 s, same voiceover and script as `reels/klino-intro/`).

## What makes the format

| Element | Reference | Klino version |
|---|---|---|
| World | 3D garage, red car, lift, street, competitor shop | 3D cafe: counter, espresso machine, cups, shelves, menu board, barista; street with the cafe front (green striped awning, "कॅफे" sign), trees, walking customers |
| Camera | Close-ups that pull back, slow orbits, follows the car | Hook on a coffee cup close-up, pull back, swoop to the QR standee, follow a customer, high wide shot for growth |
| Top chip | Dark pill, small caps ("BEFORE IT BREAKS"), later numbered steps ("1 A QR CODE AT THE COUNTER") | `ui.top_chip(label, num)`: dark pill at y 196-280, green number circle |
| Counters | Big white number + coloured label ("73 DRIVERS WHO COME BACK") | `ui.counter()`: Inter Black with dark outline, green or dark label chip, y 470 |
| Chips on objects | "+ FREE WIPER BLADES" over the car | `ui.chip_at()` projected over people/door with `gl3d.project()` |
| Sub chips | Yellow/dark pill under the subtitle | `sub_chip()` at y 1566 |
| Phone / card | Phone scanning the counter QR, wallet card, orange stamp card | `ui.phone()` screens (scan, stamp card, AI review), `ui.stamp_card()` in Klino green |
| Subtitles | White bold words, active word in a red box, upcoming words dim | `ui.sub_sprite()`: Mukta 800 66 px, active word in a green `#1FB551` box, heavy soft shadow, y 1416 |
| Watermark | none | `ui.watermark()`: small Klino logo + wordmark pill, top-left (y 78-142), on every frame except the brand card |
| Hook | Close-ups that pull back | v2: overhead dive onto latte art, ₹5 coin drops and wobbles on the counter, a 3D stamp card spins in, then coins and notes rain onto the counter while the counter counts up |
| Cuts | Fast whip pans | `whip()`: 0.14 s horizontal smear after each cut, alternating direction |
| Sound | Whooshes, pops | `sfx.py` synthesises whoosh / pop / clink / tick / ding; `main.py audio out/vo_sfx.wav` mixes them quietly under the VO |
| End | Dark screen with particles, "Comment CARD" pill + card, then brand card on off-white | `shot_cta` + `shot_end` with "Comment KLINO" |

## How it renders (no browser needed)

- `gl3d.py`: a tiny OpenGL renderer (moderngl on EGL, Mesa llvmpipe, CPU only). Hemisphere light + sun with a soft shadow map, gloss/fresnel, 4x MSAA. Returns premultiplied RGBA to put over a 2D background (sky gradient with clouds, or cream for indoors).
- `world.py`: the cafe and street built from trimesh primitives, textures drawn with Pillow (planks, awning stripes, sign, menu, Klino QR standee), `Person` with walk cycle, `walk_path()` for timed routes.
- `ui.py`: all 2D overlays, drawn at 2x and reduced, cached.
- `sfx.py`: sound effects made from sine waves and noise, so no sample files or licences are needed.
- A reel folder has `scenes.py` (shots as functions of the VO second), `main.py`, `timing.json`, `script.txt`, `public/vo.mp3`.

About 0.6 s per frame on 4 cores; render in 3 parallel chunks and join (about 15 min for 70 s).

### Setup on a fresh machine

```bash
pip install moderngl trimesh scipy pillow numpy        # Pillow with RAQM for Devanagari
apt-get install libegl1 libegl-mesa0                     # EGL for headless OpenGL (Linux)
```

### Make a new car-format reel

```bash
cp -r reels/klino-car reels/<new>; cd reels/<new>
cp /path/voice.mp3 public/vo.mp3
# timing.json: copy align.py from reels/klino-intro, put the script in SENT, run it
python3 main.py stills 0.5 6.5 12 ...           # stills/sheet.jpg, check every shot's busiest frame
for r in "0 23.3" "23.3 46.6" "46.6 69.8"; do set -- $r; python3 main.py video out/parts/p_$1.mp4 public/vo.mp3 $1 $2 & done; wait
# join parts + mux VO (see the commands in reels/klino-car/README.md)
```

Edit `SHOTS` in `scenes.py`: each shot is `(start, end, fn)`, cues use `at(sentence, word)`. Camera moves are `cam(t, [(time, eye, target, fov), ...])`.

## Rules learned on the first reel

- White subtitles need the heavy shadow: the cafe counter top is near white.
- Keep phones between y 380 and 1340 so the subtitle at 1416 never sits on a white phone screen.
- Draw semi-transparent shapes with `ImageDraw.Draw(im, 'RGBA')`, otherwise they punch holes in the card.
- A closed cylinder hides anything inside it: the coffee surface sits just above the cup's top cap.
- Mukta has no ✓ glyph: use `check=True` on chips instead of typing ✓.
- Keep cars in the lane near the building (z 1.3) unless the camera is high and far; the near lane fills the frame.
- Invented UI details (cafe name "कॅफे", bill ₹140, "10th coffee free", AI review text, counts 3 and 73) are illustrations; list them for Prasanna.

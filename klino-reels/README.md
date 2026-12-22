# Klino Reels (light style)

Python + Pillow + FFmpeg motion-graphics reels for **Klino** (klino.in), the QR digital stamp card and AI Google review tool for cafes. 9:16, 1080x1920, 30 fps, Marathi voiceover with word-by-word subtitles.

![samples](style/samples/01-hook.png)

## Make a new reel

```bash
pip install pillow numpy          # Pillow must have RAQM (libraqm) for Devanagari shaping
cp -r reels/klino-intro reels/<new-reel>
cd reels/<new-reel>
cp /path/to/voice.mp3 public/vo.mp3
# 1. put the script sentences in SENT inside align.py (and script.txt)
python3 align.py                   # writes timing.json (sentence + word times from the VO pauses)
# 2. edit scenes.py: one scene per beat, keyed to sentence/word times with at(k, word)
python3 main.py stills 3 15 30 45  # check frames in stills/
python3 main.py video out/<new-reel>_v1.mp4 public/vo.mp3   # about 1 minute for a 68 s reel
```

`style/samples.py OUTDIR` renders the four style sample screens in `style/samples/`.

## Layout

| Path | What |
|---|---|
| `style/render.py` | Style tokens and drawing kit: background, topbar, chips, counters, pills, shadows, cup, person, QR, phone |
| `style/engine.py` | Animation engine: `El` elements with entries/exits, dynamic elements, subtitle chunking and word-highlight sprites |
| `style/fonts/` | Mukta 500-800 (Devanagari + Latin merged), Inter Display Medium/SemiBold/Bold/Black. Both SIL Open Font License |
| `style/brand/` | Klino circle logo, brand sheet |
| `style/samples/` | The four approved light-style sample screens |
| `reels/klino-intro/` | First reel: `scenes.py`, `main.py`, `align.py`, `timing.json`, `script.txt`, `public/vo.mp3`, `out/klino_reel_v1.mp4` (68 s) |

## Style guide

### Colours

| Token | RGB | Use |
|---|---|---|
| Background | gradient `(250,251,247)` top to `(236,245,239)` bottom | Off-white to mint, faint green glow, slight vignette, fine grain (sigma 1.6) |
| `NAVY` | `(11,22,38)` | All main text, past subtitle words |
| `GREEN` | `(31,181,81)` `#1FB551` | Brand green, sampled from the logo. Active subtitle word, positive pills, stamps |
| `GREEN_D` | `(18,120,58)` | Dark green for text on mint, shadows of green shapes |
| `MINT` | `(190,240,205)` | Soft fills behind green elements |
| `AMBER` | `(255,183,77)` | Warning / problem pills ("खूप कमी", "रिव्ह्यू आलाच नाही") |
| Stars | `(251,188,4)` | Google review stars |
| `RED` | `(229,72,77)` | Crosses on "fake / spam / ban" rows |

The brand sheet lists `#00668E` and `#004038`, but the logo itself is `#1FB551`; the reel uses the logo green.

### Type

- **Marathi**: Mukta. Headlines 800, body 600-700, small labels 500.
- **Latin and numbers**: Inter Display. Big counters Black, wordmark "Klino" Bold, labels SemiBold/Medium.
- Pillow draws at 2x (2160x3840) with `layout_engine=RAQM`, then `reduce(2)` for clean edges. Conjuncts like स्टॅम्प and रिव्ह्यू shape correctly only with RAQM.

### Frame layout (1080x1920)

- **Topbar**: logo circle 76 px at (64,120), "Klino" Inter Bold 34 plus "klino.in" beside it. On every frame.
- **Step chip**: y = 250. White pill, navy outline, optional green number circle ("1 काऊंटरवर QR ठेवा").
- **Content area**: y 330 to 1230. One hero visual per scene, centred, soft drop shadows.
- **Subtitles**: centre y = 1400, above Instagram's caption and buttons area. Nothing important below y ≈ 1550.

### Subtitles

- Mukta 800, size 72, shrinks down to 54 to keep a line inside 960 px. One line only.
- Active word: green `#1FB551` rounded pill (radius 20) with white text and a soft green glow. Spoken words: navy. Upcoming words: navy at alpha 100.
- Per-word padding 14 px, gap 4 px, fixed positions so the line never jumps.
- Chunks break at punctuation, max 4 words and 930 px per chunk, balanced splits, single-word chunks avoided. Glued tokens never split: `न घेता`, `Digital Stamp Card`, `Google Reviews`, `Google Review` (edit `GLUE` in `engine.py`).
- A chunk hides 0.6 s after its last word when the next one is more than 0.9 s away.

### Motion

- Entries: `pop` (ease-out-back), `up`, `slideup`, `left`, `fade`. Exits: `fade`, `right`, `up`, `shrink`. Idle `bob` for floating items.
- Every element of a scene fades out (0.2 s) at the scene end, so cuts stay clean.
- Elements appear within 0.2-0.3 s of a scene start; no scene opens on an empty frame with only the chip.
- Numbers count up (₹0 to ₹1,500, +₹15-20K), charts and bars grow, review text types word by word.

### Timing without a transcript

`align.py` reads the VO loudness every 10 ms, finds pauses (median minus 18 dB, at least 0.10 s), and fits the script's sentence breaks onto those pauses by dynamic programming. Word times inside a sentence are spread by syllable (akshara) count, and comma breaks snap to nearby pauses. Numbers and English words have fixed syllable weights in `SP`. If a subtitle lands early or late, nudge that word in `timing.json` and re-render.

### Encode

Raw RGB frames piped to FFmpeg: libx264, preset slow, CRF 17, yuv420p, 30 fps, AAC 192k, `+faststart`. Output is about 10 MB for 68 s.

## Car format (3D story reels)

`style3d/` holds a second format copied from Prasanna's "car" reference: the story told in a low-poly 3D cafe and street, with step chips, big counters and word-box subtitles on top. Rendered with a small OpenGL renderer (no browser). Guide: `style3d/README.md`. First reel: `reels/klino-car/out/klino_car_v1.mp4`.

## 2D illustration style (v3, chosen)

`style2d/` is the flat vector cartoon style (skia) chosen after comparing toon 3D, soft 3D and 2D stills (`reels/klino-car/options/`). First reel: `reels/klino-2d/out/klino_2d_v3.mp4`. Guide: `style2d/README.md`.

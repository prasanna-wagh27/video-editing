---
name: reel-motion-graphics
description: Build code-driven motion-graphics videos (Instagram Reels, YouTube Shorts, 9:16 or 16:9 explainers) with Remotion + React + FFmpeg, timed to a voiceover, with karaoke captions, highlight pills, app/phone mockups, animated scene cards and Outgrid Labs branding. Use this whenever the user wants to turn a script and/or voiceover (MP3/WAV) into an animated reel or explainer video, recreate a motion-graphics style from reference images or a reference video, make a Hindi/Marathi/Hinglish/Devanagari captioned reel, or mentions Remotion, HyperFrames, "AI video editing workflow", karaoke captions, Outgrid reels, or rendering a video from code, even if they never say "Remotion". Also covers the 3D Blender looks, realistic (jcb-hisab) and "Miniature Dukaan 3D" (मिनिएचर दुकान; the Tarun Udyojak poha पहाट and vadapav चटका reels), including their cover and caption.
---

# Reel Motion Graphics (Remotion + FFmpeg) — Outgrid Labs

This skill makes a finished MP4 from a **script + voiceover + style references**. Every frame is code: each scene is a function of the frame number.

```
inputs → new reel folder → VO timing → storyboard → scenes → QA stills → fix → render → encode → spot-check → deliver
```

## 0. Where things live

The repo has one folder per brand: `outgrid/`, `klino/`, `tarun-udyojak/`, `prasanna-explains/`. This skill works for all of them. The shared code lives in `outgrid/`; the `scripts`, `shared`, `package.json` and `node_modules` of `tarun-udyojak/` and `prasanna-explains/` are links to it. **Run every script from the brand folder the reel belongs to.** Klino has its own Python kits (skill `klino-reels`), Prasanna Explains its own look (skill `prasanna-explains`). The Blender reels named in sections 11 and 12 are in `tarun-udyojak/reels/`.

```
.claude/skills/reel-motion-graphics/     this skill (scripts/ and assets/ are copies of the workspace files)
outgrid/
  package.json                           remotion@4.0.300, @remotion/cli@4.0.300, react@18.3.1, react-dom@18.3.1 (pinned)
  shared/kit.jsx                         brand, fonts, helpers, captions, HUD, transitions, chat mockups, icons, ReelVideo, BrandOutro
  shared/fonts/                          AnekDevanagari.ttf (default), Baloo2.ttf
  shared/brand/outgrid-brand-sheet.png   logo reference (mark + lockups, @outgridlabs)
  shared/templates/starter-reel.jsx      start every new reel from this (uses the kit), light cream style
  shared/lean.jsx                        LEAN style kit (dark, premium): tokens, Glass, Chip, Alert, icons, real logos, TextHook, LeanVideo, LeanOutro
  shared/templates/lean-reel.jsx         starter for the lean style (STYLE=lean scripts/new_reel.sh …)
  shared/logos/                          real logo SVGs (99acres, Excel); reels link it as public/logos
  shared/templates/food-app-reel.jsx     original single-file reel (7 scenes) — scene ideas
  scripts/                               new_reel.sh, vo_pauses.sh, qa_stills.sh, render_encode.sh, find_browser.sh
  ../tarun-udyojak/reels/vadapav-brand/                   newest "Miniature Dukaan 3D" reel: copy it for a new one (§12), not Remotion
  reels/<name>/                          reel.jsx, script.txt, public/vo.mp3, public/fonts -> ../../../shared/fonts, out/*.mp4
```

Finished example: `reels/clinic-whatsapp-ai/` (68 s Marathi reel, 10 scenes + brand outro). Read it and the kit before writing scenes.

| Script | What it does |
|---|---|
| `[STYLE=lean] scripts/new_reel.sh <name> voice.mp3 [script.txt]` | Creates `reels/<name>/` from the starter (lean: dark template + logos link), copies the VO, links fonts, prints VO pauses |
| `scripts/vo_pauses.sh voice.mp3 [noise_dB=-30] [min_pause_s=0.18]` | Speech segments between pauses as `[start, end],` lines |
| `python3 scripts/word_times.py script.txt voice.mp3 > captions.js` | Word-level caption timing (script lines, `*word*` = highlight) from syllable peaks; use for lean reels |
| `scripts/qa_stills.sh reels/<name> '<props>' f1 f2 …` | Renders frames → `reels/<name>/stills/sheet.jpg` |
| `scripts/render_encode.sh reels/<name> <out_name> ['<props>'] [secs…]` | Chunked render (with retries) → VO mux → H.264/AAC faststart → ffprobe + volumedetect → check sheet |
| `scripts/find_browser.sh` | Finds headless Chrome, caches it in `./.browser` (other scripts call it automatically) |

First time on a machine: `cd outgrid && npm i --no-audit --no-fund`.

---

## 1. Collect inputs (ask once, then default)

| Input | Default | Notes |
|---|---|---|
| Script text | — (required) | Save as `reels/<name>/script.txt`. Split into spoken phrases → caption segments. |
| Voiceover audio | none → silent with captions | No VO: time captions at ~2.5 words/s. |
| Style | **lean** (dark, `shared/lean.jsx`) for new reels unless the user asks for the light cream style | Lean = §6.7. |
| Style references | the user's images/video if given | Images: palette, type, card shapes. Video: `ffmpeg -i ref.mp4 -vf "select='gt(scene,0.3)',scale=540:-1" -vsync vfr stills/ref_%02d.jpg` |
| Aspect | 9:16, 1080×1920, 30 fps | All layout numbers assume 1080×1920. |
| Font | **Anek Devanagari for everything** (user's choice), including Latin and the brand lockup | Baloo 2 available via `--props='{"font":"baloo"}'` |
| Branding | **Outgrid Labs** watermark + `@outgridlabs` + brand outro (already in the kit) | Don't invent other brands; client names in mockups are generic ("Your Clinic") unless the user gives one. |
| Third-party brand logos (WhatsApp, 99acres, Excel, Facebook…) | **real logos** (the user asks for them every time) | Sources in §6.4. Never emoji. |

Script hygiene: keep the user's wording. Only change what they ask for; fix obvious typos only.

---

## 2. New reel

```bash
cd outgrid
scripts/new_reel.sh <project-name> /path/to/voice.mp3 /path/to/script.txt
```

Then edit `reels/<project-name>/reel.jsx`. It imports everything shared from `../../shared/kit.jsx`; the reel file holds only SEGS, CUTS/KEYS, project-specific drawings and scenes. Don't fork the kit per reel. If a kit change is needed, make it backward compatible (props with defaults) because every reel imports it.

---

## 3. Fonts

The kit loads fonts with the `FontFace` API inside `delayRender` from the reel's `public/fonts` (symlink to `shared/fonts`), plus a 30 s safety `continueRender` so a stalled fetch can't hang a tab.

| Need | Font | Download (Google Fonts repo, raw GitHub) |
|---|---|---|
| Everything (default) | Anek Devanagari (variable 100–800) | `https://raw.githubusercontent.com/google/fonts/main/ofl/anekdevanagari/AnekDevanagari%5Bwdth%2Cwght%5D.ttf` |
| Round/friendly alt | Baloo 2 (variable 400–800) | `https://raw.githubusercontent.com/google/fonts/main/ofl/baloo2/Baloo2%5Bwght%5D.ttf` |

- Montserrat/Inter have **no Devanagari** (tofu). The user asked for Anek even for the brand wordmark — don't reintroduce Inter.
- Weight **600** for headlines and captions (800 was "too bold"). 700–800 only for small UI labels inside mockups.
- Anek sits high: Latin brand text gets `paddingTop: '0.12em'` (the kit's `BRAND` style); pills/stamps get 4–14 px top padding.
- To offer font choices, render the same frame in each and stitch them.

---

## 4. Voiceover timing (no Whisper needed)

```bash
scripts/vo_pauses.sh reels/<name>/public/vo.mp3
```

1. Split the script at punctuation (`. , ? ! … —`) into clauses.
2. Map segments to clauses by duration vs word count (~2.5–3.5 words/s; a 0.5–0.9 s segment is 2–3 words).
3. More clauses than segments → merge neighbours spoken without a pause. More segments → the narrator paused mid-sentence; split.
4. Counts far off → retune noise (`-35`, `-28`) and min pause (`0.15`–`0.3`). Clinic reel mapped 27/27 at `-30 0.18`.
5. A long first segment holding two clauses: rerun on just that span with `-24 0.06` to find the dip.

Write `SEGS = [[start, end, 'caption with *highlight* words'], …]`. `buildChunks(SEGS)` estimates word times by character length (fine for clean narration; Whisper word timestamps if drift is reported, needs approval for the download). Drop standalone `—` from caption text (it becomes its own "word").

Caption text may differ from audio (e.g. hidden brand names) — tell the user the audio still says it.

---

## 5. Storyboard

Scene table first. **Cut scenes inside VO pauses** (midpoint of the gap between two SEGS):

```js
const KEYS = ['hook', …, 'cta', 'outro'];
const CUTS = [0, 7.9, 14.95, …, OUTRO_AT, OUTRO_AT + 2.4];   // seconds
const SC = scenesFromCuts(KEYS, CUTS);                        // {key: [fromFrame, durFrames]}
```

Inside a scene `F = useCurrentFrame() + from` is the absolute frame, so every cue is in VO seconds: `pop(F, 12.0)`, `rise(F, 9.9)`, `<Hi t={10.05}>`. Re-timing = editing seconds. Animate each beat 0.1–0.3 s **before** its word.

`TOTAL` = last cut in frames. The brand outro starts ~0.45 s after the last spoken word and lasts 2.4 s.

### Scene archetypes (copy from the example reels)

| Archetype | Where | Use for |
|---|---|---|
| Hook: headline + rotated card with highlight + stamp/✕ badge | clinic `Hook`, food `Hook` | Opening claim / "not enough!" |
| Night panel (dark card, clock, moon, stars) + search bar typing + result card + tap ripple | clinic `Night` | "Customer has a problem at 11 PM" |
| Phone chat: messages that grow and scroll, typing dots, AI tag, appointment card + popped-out ticket callout | clinic `ChatSc`, kit `Phone/ChatScreen/Msg/Typing/Divider` | Showing an AI assistant / WhatsApp flow |
| Analog clock + notification banner + walk along a path to a building | clinic `Reminder` | Reminders, "arrived on time" |
| Document + list inside chat | clinic `Rx`, kit `DocCard` | Prescriptions, invoices, reports |
| Calendar flip + "+N days" chip | clinic `Followup` | Time passing |
| Avatar + hearts + 5-star review card | clinic `Review` | Happy customer, reviews |
| Month chips + notification + returning customer | clinic `Recall` | Repeat business, retention |
| Dimmed card vs big highlighted card with icon ring | clinic `Lesson` | "Not X, but Y" insight |
| Contrast skyline vs shops | food `Cities` | "They have it, we don't" |
| Benefit rows → big card with coins | food `Benefits` | Payoffs |
| Objection cards → strike + stamp | food `Objection` | "You'd think it needs X… no!" |
| 3 steps + growth bars + trend line | food `Mvp` | Process / roadmap |
| CTA: yellow comment pill + dark DM pill + `@outgridlabs` pill | clinic `Cta` | Ending ask |
| Brand outro: mark spin-in, "Outgrid Labs", underline, handle, optional CTA chip | kit `BrandOutro` | Always last |

Global overlays (from `ReelVideo`): `Bg` (grid + drifting glows + faint rotating Outgrid mark), `Watermark` (top-left lockup), `Dashes` (one per story scene), `Captions`. `SceneWrap`: push-in (slide up 60 px, 1.05→1) / lift-out (−50 px, →0.96) + slow 1.5% camera drift.

---

## 6. Design rules

### 6.1 Layout (1080×1920)
- Watermark top-left at y≈90 (lockup 48 px); dashes top-right at y≈110 (42 px wide each).
- Scene content in **y 180–1400**. Captions at **y 1430**, 70 px, ≤4 words per chunk.
- Bottom ~400 px and right ~150 px get covered by Reels/Shorts UI — no key content there.
- One `<H>` per line, `whiteSpace: nowrap`; never let Devanagari wrap on its own. Phone chat bubbles also use explicit `<br/>` lines and an explicit row height `h` (≈ 52 + 36 × lines, +26 with the AI tag).

### 6.2 Palette (kit tokens)

| Token | Value | Use |
|---|---|---|
| Background | `#F7F3EA` + `rgba(0,0,0,0.04)` grid + yellow corner glows | always (light theme) |
| `INK` | `#121212` | text |
| `GREY` | `#6b665c` | secondary headlines |
| `CREAM` | `#FFFFFF` + `CARD_SHADOW` | cards |
| `Y` | `#FFC52E` | fills: pills, CTA, highlights |
| `GOLD` | `#D99A00` | yellow as **text or thin strokes** (Y is invisible on cream) |
| `GREEN` `#1FA855`, `RED` `#E5484D` | confirmations, ✕ badges, pain bolts |
| chat bg `#EFE7DC`, outgoing bubble `#D9FDD3` | chat mockups |

Keep a few dark elements for contrast (phone bezel, night panel, dark CTA pill, stamps). Any `H` on them needs an explicit light `color`. Dark theme: swap Bg to `#0c0c0c` and sweep every hard-coded color.

### 6.3 Highlight pills
`<Hi t={sec}>` = yellow pill rotated −2° that **sweeps in like a highlighter** at second `t` (no `t` = static). In captions, consecutive `*highlight*` words share one pill (grouped with `reduce`).

### 6.4 Third-party brands and logos
- Use **real logos**. Glyphs: `npm pack simple-icons@13.21.0` (CC0 paths; WhatsApp, Instagram, Facebook are in `kit.jsx` / `lean.jsx`). Brands missing there (Microsoft apps, Indian brands like 99acres, Blinkit): `gh api -X GET search/code -f q='filename:<brand> extension:svg'`, fetch from raw.githubusercontent.com (jsdelivr / wikimedia are blocked by the proxy), preview on grey with Playwright, prefer the **current** logo version (ask if several exist).
- Save reusable SVGs in `shared/logos/` (lean reels see them as `staticFile('logos/x.svg')`); render white-glyph logos on their brand tile, transparent ones on a white tile.
- Logos are trademarks of their owners: fine to show the tool, never imply endorsement.

### 6.5 Motion vocabulary (kit)
- `io(f, a, b, from, to, easing)` clamped interpolate (expo-out). `rise(F, t)` fade + 40 px slide up. `pop(F, t, damping)` spring 0→1.
- Idle life: bob `Math.sin(F/14)*8`, marching dashes `strokeDashoffset={-F}`, pulse rings `(F % 45)/45`, twinkles, shake `Math.sin(F*0.9)*6`.
- Draw-on lines `pathLength="1" strokeDasharray="1" strokeDashoffset={1-t}`; reveal with `clipPath: inset(0 X% 0 0)`.
- Walk along a quadratic bezier with a small hop `Math.abs(Math.sin(walk*π*5))*14`.
- Typing text: `query.slice(0, Math.floor(io(F, a, b, 0, len, Easing.linear)))` + blinking caret.

### 6.6 Outgrid Labs brand (from `shared/brand/outgrid-brand-sheet.png`)
- Mark = vector `Mark` (chamfered top-left and bottom-right, rounded other corners, rounded-square hole). `Lockup` = mark + thin divider + "Outgrid Labs".
- Every reel: `Watermark` (automatic via `ReelVideo`), `@outgridlabs` pill in the CTA scene, and `BrandOutro` as the last scene (`cta` prop = small reminder chip, e.g. `"WHATSAPP" कमेंट करा`).
- If the user supplies an official SVG/font, replace `MARK_D` / the `BRAND` style in the kit.

---

### 6.7 Lean style (default for new reels): `shared/lean.jsx` + `shared/templates/lean-reel.jsx`
Reference: `reels/realestate-crm` (v1 = the approved hook style). The user called the earlier light reels "too bulky"; lean fixes that.
- **Theme**: `<LeanVideo theme="dark"|"light">`. Light = cream `#F7F3EA` background of the earlier reels with white cards (example: `reels/homerun-startup`); on light use `GOLD_T` instead of `Y` for yellow text/chips. Tokens (TXT, MUTED, LINE, GLASS) are CSS variables, so components work in both.
- **Real photos**: use user-supplied photos (team, product, store) in rounded cards with a slow Ken Burns zoom; stock photo hosts are blocked by the proxy, so ask the user for photos.
- **Look (dark)**: near-black `#0A0A0B` + yellow/blue corner glows + masked 60 px grid; glass cards (`Glass`), status `Chip`s (green/blue/orange/red only for meaning), Outgrid yellow as the single accent. Latin text gets `LAT` (−0.02em). White watermark, thin yellow progress bar on top, dark `LeanOutro` with a `Comment “X”` chip.
- **Pace: one designed screen per spoken phrase** (≈1–3 s each, ~25 screens for a 65 s reel). Fewer, longer scenes read as a slideshow. Every screen keeps moving (push transition + slow camera drift are automatic in `LeanVideo`; add item drops, counters, draw-ons on the word times).
- **Captions must match the voice word by word**: `scripts/get_whisper_model.sh` once (Whisper small from npm, the model hosts are blocked), then `python3 scripts/align_whisper.py reels/<name>/script_hi.txt reels/<name>/public/vo.mp3 > reels/<name>/captions.js` (~7 min). It force-aligns the exact script with Whisper inside the VO's real pauses; stderr lists every word's time. Use those **real word times** for scene cuts and cues (or a REMAP table like `reels/homerun-startup`). Spot-check: grab caption frames at a few word times from the final MP4. Caption weight is medium (500).
- **Check the VO says every script line**: TTS sometimes drops a sentence (HomeRun's VO skipped "या कल्पनेला किती मोठा प्रतिसाद मिळालाय?"). If a line's words collapse into ~0.06 s steps in the report, it isn't in the audio: remove it from the captions and tell the user. Don't speed up / slow down the VO unless asked; if asked, align on the processed file.
- **Check the VO says the script, not more**: TTS VOs sometimes contain extra or reworded sentences (Country Delight's VO had a whole extra passage). If the report squeezes several lines into one pause segment, transcribe that span in short windows (`model.transcribe(..., condition_on_previous_text=False)`), put the VO's actual words in script_hi.txt and re-align. Tell the user which lines differ.
- `scripts/word_times.py` (loudness peaks, no model) is a rough fallback only; it drifted by seconds on HomeRun.
- **Hook = punchy, not flashy**: no white flashes or heavy shakes. Snappy motion synced to the words (items dropping in with a small squash, a counter bump, a spring pop on the twist line) and content on screen at frame 0.
- **One hero visual per scene**: a product UI (dashboard, chat, notifications, report), drawn crisp. Few elements, big type, generous margins.
- **Hook (first scene) = text hook**, via `TextHook`: muted eyebrow + 2–3 huge lines (136 px) revealed on the VO beats, a **real logo inline** in one line, ONE hero visual below (tilted, slides up from frame 0) and ONE red `Alert` chip. **Content on screen at frame 0** (first scene has no fade-in) and **no subtitles during the hook** (`chunks.filter(c => c.a >= s(HOOK_END))`). Do NOT use the fast beat-cut/flash/shake hook unless asked (the user preferred the text hook).
- **No sentence headings after the hook**: subtitles carry the spoken words. On-screen text only for numbers, labels inside UI, keywords, chips, stamps. Never repeat the subtitle line as a heading.
- **Subtitles**: `LeanCaptions`, 64 px white at y 1420, `*word*` glows yellow (no pills).
- Every scene component gets `F` = absolute frame; times in seconds from the VO (`up(F, t)`, `pop(F, t)`).
- Invented UI data (names, localities, counts, prices) must look plausible and be listed for the user to confirm.

### 6.8 Mac screen-recording style
Real product demos that look like a Mac screen recording: use the skill `mac-screen-demo`.

## 7. QA stills before the full render

```bash
scripts/qa_stills.sh reels/<name> '{}' 228 440 728 874 1008 1144 1286 1505 1752 2020
```

Pick the **busiest frame of each scene** (0.3–0.5 s before it ends) and open `reels/<name>/stills/sheet.jpg`. Check: text collisions (pins/stamps/icons over headlines), content in the caption zone (y > 1400), yellow text on cream, Devanagari shaping, caption highlight grouping and wrapping, emoji and ✓/★ glyphs (render on macOS and Linux with Noto Color Emoji / DejaVu), chat bubbles fitting their row `h`. Also check a few mid-scene frames (highlighter sweep half done, chat mid-scroll). Fix → re-render only those frames.

---

## 8. Render, encode, verify

```bash
scripts/render_encode.sh reels/<name> <name>_v1 '{"font":"anek"}' 3 16 26 45
```

1. Renders muted video in 500-frame chunks (`CHUNK=` to change), each retried 3×. A single long render once stalled a headless tab ("delayRender 'fonts' not cleared after 118000 ms") at ~frame 1750 while the same range rendered fine alone — chunking avoids it.
2. Joins chunks, muxes `public/vo.mp3`, encodes `libx264 -crf 18 -preset medium -pix_fmt yuv420p`, `aac 160k`, `+faststart`, padded to the composition length.
3. `ffprobe` (1080×1920, 30 fps, h264 + aac, duration, frame count), `volumedetect` (not silent, max < 0 dB).
4. Check sheet from the **encoded file**: `reels/<name>/stills/check_<out_name>.jpg` — look at it.

~3 min for 70 s on 4 cores. Variants (font/theme) go behind composition props; render each to its own name and **keep earlier versions** in `out/` (e.g. `_v1`, `_v2_inter`).

---

## 9. Gotchas

| Symptom | Cause / fix |
|---|---|
| `No browser found` | `scripts/find_browser.sh`; scripts pass `--browser-executable` |
| `delayRender "fonts"` timeout mid-render | Use the chunked `render_encode.sh` (don't run one long `remotion render`) |
| Devanagari boxes | Wrong font; use Anek / Baloo |
| `Expected ";" but found …` in kit.jsx | A `*/` inside a block comment (e.g. `reels/*/out`) closed it early |
| `X is not defined` after moving code | Missing named import from `remotion` or the kit in `reel.jsx` |
| Multi-word highlight colours one word | `inHi` tracking; strip trailing punctuation before checking closing `*` |
| Separate pills per highlighted word | Group consecutive highlight words (kit `Captions`) |
| Text sits high in pills | Anek/Baloo ride high: add top padding |
| Yellow star/icon disappears | Yellow on yellow; use an `INK` glyph on yellow backgrounds |
| Visual lands late | Move the cue 0.1–0.3 s earlier |
| Scene cut mid-word | Snap the cut into the gap between two SEGS |
| A safety hook blocks `rm` | Don't delete; list leftovers for the user |

---

## 10. Deliver

- **Finish with a cover and a short caption**, without being asked: `out/<name>_cover.jpg` (1080x1920) and `caption.txt` (at most 4 short lines plus 3 to 5 hashtags, never a full breakdown). Full rule: `CLAUDE.md` at the repo root.
- Send the MP4 (file-sending tool if available; otherwise the path). Commit + push `reels/<name>/` (reel.jsx, script.txt, public/vo.mp3, out/*.mp4).
- Report duration, resolution, audio present (volumedetect), what you checked (frames from the encoded file) and what you didn't (playback with sound, sync by ear).
- Scene timeline (scene → time range → what happens) so changes can be requested by scene name.
- Point out invented mockup details (names, times, ratings, review text) and audio/text mismatches.
- Give the one-line re-render command.

### Change requests: quick map

| Request | Where |
|---|---|
| "Text too bold" | `H` / caption `fontWeight` in the kit |
| "Different font" | `FONTS` in the kit + `--props` |
| "Use real logos / remove names" | §6.4, SEGS caption text, headline strings |
| "This appears too early/late" | the seconds in that `pop`/`rise`/`io`/`Hi t=` |
| "New voiceover" | replace `public/vo.mp3`, rerun `vo_pauses.sh`, update SEGS, CUTS, cues |
| "Change the brand look" | `Mark`, `Lockup`, `Watermark`, `BrandOutro` in the kit (affects all reels) |
| "Make a new video" | `scripts/new_reel.sh`, then §4–§8 |

## 11. Realistic 3D look (Blender Cycles, no GPU): copy from `tarun-udyojak/reels/jcb-hisab/`

Use when the user wants *realistic* rather than vector/iso. Everything is code; budget 12-17 s per rendered frame on 4 CPU cores (a 68 s reel is 3-4 h, resumable).

- **Setup:** `pip install bpy opencv-python-headless OpenImageIO opencolorio` (PyPI; blender.org is blocked). Software EEVEE is slower than Cycles here.
- **Models:** machines and props are procedural (`blender/jcb.py`, `env.py`, helpers in `lib.py`). People are Microsoft Rocketbox avatars + clips (MIT) via `people.py`; trees are ez-tree (MIT); textures ambientCG (CC0).
- **Text inside the 3D world:** Blender text does not shape Devanagari. Use `label()` (PIL + raqm texture).
- **Shots:** one function per shot in `scenes.py`, keyed to VO seconds. Stills first: `python3 scenes.py s05 still out.png 16.2 540 32`. Then `render_all.sh <exr_root>` renders every 2nd frame at 720x1280, 8 spp + OIDN with Depth and Vector passes.
- **Post:** `grade.py` rebuilds in-between frames from the exact motion vectors, then bloom, AgX, upscale, rain, grain. Check one odd frame of every shot with fast hands (`... test out.png 7`).
- **Overlay:** `overlay/build.py` writes a transparent HyperFrames composition from `captions.json`; snapshot over stills (`hyperframes snapshot --at ...`), render with `--format png-sequence`. Run long renders as a tracked background task: HyperFrames cancels itself when its parent shell exits. Hind shows Marathi digits as 1,2,3 here; Anek Devanagari shows १,२,३.
- **Sound:** `sound.py` mixes the VO, recorded beds in `audio/` and the synthesized hits; target -14 LUFS, -1.5 dB peak. Then `assemble.sh`.

### 11.1 Second reel in this look: `reels/boring-business/`
- New reel = `blender/shots.json` (cuts, exposure) + `blender/sets.py` (café, store, street, godown, tempo, factory, phone, cages, scale) + `blender/scenes.py` (one function per shot). It imports lib/env/jcb/people from `jcb-hisab/blender`; `grade.py` reads the cuts through the `SHOTS` env variable.
- `scenes.py` `FAST` = shots with small fast objects (hearts, confetti, falling cash, flipping pages): every frame is rendered. `render_all.sh` `X` = short windows of real in-betweens (fast push-ins past thin bars, flicker, driving vehicles). ~1,250 frames at 720×1280, 8 spp ≈ 4.5 h on 4 CPU cores.
- Studio lights must be hidden from glass (`sets.light` turns off glossy/transmission rays) or shop windows show white squares. Interiors need a ceiling even when the roof is rarely in frame.
- Phone screens: `ui/build.mjs` (HTML → Playwright PNG), scrolled by keying the Mapping node. Never draw a real app's logo.

### 11.2 Third reel in this look: `reels/bhau-kamavar/`
- `blender/sets.py` adds: home (day/night), wholesale shop inside + front, grain sacks, wall clock with animated hands, attendance board, ID cards, tearing photo frame, speech bubble + padlock, model house/shop. People: `prep_people2.py` (two staff members, walking and gesture clips).
- `walk()` plays a root-motion clip and moves the parent empty, so bags and boxes follow. `grip()` puts both hands on the sides of a box that rides with the chest; the old `hold()` IK leaves the arms on top of the box. `texting()` puts the phone arm from one clip on a sitting clip.
- `look()` turns the head: every bone under the head needs the same turn, or the lips and jaw stay behind. Zoom into a face at 720 px before starting the full render.
- Walking people close to the camera need every frame rendered (`X` in `render_all.sh`): motion-vector in-betweens leave jagged legs.
- Text labels on objects sit within ~1 mm of the surface, otherwise their shadow looks like doubled letters.
- Casting for Marathi reels: dress people as in everyday Maharashtra. For an older relative use `kaka2` (shirt, trousers, moustache; `prep_kaka2.py`), not `kaka` (long kurta + round cap): the client rejected that look.
- Before the full render, look at 3 crops per shot (start, middle, end) for: people walking through furniture, one person hiding another, props floating off hands.

### 11.3 Fourth reel in this look: `reels/prasanna-bus/`

- **Voice:** ElevenLabs `eleven_v4`, voice "Rutik", two takes; every number checked by Whisper transcription, best take sped up with `atempo=1.06`. `align_map.py` keeps the take's own pause times and divides by that factor. If `elevenlabsusercontent.com` is blocked, the result's `fallback_download_url` (Google Storage) works.
- **Vehicle in `blender/coach.py`:** `bus()` is a full-size three-axle sleeper coach built after a photo the client sent (body lofted from plan outlines; side, front and rear artwork painted as images and projected; no maker's badge; name on all four sides). In `sets.py`, `toy()` is the same model at table size, so table-top shots match the road shots. `roll()` moves it with turning wheels.
- **Sets:** `highway`, `toll`, `yard` (depot), `cabin(empties)` (36 berths: closed glowing curtain = passenger, open lit bed = empty), `berths()` (both decks opened up as a tray with pawns), `routemap`, `month`, `galla`, `wallet`, `calc`.
- **Money piles must be to scale:** one bundle = one fixed amount inside a shot (₹50,000 in the cost split), so the pile left at the end is honest.
- **Speed:** 8 s per 720x1280 frame on the road, 12-15 s at the garden table, 16 s in the cabin (8 samples, 4 cores). Plan about 7 hours. Dusk sets without trees took 5.5 s.
- **Show the hero object before the full render:** the first bus was replaced after the client sent a photo. Send 2-3 stills of the main vehicle or character first.
- **Daylight:** the client wanted "bright sunny": `SUNNY` sky, garden behind the table shots, `"vig": .04` in `shots.json` (the default vignette looks dirty on blue sky), and small translucent cards behind text instead of soft dark smudges.
- Boolean cutters work in world space: build the bus at the origin and move it last, or the wheel arches are cut in the wrong place.
- `from x import *` can overwrite `HERE`, so a reel reads another reel's `shots.json`; stills at two times that look the same are the symptom.
- Look at stills from different times in the shot, not one: poke-through (bed rails through curtains) showed only in some frames.
- Berth lights must sit below the slab of the berth above, otherwise the lower deck stays black.

### 11.4 Fifth reel in this look: `reels/taja-dairy/`

- **"Not miniature":** every set is a real place at real size (farm, dairy room, society gate, doors, kitchen). No table-top models, no toys, wide enough depth of field to read the room.
- **Milk:** Mantaflow does not run in the `bpy` wheel. `prep_splash.py crown|burst` simulates particles and turns them into one mesh per frame (`assets/crown`, `assets/burst`, not in git: run it again before rendering; it can be split with `part/parts`). These shots must be in `FAST`: motion-vector in-betweens cannot follow a mesh that changes every frame.
- **Buffalo:** own sculpt in `prep_buffalo.py`. Check the licence before using a downloaded animal: the Webots cow is for use in Webots only.
- **Interiors:** `sunroom()` hides the ceiling and side walls from shadow and diffuse rays, so sunlight reaches the room. Then use the weaker `ROOM` sun and coloured tiles, or the whites burn out.
- **Black squares or slits** = two parts with faces in the same plane (chiller frame, picture frame, overlapping letters in one text object). Make one part 2-4 mm larger, or split the letters into separate objects.
- **Clear glass objects** (bottles, tumblers): set `view_layer.pass_alpha_threshold = 0` when rendering, otherwise the noisy glass edge writes background vectors and the rebuilt in-between frames show dotted ghosts around the neck. Keep .5 for big window panes. Compare two neighbouring frames at full size, a contact sheet hides it.
- **Fonts:** Hind draws Marathi digits as 1 2 3. In `overlay/build.py` its `unicode-range` leaves out U+0966-096F and ₹, so digits fall through to Anek.
- **Sound without ElevenLabs** (its subscription had an unpaid invoice): `sound.py` makes milk splash, drip, glass clink, camera shutter, laser and birds with numpy, and extends a 60 s track with one beat-matched splice.
- Give ffmpeg one explicit output path. A glob before the output (`out/*.mp4`) can overwrite another video.

## 12. "Miniature Dukaan 3D" (मिनिएचर दुकान) style: copy from `tarun-udyojak/reels/vadapav-brand/`

For **Tarun Udyojak** "if I built a brand for X" reels: a tiny shop, giant food and props on a table top, one idea per shot, 35-38 fast cuts in about 87 s. First reel `poha-brand` (पहाट: indigo + turmeric), second `vadapav-brand` (चटका: chilli red + mirchi green + besan gold). Give each new food its own palette, logo idea and hero props; keep the camera, cutting and subtitle language.

### 12.1 What the owner wants (keep unless told otherwise)
- **Fonts:** Hind + Anek Devanagari only, in subtitles *and* on props. Hind draws १२३ in Latin shapes, so digits always come from Anek (`_digits` in `kit.py`, `unicode-range` in the overlay).
- **Branding:** Tarun Udyojak watermark all through, on many props (counter, box, bag, mug, stamp, bill machine, boards), and an end card.
- **Look:** bevelled geometry, PBR materials, depth of field, rich colour. **No volumetric light of any kind** ("it takes away good colors"); steam is flat cards (`steam()`).
- **Pace:** voice at `TEMPO = 1.20` in `vo_edit.py` with the pauses cut. 1.3 was "a little fast", untouched is "slow".
- **People:** none. **CTA:** ask or follow the script; in चटका the voice stops before it and the end card has no follow/comment text.
- Owner supplies the voice mp3 and script. Never repeat a paid ElevenLabs generation to retry.

### 12.2 Files
| File | Role |
|---|---|
| `align.py` → `vo_edit.py` → `timing.py` | force-align the raw mp3 → cut pauses, speed up, move the word times → `blender/shots.json` + `captions.json`. The script with `s01 … / … *keyword*` marks lives in `timing.py`; run in this order |
| `blender/kit.py` | materials, studio, sky, steam, camera, text and key helpers (imports `jcb-hisab/blender/lib.py`) |
| `blender/props.py` | the food, logo, counter, box, bag, clock, scooter, office towers… |
| `blender/scenes.py` | one function per shot; cues are words: `w('फ्रीमध्ये')`, so a new voice re-times everything |
| `blender/stills.sh`, `sheet.sh` | small stills of every shot, 4 at a time → contact sheet |
| `blender/render_all.sh <work>` | every frame at 720x1280, 5 spp + denoise → EXR → `grade_full.py` → 1080x1920 clips. Resumable |
| `overlay/` | HTML subtitles → transparent PNGs: `node overlay/render.cjs <work>/ov [f0 f1]` |
| `sound.py`, `assemble.sh <work>/clips <work>/ov out/x.mp4` | mix (-14 LUFS, -1.5 dB peak) and final encode |
| `blender/cover.py`, `cover/`, `caption.txt` | reel cover and post text |
| `../poha-brand/blender/retime.py` | small speed change without re-rendering |

### 12.3 Time and order of work
- About 6-10 s per frame on 4 cores, so ~2,600 frames take **about 5.5 h**. Street and office shots are the slowest. Tell the owner this early.
- Get stills of *all* shots right, with subtitles composited, before the full render. Render subtitles and sound first; the render uses all cores.
- A background task stops after 2 h. Restart the same command; first delete the newest EXR of the unfinished shot, it may be cut off.
- To fix part of a shot: delete those EXRs plus `exr/sNN.done` and `clips/sNN.mp4`, then `render_all.sh <work> sNN`. Full EXRs need about 7 GB.
- Check finished clips with their subtitles every couple of hours, not only at the end.

### 12.4 Traps already hit
- Blender text does not shape Devanagari: conjuncts (फ्री) need `stext()`; flat text goes through `paint_png` / `decal`.
- A big 3D word lands behind the subtitle (centre y 1435): place it above y ~1270.
- Subtitle width must be summed from the words; `scrollWidth` misses the left overflow of a centred line.
- Oil turns into pale soup and reds go pink when the lights are strong: lower the light, make the oil metallic gold.
- Crumbs and dust look huge at miniature scale: use tiny sizes. Logos, bags and receipts get cropped: pull the camera back.
- A stamp print needs flat paper and a slightly raised decal. Toppled or landing props sink into the table: check z.

### 12.5 Cover and caption
- Cover: the tiny counter standing on the giant food, disc and rays behind, packaging on both sides. Headline `फक्त <food> विकून / ₹<monthly sale> / महिन्याचा सेल!`. Keep text and name inside y 240-1680 (profile grid) and the shop sign below the headline (y > 700). `python3 blender/cover.py <tmp>/bg.png` (2 min; `540 960 8` for a test) → `cover/bg.jpg` → `node cover/shot.cjs out/<name>_cover.jpg`.
- Caption: **short**, at most 4 lines: hook line, one line of context, one light question from the twist, `अंदाजे आकडे` if figures are estimates, 3 to 5 hashtags. Do not claim anything the reel does not say.

### 12.6 Third reel in this look, a brand collab: `reels/godva-amruttulya/`
- गोडवा अमृततुल्य for मनःशांती चायबार (teal, caramel, brand red; 45 shots, 108 s). Newest version of the kit: copy this one. Props are in `blender/gprops.py`, shared shot helpers in `blender/driver.py`.
- Client material: the logo is a decal on the cup (`on_cup`), real pack artwork on `pouch()`, phone numbers in a WhatsApp panel and on the end card. Keep the client's red for their own shots.
- Liquid splash: run `blender/prep_splash.py` first (its output is not in git).
- Render: 720x1280, 6 spp, about 4.6 s per frame, so 3,242 frames took 4 h in two runs. `blender/allstills.sh` makes stills of all shots in about 90 s; `clipsheet.py` shows finished clips with their subtitles.
- Client versions: `END_V=novo NO_WM=1 node overlay/render.cjs …` (no end tagline, no corner name), `NOVO=1 python3 sound.py` (last voice line cut), `blender/untag_all.sh <work>` (removes the name from props by re-rendering only small patches into the saved EXRs: about 10 min, not hours). Keep the EXRs until the client has approved.

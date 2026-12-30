---
name: prasanna-explains
description: Make 9:16 Marathi 3D engineering explainer reels for Prasanna Explains with Blender Cycles. Realistic photo-scanned materials modelled from photos of the real place, floating black signs, cutaway models, everyday analogies, Prasanna Explains watermarks, a named concept and a debate question at the end. Use for any Prasanna Explains video, for "explain how X was built or works" reels about mega-projects, engineering, tech, money or sports, and for checking a script against the Viral Algorithm playbook.
---

# Prasanna Explains: 3D explainer reels

First reel: `prasanna-explains/reels/nmia-airport/` (Navi Mumbai airport, 100 s, 40 shots). Newer and closer to real life: `prasanna-explains/reels/missing-link/` (Mumbai–Pune Missing Link, 129 s, 41 shots, real photo materials). **Start a new reel from this one** with `kit/new_reel.sh` (section 4). General voice, render and sound rules are in `reel-motion-graphics` (§11 and §12).

## 1. Fixed rules from the owner
- **Font: Anek Devanagari only**: signs, subtitles, chips, end card, Latin text too.
- **Bevelled geometry, PBR materials, depth of field** in every shot. No surface with one flat colour: give it colour variation, roughness variation and a normal or bump map.
- The owner supplies the script and voiceover. Keep the words. Do not generate a paid voice.
- **Materials close to real life.** The owner found the airport reel "not that high quality"; the missing-link look is the minimum now. Before modelling, search photos of the real place and write down shapes, counts and colours.
- **Watermark on every frame:** chip top right, plus a faint "Prasanna Explains" (opacity .44) above the subtitle that changes side per section.
- Photos the owner sends of a real place, or that you find, are modelling references. Do not put third-party photos, airline liveries or logos in the video.
- No real people. No attacks on people or parties. Name on screen: "Prasanna Explains" (ask for the handle, do not invent one).
- **Voice pace = the vadapav reel: about 13.7 characters per second overall.** `vo_edit.py` prints the pace; change `TEMPO` until it matches (1.145 for the first voice). Do this before any rendering, because every shot follows the voice. Missing Link: `TEMPO` 1.14 plus trimmed pauses, 154 s down to 129 s; the owner asked for "a little" more pace.
- **Sound effects stay soft** (the owner found the first mix "too loud and disturbing"): at least 17 dB under the voice, high end cut, no buzzers or risers, whooshes only at the 5 or 6 big story turns, not on every cut. `sound.py` limits this and prints the loudest effect.

## 2. Script check (from the playbook)
Laws: earn the stop, earn the save, respect decay. Before starting, check:
1. **Clear in 2 seconds?** Frame 1 shows the tension (here: a runway turns into a hill, river and swamp).
2. **Worth saving or debating?** One named mental model, one twist, one split of opinion.
3. **No cheap bait?** Challenge an assumption, never a person.
4. **Readable outside the bubble?** One household analogy carries the hard part (wet towel, sponge).

Structure: myth → what was really there → why there → three obstacles → fixes → "the real game" (music stops) → what would have failed → analogy → method → payoff → **"यालाच म्हणतात" + concept name** → proof → debate question → comment.
Archetypes to rotate: reference monograph (saves), live debate stance (replies), insider receipt (shares). Offer three hooks: friction, visual shock, curiosity gap. After posting: stay an hour, answer comments with a follow-up question, try the other hooks as Trial Reels if the 3-second hold is under 75%.

## 3. Look
- Small dark chips at the top on every frame: series on the left, Prasanna Explains on the right.
- Black rounded signs with a coloured rim stand *in* the 3D world and name things. Amber = the subject, red = problem, green = solved, blue = water.
- **Never two captions at once** (owner's rule). One subtitle line at y 1400, 58 px, key words coloured (`HI` in `overlay/data.py`). No big keywords above it. Only the named concept gets big type, and the subtitle hides while it shows. Where a 3D sign already says the whole phrase, drop that subtitle (`SIGN`). Nothing important in the bottom 400 px.
- A new shot every 2 to 5 s. Every shot answers one phrase of the voice.
- Last shot: comment box, then a light blue end card over the running scene.

## 4. Files
Setup once per machine: `pip install bpy opencv-python-headless OpenImageIO opencolorio faster-whisper scipy pillow`, then in `prasanna-explains/`: `python3 kit/fetch_ph.py` and `scripts/get_whisper_model.sh`.
New reel, in `prasanna-explains/`: `kit/new_reel.sh <name> voice.mp3 script.txt`. It copies the tools and the example scenes and prints which files still hold Missing Link content.

| File | Role |
|---|---|
| `prasanna-explains/kit/pe.py` | sky (`skyw`), signs, aircraft, water, rock, concrete, buildings, boulders, spray, dust, camera, keys. Uses `lib.py` and `env.py` from `tarun-udyojak/reels/jcb-hisab` |
| `prasanna-explains/kit/real.py`, `cars.py`, `fetch_ph.py` | realistic kit: photo-scanned materials and real skies (Poly Haven, CC0), forest, haze, cars and trucks. Run `python3 fetch_ph.py` once; downloads go to `kit/ph/` (not in git) |
| `align.py` → `vo_edit.py` → `timing.py` | raw word times → pauses trimmed and voice sped up → word times → `blender/shots.json`, `captions.json`. `tm(line, 'word')` gives the second a word starts |
| `blender/sets.py`, `blender/scenes.py` | the places; one function per shot, `FAST` = every frame rendered |
| `blender/stills.sh <work> <sheet.jpg> "%.1,%.9" s01 …` | contact sheet, 4 at a time |
| `blender/render_all.sh <work> [shots]` | resumable render + grade to 1080x1920 clips |
| `overlay/data.py` → `overlay/render.cjs <work>/ov [f0 f1]` | subtitles, concept name, chips, end card as transparent PNGs |
| `sound.py`, `assemble.sh <work> out.mp4` | mix at -14 LUFS, final encode |
| `kit/clips.sh <work> sheet.jpg s01 s02 …` | contact sheet of finished clips; two neighbouring frames per clip show smears |
| `kit/check.py reels/<name> <sheet-prefix>` | final check: size, length, loudness, decode, cover, caption, and sheets with one frame per subtitle |
| `blender/cover.py` → `cover/bg.jpg` → `cover/shot.cjs out/x_cover.jpg`, `caption.txt` | cover (text inside y 240-1680) and post text |

## 5. Order of work
1. Check the script's facts (web search, keep the links) and collect photo references.
2. Voice times → shot list.
3. Stills of all shots (start, middle, end). Go through the list below **now**: a mistake found after the render costs hours.
4. Stills with the overlay at full size: does a subtitle or watermark sit on a 3D sign? Move the subtitle with `UP` in `overlay/index.html`.
5. Render in the background, two lanes with different shots. Overlay and sound meanwhile.
6. `kit/clips.sh` as clips finish → `assemble.sh` → `kit/check.py`, and look at every sheet it writes.
7. Commit, push, send video and cover, write the caption in chat. Say what is simplified and link the sources of the figures.

**Still check, every shot:**
- Traffic keeps **left** (India), also in plan views and on both bridges; no car drives through another.
- Nothing too close to the lens; no terrain through a road; nothing floating.
- Ground near the camera: small texture scale plus real grass blades (`turf()` in `blender/sets2.py`). A large scale looks like veins.
- Smoke has no black core, water does not look like bubbles.

**Time:** rendered frames × about 10 s on 4 CPU cores (720x1280, 4 samples, both lanes together). `FAST` shots render every frame, the others every second one. Work this out from `shots.json` and tell the owner before the long render, with an update when it changes. A background job stops after 2 h: run the same command again, finished frames are kept. To redo a shot, delete `clips/sNN.mp4` and `exr/sNN.done`.
**Disk:** EXR frames are large. `render_all.sh` deletes them after grading and stops when under 1.5 GB is free. Delete only files this job made.

**Finish with a cover and a short caption**, without being asked: `out/<name>_cover.jpg` (1080x1920) and `caption.txt` (at most 4 short lines plus 3 to 5 hashtags, never a full breakdown). Full rule: `CLAUDE.md` at the repo root.

## 6. Lessons
- Blender text does not shape Devanagari; signs are PIL + raqm textures on bevelled plates.
- Lines clip tall matras (र्षं, टॉ): give the reveal mask 40 px of extra top padding.
- Sets need something behind them: water, then hills, then a far blurred city. A table edge or empty floor reads as a brown band.
- Do not fake runway light pools with spot lights, they burn out; emissive bulbs are enough.
- Shots with falling water, blasts or rocks go in `FAST`; motion-vector in-betweens smear them.
- `from x import *` skips names that start with `_`.
- After changing the drawing code of a cached texture in `kit/tex`, delete that file.
- Say what is simplified: the airport model is not to scale and the hill is exaggerated.
- Realistic look (missing-link): search photos of the real place first, note the shapes (pylon legs, portal, rock colour), then model. Daylight HDRI plus sun plus thin haze does more than extra samples; 4 samples with the denoiser was enough outdoors.
- Thin repeating things (bridge cables, fan blades, light streaks) also go in `FAST`: in-betweens smear them into white blotches.
- `blender/dem.npz` in missing-link is the real terrain of the Mumbai–Pune area; heights are exaggerated on the map.
- Smoke and haze puffs turn into a hard black blob when `transparent_max_bounces` is low: use 200 in those shots.
- Dripping water: thin falling streaks with small splashes (`leak()` in `blender/scenes.py`), not spheres.
- A background job that is killed can leave the newest EXR cut short; `render_all.sh` deletes it before going on.
- Encode at `-maxrate 5.4M`: 129 s came to 92 MB. GitHub refuses files of 100 MB or more, so lower it for longer reels.
- Sea, coast and bridge kit (atal-setu): import `reels/atal-setu/blender/sea.py` and `under.py`. `sea()` is a flat plane with drifting wave bump: aerials cost 4 to 7 s a frame. Rendered at 4 samples; the denoiser cleans the glitter.
- Aerials look like drone footage with sun at 30 to 36 degrees from the side, `HZ()` haze about 11 km (signs are exempt), whitecaps kept rare. Too much haze or whitecaps looked fake first.
- Low sun: `sunset(th)` turns the sky so the sun stands at angle th from +x. Use it with the camera facing the sun; facing away the same sky is flat.
- Big floating signs must not cast shadows (they darkened the bridge); `HZ()` switches that off above 60 m.
- Mesh faces with their own UVs must be wound upwards, or the cleanup flips them and the UVs scramble (foam looked like sticks).
- Big concept words need the dark band behind them (`#kb` in the overlay) on pale sea or sky.
- To loop a reel, the last shot ends on the first shot's camera and set, with wave time and boats anchored to the last frame.

**Sky flicker (found on atal-setu):** `grade.py` can guess the sky's movement wrongly, so clouds jump in every second frame. Still sheets do not show it: always look at 9 consecutive frames of shots with a lot of sky. Repair with `SHOTS=<reel>/blender/shots.json python3 kit/steady.py <work> <shots>` (writes `fixed/`, which atal-setu's `assemble.sh` prefers over `clips/`). For big things that drop in fast or move past the camera, first render the real in-between frames: `scenes.py <shot> render <work>/exr/<shot> 720 1280 4 <first> <last> 2` with an even first frame.

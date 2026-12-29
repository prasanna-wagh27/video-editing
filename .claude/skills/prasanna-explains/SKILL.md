---
name: prasanna-explains
description: Make 9:16 Marathi 3D engineering explainer reels for Prasanna Explains with Blender Cycles. Dusk 3D world, floating black signs, cutaway models, everyday analogies, a named concept and a debate question at the end. Use for any Prasanna Explains video, for "explain how X was built or works" reels about mega-projects, engineering, tech, money or sports, and for checking a script against the Viral Algorithm playbook.
---

# Prasanna Explains: 3D explainer reels

First reel: `prasanna-explains/reels/nmia-airport/` (Navi Mumbai airport, 100 s, 40 shots). Newer and closer to real life: `prasanna-explains/reels/missing-link/` (Mumbai–Pune Missing Link, 129 s, 41 shots, real photo materials). **Copy this one for a new reel.** General voice, render and sound rules are in `reel-motion-graphics` (§11 and §12).

## 1. Fixed rules from the owner
- **Font: Anek Devanagari only**: signs, subtitles, chips, end card, Latin text too.
- **Bevelled geometry, PBR materials, depth of field** in every shot. No surface with one flat colour: give it colour variation, roughness variation and a normal or bump map.
- The owner supplies the script and voiceover. Keep the words. Do not generate a paid voice.
- Photos the owner sends of a real place are modelling references. Do not put third-party photos, airline liveries or logos in the video.
- No real people. No attacks on people or parties. Name on screen: "Prasanna Explains" (ask for the handle, do not invent one).
- **Voice pace = the vadapav reel: about 13.7 characters per second overall.** `vo_edit.py` prints the pace; change `TEMPO` until it matches (1.145 for the first voice). Do this before any rendering, because every shot follows the voice.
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
| `blender/cover.py` → `cover/bg.jpg` → `cover/shot.cjs out/x_cover.jpg`, `caption.txt` | cover (text inside y 240-1680) and post text |

## 5. Order of work
Voice times → shot list → stills of all shots (start, middle, end) → stills with overlay at full size → render in the background → overlay and sound meanwhile → assemble → look at frames of the encoded file. About 5 to 6 s per 720x1280 frame at 6 samples on 4 CPU cores. A background job stops after 2 h: run the same command again.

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
- Watermark: chip top right plus a faint "Prasanna Explains" above the subtitle that changes side per section.

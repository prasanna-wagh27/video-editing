---
name: youtube-explainer
description: Make long 16:9 YouTube explainer videos (3 to 15 minutes) from a script and voiceover with Remotion, in a Vox-like editing style. Real photos and logos, colour-blocked backdrops, paper clippings, counters and timelines, a sound effect on every event, ducked music, chapters and an .srt file. First built for Tarun Udyojak. Use when the user asks for a YouTube video, a long explainer, a business breakdown video, or a 16:9 Marathi video.
---

# YouTube explainer (16:9)

Work in `tarun-udyojak/youtube/`. Its `README.md` has the brand rules, editing rules, commands and a scene table of a finished 4:27 video. Read it first.

## Steps
1. `mkdir -p videos/<v>/public` and link `fonts` and `sfx` as the README shows. Copy the VO to `public/vo.mp3`, the text to `script.txt`.
2. `python3 scripts/align_vo.py` writes `timing.json` from the pauses (`align_vo2.py` is the later version; read its header).
3. Write `video.jsx` with `shared/kit.jsx` and `shared/vox.jsx`. Tie cues to words: `WT(18, 'लाईटचे')`.
4. Photos and logos: `scripts/fetch_media.py search|get|icon`. Every file goes in `credits.md`.
5. `scripts/stills.sh` for checks, `scripts/make_music.py`, then `scripts/render.sh` (about 25 min for 4.5 min of video on 4 cores), `scripts/make_srt.py` for captions.

## Rules
- The voice says the sentence; the screen shows a picture, a number or 1-5 keywords. No burned-in subtitles.
- Rotate backdrops: dark, paper, full brand colour, full photo. One accent colour per scene.
- Use only images that need no credit (CC0, public domain, Unsplash License). A logo only names the company, never suggests endorsement.
- A sound effect on every visual event, kept under the voice (0.3-0.6).
- GitHub refuses files over 100 MB: commit a lighter copy (`CRF=23`), keep the master for upload.
- Another brand: change the tokens and chrome in `shared/kit.jsx` through props, not a fork.

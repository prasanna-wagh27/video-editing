---
name: travel-map-video
description: Make a 9:16 animated 3D map video with a real satellite globe, terrain, routes drawn by a toy car or train, city labels, an odometer and milestone markers (three.js). Use for travel timelines, trip recaps, route or infrastructure maps (highways, rail, metro, airports), or any "show it on a 3D map" shot, also as an insert inside another reel.
---

# 3D map video

Code is in `code/`; read `code/README.md`. Copy the folder into the brand folder first (`<brand>/reels/<name>/map/`), so tiles and output stay out of the skill.

1. `patch.py`: set `P` (name, lon/lat box, zoom levels) and download imagery and elevation. `bake.py` bakes light, shadow and ocean; `sea.py` makes sea masks.
2. `rail.py` gives rail lines. Roads come from OSRM; write a small `routes.py` for the trip.
3. Write `www/timeline.js` (legs, dates, milestones, labels, camera keys). It is not in git because the first one held personal data. `www/main.js` shows the fields it reads; `window.frame(t)` draws second `t`.
4. `node shot.js out 1 <secs>` for stills, `range:a:b:30:0:4` for frames.

## Rules
- **Finish with a cover and a short caption**, without being asked: `out/<name>_cover.jpg` (1080x1920) and `caption.txt` (at most 4 short lines plus 3 to 5 hashtags, never a full breakdown). Full rule: `CLAUDE.md` at the repo root.
- Hosts needed: `gibs.earthdata.nasa.gov`, `tiles.maps.eox.at`, `s3.amazonaws.com`. If the network blocks them, say so.
- Credit in the caption: Sentinel-2 cloudless by EOX (CC BY 4.0), OpenStreetMap contributors, and the music.
- The repo is public. Never commit a Google Timeline export, dates or home addresses.
- India's borders on a map are sensitive: check them against the Survey of India outline before publishing.

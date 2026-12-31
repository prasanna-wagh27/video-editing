# मुंबई आणि समुद्र (how seven islands became Mumbai)
3 min, 9:16, 51 shots. Voice: Prasanna (ElevenLabs), 1.10x. Voiceover copy: `voiceovers/mumbai-samudra/`.

Order: `vo_edit.py` → `timing.py` → `blender/fetch.py` (extra CC0 scans) → `blender/stills.sh` → `blender/render_all.sh <work>` → `overlay/data.py`, `node overlay/render.cjs <work>/ov` → `sound.py` → `assemble.sh <work> out/mumbai-samudra.mp4`. Cover: `blender/cover.py`, `cover/shot.cjs`.
- `blender/shots.py`: all shots. `scenes.py`: Marine Drive, the 1784 wall with moving swell, the islands map. `city.py`: real city from map data.
- Text: Anek Devanagari 400/500 for context words, 800 in colour for key words.
- `shots.py` writes `cam.json` (exact camera rotation) beside the EXRs, `grade.py` uses it for the sky. Without it the clouds jumped every second frame, because moving water misled the guess.
- `blender/geo/`: buildings, roads and water from OpenStreetMap (ODbL, credit "© OpenStreetMap contributors"); island outlines from the 1843 Murphy map (public domain; outline drawing CC BY-SA 3.0, Wikimedia Commons); far hills from open elevation tiles.
- Simplified: most building heights are estimated, hills on the islands map are 3x higher, the wall, the gate cutaway, the quarry and the plate model are reconstructions, not to scale.

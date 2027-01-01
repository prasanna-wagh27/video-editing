# Panshet dam reel (1961)

- Terrain: real heights (AWS Terrain Tiles) and Sentinel-2 cloudless 2016 by EOX (CC BY 4.0, contains modified Copernicus data); the credit is on screen in shot s38. Fetch again with `python3 blender/geo_fetch.py`, plus `python3 ../../kit/fetch_ph.py` for the scanned materials.
- Places: `blender/geo.py` (Panshet valley and dam), `khad.py` (Khadakwasla), `pune.py` (Pune 1961 and today), `extra.py` (cutaway, sand castle, map, dominoes), `water.py`, `figures.py`; shots in `scenes.py`.
- Simplified: no drawings of the 1961 site were used. The cutaway, the tunnel position, the crack, the breach shape and speed, the Khadakwasla wall details and old Pune are illustrations. Map heights are exaggerated. Varasgaon lake is left out because it was built later.
- Rebuild: `timing.py`, `overlay/data.py`, `blender/render_all.sh <work>`, `overlay/render.cjs <work>/ov`, `sound.py`, `assemble.sh <work> out/panshet-dharan.mp4`, `kit/check.py`.

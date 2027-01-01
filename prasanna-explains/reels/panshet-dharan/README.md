# Panshet dam reel (1961)

- Terrain: real heights (AWS Terrain Tiles) and Sentinel-2 cloudless 2016 by EOX (CC BY 4.0, contains modified Copernicus data); the credit is on screen in shot s38. Fetch again with `python3 blender/geo_fetch.py`, plus `python3 ../../kit/fetch_ph.py` for the scanned materials.
- Places: `blender/geo.py` (Panshet valley and dam), `khad.py` (Khadakwasla), `pune.py` (Pune 1961 and today), `extra.py` (cutaway, sand castle, map, dominoes), `water.py`, `figures.py`; shots in `scenes.py`.
- Simplified: no drawings of the 1961 site were used. The cutaway, the tunnel position, the crack, the breach shape and speed, the Khadakwasla wall details and old Pune are illustrations. Map heights are exaggerated. Varasgaon lake is left out because it was built later.
- Rebuild: `timing.py`, `overlay/data.py`, `blender/render_all.sh <work>`, `overlay/render.cjs <work>/ov`, `sound.py`, `assemble.sh <work> out/panshet-dharan.mp4`, `kit/check.py`.

Small colour matches made on finished clips with ffmpeg `eq` (repeat them after a fresh render):
s26, s29, s30 `gamma=0.84:contrast=1.06:saturation=1.10`; s22 `gamma=1.28:saturation=1.1`;
s31 `gamma=0.90:contrast=1.07:saturation=1.1`; s38 `gamma=0.84:contrast=1.14:saturation=1.3`.

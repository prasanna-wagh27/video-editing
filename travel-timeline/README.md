# Travel timeline (3D map video)

1080x1920 animated map: a real globe with satellite terrain, routes drawn by a toy car and train, odometer and milestone markers.

- `www/timeline.js` (not committed, personal): the edit. Legs, dates, milestones, labels and camera keyframes.
- `www/main.js`: three.js renderer; `window.frame(t)` returns the frame at `t` seconds.
- `patch.py` / `bake.py`: download imagery and elevation for a patch (W, A, B, C, D), bake light, shadow and ocean.
- `sea.py`: sea masks from OSM and Natural Earth coastlines.
- `music.py`: cuts the music to the edit ("Inspired" by Kevin MacLeod, incompetech.com, CC BY 4.0).
- `rail.py` / `routes.py` (`routes.py` not committed, personal): rail lines (Natural Earth) and roads (OSRM), routed between town centres.
- `shot.js`: stills, or a frame range (`node shot.js out 1 range:25.2:41.2:30:0:4`).

The raw Google Timeline export is never stored here.

Imagery: NASA Blue Marble; Sentinel-2 cloudless 2016 by EOX (CC BY 4.0). Elevation: AWS Terrain Tiles. Roads: OpenStreetMap contributors.

"""exact camera of every frame of a shot -> cams/<shot>.json (rotation, lens); the grader uses it to move the sky in calculated frames. usage: python3 cams.py s01 s02 ..."""
import json, sys, os; from scenes import *; import scenes as Q
for n in sys.argv[1:]:
    a, b = Q.make(n); s = C.scene; c = s.camera; os.makedirs(os.path.dirname(os.path.abspath(__file__))+'/cams', exist_ok=True); D = []
    for f in range(1, int(math.ceil((b-a)*30))+4): s.frame_set(f); g = c.evaluated_get(C.evaluated_depsgraph_get()); D.append([list(r) for r in g.matrix_world.to_3x3().normalized()]+[g.data.lens, g.data.sensor_height, g.data.sensor_width, g.data.sensor_fit])
    json.dump(D, open(os.path.dirname(os.path.abspath(__file__))+f'/cams/{n}.json', 'w')); print(n, len(D), flush=True)

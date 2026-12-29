"""reel cover still. usage: python3 cover.py <out.png> [w h spp]"""
import scenes as S
from scenes import *
out = sys.argv[1]; w, h, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (405, 720, 24)
S.T0 = 0; J.T0 = 0; reset(); setup(); C.scene.cycles.max_bounces = 5
desk('shed', w=2.1, warm=7); P(HERO, 'm_sit_table_gestic_thoughtful', (.02,.98,-.78), 0, 1, 44)
e, L, R = torn((0,-.065,.030), .03); e.scale = (1.70,)*3; e.rotation_euler = (.16,0,.03); L.location.x = -.030; R.location.x = .030; L.rotation_euler = (0,.05,.12); R.rotation_euler = (0,-.05,-.14)
for k, x, y, r, s in (('red',-.37,.24,.25,1.2),('yel',-.50,.40,.35,1.2),('brn',.38,.25,-.28,1.2),('yel',.51,.41,-.35,1.2)): pouch(k, (x,y,0), r, None, s)
light('AREA', (-1.1,-1.1,1.35), 62, '#ffe2bd', .8, (0,.8,.45)); light('AREA', (1.5,1.9,1.3), 90, '#ffd9a8', .7, (0,.9,.45)); light('AREA', (0,-1.2,1.5), 9, '#fff3e2', .7, (0,-.1,0))
camera([(1, (0,-1.42,.74), (0,.30,.352))], 38.5, 2.6, fo(0,.30,.3)); s = C.scene; s.frame_set(1); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; s.render.filepath = out; bpy.ops.render.render(write_still=True)

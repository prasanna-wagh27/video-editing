"""reel cover still: Rohit behind a table, the day's cash on one side, the owner's share on the other. python3 cover.py <out.png> [w h spp]"""
import scenes as S
from scenes import *
out = os.path.abspath(sys.argv[1]); w, h, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (432, 768, 16)
S.T0 = 0; J.T0 = 0; reset(); setup(); C.scene.cycles.max_bounces = 5
desk(DUSK, night=True, w=2.1, warm=6); P(HERO, 'm_sit_table_gestic_thoughtful', (.02,.98,-.78), 0, 1, 44); r = np.random.default_rng(3)
for cx, cy, nx, ny, nz in ((-.40,.26,3,3,17), (-.36,.03,3,2,9), (-.30,-.12,2,1,4)): pallet(nx, ny, nz, (cx,cy,0), 1.12, int(r.integers(99)))
for x, y, z, q in ((-.40,.27,.44,.35), (-.30,.05,.236,-.3), (-.10,-.15,0,.5), (-.42,-.24,0,-.25), (-.24,-.29,0,.2)): env.bundle((x,y,z), q, None, 1.12)
[env.bundle((.31+r.normal(0,.003),-.14,k*.0257), .12+r.normal(0,.03), None, 1.12) for k in range(1)]
light('AREA', (-1.1,-1.1,1.35), 50, '#ffe2bd', .8, (0,.8,.45)); light('AREA', (1.5,1.9,1.3), 55, '#ffc79a', .7, (0,.9,.45)); light('AREA', (0,-1.2,1.5), 12, '#fff3e2', .7, (0,-.1,0)); light('AREA', (.35,-.75,.85), 17, '#fff1e4', .45, (.02,.85,.50))
g = gun((.10,.13,.026), (PI/2,0,.22), None, '#1f8a3c'); hose([(.385,.034,.026),(.45,.028,.022),(.56,.06,.018),(.90,.18,.018)], '#141414')
camera([(1, (0,-1.62,.80), (0,.30,.475))], 38.5, 2.8, fo(0,.30,.3)); s = C.scene; s.frame_set(1); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; s.render.filepath = out; bpy.ops.render.render(write_still=True); print('ok')

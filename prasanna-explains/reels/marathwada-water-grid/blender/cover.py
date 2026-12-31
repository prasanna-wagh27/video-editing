"""reel cover background: a spilling dam above, the grid pipe in the cut ground below. python3 cover.py <out.png> [w h spp]"""
import scenes as Q, sys, os; from scenes import *
def cover(a, b):
    day(k=1.3, sun=(42,150), e=6.4); prof = lambda x: nz(x, np.asarray(x)*0, 40, 4, 5)*.8; cutface(prof, (-160,160), -150, [], 0, -13, 2.0); cutland(prof, farm(.55, .5), 160, 2400, 2.0); mesas(2600, 4, 90)
    for i in range(-5, 6):
        x = i*BP; clone(('bay',), bay_build, (x,58,0)); g = clone(('gate', STEEL), gate_build(STEEL), (x,50,15.5))
        if abs(i) < 4: g.rotation_euler = (.26,0,0); n0 = set(D().objects); nappe(x, (a, b), i+4); [setattr(o, 'location', (o.location[0], 58, 0)) for o in set(D().objects)-n0 if o.name.startswith('np')]
    q = np.random.default_rng(8); mist([(q.uniform(-50, 50), q.uniform(16, 32), q.uniform(1, 5)) for _ in range(26)], (a, b), (8, 15), .22); lake((a, b), (-160,160,3,34), .9, .5, '#3a6a70', '#6f8580', .5)
    R = 4.6; [pipe((x,-.4,-19), 0, 11.02, R) for x in np.arange(-77, 78, 11.0)]; chevrons([(-77,-R-1.2,-19),(77,-R-1.2,-19)], a, b, 10, 10, 4.4, WHITE); HZ(); fly([(a, (-9,-84,20), (0,0,-9)), (b, (-9,-84,20), (0,0,-9))], 27)
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); w, h, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1080, 1920, 32); Q.CUTS['cover'] = (0, 3); Q.cover = cover; Q.make('cover'); s = C.scene; s.frame_set(30); s.view_settings.exposure = .3
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; s.render.image_settings.file_format = 'PNG'; s.render.filepath = out; bpy.ops.render.render(write_still=True); print('ok', out)

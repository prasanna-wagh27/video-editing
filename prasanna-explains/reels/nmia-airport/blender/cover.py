"""reel cover background: the runway runs straight into the hill that used to stand there. python3 cover.py <out.png> [w h spp]"""
import scenes as Q, subprocess, sys, os; from scenes import *
def cover(a, b):
    skyw('dusk', (18, 215), 5.0); Site(dict(nat=NAT), t=(a,b), step=.4); far()
    m = rw_mat(); slab(7.4, -70, 9, 1.9, .9, m, empty('cr', (RWX,0,0)), .13, .30, .06); V, Fc = ico(2); pts = [(RWX+s*4.0, y, 2.05) for y in np.arange(-66, 8, 3.4) for s in (1,-1)]; merged('cl', V, Fc, TRS(pts, np.full((len(pts), 3), .13)), glow('#ffe2ae', 20))
    p = mini((RWX-1.6,-29,14.0), 0, None, K*2.35); p['root'].rotation_euler = (-.20,.22,-PI/2+.42)
    [dust((RWX+x, 7, 2.6), a-.5, 3, 6, '#c7a27c', 1.7, 4+i, .5, .22) for i, x in enumerate((-4,4))]
    area((RWX+14,-46,20), 9000, '#ffd2a0', 14, (RWX,-10,8)); cam([(a, (RWX+1.6,-58,7.4), (RWX+.2,0,11.0)), (b, (RWX+1.6,-58,7.4), (RWX+.2,0,11.0))], 30, 1.1, [(a, 46), (b, 46)])
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); w, h, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1080, 1920, 40); H_ = os.path.dirname(os.path.abspath(__file__)); Q.CUTS['cover'] = (0, 3); Q.cover = cover; Q.make('cover'); s = C.scene; s.frame_set(30)
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; s.render.image_settings.file_format = 'PNG'; s.render.filepath = out; bpy.ops.render.render(write_still=True); print('ok', out)

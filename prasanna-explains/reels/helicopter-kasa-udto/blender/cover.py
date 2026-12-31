"""reel cover background. python3 cover.py <out.png> [w h spp]"""
import scenes as Q, sys, os; from scenes import *
def cover(a, b):
    day(); land(); h = heli(tuple(P0), -1.12, t=(a, b), blur=0, tblur=.75, rps=.001, psi0=.55, coll=12, tilt=10, flap=4, cone=4); h['at'].rotation_euler = (-.10,.05,0); HZ(3600); cam([(a, P0+[8.3,-7.9,4.3], P0+[.3,.3,.35]), (b, P0+[8.3,-7.9,4.3], P0+[.3,.3,.35])], 23, 8)
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); w, h, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1080, 1920, 32); Q.CUTS['cover'] = (0, 1); Q.cover = cover; Q.make('cover'); s = C.scene; s.frame_set(15)
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; s.render.image_settings.file_format = 'PNG'; s.render.filepath = out; bpy.ops.render.render(write_still=True); print('ok', out)

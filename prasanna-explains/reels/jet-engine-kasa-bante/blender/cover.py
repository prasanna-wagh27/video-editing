"""reel cover background. python3 cover.py <out.png> [w h spp]"""
import scenes as Q, sys, os; from scenes import *
def cover(a, b):
    ap(); R = root(); stand(R, True); case(R); [turn(sp, a, b, .001, i*.13) for i, (mo, sp) in enumerate(comp(R))]; shaft(R, -2.3, 1.06); _, A = comb(R); tvanes(R); turb(R); nozzle(R); mo, sp = fan(R); nacelle(R, CUT); ogv(R, CUT); flames(R, A, (a, b), None, 5); jet(R, 1.95, 3.0, .36, .30, (a, b), 4.4, .9, HOT, None, 3, 5); HZ(); cam([(a, (-4.6,-6.3,3.7), (-.45,0,1.55)), (b, (-4.6,-6.3,3.7), (-.45,0,1.55))], 25, 9)
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); w, h, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1080, 1920, 32); Q.CUTS['cover'] = (0, 1); Q.cover = cover; Q.make('cover'); s = C.scene; s.frame_set(15)
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; s.render.image_settings.file_format = 'PNG'; s.render.filepath = out; bpy.ops.render.render(write_still=True); print('ok', out)

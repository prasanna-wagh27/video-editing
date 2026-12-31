"""still for the reel cover: the Pratiksha machine tips cash out of its bucket next to its owner. usage: python3 cover.py <out.png> [w h spp]"""
import scenes as Q, subprocess; from scenes import *
def cover(a, b):
    hwsite(fy=22, gap=1); r = build((2.0,4.3,0), -2.42, 0, .05); reach(r, 6.7, 1.75, -8); decor(r)
    note_rain(a, b, 60, 1.9, -.8, 4.2, 3, .3, 1.4); [env.stack((x,y,.0), n, (2,2), 0, None, 2.6) for x, y, n in ((-1.35,-2.6,44),(-.62,-3.1,24),(-1.45,-3.5,12))]
    P(PAL, 'm_gestic_thoughtful_01', (1.05,-4.3,0), -.12, 0, 20)
    camera([(F(a),(-.62,-10.9,1.35),(.0,1,3.16)),(F(b),(-.62,-10.9,1.35),(.0,1,3.16))], 28, 11, 7.5)
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); w_, h_, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1080, 1920, 32); Q.CUTS['cover'] = (0, 3); Q.cover = cover; Q.make('cover'); s = C.scene; s.frame_set(50)
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w_, h_, n; s.cycles.denoising_quality = 'HIGH'; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'
    d = os.path.dirname(out); s.render.filepath = d+'/s06_0001.exr'; bpy.ops.render.render(write_still=True); subprocess.run([sys.executable, HERE+'/grade_full.py', 's06', d, out, '1'], check=True, env={**os.environ, 'SHOTS': HERE+'/shots.json'}); print('ok', out)

"""still for the reel cover: the villa from a low drone, cash floating in the pool. usage: python3 cover.py <out.png> [w h spp]"""
import scenes as Q, subprocess; from scenes import *
def cover(a, b):
    day(amp=1.1); estate(); f = flamingo((-3.0,-2.6,.02), 1.0, 1.35)
    e = empty('tray', (1.1,-2.3,PZ+.05), None, (0,0,.16)); e.scale = (2.5,)*3; W = TEAK('#c98545'); box('t', (1.25,.62,.05), (0,0,0), W, e, .015); [box('r', (1.25,.03,.08), (0,s*.31,.04), W, e, .01) for s in (-1,1)]; [box('r', (.03,.62,.08), (s*.61,0,.04), W, e, .01) for s in (-1,1)]; env.stack((0,0,.027), 40, (4,2), 0, e, 1.75)
    P(AMIT, 'm_gestic_thoughtful_01', (3.9,-5.0,.04), -.25, 0, 20); note_rain(a, b, 30, 4.5, -3.0, 7.5, 3, .5, 1.0)
    camera([(F(a),(-1.2,-13.2,5.6),(.35,1.0,3.55)),(F(b),(-1.2,-13.2,5.6),(.35,1.0,3.55))], 25, 11, 11)
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); w_, h_, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1080, 1920, 32); Q.CUTS['cover'] = (0, 3); Q.cover = cover; Q.make('cover'); s = C.scene; s.frame_set(50)
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w_, h_, n; s.cycles.denoising_quality = 'HIGH'; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'
    d = os.path.dirname(out); s.render.filepath = d+'/s06_0001.exr'; bpy.ops.render.render(write_still=True); subprocess.run([sys.executable, HERE+'/grade_full.py', 's06', d, out, '1'], check=True, env={**os.environ, 'SHOTS': HERE+'/shots.json'}); print('ok', out)

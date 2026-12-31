"""still for the reel cover: the tiny shop rises out of a giant Manashanti cup. usage: python3 cover.py <out.png> [w h spp]"""
import subprocess; from driver import *; import driver
def cover(a, b):
    cyc('#a83c06', '#4e0c04', .62, hl='#e0701a'); Z = .30
    revolve('sd', [(.001,0),(.250,0),(.252,.002),(.001,.004)], emis('#ff8a08', .62), empty('su', (0,.62,Z)), 96, axis='Y')
    for i in range(13): th = PI*(i+.5)/13; box('ry', (.060 if i % 2 == 0 else .040,.004,.013), (.315*math.cos(th),.62,Z+.315*math.sin(th)), emis('#ffa81c', .8), None, .004, (0,-th,0))
    S_ = 3.0; cup((0,0,.0135), s=S_, level=.90); saucer((0,0,0), s=S_*.98); mini(.057, (0,.018,.160), 0); splash(a+.0, (0,0,.140), chai_m(), 1.05, .075, 60)
    bunmaska((-.215,-.115,0), rot=.3, s=1.05); jagbowl((.222,-.110,0), s=1.05); pouch('cardamom', (.262,.14,0), rot=-.22, s=.86); pouch('rose', (-.262,.14,0), rot=.22, s=.86)
    [jaggery((x,y,.012), s=.024, seed=i, rot=(0,0,i)) for i, (x, y) in enumerate(((.105,-.215),(.150,-.200),(-.110,-.220)))]; soft((0,-.9,.42), 2, '#fff2dc', .5, (0,0,.25)); cam([(a, (.02,-1.62,.42), (0,0,.290)), (b, (.02,-1.62,.42), (0,0,.290))], 50, 11, (0,-.09,.18))
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); w_, h_, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1080, 1920, 48); driver.CUTS['cover'] = (0, 3); driver.SHY['cover'] = 0; make('cover', dict(cover=cover)); s = C.scene; s.frame_set(int(os.environ.get('FR', 12)))
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w_, h_, n; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 4)); s.cycles.denoising_prefilter = 'ACCURATE'; s.cycles.denoising_quality = 'HIGH'; s.cycles.max_bounces = 4; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'
    d = os.path.dirname(out); s.render.filepath = d+'/s01_0001.exr'; bpy.ops.render.render(write_still=True); subprocess.run([sys.executable, HERE+'/grade_full.py', 's01', d, out, '1'], check=True, env={**os.environ, 'SHOTS': HERE+'/shots.json'}); print('ok', out)

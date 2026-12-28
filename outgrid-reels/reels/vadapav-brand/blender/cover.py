"""still for the reel cover: the tiny glass counter stands on a giant hot vadapav, evening sun behind. usage: python3 cover.py <out.png> [w h spp]"""
import scenes as Q, subprocess; from scenes import *
def cover(a, b):
    studio('dawn', table=False, back=False, k=.62); kit.skyg('#e8501c', '#7a1626', '#2a0812', .62); mesh('fl', [(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)], [(0,1,2,3)], oxide(), smooth=False); X = .0; Z = .235
    revolve('sd', [(.001,0),(.250,0),(.252,.002),(.001,.004)], emis('#ff7a08', 1.05), empty('su', (X,.62,Z)), 96, axis='Y')
    for i in (0,1,2,10,11,12): th = PI*(i+.5)/13; box('ry', (.058 if i % 2 == 0 else .040,.004,.013), (X+.312*math.cos(th),.62,Z+.312*math.sin(th)), emis('#ff9a14', 1.05), None, .004, (0,-th,0))
    e = vadapav((0,0,0), None, .10, 2, 2.75, chil=False); crumbs(700, .0435, .0225, LAL(), e, 11, .00045, .005, .031); crumbs(260, .042, .0225, simple('#f0a92a', .5, name='sevb'), e, 12, .0005, .005, .031); mini(.062, (0,.035,.203), .10, a, b)
    deskbox((-.172,-.16,0), None, .20, .50); bag((.188,-.13,0), None, -.16, .56)
    chilli((.098,-.150,.008), None, .058, (0,1.5,-.35), .18, col='red'); chilli((-.075,-.165,.008), None, .055, (0,1.5,.5), fried=True)
    steam((-.172,-.14,.05), .10, .15, (a, b), .45); steam((.13,.02,.12), .12, .20, (a, b), .35, seed=2)
    area((.5,-.9,.75), 9.0, '#fff4e0', .4, (0,0,.2)); area((-.8,-.7,.5), 4, '#ffd9b0', .6, (0,0,.15)); area((0,-.6,.16), .5, '#fff0c8', .3, (0,0,.25))
    cam([(a, (.03,-1.50,.385), (0,0,.316)), (b, (.03,-1.50,.385), (0,0,.316))], 50, 9, (0,-.10,.18))
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); w_, h_, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1080, 1920, 48); Q.CUTS['cover'] = (0, 3); Q.cover = cover; Q.make('cover'); s = C.scene; s.frame_set(50)
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w_, h_, n; s.render.threads_mode = 'FIXED'; s.render.threads = 4; s.cycles.denoising_prefilter = 'ACCURATE'; s.cycles.denoising_quality = 'HIGH'; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'
    d = os.path.dirname(out); s.render.filepath = d+'/s06_0001.exr'; bpy.ops.render.render(write_still=True); subprocess.run([sys.executable, HERE+'/grade_full.py', 's06', d, out, '1'], check=True, env={**os.environ, 'SHOTS': HERE+'/shots.json'}); print('ok', out)

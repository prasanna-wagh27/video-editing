"""still for the reel cover: the tiny counter stands on a giant steaming bowl of poha, sun rising behind. usage: python3 cover.py <out.png> [w h spp]"""
import scenes as Q, subprocess; from scenes import *
def cover(a, b):
    kit.POHA = ('#e8c000','#f6d000','#ffe000','#eec800','#ffe838'); studio('dawn', table=False, back=False, k=.62); skyg('#f0763a', '#4a2f7e', '#0b1040', .62); mesh('fl', [(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)], [(0,1,2,3)], oxide(), smooth=False); X = .012
    revolve('sd', [(.001,0),(.236,0),(.238,.002),(.001,.004)], emis('#ff6a10', 1.15), empty('su', (X,.62,.185)), 96, axis='Y')
    for i in (0,1,2,3,9,10,11,12): th = PI*(i+.5)/13; box('ry', (.058 if i % 2 == 0 else .040,.004,.013), (X+.300*math.cos(th),.62,.185+.300*math.sin(th)), emis('#ff9420', 1.15), None, .004, (0,-th,0))
    bowl((0,0,0), rot=-.20, R=.190, h=.135, heapH=.066); e = empty('mk', (0,.030,.168), None, (0,0,.14)); e.scale = (.076,)*3; kiosk(e, lamps=.012, t=(a, b))
    cupp((-.205,-.19,0), seed=4, s=.92); bowl((.190,-.19,0), rot=-.20, seed=3, R=.060, h=.046); steam((-.205,-.19,.085), .09, .17, (a, b), .5); steam((.190,-.19,.055), .11, .17, (a, b), .5, seed=2)
    area((.5,-.9,.75), 9.0, '#fff4e0', .4, (0,0,.2)); area((-.8,-.7,.5), 4, '#b9c8ff', .6, (0,0,.15)); area((0,-.6,.16), .5, '#fff0c8', .3, (0,0,.25))
    cam([(a, (.03,-1.42,.44), (0,0,.272)), (b, (.03,-1.42,.44), (0,0,.272))], 50, 9, (0,-.08,.22))
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); w_, h_, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1080, 1920, 48); Q.CUTS['cover'] = (0, 3); Q.cover = cover; Q.make('cover'); s = C.scene; s.frame_set(50)
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w_, h_, n; s.render.threads_mode = 'FIXED'; s.render.threads = 4; s.cycles.denoising_prefilter = 'ACCURATE'; s.cycles.denoising_quality = 'HIGH'; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'
    d = os.path.dirname(out); s.render.filepath = d+'/s06_0001.exr'; bpy.ops.render.render(write_still=True); subprocess.run([sys.executable, HERE+'/grade_full.py', 's06', d, out, '1'], check=True, env={**os.environ, 'SHOTS': HERE+'/shots.json'}); print('ok', out)

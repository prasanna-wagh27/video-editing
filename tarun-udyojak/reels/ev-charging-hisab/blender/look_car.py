"""three views of the car. usage: look_car.py <out prefix> w h spp"""
import scenes as Q
from scenes import *
from evcar import *
import grade_r as GR
out, W, H, sp = sys.argv[1], *[int(x) for x in sys.argv[2:5]]
def sc(a, b):
    sunny(11, (38,248), 1.15, '#ffe2bd'); mesh('gr', [(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)], [(0,1,2,3)], asphaltm(4, .8), None, False); ev((0,0,0), 0, '#1d5f8a', port=-1); ev((-1.4,3.6,0), PI, '#e9ebec'); ev((1.0,7.2,0), 0, '#7a1512'); cam([(a, (5.2,-4.6,1.55), (.2,.6,.75)), (b, (5.2,-4.6,1.55), (.2,.6,.75))], 40, 8)
Q.CUTS['cur'] = (0, 1); Q.make('cur', sc); s = C.scene; s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W, H, sp; s.camera.data.sensor_fit = 'HORIZONTAL'; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'
for i, (p, t) in enumerate((((5.2,-4.6,1.55),(.2,.6,.75)),((-5.0,-3.6,1.5),(0,.8,.8)),((0,-6.2,1.2),(0,0,.8)))):
    c = s.camera; c.animation_data_clear(); c.location = p; c.rotation_euler = (Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.data.dof.use_dof = False; s.render.filepath = f'{out}_{i}.exr'; bpy.ops.render.render(write_still=True); cv2.imwrite(f'{out}_{i}.png', GR.finish(GR.rd(f'{out}_{i}.exr'), 's', 0)[..., ::-1])

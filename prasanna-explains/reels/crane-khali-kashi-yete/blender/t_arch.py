import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../../../kit')
from arch import *
t0 = time.time(); reset(); T, M, L = models(); print('models %.1fs' % (time.time()-t0), [len(o.data.polygons) for o in T+M+L], flush=True)
which = sys.argv[2]
hdri('day', rot=200, k=1.1, sun=(40, 222), e=5.5); m = pbrm('asphalt_04', 6, '#b9bbbf'); mesh('g', [(-900,-900,0),(900,-900,0),(900,900,0),(-900,900,0)], [(0,1,2,3)], m)
S = dict(tall=T, mid=M, low=L)[which]; x = 0; H = max(o.dimensions.z for o in S); gap = 8
for o in S: w = o.dimensions.x; o.location = (x+w/2, 0, 0); x += w+gap
if which == 'close': pass
C.scene.cycles.samples = 8; setup(bounces=4); s = C.scene
if len(sys.argv) > 3: i = int(sys.argv[3]); o = S[i]; c = o.location; cam([(0, (c[0]-26, -46, 18), (c[0], 0, 24))], 24, 16); s.render.resolution_x, s.render.resolution_y = 700, 900
else: cam([(0, (x*.42, -max(x*1.05, H*1.6), H*.55), (x*.5, 0, H*.46))], 36, 16); s.render.resolution_x, s.render.resolution_y = 1400, 900
s.camera.data.sensor_fit = 'AUTO'; C.scene.camera.data.clip_end = 5000; s.cycles.samples = 12; s.view_settings.exposure = .15; s.frame_set(1); s.render.filepath = sys.argv[1]; t1 = time.time(); bpy.ops.render.render(write_still=True); print('render %.1f' % (time.time()-t1))

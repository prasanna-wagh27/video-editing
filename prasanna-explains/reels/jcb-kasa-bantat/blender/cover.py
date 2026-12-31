"""cover background: the finished machine, bucket up. cover.py out.png [w h spp]"""
import sys; A = sys.argv[1:]; sys.argv = [sys.argv[0]]
from scenes import *
reset(); K.T0[0] = 0; ground(rocks_=50, sk=dict(az=212, elev=30)); r = machine(op='operator', swing=True, dust=.12); jcb.pose(r, arm=16, bucket=24, slew=0, stab=.24, boom=50, dipper=-104, bb=38); jcb.pose(r, slew=-20); soil_in(r); m = K.quiet(simple(AMB, .3, emit=AMB, es=1.4, name='cvb'))
cam([(0, (-6.9,-4.9,1.0), (-1.95,0,2.0))], 26, 11); W_, H_, n = [int(x) for x in A[1:4]] if len(A) > 3 else (1080, 1920, 48); setup(W_, H_, n); s = C.scene; s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W_, H_, n; s.cycles.use_light_tree = False; s.frame_set(1); s.render.filepath = A[0]; bpy.ops.render.render(write_still=True)

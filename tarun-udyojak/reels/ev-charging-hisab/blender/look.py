"""look-dev frames. usage: look.py <name> <out.png> w h spp"""
import scenes as Q
from scenes import *
from evprops import *
SKY = ('gold', 150, 1.15, (38,248), 11, '#ffe0b8', .6)
def A(a, b): hdri(*SKY); station(car_=(1,)); fog(1500, '#cfd0cc'); cam([(a, (-4.3,-15.0,1.6), (.62,-1.0,2.0)), (b, (-4.1,-15.0,1.6), (.62,-1.0,2.0))], 25, 11)
def Bc(a, b): hdri(*SKY); station(car_=(1,)); fog(1500, '#cfd0cc'); area((-1.9,-2.4,2.0), 26, '#fff0dc', .9, (0,0,1.2)); tag(['₹२०–२५', ('एका युनिटला', .55, AM)], .62, (-.47,-.95,1.93), AM, None, None, -.35); cam([(a, (-1.25,-2.55,1.60), (.02,0,1.42)), (b, (-1.2,-2.55,1.6), (.02,0,1.42))], 32, 4)
def Cc(a, b): hdri(*SKY); bigsite(); fog(1500, '#cfd0cc'); tag(['प्रत्यक्ष वापर', ('फक्त १ ते ५%', 1.35, RD)], 10.6, (25,-8.3,7.0), RD, None, None, -1.5, -.1); cam([(a, (-5.5,-9.9,9.6), (14.0,-7.9,.6)), (b, (-5,-9.9,9.6), (14.0,-7.9,.6))], 23, 11)
def Dc(a, b): hdri(*SKY); land(t=(a,b)); dp(0, 0); fog(1500, '#cfd0cc'); cam([(a, (-3.6,-7.5,1.6), (0,0,4.6)), (b, (-3.6,-7.5,1.6), (0,0,4.6))], 26, 8)
if __name__ == '__main__':
    import grade_r as GR, cv2
    n, out, W, H, sp = sys.argv[1], os.path.abspath(sys.argv[2]), *[int(x) for x in sys.argv[3:6]]; CUTS[n] = (0, 3); t0 = time.time(); make(n, globals()[n]); print('built %.0fs' % (time.time()-t0), len(bpy.data.objects)); s = C.scene; s.frame_set(20); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W, H, sp; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'; s.render.filepath = out[:-4]+'.exr'; t1 = time.time(); bpy.ops.render.render(write_still=True); print('render %.0fs' % (time.time()-t1)); cv2.imwrite(out, GR.finish(GR.despeck(GR.rd(out[:-4]+'.exr')), n, 0)[..., ::-1]); os.remove(out[:-4]+'.exr')

"""still for the cover: the vendor in front of the glowing full-size cart, a plate of panipuri close to the lens. usage: python3 cover.py <out.png> [w h spp]"""
import scenes as Q; from scenes import *; import grade_p as GP
def cover(a, b):
    chowk('dusk'); cart(empty('cart', (.0,1.0,0))); P(VEN, 'm_gestic_shrug_01', (0,-.75,0), 0, off=48); key_((-1.5,-2.8,2.4), 70, '#fff2e2', 1.0, (0,-.3,1.4)); key_((1.6,-2.0,2.2), 30, '#ffb0e0', .9, (0,-.3,1.4))
    e = empty('plt', (0,-2.10,.95)); box('tr', (1.6,.60,.04), (0,0,-.022), gl(TURQ, .4, .4), e, .015); box('te', (1.62,.03,.05), (0,-.30,-.02), gl(YEL, .3), e, .008); [box('st', (.158,.03,.80), (-.72+.16*i,-.27,-.46), gl(PINK if i % 2 else WHITE, .4, .3), e, .004) for i in range(10)]; plate6((0,-.02,0), e, 2.6, col=WHITE); key_((-.5,-3.1,1.8), 7, '#ffffff', .5, (0,-2.3,.9))
    cam([(a, (0,-3.75,1.62), (0,-.6,1.40)), (b, (0,-3.75,1.62), (0,-.6,1.40))], 27, 16, (0,-1.2,1.3))
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); W, H, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1080, 1920, 48); CUTS['cover'] = (0, 3); Q.cover = cover; make('cover', {'cover': cover}); s = C.scene; s.frame_set(40); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W, H, n; s.cycles.max_bounces = 4; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'; s.render.filepath = out+'.exr'; bpy.ops.render.render(write_still=True); import cv2; cv2.imwrite(out, GP.look(GP.rd(out+'.exr'), 'cover', 0)[..., ::-1]); os.remove(out+'.exr')

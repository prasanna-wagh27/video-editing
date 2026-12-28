"""still for the reel cover: Akshay thinking in front of his chained truck. usage: python3 cover.py <out.png> [w h spp]"""
import scenes as Q, subprocess; from scenes import *
def cover(a, b):
    land(clear=10, c=(0,2), seed=18); r = put(build(dust=.3), .95, 5.6, -PI/2-.42); chained(r); sky(17, 214, .11, dust=1.8, clouds=.5, sun_strength=4.4, ccol='#ffdcb4')
    man(AK, 'm_gestic_thoughtful_01', .84, -1.50, -.16, a, 60, .02, .04); fill((-2.2,-4.8,2.6), 150, (-.4,0,1.5), '#ffe9d9'); cam(a, b, (.10,-5.6,1.32), (.04,0,1.86), (.10,-5.6,1.32), (.04,0,1.86), 31, 9, 4.6)
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); w, h, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1080, 1920, 24); Q.CUTS['cover'] = (0, 1); Q.cover = cover; Q.make('cover'); s = C.scene; s.frame_set(15)
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; im = s.render.image_settings
    try: im.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True; s.render.filepath = out.replace('.png', '.exr'); bpy.ops.render.render(write_still=True)
    code = "import sys,cv2; sys.path.insert(0,sys.argv[1]); import grade; cv2.imwrite(sys.argv[3], grade.finish(grade.read(sys.argv[2])[0],'cover',0)[...,::-1])"
    subprocess.run([sys.executable, '-c', code, HERE+'/../../jcb-hisab/blender', s.render.filepath, out], check=True, env={**os.environ, 'SHOTS': HERE+'/shots.json'}); print('ok', out)

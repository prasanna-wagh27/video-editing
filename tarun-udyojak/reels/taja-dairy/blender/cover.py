"""still for the reel cover: the bottle in its milk crown on the farm table, products around it, a printed cap in front.
usage: python3 cover.py <out.png> [w h spp frame]  (75 s) -> cover/bg.jpg -> node cover/shot.cjs out/taja_cover.jpg"""
import scenes as Q, subprocess; from scenes import *
def cover(a, b, X=.95, Y=-2.2, Z=.92):
    sky(**SUNNY); farm(1, 60, trough=True); farmtable((X,Y,0), w=2.6); bottle((X,Y,Z), .0, s=1.42); splash('crown', (X,Y,Z+.001), 1, s=1.42, rot=SPIN)
    crate((X+.37,Y+.27,Z), -.20, None, (4,3), True); matka((X-.33,Y+.13,Z), .3, 1.10); ghee((X+.235,Y-.10,Z), -.22, 1.05)
    c = cap((X-.215,Y-.105,Z+.051), 0, None, cap_png('दूध काढलं', 'पहाटे ४:४५', 'वडगाव'), 1.9); c.rotation_euler = (1.10, 0, .20)
    light('AREA', (X-.9,-3.7,1.8), 12, '#fff3df', .9, (X,Y,1.0)); cam(a, b, (X,Y-1.42,1.20), (X,Y,1.225), (X,Y-1.42,1.20), (X,Y,1.225), 40, 9, 1.40)
SPIN = float(os.environ.get('SPIN', '1.2'))
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); w, h, n, fr = [int(x) for x in sys.argv[2:6]] if len(sys.argv) > 5 else (1080, 1920, 48, 48); Q.CUTS['cover'] = (0, 3); Q.cover = cover; Q.make('cover'); s = bpy.context.scene; s.frame_set(fr)
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage, s.cycles.samples = w, h, 100, n; im = s.render.image_settings
    try: im.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True; s.render.filepath = out.replace('.png', '.exr'); bpy.ops.render.render(write_still=True)
    code = "import sys,cv2; sys.path.insert(0,sys.argv[1]); import grade; cv2.imwrite(sys.argv[3], grade.finish(grade.read(sys.argv[2])[0],'cover',0)[...,::-1])"
    subprocess.run([sys.executable, '-c', code, HERE+'/../../jcb-hisab/blender', s.render.filepath, out], check=True, env={**os.environ, 'SHOTS': HERE+'/shots.json'}); print('ok', out)

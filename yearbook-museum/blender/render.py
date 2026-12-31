"""YB=<work> python3 render.py <shot> still <out.png> "%.1,%.9" [w h spp] | render.py <shot> render <exr dir> [w h spp first last]"""
import sys, os, time, json, pickle; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from anim import *; import shots, importlib
def make(n):
    a, b = shots.cuts()[n]; DUR[0] = b-a; reset(); info = {}
    for m in ('worlds', 'worlds2', 'worlds3', 'worlds4', 'gallery'):
        if os.path.exists(f'{HERE}/{m}.py'):
            M = importlib.import_module(m)
            if hasattr(M, n): info = getattr(M, n)() or {}; break
    else: raise SystemExit('no shot '+n)
    setup(bounces=5, view='AgX' if n[:2] == 'w_' else 'Khronos PBR Neutral'); s = bpy.context.scene; c = s.cycles
    if n[:2] == 'w_': s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .25
    c.denoising_prefilter = 'FAST'; c.denoising_quality = 'BALANCED'; c.adaptive_min_samples = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.adaptive_threshold = .05; c.transparent_max_bounces = 16; s.render.use_persistent_data = True; s.frame_start = 1; os.makedirs(ROOT+'/info', exist_ok=True); json.dump(info, open(f'{ROOT}/info/{n}.json', 'w')); return b-a
if __name__ == '__main__':
    n, mode, out = sys.argv[1:4]; t0 = time.time(); d = make(n); s = bpy.context.scene; print(n, 'built %.0fs' % (time.time()-t0), len(D.objects), flush=True)
    A = sys.argv[5 if mode == 'still' else 4:]; w, h, spp = (int(x) for x in A[:3]) if len(A) > 2 else (432, 768, 10); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, spp
    if mode == 'still':
        for i, x in enumerate(sys.argv[4].split(',')): t = time.time(); s.frame_set(int(round(d*30*float(x[1:])))+1); s.render.filepath = out.replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True); print(f'{n} {x} {time.time()-t:.1f}s', flush=True)
    else:
        v = s.view_layers[0]; v.use_pass_vector = v.use_pass_z = True; im = s.render.image_settings; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'ZIP'; s.frame_step = 2; s.frame_end = int(math.ceil(d*30))+13
        if len(A) > 4: s.frame_start, s.frame_end = int(A[3]), int(A[4])
        s.render.use_overwrite = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{n}_'; last = [time.time()]
        def post(*_): print(f'f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print('DONE %.0fs' % (time.time()-t0), flush=True)

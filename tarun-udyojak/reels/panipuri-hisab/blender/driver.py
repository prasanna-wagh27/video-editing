"""shared start: word cues, small motion helpers, render driver. Every frame is rendered."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import psets; from psets import *; from gprops import _goo
SJ = json.load(open(ME+'/shots.json')); CUTS = {k: tuple(v) for k, v in SJ['cuts'].items()}; NOW = ['s01']; SHY = {}
def w(txt, end=False):
    """start (or end) second of the first word of this shot that contains txt"""
    for t, a, e, s in SJ['words']:
        if s == NOW[0] and txt in t: return e if end else a
    raise KeyError((NOW[0], txt))
def hide(o, ks):
    for q in [o]+list(o.children_recursive):
        for t, h in ks: q.hide_render = h; q.keyframe_insert('hide_render', frame=F(t))
def shake(o, t0, t1, amp=.003, hz=16):
    L = tuple(o.location)
    for i in range(int((t1-t0)*hz)+1): k = 1-i/((t1-t0)*hz+1); o.location = (L[0]+amp*k*(1 if i % 2 else -1), L[1], L[2]); o.keyframe_insert('location', frame=F(t0+i/hz))
    o.location = L; o.keyframe_insert('location', frame=F(t1+.05))
def go(o, t, to, d=.35):
    """accelerate away to offset `to`, starting at t"""
    L = Vector(o.location)
    for q in range(8): u = q/7; o.location = L+Vector(to)*(u*u*(3-2*u)); o.keyframe_insert('location', frame=F(t+d*u))
def hopto(o, t, to, d=.34, h=.22):
    L = Vector(o.location); T1 = Vector(to)
    for q in range(10): u = q/9; e = u*u*(3-2*u); o.location = L.lerp(T1, e)+Vector((0,0,h*4*u*(1-u))); o.keyframe_insert('location', frame=F(t+d*u))
def make(name, Gl):
    a, b = CUTS.get(name, (0, 2)); kit.T0 = a; NOW[0] = name; G.T_[:] = [a, b]; reset(); G.V.MESH.clear(); bpy.app.handlers.frame_change_pre.clear(); setup(thr=.05); Gl[name](a, b); C.scene.camera.data.shift_y = SHY.get(name, -.03); aim_steam(); return a, b
def run(Gl):
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name, Gl); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True); s.cycles.denoising_prefilter = 'FAST'; s.cycles.denoising_quality = os.environ.get('DQ', 'BALANCED'); s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 4))
    c = s.cycles; c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.use_light_tree = False; c.transparent_max_bounces = 8; c.use_adaptive_sampling = False; im = s.render.image_settings
    if mode == 'still':
        import cv2; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'; W, H, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 8); s.render.resolution_x, s.render.resolution_y, c.samples = W, H, n; import grade_p as GF
        for i, u in enumerate(float(x) for x in sys.argv[4].split(',')):
            t1 = time.time(); s.frame_set(int(round(F(a+(b-a)*u)))); p = out.replace('.png', f'_{i}'); s.render.filepath = p+'.exr'; bpy.ops.render.render(write_still=True); q = GF.look(GF.rd(p+'.exr'), name, 0); cv2.imwrite(p+'.png', cv2.resize(q, (W, H), interpolation=cv2.INTER_AREA)[..., ::-1]); os.environ.get('KEEP') or os.remove(p+'.exr'); print(f'  {u} {time.time()-t1:.1f}s', flush=True)
    else:
        s.render.use_persistent_data = bool(int(os.environ.get('PD', 1))); im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'; im.exr_codec = 'ZIP'; W, H, n = [int(x) for x in sys.argv[4:7]] if len(sys.argv) > 6 else (720, 1280, 6); s.render.resolution_x, s.render.resolution_y, c.samples = W, H, n; Q = sys.argv[7:]
        s.frame_step = int(Q[2]) if len(Q) > 2 else 1; s.frame_start = int(Q[0]) if Q else 1; s.frame_end = int(Q[1]) if Q else int(math.ceil((b-a)*30))+1; s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)

"""shared start of every scene file: word cues, small motion helpers, render driver"""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gprops; from gprops import *; from gprops import _goo, _jag
SJ = json.load(open(HERE+'/shots.json')); CUTS = {k: tuple(v) for k, v in SJ['cuts'].items()}; NOW = ['s01']
SHY = dict(s04=-.095, s05=0, s11=0, s30=.0, s36=0, s40=0, s45=0, s17=-.02, s18=-.02, s13=-.02, s43=-.01, s25=-.02, s42=-.03, s26=-.02, s37=-.02, s38=-.02)   # camera shift: lifts the subject above the subtitle line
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
def burst(p, t0, d=.9, m=None, n=160, v=1.0, seed=1, s=.0010, k=10, up=1.0):
    """crumbs thrown out from p at t0 on ballistic arcs"""
    s *= .62; r = np.random.default_rng(seed); bv, bf = kit._blob(s, s*.8, s*.6, 6, 4)
    for c in range(k):
        a = 2*PI*c/k+r.uniform(-.3, .3); vx, vy, vz = v*r.uniform(.25, .6)*math.cos(a), v*r.uniform(.25, .6)*math.sin(a), v*up*r.uniform(.5, 1.1); q = n//k; P = r.normal(size=(q, 3))*.018*(1+v); nr = r.normal(size=(q, 3)); nr /= np.linalg.norm(nr, axis=1, keepdims=True); VV, Fc = kit._merge(bv, bf, kit._mats(kit._basis(nr, r.uniform(0, 6.28, q), np.full(q, .4), r), P, r.uniform(.4, 1.5, q))); o = kit._obj('bst', VV, Fc, m[c % len(m)] if isinstance(m, list) else m, None); w_ = r.uniform(-4, 4, 3)
        for i in range(9): u = i/8*d; o.location = (p[0]+vx*u, p[1]+vy*u, max(p[2]+vz*u-2.2*u*u, .002)); o.scale = (1+.9*u,)*3; o.rotation_euler = tuple(w_*u); [o.keyframe_insert(x, frame=F(t0+u)) for x in ('location', 'scale', 'rotation_euler')]
        hide(o, [(t0-9, True), (t0, False)])
def dust(): return simple('#d9c3a0', .9, name='dst')
def reset_reuse(): gprops.V.MESH.clear()
def make(name, G):
    a, b = CUTS.get(name, (0, 2)); kit.T0 = a; NOW[0] = name; gprops.T_[:] = [a, b]; reset(); reset_reuse(); bpy.app.handlers.frame_change_pre.clear(); setup(thr=.05); G[name](a, b); C.scene.camera.data.shift_y = SHY.get(name, -.055); aim_steam(); return a, b
def run(G):
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name, G); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True); s.cycles.denoising_prefilter = os.environ.get('PF', 'FAST'); s.cycles.denoising_quality = os.environ.get('DQ', 'BALANCED'); s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 4))
    s.cycles.max_bounces = 3; s.cycles.diffuse_bounces = 1; s.cycles.use_light_tree = False; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'; im.exr_codec = 'ZIP'
    if mode == 'still':
        import subprocess, cv2; W, H, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (270, 480, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W, H, n; import grade_full as GF
        for i, u in enumerate(float(x) for x in sys.argv[4].split(',')):
            t1 = time.time(); s.frame_set(int(round(F(a+(b-a)*u)))); p = out.replace('.png', f'_{i}'); s.render.filepath = p+'.exr'; bpy.ops.render.render(write_still=True); q = GF.look(GF.rd(p+'.exr'), name, 0); cv2.imwrite(p+'.png', cv2.resize(q, (W, H), interpolation=cv2.INTER_AREA)[..., ::-1]); os.remove(p+'.exr'); print(f'  {u} {time.time()-t1:.1f}s', flush=True)
    else:
        W, H, n = [int(x) for x in sys.argv[4:7]] if len(sys.argv) > 6 else (720, 1280, 6); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W, H, n; Q = sys.argv[7:]
        s.frame_step = int(Q[2]) if len(Q) > 2 else 1; s.frame_start = int(Q[0]) if Q else 1; s.frame_end = int(Q[1]) if Q else int(math.ceil((b-a)*30))+1; s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)

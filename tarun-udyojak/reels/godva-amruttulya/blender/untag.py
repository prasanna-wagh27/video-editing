"""take the in-world 'Tarun Udyojak' prints out of finished frames: only the small rectangles around them are rendered again (print hidden) and pasted into the old EXR.
usage: untag.py <shot> <exr_dir> <out_dir> [f0 f1 [step]]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, OpenImageIO as oiio, bpy, kit, gprops, driver, scenes as Q
from mathutils import Vector; from bpy_extras.object_utils import world_to_camera_view as wcv
shot, src, dst = sys.argv[1:4]; src, dst = os.path.abspath(src), os.path.abspath(dst); os.makedirs(dst, exist_ok=True); A = [int(x) for x in sys.argv[4:]]
HID, SWAP, od, op, ot = [], [], kit.decal, kit.paint_png, Q.tag; MODS = [m for m in list(sys.modules.values()) if getattr(m, 'decal', None) is od or getattr(m, 'paint_png', None) is op or getattr(m, 'tu', None) is Q.tu]
def decal(png, *a, **k):
    r = od(png, *a, **k); b = os.path.basename(png)[:-4]
    if b in ('wm', 'calc_tu') or b.startswith('tag') or b.startswith('tu'): HID.append(r[0])
    elif b in ('pg1_n', 'pg2_n'): SWAP.append(r[0])
    return r
def paint_png(name, *a, **k): return op(name+'_n' if name in ('pg1', 'pg2') else name, *a, **k)
for m in MODS:
    for n, o, f in (('decal', od, decal), ('paint_png', op, paint_png)):
        if getattr(m, n, None) is o: setattr(m, n, f)
_tu = Q.tu; Q.tu = (lambda d, *a, **k: None) if shot == 's38' else _tu
t0 = time.time(); a, b = driver.make(shot, vars(Q)); s = bpy.context.scene; W, H = 720, 1280; cam = s.camera
c = s.cycles; c.denoising_prefilter = 'FAST'; c.denoising_quality = 'BALANCED'; c.samples = 8; c.max_bounces = 3; c.diffuse_bounces = 1; c.use_light_tree = False; s.render.resolution_x, s.render.resolution_y = W, H; s.render.resolution_percentage = 100
s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 4)); s.render.use_persistent_data = True; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'; im.exr_codec = 'ZIP'; s.render.use_border = True; s.render.use_crop_to_border = False
for o in HID: [setattr(o, 'visible_'+v, False) for v in ('camera', 'diffuse', 'glossy', 'transmission', 'shadow')]
print(shot, 'prints:', len(HID), 'swapped:', len(SWAP), 'built %.0fs' % (time.time()-t0), flush=True)
def boxes(P=14):
    R = []; dg = bpy.context.evaluated_depsgraph_get()
    for o in HID+SWAP:
        e = o.evaluated_get(dg); M = e.matrix_world; v = [Vector(q) for q in o.bound_box]; lo = [min(q[i] for q in v) for i in range(3)]; hi = [max(q[i] for q in v) for i in range(3)]
        if o in SWAP: h = hi[1]-lo[1]; lo[1], hi[1] = lo[1]+.05*h, lo[1]+.17*h; w = hi[0]-lo[0]; lo[0], hi[0] = lo[0]+.22*w, hi[0]-.22*w
        z = (lo[2]+hi[2])/2; q = [wcv(s, cam, M @ Vector((x, y, z))) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])]
        if min(p.z for p in q) <= 0 or o.hide_render: continue
        x0, x1 = min(p.x for p in q)*W-P, max(p.x for p in q)*W+P; y0, y1 = (1-max(p.y for p in q))*H-P, (1-min(p.y for p in q))*H+P; x0, x1 = max(0, int(x0)), min(W, int(x1)+1); y0, y1 = max(0, int(y0)), min(H, int(y1)+1)
        if x1-x0 > 4 and y1-y0 > 4: R.append([x0, y0, x1, y1])
    k = True
    while k:   # overlapping rectangles become one
        k = False
        for i in range(len(R)):
            for j in range(i+1, len(R)):
                p, q = R[i], R[j]
                if p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]: R[i] = [min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3])]; R.pop(j); k = True; break
            if k: break
    return R
def rd(p): i = oiio.ImageInput.open(p); x = i.read_image(0, 0, 0, 3, oiio.FLOAT).reshape(H, W, 3).copy(); i.close(); return x
N = round(b*30)-round(a*30); f0, f1 = (A[0], A[1]) if len(A) > 1 else (1, N); T = f'{dst}/_{os.getpid()}'; px = 0
for f in range(f0, f1+1, A[2] if len(A) > 2 else 1):
    out = f'{dst}/{shot}_{f:04d}.exr'; org = f'{src}/{shot}_{f:04d}.exr'
    if os.path.exists(out): continue
    s.frame_set(f); R = boxes()
    if not R: os.symlink(org, out); continue
    I = rd(org)
    for x0, y0, x1, y1 in R:
        s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = x0/W, x1/W, 1-y1/H, 1-y0/H; s.render.filepath = T; bpy.ops.render.render(write_still=True); J = rd(T+'.exr'); px += (x1-x0)*(y1-y0)
        yy, xx = np.mgrid[y0:y1, x0:x1]; m = np.full(yy.shape, 99.)
        for on, d in ((x0 > 0, xx-x0), (x1 < W, x1-1-xx), (y0 > 0, yy-y0), (y1 < H, y1-1-yy)): m = np.minimum(m, d) if on else m
        m = np.clip((m-2)/7, 0, 1)[..., None]; I[y0:y1, x0:x1] = I[y0:y1, x0:x1]*(1-m)+J[y0:y1, x0:x1]*m
    sp = oiio.ImageSpec(W, H, 3, 'half'); sp.attribute('compression', 'zip'); o = oiio.ImageOutput.create(out+'.tmp.exr'); o.open(out+'.tmp.exr', sp); o.write_image(I.astype(np.float32)); o.close(); os.replace(out+'.tmp.exr', out); print(f'  f{f} {len(R)} box', flush=True)
if os.path.exists(T+'.exr'): os.remove(T+'.exr')
print(shot, 'DONE %.0fs' % (time.time()-t0), 'share of picture %.3f' % (px/W/H/max(1, f1-f0+1)), flush=True)

"""the name printed on machines and papers changed: in finished frames only the small rectangles around it are rendered again and pasted into the old EXR.
usage: relabel.py <shot> <exr_dir> <out_dir> [f0 f1 [step]]"""
import sys, os, time, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, OpenImageIO as oiio, bpy, scenes as Q
from mathutils import Vector; from bpy_extras.object_utils import world_to_camera_view as wcv
shot, src, dst = sys.argv[1:4]; src, dst = os.path.abspath(src), os.path.abspath(dst); os.makedirs(dst, exist_ok=True); A = [int(x) for x in sys.argv[4:]]
MATS, ol = set(), Q.label
def label(s, *a, **k):
    r = ol(s, *a, **k)
    if 'प्रति' in s: MATS.update(m.name for m in r.data.materials if m)
    return r
for m in list(sys.modules.values()):
    if getattr(m, 'label', None) is ol: m.label = label
t0 = time.time(); a, b = Q.make(shot); s = bpy.context.scene; W, H = 720, 1280; cam = s.camera; Q.exr(s); s.cycles.samples = 5; s.render.resolution_x, s.render.resolution_y = W, H; s.render.resolution_percentage = 100
s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 4)); s.render.use_border = True; s.render.use_crop_to_border = False
isb = lambda m: m.node_tree and any(n.type == 'TEX_IMAGE' and n.image and 'logbook2' in n.image.filepath for n in m.node_tree.nodes)
HID = []   # (object, corner points of one printed name)
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    k = {i: isb(m) for i, m in enumerate(o.data.materials) if m and (m.name in MATS or isb(m))}
    for p in (o.data.polygons if k else ()):
        if p.material_index not in k: continue
        v = [o.data.vertices[i].co.copy() for i in p.vertices]
        if k[p.material_index]: y0, y1 = min(q.y for q in v), max(q.y for q in v); v = [Vector((q.x, max(q.y, y1-.17*(y1-y0)), q.z)) for q in v]
        HID.append((o, v))
print(shot, 'names:', len(HID), 'built %.0fs' % (time.time()-t0), flush=True)
def boxes(P=14):
    R = []; dg = bpy.context.evaluated_depsgraph_get()
    for o, v in HID:
        M = o.evaluated_get(dg).matrix_world; q = [wcv(s, cam, M @ p) for p in v]
        if min(p.z for p in q) <= 0 or o.hide_render: continue
        X0, X1, Y0, Y1 = min(p.x for p in q)*W, max(p.x for p in q)*W, (1-max(p.y for p in q))*H, (1-min(p.y for p in q))*H; g = P+.08*(X1-X0); x0, x1, y0, y1 = max(0, int(X0-g)), min(W, int(X1+g)+1), max(0, int(Y0-g)), min(H, int(Y1+g)+1)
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
    if not R: shutil.copy(org, out); continue
    I = rd(org)
    for x0, y0, x1, y1 in R:
        s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = x0/W, x1/W, 1-y1/H, 1-y0/H; s.render.filepath = T; bpy.ops.render.render(write_still=True); J = rd(T+'.exr'); px += (x1-x0)*(y1-y0)
        yy, xx = np.mgrid[y0:y1, x0:x1]; m = np.full(yy.shape, 99.)
        for on, d in ((x0 > 0, xx-x0), (x1 < W, x1-1-xx), (y0 > 0, yy-y0), (y1 < H, y1-1-yy)): m = np.minimum(m, d) if on else m
        m = np.clip((m-2)/7, 0, 1)[..., None]; I[y0:y1, x0:x1] = I[y0:y1, x0:x1]*(1-m)+J[y0:y1, x0:x1]*m
    sp = oiio.ImageSpec(W, H, 3, 'half'); sp.attribute('compression', 'dwaa'); o = oiio.ImageOutput.create(out+'.tmp.exr'); o.open(out+'.tmp.exr', sp); o.write_image(I.astype(np.float32)); o.close(); os.replace(out+'.tmp.exr', out); print(f'  f{f} {len(R)} box', flush=True)
if os.path.exists(T+'.exr'): os.remove(T+'.exr')
print(shot, 'DONE %.0fs' % (time.time()-t0), 'share of picture %.3f' % (px/W/H/max(1, f1-f0+1)), flush=True)

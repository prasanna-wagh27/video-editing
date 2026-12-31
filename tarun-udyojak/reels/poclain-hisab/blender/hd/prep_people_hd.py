"""Five Indian men for the HD reel, made with MakeHuman/MPFB: python3 prep_people_hd.py <pal|con|opr|mec|own2> -> assets/people/<who>.blend
Needs the MPFB add-on and the MakeHuman asset packs in its data folder. Strand hair, brows and moustache are grown here."""
import bpy, sys, os, glob, math, importlib, numpy as np
from mathutils import Vector, Matrix; from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)); who = sys.argv[1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')
S_ = lambda n, c: getattr(importlib.import_module('bl_ext.user_default.mpfb.services.'+n), c); HS = S_('humanservice', 'HumanService'); TS = S_('targetservice', 'TargetService'); FS = S_('faceservice', 'FaceService'); LOC = S_('locationservice', 'LocationService')
A = '/root/.config/blender/5.3/mpfb/data/'; RNG = np.random.default_rng(sum(map(ord, who)))
both = lambda n, v: {f'eyes/r-eye-{n}': v, f'eyes/l-eye-{n}': v}; chk = lambda n, v: {f'cheek/r-cheek-{n}': v, f'cheek/l-cheek-{n}': v}
BASE = {'nose/nose-hump-incr': .18, 'nose/nose-width3-incr': .22, 'nose/nose-volume-incr': .2, **both('scale-incr', .22), **both('bag-incr', .2), 'mouth/mouth-lowerlip-volume-incr': .25, 'mouth/mouth-upperlip-height-incr': .15}
W = dict(
 pal=dict(m=dict(gender=1, age=.53, muscle=.56, weight=.50, height=.53, proportions=.62, race=(.22,.60,.18)), skin='young_caucasian_male', t={**BASE, 'head/head-oval': .5, 'nose/nose-scale-vert-decr': .15, **chk('volume-incr', .18), 'chin/chin-jaw-drop-decr': .2}, cl=['namuhekam_male_polo_shirt','punkduck_male_classic_jeans','shoes04'], hair='side', brow=1.0, mou=.0, beard=.55, grey=0, line=0),
 con=dict(m=dict(gender=1, age=.70, muscle=.45, weight=.80, height=.50, proportions=.45, race=(.22,.60,.18)), skin='middleage_caucasian_male', t={**BASE, 'nose/nose-scale-horiz-incr': .35, 'nose/nose-volume-incr': .4, 'head/head-fat-incr': .45, 'neck/neck-double-incr': .4, **chk('volume-incr', .4), **both('bag-incr', .5), 'head/head-age-incr': .2, 'stomach/stomach-pregnant-incr': .22}, cl=['elvs_male_shirt_untucked_bd1','mindfront_male_trousers_1','mindfront_shoes_oxford_male'], hair='thin', brow=1.2, mou=1.0, beard=.25, grey=.28, line=.02),
 opr=dict(m=dict(gender=1, age=.58, muscle=.62, weight=.52, height=.50, proportions=.55, race=(.25,.50,.25)), skin='middleage_caucasian_male', t={**BASE, 'head/head-rectangular': .35, **chk('bones-incr', .3), 'nose/nose-width3-incr': .4}, cl=['namuhekam_male_polo_shirt','punkduck_male_classic_jeans','shoes05'], hair='short', brow=1.1, mou=.75, beard=.6, grey=.03, line=0),
 mec=dict(m=dict(gender=1, age=.50, muscle=.55, weight=.44, height=.47, proportions=.55, race=(.25,.45,.30)), skin='young_caucasian_male', t={**BASE, 'head/head-oval': .3, **chk('volume-decr', .25), 'nose/nose-width3-incr': .3}, cl=['namuhekam_male_polo_shirt','punkduck_male_classic_jeans','shoes02'], hair='short', brow=1.0, mou=.35, beard=.45, grey=0, line=0),
 own2=dict(m=dict(gender=1, age=.62, muscle=.52, weight=.66, height=.56, proportions=.5, race=(.22,.62,.16)), skin='middleage_caucasian_male', t={**BASE, 'head/head-square': .3, 'nose/nose-curve-convex': .3, 'head/head-fat-incr': .2}, cl=['elvs_male_shirt_untucked_bd1','mindfront_male_trousers_1','mindfront_shoes_oxford_male'], hair='side', brow=1.1, mou=.9, beard=.35, grey=.10, line=.008))[who]
d = TS.get_default_macro_info_dict(); m = dict(W['m']); r = m.pop('race'); d.update(m); d['race'] = dict(asian=r[0], caucasian=r[1], african=r[2]); b = HS.create_human(macro_detail_dict=d)
TD = LOC.get_mpfb_data('targets')
for t, v in W['t'].items():
    f = f'{TD}/{t}.target.gz'; TS.load_target(b, f if os.path.exists(f) else f[:-3], weight=v, name=os.path.basename(t))
TS.bake_targets(b); FU = 'browDownLeft browDownRight browInnerUp browOuterUpLeft browOuterUpRight cheekSquintLeft cheekSquintRight eyeBlinkLeft eyeBlinkRight eyeSquintLeft eyeSquintRight eyeWideLeft eyeWideRight jawOpen mouthClose mouthFrownLeft mouthFrownRight mouthSmileLeft mouthSmileRight mouthPucker mouthStretchLeft mouthStretchRight mouthPressLeft mouthPressRight noseSneerLeft noseSneerRight mouthDimpleLeft mouthDimpleRight'.split()
arm = HS.add_builtin_rig(b, 'game_engine'); HS.set_character_skin(A+f"skins/{W['skin']}/{W['skin']}.mhmat", b)
def add(t, n, sub=1): f = glob.glob(A+f'{t}/{n}/*.mhclo'); o = HS.add_mhclo_asset(f[0], b, asset_type=dict(eyes='Eyes', eyelashes='Eyelashes', teeth='Teeth', clothes='Clothes')[t], subdiv_levels=sub); o.name = n; return o
eyes = add('eyes', 'high-poly', 0); _ei = bpy.data.images.load(A+'eyes/materials/brown_eye.png'); [setattr(n_, 'image', _ei) for m_ in eyes.data.materials for n_ in m_.node_tree.nodes if n_.type == 'TEX_IMAGE']; eyes.data.materials.append(bpy.data.materials.new('cornea')); _uv = eyes.data.uv_layers[0].data
for _p in eyes.data.polygons:
    if all(_uv[_i].uv[0] > .86 and _uv[_i].uv[1] < .14 for _i in _p.loop_indices): _p.material_index = 1
lash = add('eyelashes', 'eyelashes01', 0); teeth = add('teeth', 'teeth_base', 0); cl = [add('clothes', c, 1) for c in W['cl']]
for k in FU: TS.load_target(b, A+f'targets/faceunits/{k}.target', weight=0, name=k)
FS.interpolate_targets(b); b.name = 'body'; eyes.name = 'eyes'; lash.name = 'lash'; teeth.name = 'teeth'
for o in cl:
    if o.data.shape_keys: o.shape_key_clear()
# the shirt hangs outside the trousers: cut the hidden top of the trousers, ease the hem outwards
import bmesh
def _co(o): a = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', a); return a.reshape(-1,3)
sh, tr = _co(cl[0]), _co(cl[1]); hip = arm.data.bones['pelvis'].head_local; tor = (abs(sh[:,0]) < .26) & (sh[:,2] < hip.z+.12); sec = lambda p: ((np.arctan2(p[:,1]-hip.y, p[:,0])+math.pi)/(2*math.pi)*24).astype(int) % 24
hem = np.array([sh[tor][sec(sh[tor]) == i][:,2].min() if (sec(sh[tor]) == i).any() else 9 for i in range(24)]); hem = np.minimum(hem, np.minimum(np.roll(hem,1), np.roll(hem,-1))) if False else np.maximum(hem, np.maximum(np.roll(hem,1), np.roll(hem,-1))); bm = bmesh.new(); bm.from_mesh(cl[1].data); bm.verts.ensure_lookup_table(); kill = tr[:,2] > hem[sec(tr)]+.05; print('hem', hem.round(2)); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.where(kill)[0]], context='VERTS'); bm.to_mesh(cl[1].data); bm.free()
r_ = np.hypot(sh[:,0], sh[:,1]-hip.y)+1e-6; k_ = np.clip((hem[sec(sh)]+.20-sh[:,2])/.20, 0, 1)*tor*.014; sh[:,0] += sh[:,0]/r_*k_; sh[:,1] += (sh[:,1]-hip.y)/r_*k_; cl[0].data.vertices.foreach_set('co', sh.ravel())
# gaze: small turns of each eyeball as shape keys
if not eyes.data.shape_keys: eyes.shape_key_add(name='Basis')
co = np.empty(len(eyes.data.vertices)*3); eyes.data.vertices.foreach_get('co', co); co = co.reshape(-1,3)
for nm, ax, an in (('gazeL',2,.30),('gazeR',2,-.30),('gazeU',0,-.22),('gazeD',0,.22)):
    q = co.copy()
    for s in (co[:,0] > 0, co[:,0] <= 0): c = (co[s].min(0)+co[s].max(0))/2; R = np.array(Matrix.Rotation(an, 3, 'XYZ'[ax])); q[s] = (co[s]-c)@R.T+c
    k = eyes.shape_key_add(name=nm, from_mix=False); k.data.foreach_set('co', q.ravel()); k.value = 0
# ---------- strands: roots on the skin, combed along a flow, kept off the skin
def helper_free(o):
    g = o.vertex_groups.get('body'); gi = g.index; keep = np.array([any(x.group == gi for x in v.groups) for v in o.data.vertices]); return keep
keep = helper_free(b); v = np.empty(len(b.data.vertices)*3); b.data.vertices.foreach_get('co', v); v = v.reshape(-1,3); F_ = [tuple(p.vertices) for p in b.data.polygons if all(keep[i] for i in p.vertices)]; bvh = BVHTree.FromPolygons([tuple(x) for x in v], F_)
ec = [(co[s].min(0)+co[s].max(0))/2 for s in (co[:,0] > 0, co[:,0] <= 0)]; E = (ec[0]+ec[1])/2; top = v[keep][:,2].max(); hd = keep & (v[:,2] > E[2]-.12) & (abs(v[:,0]) < .11); hv = v[hd]; C0 = np.array([0, (hv[:,1].min()+hv[:,1].max())/2+.01, E[2]+.02]); U = top-E[2]; back = hv[:,1].max(); front = hv[hv[:,2] > E[2]+.03][:,1].min(); print('eyes', E.round(3), 'top', top, 'front', front, 'back', back)
tri = np.array([t for f in F_ for t in ((f[0],f[1],f[2]), (f[0],f[2],f[3]) if len(f) == 4 else (f[0],f[1],f[2])) if v[f[0],2] > E[2]-.16 and abs(v[f[0],0]) < .12]); P0, P1, P2 = v[tri[:,0]], v[tri[:,1]], v[tri[:,2]]; ar = np.linalg.norm(np.cross(P1-P0, P2-P0), axis=1)
def roots(n, dens):
    ce = (P0+P1+P2)/3; nn0 = np.cross(P1-P0, P2-P0); nn0 /= np.linalg.norm(nn0, axis=1)[:,None]+1e-12; near = np.zeros(len(tri), bool)
    for q in (P0, P1, P2, ce, (P0+P1)/2, (P1+P2)/2): near |= dens(q, nn0) > 0
    w = ar*near; K_ = n*8; i = RNG.choice(len(tri), K_, p=w/w.sum()); a, c = RNG.random((2, K_)); s = a+c > 1; a[s], c[s] = 1-a[s], 1-c[s]; p = P0[i]+(P1[i]-P0[i])*a[:,None]+(P2[i]-P0[i])*c[:,None]; nn = np.cross(P1[i]-P0[i], P2[i]-P0[i]); nn /= np.linalg.norm(nn, axis=1)[:,None]+1e-12; k = RNG.random(len(p)) < dens(p, nn); return p[k][:n], nn[k][:n]
def grow(p, n, flow, L, lift, seg=7, rad=.00006, jit=.075, gap=.0008, clump=0):
    """march each strand along flow(position, normal, t), staying lift(t) above the skin"""
    N_ = len(p); out = np.empty((N_, seg, 3)); out[:,0] = p-n*.0006; q = p.copy(); nn = n.copy(); J = RNG.normal(0, jit, (N_,3)); cl_ = RNG.random(N_)
    for s in range(1, seg):
        t = s/(seg-1); f = flow(q, nn, t)+J*(1+t); f -= nn*(f*nn).sum(1)[:,None]; f /= np.linalg.norm(f, axis=1)[:,None]+1e-9; q = q+f*(L/(seg-1))[:,None]; h = lift(p, t)*(.75+.5*cl_)
        for i in range(N_):
            c, m_, _, _ = bvh.find_nearest(q[i]); nn[i] = m_ if m_.dot(Vector(q[i])-Vector(C0)) > 0 or abs(q[i][1]-C0[1]) > .06 else nn[i]; q[i] = np.array(c)+np.array(m_)*max(gap, h[i] if np.ndim(h) else h)
        out[:,s] = q
    if clump:
        from scipy.spatial import cKDTree; g = RNG.choice(N_, clump, replace=False); i = g[cKDTree(p[g]).query(p+RNG.normal(0, .0008, p.shape))[1]]; t = np.linspace(0, 1, seg)[None,:,None]; k = .72*t**1.3*RNG.uniform(.55, 1.15, (N_,1,1)); tgt = out[i]+(p-p[i])[:,None,:]*(1-.55*t); out = out*(1-k)+tgt*k
    return out
def curves(name, S, r0, r1=.25):
    c = bpy.data.hair_curves.new(name); n, s, _ = S.shape; c.add_curves([s]*n); c.points.foreach_set('position', S.astype(np.float32).ravel()); rr = np.tile(np.linspace(1, r1, s), n)*np.repeat(r0*RNG.uniform(.7, 1.2, n), s); at = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); at.data.foreach_set('value', rr.astype(np.float32)); rd = c.attributes.new('rnd', 'FLOAT', 'CURVE'); rd.data.foreach_set('value', RNG.random(n).astype(np.float32)); o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); print(name, n); return o
sm = lambda x, a, b_: np.clip((x-a)/(b_-a), 0, 1)**2*(3-2*np.clip((x-a)/(b_-a), 0, 1))
hl = E[2]+.066+W['line']       # hair line height above the forehead
def scalp(p, n):
    x, y, z = p.T; fr = sm(y, front+.020, front+.060); tem = hl-.004+.012*np.cos(x*40)          # forehead line, side burns, nape
    line = np.where(y < front+.045, tem-.016*sm(abs(x), .03, .06)*0, 0); side = sm(z, E[2]-.028, E[2]-.010)*sm(y, C0[1]-.034, C0[1]-.022); nap = sm(y, C0[1]+.03, C0[1]+.05)*sm(z, E[2]-.095, E[2]-.070); up = sm(z, tem-.004, tem+.006)*1.0
    up = up*np.where(abs(x) > .048, sm(y, C0[1]-.080, C0[1]-.068), 1); ear = ((abs(x) > .066) & (z < E[2]+.028) & (abs(y-C0[1]-.004) < .030)); d_ = np.maximum(np.maximum(up, side), nap); d_[ear] = 0; return d_
if W['hair'] == 'thin': dens = lambda p, n: scalp(p, n)*(1-.985*sm(p[:,2], E[2]+.060, E[2]+.085)*sm(-p[:,1], -(back-.035), -(back-.055)))
elif who == 'opr': dens = lambda p, n: scalp(p, n)*(p[:,2] < E[2]+.034)
else: dens = scalp
part = -.028; PR = {'side': (52000, .046, .013), 'short': (46000, .022, .008), 'thin': (17000, .026, .007)}[W['hair']]
def flow(q, n, t):
    x, y, z = q.T; f = np.zeros_like(q); hi = sm(z, E[2]+.05, E[2]+.09); sd = np.sign(x-part); f[:,0] = hi*(.85*sd)*(.6 if W['hair'] != 'short' else .25); f[:,1] = hi*(.55-1.0*sm(-y, -(front+.05), -(front+.015))*(W['hair'] == 'short'))+(1-hi)*.35; f[:,2] = -(1-hi)*1.0+hi*.15*(y < front+.05); return f
def lift(p, t):
    hi = sm(p[:,2], E[2]+.035, E[2]+.085); frt = sm(-p[:,1], -(front+.075), -(front+.03)); return (.0016+PR[2]*hi*(1+.55*frt))*math.sin(min(1, t*1.25)*math.pi/2)+.0004
p, n = roots(PR[0], dens); hi = sm(p[:,2], E[2]+.03, E[2]+.08); hr = curves('hair', grow(p, n, flow, (PR[1]*(.42+.58*hi))*RNG.uniform(.75, 1.15, len(p)), lift, clump=1500), .000105)
# eyebrows
def brow(p, n):
    x = abs(p[:,0]); u = (x-.016)/.040; zc = E[2]+.0205+.0065*np.sin(np.clip(u, 0, 1)*2.1)-.0035*u; w_ = .0048*(1-.62*np.clip(u, 0, 1))*W['brow']; return ((u > 0) & (u < 1) & (abs(p[:,2]-zc) < w_) & (p[:,1] < C0[1]))*1.0
p, n = roots(1100, brow); fb = lambda q, nn, t: np.c_[np.sign(q[:,0])*(.95), 0*q[:,0], .55*(1-abs(q[:,0])/.045)-.10]; objs = [hr, curves('brow', grow(p, n, fb, RNG.uniform(.007,.0115,len(p)), lambda p, t: .0012*math.sin(t*3)+.0003, 5, jit=.16, gap=.0003), .00006)]
# mouth position from the lips: the lowest point between nose tip and chin on the centre line, taken from the upper-lip group of the face units
mk = b.data.shape_keys.key_blocks; kb = np.empty(len(v)*3); mk['Basis'].data.foreach_get('co', kb); kj = np.empty(len(v)*3); mk['mouthPucker'].data.foreach_get('co', kj); dl = np.linalg.norm((kj-kb).reshape(-1,3), axis=1)*keep; w_ = dl > dl.max()*.55; Mz = np.average(v[w_][:,2], weights=dl[w_]); My = v[w_][:,1].min(); nz = v[keep & (abs(v[:,0]) < .012) & (v[:,2] > Mz+.008) & (v[:,2] < E[2])]; tip = nz[nz[:,1].argmin()]; print('mouth z', Mz, 'nose tip', tip)
nb = Mz+(tip[2]-Mz)*.62
if W['mou'] > 0:
    def mou(p, n): x = abs(p[:,0]); u = x/.031; top_ = nb-.001-.0095*u**1.6; bot = Mz+.0062-.0085*u**2; return ((u < 1) & (p[:,2] < top_) & (p[:,2] > bot) & (p[:,1] < tip[1]+.034))*(.25+.75*np.clip(x/.004, 0, 1))
    p, n = roots(int(3600*W['mou']), mou); fm = lambda q, nn, t: np.c_[np.sign(q[:,0])*(.25+1.0*np.clip(abs(q[:,0])/.02, 0, 1)), 0*q[:,0], -1.0+.45*np.clip(abs(q[:,0])/.03, 0, 1)]; objs.append(curves('mou', grow(p, n, fm, RNG.uniform(.007,.0125,len(p)), lambda p, t: .0022*math.sin(t*2.6)+.0004, 6, jit=.15, gap=.0004), .000065))
def stub(p, n): x = abs(p[:,0]); jaw = sm(-p[:,2], -(Mz+.012+.9*np.clip(x-.035, 0, 1)), -(Mz-.006+.9*np.clip(x-.035, 0, 1))); lipz = (x < .027) & (abs(p[:,2]-Mz+.002) < .0095) & (p[:,1] < tip[1]+.05); up = (x < .033) & (p[:,2] < nb) & (p[:,2] > Mz+.006); d_ = np.maximum(jaw*(p[:,2] > Mz-.062)*(p[:,1] < C0[1]+.0)*(p[:,2] < E[2]-.03), up*.9); d_[lipz] = 0; return d_*W['beard']
p, n = roots(9000, stub); objs.append(curves('stub', grow(p, n, lambda q, nn, t: np.c_[0*q[:,0], 0*q[:,0]+.2, -np.ones(len(q))], RNG.uniform(.0008,.0019,len(p)), lambda p, t: .0010*t, 2, jit=.2, gap=.0002), .000048))
hb = arm.data.bones['head']; Minv = (arm.matrix_world@hb.matrix_local@Matrix.Translation((0,hb.length,0))).inverted()
for o in objs: o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = 'head'; o.matrix_parent_inverse = Minv
# hi-vis vest: the torso of the overalls, moved out 7 mm
if who == 'opr':
    s = cl[0]; me = s.data; vv = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', vv); vv = vv.reshape(-1,3); j = lambda n_: arm.data.bones[n_].head_local; zs = j('upperarm_l').z; xw = j('upperarm_l').x; zl = j('pelvis').z-.06; ins = (abs(vv[:,0]) < xw+.05) & (vv[:,2] > zl-.05) & (vv[:,2] < zs+.10); arm['vest'] = [float(xw), float(zs), float(zl)]; o = s.copy(); o.data = me.copy(); o.name = 'vest'; bpy.context.scene.collection.objects.link(o)
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); neck = lambda c: c.z > zs+.035 and abs(c.x) < .062 or (c.y < 0 and abs(c.x) < .018+.45*max(0, c.z-(zs-.10)) and c.z > zs-.13); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(ins[x.index] for x in f.verts)], context='FACES'); bm.normal_update(); [setattr(x, 'co', x.co+x.normal*.008) for x in bm.verts]; bm.to_mesh(o.data); bm.free(); sd = o.modifiers.new('sol', 'SOLIDIFY'); sd.thickness = .003; sd.offset = 1
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.array([x.co[:] for x in o.data.vertices], np.float32).ravel()); print(o.name, len(o.data.vertices), [(m_.name, m_.type) for m_ in o.modifiers], [s.material.name for s in o.material_slots])
import json; arm.name = 'rig'; arm['meta'] = json.dumps(dict(eye=E.tolist(), mouth=[0, float(My), float(Mz)], tip=tip.tolist(), top=float(top), front=float(front), back=float(back), grey=W['grey'], who=who))
os.makedirs(H+'/assets/people', exist_ok=True); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f'{H}/assets/people/{who}.blend', compress=True)

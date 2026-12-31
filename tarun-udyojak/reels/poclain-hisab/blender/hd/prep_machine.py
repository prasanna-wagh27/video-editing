"""Split the scanned-detail excavator (obj/excavator.glb, sloumod, CC-BY) into moving parts and save assets/machine.blend.
Every part's mesh is in the frame of its own joint: x along the part, z up, y to the left. Scale 1.2 = real 20-ton size."""
import bpy, numpy as np, math, os, sys
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
A = os.path.dirname(os.path.abspath(__file__))+'/assets'; K = 1.2
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=A+'/obj/excavator.glb'); bpy.context.view_layer.update()
O = [o for o in bpy.context.scene.objects if o.type == 'MESH']; V = []; L = []; LS = []; LT = []; UV = []; NR = []; MI = []; E = []; mats = []; nv = nl = 0
for o in O:
    me = o.data; M = np.array(o.matrix_world); n = len(me.vertices); v = np.empty(n*3); me.vertices.foreach_get('co', v); v = v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); ls = np.empty(len(me.polygons), int); me.polygons.foreach_get('loop_start', ls); lt = np.empty(len(me.polygons), int); me.polygons.foreach_get('loop_total', lt)
    uv = np.empty(len(li)*2); me.uv_layers[0].data.foreach_get('uv', uv); nn = np.empty(len(li)*3); me.corner_normals.foreach_get('vector', nn); nn = nn.reshape(-1,3)@np.linalg.inv(M[:3,:3]); nn /= np.linalg.norm(nn, axis=1, keepdims=True)+1e-9; e = np.empty(len(me.edges)*2, int); me.edges.foreach_get('vertices', e)
    m = me.materials[0].name.replace('06-', ''); mats.append(m) if m not in mats else None; V.append(v); L.append(li+nv); LS.append(ls+nl); LT.append(lt); UV.append(uv.reshape(-1,2)); NR.append(nn); MI.append(np.full(len(ls), mats.index(m))); E.append(e.reshape(-1,2)+nv); nv += n; nl += len(li)
V, L, LS, LT, UV, NR, MI, E = map(np.concatenate, (V, L, LS, LT, UV, NR, MI, E))
_, first, inv = np.unique((V*20000).round().astype(np.int64), axis=0, return_index=True, return_inverse=True); E = np.concatenate([E, np.c_[np.arange(nv), first[inv.ravel()]]]); n, lab = connected_components(coo_matrix((np.ones(len(E)), (E[:,0], E[:,1])), shape=(nv,)*2), directed=False)
W = np.c_[1.77-V[:,1], V[:,0], V[:,2]]*K; NR = np.c_[-NR[:,1], NR[:,0], NR[:,2]]                      # x forward, slew axis at 0
q = lambda y, z: np.array([(1.77-y)*K, z*K])
J = dict(boom=q(1.25,1.50), arm=q(-2.80,3.645), bucket=q(-2.62,1.22), bc0=q(1.0,1.205), bc1=q(.24,3.07), ac0=q(-.52,3.58), ac1=q(-3.32,4.46), kc0=q(-3.42,3.20), kc1=q(-2.89,1.05), idler=q(-2.69,1.58), pin=q(-2.475,.805))
lo = np.full((n,3), 9e9); hi = -lo; np.minimum.at(lo, lab, W); np.maximum.at(hi, lab, W); cen = (lo+hi)/2; order = np.argsort(lab, kind='stable'); cut = np.searchsorted(lab[order], np.arange(n+1)); vs = lambda c: W[order[cut[c]:cut[c+1]]]
G = {}; matc = np.zeros(n, int); fc = lab[L[LS]]; matc[fc] = MI
def cylinder(nm, a, b, frac, y, r):
    d = b-a; ln = np.hypot(*d); d = d/ln
    for c in range(n):
        if lo[c,1] < y[0]*K or hi[c,1] > y[1]*K or c in G: continue
        p = vs(c)[:, [0,2]]-a; t = p@d/ln; s = abs(p@np.array([-d[1], d[0]])); 
        if s.max() < r*K and t.min() > -.12 and t.max() < 1.12:
            ext = t.max()-t.min()
            if ext > .8 or t.min() > frac+.04: G[c] = nm+('_mix' if ext > .8 else '_rod')
            elif t.max() < frac+.06: G[c] = nm+'_bar'
DROPX = lambda c: hi[c,0] > (1.77+3.56)*K
box = lambda c, x0, x1, z0, z1: lo[c,0] >= (1.77-x1)*K-1e-6 and hi[c,0] <= (1.77-x0)*K+1e-6 and lo[c,2] >= z0*K-1e-6 and hi[c,2] <= z1*K+1e-6
size = (hi-lo).max(1)/K; big = {}
for c in range(n):      # seeds by hand from the side view
    m = mats[matc[c]]; b = lambda *a: box(c, *a)
    if DROPX(c) and size[c] < .5: G[c] = 'drop'
    elif hi[c,2] < .93*K and cen[c,0] < (1.77+.4)*K: G[c] = 'under'
    elif b(-3.76,-1.70,2.78,4.23) and size[c] > 1.4 and m == 'steel': G[c] = 'drop'      # hoses across the elbow: replaced by flexible ones
    elif m == 'body_yellow' and b(-2.31,1.42,1.36,3.74) and size[c] > 3: G[c] = 'boom'
    elif m == 'body_yellow' and b(-3.54,-2.50,1.10,4.41) and size[c] > 3: G[c] = 'arm'
    elif m == 'body_black' and b(-2.70,-1.50,.60,1.66): G[c] = 'bucket'
    elif m == 'body_yellow' and b(-2.98,-2.40,.73,1.13): G[c] = 'link'
    elif lo[c,0] > 0 and hi[c,0] < 9 and cen[c,0] < (1.77-.75)*K and (m in ('black','black_elements','inside','glass','shield','gum') or (m in ('body_yellow','body_black') and size[c] > .5)): G[c] = 'upper'
    elif cen[c,0] < (1.77-.6)*K and hi[c,2] > .9*K and size[c] > .35 and m != 'steel': G[c] = 'upper'
for c in list(G):
    if G[c] == 'boom' or G[c] == 'arm': continue
for nm, a, b, f, y, r in (('ac','ac0','ac1',.60,(-.16,.12),.135),('kc','kc0','kc1',.60,(-.16,.12),.13)): cylinder(nm, J[a], J[b], f, y, r)
for s, y in (('L',(.10,.38)),('R',(-.45,-.17))): cylinder('b'+s, J['bc0'], J['bc1'], .74, y, .14)
P = {c: vs(c) for c in range(n)}
for c in range(n):      # idler links: between the stick and the ram's lower pin
    if c not in G and box(c, -3.02,-2.58,.96,1.68): G[c] = 'idler'
seeds = {g: cKDTree(np.concatenate([P[c] for c in G if G[c] == g])) for g in ('upper','boom','arm','bucket','under','link')}
for c in range(n):
    if c not in G: p = P[c][::max(1, len(P[c])//12)]; G[c] = min(seeds, key=lambda g: seeds[g].query(p)[0].mean())
cnt = {}; [cnt.__setitem__(G[c], cnt.get(G[c], 0)+1) for c in range(n)]; print(cnt)
fr = lambda o, t: (o, math.atan2(*(t-o)[::-1]))      # frame: origin, angle of its x axis in the side plane
FR = dict(under=(np.zeros(2),0), upper=(np.zeros(2),0), boom=fr(J['boom'],J['arm']), arm=fr(J['arm'],J['bucket']), bucket=(J['bucket'],0), link=fr(J['kc1'],J['pin']), idler=fr(J['idler'],J['kc1']))
for k, a, b in (('ac','ac0','ac1'),('kc','kc0','kc1'),('bL','bc0','bc1'),('bR','bc0','bc1')): FR[k+'_bar'] = fr(J[a],J[b]); FR[k+'_rod'] = fr(J[b],J[a])
for o in O: bpy.data.objects.remove(o)
MT = [bpy.data.materials.new('x_'+m) for m in mats]; keep = set()
GF = np.array([G[c] for c in fc], dtype=object); mixf = np.array([g.endswith('_mix') for g in GF]); isY = MI == mats.index('body_yellow'); CF = np.add.reduceat(W[L], LS)/LT[:,None]; CY = dict(ac=('ac0','ac1',.60), kc=('kc0','kc1',.60), bL=('bc0','bc1',.74), bR=('bc0','bc1',.74))
def _t(i): a, b, f = CY[GF[i][:2]]; d = J[b]-J[a]; return ((CF[i][[0,2]]-J[a])@d)/(d@d) < f+.05
for i in np.where(mixf & isY)[0]: GF[i] = GF[i][:2]+('_bar' if _t(i) else '_rod')
GF[mixf & ~isY] = [g[:2]+'_rod' for g in GF[mixf & ~isY]]
for g, (o, a) in FR.items():
    f = GF == g; 
    if not f.any(): print('EMPTY', g); continue
    ls, lt = LS[f], LT[f]; li = np.concatenate([np.arange(s, s+t) for s, t in zip(ls, lt)]); u, iv = np.unique(L[li], return_inverse=True); ca, sa = math.cos(a), math.sin(a); R = np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]]); v = (W[u]-[o[0],0,o[1]])@R.T; nn = NR[li]@R.T
    if g.endswith('_rod'):      # shaft shortened inside the barrel, so it never pokes out behind when the ram closes
        Lr = np.hypot(*(J[dict(ac='ac0',kc='kc0',bL='bc0',bR='bc0')[g[:2]]]-J[dict(ac='ac1',kc='kc1',bL='bc1',bR='bc1')[g[:2]]])); lim = Lr*.60; v[:,0] = np.minimum(v[:,0], lim)
    me = bpy.data.meshes.new('hd_'+g); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(len(li)); me.loops.foreach_set('vertex_index', iv.ravel()); me.polygons.add(len(lt)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(lt)[:-1]]); [me.materials.append(m) for m in MT]; me.polygons.foreach_set('material_index', MI[f]); me.polygons.foreach_set('use_smooth', np.ones(len(lt), bool)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', UV[li].ravel()); me.update(); me.normals_split_custom_set(nn.tolist()); ob = bpy.data.objects.new('hd_'+g, me); bpy.context.scene.collection.objects.link(ob); print(g, len(lt), v.min(0).round(2), v.max(0).round(2))
import json; ROOT = {k: v.tolist() for k, v in J.items()}; json.dump(ROOT, open(A+'/machine.json', 'w'))
bpy.ops.wm.save_as_mainfile(filepath=A+'/machine.blend', compress=True)

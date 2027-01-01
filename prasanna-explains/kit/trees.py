"""light realistic trees made from the CC0 Poly Haven jacaranda scan: real branches, and every n-th real leaf cluster as one opaque leaf card.
tree_real(k) -> object about 1 unit = 1 m, 9 m tall, origin at the foot; use as prototypes for real.scatter()."""
import json, os, sys, numpy as np
from real import *
JD = PH+'jacaranda_tree/'
def _acc(g, B, i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; T = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a['componentType']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]
    return np.frombuffer(B, T, a['count']*n, v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, n)
def _islands(V, F):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n = len(V); return connected_components(coo_matrix((np.ones(len(F)*2, np.int8), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (n, n)), directed=False)[1]
def _parts():
    g = json.load(open(JD+'jacaranda_tree.gltf')); B = open(JD+'jacaranda_tree.bin', 'rb').read(); P = g['meshes'][0]['primitives']; up = lambda V: np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1).astype(np.float64)
    V, F = up(_acc(g, B, P[2]['attributes']['POSITION'])), _acc(g, B, P[2]['indices']).reshape(-1, 3).astype(np.int64); l = _islands(V, F); used = np.unique(l[F[:, 0]]); m = np.full(l.max()+1, -1); m[used] = np.arange(len(used)); l = m[l]; k = l >= 0; V, l = V[k], l[k]; n = np.bincount(l); c = np.stack([np.bincount(l, V[:, i])/n for i in range(3)], 1); D_ = V-c[l]
    M = np.zeros((len(n), 3, 3))
    for i in range(3):
        for j in range(3): M[:, i, j] = np.bincount(l, D_[:, i]*D_[:, j])/n
    w, e = np.linalg.eigh(M); ax, bx = e[:, :, 2], e[:, :, 1]; la, lb = np.sqrt(w[:, 2])*2, np.sqrt(w[:, 1])*2        # leaf plane and size
    T = []
    for q in (0, 1):
        V, F = up(_acc(g, B, P[q]['attributes']['POSITION'])), _acc(g, B, P[q]['indices']).reshape(-1, 3).astype(np.int64); l = _islands(V, F); sz = np.array([0.]*(l.max()+1)); np.maximum.at(sz, l, np.linalg.norm(V-V.mean(0), axis=1)*0+V[:, 2])
        T.append((V, F, l))
    # trunk and limbs, thinned by vertex clustering
    V, F, _ = T[1]; h = .16; key = np.floor(V/h).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); n = np.bincount(inv); W = np.stack([np.bincount(inv, V[:, i])/n for i in range(3)], 1); F2 = inv[F]; F2 = F2[(F2[:, 0] != F2[:, 1])&(F2[:, 1] != F2[:, 2])&(F2[:, 0] != F2[:, 2])]; F2 = np.unique(np.sort(F2, 1), axis=0, return_index=True)[1]; Fk = inv[F]; Fk = Fk[(Fk[:, 0] != Fk[:, 1])&(Fk[:, 1] != Fk[:, 2])&(Fk[:, 0] != Fk[:, 2])][F2]
    return c, ax, bx, la, lb, W, Fk
def parts(): return cached(('jtree', 3), _parts)
def tree_real(k=0, leaves=16000, a='#2f4a1c', b='#6f8a3a', H=9.0, ls=1.0, seed=None):
    c, ax, bx, la, lb, W, Fk = parts(); r = np.random.default_rng(100+k if seed is None else seed); n = min(leaves, len(c)); q = r.choice(len(c), n, replace=False); g = ls*1.05*(len(c)/n)**.44; sc = H/19.0
    lob = r.uniform(-1, 1, (3, 3)); warp = lambda P: P*(1+.13*np.sin(P@lob.T*.32+k*1.7))*np.array([r_x, r_y, 1.0]); r_x, r_y = r.uniform(.72, .98, 2)
    C_ = warp(c[q]); A = ax[q]*np.clip(la[q], .05, .16)[:, None]*g*1.15; B = bx[q]*np.clip(lb[q], .04, .12)[:, None]*g; V = np.stack([C_-A, C_-B*.9-A*.1, C_+A, C_+B*.9-A*.1], 1).reshape(-1, 3)*sc; Fc = np.arange(4*n).reshape(-1, 4)
    me = D().meshes.new('rt%d' % k); T_ = warp(W)*sc; nv = len(V); allv = np.concatenate([V, T_]).astype(np.float32); me.vertices.add(len(allv)); me.vertices.foreach_set('co', allv.ravel()); li = np.concatenate([Fc.ravel(), (Fk+nv).ravel()]).astype(np.int32); me.loops.add(len(li)); me.loops.foreach_set('vertex_index', li); nf = n+len(Fk); me.polygons.add(nf); me.polygons.foreach_set('loop_start', np.concatenate([np.arange(n)*4, 4*n+np.arange(len(Fk))*3]).astype(np.int32)); me.materials.append(leafmat(a, b, 9)); me.materials.append(simple('#6a5a49', .95, name='bark', bump=.4)); me.polygons.foreach_set('material_index', np.concatenate([np.zeros(n), np.ones(len(Fk))]).astype(np.int32)); me.update(); me.validate()
    # shade leaves like a full crown: normals point away from the crown centre, mixed with the card
    o = D().objects.new('rt%d' % k, me); return o
def grove(P, S, name='gr', n=5, leaves=12000, seed=0, a='#2f4a1c', b='#6f8a3a', ls=1.0): return scatter(name, [tree_real(i, leaves, a, b, ls=ls) for i in range(n)], P, S, seed=seed)
if __name__ == '__main__':
    reset(); hdri('day', 200, 1.0, (44, 150), 4.6); box('g', (200, 200, 1), (0,0,-.5), pbrm('leafy_grass', 6, '#c3c095', .9, .6), None, 0)
    grove(np.array([[0,0,0],[8,5,0],[-9,9,0],[3,17,0],[-16,20,0],[14,24,0.]]), [1,.8,.9,1,.7,.9]); camera([(1, (3,-17,9), (0,3,4))], 28, 11, 18); setup(420, 740, 8); C.scene.render.filepath = sys.argv[1]; import time; t = time.time(); bpy.ops.render.render(write_still=True); print('%.1fs' % (time.time()-t))

"""Mumbai sets, real metres, origin 18.975 N 72.825 E. today(): real footprints and roads (OSM). islands(): the seven islands of the 1843 map. vellard(): the wall of 1784."""
import sys, os, pickle, math; ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(ME+'/../../atal-setu/blender'))
from sea import *
from sea import _PR
import cv2, sea as SEA_
GEO = ME+'/geo/'; IMG = CACHE+'/mum_'
def load(k): z = np.load(GEO+k+'.npz'); return {q: z[q] for q in z.files}
def ll(lat, lon): return ((lon-72.825)*111320*math.cos(math.radians(18.975)), (lat-18.975)*110650)
def samp(img, ext, x, y, order=1):
    if np.size(x) == 0: return np.zeros(np.shape(x), np.float32)
    h, w = img.shape[:2]; u = (np.asarray(x)-ext[0])/(ext[1]-ext[0])*w-.5; v = (ext[3]-np.asarray(y))/(ext[3]-ext[2])*h-.5; s = np.shape(u)
    u, v = np.atleast_2d(u).astype(np.float32), np.atleast_2d(v).astype(np.float32); mx = 30000; r = np.concatenate([cv2.remap(img, u[:, i:i+mx], v[:, i:i+mx], order, borderMode=cv2.BORDER_REPLICATE) for i in range(0, u.shape[1], mx)], 1); return r.reshape(s+img.shape[2:])
def sdf(m, r): return (cv2.distanceTransform((m > 0).astype(np.uint8), cv2.DIST_L2, 5)-cv2.distanceTransform((m == 0).astype(np.uint8), cv2.DIST_L2, 5))*r      # + inside
def save(name, a):
    p = f'{IMG}{name}.png'; cv2.imwrite(p, a); return p
def geotex(n, png, ext, color=False):
    """image laid on the map by world position"""
    m = n.add('Mapping'); n.l.new(n.add('NewGeometry').outputs['Position'], m.inputs[0]); w, h = ext[1]-ext[0], ext[3]-ext[2]; m.inputs['Scale'].default_value = (1/w, 1/h, 1); m.inputs['Location'].default_value = (-ext[0]/w, -ext[2]/h, 0); t = n.tex(png, m.outputs[0], color)
    s = n.add('SeparateColor'); n.l.new(t.outputs[0], s.inputs[0]); t.extension = 'EXTEND'; return s.outputs if not color else t.outputs[0]
def raw(name, V, F4, m, uv=None, col=None, smooth=False):
    """big quad mesh from arrays"""
    me = D().meshes.new(name); V = np.asarray(V, np.float32); F4 = np.asarray(F4, np.int32); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F4.size); me.loops.foreach_set('vertex_index', F4.ravel()); me.polygons.add(len(F4)); me.polygons.foreach_set('loop_start', np.arange(len(F4), dtype=np.int32)*F4.shape[1]); me.polygons.foreach_set('use_smooth', np.full(len(F4), smooth)); me.materials.append(m)
    if uv is not None: me.uv_layers.new().data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    if col is not None: me.attributes.new('bc', 'FLOAT_COLOR', 'FACE').data.foreach_set('color', np.asarray(col, np.float32).ravel())
    me.update(); return link(D().objects.new(name, me))
def attr(n, k='bc'): a = n.add('Attribute'); a.attribute_name = k; return a.outputs['Color']
# ------------------------------------------------------------------ plants and small things
def palm(seed=0, H=13.0, leaves=24, tri=20):
    r = np.random.default_rng(seed); V, Fc = [], []; bend = r.uniform(-1.6, 1.6, 2); n = 7
    P = [np.array([bend[0]*(i/n)**2, bend[1]*(i/n)**2, H*i/n]) for i in range(n+1)]
    for i, p in enumerate(P):
        rr = .23-.10*i/n
        for a in range(6): V.append((p[0]+rr*math.cos(a*PI/3), p[1]+rr*math.sin(a*PI/3), p[2]))
    for i in range(n): Fc += [(i*6+a, i*6+(a+1) % 6, (i+1)*6+(a+1) % 6, (i+1)*6+a) for a in range(6)]
    t = mesh('ptr', V, Fc, simple('#7d6f5c', .9, name='ptrunk', bump=.2), None); V, Fc = [], []; top = P[-1]
    for k in range(leaves):
        az = k*2.399+r.uniform(-.2, .2); el = r.uniform(-.25, 1.15); L = r.uniform(3.6, 4.8); q = []
        for i in range(tri+1): u = i/tri; q.append(top+np.array([math.cos(az)*L*u*math.cos(el*(1-.4*u)), math.sin(az)*L*u*math.cos(el*(1-.4*u)), L*(u*math.sin(el)-u*u*(.75+.3*(el > .4)))]))
        sd = np.array([-math.sin(az), math.cos(az), 0])
        for i in range(tri):                      # leaflets: pairs of drooping blades with gaps between them
            u = (i+.5)/tri; w = 1.05*math.sin(PI*(u*.86+.12))**.7; a, b = q[i], q[i]+(q[i+1]-q[i])*.62
            for s in (-1, 1): j = len(V); V += [a, b, b+s*sd*w+(b-a)*.6+np.array([0,0,-w*.5]), a+s*sd*w+(b-a)*.6+np.array([0,0,-w*.5])]; Fc.append((j,j+1,j+2,j+3))
    l = mesh('plv', V, Fc, leafmat('#1f4a16', '#5a8a2a', 7), None, False); o = join([t, l]); o.location = (0,0,-900); return o
def tetrapod(seed=0, c='#55524d'):
    V, Fc = [], []; R_ = Vector((0,0,1)); D_ = [(0,0,1)]+[(math.cos(a)*.943, math.sin(a)*.943, -.333) for a in (0, 2.094, 4.189)]; k = 9
    for d in D_:
        d = Vector(d); u = d.orthogonal().normalized(); v = d.cross(u); b = len(V)
        for L, rr in ((0,.52),(1.45,.36),(1.55,.27)): V += [tuple(d*L+(u*math.cos(2*PI*i/k)+v*math.sin(2*PI*i/k))*rr) for i in range(k)]
        for j in range(2): Fc += [(b+j*k+i, b+j*k+(i+1) % k, b+(j+1)*k+(i+1) % k, b+(j+1)*k+i) for i in range(k)]
        Fc.append(tuple(range(b+2*k, b+3*k)))
    o = mesh('tp', V, Fc, pbrm('rough_concrete', 3, c, 1, .4, .03, .4, 1.1), None, True, angle=40); o.rotation_euler = (seed*1.3, seed*2.1, 0); bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.rotation_euler = (0,0,0); o.location = (0,0,-900); return o
# ------------------------------------------------------------------ today
def facade(glassy=0):
    """UV = metres along the wall and up. Windows, balconies with dark recess, curtains, AC units, rain stains; paint from the face colour"""
    def f():
        n = N('fac'); s = n.add('SeparateXYZ'); n.l.new(n.coord('UV'), s.inputs[0]); M = n.math; bay, fl = (3.3, 3.25) if not glassy else (1.6, 3.7); u, v = M('DIVIDE', s.outputs[0], bay), M('DIVIDE', s.outputs[1], fl); iu, iv, fu, fv = M('FLOOR', u), M('FLOOR', v), M('FRACT', u), M('FRACT', v)
        cb = n.add('CombineXYZ'); n.set(cb.inputs[0], iu); n.set(cb.inputs[1], iv); wn = n.add('TexWhiteNoise'); wn.noise_dimensions = '2D'; n.l.new(cb.outputs[0], wn.inputs['Vector']); r = wn.outputs[0]; r2 = M('FRACT', M('MULTIPLY', r, 13.7))
        cb2 = n.add('CombineXYZ'); n.set(cb2.inputs[0], M('FLOOR', M('DIVIDE', iu, 3))); n.set(cb2.inputs[1], 5.0); w2 = n.add('TexWhiteNoise'); w2.noise_dimensions = '2D'; n.l.new(cb2.outputs[0], w2.inputs['Vector']); balc = M('GREATER_THAN', w2.outputs[0], .55)
        AND = lambda *a: a[0] if len(a) == 1 else M('MULTIPLY', a[0], AND(*a[1:])); GT, LT = (lambda a, b: M('GREATER_THAN', a, b)), (lambda a, b: M('LESS_THAN', a, b))
        if glassy: win = AND(GT(fu, .05), LT(fu, .95), GT(fv, .22))
        else: win = M('MAXIMUM', AND(GT(fu, .20), LT(fu, .80), GT(fv, .30), LT(fv, .80)), AND(balc, GT(fu, .05), LT(fu, .95), GT(fv, .36), LT(fv, .90)))
        col = n.mix(M('MULTIPLY', n.noise(.35, 5, .65, n.coord('Object', (1,1,.18))), .45), attr(n), srgb('#6f675c')); ledge = LT(fv, .10); col = n.mix(M('MULTIPLY', ledge, .55), col, srgb('#e9e3d6')); st = n.ramp(n.noise(1.0, 5, .7, n.coord('Object', (.55,.55,.035))), .52, .74); col = n.mix(M('MULTIPLY', st, .5), col, srgb('#4c463e'))
        ac = AND(GT(r2, .72), GT(fu, .62), LT(fu, .92), GT(fv, .12), LT(fv, .30)); col = n.mix(M('MULTIPLY', ac, .8), col, srgb('#d9d8d2'))
        gl = n.mix(M('MULTIPLY', GT(r2, .62), .55), srgb('#1f2a30') if not glassy else srgb('#26404c'), srgb('#a89c86')); lit = AND(win, LT(r, LIT[0]), GT(r, .0)); fr = AND(win, M('MAXIMUM', LT(M('ABSOLUTE', M('SUBTRACT', fu, .5)), .02), 0.0)); c = n.mix(win, col, gl); c = n.mix(fr, c, srgb('#c9c4b8'))
        n.p(Base_Color=c, Roughness=M('SUBTRACT', .82, M('MULTIPLY', win, .62)), Specular_IOR_Level=.5, Emission_Color=n.mix(r2, srgb('#ff9a3c'), srgb('#ffe3a6')), Emission_Strength=M('MULTIPLY', lit, 2.4)); n.bump(M('SUBTRACT', 1.0, win), .8, .35); return quiet(n.m)
    return pmat(('fac', glassy), f)
def roofm():
    def f():
        n = N('roof'); c, r, h = scan(n, 'concrete_floor_02', 14, None, 1, None, .5, 1.5); c = n.mix(1.0, c, n.mix(.55, attr(n), srgb('#e4ded0')), 'MULTIPLY'); c = n.mix(n.math('MULTIPLY', n.ramp(n.noise(.22, 5, .7), .45, .68), .6), c, srgb('#575149')); n.p(Base_Color=c, Roughness=.9); return n.m
    return pmat(('roofm',), f)
FRONT_ = ['#f4f1e8','#f6f3ec','#f1e6d0','#efc9ab','#f3dcb6','#e9ecea','#f0d9c8']
LIT = [0.0]; GV2 = [0]
PAINT_ = ['#e6dcc4','#ddd0b4','#e9e4d8','#d8c9ae','#c9c3b5','#e4d3bd','#cfd3cd','#d6b99a','#c8b9a8','#dcd8cf','#bfc7c8','#e2c9b2']
def buildings(ext, z0=3.4, seed=1, front=None, cx=None, nrm_=None, keepout=None, rise=None):
    """extrude the real footprints. front(x, y) -> True: art deco row, about 6 floors with real floor slabs and parapets"""
    r = np.random.default_rng(seed); W = [[], [], []]; WG = [[], [], []]; Rv, Rf, Rc = [], [], []; Sv, Sf, Sc = [], [], []; TK = []; cnt = [0, 0, 0]; nv = 0; Pp = [np.array(srgb(c)) for c in PAINT_]
    for P, a, h, h0 in pickle.load(open(GEO+'bld.pkl', 'rb')):
        c = P.mean(0)
        if not (ext[0] < c[0] < ext[1] and ext[2] < c[1] < ext[3]): continue
        k = len(P); fr = front is not None and front(*c); tall = h > 45
        if keepout is not None:
            kq = keepout(P[:,0], P[:,1]); km = float(kq.min())
            if km < -28 or kq.max() < 0: continue
            if km < 0: P = P+nrm_(c)*(-km); c = P.mean(0)
        if fr and 4 <= k <= 40:
            Q = []
            for q in range(k):
                p0, p1, p2 = P[q-1], P[q], P[(q+1) % k]; a1, a2 = p0-p1, p2-p1; l1, l2 = np.linalg.norm(a1), np.linalg.norm(a2); rr = min(4.5, .33*l1, .33*l2); cs = float(a1@a2/(l1*l2+1e-6))
                if rr < 1.2 or abs(cs) > .6: Q.append(p1); continue
                for t_ in np.linspace(0, 1, 7): Q.append((1-t_)**2*(p1+a1/l1*rr)+2*t_*(1-t_)*p1+t_**2*(p1+a2/l2*rr))
            P = np.array(Q, np.float32); k = len(P)
        if h <= 6.5: h = float(np.clip(r.normal(20, 5) if a > 160 else r.normal(12, 3.5), 6, 34)) if not fr else float(r.choice([19.9, 19.9, 23.1, 16.6]))
        if rise is not None and h < 40 and a > 220 and rise(*c) > r.random(): h = float(r.uniform(70, 175)); tall = True
        h = min(h, 290); col = (np.array(srgb(FRONT_[r.integers(0, len(FRONT_))]))*r.uniform(.9, 1.0)) if fr else Pp[r.integers(0, len(Pp))]*r.uniform(.72, 1.0); col[3] = 1; Pn = np.roll(P, -1, 0); L = np.linalg.norm(Pn-P, axis=1); s = np.r_[0, np.cumsum(L)[:-1]]+r.integers(0, 900)*3.3; T = WG if (tall and r.random() < .35) else W; t_ = 0 if T is W else 1; b = cnt[t_]; cnt[t_] += 2*k
        zb, zt = z0-.4, z0+h; T[0].append(np.r_[np.c_[P, np.full(k, zb)], np.c_[P, np.full(k, zt)]]); i = np.arange(k); j = (i+1) % k; T[1].append(np.c_[b+i, b+j, b+k+j, b+k+i]); T[2].append((np.stack([np.c_[s, np.zeros(k)], np.c_[s+L, np.zeros(k)], np.c_[s+L, np.full(k, h)], np.c_[s, np.full(k, h)]], 1).reshape(-1, 2), np.tile(col, (k, 1))))
        Rf.append((np.c_[P, np.full(k, zt)], col))
        near = cx is not None and np.hypot(c[0]-cx[0], c[1]-cx[1]) < cx[2]
        if near and k < 90:
            e = Pn-P; nr = np.stack([e[:,1], -e[:,0]], 1)/(L[:,None]+1e-6); mv = nr+np.roll(nr, 1, 0); mv /= np.maximum((mv*mv).sum(1, keepdims=True)/2, .5)
            for f in ([zt+.55]+[z0+q*3.25 for q in range(1, int(h/3.25)+1)] if fr or h < 60 else [zt+.55]):
                o = .16 if f > zt else (.75 if fr else .32); th = 1.0 if f > zt else (1.25 if fr else .34); f = f+(.85 if fr and f < zt-1 else 0); Q = P+mv*o; b2 = cnt[2]; cnt[2] += 4*k; V = np.r_[np.c_[P-mv*.15, np.full(k, f-th)], np.c_[Q, np.full(k, f-th)], np.c_[Q, np.full(k, f)], np.c_[P-mv*.15, np.full(k, f)]]; Sv.append(V)
                for q in range(3): Sf.append(np.c_[b2+q*k+i, b2+q*k+j, b2+(q+1)*k+j, b2+(q+1)*k+i])
                Sc.append(np.tile(np.r_[np.clip(col[:3]*1.1, 0, .9), 1], (3*k, 1)))
        if a > 90:
            for q in range(int(r.integers(2, 7 if near else 4))): w = r.dirichlet(np.ones(k)); p = P.T@w*.6+c*.4; TK.append((p[0], p[1], zt, r.choice([0,0,0,1,2,2,3,3,4]), r.uniform(0, 3)))
    print('footprints read', flush=True)
    for T, m in ((W, facade(0)), (WG, facade(1))):
        if T[0]: raw('bld', np.concatenate(T[0]), np.concatenate(T[1]), m, np.concatenate([x[0] for x in T[2]]), np.concatenate([x[1] for x in T[2]]))
    if Sv: raw('slab', np.concatenate(Sv), np.concatenate(Sf), pmat(('slabm',), lambda: (lambda n: (n.p(Base_Color=n.mix(n.math('MULTIPLY', n.ramp(n.noise(.6, 5, .7, n.coord('Object', (1,1,.3))), .45, .7), .5), attr(n), srgb('#5a544a')), Roughness=.8), n.m)[1])(N('slabm'))), None, np.concatenate(Sc))
    from mathutils.geometry import tessellate_polygon as tess
    V, F3, cc, b = [], [], [], 0
    for p, col in Rf:
        for t in tess([[Vector(q) for q in p.tolist()]]): F3.append((b+t[0], b+t[1], b+t[2])); cc.append(col)
        V.append(p); b += len(p)
    V = np.concatenate(V); F3 = np.array(F3); nz_ = np.cross(V[F3[:,1]]-V[F3[:,0]], V[F3[:,2]]-V[F3[:,0]])[:, 2] < 0; F3[nz_] = F3[nz_][:, ::-1]; raw('roof', V, F3, roofm(), None, np.array(cc))
    TK = np.array(TK); hut = box('hut', (3.6,3.0,2.7), (0,0,1.3), concrete('#cdc5b5', 5, 1.2), None, .05); tk = cyl('tk', (0,0,.5), (0,0,2.2), .85, simple('#16181a', .5, name='tank'), None, 16, .1); tw = box('tw', (2.6,2.0,1.4), (0,0,1.5), simple('#c8c4b8', .8, name='wtank', bump=.1), None, .05)
    sol = box('sol', (4.2,2.0,.08), (0,0,.7), simple('#12305e', .12, .3, coat=1, name='solar'), None, .01, rot=(.3,0,0)); trp = box('trp', (4.5,3.4,.12), (0,0,2.2), simple('#1c5fae', .6, name='tarp', bump=.3), None, .03, rot=(.06,.08,0))
    for o in (hut, tk, tw, sol, trp): bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.location = (0,0,0); o.location = (0,0,-900)
    scatter('roofs', [hut, tk, tw, sol, trp], TK[:, :3], np.ones(len(TK)), R=TK[:, 4], idx=TK[:, 3].astype(int)); print('buildings', len(Rf), 'slab quads', sum(len(x) for x in Sf), flush=True)
def ground_today(ext, r=.8, key='md', step=3.0):
    """land surface with roads, lane paint, parks and sand. returns g(x, y) -> metres from the shore (+ on land)"""
    G = load('ground'); E = G['ext']; w, h = int((ext[1]-ext[0])/r), int((ext[3]-ext[2])/r); u, v = np.meshgrid(ext[0]+(np.arange(w)+.5)*r, ext[3]-(np.arange(h)+.5)*r)
    f = lambda k: samp(cv2.GaussianBlur(G[k], (0,0), 1.2), E, u, v); wt = f('water'); land = (wt < 128).astype(np.uint8); S = sdf(land, r); gr, sd = f('green'), f('sand')
    lines = pickle.load(open(GEO+'lines.pkl', 'rb')); wd = dict(motorway=14, trunk=14, primary=13, secondary=11, tertiary=9, minor=6.5, service=3.5); road, paint = np.zeros((h, w), np.uint8), np.zeros((h, w), np.uint8); px = lambda P: np.round(np.stack([(P[:,0]-ext[0])/r, (ext[3]-P[:,1])/r], 1)*16).astype(np.int32)
    for k, q in wd.items():
        for P in lines[k]: cv2.polylines(road, [px(P)], False, 255, max(1, int(round(q/r))), cv2.LINE_AA, 4)
    dash = np.zeros((h, w), np.uint8)
    for k in ('trunk', 'primary', 'secondary'):
        for P in lines[k]:
            d = np.gradient(P, axis=0) if len(P) > 1 else P*0; nn = np.stack([-d[:,1], d[:,0]], 1)/(np.linalg.norm(d, axis=1, keepdims=True)+1e-6); c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
            for o in (-1.8, 1.8):
                Q = P+nn*o
                cv2.polylines(dash, [px(Q)], False, 255, 1, cv2.LINE_AA, 4)
            for o in (-wd[k]/2+.5, wd[k]/2-.5): cv2.polylines(paint, [px(P+nn*o)], False, 200, 1, cv2.LINE_AA, 4)
    paint = np.maximum(paint//2, np.where((v+.6*u) % 9 < 3.2, dash, 0)).astype(np.uint8)      # one dash phase for the whole map, so overlapping lines agree
    if GV2[0]: paint = paint*0; big = np.zeros((h, w), np.uint8); [cv2.polylines(big, [px(P)], False, 255, max(1, int(round((q+5.0)/r))), cv2.LINE_AA, 4) for k, q in wd.items() if k not in ('service',) for P in lines[k]]; save(key+'C', big)
    A = save(key+'A', np.dstack([sd, gr, road]).astype(np.uint8)); B = save(key+'B', np.dstack([np.clip(S*2+128, 0, 255), paint, wt]).astype(np.uint8))      # b g r
    def m():
        n = N('gtoday'); M = n.math; ro, g, s = [geotex(n, A, ext)[i] for i in range(3)]; o2 = geotex(n, B, ext); pt = o2[1]; sh = M('MULTIPLY', M('SUBTRACT', o2[2], .5), 127.0)
        c, _, _ = scan(n, 'dirt_aerial_02', 34, '#c5b6a0', 1, None, .5, 1.1); pv, _, _ = scan(n, 'concrete_floor_02', 11, '#cfc7b8', 1, None, .5, 1.1); c = n.mix(n.ramp(n.noise(.03, 4), .35, .6), c, pv);
        if GV2[0]:      # paved compounds, lawns and worn patches instead of bare earth
            pv2, _, _ = scan(n, 'concrete_pavement_02', 7, '#d8cfbd', 1, None, .5, 1.5); as_, _, _ = scan(n, 'concrete_floor_02', 9, '#c4b79f', 1, None, .5, 1.25); c = n.mix(n.ramp(n.noise(.045, 4, .6), .44, .56), pv2, as_); lw, _, _ = scan(n, 'leafy_grass', 9, '#c4dc8c', 1, None, .9, 1.35); c = n.mix(M('MULTIPLY', n.ramp(n.noise(.028, 5, .65), .50, .60), .92), c, lw); c = n.mix(M('MULTIPLY', n.ramp(n.noise(.011, 5, .7), .60, .74), .45), c, srgb('#8d7f68'))
        gc, _, _ = scan(n, 'leafy_grass', 12, '#c2cf8a', .9, None, .7, 1.05); g2, _, _ = scan(n, 'aerial_grass_rock', 60, '#cfd29a', 1, None, .7, 1.1); c = n.mix(n.ramp(g, .4, .6), c, n.mix(.4, gc, g2)); sc, _, _ = scan(n, 'aerial_beach_01', 30, '#e2cfae', 1, None, .7, 1.25); c = n.mix(n.ramp(s, .4, .6), c, sc)
        a, _, _ = scan(n, 'asphalt_04', 7, '#a8a9ab', 1, None, .3, .62); a = n.mix(M('MULTIPLY', n.ramp(n.noise(.06, 5, .65), .42, .62), .4), a, srgb('#5c5a57')); a = n.mix(M('MULTIPLY', pt, .5), a, srgb('#e6e4da')); c = n.mix(n.ramp(ro, .42, .58), c, a)
        if GV2[0]: fpv, _, _ = scan(n, 'concrete_pavement', 4, '#d6cdbd', 1, None, .4, 1.25); fm = geotex(n, IMG+key+'C.png', ext)[0]; c = n.mix(M('MULTIPLY', M('GREATER_THAN', fm, .4), M('SUBTRACT', 1.0, n.ramp(ro, .42, .58))), c, fpv)
        pr, _, _ = scan(n, 'concrete_pavement', 5, '#d9c9b0', 1, None, .6, 1.35); c = n.mix(M('MULTIPLY', M('MULTIPLY', M('GREATER_THAN', sh, 5.5), M('LESS_THAN', sh, 30.0)), M('MULTIPLY', M('SUBTRACT', 1.0, n.ramp(ro, .42, .58)), M('LESS_THAN', s, .4))), c, pr); wl, _, _ = scan(n, 'rough_concrete', 5, '#b9b1a2', 1, None, .5, 1.2); c = n.mix(M('LESS_THAN', sh, 6.0), c, wl); n.p(Base_Color=c, Roughness=.88, Specular_IOR_Level=.3); return n.m
    a, b = np.arange(ext[0], ext[1], step), np.arange(ext[2], ext[3], step); X, Y = np.meshgrid(a, b); Sg = samp(S.astype(np.float32), ext, X, Y); sg = samp(sd, ext, X, Y).astype(float)/255; wall_ = np.interp(Sg, [-14, -8, 4.6, 5.6], [-3, -.6, 2.4, 3.4]); beach = np.interp(Sg, [-30, 0, 60, 90], [-2, .0, 2.6, 3.4]); bl = np.clip(cv2.GaussianBlur(sg.astype(np.float32), (0,0), 14)*3, 0, 1)
    Z = wall_*(1-bl)+beach*bl; hill = lambda x, y: ridge(x, y, MAL_, 58, 210); Z = Z+hill(X, Y)*np.clip(Sg/60, 0, 1); k = (Sg > -14); keep = k[:-1,:-1]&k[1:,1:]; gridm('gt', X, Y, Z, pmat(('gtoday', key), m), keep); S = S.astype(np.float32); return (lambda x, y: samp(S, ext, x, y)), (lambda x, y: samp(road, ext, x, y)), (lambda x, y: samp(gr, ext, x, y)), B, lines
def ridge(x, y, P, H, w):
    """smooth hill along a line of points"""
    P = np.array(P, float); z = np.zeros(np.shape(x))
    for a, b in zip(P[:-1], P[1:]): d = b-a; t = np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/(d@d), 0, 1); z = np.maximum(z, np.exp(-((x-a[0]-t*d[0])**2+(y-a[1]-t*d[1])**2)/(2*w*w)))
    return z*H
MAL_ = [ll(18.945, 72.7955), ll(18.952, 72.8005), ll(18.960, 72.8065), ll(18.970, 72.8080)]
def surf(B, ext, w=16, name='surf', k=1.0, z=.12, step=6.0, S=None):
    """broken foam along the shore, from the distance map"""
    def f():
        n = N('surf'); M = n.math; o = geotex(n, B, ext); sh = M('MULTIPLY', M('SUBTRACT', .5, o[2]), 127.0); q = n.noise(.13, 7, .72); q2 = n.noise(.02, 3); e = M('SUBTRACT', 1.0, M('DIVIDE', sh, n.math('ADD', w*.4, M('MULTIPLY', q2, w*1.3)))); a = n.ramp(M('ADD', M('MULTIPLY', q, 1.2), M('MULTIPLY', e, .55*k)), .74, .98); n.p(Base_Color=srgb('#e9efee'), Roughness=.7, Alpha=M('MULTIPLY', a, M('GREATER_THAN', e, 0.0))); return n.m
    a, b = np.arange(ext[0], ext[1], step), np.arange(ext[2], ext[3], step); X, Y = np.meshgrid(a, b); q = S(X, Y); kp = (q < 6)&(q > -w*1.6); o = gridm(name, X, Y, X*0+z, pmat((name,), f), kp[:-1,:-1]&kp[1:,1:]); o.visible_shadow = False; return o
def along(P, step, off=0.0, j=0.0, r=None):
    c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.arange(step*.5, c[-1], step)
    if r is not None: s = np.clip(s+r.uniform(-j, j, len(s)), 0, c[-1])
    x, y = np.interp(s, c, P[:,0]), np.interp(s, c, P[:,1]); i = np.clip(np.searchsorted(c, s)-1, 0, len(P)-2); d = P[i+1]-P[i]; a = np.arctan2(d[:,1], d[:,0]); return x-np.sin(a)*off, y+np.cos(a)*off, a

# ------------------------------------------------------------------ look 2: clear vivid light, after the owner's photos
def world(sky, th=None, rot=0.0, k=1.0, sat=1.3, val=1.0, sun=(12, 300), e=3.5, col='#ffd3a0', tint=None, ang=.8, grad=None):
    """HDRI with its own colour control and a separate sun lamp. th = where the picture's sun stands, degrees from +x (east)"""
    HD['x'] = sky; hdri('x', 324-th if th is not None else rot, k, sun, e, col, ang); nt = C.scene.world.node_tree; bg = next(x for x in nt.nodes if x.type == 'BACKGROUND'); src = bg.inputs[0].links[0].from_socket
    h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; nt.links.new(src, h.inputs['Color']); o = h.outputs[0]
    if tint: m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1; m.inputs[7].default_value = tint+(1,); nt.links.new(o, m.inputs[6]); o = m.outputs[2]
    if grad:      # colour (not brightness) pulled towards a gradient: grad = (strength, sun side low, away side low, middle, top)
        A = nt.nodes.new; L = nt.links.new; tc = A('ShaderNodeTexCoord'); sp = A('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sp.inputs[0]); mt = lambda op, a_, b_: (lambda q: ([L(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a_, b_))], q.outputs[0])[1])((lambda q: (setattr(q, 'operation', op), q)[1])(A('ShaderNodeMath')))
        t_ = math.radians(th or 0); az = mt('ADD', mt('MULTIPLY', sp.outputs[0], math.cos(t_)*.5), mt('ADD', mt('MULTIPLY', sp.outputs[1], math.sin(t_)*.5), .5))
        def mixc(f_, a_, b_, bt='MIX'): m = A('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = bt; [L(v, m.inputs[i]) if hasattr(v, 'links') else setattr(m.inputs[i], 'default_value', v) for i, v in ((0, f_), (6, a_), (7, b_))]; return m.outputs[2]
        def rng(v, a_, b_): m = A('ShaderNodeMapRange'); m.interpolation_type = 'SMOOTHSTEP'; L(v, m.inputs[0]); m.inputs[1].default_value = a_; m.inputs[2].default_value = b_; return m.outputs[0]
        low = mixc(rng(az, .35, .97), srgb(grad[2]), srgb(grad[1])); c_ = mixc(rng(sp.outputs[2], .03, .24), low, srgb(grad[3])); c_ = mixc(rng(sp.outputs[2], .22, .6), c_, srgb(grad[4])); o = mixc(grad[0], o, c_, 'COLOR')
    nt.links.new(o, bg.inputs[0])
def phm(k, dec=1.0, only=None, size=1.0, hide=True):
    """photo-scanned model, joined to one mesh and thinned out"""
    old = set(D().objects); bpy.ops.import_scene.gltf(filepath=f'{PH}{k}/{k}.gltf'); new = [o for o in D().objects if o not in old]; M = [o for o in new if o.type == 'MESH' and (not only or only in o.name)]
    o = M[0] if len(M) == 1 else join(M, k); bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = None
    if dec < 1: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = dec; dg = C.evaluated_depsgraph_get(); me = D().meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    from mathutils import Matrix
    o.data.transform(Matrix.Scale(size, 4) @ mw); o.matrix_world = Matrix.Identity(4); o.location = (0,0,-900) if hide else (0,0,0)
    for x in new:
        try:
            if x != o: D().objects.remove(x, do_unlink=True)
        except ReferenceError: pass
    return o
def ribbon(name, P, Nn, U, o0, o1, m, z=0.0, z1=None):
    """strip beside a path; UV = metres along, metres across"""
    n = len(P); a, b = P+Nn*o0, P+Nn*o1; V = np.r_[np.c_[a, np.full(n, z)], np.c_[b, np.full(n, z if z1 is None else z1)]]; i = np.arange(n-1); F4 = np.c_[i, i+1, n+i+1, n+i]; uv = np.stack([np.c_[U[:-1], np.full(n-1, o0)], np.c_[U[1:], np.full(n-1, o0)], np.c_[U[1:], np.full(n-1, o1)], np.c_[U[:-1], np.full(n-1, o1)]], 1).reshape(-1, 2)
    if o1 > o0: F4 = F4[:, ::-1]; uv = uv.reshape(-1, 4, 2)[:, ::-1].reshape(-1, 2)      # normals up
    return raw(name, V, F4, m, uv)
def uvn(n): s = n.add('SeparateXYZ'); n.l.new(n.coord('UV'), s.inputs[0]); return s.outputs[0], s.outputs[1]
def md_road(lights=1.0):
    def f():
        n = N('mdroad'); M = n.math; u, v = uvn(n); av = M('ABSOLUTE', v); a, r, h = scan(n, 'asphalt_04', 6, '#8f9296', 1, None, .25, .55); a = n.mix(M('MULTIPLY', n.ramp(n.noise(.09, 5, .65, n.coord('Object', (1,.35,1))), .44, .64), .5), a, srgb('#2f3032')); patch = n.ramp(n.noise(.035, 2, .3), .60, .62); a = n.mix(M('MULTIPLY', patch, .45), a, srgb('#26272a'))
        band = lambda c, w: M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', av, c)), w); dash = M('LESS_THAN', M('FRACT', M('DIVIDE', u, 9.0)), .36); L = M('MULTIPLY', M('MAXIMUM', M('MAXIMUM', band(5.2, .085), band(8.7, .085)), band(12.2, .085)), dash); L = M('MAXIMUM', L, M('MAXIMUM', band(2.0, .08), band(15.4, .08))); wear = n.ramp(n.noise(1.4, 4, .7), .30, .52)
        cr = M('MULTIPLY', M('LESS_THAN', M('MODULO', u, 330.0), 4.2), M('LESS_THAN', M('FRACT', M('DIVIDE', v, 1.1)), .5)); L = M('MAXIMUM', L, cr); a = n.mix(M('MULTIPLY', L, M('MULTIPLY', wear, .92)), a, srgb('#f1f0e8'))
        du = M('SUBTRACT', M('MODULO', u, 34.0), 17.0); g = M('EXPONENT', M('MULTIPLY', M('ADD', M('POWER', M('DIVIDE', du, 9.0), 2.0), M('POWER', M('DIVIDE', M('SUBTRACT', av, 5.5), 6.5), 2.0)), -1.0)); warm = n.mix(1.0, a, srgb('#ff9a35'), 'MULTIPLY')
        n.p(Base_Color=a, Roughness=M('SUBTRACT', .74, M('MULTIPLY', patch, .22)), Specular_IOR_Level=.45, Emission_Color=warm, Emission_Strength=M('MULTIPLY', g, 5.5*lights)); n.bump(h, .3, .02); return quiet(n.m)
    return pmat(('mdroad', lights), f)
def md_prom(lights=1.0):
    def f():
        n = N('mdprom'); M = n.math; u, v = uvn(n); c, r, h = scan(n, 'grassy_cobblestone', 5, '#8c8a86', 1, None, .15, .8); c2, _, _ = scan(n, 'concrete_pavement', 4, '#8d8b88', 1, None, .3, .85); c = n.mix(.7, c, c2); c = n.mix(M('MULTIPLY', n.ramp(n.noise(.10, 6, .7), .46, .66), .55), c, srgb('#2f2e2d'))
        ln = M('MAXIMUM', M('LESS_THAN', M('FRACT', M('DIVIDE', u, 22.0)), .028), M('MAXIMUM', M('GREATER_THAN', v, -17.4), M('LESS_THAN', v, -30.0))); c = n.mix(M('MULTIPLY', ln, .85), c, srgb('#d8d2c4')); du = M('SUBTRACT', M('MODULO', u, 34.0), 17.0); g = M('EXPONENT', M('MULTIPLY', M('ADD', M('POWER', M('DIVIDE', du, 10.0), 2.0), M('POWER', M('DIVIDE', M('ADD', v, 19.0), 7.0), 2.0)), -1.0))
        n.p(Base_Color=c, Roughness=.7, Emission_Color=n.mix(1.0, c, srgb('#ff9a35'), 'MULTIPLY'), Emission_Strength=M('MULTIPLY', g, 1.6*lights)); n.bump(h, .4, .03); return quiet(n.m)
    return pmat(('mdprom', lights), f)
def kerbm():
    def f(): n = N('kerb'); u, v = uvn(n); k = n.math('LESS_THAN', n.math('FRACT', n.math('DIVIDE', u, 2.4)), .5); n.p(Base_Color=n.mix(n.math('MULTIPLY', n.ramp(n.noise(.8, 5, .7), .45, .7), .4), n.mix(k, srgb('#17181a'), srgb('#eceae2')), srgb('#5a554d')), Roughness=.75); return n.m
    return pmat(('kerb',), f)
def beam_(col, s, rear):
    """light thrown on the road: strongest at the bumper, widening and fading out"""
    def f():
        n = N('pool2'); M = n.math; u, v = uvn(n); u = M('SUBTRACT', 1.0, u) if rear else u; y = M('MULTIPLY', M('SUBTRACT', v, .5), 2.0); lob = lambda c: M('EXPONENT', M('MULTIPLY', M('POWER', M('DIVIDE', M('SUBTRACT', y, c), M('ADD', .20, M('MULTIPLY', u, .30))), 2.0), -1.0)); a = M('MULTIPLY', M('ADD', lob(.38), lob(-.38)), M('EXPONENT', M('MULTIPLY', u, -3.6))); a = M('MULTIPLY', a, M('MULTIPLY', M('SUBTRACT', 1.0, M('POWER', M('ABSOLUTE', y), 4.0)), M('SUBTRACT', 1.0, M('POWER', u, 2.0)))); a = M('MULTIPLY', a, M('ADD', .55, M('MULTIPLY', n.noise(2.2, 4, .6), .8))); n.p(Base_Color=(0,0,0,1), Roughness=1, Specular_IOR_Level=0, Emission_Color=srgb(col), Emission_Strength=s, Alpha=M('MULTIPLY', M('MINIMUM', a, 1.0), .42)); return quiet(n.m)
    return pmat(('pool2', col, s, rear), f)
def glow_card(col, s):
    """soft light patch on the road in front of or behind a car"""
    def f(): n = N('pool'); M = n.math; u, v = uvn(n); r = M('SQRT', M('ADD', M('POWER', M('MULTIPLY', M('SUBTRACT', u, .5), 2.0), 2.0), M('POWER', M('MULTIPLY', M('SUBTRACT', v, .5), 2.0), 2.0))); a = M('POWER', M('MAXIMUM', M('SUBTRACT', 1.0, r), 0.0), 1.6); n.p(Base_Color=(0,0,0,1), Roughness=1, Specular_IOR_Level=0, Emission_Color=srgb(col), Emission_Strength=s, Alpha=M('MULTIPLY', a, .13)); return quiet(n.m)
    return pmat(('pool', col, s), f)
def solid(o):
    bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.parent = None; o.matrix_parent_inverse.identity(); o.location = (0,0,-900); o.rotation_euler = (0,0,0); o.scale = (1,1,1); return o
def traffic_protos(lamp=1.0):
    """private cars, black and yellow taxis, a red bus; each one mesh with its light patches"""
    O = []; hp, tp = (beam_('#ffd9a0', 2.0, False), beam_('#ff2a14', 1.5, True)) if GV2[0] else (glow_card('#ffd58a', 3.2), glow_card('#ff2a14', 2.2))
    def pools(e, x0, x1, w):
        for a, b, m in ((x1+.3, x1+8.5, hp), (x0-4.0, x0+.2, tp)): q = mesh('pl', [(a,-w,.05),(b,-w,.05),(b,w,.05),(a,w,.05)], [(0,1,2,3)], m, e, False, uv=[(0,0),(1,0),(1,1),(0,1)]); q['nobake'] = 1
    for c, kd in (('#f1f2f2','suv'),('#17181b','hatch'),('#17181b','sedan'),('#c9ced3','sedan'),('#a3140f','hatch'),('#f1f2f2','hatch'),('#2a4468','suv'),('#6d747b','sedan')):
        e, _ = car(c, kd, lamp=lamp); L = {'hatch':1.86,'suv':2.12,'sedan':2.16}[kd]; o = join([w for w in e.children_recursive if w.type == 'MESH']); solid(o)
        if c == '#17181b':
            y = simple('#f7b500', .3, coat=.6, name='taxi'); o.data.materials.append(y); k = len(o.data.materials)-1
            for p in o.data.polygons:
                if p.center.z > 1.36 or (p.center.x > .95 and p.center.z > .86 and p.normal.z > .6 and kd == 'sedan'): p.material_index = k
        e2 = empty('t', (0,0,0)); pools(e2, -L, L, 1.5); P_ = [solid(w) for w in list(e2.children)]
        for w in P_: w.location = o.location
        O.append(join([o]+P_, 'car%d' % len(O))); solid_z(O[-1])
    e = empty('bus', (0,0,0)); R_ = simple('#c41414', .3, coat=.5, name='busr'); G_ = simple('#0e1519', .06, coat=1, name='busg'); W_ = simple('#eceae4', .5, name='busw', bump=.1); K = simple('#141414', .8, name='busk')
    box('b', (11.2,2.55,1.35), (0,0,1.05), R_, e, .12); box('g', (11.1,2.5,.95), (0,0,2.15), G_, e, .1); box('r', (11.2,2.55,.45), (0,0,2.8), R_, e, .15); box('w', (10.8,2.3,.10), (0,0,3.05), W_, e, .04); [box('p', (.12,2.57,1.0), (x,0,2.15), R_, e, .01) for x in np.arange(-4.6, 5.2, 1.4)]; [cyl('wh', (x,s*.95,.5), (x,s*1.29,.5), .5, K, e, 20, .04) for x in (-3.4, 3.5) for s in (-1, 1)]; [box('ac', (1.4,1.5,.3), (x,0,3.2), W_, e, .05) for x in (-2.5, 2)]
    lh = simple('#ffffff', .2, emit='#fff0cc', es=10*lamp, name='bl'); lt = simple('#a00000', .2, emit='#ff1a0a', es=5*lamp, name='bt'); [box('h', (.08,.32,.22), (5.62,s*.95,.85), lh, e, .02) for s in (-1, 1)]; [box('t', (.08,.25,.4), (-5.62,s*1.0,1.1), lt, e, .02) for s in (-1, 1)]; pools(e, -5.6, 5.6, 1.9)
    o = join([w for w in e.children if w.type == 'MESH'], 'car%d' % len(O)); solid(o); O.append(o); return O
def solid_z(o): bpy.context.view_layer.update(); o.data.transform(o.matrix_world); from_ = o.location.z; o.location = (0,0,0); o.rotation_euler = (0,0,0); V = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', V); V[2::3] -= V[2::3].min(); o.data.vertices.foreach_set('co', V); o.data.update(); o.location = (0,0,-900)
def lamp_post(on=1.0):
    e = empty('lpst', (0,0,0)); m = simple('#8d9398', .4, .8, name='lpm'); cyl('p', (0,0,0), (0,0,10.5), .13, m, e, 10, 0, .07); b = simple('#fff2d0', .3, emit='#ffb45a', es=26*on, name='lpb')
    for s in (-1, 1): cyl('a', (0,0,10.2), (0,s*1.4,10.9), .06, m, e, 8, 0); cyl('a', (0,s*1.4,10.9), (0,s*3.2,11.05), .06, m, e, 8, 0); box('h', (.45,1.1,.14), (0,s*3.6,11.05), m, e, .03); box('b', (.40,.95,.12), (0,s*3.6,10.95), b, e, .03)
    return solid(join([w for w in e.children if w.type == 'MESH'], 'lpost'))

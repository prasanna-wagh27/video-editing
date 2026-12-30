"""ghat road, open highway, real-terrain map, waterproofing close-up, plan cutaway"""
from tunnels import *
import env, people
# ------------------------------------------------------------------ road ribbons that follow a 3D path
def smooth_path(P, n=900):
    from scipy.interpolate import splprep, splev
    P = np.array(P, float); tck, _ = splprep(P.T, s=0, k=3); q = np.array(splev(np.linspace(0, 1, 6000), tck)).T; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s = np.linspace(0, d[-1], n); return np.stack([np.interp(s, d, q[:, i]) for i in range(q.shape[1])], 1), d[-1]
def frame(P): T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); Nn = np.stack([-T[:, 1], T[:, 0], T[:, 0]*0], 1); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True); return T, Nn
def ribbon(name, P, a, b, dz, m, parent=None, dash=None):
    """strip between side offsets a and b along path P"""
    T, Nn = frame(P); A, B = P+Nn*a, P+Nn*b; V = np.empty((2*len(P), 3)); V[0::2] = A; V[1::2] = B; V[:, 2] += dz; st = np.linalg.norm(P[1]-P[0]); Fc = [(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(P)-1) if dash is None or (i*st) % dash[1] < dash[0]]; return mesh(name, V, Fc, m, parent, True)
def walls(P, off_, L=2.4, h=.85, m2=('#dfddd6','#1a1b1d'), gap=0):
    """painted parapet blocks"""
    T, Nn = frame(P); st = np.linalg.norm(P[1]-P[0]); k = max(1, int(round(L/st))); V, Fc = [[],[]], [[],[]]
    for j, i in enumerate(range(0, len(P)-k, k)):
        q = j % 2; b = len(V[q])
        for ii in (i, i+k):
            c = P[ii]+Nn[ii]*off_; [V[q].append(tuple(c+Nn[ii]*u+np.array([0,0,z]))) for u, z in ((-.18,-.3),(-.14,h),(.14,h),(.18,-.3))]
        Fc[q] += [(b,b+4,b+5,b+1),(b+1,b+5,b+6,b+2),(b+2,b+6,b+7,b+3),(b,b+1,b+2,b+3),(b+7,b+6,b+5,b+4)]
    [mesh('wl', V[q], Fc[q], simple(m2[q], .6, name='kw' if q == 0 else 'kb'), None, False) for q in (0, 1)]
HP = [(-250,-150,0),(-120,-135,5),(20,-118,12),(120,-100,19),(152,-72,23),(118,-48,28),(10,-42,34),(-100,-34,40),(-146,-8,45),(-112,20,50),(-10,28,56),(90,40,62),(134,68,67),(100,94,72),(-10,100,78),(-110,112,84),(-150,140,89),(-110,168,94),(20,178,101),(180,190,108)]
GP, GL_ = smooth_path(HP, 2400)
def ghat_h(x, y):
    from scipy.spatial import cKDTree
    x, y = np.asarray(x, float), np.asarray(y, float); sh = x.shape; x, y = x.ravel(), y.ravel(); base = np.interp(y, [-520,-260,-150,-90,-20,40,110,180,260,420,700], [-46,-30,2,21,41,60,83,106,150,205,235])+nz(x, y, 130, 5, 3)*13+nz(x, y, 34, 4, 5)*4
    d, i = cKDTree(GP[:, :2]).query(np.stack([x, y], 1)); r = GP[i, 2]-.35; cut = np.clip(d-7.4, 0, None); lo, hi = r-cut*.95, r+cut*2.6; h = np.clip(base, lo, hi); h = np.where(d < 7.4, r, h)+np.where(d > 8.5, nz(x, y, 6, 3, 8)*.9*np.clip((d-8.5)/4, 0, 1), 0); return h.reshape(sh)
def turf(c, r, n=60000, h=(.10, .34), seed=4):
    """real grass blades on the ghat around point c (xy), off the road"""
    from scipy.spatial import cKDTree
    q = np.random.default_rng(seed); t, d = q.uniform(0, 2*PI, n), r*np.sqrt(q.uniform(0, 1, n)); x, y = c[0]+d*np.cos(t), c[1]+d*np.sin(t); e, _ = cKDTree(GP[:, :2]).query(np.stack([x, y], 1)); k = (e > 6.6)&(nz(x, y, 5, 3, 7) > -.22+q.uniform(-.2, .2, n)); x, y = x[k], y[k]; z = ghat_h(x, y)-.03; m = len(x); a = q.uniform(0, 2*PI, m); H = q.uniform(*h, m); w = .012+.010*q.uniform(0, 1, m); b = q.normal(0, .35, (2, m))*H; ca, sa = np.cos(a)*w, np.sin(a)*w
    V = np.stack([np.stack([x-ca, y-sa, z], 1), np.stack([x+ca, y+sa, z], 1), np.stack([x+ca*.7+b[0]*.4, y+sa*.7+b[1]*.4, z+H*.6], 1), np.stack([x-ca*.7+b[0]*.4, y-sa*.7+b[1]*.4, z+H*.6], 1), np.stack([x+b[0], y+b[1], z+H], 1)], 1).reshape(-1, 3); i = np.arange(m)*5; Fq = [(j, j+1, j+2, j+3) for j in i.tolist()]+[(j+3, j+2, j+4) for j in i.tolist()]
    def gm(): N_ = N('blade'); o = N_.coord('Object'); N_.p(Base_Color=N_.mix(N_.ramp(N_.noise(1.7, 4, .7, o), .35, .65), srgb('#66862f'), srgb('#b3b158')), Roughness=.6, Specular_IOR_Level=.25); return N_.m
    return mesh('turf', V.tolist(), Fq, pmat(('blade',), gm), None, True)
def ghat(season='#7f9a48', wet=.0, trees=True, sm=1.0, gr=26):
    a, b = np.arange(-330, 331, 2.0), np.arange(-330, 420, 2.0); X, Y = np.meshgrid(a, b); Z, = cached(('ghat', 5), lambda: [ghat_h(X, Y).astype(np.float32)]); m = terrain_mat(season=season, cl=30, gr=gr, wet=wet); gridm('gh', X, Y, Z, m); a = np.arange(-2400, 2401, 16.0); X2, Y2 = np.meshgrid(a, a); Z2, = cached(('ghatb', 5), lambda: [(ghat_h(X2, np.clip(Y2, -3000, 700))+np.clip(np.abs(X2)-330, 0, 900)*.12+nz(X2, Y2, 500, 5, 4)*50*np.clip((np.hypot(X2, Y2)-420)/300, 0, 1)).astype(np.float32)]); gridm('gh2', X2, Y2, Z2-2, m, ~((np.abs(X2[:-1,:-1]+8) < 314)&(Y2[:-1,:-1] > -314)&(Y2[:-1,:-1] < 402)))
    A = asphaltm(5, .62, wet); ribbon('gr', GP, -5.4, 5.4, 0, A); ribbon('gc', GP, -.22, -.08, .02, line('#e9c04a')); ribbon('gc', GP, .08, .22, .02, line('#e9c04a')); [ribbon('ge', GP, s*4.9-.08, s*4.9+.08, .02, line()) for s in (-1,1)]; walls(GP, -5.9)
    if trees:
        def pts():
            from scipy.spatial import cKDTree
            r = np.random.default_rng(3); n = 60000; x, y = r.uniform(-900, 900, n), r.uniform(-700, 900, n); h = ghat_h(x, y); far_ = (np.abs(x) > 325)|(y < -325)|(y > 415); h = h+np.where(far_, np.clip(np.abs(x)-330, 0, 900)*.12+nz(x, y, 500, 5, 4)*50*np.clip((np.hypot(x, y)-420)/300, 0, 1)-2, 0); d, _ = cKDTree(GP[:, :2]).query(np.stack([x, y], 1)); ok = (d > 10.5)&(r.uniform(-.2, .5, n) < nz(x, y, 70, 4, 2)+.6); return np.stack([x, y, h-.3], 1)[ok].astype(np.float32), r.uniform(.45, .95, ok.sum()).astype(np.float32)
        P, S = cached(('ghatp', 5), pts); forest(P, S, 'gfo', leaves=1000, a='#1f3a12', b='#557a2a')
def along(P, L, v, t0, t1, s0, side=-2.6, R=.34, rev=False, hub=True, step=.1):
    """drive v = (root, hubs) along a path at speed v m/s from arc length s0"""
    e, hubs = v; sp = L; T, Nn = frame(P); tt = np.arange(t0, t1+step, step); n = len(P); ds = GL_/(n-1) if P is GP else np.linalg.norm(P[1]-P[0])
    for t in tt:
        s = s0+(sp(t) if callable(sp) else sp*(t-t0)); i = np.clip(s/ds, 0, n-1.001); k = int(i); f = i-k; p = P[k]*(1-f)+P[k+1]*f; Tn = T[k]*(1-f)+T[k+1]*f; nn = Nn[k]*(1-f)+Nn[k+1]*f; e.location = p+nn*side; q = Tn*(-1 if rev else 1); yaw = math.atan2(q[1], q[0]); prev = e.rotation_euler[2]; yaw += round((prev-yaw)/(2*PI))*2*PI; e.rotation_euler = (0, -math.atan2(q[2], math.hypot(q[0], q[1])), yaw); e.keyframe_insert('location', frame=F(t)); e.keyframe_insert('rotation_euler', frame=F(t))
        for h in hubs: h.rotation_euler = (0, s/R*(-1 if rev else 1), 0); h.keyframe_insert('rotation_euler', frame=F(t))
    linear(e); [linear(h) for h in hubs]
_TR = {}
def truck(body='#b5551f', cab='#e9e4d6', load='gravel', dust=.6, key=None):
    r = hyva.build(dust, .4, cab, body, 0.0, 'प्रसन्न', 'PRASANNA EXPLAINS', load); r['root'].rotation_mode = 'XYZ'; return r['root'], [w for w, _ in r['wheels']]
def highway(X=700, w=2, trees=True, season='#93a45c', cars_=0, t=(0,5)):
    """straight expressway along x through low hills: two carriageways, median hedge"""
    h = lambda x, y: np.clip((np.abs(y)-24)/60, 0, 1)*(6+nz(x, y, 90, 4, 3)*9)+np.clip((np.abs(y)-130)/420, 0, 1)*(70+nz(x, y, 300, 4, 6)*70)-.45*(np.abs(y) < 26); xs, ys = np.arange(-120, X*2, 7.0), np.concatenate([np.arange(-900, -150, 15.), np.arange(-150, 150, 4.), np.arange(150, 901, 15.)]); A, B = np.meshgrid(xs, ys); gridm('hw', A, B, h(A, B), terrain_mat(season=season, cl=34, gr=22))
    for s in (-1, 1): box('as', (X*2+120,17,.2), (X-60+0,s*10.5,-.10), asphaltm(5, .72), None, 0); V, Fc = [], []
    for s in (-1, 1):
        def q(a, b, y, wd=.17): k = len(V); V.extend([(a,y-wd/2,.012),(b,y-wd/2,.012),(b,y+wd/2,.012),(a,y+wd/2,.012)]); Fc.append((k,k+1,k+2,k+3))
        [q(-120, X*2, s*(10.5)+u) for u in (-6.0, 6.0)]; [q(a, a+3.5, s*10.5+u) for a in np.arange(-120, X*1.2, 10) for u in (-2.1, 1.8)]; kerb(-100, 500, s*1.7, .85)
        rl = simple('#aab1b6', .35, .9, name='rail'); box('gr', (900,.05,.32), (380,s*19.4,.72), rl, None, .01); [box('gp', (.12,.12,.8), (x,s*19.5,.4), rl, None, 0) for x in np.arange(-60, 300, 4)]
    mesh('ln', V, Fc, line(), None, False); hedge(-60, 500, 0)
    if trees: r = np.random.default_rng(5); n = 9000; x, y = r.uniform(-60, X*1.6, n), r.uniform(-420, 420, n); k = (np.abs(y) > 27)&(r.uniform(-.3, .5, n) < nz(x, y, 60, 4, 2)+.35); forest(np.stack([x, y, h(x, y)-.2], 1)[k], r.uniform(.5, 1.1, k.sum()), 'hwf', leaves=1600)
# ------------------------------------------------------------------ real terrain (Terrarium elevation tiles, about 72 m per pixel). 1 unit = 1 km
DM = np.load(os.path.dirname(os.path.abspath(__file__))+'/dem.npz'); DN = 2**int(DM['z']); LAT0, LON0 = 18.80, 73.38
def _px(la, lo): return (lo+180)/360*DN*256-int(DM['x0'])*256, (1-math.asinh(math.tan(math.radians(la)))/PI)/2*DN*256-int(DM['y0'])*256
PXKM = 40075.017*math.cos(math.radians(LAT0))/(DN*256); CX, CY = _px(LAT0, LON0)
def ll(la, lo): x, y = _px(la, lo); return np.array([(x-CX)*PXKM, -(y-CY)*PXKM])
MUM, PUN, KHO, LON = ll(19.03, 72.90), ll(18.55, 73.83), ll(18.785, 73.345), ll(18.735, 73.43)
from scipy.ndimage import map_coordinates, gaussian_filter, maximum_filter
DD = gaussian_filter(np.clip(DM['d'].astype(np.float32), -20, 1700), .7)
def dem(x, y): return map_coordinates(DD, [CY-np.asarray(y)/PXKM, CX+np.asarray(x)/PXKM], order=1, mode='nearest')
def mapset(ex=3.2, step=.16, flat=None):
    """painted relief map. ex = height exaggeration; flat = [(t, k)] animates the relief through a shape key"""
    a = np.arange(-80, 72, step); b = np.arange(-50, 52, step); X, Y = np.meshgrid(a, b); H = dem(X, Y); g0, g1 = np.gradient(gaussian_filter(H, 1.2), step*1000); H = H+(nz(X, Y, .75, 5, 31)*85+nz(X, Y, .3, 3, 33)*22)*np.clip(np.hypot(g0, g1)*4.5, 0.03, 1)*(H > 6); land = gaussian_filter(H, .32/step) > 3.2; H = np.where(land, np.maximum(H, 3), 0); Hs = gaussian_filter(H, 9); gy, gx = np.gradient(H, step*1000); sl = np.hypot(gx, gy); n1 = nz(X, Y, 9, 6, 4); n2 = nz(X, Y, 1.3, 5, 7); q = lambda c: np.array(srgb(c)[:3]); wet = np.clip((X+14)/-26+.55, 0, 1)*.4+np.exp(-((X-ll(18.8, 73.4)[0]+(Y*.12))/11)**2)*.75+n1*.35
    C_ = q('#a08a58')*(1-np.clip(wet, 0, 1)[..., None])+q('#3c5a26')*np.clip(wet, 0, 1)[..., None]; C_ = C_*(1+.35*n2[..., None]); rk = np.clip((sl-.30)/.35, 0, 1)[..., None]; C_ = C_*(1-rk)+q('#5a4334')*rk; hi = np.clip((sl-.12)/.2, 0, 1)[..., None]*(1-rk); C_ = C_*(1-hi*.6)+q('#2e4a1e')*hi*.6
    for c, r_, k in ((MUM, 13, 1.0), (ll(19.2, 72.97), 8, .8), (ll(19.04, 73.07), 7, .8), (PUN, 11, 1.0), (ll(18.63, 73.80), 7, .8)): u = np.clip(1.2-np.hypot(X-c[0], Y-c[1])/r_+n2*.5+n1*.2, 0, 1)[..., None]*np.clip(1-sl*7, 0, 1)[..., None]*k*.75; C_ = C_*(1-u)+(q('#a59d92')*(1+.5*nz(X, Y, .45, 3, 9)[..., None]))*u
    # shaded coast and sea
    dist = gaussian_filter(land.astype(np.float32), 5)[..., None]; sea = q('#0c3a52')*(1-dist)+q('#2c7480')*dist; C_ = np.where(land[..., None], C_, sea); Z = np.where(land, H*ex/1000, -.02)
    me_o = gridm('map', X, Y, Z.astype(np.float32), None)if False else None; h, w = X.shape
    def f():
        n = N('mapm'); at = n.add('Attribute', attribute_name='Col'); la = n.add('Attribute', attribute_name='Land'); c, r, d = scan(n, 'aerial_ground_rock', 9, None, 1, None, .4, 1.6); cc = n.mix(.35, at.outputs[0], n.mix(1.0, at.outputs[0], c, 'MULTIPLY')); cc = n.mix(.55, cc, at.outputs[0]); n.p(Base_Color=n.mix(la.outputs[2], at.outputs[0], cc), Roughness=n.math('ADD', .16, n.math('MULTIPLY', la.outputs[2], .72))); wv = n.noise(9, 4, .6, n.coord('Object')); n.bump(n.mix(la.outputs[2], wv, d), .35, .05); return n.m
    m = pmat(('mapm',), f); o = gridm('map', X, Y, Z, m); at = o.data.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([np.clip(C_, 0, 1), np.ones((h, w, 1))], -1).astype(np.float32).ravel()); at = o.data.attributes.new('Land', 'FLOAT', 'POINT'); at.data.foreach_set('value', gaussian_filter(land.astype(np.float32), .6).ravel())
    if flat:
        o.data.vertices.foreach_set('co', np.stack([X, Y, np.where(land, Z*.22, Z)], -1).astype(np.float32).ravel()); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='up'); Vv = np.stack([X, Y, np.where(land, Z*1.55, Z)], -1).astype(np.float32); k.data.foreach_set('co', Vv.ravel())
        for t, v in flat: k.value = v; k.keyframe_insert('value', frame=F(t))
    return o
def pin(p, z, label_, t=None, col=AMBER, s=1.0, yaw=0):
    e = empty('pin', (p[0],p[1],z)); g = empty('pg', (0,0,0), e); g.scale = (s,)*3; pm = simple(col, .22, coat=.8, name='pin'+col); revolve('pn', [(.001,0),(.16,.55),(.52,1.5),(.72,2.15),(.70,2.65),(.46,3.10),(.001,3.25)], pm, g, 48, axis='Z', angle=60); revolve('pd', [(.001,-.05),(.32,-.05),(.32,.05),(.001,.05)], simple('#ffffff', .3, name='pw'), g, 40, (0,-.62,2.45), (0,0,0)); bake(g); sign([(label_, 1.0, WHITE)], 7.5*s, (0,0,5.0*s), yaw, col, e)
    if t is not None: pop(e, t, s=1)
    return e
def mapline(P, w, m, t0=None, t1=None, ex=3.2, lift=.25, name='mln', flatz=None, k=1.0, sm=34):
    """ribbon over the relief, drawn between t0 and t1 (build modifier replaced by a shader wipe)"""
    P = np.array(P, float); q = np.linspace(0, 1, 500); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; d /= d[-1]; X = np.interp(q, d, P[:, 0]); Y = np.interp(q, d, P[:, 1]); from_ = np.maximum(dem(X, Y), 0)*ex*k/1000; Z = (gaussian_filter(maximum_filter(from_, sm), sm*.8) if sm else from_)+lift if flatz is None else np.full(500, flatz); T = np.gradient(np.stack([X, Y], 1), axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); nn = np.stack([-T[:, 1], T[:, 0]], 1); V = np.empty((1000, 3)); V[0::2] = np.c_[X+nn[:, 0]*w/2, Y+nn[:, 1]*w/2, Z]; V[1::2] = np.c_[X-nn[:, 0]*w/2, Y-nn[:, 1]*w/2, Z]; o = mesh(name, V, [(2*i,2*i+2,2*i+3,2*i+1) for i in range(499)], None, None, True, uv=[c for i in range(499) for c in ((i/499,0),((i+1)/499,0),((i+1)/499,1),(i/499,1))]); o['uvok'] = 1; o.visible_shadow = False
    def f():
        n = N('mlm'); s = n.add('SeparateXYZ'); n.l.new(n.coord('UV'), s.inputs[0]); v = n.add('Value')
        for t, x in ((t0, 0.0), (t1, 1.001)) if t0 is not None else ((0, 1.001),): v.outputs[0].default_value = x; v.outputs[0].keyframe_insert('default_value', frame=F(t))
        c, es = m; n.p(Base_Color=srgb(c), Emission_Color=srgb(c), Emission_Strength=es, Roughness=.4, Alpha=n.math('LESS_THAN', s.outputs[0], v.outputs[0])); n.m['fog'] = 1; return quiet(n.m)
    o.data.materials.append(f()); return o, np.c_[X, Y, Z]
# ------------------------------------------------------------------ waterproofing: stepped layers on a quarter of the bore
def layers(t=None, step=2.6, ys=None):
    """seen from inside/front: rock, shotcrete, drainage fleece, blue membrane, rebar, final lining. axis along y; each layer stops earlier than the one outside it"""
    A = [p for p in arch(11.6, 3.2, 9.6, 60)]; M = [('rock', rockface('close', 9), 2.6, 9.0), ('shot', pbrm('rough_concrete', 3.2, '#8f8d88', 1, 1.0, .12, .2, .85), 1.75, .62), ('fleece', pbrm('rough_concrete', .9, '#f3f2ec', 1, .35, .012, .1, 1.35, .95), 1.12, .14), ('memb', membm(), .98, .12), ('lin', concrete('#d2d0c8', 5, 1.3), .0, .72)]; O = {}
    for i, (k, m, a, th) in enumerate(M): y0 = i*step; O[k] = ringxz(k, off(A, a) if a else A, off(A, a+th), y0, 60, m)
    rb = simple('#7a4a30', .6, .6, name='rebar', bump=.2); R = empty('rb', (0,0,0)); V = off(A, .42); yy0, yy1 = 3.35*step, 4*step+.3; [tube('ra', [(p[0], y, p[1]) for p in V[::3]], .045, rb, R, 1) for y in np.arange(yy0, yy1, .42)]; [cyl('rl', (V[i][0],yy0-.1,V[i][1]), (V[i][0],yy1,V[i][1]), .035, rb, R, 6, 0) for i in range(2, 60, 2)]; bake(R); O['rebar'] = R; return O
def membm():
    """glossy blue sheet membrane with welded seams and slight wrinkles"""
    def f(): n = N('memb'); o = n.coord('Object'); s = n.add('SeparateXYZ'); n.l.new(o, s.inputs[0]); fr = n.math('LESS_THAN', n.math('FRACT', n.math('ADD', n.math('DIVIDE', s.outputs[1], 1.95), 50.0)), .045); w = n.noise(1.4, 4, .5, n.coord('Object', (1,.45,1))); n.p(Base_Color=n.mix(fr, srgb('#1566b8'), srgb('#0d4684')), Roughness=.20, Coat_Weight=.7, Coat_Roughness=.08); n.bump(n.math('ADD', w, n.math('MULTIPLY', fr, .4)), .35, .10); return n.m
    return pmat(('memb',), f)
def drops(path, t0, t1, n=18, s=.10, v=3.0, seed=1, spread=.12):
    """beads that slide along a 3D polyline"""
    P = np.array(path, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.random.default_rng(seed); V, Fc = ico(3); me = None
    for i in range(n):
        o = merged('dr', V, Fc, TRS([(0,0,0)], [[1,1,1.5]]), drop_mat()) if me is None else link(D().objects.new('dr', me)); me = o.data; r = s*q.uniform(.6, 1.2); o.scale = (r,)*3; T = d[-1]/v; ph = q.uniform(0, T); j = q.normal(0, spread, 3); t = t0-ph
        while t < t1:
            for u in np.linspace(0, 1, 9): o.location = [np.interp(u*d[-1], d, P[:, a])+j[a] for a in range(3)]; o.keyframe_insert('location', frame=F(t+u*T*.98))
            t += T
        linear(o)
# ------------------------------------------------------------------ plan cutaway: roofs off, two bores and their cross-passages
def plan(L=230, pas=(-60, 20, 100), t=(0,5), cars_=(6, 6), v=20, h=5.2, lit=1.0):
    """bores along x at y = +-21, cut 5 m above the road"""
    R = rockface('plan', 22); PW = 2.6; xs = sorted(pas); A0, W_ = -L/2, 12.6; Yi, Yo = TX_-W_, TX_+W_
    def blk(x0, x1, y0, y1): box('rk', (x1-x0,y1-y0,h+30), ((x0+x1)/2,(y0+y1)/2,h-(h+30)/2), R, None, .12)
    e = [A0]+[q for p in xs for q in (p-PW-.5, p+PW+.5)]+[L/2]; [blk(e[i], e[i+1], -Yi, Yi) for i in range(0, len(e), 2)]; [blk(A0, L/2, s*Yo if s > 0 else -Yo-190, Yo+190 if s > 0 else -Yo) for s in (-1,1)]; box('bs', (L,2*Yo,2), (0,0,-1.2), R, None, 0)
    cn, wl = concrete('#d9d6cd', 6, 1.3), panelm()
    for s in (-1, 1):
        box('rd', (L,2*W_-.6,.3), (0,s*TX_,-.15), pbrm('asphalt_04', 6, '#c4c4c0', 1, .25, .015, .25, .85), None, 0); box('wo', (L,.8,h+.1), (0,s*(Yo-.4),h/2), cn, None, .05); [box('wi', (e[i+1]-e[i],.8,h+.1), ((e[i]+e[i+1])/2,s*(Yi+.4),h/2), cn, None, .05) for i in range(0, len(e), 2)]; V, Fc = [], []
        def q(a, b, y, wd=.2): k = len(V); V.extend([(a,y-wd/2,.012),(b,y-wd/2,.012),(b,y+wd/2,.012),(a,y+wd/2,.012)]); Fc.append((k,k+1,k+2,k+3))
        [q(A0, L/2, s*TX_+u) for u in (-10.2, 10.2, s*-6.0)]; [q(a, a+4, s*TX_+u*s) for a in np.arange(A0, L/2, 11) for u in (-2.0, 1.9, 5.8)]; mesh('ln', V, Fc, line('#f4f2ea'), None, False)
        for x in np.arange(A0+15, L/2, 34): o = area((x,s*TX_,h+3), 700*lit, '#fff4e0', 6, (x,s*TX_,0))
    for p in xs:
        box('pf', (2*PW,2*Yi+1.6,.3), (p,0,-.13), pbrm('asphalt_04', 5, '#9fcfae', 1, .25, .015, .5, 1.0), None, 0); [box('pw', (.5,2*Yi+1.6,h+.1), (p+s*(PW+.25),0,h/2), concrete('#8fcfa6', 6, 1.2), None, .05) for s in (-1,1)]; area((p,0,h+2.5), 900*lit, '#7dffb0', 4, (p,0,0))
    q_ = np.random.default_rng(3)
    for s, n in zip((-1, 1), cars_):
        for i in range(n): x = A0+10+(L-20)*(i+q_.uniform(.1, .8))/n; y = s*TX_+(-3.9,0,3.9)[q_.integers(0, 3)]-s*1.5; c = car(COL[q_.integers(0, 8)], ('suv','hatch','sedan')[q_.integers(0, 3)]); d = s; roll(c, [(t[0], (x-d*v*(t[1]-t[0])/2, y, 0), 0 if d > 0 else PI), (t[1], (x+d*v*(t[1]-t[0])/2, y, 0), 0 if d > 0 else PI)])

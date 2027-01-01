"""look frames. scenes.py <shot> still out.png w h spp"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from city import *
import pe
def _rg(n, v, a, b):
    m = n.add('MapRange'); n.set(m.inputs[0], v); m.inputs[1].default_value, m.inputs[2].default_value = a, b; m.interpolation_type = 'SMOOTHSTEP'; return m.outputs[0]
def tint_sea(c, em=0.0):
    for m in D().materials:
        if m.name.startswith(('sea','swell','oldsea')): next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Specular Tint'].default_value = c+(1,)
        if em and m.name.startswith('sea'): b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = srgb('#04808c'); b.inputs['Emission Strength'].default_value = em; quiet(m)
N.rg = _rg      # like ramp, but for values outside 0..1
def HZ(L=11000, col='#a9bccb', s=.95, mx=.88):
    for m in D().materials:
        if m.name.startswith(('sgb','sge','sg','pic')): m['fog'] = 1
    for o in D().objects:
        if o.name.startswith(('sb','se','sign','pic')) and o.type == 'MESH': o.visible_shadow = False; o.visible_glossy = False
    fog(L, col, s, 60, mx)
def far(e=60000): C.scene.camera.data.clip_end = e; C.scene.camera.data.clip_start = .5
def yaw_to(p, c): return math.atan2(p[1]-c[1], p[0]-c[0])-PI/2
def movers(name, protos, P0, P1, H, idx, a, b):
    """instances that travel in a straight line from P0 to P1 during the shot (shape key, so motion vectors stay exact)"""
    o = scatter(name, protos, P0, np.ones(len(P0)), R=H, idx=idx); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='m'); k.data.foreach_set('co', np.asarray(P1, np.float32).ravel())
    for t, v in ((a, 0), (b, 1)): k.value = v; k.keyframe_insert('value', frame=F(t))
    for fc in fcurves(o.data.shape_keys):
        fc.extrapolation = 'LINEAR'
        for q in fc.keyframe_points: q.interpolation = 'LINEAR'
    return o
LG = [1.0]; LACE = [0]
def lace_(n, fo, fk):
    """foam as broken lace: cells that open up as it gets older"""
    M = n.math; o = n.coord('Object', (1,.8,1)); w = n.add('TexNoise'); w.inputs['Scale'].default_value = .30; w.inputs['Detail'].default_value = 6; n.l.new(o, w.inputs['Vector']); v = n.add('VectorMath'); v.operation = 'MULTIPLY_ADD'; n.l.new(w.outputs['Color'], v.inputs[0]); v.inputs[1].default_value = (4,4,0); n.l.new(o, v.inputs[2]); E = []
    for sc in (.42, 1.25): q = n.add('TexVoronoi'); q.feature = 'DISTANCE_TO_EDGE'; q.inputs['Scale'].default_value = sc; n.l.new(v.outputs[0], q.inputs['Vector']); E.append(M('SUBTRACT', 1.0, n.rg(q.outputs['Distance'], .0, .30)))
    lc = M('MAXIMUM', M('MULTIPLY', E[0], .9), M('MULTIPLY', E[1], .75)); big = n.noise(.055, 5, .62, n.coord('Object', (1.3,.6,1))); return M('MULTIPLY', n.rg(M('ADD', M('ADD', M('MULTIPLY', lc, .46), M('MULTIPLY', fo, .80*fk)), M('MULTIPLY', M('SUBTRACT', big, .5), .9)), .62, 1.02), .94)
def marine(a, b, wd=None):      # Marine Drive at sunset, after the owner's photos
    import city; city.LIT[0] = .13; from scipy.interpolate import UnivariateSpline
    (wd or (lambda: world('industrial_sunset_puresky', th=126, k=.62, sat=1.5, sun=(14, -78), e=4.4, col='#ffb066', grad=(.72, '#ff8a1e', '#ff9f55', '#5fb3c6', '#1d6ea8'))))(); ext = (-3400, 1500, -5700, -900); S, Rd, Gr, B, lines = ground_today(ext); r = np.random.default_rng(5)
    yy = np.arange(-4960, -2780, 20.0); xs = np.arange(-1100, 100, 1.0); X, Y = np.meshgrid(xs, yy); sh = np.array([xs[np.nonzero(q > 0)[0][0]] for q in S(X, Y)]); g = UnivariateSpline(yy, sh, s=len(yy)*9); y = np.arange(-4960, -2790, 4.0); P = np.stack([g(y), y], 1); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); Nn = np.stack([d[:,1], -d[:,0]], 1); P = P+Nn*34; U = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]      # Nn points inland
    from scipy.spatial import cKDTree; tr = cKDTree(P); z = 3.46
    def off(px, py): q = np.c_[np.ravel(px), np.ravel(py)]; dd, i_ = tr.query(q); return np.where((i_ > 0)&(i_ < len(P)-1), ((q-P[i_])*Nn[i_]).sum(1), 999.0).reshape(np.shape(px))
    ribbon('road', P, Nn, U, -16, 16, md_road(LG[0]), z); ribbon('prom', P, Nn, U, -31, -16, md_prom(LG[0]), z+.16); ribbon('fp', P, Nn, U, 16, 20.5, md_prom(0), z+.16); K = kerbm()
    for o0, o1 in ((-16.2,-15.9),(15.9,16.2),(-1.55,-1.25),(1.25,1.55)): ribbon('kt', P, Nn, U, o0, o1, K, z+.24); [ribbon('ks', P, Nn, U, o_, o_+.001*sg, K, z-.02, z+.24) for o_, sg in ((o0,1),(o1,-1))]
    ribbon('soil', P, Nn, U, -1.3, 1.3, pbrm('brown_mud_leaves_01', 3, '#8a7a60'), z+.2); cw = concrete('#d6cfc0', 4, 1.3); ribbon('wt', P, Nn, U, -32.3, -31, cw, z+.75); ribbon('ws', P, Nn, U, -31, -30.999, cw, z, z+.75); ribbon('wo', P, Nn, U, -33.2, -32.3, cw, z-3.2, z+.75)
    keep = lambda x_, y_: np.where(np.abs(off(x_, y_)) < 600, off(x_, y_)-22.5, 1.0); front = lambda x_, y_: 22 < float(off(np.array([x_]), np.array([y_]))[0]) < 75
    buildings((-3400, 2400, -5700, 3200), front=front, cx=(-120, -4400, 1900), keepout=lambda x_, y_: np.where(off(x_, y_) < 900, off(x_, y_)-20.5, 1.0), nrm_=lambda c_: Nn[tr.query(c_)[1]], rise=lambda x_, y_: .0 if y_ < -2400 else .035 if y_ < -1200 else .06)
    sea((a, b), '#04606e', '#0f8a86', 1.5, rect=(-26000, 26000, -26000, 26000), mud=.6, rough=.10); surf(B, ext, w=17, S=S, k=1.25); tint_sea((.2, .85, 1.0), .16)
    n = 2600000; x, y = r.uniform(-900, 0, n), r.uniform(-4950, -2780, n); q = off(x, y); s = S(x, y); k = (q < -32.4)&(s > -9)&(q > -60)&(r.random(n) < .72); scatter('tet', [tetrapod(i, ('#4b4844','#5a5650','#3b3936','#66615a')[i % 4]) for i in range(6)], np.c_[x, y, np.interp(q, [-50, -32.4], [-.3, 3.1])][k], r.uniform(.95, 1.35, k.sum()), idx=r.integers(0, 6, k.sum()))
    # street furniture and planting
    at = lambda u, o: (np.stack([np.interp(u, U, P[:,0])+np.interp(u, U, Nn[:,0])*o, np.interp(u, U, P[:,1])+np.interp(u, U, Nn[:,1])*o], 1)); hd = lambda u: np.arctan2(np.interp(u, U, d[:,1]), np.interp(u, U, d[:,0]))
    u = np.arange(17, U[-1], 34.0); scatter('lamps', [lamp_post(LG[0])], np.c_[at(u, 0), np.full(len(u), z+.2)], np.ones(len(u)), R=hd(u)); u = np.arange(0, 900, .75); hg = [tree_proto(60+i, 2.0, 420, .16, False, leafmat('#1d5a1a', '#4f9a2c', 5)) for i in range(3)]; scatter('hedge', hg, np.c_[at(u, 0), np.full(len(u), z-.35)]+np.c_[r.normal(0, .25, (len(u), 2)), np.zeros(len(u))], r.uniform(.9, 1.2, len(u)))
    u = np.arange(900, U[-1], 2.4); scatter('hedge2', hg, np.c_[at(u, 0), np.full(len(u), z-.35)], np.full(len(u), 1.35))
    u = np.arange(8, U[-1], 19.0)+r.uniform(-4, 4, len(np.arange(8, U[-1], 19.0))); k = r.random(len(u)) < .72; T = [tree_proto(40+i, 8.0, 5200, .26, True, leafmat('#175016', '#4a962a', 6)) for i in range(4)]; scatter('badam', T, np.c_[at(u[k], -21), np.full(k.sum(), z)], r.uniform(.7, 1.05, k.sum())); u = np.arange(3, U[-1], 11.0); k = r.random(len(u)) < .7; scatter('badam2', T, np.c_[at(u[k], 19.5), np.full(k.sum(), z)], r.uniform(.7, 1.15, k.sum()))
    u = np.arange(12, U[-1], 27.0); PM = [palm(i, 9+i) for i in range(4)]; scatter('palms', PM, np.r_[np.c_[at(u, 21), np.full(len(u), z)], np.c_[at(u+11, -26), np.full(len(u), z)][::3]], r.uniform(.8, 1.1, len(u)+len(u[::3])))
    # traffic keeps left: away from us beside the sea (red lamps), towards us on the city side
    cs, c1, H, I = [], [], [], []; T_ = b-a
    for sd in (-1, 1):
        for l in (3.5, 6.95, 10.4, 13.8):
            u_ = 5.0+r.uniform(0, 12)
            while u_ < U[-1]-10:
                i_ = int(r.choice(9, p=[.14,.19,.15,.13,.08,.15,.07,.07,.02])); u_ += 4.5*(i_ == 8); v_ = (13.5, 12.4, 11.2, 9.8)[int((l-3.5)/3.4+.3)]*(1 if sd < 0 else -1)*T_; cs.append((*at(np.array([u_-v_*.5]), sd*l)[0], z+.02)); c1.append((*at(np.array([u_+v_*.5]), sd*l)[0], z+.02)); H.append(hd(np.array([u_]))[0]+(0 if sd < 0 else PI)); I.append(i_); u_ += 6.2+4.5*(i_ == 8)+r.exponential(9 if sd > 0 else 14)
    TP = traffic_protos(LG[0]); movers('cars', TP, np.array(cs), np.array(c1), np.array(H), np.array(I), a, b); print('md cars', len(cs)); far_ = []
    for kc in ('trunk', 'primary', 'secondary'):
        for Q in lines[kc]:
            if len(Q) > 1: x, y, an = along(Q, 24, 0, 9, r); far_.append(np.c_[x, y, an])
    far_ = np.concatenate(far_); q = S(far_[:,0], far_[:,1]); far_ = far_[(q > 6)&((np.abs(off(far_[:,0], far_[:,1])) > 24))&(r.random(len(far_)) < .5)]; scatter('cars2', TP[:6], np.c_[far_[:,:2], np.full(len(far_), 3.42)], np.ones(len(far_)), R=far_[:,2])
    # city trees
    im = np.zeros((2400, 2450), np.uint8)
    for Q, *_ in pickle.load(open(GEO+'bld.pkl', 'rb')):
        if ext[0] < Q[0,0] < ext[1] and ext[2] < Q[0,1] < ext[3]: cv2.fillPoly(im, [np.round(np.stack([(Q[:,0]-ext[0])/2, (ext[3]-Q[:,1])/2], 1)).astype(np.int32)], 255)
    n = 420000; x, y = r.uniform(ext[0], ext[1], n), r.uniform(ext[2], ext[3], n); s = S(x, y); g_ = Gr(x, y); hl = ridge(x, y, MAL_, 58, 210); p = np.where(hl > 14, .7, np.where(g_ > 128, .16, .30)); k = (s > 14)&(Rd(x, y) < 40)&(r.random(n) < p)&(samp(cv2.dilate(im, np.ones((3,3))), ext, x, y) < 60)&(np.abs(off(x, y)) > 25); forest(np.c_[x, y, 3.2+hl*np.clip(s/60, 0, 1)][k], r.uniform(.7, 1.35, k.sum()), 'park', leaves=1500, a='#16431a', b='#3f7d2a'); print('trees', k.sum())
def f1(a, b):
    marine(a, b)
    cp = (-112, -4520, 66); tg = (-150, -3900, -66); p = (-240, -4050, 66); sign([('मरीन ड्राईव्ह',1.0,WHITE),('३०० वर्षांपूर्वी इथे समुद्र होता',.52,AMBER)], 118, p, yaw_to(p, cp), AMBER)
    HZ(30000, '#c98f6e', .55, .6); cam([(a, cp, tg)], 25, 16); far()
def wk(x, y, L, w, yaw): e = empty('wk', (x,y,2.0), None, (0,0,yaw)); wake(L, w*.3, w, e, .9)
def tuft(i):
    r = np.random.default_rng(i); V, Fc = [], []
    for _ in range(26):
        a_, l_, w_ = r.uniform(0, 6.28), r.uniform(.35, .75), .022; ox, oy = r.normal(0, .13, 2); dx, dy = math.cos(a_), math.sin(a_); b_ = r.uniform(.15, .5)*l_; j = len(V); V += [(ox-dy*w_,oy+dx*w_,0),(ox+dy*w_,oy-dx*w_,0),(ox+dx*b_*.4+dy*w_*.7,oy+dy*b_*.4-dx*w_*.7,l_*.6),(ox+dx*b_*.4-dy*w_*.7,oy+dy*b_*.4+dx*w_*.7,l_*.6),(ox+dx*b_,oy+dy*b_,l_*.92)]; Fc += [(j,j+1,j+2,j+3),(j+3,j+2,j+4)]
    o = mesh('tuft', V, Fc, leafmat('#3f7a1e', '#8ab83c', 11), None, False); o.location = (0,0,-900); return o
def land_old():
    """height of the old islands in metres; hills placed after the hachures of the 1843 map"""
    Z = load('islands'); L, e = Z['land'], Z['ext']; r = 5.0; G = load('ground'); w = samp(G['water'], G['ext'], *np.meshgrid(e[0]+(np.arange(L.shape[1])+.5)*r, e[3]-(np.arange(L.shape[0])+.5)*r)); ys = e[3]-(np.arange(L.shape[0])+.5)*r
    cut = (cv2.erode(w, np.ones((9,9))) > 128)&(ys[:, None] > 0)&(ys[:, None] < 9000); L = np.where(cut, 0, L).astype(np.uint8); L = (cv2.GaussianBlur(L, (0,0), 5) > 127).astype(np.uint8)*255; return L, e, r
HILLS = [(MAL_, 60, 190), ([ll(18.9925,72.8155), ll(19.003,72.8165), ll(19.012,72.8170)], 42, 130), ([ll(18.988,72.8395), ll(18.999,72.8430), ll(19.008,72.8455)], 48, 150), ([ll(18.990,72.8455), ll(19.001,72.8495)], 40, 120), ([ll(18.969,72.8430), ll(18.973,72.8400)], 45, 130), ([ll(18.955,72.8385), ll(18.960,72.8395)], 28, 110), ([ll(19.046,72.8690), ll(19.040,72.8660)], 45, 170), ([ll(19.022,72.8665), ll(19.026,72.8670)], 40, 120), ([ll(19.050,72.8210), ll(19.066,72.8260)], 60, 200), ([ll(19.0005,72.8590), ll(18.9985,72.8590)], 24, 80), ([ll(18.900,72.8110), ll(18.904,72.8130)], 14, 120)]
def isl(a, b, wd=None, sf=1.0):      # the seven islands from the air
    L, e, r5 = land_old(); S = sdf(L, r5).astype(np.float32); step = 16.0; EX = 3.0; X, Y = np.meshgrid(np.arange(e[0], e[1], step), np.arange(e[2], e[3], step)); s = samp(S, e, X, Y)+nz(X, Y, 260, 5, 3)*34; hl = np.zeros(X.shape)
    for P, H, w in HILLS: hl = np.maximum(hl, ridge(X, Y, P, H, w)*(1+.45*nz(X, Y, 240, 5, 9)))
    flat = np.interp(s, [-700, -260, -40, 0, 50, 300], [-6, -1.8, -.5, .4, 2.6, 6]); mid = ((X > ll(0,72.815)[0])&(X < ll(0,72.866)[0])&(Y > ll(18.962,0)[1])&(Y < ll(19.05,0)[1])).astype(np.float32); mid = cv2.GaussianBlur(mid, (0,0), 24); mud = nz(X, Y, 900, 6, 21)
    Z = np.where(s < 0, flat+mid*(1.75+3.6*mud)*np.clip(-s/60, 0, 1), flat+hl*np.clip(s/160, 0, 1)*EX+np.clip(s/200, 0, 1)*nz(X, Y, 420, 5, 13)*7)
    dep = np.clip(-Z, 0, 6); B = save('oldB', np.dstack([np.clip(s/3+128, 0, 255)[::-1], (mid*255)[::-1], (np.clip(1-dep/2.6+.35*nz(X, Y, 600, 5, 44), 0, 1)*255*np.clip((s+900)/500, 0, 1))[::-1]]).astype(np.uint8)); ext = (e[0], e[1], e[2], e[3])
    def gm():
        n = N('oldg'); M = n.math; o = geotex(n, B, ext); sp = n.add('SeparateXYZ'); n.l.new(n.add('NewGeometry').outputs['Position'], sp.inputs[0]); z = sp.outputs[2]
        g, _, h = scan(n, 'aerial_grass_rock', 300, '#8fb555', 1, None, 1.15, .95); g2, _, _ = scan(n, 'leafy_grass', 170, '#5f9a3c', 1, None, 1.2, .85); c = n.mix(n.ramp(n.noise(.0035, 6, .65), .38, .60), g, g2); d, _, _ = scan(n, 'dirt_aerial_02', 260, '#d39a62', 1, None, 1.0, 1.0); c = n.mix(M('MULTIPLY', n.ramp(n.noise(.0021, 6, .7, n.coord('Object', (1,1,1), (0,0,1))), .60, .70), .8), c, d)
        sd, _, _ = scan(n, 'aerial_beach_01', 200, '#f3dcae', 1, None, .9, 1.45); md, _, _ = scan(n, 'brown_mud_03', 210, '#a5845c', 1, None, .8, 1.5); w = M('ADD', z, M('MULTIPLY', M('SUBTRACT', n.noise(.012, 5, .65), .5), 2.6)); c = n.mix(n.rg(w, 1.2, 2.4), n.mix(o[1], sd, md), c); c = n.mix(n.rg(w, -.2, .5), srgb('#5d5847'), c); n.p(Base_Color=c, Roughness=n.math('SUBTRACT', .9, M('MULTIPLY', M('SUBTRACT', 1.0, n.rg(w, .0, .9)), .5)), Specular_IOR_Level=.35); n.bump(h, .5, 8); return n.m
    (wd or (lambda: world('kloofendal_48d_partly_cloudy_puresky', rot=200, k=.75, sat=1.5, sun=(30, 258), e=8.5, col='#ffdcae')))(); gridm('old', X, Y, Z, pmat(('oldg',), gm))
    n = N('oldsea'); m = sea_nodes(n, (a, b), '#023f63', '#06597a', 2.6, .16, .7); o = geotex(n, B, ext); bc = n.b.inputs['Base Color'].links[0].from_socket; sh = o[0]; n.set(n.b.inputs['Base Color'], n.mix(n.math('MULTIPLY', n.ramp(sh, .02, .95), .75), bc, n.mix(o[1], srgb('#1fb3ae'), srgb('#4f8f78')))); so_ = mesh('seaO', [(-60000,-40000,0),(60000,-40000,0),(60000,60000,0),(-60000,60000,0)], [(0,1,2,3)], m, None, False)
    # surf on the open west side
    def fm():
        q = N('oldsurf'); M = q.math; o = geotex(q, B, ext); sh = M('MULTIPLY', M('SUBTRACT', .5, o[2]), 768.0); e_ = M('SUBTRACT', 1.0, M('DIVIDE', sh, M('ADD', 25.0, M('MULTIPLY', q.noise(.0012, 3), 130.0)))); al = q.rg(M('ADD', M('MULTIPLY', q.noise(.022, 7, .72, q.coord('Object', (1.6,.7,1))), 1.2), M('MULTIPLY', e_, .5)), .80, 1.02); q.p(Base_Color=srgb('#edf1ee'), Roughness=.7, Alpha=M('MULTIPLY', M('MULTIPLY', al, M('GREATER_THAN', e_, 0.0)), M('SUBTRACT', 1.0, o[1]))); return q.m
    kp = (s < 30)&(s > -190)&(mid < .5); gridm('oldf', X, Y, X*0+1.5, pmat(('oldsurf',), fm), kp[:-1,:-1]&kp[1:,1:]).visible_shadow = False
    q = np.random.default_rng(2); n_ = 2600000; x, y = q.uniform(e[0], e[1], n_), q.uniform(e[2], e[3], n_); si = samp(S, e, x, y); zz = samp(Z[::-1].astype(np.float32), ext, x, y); dn = nz(x, y, 700, 5, 33); k = (si > 25)&(dn+q.uniform(-.35, .35, n_) > -.12); k &= q.random(n_) < .85; forest(np.c_[x, y, zz-3][k], q.uniform(1.8, 3.4, k.sum()), 'ofor', leaves=700, a='#14480f', b='#4c9326'); print('groves', k.sum())
    # far land from real heights
    dm = GEO+'far.npz'
    if os.path.exists(dm):
        d = np.load(dm); xx, yy, zf = d['x'], d['y'], d['z'].astype(float); XX, YY = np.meshgrid(xx, yy); zf = cv2.GaussianBlur(zf, (0,0), 1.3); kp = (YY > 10300)|(XX > 6400); zf = np.where(zf < 3.2, -12, zf*2.0+2)*1.0; edge = np.minimum(np.abs(YY-10300), 1e9); zf -= 14*np.clip(1-np.maximum(YY-10300, XX-6400)/900+nz(XX, YY, 1500, 5, 3)*.9, 0, 1); mm = pmat(('oldg',), gm); gridm('farl', XX, YY, zf, mm, kp[:-1,:-1])
    q = np.random.default_rng(8); n_ = 160000; x, y = q.uniform(-9000, 15000, n_), q.uniform(-2000, 30000, n_); gx = np.clip(np.searchsorted(xx, x), 0, len(xx)-1); gy = np.clip(np.searchsorted(yy, y), 0, len(yy)-1); hz = zf[gy, gx]; k = (hz > 7)&((y > 10600)|(x > 6800))&(nz(x, y, 1500, 5, 4)+q.uniform(-.3, .3, n_) > -.1); forest(np.c_[x, y, hz-6][k], q.uniform(6, 11, k.sum()), 'ffor', leaves=420, a='#1a4a16', b='#4f8a2c')
    shp = phm('dutch_ship_large_01', .5); SP = [(-3900,-6200,.7),(-2600,-9300,.5),(4700,-4300,2.2),(5200,-1500,2.0),(4300,-6300,1.7),(-4300,-900,.9)]; scatter('ships', [shp], np.array([(x, y, -20) for x, y, _ in SP]), np.array([21,24,20,20,22,20.0]), R=np.array([z_ for *_, z_ in SP])); [wk(x, y, 420, 95, z_) for x, y, z_ in SP]
    return dict(L=L, e=e, S=S, X=X, Y=Y, Z=Z, s=s, gm=gm, sea=so_, ext=ext)
NM = (('कुलाबा',18.905,72.813,0,1500),('धाकटा कुलाबा',18.9165,72.8285,2100,2100),('बॉम्बे बेट',18.944,72.827,0,1900),('माझगाव',18.967,72.846,300,1500),('परळ',19.004,72.846,300,1250),('वरळी',19.006,72.8165,-500,1250),('माहीम',19.032,72.838,-300,1500))
def names(ts=None, only=None, k=1.0, yaw=-.13, pitch=-.42, z=1050):
    """name boards of the islands; ts = start time of each"""
    for i, (t, la, lo, dx, w) in enumerate(NM):
        if only is not None and i not in only: continue
        x, y = ll(la, lo); t0 = None if ts is None else ts[i]; sign([(t, 1.0, WHITE)], w*1.1*k, (x+dx*k, y, z), yaw, AMBER, pitch=pitch, t=t0); o = tube('pin', [(x,y,10),(x+dx*.6*k,y,z*.61)], 16*k, glow(AMBER, 1.2), None, 1)
        if t0 is not None: vis(o, [(t0-20, False), (t0+.05, True)])
def f2(a, b):
    isl(a, b); names(); cp = (-2900, -19200, 15600); tg = (400, -2250, 0)
    HZ(420000, '#8fc0e0', .9, .8); C.scene['foc'] = 1; cam([(a, cp, tg)], 41, 16); far(160000)
def stone(size=5.0, tint='#cdbd9f', wet=False):
    def f():
        n = N('masn'); c, r, h = scan(n, 'rock_wall_02', size, tint, 1, None, .75, 1.35); sp = n.add('SeparateXYZ'); n.l.new(n.add('NewGeometry').outputs['Position'], sp.inputs[0]); k = n.math('ADD', sp.outputs[2], n.math('MULTIPLY', n.noise(.35, 5, .7), 2.2)); w = n.math('SUBTRACT', 1.0, n.rg(k, 2.4, 3.6)); c = n.mix(n.math('MULTIPLY', w, .72), c, srgb('#2c2f22')); c = n.mix(n.math('MULTIPLY', n.ramp(n.noise(.25, 5, .7), .52, .7), .35), c, srgb('#4d5a34')); n.p(Base_Color=c, Roughness=n.math('SUBTRACT', .92, n.math('MULTIPLY', w, .5))); n.bump(h, .9, .14); return n.m
    return pmat(('masn', size, tint), f)
def cw(y): return 26*np.sin(np.asarray(y)/310.0)+(np.asarray(y)/900.0)**2*70
def vel(a, b, end=1500, wd=None, puffs=None, heaps=(46, 118, 215), ships=((-250,560,2.2),(-430,980,.6),(-150,1050,1.2)), veg=True, sw=1.0, fk=1.0):      # the wall of 1784: high tide on the left, drying land on the right. y = along the wall, north. end = the wall is only built this far, sea on both sides
    dry = end >= 1500; (wd or (lambda: world('kloofendal_48d_partly_cloudy_puresky', rot=250, k=.85, sat=1.35, sun=(27, 128), e=7.5, col='#ffcf96', grad=(.35, '#ffd9a0', '#ffd9a0', '#58b2e6', '#1767ae'))))(); q = np.random.default_rng(3); c = cw
    ys = np.arange(-120, max(end, -102), 6.0); prof = [(-13.5,-3),(-7.4,3.4),(-5.0,5.3),(-4.6,6.5),(-3.7,6.5),(-3.7,5.5),(4.4,5.5),(4.4,6.2),(5.1,6.2),(5.3,5.2),(8.6,-2.6)]; V, Fc, k = [], [], len(prof)
    for y in ys: V += [(c(y)+px, y, pz) for px, pz in prof]
    st, tr = [], []
    for i in range(len(ys)-1): [(tr if j == 5 else st).append((i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j)) for j in range(k-1)]
    if end > -60: raw('wal', [(x_-.30 if i_ % len(prof) > 6 else x_+.25, y_, z_-.12) for i_, (x_, y_, z_) in enumerate(V)], st, pbrm('rough_concrete', 3, '#6e6250'))
    def blk(i):      # one dressed basalt block, its own tone
        r = np.random.default_rng(i); o = box('bk', (.72,1.36*r.uniform(.8, 1.1),.74), (0,0,0), None, None, .07, seg=2); sb = o.modifiers.new('s', 'SUBSURF'); sb.subdivision_type = 'SIMPLE'; sb.levels = sb.render_levels = 2; tx = D().textures.new('t%d' % i, 'CLOUDS'); tx.noise_scale = .45; dm = o.modifiers.new('d', 'DISPLACE'); dm.texture = tx; dm.strength = .11; dm.texture_coords = 'GLOBAL'; o.location = (i*3.1,0,0); bpy.context.view_layer.update(); me = D().meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.materials.append(basalt_()); o.location = (0,0,-900); return o
    def basalt_():
        def f(): n = N('bslt'); M = n.math; r_ = n.add('ObjectInfo').outputs['Random']; c_, rg, h = scan(n, 'rock_boulder_cracked', 1.7, None, 1, None, .55, 1.2); r2 = M('FRACT', M('MULTIPLY', r_, 9.7)); t_ = n.mix(r_, srgb('#4f4a45'), srgb('#a3917a')); t_ = n.mix(M('GREATER_THAN', r2, .80), t_, srgb('#7d664f')); c_ = n.mix(1.0, c_, t_, 'MULTIPLY'); c_ = n.mix(.35, c_, t_); sp = n.add('SeparateXYZ'); n.l.new(n.add('NewGeometry').outputs['Position'], sp.inputs[0]); w_ = M('SUBTRACT', 1.0, n.rg(M('ADD', sp.outputs[2], M('MULTIPLY', n.noise(.4, 4), 2.0)), .2, 1.8)); c_ = n.mix(M('MULTIPLY', w_, .6), c_, srgb('#3f4a26')); n.p(Base_Color=c_, Roughness=.82); n.bump(h, .9, .05); return n.m
        return pmat(('bslt',), f)
    BK = [blk(i) for i in range(6)]; PP = []; RZ = []
    for j_ in range(10):
        zz_ = 4.75-.75*j_; xo = 5.1+(5.0-zz_)*.435
        for y_ in np.arange(-70+.7*(j_ % 2), min(620, end-j_*.0), 1.42): PP.append((c(y_)+xo, y_, zz_)); RZ.append(-math.atan(float(c(y_+1)-c(y_-1))/2))
    for x_, z_ in ((4.75, 5.95), (-4.15, 6.15), (-4.95, 5.75), (-5.6, 5.0), (-6.4, 4.3)):
        for y_ in np.arange(-70, min(620, end), 1.42): PP.append((c(y_)+x_, y_, z_)); RZ.append(-math.atan(float(c(y_+1)-c(y_-1))/2))
    if PP: scatter('blocks', BK, np.array(PP)+q.normal(0, .03, (len(PP), 3)), q.uniform(.97, 1.04, len(PP)), R=np.array(RZ)+PI*(q.random(len(PP)) < .5)); print('blocks', len(PP))

    def tm_(): n = N('track'); a_, r, h = scan(n, 'brown_mud_leaves_01', 5, '#d8b58a', 1, None, .9, 1.35); g, _, _ = scan(n, 'grassy_cobblestone', 4.5, '#cdbb9d', 1, None, .5, 1.1); n.p(Base_Color=n.mix(n.math('MULTIPLY', n.ramp(n.noise(.12, 6, .7), .40, .62), .45), g, a_), Roughness=.92); n.bump(h, .5, .06); return n.m
    end > -60 and raw('trk', V, tr, pmat(('track',), tm_))
    n_ = 9000; y = q.uniform(-60, max(-59, min(1300, end+14)), n_); u = q.random(n_); sc = q.uniform(.55, 1.45, n_); P = np.c_[c(y)-6.4-u*9.5, y, 3.9-u*6.4+q.uniform(-.2, .3, n_)]
    def rk(i): r = np.random.default_rng(i); v, f = ico(2, .0, i); v = np.array(v, float); v = np.clip(v*r.uniform(.8, 1.25, 3), -.72, .72)*(1+.12*r.normal(size=(len(v), 1))); o = mesh('rk', v*1.05, f, stone(3.2, '#8d8271'), None, True, angle=28); o.location = (0,0,-900); return o
    BL = [phm('namaqualand_boulder_02', .03, size=.9), phm('namaqualand_boulder_03', .04, size=.8), phm('namaqualand_boulder_05', .03, size=1.7)]; end > -60 and scatter('arm', BL, P, sc)
    # sea: long swells that break on the stones
    n = N('sea'); m = sea_nodes(n, (a, b), '#034e66', '#0a7f86', 1.25, .07, .6); yy = np.arange(-300, 1500, 60.0); V = [(-26000,y,2.6) for y in yy]+[(float(c(y))-6,y,2.6) for y in yy]; k = len(yy); mesh('sea', V+[(-26000,26000,2.6),(-520,26000,2.6),(-520,1440,2.6)], [(i,k+i,k+i+1,i+1) for i in range(k-1)]+[(k-1,2*k-1,2*k+1,2*k)], m, None, False); X, Y = np.meshgrid(np.arange(-420, 6 if dry else 320, 1.3 if dry else 1.6), np.arange(-120, 1300, 1.3 if dry else 1.6)); d = c(Y)-9.5-X; sm = lambda w_: (lambda u_: u_*u_*(3-2*u_))(np.clip((Y-end)/w_, 0, 1)) if not dry else np.zeros_like(Y); op = sm(45.0); hid = (d < -2)&(Y < end); ph = d/34+.35*nz(X, Y, 130, 3, 5); amp = np.interp(d, [-6, 0, 26, 130, 420], [1.2, 1.35, 1.25, .75, .0]); W = np.power(.5+.5*np.sin(2*PI*ph), 2.6); amp = (amp*(1-op)*(d > -2)+op*np.interp(np.abs(d), [0, 130, 300], [.85, .7, 0]))*sw; A_ = amp*(.75+.7*nz(X, Y, 60, 3, 8)); Wk = [np.mean(np.power(.5+.5*np.sin(np.linspace(0, 2*PI, 400, endpoint=False)), 2.6)*np.exp(-1j*h_*np.linspace(0, 2*PI, 400, endpoint=False))) for h_ in range(4)]; zz = 2.72+A_*Wk[0].real+.10*nz(X, Y, 7, 3, 9)*np.clip((420-np.abs(d))/80, 0, 1)-np.interp(np.abs(d), [290, 400] if not dry else [330, 420], [0, .5])
    n = N('swell'); m = sea_nodes(n, (a, b), '#03566b', '#0d8a8a', 1.1, .07, .6); bc = n.b.inputs['Base Color'].links[0].from_socket; AT = lambda k_: (lambda q_: (setattr(q_, 'attribute_name', k_), q_.outputs['Fac'])[1])(n.add('Attribute')); SW = n.add('Value'); M_ = n.math; cr_ = M_('POWER', M_('MAXIMUM', M_('SINE', M_('SUBTRACT', M_('MULTIPLY', M_('ADD', AT('ph'), SW.outputs[0]), 2*PI), .5)), 0.0), 5.0); fo_ = M_('MINIMUM', M_('ADD', AT('fo'), M_('MULTIPLY', AT('cr'), cr_)), 1.0); al = n.rg(n.math('ADD', n.math('MULTIPLY', n.noise(.22, 10, .8, n.coord('Object', (1.5,.7,1))), 1.7), n.math('MULTIPLY', fo_, .75*fk)), 1.0, 1.62); al = lace_(n, fo_, fk) if LACE[0] else al; n.set(n.b.inputs['Base Color'], n.mix(al, bc, srgb('#eef2f0'))); rr = n.b.inputs['Roughness'].links[0].from_socket; n.set(n.b.inputs['Roughness'], n.math('ADD', rr, n.math('MULTIPLY', al, .5)))
    o = gridm('swell', X, Y, np.where(hid, -4, zz), m); fo = np.interp(d, [-4, 6, 20, 46, 120], [.95, .62, .25, .08, 0])*(1-sm(22.0))*(dry | (d > -2))
    for k_, v_ in (('fo', fo), ('ph', ph), ('cr', np.interp(np.abs(d), [0, 60, 150], [.62, .42, 0])*(1-.55*op))): o.data.attributes.new(k_, 'FLOAT', 'POINT').data.foreach_set('value', v_.astype(np.float32).ravel())
    o.shape_key_add(name='Basis'); base = np.empty(X.size*3, np.float32); o.data.vertices.foreach_get('co', base); base = base.reshape(-1, 3); TW = 4.8; fr = np.arange(int(F(a))-3, int(F(b))+5)
    for h_ in (1, 2, 3):      # travelling wave = sum of standing ones
        for kind in (0, 1):
            w_ = 2*(Wk[h_]*np.exp(2j*PI*h_*ph)); w_ = w_.real if kind == 0 else -w_.imag; K_ = o.shape_key_add(name='h%d%d' % (h_, kind)); K_.slider_min = -1; K_.slider_max = 1; co = base.copy(); co[:, 2] += (np.where(hid, 0, A_*w_)).ravel(); K_.data.foreach_set('co', co.ravel())
            for f_ in fr: t_ = (f_-1)/30+a; K_.value = (math.cos if kind == 0 else math.sin)(2*PI*h_*t_/TW); K_.keyframe_insert('value', frame=int(f_))
    for f_ in (fr[0], fr[-1]): SW.outputs[0].default_value = ((f_-1)/30+a)/TW; SW.outputs[0].keyframe_insert('default_value', frame=int(f_))
    lin(n)
    if not dry: n = N('sea2'); m2 = sea_nodes(n, (a, b), '#04566a', '#0e8386', 1.6, .07, .6); y2 = np.arange(-300, 1500, 60.0); k = len(y2); mesh('seaR', [(float(c(y))-(6 if y >= end else -7),y,2.62) for y in y2]+[(1500,y,2.62) for y in y2], [(i,k+i,k+i+1,i+1) for i in range(k-1)], m2, None, False)
    # land side: below sea level, mud drying, pools, first green
    X, Y = np.meshgrid(np.arange(-4, 1400, 2.5), np.arange(-160, 1700, 2.5)); d = X-c(Y); z = np.interp(d, [0, 9, 30, 300, 700, 1400], [1.0, -.6, -.95, -.25, 1.8, 6])+np.maximum(nz(X, Y, 80, 6, 41)*4.6+.25, -1.3)+nz(X, Y, 14, 4, 42)*.18+np.clip((Y-1250)/300, 0, 1)*4
    def lm():
        n = N('dry'); M = n.math; sp = n.add('SeparateXYZ'); n.l.new(n.add('NewGeometry').outputs['Position'], sp.inputs[0]); k_ = M('ADD', sp.outputs[2], M('MULTIPLY', M('SUBTRACT', n.noise(.10, 6, .66), .5), 1.5)); w, _, h = scan(n, 'coast_sand_rocks_02', 8, '#a07a55', 1, None, .8, .95); dr, _, _ = scan(n, 'mud_cracked_dry_03', 7, '#c79a6c', 1, None, .95, .92); g, _, _ = scan(n, 'leafy_grass', 6, '#86b04a', 1, None, 1.1, .85); cc = n.mix(n.rg(k_, -1.7, -1.0), w, dr); cc = n.mix(M('MULTIPLY', n.rg(k_, -.95, -.4), .92), cc, g); n.p(Base_Color=cc, Roughness=n.math('ADD', .35, n.math('MULTIPLY', .6, n.rg(k_, -1.9, -1.3))), Specular_IOR_Level=.4); n.bump(h, .9, .12); return n.m
    if dry: gridm('dry', X, Y, z, pmat(('dry',), lm)); n = N('pool'); n.p(Base_Color=srgb('#2f5a5c'), Roughness=.03, Specular_IOR_Level=.5); n.bump(n.noise(.8, 3), .06, .05); xs = [float(c(v)) for v in (-160, 400, 1000, 1700)]; mesh('pool', [(20,-160,-1.62),(1400,-160,-1.62),(1400,1700,-1.62),(75,1700,-1.62)], [(0,1,2,3)], n.m, None, False)
    n_ = 260000 if dry and veg else 0; x, y = q.uniform(8, 1390, n_), q.uniform(-100, 1690, n_); zz = samp(z[::-1].astype(np.float32), (-4, 1400, -160, 1700), x, y); k_ = (zz > -.75)&(x-c(y) > 13)&(np.hypot(x-25, y+52) > 58)&(q.random(n_) < np.clip((zz+.75)*.5, 0, .75)*(nz(x, y, 45, 3, 77) > -.1)); PP = np.c_[x, y, zz][k_]; h_ = q.random(len(PP)) < .025; n_ and scatter('pl', [palm(i, 10+i) for i in range(5)], PP[h_], q.uniform(.75, 1.1, h_.sum())); n_ and forest(PP[~h_], q.uniform(.12, .42, (~h_).sum())+.35*(q.random((~h_).sum()) < .08), 'sh', leaves=4200, a='#1f5516', b='#5f9a2c'); print('plants', len(PP))
    wd = pbrm('wood_table_worn', 1.6, '#9a7b5a', 1, .3, .01, .8, .9)
    for y0 in heaps:      # stone heaps and timber shear-legs of the builders
        x0 = float(c(y0)); m_ = 70; th = q.uniform(0, 6.28, m_); rr = q.uniform(0, 2.1, m_); scatter('hp%d' % y0, BL, np.c_[x0+2.0+rr*np.cos(th)*.8, y0+rr*np.sin(th)*1.7, 5.7+(2.1-rr)*.55], q.uniform(.4, .8, m_)); tp = (x0-5.6, y0+9, 13.5)
        for bx, by in ((-3.0,5.5),(-3.0,12.5),(3.2,9)): cyl('leg', (x0+bx,y0+by,5.4), tp, .17, wd, None, 8, 0, .12)
        cyl('rope', tp, (tp[0],tp[1],8.7), .035, simple('#b59c6b', .9, name='rope'), None, 6, 0); box('blk', (1.5,1.1,.95), (tp[0],tp[1],8.2), stone(2.6), None, .08)
    GR = [tuft(i) for i in range(4)]; n_ = 420000 if dry and veg else 0; x, y = q.uniform(5, 130, n_), q.uniform(-50, 190, n_); zz = samp(z[::-1].astype(np.float32), (-4, 1400, -160, 1700), x, y); k_ = (zz+nz(x, y, 9, 4, 61)*.8 > -.62)&(x-c(y) > 9.2)&(q.random(n_) < .8); n_ and scatter('blades', GR, np.c_[x, y, zz-.02][k_], q.uniform(.7, 1.5, k_.sum())); print('grass', k_.sum())
    # Worli hill at the far end
    X, Y = np.meshgrid(np.arange(-620, 2600, 12.0), np.arange(1240, 4600, 12.0)); s = np.minimum(Y-1330-60*nz(X, Y, 300, 4, 6)-np.clip(-X-120, 0, 999)*.9, (X+470)*1.2+nz(X, Y, 200, 4, 7)*60); z = np.interp(s, [-60, 0, 60, 260], [-6, 2.0, 8, 12])+ridge(X, Y, [(-40, 1950), (160, 3900)], 62, 260)*np.clip(s/240, 0, 1)*(1+.3*nz(X, Y, 220, 5, 11)); gridm('wor', X, Y, z, terrain_mat(1.0, 40, 30, '#a8b56a')); n_ = 60000; x, y = q.uniform(-600, 2580, n_), q.uniform(1260, 4500, n_); zz = samp(z[::-1].astype(np.float32), (-620, 2600, 1240, 4600), x, y); k_ = (zz > 5)&(q.random(n_) < .55); PP = np.c_[x, y, zz-.5][k_]; h_ = q.random(len(PP)) < .3; scatter('pw', [palm(9+i, 10+i) for i in range(4)], PP[h_], q.uniform(.9, 1.3, h_.sum())); forest(PP[~h_], q.uniform(.8, 1.5, (~h_).sum()), 'fw', leaves=800, a='#1a4a16', b='#4f8a2a')
    pf = puffs if puffs is not None else [(y0, r_, a-.45) for y0, r_ in ((18,5),(74,8),(150,7),(262,11),(410,9))]
    [dust((float(c(y0))-12, y0, 4.5), t0, r_, 9, '#f3f6f5', 2.2, int(y0)+3, .8, .8) for y0, r_, t0 in pf]; C.scene['fc'] = 1
    if ships: shp = phm('dutch_ship_large_01', .7); scatter('ships', [shp], np.array([(x, y, 1.2) for x, y, _ in ships], float), np.full(len(ships), 1.5), R=np.array([z_ for *_, z_ in ships]))
def f3(a, b):
    vel(a, b)
    cp = (25, -52, 33); tg = (8, 150, -21)
    for t, x, y, z, w, col in ((['हॉर्नबी वेलार्ड','१७८४'],14,300,34,84,AMBER),(['समुद्र'],-34,120,13,27,'#4aa8ff'),(['कोरडी जमीन'],52,120,9,32,GREEN)): p = (x,y,z); sign([(s_, (1.0,.8)[i], (WHITE, AMBER)[i]) for i, s_ in enumerate(t)], w, p, yaw_to(p, cp), col)
    tint_sea((.35, .9, 1.0)); HZ(26000, '#a8cfe4', .9, .8); cam([(a, cp, tg)], 24, 16); far()
if __name__ == '__main__':
    name, mode, out, w, h, spp = sys.argv[1:7]; t0 = time.time(); reset(); T0[0] = 0; pe.T0[0] = 0; globals()[name](0.0, 4.0); setup(bounces=4); s = C.scene; [face_cam() for _ in (1,) if s.get('fc')]; s.cycles.denoising_prefilter = 'ACCURATE'; s.cycles.transparent_max_bounces = 120 if s.get('fc') else 24; s.cycles.adaptive_min_samples = 4; s.view_settings.exposure = dict(f1=.32, f2=.42, f3=.12).get(name, .12); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = int(w), int(h), int(spp); s.frame_set(1); s.render.filepath = out; print('built %.0fs' % (time.time()-t0), flush=True); t1 = time.time(); bpy.ops.render.render(write_still=True); print(name, 'render %.0fs' % (time.time()-t1))

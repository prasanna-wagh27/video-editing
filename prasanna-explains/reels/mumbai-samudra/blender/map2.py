"""Marine Drive and the full-city map, second version"""
from city2 import *
from flood2 import tree_nat, leaf2
import city2
def marine2(a, b):
    """same road, sea and light as before; the buildings become detailed models on the same footprints, trees with small leaves"""
    import city; old = Q.buildings, Q.forest, Q.tree_proto
    def bl(ext, *_z, front=None, cx=None, keepout=None, nrm_=None, rise=None, **k):
        sk = lambda x, y: False; R = []; F_ = []
        for x, y, an, w, d, h in rects_of(ext, 1, rise):
            m = float(keepout(np.array([x]), np.array([y]))[0]); nx, ny = nrm_((x, y)) if m < 200 else (1, 0); hd_ = math.atan2(ny, nx); ext_ = .5*(abs(w*math.cos(an-hd_))+abs(d*math.sin(an-hd_)))
            if m < -20: continue
            if m < ext_+1.5: x += nx*(ext_+1.5-m); y += ny*(ext_+1.5-m)
            if front(x, y): continue
            R.append((x, y, an, w, d, h))
        row(nrm_, keepout)
        place(R, 3.35, 3, True, .13, 'bldg')
    city.GV2[0] = 1; Q.buildings = bl
    Q.forest = lambda P, S_, name='park', leaves=0, a='', b='', **k: trees2(P, S_, 'park')
    def tp(seed=0, H=9.0, leaves=1500, ls=.55, trunk=True, m=None): return tree_nat(seed, H, 15000, .13, leaf2('#1a4c18', '#4f942e', 6)) if H == 8.0 else old[2](seed, H, leaves, ls, trunk, m)
    Q.tree_proto = tp
    try: Q.marine(a, b)
    finally: Q.buildings, Q.forest, Q.tree_proto = old
def row(nrm_, keepout):
    """the cream art deco row beside the road: 5 to 6 floors, long balconies, one house next to the other"""
    import bld; q = np.random.default_rng(12); bld._MD.clear(); M = [building(400+i, W, 17, fl, 3.3, 2.9, st, False, 2, True, .16) for i, (W, fl, st) in enumerate([(24,5,'deco'),(27,6,'deco'),(22,5,'balc'),(25,6,'deco'),(29,5,'deco'),(23,6,'balc')])]; L = [24,27,22,25,29,23]; P, A, I = [], [], []
    y = -4700.0; x = -100.0
    for _ in range(90):
        i = int(q.integers(0, 6))
        for _k in range(14): nx, ny = nrm_((x, y)); m = float(keepout(np.array([x]), np.array([y]))[0]); e_ = 12.0-m; x += nx*e_; y += ny*e_
        if m > 200 or y > -2900: break
        P.append((x, y, 3.4)); A.append(math.atan2(ny, nx)+PI/2); I.append(i); tx, ty = -ny, nx; sg_ = 1 if ty > 0 else -1; st = (L[i]+L[int(q.integers(0, 6))])/2+3.0; x += tx*sg_*st; y += ty*sg_*st
    scat3('mdrow', M, np.array(P), np.ones((len(P), 3)), np.array(A), np.array(I)); print('deco row', len(P), flush=True)
def farland2(z0=2.0):
    """mainland: the real heights with finer relief, woods, fields, bare ridges, villages and trees"""
    d = np.load(GEO+'far.npz'); x, y = d['x'], d['y']; z = d['z'].astype(float); xs = np.arange(-11000, 30000, 46.0); ys = np.arange(5000, 41400, 46.0); X, Y = np.meshgrid(xs, ys); gx = (X-x[0])/(x[1]-x[0]); gy = (Y-y[0])/(y[1]-y[0]); Zs = cv2.remap(cv2.GaussianBlur(z, (0,0), 1.0).astype(np.float32), gx.astype(np.float32), gy.astype(np.float32), cv2.INTER_CUBIC); land = Zs > 3.2; hh = np.clip(Zs-6, 0, None); rid = 1-np.abs(nz(X, Y, 1500, 5, 31)); Z = np.where(land, Zs+z0+hh*.9+np.clip(hh/60, 0, 1)*(rid-.6)*130+nz(X, Y, 420, 4, 32)*(5+.10*hh), -12); kp = (Y > 8150)|(X > 5600)
    def f():
        n = N('farl2'); M = n.math; ge = n.add('NewGeometry'); sn = n.add('SeparateXYZ'); n.l.new(ge.outputs['Normal'], sn.inputs[0]); sp = n.add('SeparateXYZ'); n.l.new(ge.outputs['Position'], sp.inputs[0]); wd, _, h = scan(n, 'leafy_grass', 260, '#5d7d3a', 1, None, .9, .8); dr, _, _ = scan(n, 'dirt_aerial_02', 420, '#c99f6c', 1, None, .9, 1.25); rk, _, _ = scan(n, 'cliff_side', 380, '#a58d72', 1, None, .6, 1.1); gr, _, _ = scan(n, 'leafy_grass', 330, '#b6c26a', 1, None, .9, 1.25)
        v = n.add('TexVoronoi'); v.inputs['Scale'].default_value = 1/240; v.distance = 'CHEBYCHEV'; n.l.new(n.coord('Object', (1,1.7,1)), v.inputs['Vector']); fld = n.mix(.55, gr, n.mix(.55, v.outputs['Color'], srgb('#9a9a50')), 'MULTIPLY'); fld = n.mix(.5, fld, gr); pl = n.noise(1/2600, 6, .62); c = n.mix(n.ramp(pl, .44, .54), fld, dr); forest_ = n.ramp(n.noise(1/900, 7, .68, n.coord('Object'), ), .46, .56); hz = n.rg(sp.outputs[2], 25, 90); c = n.mix(M('MAXIMUM', M('MULTIPLY', forest_, .9), M('MULTIPLY', hz, .75)), c, wd); c = n.mix(M('MULTIPLY', M('SUBTRACT', 1.0, n.rg(sn.outputs[2], .78, .93)), .85), c, rk); tn = n.ramp(n.noise(1/1500, 5, .65, n.coord('Object', (1,1,1), (0,0,2))), .60, .68); bt = n.add('TexBrick'); c = n.mix(M('MULTIPLY', M('MULTIPLY', tn, M('SUBTRACT', 1.0, hz)), M('GREATER_THAN', n.noise(1/55, 3, .7), .5)), c, srgb('#d8cfc0')); nt = n.m.node_tree; nt.nodes.remove(bt); cst = M('SUBTRACT', 1.0, n.rg(sp.outputs[2], 5.4, 8.5)); c = n.mix(M('MULTIPLY', cst, .6), c, srgb('#5f6b3c')); n.p(Base_Color=c, Roughness=.92); n.bump(n.noise(1/70, 6, .7), .7, 22); return n.m
    gridm('farl', X, Y, Z, pmat(('farl2',), f), kp[:-1,:-1]&kp[1:,1:]); q = np.random.default_rng(6); k = 150000; px, py = q.uniform(-10900, 29000, k), q.uniform(5200, 24000, k); s = samp(Z[::-1].astype(np.float32), (xs[0], xs[-1], ys[0], ys[-1]), px, py); nf = nz(px, py, 1300, 5, 41); ok = (s > 6)&((py > 8200)|(px > 5650))&(q.random(k) < np.clip(.35+nf*1.6+(s-20)/160, .04, .95)); P = np.c_[px, py, s-4][ok]; S_ = np.exp(q.normal(0, .38, ok.sum()))*3.1; j = q.integers(0, 3, ok.sum())
    for i, (c1, c2, h) in enumerate((('#1c3f18','#4a7a2c',9),('#33531c','#86963c',7),('#1f4722','#3f6b34',12))): scatter('ft%d' % i, [tree_proto(90+10*i+u, h, 420, 1.0, False, leafmat(c1, c2, 50+i)) for u in range(3)], P[j == i], S_[j == i])
    print('mainland trees', ok.sum(), flush=True)
def soil(step=14.0):
    """ground made by people: real soil, clods, ruts and stones, with only a slight orange tint"""
    m, e = oldmask(); X, Y = np.meshgrid(np.arange(e[0], e[1], step), np.arange(e[2], 9000, step)); v = samp(m, e, X, Y); k = v > 128; edge = np.clip((v-128)/110, 0, 1); Z = -7*(1-edge)+nz(X, Y, 260, 5, 51)*7+nz(X, Y, 70, 3, 52)*3.0
    def f():
        n = N('soil2'); M = n.math; c1, _, h = scan(n, 'red_laterite_soil_stones', 190, '#eccfa6', 1, None, .50, 1.75); c2, _, h2 = scan(n, 'dirt_aerial_02', 640, '#e8c79c', 1, None, .68, 1.75); c3, _, _ = scan(n, 'brown_mud_leaves_01', 120, '#caa078', 1, None, .7, 1.3); c = n.mix(n.ramp(n.noise(1/420, 6, .65), .40, .60), c1, c2); c = n.mix(n.ramp(n.noise(1/190, 6, .7, n.coord('Object', (1,1,1), (0,0,1))), .52, .66), c, c3); c = n.mix(.13, c, srgb('#e58a34')); c = n.mix(M('MULTIPLY', n.ramp(n.noise(1/900, 4, .6), .5, .72), .30), c, srgb('#6e4a2c')); n.p(Base_Color=c, Roughness=.94, Specular_IOR_Level=.2, Emission_Color=c, Emission_Strength=.06); n.bump(h, .9, 9); return n.m
    return gridm('made', X, Y, Z, pmat(('soil2',), f), k[:-1,:-1]&k[1:,1:]&k[1:,:-1]&k[:-1,1:])
def full2(a, b, wd, tr=260000):
    Q.LG[0] = 0; city2.city.LIT[0] = 0; city2.city.GV2[0] = 1; wd(); ext = (-3400, 4200, -6200, 8200); farland2(); S, Rd, Gr, Bt, lines = ground_today(ext, 2.0, 'u2%d' % int(ext[0]+7*ext[2]), 6.0); q = np.random.default_rng(3); R = rects_of(ext, 1, lambda x_, y_: .0 if y_ < -2400 else .035 if y_ < -1200 else .07); place(R, 3.35, 3, False); sea((a, b), '#04606e', '#0f8a86', 1.5, mud=.6, rough=.10); surf(Bt, ext, w=22, S=S, k=1.2, step=7.0); tint_sea((.2, .85, 1.0), .10)
    im = np.zeros((int((ext[3]-ext[2])/2), int((ext[1]-ext[0])/2)), np.uint8)
    for x, y, an, w, d, h in R: p = cv2.boxPoints(((x, y), (w, d), math.degrees(an))); cv2.fillPoly(im, [np.round(np.stack([(p[:,0]-ext[0])/2, (ext[3]-p[:,1])/2], 1)).astype(np.int32)], 255)
    x, y = q.uniform(ext[0], ext[1], tr), q.uniform(ext[2], ext[3], tr); s = S(x, y); hl = ridge(x, y, MAL_, 58, 210); p = np.where(hl > 14, .8, np.where(Gr(x, y) > 128, .30, .50)); k = (s > 14)&(Rd(x, y) < 40)&(q.random(tr) < p)&(samp(im, ext, x, y) < 60); trees2(np.c_[x, y, 3.2+hl*np.clip(s/60, 0, 1)][k], q.uniform(.8, 1.5, k.sum())*1.35, 'park', q, False); v2.calm_far(5000)

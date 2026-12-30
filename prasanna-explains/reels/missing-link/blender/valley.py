"""Tiger Valley and the cable-stayed bridge, real metres. Road along x, deck at z = 0, valley along y. From photos: twin decks, four A-shaped towers 182 m tall, spans 40+132+305+132+40 m, 240 stays, twin portals in a layered basalt cliff."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../../../kit')
from real import *
YC, DW, XP, PX, ZB, ZT = 27.0, 27.0, 344.0, 152.5, -102.0, 80.0     # deck centre lines, deck width, portal, tower x, foot, top
VER = 4
def vh(x, y, road=True):
    x, y = np.asarray(x, float), np.asarray(y, float); near = np.exp(-(y/150)**2)
    wx = nz(x, y, 420, 4, 3); xx = x-60*np.sin(y/420)*(1-near)+nz(x, y, 110, 5, 1)*26*(1-.75*near)+wx*60*(1-near); d = np.abs(xx)
    h = np.interp(d, [0, 25, 70, 152, 230, 300, 330, 352, 430, 470, 640, 700, 900, 1500], [-131, -128, -117, -100, -62, -24, -6, 44, 78, 128, 158, 215, 240, 262])
    h = h+nz(x, y, 160, 6, 5)*16*(1-.8*near*(d < 340))+nz(x, y, 700, 4, 8)*38*np.clip(d/500, 0, 1)-.028*np.abs(y)*(d < 260)*.6
    # trap steps: gentle shelf, then a cliff
    st = 34.0; q = (h+nz(x, y, 90, 4, 9)*7)/st; f = q-np.floor(q); t = (np.floor(q)+np.where(f < .60, f*.42, .252+(f-.60)*1.87))*st; k = np.clip((h+40)/60, 0, 1)*(1-.0*near); h = h*(1-k*.85)+t*k*.85
    h = h+nz(x, y, 22, 4, 11)*2.6+nz(x, y, 7, 3, 12)*.7
    if road:
        b = np.clip((66-np.abs(y))/10, 0, 1); ax = np.abs(x); flat = np.minimum(h, -.9); under = np.minimum(h, -4-(326-ax)*.10); h = np.where(ax < 326, h*(1-b)+under*b, np.where(ax < 348, h*(1-b)+flat*b, np.where(ax < 362, h*(1-b)+(15.2+(ax-348)*.12+nz(x, y, 9, 3, 4)*.5)*b, h)))
    return h
def valley(fine=3.0, R=640, trees=1.0, seed=2, season='#93a45c', near=None):
    m = terrain_mat(season=season); a = np.arange(-R, R+fine, fine); X, Y = np.meshgrid(a, a); Z, = cached(('vhA', fine, R, VER), lambda: [vh(X, Y).astype(np.float32)]); cx, cy = (X[:-1,:-1]+X[1:,1:])/2, (Y[:-1,:-1]+Y[1:,1:])/2; hole = (np.abs(cx) > 342)&(np.abs(cx) < 356)&(np.abs(np.abs(cy)-YC) < 12.8)
    gridm('ter', X, Y, Z, m, ~hole); q = 14.0; a = np.arange(-2600, 2601, q); X2, Y2 = np.meshgrid(a, a); Z2, = cached(('vhB', q, VER), lambda: [vh(X2, Y2, False).astype(np.float32)]); cx, cy = (X2[:-1,:-1]+X2[1:,1:])/2, (Y2[:-1,:-1]+Y2[1:,1:])/2; gridm('ter2', X2, Y2, Z2-2.0, m, ~((np.abs(cx) < R-q)&(np.abs(cy) < R-q)))
    def pts():
        r = np.random.default_rng(seed); n = 330000; x, y = r.uniform(-R*2, R*2, n), r.uniform(-R*2, R*2, n); h = vh(x, y); e = 3.0; sl = np.hypot(vh(x+e, y)-vh(x-e, y), vh(x, y+e)-vh(x, y-e))/(2*e); dens = nz(x, y, 130, 4, 21)+.62; ok = (sl < 1.05)&(r.uniform(-.12, .42, n) < dens)&~((np.abs(y) < 48)&(np.abs(x) < 352)&(np.abs(x) > 215))&~((np.abs(y) < 40)&(np.abs(x) < 215)&(r.uniform(0, 1, n) < .8))&~((np.hypot(np.abs(x)-PX, y) < 62))
        P = np.stack([x, y, h-.4], 1)[ok]; return P.astype(np.float32), (r.uniform(.50, 1.0, ok.sum())*np.where(r.uniform(0, 1, ok.sum()) < .07, 1.35, 1)).astype(np.float32)
    P, S = cached(('pts', seed, R, VER), pts); forest(P, S, 'for', leaves=700); return P
def arch(w=11.6, wall=3.2, H=9.6, n=28):
    """horseshoe outline (y, z), left foot to right foot"""
    a = np.linspace(PI, 0, n); return [(-w, 0)]+[(w*math.cos(t), wall+(H-wall)*math.sin(t)) for t in a]+[(w, 0)]
def tube_yz(name, pts, x0, x1, m, parent=None, flip=False, uv=False, nx=1):
    V, Fc = [], []; n = len(pts); xs = np.linspace(x0, x1, nx+1)
    for x in xs: V += [(x, y, z) for y, z in pts]
    for i in range(nx): Fc += [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for j in range(n-1)]
    return mesh(name, V, Fc, m, parent, True, angle=50)
def portal(s, y, parent=None):
    """white concrete portal frame on the cliff at side s"""
    e = empty('port', (s*XP, y, 0), parent, (0,0,0 if s > 0 else PI)); A = arch(); m = concrete('#dedbd2', 7, 1.35, 3.0); n = len(A)
    out = [(-15.2,-1.5)]+[(-15.2,z) for z in np.linspace(0, 13, 6)]+[(x, 16.4) for x in np.linspace(-13, 13, 18)]+[(15.2,z) for z in np.linspace(13, 0, 6)]+[(15.2,-1.5)]; out = [out[int(round(i*(len(out)-1)/(n-1)))] for i in range(n)]; V = []; Fc = []
    for x in (0, 12): V += [(x, a, b) for a, b in A]+[(x, a, b) for a, b in out]
    for i in range(n-1): Fc += [(i, i+1, n+i+1, n+i), (2*n+i, 3*n+i, 3*n+i+1, 2*n+i+1), (i, 2*n+i, 2*n+i+1, i+1), (n+i, n+i+1, 3*n+i+1, 3*n+i)]
    mesh('pf', V, Fc, m, e, True, .12, 2, angle=40); tube_yz('pt', A, 0, 260, concrete('#a9a498', 6, 1.0), e, nx=20); [tube_yz('lt', [(-.5+q, 8.6),(.5+q, 8.6)], 6+i*12, 10+i*12, glow('#fff0cf', 7), e) for i in range(20) for q in (-5.5, 5.5)]; box('fl', (300,24,.4), (148,0,-.22), asphaltm(5, .8), e, 0)
    return e
def kerb(x0, x1, y, h=1.05, L=2.0, parent=None):
    """black and white crash barrier"""
    pr = [(-.30,0),(-.30,.10),(-.14,.42),(-.09,h),(.09,h),(.14,.42),(.30,.10),(.30,0)]; n = int(round((x1-x0)/L)); pw, pb = simple('#dfddd6', .6, name='kw', bump=.1), simple('#1a1b1d', .55, name='kb'); V, Fc = [[], []], [[], []]
    for i in range(n):
        k = i % 2; b = len(V[k]); a, c = x0+i*L, x0+(i+1)*L; V[k] += [(a, y+u, v) for u, v in pr]+[(c, y+u, v) for u, v in pr]; Fc[k] += [(b+j, b+j+1, b+9+j, b+8+j) for j in range(7)]+[tuple(range(b, b+8)), tuple(range(b+15, b+7, -1))]
    [mesh('kb%d' % k, V[k], Fc[k], (pw, pb)[k], parent, False) for k in (0, 1)]
def deck(x0, x1, yc, parent=None, marks=True, kerbs=True, name='dk'):
    """one carriageway: concrete box girder, asphalt, markings, barriers, edge beams"""
    e = empty(name, (0,0,0), parent); c = concrete('#c4c4bf', 6, 1.2); w = DW/2; x0, x1 = float(x0), float(x1)
    prism('gd', [(-w,-.55),(-w,-.12),(w,-.12),(w,-.55),(w-3.2,-1.0),(5.6,-3.4),(-5.6,-3.4),(-w+3.2,-1.0)], -x1, -x0, c, e, .05, (0,yc,0), (0,0,PI/2)); box('as', (x1-x0,DW-2.2,.12), ((x0+x1)/2,yc,-.06), asphaltm(5, .72), e, 0)
    if marks:
        ln = line(); V, Fc = [], []
        def q(a, b, y, wd=.16): k = len(V); V.extend([(a,y-wd/2,.012),(b,y-wd/2,.012),(b,y+wd/2,.012),(a,y+wd/2,.012)]); Fc.append((k,k+1,k+2,k+3))
        for s in (-1, 1): q(x0, x1, yc+s*(w-2.1), .2)
        for u in (-5.6, -1.9, 1.9, 5.6): [q(a, min(a+3.5, x1), yc+u) for a in np.arange(x0, x1-1, 10)]
        mesh('ln', V, Fc, ln, e, False)
    if kerbs: [kerb(x0, x1, yc+s*(w-1.35), parent=e) for s in (-1, 1)]
    return e
PAINT = lambda: concrete('#a9bac6', 9, 1.18, 4.0, .62)
def leg_pt(z, s):
    """centre line of a leg: slightly in below the deck, leaning together above it"""
    return s*float(np.interp(z, [ZB, -6, 0, ZT], [13.6, 17.4, 17.2, 5.6]))
def pylon(x, yc, parent=None, z1=ZT, z0=ZB, head=True):
    e = empty('pyl', (x,yc,0), parent); m = PAINT(); gm = concrete('#7f909c', 9, 1.0, 4.0, .7); zs = [z for z in [z0]+[ZB+4*i for i in range(1, 46)]+[-6, 0] if z0 <= z < z1]+[z1]; zs = sorted(set(zs))
    for s in (-1, 1):
        V, Fc = [], []
        for z in zs:
            a = float(np.interp(z, [ZB, 0, ZT], [4.6, 3.7, 2.7])); b = float(np.interp(z, [ZB, 0, ZT], [2.7, 2.2, 1.5])); c = .5; y = leg_pt(z, s); g = .35; V += [(px, y+py, z) for px, py in ((-a+c,-b),(-a*.35,-b),(-a*.3,-b+g),(a*.3,-b+g),(a*.35,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(a*.35,b),(a*.3,b-g),(-a*.3,b-g),(-a*.35,b),(-a+c,b),(-a,b-c),(-a,-b+c))]
        n = 16
        for i in range(len(zs)-1): Fc += [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for j in range(n)]
        Fc += [tuple(range(n-1, -1, -1)), tuple(range((len(zs)-1)*n, len(zs)*n))]; mesh('leg', V, Fc, m, e, True, angle=28)
        if z0 == ZB: box('ft', (17,12,5), (0,leg_pt(ZB, s),ZB-1.2), concrete('#b9b4a8', 7, 1.1), e, .2)
    if z1 > -4: box('xb', (6.2,31,4.0), (0,0,-6.2), m, e, .2)
    if head and z1 >= ZT-1:
        a, b = abs(leg_pt(52, 1)), abs(leg_pt(70, 1)); prism('hd', [(-a,52),(a,52),(b,70),(-b,70)], -1.5, 1.5, gm, e, .15, rot=(0,0,PI/2)); [prism('hr', [(-w_,z),(w_,z),(w_-.05,z+.35),(-w_+.05,z+.35)], -1.62, 1.62, m, e, .04, rot=(0,0,PI/2)) for z in np.arange(54, 70, 2.6) for w_ in (abs(leg_pt(z, 1))-1.0,)]
    return e
def stay_pts(x, yc, i, sx, s):
    """tower anchor, deck anchor of stay i (0..14)"""
    zt = 36+i*2.75; return Vector((x+sx*1.2, yc+leg_pt(zt, s), zt)), Vector((x+sx*(13+i*(9.7 if sx*np.sign(-x) > 0 else 8.3)), yc+s*(DW/2-.35), -.1))
def stays(x, yc, parent=None, r=.135, dirs=(-1, 1), only=None):
    """240 white stays in all, merged"""
    V, Fc = [], []; k = 6
    for sx in dirs:
        for s in (-1, 1):
            for i in range(15):
                if only is not None and i not in only: continue
                a, b = stay_pts(x, yc, i, sx, s); d = (b-a).normalized(); u = d.cross(Vector((0,0,1))).normalized(); v = d.cross(u); bs = len(V)
                for p in (a, b): V += [tuple(p+(u*math.cos(t)+v*math.sin(t))*r) for t in np.arange(k)*2*PI/k]
                Fc += [(bs+j, bs+(j+1) % k, bs+k+(j+1) % k, bs+k+j) for j in range(k)]
    return mesh('stay', V, Fc, simple('#eef0f1', .35, name='stay'), parent, True, angle=70)
def pier(x, yc, parent=None):
    h = float(vh(np.array([x]), np.array([yc]))[0]); m = concrete('#a9bac6', 8, 1.1, 4.0); [box('pr', (3.4,4.2,-h-3+4), (x,yc+s*7.2,(h-3.4-4)/2), m, parent, .25) for s in (-1, 1)]; box('pc', (4.2,21,2.4), (x,yc,-4.5), m, parent, .2)
def lamps(x0, x1, yc, parent=None):
    m = simple('#8b9299', .4, .8, name='pole'); s = 1 if yc > 0 else -1
    for x in np.arange(x0, x1, 32): cyl('lp', (x,yc+s*12.6,0), (x,yc+s*12.6,10), .10, m, parent, 8, 0); box('la', (.25,2.4,.12), (x,yc+s*11.5,10), m, parent, 0)
def hedge(x0, x1, y, seed=5):
    r = np.random.default_rng(seed); n = int((x1-x0)/.8); P = np.stack([np.linspace(x0, x1, n), np.full(n, y)+r.normal(0, .12, n), np.full(n, .1)], 1); scatter('hedge%d' % seed, [tree_proto(40+i, 2.0, 500, .16, False, leafmat('#2f5a1e','#5f8a35',1)) for i in range(3)], P, r.uniform(.5, 1.0, n), seed=seed)
def bridge(yc, st=True, pyl=True, parent=None, detail=True):
    e = parent or empty('br', (0,0,0)); deck(-XP, XP, yc, e)
    for s in (-1, 1):
        if pyl: pylon(s*PX, yc, e)
        if st: stays(s*PX, yc, e)
        for x in (284, 322, 303, 334): pier(s*x, yc, e) if x in (284, 322) else None
    if detail: lamps(-330, 330, yc, e)
    return e
def traffic(n=26, seed=3, a=0, b=5, lanes=True, v=28, x=(-330, 330), lamp=0.0, clear=None):
    """India keeps left: +x traffic on the +y deck. clear = (x0, x1) on the +y deck at time a kept free for the hero cars and the camera"""
    r = np.random.default_rng(seed); O = []; used = []
    for i in range(n):
        s = 1 if i % 2 else -1; L = (-7.4,-3.7,0,3.7)[r.integers(0, 4)]; x0 = r.uniform(*x); y = s*YC+L; xa = x0-s*v*(b-a)/2; cl, kd = r.integers(0, len(COL)), r.integers(0, 3)
        if any(q == s and yy == L and abs(xx-xa) < 14 for q, yy, xx in used) or (clear and s > 0 and clear[0] < xa < clear[1]): continue
        used.append((s, L, xa)); c = car(COL[cl], ('suv','hatch','sedan')[kd], rot=0 if s > 0 else PI, lamp=lamp); roll(c, [(a-1, (x0-s*v*(b-a+2)/2, y, 0)), (b+1, (x0+s*v*(b-a+2)/2, y, 0))]); O.append(c)
    return O

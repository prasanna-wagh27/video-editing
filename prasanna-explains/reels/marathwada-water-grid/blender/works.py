"""the other sets: water train, ground cut open, canals, pipelines, pylons, desk, money, town, treatment plant, pump hall, village"""
from wmap import *
G_ = lambda: simple('#c7cbc9', .45, .6, name='rail'); DK_ = lambda: simple('#2a2e31', .55, .5, name='dkst')
def flat(x, y): return np.asarray(x)*0.0
# ------------------------------------------------------------------ dead trees
def deadtree(seed=1, H=6.0):
    q = np.random.default_rng(seed); V, Fc = [], []
    def limb(p, d, L, r, k):
        n = 5; pts = [np.array(p, float)]; d = np.array(d, float)
        for _ in range(4): d = d+q.normal(0, .16, 3); d[2] += .05; d /= np.linalg.norm(d); pts.append(pts[-1]+d*L/4)
        b = len(V); u = np.cross(d, [0,.3,1.]); u /= np.linalg.norm(u)+1e-9; w = np.cross(d, u)
        for i, c in enumerate(pts): rr = r*(1-.55*i/4); V.extend([tuple(c+rr*(math.cos(a)*u+math.sin(a)*w)) for a in np.linspace(0, 2*PI, n+1)[:-1]])
        for i in range(4): Fc.extend([(b+i*n+j, b+i*n+(j+1) % n, b+(i+1)*n+(j+1) % n, b+(i+1)*n+j) for j in range(n)])
        if k: [limb(pts[q.integers(2, 5)], d*.55+q.normal(0, .62, 3)+[0,0,.12], L*q.uniform(.55, .8), r*.46, k-1) for _ in range(3 if k > 1 else 4)]
    limb((0,0,-.3), (0,0,1), H*.42, H*.035, 4); o = mesh('dt', V, Fc, pmat(('bark',), lambda: (lambda n: (n.p(Base_Color=n.mix(n.noise(5, 5, .7, n.coord('Object', (1,1,.25))), srgb('#4b3d31'), srgb('#a39482')), Roughness=.95), n.m)[1])(N('bark'))), None, True); return o
def deadtrees(P, seed=1, H=6.0):
    for i, (x, y, *z) in enumerate(P): o = deadtree(seed+i % 3, H); o.location = (x, y, z[0] if z else 0); o.rotation_euler = (0,0,i*1.7); o.scale = (.8+.13*(i*7 % 5),)*3
# ------------------------------------------------------------------ dry plain
def dryplain(H=None, near=(0,0), R=9, cell=.55, step=2.5, Rg=320, trees=True, hill=True, mix_=True, hole=None):
    H = H or (lambda x, y: nz(x, y, 130, 4, 3)*1.6*np.clip((np.abs(y)-14)/60, 0, 1)); m = drybed(.55, -40); land(lambda x, y: H(x, y)-(.02 if near is None else 0), m, Rg, step, 7000, 80, near or (0,0))
    if near is not None: cracked(near, R, cell, lambda x, y: H(np.array(x), np.array(y))+.03, hole=hole)
    if hill: mesas(3600, 4, 120, '#b99a70')
    if trees: bushes(H, 1500, 2400, (0,1500), 7, (.2, .5), lambda x, y: y < 420, a='#5d5a30', b='#94854e')
    return H
# ------------------------------------------------------------------ railway
def wheel(e, x, y, r=.46): cyl('wh', (x,y-.07,r), (x,y+.07,r), r, DK_(), e, 24, .02); cyl('wf', (x,y-.01,r), (x,y+.01,r), r+.03, simple('#8b8f92', .3, .9, name='tread'), e, 24, 0)
def bogie(e, x):
    d = simple('#3c3a37', .7, .4, name='bogie')
    for s in (-1, 1):
        [wheel(e, x+q, s*.84) for q in (-1.0, 1.0)]; prism('bf', [(-1.45,.40),(-1.45,.62),(-.45,.86),(.45,.86),(1.45,.62),(1.45,.40),(.6,.40),(.4,.26),(-.4,.26),(-.6,.40)], s*1.0-.07, s*1.0+.07, d, e, .02, (x,0,0)); [cyl('sp', (x+q,s*1.0,.32), (x+q,s*1.0,.72), .09, simple('#6a6258', .6, name='spr'), e, 10, 0) for q in (-.2, .2)]
def wagon_build():
    e = empty('wg', (0,0,0)); d = simple('#4a3d35', .7, .3, name='wfr', bump=.2); T = pmat(('tank',), lambda: (lambda n: (lambda w, s: (n.p(Base_Color=n.mix(n.math('MULTIPLY', n.ramp(s, .50, .72), .55), n.mix(n.math('MULTIPLY', w, .4), srgb('#d6d3c8'), srgb('#a9a090')), srgb('#6a4c36')), Roughness=.5, Metallic=.15), n.bump(w, .12, .02), n.m)[-1])(n.noise(1.3, 6, .7, n.coord('Object')), n.noise(1.2, 6, .7, n.coord('Object', (2.2,2.2,.18)))))(N('tank')))
    box('fr', (12.0,.5,.32), (0,0,1.0), d, e, .03); [box('hs', (.4,2.7,.34), (x,0,1.0), d, e, .03) for x in (-5.8,-3.9,0,3.9,5.8)]; [bogie(e, x) for x in (-4.0, 4.0)]
    revolve('tk', [(.001,-5.75),(.55,-5.72),(1.05,-5.60),(1.33,-5.36),(1.42,-5.1),(1.42,5.1),(1.33,5.36),(1.05,5.60),(.55,5.72),(.001,5.75)], T, e, 40, (0,0,2.62), (0,0,-PI/2), angle=50); [revolve('bd', [(1.425,x-.05),(1.455,x-.05),(1.455,x+.05),(1.425,x+.05)], d, e, 40, (0,0,2.62), (0,0,-PI/2)) for x in (-3.9,-1.3,1.3,3.9)]
    [prism('sd', [(-1.15,1.15),(1.15,1.15),(1.25,2.0),(.9,1.5),(-.9,1.5),(-1.25,2.0)], x-.18, x+.18, d, e, .02, rot=(0,0,PI/2)) for x in (-3.9, 3.9)]
    cyl('dm', (0,0,3.9), (0,0,4.35), .42, T, e, 24, .05); g = G_(); box('wk', (4.4,.7,.05), (0,0,4.12), d, e, 0); [cyl('ld', (1.2,-1.5,1.1+.0), (1.2,-.35,4.1), .025, g, e, 6, 0), cyl('ld', (1.6,-1.5,1.1), (1.6,-.35,4.1), .025, g, e, 6, 0)]; [cyl('lr', (1.2,-1.5+u*1.15,1.1+u*3.0), (1.6,-1.5+u*1.15,1.1+u*3.0), .02, g, e, 6, 0) for u in np.linspace(.08, .95, 9)]
    [cyl('bf', (s*6.0,y,1.05), (s*6.45,y,1.05), .20, DK_(), e, 16, .02) for s in (-1, 1) for y in (-.9, .9)]; return e
def loco_build():
    e = empty('lc', (0,0,0)); R_ = simple('#8f2a1e', .35, .1, coat=.3, name='lred', bump=.06); K = simple('#d9c79c', .4, coat=.2, name='lcream'); d = DK_(); gl = simple('#10161b', .08, .2, name='lgl', coat=.6)
    box('fr', (17.5,2.7,.5), (0,0,1.1), d, e, .05); [bogie(e, x) for x in (-5.4,-3.2, 3.2, 5.4)]; prism('bd', [(-8.6,1.35),(8.6,1.35),(8.75,2.4),(8.2,3.9),(7.6,4.05),(-7.6,4.05),(-8.2,3.9),(-8.75,2.4)], -1.45, 1.45, R_, e, .10); box('st', (17.0,2.94,.42), (0,0,2.05), K, e, .02)
    [box('lv', (1.5,2.95,.8), (x,0,3.0), d, e, .02) for x in np.arange(-4.6, 4.7, 1.85)]; [box('ws', (.08,1.05,.72), (s*8.42,y,3.22), gl, e, .01, (0,s*-.33,0)) for s in (-1,1) for y in (-.62,.62)]; [cyl('hl', (s*8.55,0,3.95-.25), (s*8.35,0,3.95-.25), .16, simple('#fff3d0', .1, emit='#fff0c8', es=3, name='hlm'), e, 16, .01) for s in (-1, 1)]; [box('cw', (.10,2.6,.7), (s*8.95,0,.75), K, e, .02) for s in (-1, 1)]; [cyl('bf', (s*8.7,y,1.15), (s*9.2,y,1.15), .22, d, e, 16, .02) for s in (-1, 1) for y in (-.9, .9)]; box('rf', (13,1.6,.35), (0,0,4.2), d, e, .05); return e
def track(x0, x1, y=0, z=1.1):
    """bank, ballast, concrete sleepers, rails"""
    prism('bk', [(-6.5,-1.2),(-3.1,z-.45),(3.1,z-.45),(6.5,-1.2)], x0, x1, pbrm('red_laterite_soil_stones', 4, '#c4b096', .9, .8, .1, .32, 1.3), None, 0, (0,y,0), (0,0,-PI/2)); prism('bl', [(-2.7,z-.5),(-1.75,z-.08),(1.75,z-.08),(2.7,z-.5)], x0, x1, pbrm('gravel_floor', 1.6, '#b9b2a8', .9, 1.0, .08, .4, 1.0), None, 0, (0,y,0), (0,0,-PI/2))
    S = np.arange(x0, x1, .62); merged('sl', *CUBE, TRS(np.stack([S, S*0+y, S*0+z-.16], 1), np.tile([.25,2.6,.16], (len(S), 1)), S*0), simple('#a9a49a', .85, name='slp', bump=.3)); [prism('rl', [(-.07,0),(.07,0),(.07,.015),(.012,.03),(.012,.12),(.036,.13),(.036,.16),(-.036,.16),(-.036,.13),(-.012,.12),(-.012,.03),(-.07,.015)], x0, x1, simple('#7a6f66', .35, .9, name='rlst'), None, 0, (0,y+s*.875,z), (0,0,-PI/2)) for s in (-1, 1)]
def train(a, b, x0, v, n=14, y=0, z=1.26, loco=True):
    """nose +x; x0 = loco position at a"""
    r = empty('train', (x0,y,z)); r['v'] = v; clone(('loco',), loco_build, (0,0,0), 0, r) if loco else None; [clone(('wagon',), wagon_build, (-15.4-i*12.9,0,0), 0, r) for i in range(n)]; keys(r, 'location', [(a-1, (x0-v,y,z)), (b+1, (x0+v*(b-a+1),y,z))], True); return r
# ------------------------------------------------------------------ ground cut open
def soilface(rock=-9.0, black=1.8):
    """black cotton soil, murum, weathered then solid basalt, seen in the side of the cut; depth from the vertex colour-free object z"""
    def f():
        n = N('sface'); o = n.coord('Object'); s = n.add('SeparateXYZ'); n.l.new(o, s.inputs[0]); w = n.noise(.09, 5, .6, n.coord('Object', (1,1,.4))); w2 = n.noise(.9, 5, .65, o); z = n.math('ADD', s.outputs[2], n.math('ADD', n.math('MULTIPLY', n.math('SUBTRACT', w, .5), 4.5), n.math('MULTIPLY', n.math('SUBTRACT', w2, .5), .9)))
        a, _, ha = scan(n, 'excavated_soil_wall', 4.5, '#8b7460', .9, None, .7, .95); m, _, hm = scan(n, 'red_laterite_soil_stones', 5.5, '#c9a67c', .85, None, .42, 1.3); r, _, hr = scan(n, 'rock_face_03', 21, '#8f8a84', 1, None, .25, .80); r2, _, hr2 = scan(n, 'cliff_side', 47, '#8f8a84', 1, None, .18, .75, False); r = n.mix(n.ramp(n.noise(.06, 5, .65, n.coord('Object', (.6,.6,1.7))), .36, .60), r, r2); r = n.mix(n.math('MULTIPLY', n.ramp(n.noise(.35, 6, .7, o), .45, .7), .4), r, srgb('#2a2725')); hr = n.math('ADD', n.math('MULTIPLY', hr, .5), hr2)
        k1 = n.ramp(n.math('DIVIDE', n.math('ADD', z, black+.5), 1.0), 0, 1); k2 = n.ramp(n.math('DIVIDE', n.math('SUBTRACT', z, rock), 1.4), 0, 1); c = n.mix(k1, m, a); c = n.mix(k2, r, c); n.p(Base_Color=c, Roughness=.92, Specular_IOR_Level=.25); n.bump(n.math('ADD', n.mix(k2, hr, n.mix(k1, hm, ha)), n.math('MULTIPLY', w2, .4)), .9, .28); return n.m
    return pmat(('sface', rock, black), f)
def cutface(prof, X=(-200,200), zb=-60, holes=(), y=0, rock=-9.0, black=1.8, step=1.0):
    """prof(x) = ground level; holes = [(x, z, r)]"""
    x = np.arange(X[0], X[1]+step/2, step); z = np.asarray(prof(x)); H_ = [[(hx+r*math.cos(q), hz+r*math.sin(q)) for q in np.linspace(0, 2*PI, 41)[:-1]] for hx, hz, r in holes]; return facepoly('cf', [(X[0],zb),(X[1],zb)]+list(zip(x, z))[::-1], H_, soilface(rock, black), y)
def cutland(prof, m=None, X=200, Y=900, step=2.0, extra=None, y=0):
    """ground surface behind the cut, same profile at the face"""
    a = np.arange(-X, X+.1, step); b = np.concatenate([np.arange(0, 120, step), np.geomspace(120, Y, 50)]); A, B = np.meshgrid(a, b); Z = np.broadcast_to(prof(a), A.shape)+(extra(A, B) if extra else nz(A, B, 60, 4, 3)*1.2*np.clip(B/30, 0, 1)); gridm('ct', A, B+y, Z.astype(np.float32), m or farm(.45, .5)); return lambda x, yy: np.interp(x, a, prof(a))+(extra(x, yy) if extra else nz(x, yy, 60, 4, 3)*1.2*np.clip(yy/30, 0, 1))
def tworeservoirs(t, L1, L2, D=14.0, pz=-29.0, R=2.6, three=False, walls_=True, flowt=None, v=9.0):
    """left basin full, right basin low, a closed pipe between them. L1, L2 = [(t, level)] keys (ground = 0)"""
    B = [(-46, 27, L1), (46, 27, L2)] if not three else [(-62, 19, L1), (0, 19, L2), (62, 19, L1)]
    def prof(x): x = np.asarray(x, float); z = nz(x, x*0, 22, 4, 5)*.5; return z-sum(D*(1-ss(np.abs(x-c), w-13, w)) for c, w, _ in B)
    back = lambda x, y: np.clip((y-90)/70, 0, 1)**1.5*(-(prof(x)-nz(np.asarray(x, float), np.asarray(x, float)*0, 22, 4, 5)*.5))+nz(x, y, 50, 4, 3)*1.5*np.clip(y/30, 0, 1)
    cutface(prof, (-150,150), -280, [], 0, -17, 1.6, .7); bed = farm(.55, .4); H = cutland(prof, bed, 150, 1400, 1.4, back)
    for c, w, ks in B:
        m = pmat(('wcut',), lambda: (lambda n: (lambda s, q: (n.l.new(n.coord('Object'), s.inputs[0]), n.p(Base_Color=n.mix(n.ramp(n.math('ADD', n.math('DIVIDE', s.outputs[2], -14.0), n.math('MULTIPLY', q, .25)), .05, 1.0), srgb('#4aa9c9'), srgb('#0f4a68')), Roughness=.10, Coat_Weight=.6, Emission_Color=n.mix(n.ramp(n.math('DIVIDE', s.outputs[2], -14.0), 0, 1), srgb('#3fa5cf'), srgb('#0c4a70')), Emission_Strength=.22), n.m)[-1])(n.add('SeparateXYZ'), n.noise(.2, 4, .6, n.coord('Object', (1,1,3)))))(N('wcut')))
        e = empty('wl', (0,0,0)); mesh('wf', [(c-w,.25,-D*1.2),(c+w,.25,-D*1.2),(c+w,.25,0),(c-w,.25,0)], [(0,1,2,3)], quiet(m), e, False); q = lake(t, (c-w-6,c+w+6,.25,170), 0, .22, '#1d5a6c', '#3d6f70', .3); q.parent = e; keys(e, 'location', [(k, (0,0,z)) for k, z in ks])
    if walls_:
        cc = concrete('#b9b2a2', 5, 1.2, 2.0)
        for c, w, s in ([(B[0][0]+B[0][1]-6, 0, 1), (B[1][0]-B[1][1]+6, 0, -1)] if not three else [(-62+13.5, 0, 1), (62-13.5, 0, -1)]): prism('dw', [(-2.2,-D-4),(-1.6,2.6),(1.6,2.6),(1.6,-3),(6.5,-D-4)], -.6, 90, cc, None, .1, (c,0,0), (0,0,0) if s > 0 else (0,0,0)); box('dr', (3.6,90,.35), (c,45,2.7), cc, None, .05)
    x0, x1 = (B[0][0], B[-1][0]); cutpipe(x0-R*1.05, x1+R*1.05, R, t, -.15, pz, v, 1.0, None, step=9.0)
    for c, w, _ in B: e = empty('rs', (c,-.15,pz), None, (0,-PI/2,0)); cutpipe(R*.4, -pz-D+1.0, R, t, 0, 0, v, 1.0, e, step=30); box('in', (R*3.4,3,1.0), (c,.4,-D+.1), concrete('#a7a090', 5, 1.0), None, .1)
    return prof, H, B
# ------------------------------------------------------------------ open canal
def cx(y): return 26*np.sin(np.asarray(y, float)/210)+9*np.sin(np.asarray(y, float)/71)
def canal(t, wl=-1.5, green=.35, near=None, dry=False):
    """trapezoid channel, 15 m wide at the top, stone and concrete lining, inspection road on the left bank"""
    def H(x, y):
        d = np.abs(np.asarray(x)-cx(y)); g = nz(x, y, 150, 4, 3)*2.4*np.clip((d-26)/60, 0, 1)-1.4*ss(d, 15, 24); return np.where(d < 15, np.interp(d, [0, 3.6, 7.6, 8.4, 12.5, 15], [-3.6,-3.6,.35,.6,.6,0]), g)
    land(H, farm(green, .8), 260, 1.6, 7000, 80, (0,190)); Y = np.arange(-60, 900, 2.5)
    def rib(o0, o1, z0, z1, m, nm, dz=.05): X = cx(Y); V = [(X[i]+o, Y[i], z+dz) for i in range(len(Y)) for o, z in ((o0, z0), (o1, z1))]; return mesh(nm, V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(Y)-1)], m, None, True)
    lin_ = pmat(('lin',), lambda: (lambda n: (lambda c, s: (n.l.new(n.coord('Object'), s.inputs[0]), (lambda j, w: (n.p(Base_Color=n.mix(n.math('MULTIPLY', j, .7), n.mix(n.math('MULTIPLY', n.ramp(w, .48, .64), .6), n.mix(n.ramp(s.outputs[2], -1.7, -1.1), srgb('#5a5a3e'), c[0]), srgb('#7a6a50')), srgb('#3c3a30')), Roughness=.85), n.bump(c[2], .5, .05)))(n.math('LESS_THAN', n.math('FRACT', n.math('DIVIDE', s.outputs[1], 3.0)), .03), n.noise(.5, 6, .7, n.coord('Object', (1,.5,1)))), n.m)[-1])(scan(n, 'concrete_wall_006', 4, '#d5cdbb', 1, None, .4, 1.35), n.add('SeparateXYZ')))(N('lining2')))
    [rib(s*3.6, s*8.4, -3.6, .62, lin_, 'ln') for s in (-1, 1)]; rib(-3.7, 3.7, -3.6, -3.6, lin_, 'lf'); rib(-13.0, -9.4, .62, .62, pbrm('red_laterite_soil_stones', 4, '#cbb79c', .9, .5, .05, .35, 1.35), 'ir', .06); lake(t, (-60,60,-60,1200), wl, .20, '#2c6468', '#5f7a5e', .5); return H
# ------------------------------------------------------------------ pipeline above ground
def pipeline(fn, y0=0, y1=1200, R=1.3, t=None, dt=0.0, H=flat, sad=True, c='#1e5a86', L=6.0, dur=.35, near=260):
    """fn(y) = centre x; t = when pipe k lands (list of seconds or start)"""
    cc = concrete('#b9b3a6', 4, 1.2); O = []; ys = np.arange(y0, y1, L)
    for k, y in enumerate(ys):
        x, x2 = float(fn(y)), float(fn(y+L)); yaw = math.atan2(L, x2-x); z = float(H(np.array(x), np.array(y)))+R+.55; o = pipe((x,y,z), yaw, L*1.004, R, c); O.append(o)
        if sad and y-y0 < near*3: box('sd', (R*2.5,.9,R*.9+.9), (x+ (x2-x)*.4,y+L*.4,z-R-.45+R*.45-.2), cc, None, .05, (0,0,yaw-PI/2))
        if t is not None: tk = t+dt*k; vis(o, [(t-30, False), (tk, True)]); keys(o, 'location', [(tk, (x,y,z+3+y*.004)), (tk+dur, (x,y,z))])
    return O
# ------------------------------------------------------------------ trench
def trench(t, y1=900, W=3.4, D=3.2, R=.8, dig=True, green=.25):
    H = lambda x, y: np.where(np.abs(x) < W/2+.01, -D, 0)+np.exp(-((np.asarray(x)-6.2)/2.0)**2)*2.1*(1+.25*nz(x, y, 6, 4, 2))+nz(x, y, 90, 4, 5)*1.2*np.clip((np.abs(x)-14)/50, 0, 1)
    a = np.unique(np.concatenate([np.arange(-140, -10, 2.0), np.arange(-10, -W/2, .6), [-W/2-.25, -W/2, W/2, W/2+.25], np.arange(W/2+.6, 12, .5), np.arange(12, 141, 2.0)])); b = np.arange(-20, 420, 1.5); X, Y = np.meshgrid(a, b); gridm('tr', X, Y, H(X, Y).astype(np.float32), pmat(('trm',), lambda: (lambda n: (lambda f, s, g, x: (n.l.new(n.add('NewGeometry').outputs['Position'], x.inputs[0]), n.p(Base_Color=n.mix(n.ramp(n.math('ADD', n.math('DIVIDE', n.math('ABSOLUTE', x.outputs[0]), 24.0), n.math('MULTIPLY', n.math('SUBTRACT', n.noise(.12, 5, .65, n.coord('Object')), .5), .5)), .42, .56), n.mix(n.ramp(n.noise(.35, 5, .6, n.coord('Object')), .4, .6), f[0], s[0]), g[0]), Roughness=.95), n.bump(n.math('ADD', f[2], s[2]), .9, .12), n.m)[-1])(scan(n, 'excavated_soil_wall', 4, '#a89478', .9, None, .5, 1.25), scan(n, 'red_laterite_soil_stones', 3.6, '#c9ad8c', .9, None, .38, 1.25), scan(n, 'sparse_grass', 12, '#cdb988', .95, None, .6, 1.35), n.add('SeparateXYZ')))(N('trm'))))
    b2 = np.arange(-6000, 6001, 80.0); X, Y = np.meshgrid(b2, np.arange(-60, 9000, 80.0)); gridm('trf', X, Y, nz(X, Y, 900, 4, 6)*7*np.clip((np.hypot(X, Y)-300)/900, 0, 1)-.25, farm(green), ~((np.abs(X[:-1,:-1]+40) < 135)&(Y[:-1,:-1] < 330))); ys = np.arange(-18, y1, 6)
    for y in ys[ys < 414]: pipe((0,y,-D+R+.15), PI/2, 6.03, R)
    for i, y in enumerate(np.arange(-12, 340, 6.6)): pipe((-4.6+.12*math.sin(i*2.3),y,R+.02), PI/2+.012*math.sin(i*5.1), 6.0, R); [box('ch', (.25,.3,.25), (-4.6+s*R*.8,y+2,.12), simple('#8a6a44', .85, name='chk'), None, .01) for s in (-1, 1)] if y < 60 else None
    return H
# ------------------------------------------------------------------ power line
def tower_build(H=42):
    e = empty('tw', (0,0,0)); m = simple('#aab2b5', .4, .75, name='galv', bump=.05); w = lambda z: np.interp(z, [0, 26, H], [3.6, 1.1, .5]); Z = [0,6.5,12.5,18,22.5,26,29.5,33,36.5,H-1.5]; bar = lambda a, b, r=.07: cyl('br', a, b, r, m, e, 4, 0)
    for z0, z1 in zip(Z[:-1], Z[1:]):
        a, b = w(z0), w(z1); C0 = [(sx*a, sy*a, z0) for sx, sy in ((-1,-1),(1,-1),(1,1),(-1,1))]; C1 = [(sx*b, sy*b, z1) for sx, sy in ((-1,-1),(1,-1),(1,1),(-1,1))]
        for i in range(4): j = (i+1) % 4; bar(C0[i], C1[i], .13); bar(C0[i], C1[j]); bar(C0[j], C1[i]); bar(C1[i], C1[j], .06)
    ins = simple('#5a3428', .25, name='insu', coat=.5); P_ = []
    for z, L in ((27.5, 8.2), (32.5, 7.0), (37.5, 6.0)):
        for s in (-1, 1):
            for y in (-1, 1): bar((0,y*w(z),z), (s*L,0,z+.5), .09); bar((0,y*w(z+2.6),z+2.4), (s*L,0,z+.5), .07)
            for q in (.3, .6): bar((s*L*q,-w(z)*(1-q),z+.5*q), (s*L*q,w(z)*(1-q),z+.5*q), .05); bar((s*L*q,0,z+.5*q), (s*L*q,0,z+2.4-1.9*q), .05)
            cyl('in', (s*L,0,z+.4), (s*L,0,z-2.4), .16, ins, e, 8, 0); P_.append((s*L, z-2.4))
    return e
TWP = [(s*L, z-2.4) for z, L in ((27.5, 8.2), (32.5, 7.0), (37.5, 6.0)) for s in (-1, 1)]
def powerline(P, yaw, t, sag=9, bead=True, H=None, r=.055, col='#ffd34d', nb=3, v=90, first=0):
    """towers at P (x, y, z), arms perpendicular to yaw; glowing beads of current on the wires"""
    ca, sa = math.cos(yaw+PI/2), math.sin(yaw+PI/2); wm = simple('#3a3f43', .45, .6, name='wire'); [clone(('tower',), tower_build, p, yaw+PI/2) for p in P]; bm = glow(col, 3.2); V, Fc = ico(2)
    for k, (dx, z) in enumerate(TWP):
        Q = [np.array([p[0]+ca*dx, p[1]+sa*dx, p[2]+z]) for p in P]; A = []
        for a, b in zip(Q[:-1], Q[1:]): u = np.linspace(0, 1, 15); c = a+u[:, None]*(b-a); c[:, 2] -= 4*sag*u*(1-u); A.append(c)
        A = np.concatenate(A); tube('w', A.tolist(), r, wm, None, 0, False)
        if bead:
            d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]
            for i in range(nb):
                o = mesh('bead', (V*np.array([.34,.34,.34])).tolist(), Fc, bm); o.visible_shadow = False
                for f in range(0, int((t[1]-t[0])*30)+4, 2): q = (v*f/30+(i+k*.37)*d[-1]/nb) % d[-1]; o.location = [np.interp(q, d, A[:, j]) for j in range(3)]; o.scale = (1+q/230,)*3; o.keyframe_insert('location', frame=1+f); o.keyframe_insert('scale', frame=1+f)
                linear(o)
def bigcity(c, n=240, R=420, seed=3, lit=False):
    q = np.random.default_rng(seed); g = 44; x, y = np.round(q.normal(0, R*.45, n*3)/g)*g, np.round(q.normal(0, R*.45, n*3)/g)*g; _, u = np.unique(np.stack([x, y], 1), axis=0, return_index=True); x, y = x[u][:n]+c[0], y[u][:n]+c[1]; d = np.hypot(x-c[0], y-c[1])/R; ix = np.where(d < .35, q.choice([2,3,4,5,8,9], len(x)), q.choice([0,1,6,7,10,11], len(x))); scatter('city', city_protos(), np.stack([x, y, x*0-.5+(c[2] if len(c) > 2 else 0)], 1), q.uniform(.7, 1.0, len(x)), R=q.integers(0, 4, len(x))*PI/2, idx=ix)
# ------------------------------------------------------------------ houses, water tank
WALLC = ('#d8cbb0','#c9b59a','#b9c4c2','#d6b9a0','#c6bda9','#dcd2bf','#b7a990')
def house_protos(lit=False):
    O = []; q = np.random.default_rng(6)
    for i in range(10):
        w, d, k = q.uniform(8, 13), q.uniform(7, 11), (1,2,1,3,2,1,2,1,3,2)[i]; h = 3.2*k; e = empty('hp', (0,0,-950)); m = concrete(WALLC[i % 7], 4, 1.45, 0, .9); sl = concrete('#b7ae9d', 4, 1.15); dk = simple('#1d252b' if not lit else '#ffcf87', .3, name='hw', emit=None if not lit else '#ffc477', es=1.6)
        box('b', (w,d,h), (0,0,h/2), m, e, 0); [box('s', (w+.7,d+.7,.18), (0,0,3.2*(j+1)), sl, e, 0) for j in range(k)]; [box('p', (w+.3 if a else .15, .15 if a else d+.3, .9), ((0 if a else s*(w/2+.1)), (s*(d/2+.1) if a else 0), h+.5), m, e, 0) for a in (0, 1) for s in (-1, 1)]; box('st', (2.8,3.0,2.4), (w*.25,d*.2,h+1.2), m, e, 0); cyl('tk', (-w*.28,d*.22,h+.2), (-w*.28,d*.22,h+1.7), .62, simple('#17191b', .5, name='tank'), e, 12, 0)
        for j in range(k):
            for s in (-1, 1): [box('w', (1.3,.08,1.2), (x,s*(d/2+.02),3.2*j+1.8), dk, e, 0) for x in np.arange(-w/2+1.6, w/2-1, 2.9)]; [box('w', (.08,1.3,1.2), (s*(w/2+.02),y,3.2*j+1.8), dk, e, 0) for y in np.arange(-d/2+1.6, d/2-1, 2.9)]
        bake(e); o = [c for c in e.children][0]; o.parent = None; o.location = (0,0,-950); O.append(o)
    return O
def housefield(P, seed=2, s=(.85, 1.1), lit=False, name='hs', rot=None, low=False): q = np.random.default_rng(seed); P = np.array(P, float); return scatter(name, house_protos(lit), P, q.uniform(*s, len(P)), R=(q.integers(0, 4, len(P))*PI/2+q.normal(0, .05, len(P))) if rot is None else rot, idx=q.integers(0, 10, len(P)) if not low else q.choice([0,2,5,7,0,1], len(P)))
def esr_build(h=17):
    """elevated water tank on columns"""
    e = empty('es', (0,0,0)); c = concrete('#d3cbb8', 5, 1.3); b = simple('#2f6fa3', .5, name='esb', bump=.05); [cyl('c', (4.3*math.cos(a),4.3*math.sin(a),-1), (4.3*math.cos(a),4.3*math.sin(a),h), .32, c, e, 10, 0) for a in np.linspace(0, 2*PI, 9)[:-1]]
    for z in (h*.33, h*.66): A = [(4.3*math.cos(a), 4.3*math.sin(a), z) for a in np.linspace(0, 2*PI, 9)]; [cyl('r', p, q_, .20, c, e, 6, 0) for p, q_ in zip(A[:-1], A[1:])]
    revolve('t', [(.01,h-.6),(3.2,h-.4),(5.4,h+1.2),(5.9,h+2.4),(5.9,h+6.6),(6.15,h+6.65),(6.15,h+6.9),(5.7,h+6.95),(3,h+8.1),(.01,h+8.5)], c, e, 40, axis='Z', angle=25); revolve('bn', [(5.92,h+3.6),(5.95,h+3.6),(5.95,h+5.0),(5.92,h+5.0)], b, e, 40, axis='Z'); cyl('p', (0,0,0), (0,0,h), .35, pipeskin(), e, 14, 0); return e
# ------------------------------------------------------------------ treatment plant
def wtp(t):
    c = concrete('#c6c0b2', 5, 1.35, 0); g = G_(); lawn = pbrm('leafy_grass', 6, '#8fb583', .9, .6, .1, .9, .9); rd = pbrm('asphalt_04', 5, '#b4b5b6', 1, .3, .02, .3, 1.0); box('pad', (190,250,.4), (0,60,-.1), lawn, None, 0); [box('rd', (7,250,.1), (x,60,.16), rd, None, 0) for x in (-38, 38)]; [box('rd', (190,7,.1), (0,y,.15), rd, None, 0) for y in (-14, 62, 128)]
    wm = lambda c1: pmat(('wtw', c1), lambda: (lambda n: (n.p(Base_Color=n.mix(n.noise(.35, 4, .6, n.coord('Object')), srgb(c1), srgb('#2a7f92')), Roughness=.05, Coat_Weight=.5), n.bump(n.noise(2.2, 4, .6, n.coord('Object')), .12, .05), n.m)[-1])(N('wtw')))
    def clar():
        e = empty('cl', (0,0,0)); revolve('w', [(13.6,-1),(13.6,2.6),(14.2,2.6),(14.2,-1)], c, e, 72, axis='Z', angle=30); revolve('wr', [(11.9,1.4),(11.9,2.35),(12.1,2.35),(12.1,1.4)], c, e, 72, axis='Z'); revolve('wt', [(.01,2.05),(13.6,2.05)], wm('#3f7f78'), e, 72, axis='Z'); cyl('cn', (0,0,1), (0,0,3.2), 2.2, c, e, 32, .05); box('br', (28.6,1.3,.25), (0,0,3.2), simple('#d9b23a', .5, .3, name='brg'), e, .02); [cyl('h', (-14.2,y,4.2), (14.2,y,4.2), .04, g, e, 6, 0) for y in (-.6,.6)]; [cyl('h', (x,y,3.2), (x,y,4.2), .035, g, e, 6, 0) for y in (-.6,.6) for x in np.arange(-14, 14.1, 2)]; box('mt', (1.4,1.1,1.0), (0,0,3.9), simple('#2f6fa3', .4, name='mtb'), e, .06); return e
    L = [clone(('clar',), clar, (x,y,0), i*.7) for i, (x, y) in enumerate([(-18.5,8),(18.5,8),(-18.5,42),(18.5,42)])]; [keys(e, 'rotation_euler', [(t[0], tuple(e.rotation_euler)), (t[1], (0,0,e.rotation_euler[2]+.25))], True) for e in L]
    for i in range(8):
        for s in (-1, 1): x, y = s*8.4, 74+i*6.4; box('fb', (15.4,5.4,.1), (x,y,1.7), wm('#1f8aa8'), None, 0); [box('fw', (15.8,.4,2.4), (x,y+q*3.0,1.0), c, None, .03) for q in (-1, 1)]
    box('fc', (1.4,54,2.5), (0,96.5,1.1), c, None, .03); [box('fe', (.4,52,2.4), (s*16.2,96.5,1.0), c, None, .03) for s in (-1, 1)]
    for x, y, w, d, h in ((66,20,34,18,8), (66,96,30,40,6), (-66,100,28,46,5), (-66,22,34,22,6.5)): box('bd', (w,d,h), (x,y,h/2), concrete('#ddd6c6', 5, 1.5), None, .1); box('bs', (w+1.4,d+1.4,.4), (x,y,h), concrete('#c2baa9', 5, 1.2), None, .05); box('bb', (w+.1,d+.1,1.2), (x,y,h-1.4), simple('#2f6fa3', .5, name='bblue'), None, 0); [box('wn', (2.0,d+.12,1.4), (x+q,y,h*.45), simple('#17222b', .15, name='wgl', coat=.5), None, 0) for q in np.arange(-w/2+3, w/2-2, 4)]
    [cyl('mp', (s*3.0,-60,.9), (s*3.0,8,.9), .8, pipeskin(), None, 24, 0) for s in (-1, 1)]
# ------------------------------------------------------------------ table, reports, flags
def paperpic(key, wh, dr): return paint('wg_'+key, wh, dr)
def report(loc, rot, title, sub, col='#1f4d7a', key='a', w=.21, d=.297, h=.022, parent=None):
    """bound report with a plain cover: only our own title on it, no emblem"""
    def dr(q, Fn, im):
        W, H = im.size; q.rectangle([0,0,W,H], fill=col); q.rectangle([0,int(H*.60),W,int(H*.615)], fill='#e9c46a'); y = H*.17
        for tx, s in title: q.text((W*.5,y), tx, font=Fn(s), fill='#ffffff', anchor='mm'); y += s*1.15
        y = H*.70
        for tx, s in sub: q.text((W*.5,y), tx, font=Fn(s, 'Anek-700.ttf'), fill='#f4e3b2', anchor='mm'); y += s*1.2
    e = empty('rp', loc, parent, (0,0,rot)); box('pg', (w-.006,d-.006,h-.004), (0,0,h/2), pmat(('pages',), lambda: (lambda n: (lambda s: (n.l.new(n.coord('Object'), s.inputs[0]), n.p(Base_Color=n.mix(n.noise(900, 1, .5, n.coord('Object', (.02,.02,1))), srgb('#d8d2c2'), srgb('#f4f0e4')), Roughness=.9), n.m)[-1])(n.add('SeparateXYZ')))(N('pages'))), e, .0005); box('c0', (w,d,.0016), (0,0,.0008), simple(col, .5, name='rc'+col), e, .0004); box('c1', (w,d,.0016), (0,0,h-.0004), simple(col, .4, name='rc'+col), e, .0004); box('sp', (.003,d,h), (-w/2,0,h/2), simple(col, .5, name='rc'+col), e, .0006); o = pic(paperpic('r_'+key, (840, 1188), dr), w, d, (0,0,h+.0006), (0,0,0), e, 0, .35, False, 'rpic'); o['uvok'] = 1; return e
def flag(loc, kind, parent=None, s=1.0, ph=0):
    """small desk flag on a chrome stand"""
    def dr(q, Fn, im):
        W, H = im.size; q.rectangle([0,0,W,H], fill='#f6f5f0')
        if kind == 'in':
            q.rectangle([0,0,W,H//3], fill='#ff8a1e'); q.rectangle([0,2*H//3,W,H], fill='#12803a'); r = H*.145; c = (W/2, H/2); q.ellipse([c[0]-r,c[1]-r,c[0]+r,c[1]+r], outline='#1a2a7a', width=7); q.ellipse([c[0]-9,c[1]-9,c[0]+9,c[1]+9], fill='#1a2a7a'); [q.line([c, (c[0]+r*math.cos(a), c[1]+r*math.sin(a))], fill='#1a2a7a', width=3) for a in np.linspace(0, 2*PI, 25)[:-1]]
        else: r = H*.30; q.ellipse([W/2-r,H/2-r,W/2+r,H/2+r], fill='#bc002d')
    e = empty('fl', loc, parent); ch = simple('#cfd3d6', .12, 1.0, name='chrome2'); cyl('bs', (0,0,0), (0,0,.012*s), .045*s, ch, e, 40, .003); cyl('po', (0,0,0), (0,0,.36*s), .0035*s, ch, e, 12, 0); w, h = .21*s, .14*s; n = 24; V, U, Fc = [], [], []
    for i in range(n+1):
        for j in range(9): u, v = i/n, j/8; V.append((.004*s+w*u*.93, .016*s*math.sin(u*7.5+ph)*u**.5, .355*s-h*(1-v)-.035*s*u*u)); 
    for i in range(n):
        for j in range(8): a = i*9+j; Fc.append((a,a+9,a+10,a+1)); U += [(i/n,j/8),((i+1)/n,j/8),((i+1)/n,(j+1)/8),(i/n,(j+1)/8)]
    def fm(): nn = N('flg'); T = nn.tex(paperpic('f_'+kind, (720, 480), dr), nn.coord('UV')).outputs[0]; nn.p(Base_Color=T, Roughness=.6, Emission_Color=T, Emission_Strength=.08); return nn.m
    o = mesh('fg', V, Fc, pmat(('flg', kind), fm), e, True, uv=U); o['uvok'] = 1; me = o.data; uu = np.array([(i/n, j/8) for i in range(n+1) for j in range(9)], np.float32); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); me.uv_layers.active.data.foreach_set('uv', uu[li].ravel()); return e
def office(dust_=0.0, dark=False):
    """long wooden table by a window; blurred room behind"""
    w = pmat(('tbl', dust_), lambda: (lambda n: (lambda c: (n.p(Base_Color=n.mix(n.math('MULTIPLY', n.ramp(n.noise(16, 8, .75, n.coord('Object')), .25, .85), dust_), c[0], srgb('#a3937c')), Roughness=n.math('ADD', .22+.4*dust_, n.math('MULTIPLY', c[1], .3)), Coat_Weight=.3*(1-dust_)), n.bump(c[2], .15, .003), n.m)[-1])(scan(n, 'wood_table_worn', 1.1, '#a9713f' if not dust_ else '#8c6a48', .9, None, .9, .95, False)))(N('tbl'))); box('tb', (3.2,1.5,.05), (0,.2,-.025), w, None, .008); box('wl', (9,.1,4), (0,4.2,.6), concrete('#8f8a80' if dark else '#cfc8ba', 3, 1.2), None, 0); box('fl', (12,12,.05), (0,1,-.8), simple('#4a4038', .5, name='oflr'), None, 0)
    for x in (-1.9, .0, 1.9): box('wf', (1.35,.06,2.0), (x,4.13,1.05), simple('#3f3a35', .5, name='wfr2'), None, .01); box('wg', (1.2,.05,1.85), (x,4.10,1.05), glow('#dfeefa' if not dark else '#8fa9c2', 2.6 if not dark else .8), None, 0)
    [box('ch', (.55,.08,.8), (x,1.65,.35), simple('#23262b', .5, name='chr', bump=.1), None, .04) for x in (-1.0, 0, 1.0)]
    wd = D().worlds.new('w'); C.scene.world = wd; wd.use_nodes = True; bg = mkbg(wd); bg.inputs[0].default_value = srgb('#b9c4cf' if not dark else '#5d6b7c'); bg.inputs[1].default_value = .95 if not dark else .8; area((-1.6,1.9,1.9), 150 if not dark else 300, '#fff1dc' if not dark else '#cfe0f4', 1.4, (0,.1,0)); area((1.8,-1.6,1.8), 46 if not dark else 70, '#dfe9ff', 1.2, (0,.1,0))
def money(nx, ny, nz_, loc, s=1.0, seed=0, rot=0):
    """block of note bundles: only the outside is built"""
    r = np.random.default_rng(seed); e = empty('mn', loc, None, (0,0,rot))
    for k in range(nz_):
        for j in range(ny):
            for i in range(nx):
                if 0 < i < nx-1 and 0 < j < ny-1 and k < nz_-1: continue
                env.bundle(((i-(nx-1)/2)*.156*s+r.normal(0,.0015)*s, (j-(ny-1)/2)*.071*s+r.normal(0,.0012)*s, k*.0229*s), r.normal(0,.02), e, s)
    return e
def pipestack(loc, n=5, rows=4, R=.6, L=6.0, rot=0, c='#1e5a86', drop=None):
    e = empty('ps', loc, None, (0,0,rot)); O = []; k = 0; B = R*1.19
    for r in range(rows):
        for i in range(n-r): o = pipe(((i-(n-r-1)/2)*2*B,(-1)**i*.10,B+r*B*1.735), PI/2, L, R, c, e); O.append(o); k += 1
    [box('tm', (n*2*B+.6,.22,.14), (0,y,.05), simple('#8a6a44', .85, name='chk', bump=.2), e, .01) for y in (1.2, L-1.4)]
    if drop: [keys(o, 'location', [(drop+i*.05, (o.location[0],o.location[1],o.location[2]+5)), (drop+i*.05+.28, tuple(o.location))]) for i, o in enumerate(O)]
    return O
def yardground(): m = pbrm('red_laterite_soil_stones', 4.2, '#c6b193', .85, .7, .06, .32, 1.3); m2 = farm(.3, .7); land(lambda x, y: nz(x, y, 14, 4, 2)*.10*np.clip(np.hypot(x, y)/20, .2, 1), m, 60, .7, 0); land(lambda x, y: -.12+nz(x, y, 500, 4, 2)*5*np.clip((np.hypot(x, y)-120)/400, 0, 1), m2, 58, 8, 7000, 80)
# ------------------------------------------------------------------ valve chamber and pumps
def flange(x, R, e, m=None, y=0, z=0):
    m = m or pipeskin('#184a70'); cyl('fl', (x-R*.09,y,z), (x+R*.09,y,z), R*1.38, m, e, 48, .012); [cyl('bt', (x-R*.17,y+R*1.2*math.cos(a),z+R*1.2*math.sin(a)), (x+R*.17,y+R*1.2*math.cos(a),z+R*1.2*math.sin(a)), R*.055, simple('#c9ccce', .3, .9, name='bolt'), e, 6, 0) for a in np.linspace(0, 2*PI, 17)[:-1]]
def valve(e, x, R, turn=None, col='#c9372c'):
    m = simple('#d9a321', .38, .2, coat=.3, name='vlv', bump=.1); [flange(x+s*R*.62, R, e) for s in (-1, 1)]; cyl('vb', (x-R*.55,0,0), (x+R*.55,0,0), R*1.18, m, e, 48, .04); box('vn', (R*.7,R*.7,R*.8), (x,0,R*1.4), m, e, .03); cyl('vs', (x,0,R*1.6), (x,0,R*2.5), R*.10, simple('#c9ccce', .3, .9, name='bolt'), e, 16, .01); w = empty('hw', (x,0,R*2.5), e); w['nobake'] = 1; r = R*.62; H = simple(col, .35, coat=.4, name='hwl')
    tube('rm', [(r*math.cos(a), r*math.sin(a), 0) for a in np.linspace(0, 2*PI, 25)[:-1]], R*.055, H, w, 3, True, True); [cyl('sp', (0,0,0), (r*math.cos(a),r*math.sin(a),0), R*.04, H, w, 10, 0) for a in np.linspace(0, 2*PI, 6)[:-1]]; cyl('hb', (0,0,-R*.08), (0,0,R*.1), R*.12, H, w, 16, .01)
    if turn: keys(w, 'rotation_euler', [(turn[0], (0,0,0)), (turn[1], (0,0,turn[2]))])
    return w
def pump_build(R=.55):
    e = empty('pm', (0,0,0)); b = simple('#1f6aa8', .32, .1, coat=.4, name='pmb', bump=.08); g = simple('#7f8a90', .4, .4, coat=.2, name='pmg', bump=.1); dk = DK_(); cc = concrete('#b9b3a6', 4, 1.2); box('bs', (6.4,2.3,.6), (0,0,.3), cc, e, .05); box('fr', (6.0,1.7,.18), (0,0,.68), dk, e, .02)
    revolve('vo', [(.05,-.75),(.55,-.75),(.95,-.45),(1.15,-.15),(1.15,.15),(.95,.45),(.55,.75),(.05,.75)], b, e, 48, (-1.55,0,1.85), (0,0,-PI/2), angle=35); [cyl('no', (-1.55,0,1.75), (-1.55,s*1.5,1.75), R, b, e, 32, .02) for s in (-1, 1)]; [cyl('nf', (-1.55,s*1.42,1.75), (-1.55,s*1.55,1.75), R*1.35, b, e, 32, .01) for s in (-1, 1)]; cyl('sh', (-2.7,0,1.85), (.6,0,1.85), .12, simple('#c9ccce', .25, 1, name='shaft'), e, 20, 0); [box('br', (.45,.7,1.0), (x,0,1.35), b, e, .05) for x in (-2.6,-.45)]
    cyl('mt', (.6,0,1.85), (3.0,0,1.85), .92, g, e, 40, .06); merged('fin', *CUBE, TRS(np.array([(1.8,.95*math.cos(a),1.85+.95*math.sin(a)-.0) for a in np.linspace(0, 2*PI, 37)[:-1]]), np.tile([2.2,.05,.05], (36, 1)), np.zeros(36)), g, e); box('tb', (.8,.5,.5), (1.8,-1.0,2.1), g, e, .04); box('ft', (2.0,1.7,.4), (1.8,0,.95), g, e, .04); cyl('fc', (3.0,0,1.85), (3.35,0,1.85), .82, dk, e, 32, .04); return e
def pumphall(t, n=9):
    fl = pmat(('phf',), lambda: (lambda n: (lambda c: (n.p(Base_Color=n.mix(.35, c[0], srgb('#7f9088')), Roughness=.28, Coat_Weight=.3), n.bump(c[2], .1, .01), n.m)[-1])(scan(n, 'concrete_floor_02', 4, '#b9c0ba', .9, None, .3, 1.15)))(N('phf'))); box('f', (30,120,.2), (0,45,-.1), fl, None, 0); wl = concrete('#d5cfc0', 4, 1.4); [box('w', (.4,120,11), (s*13,45,5.5), wl, None, 0) for s in (-1, 1)]; box('e', (27,.4,11), (0,104,5.5), wl, None, 0); st = steel_mat('#8b979c'); box('rf', (27,120,.3), (0,45,11.2), simple('#a9b2b4', .5, .4, name='rfs'), None, 0)
    for i in range(16): y = -10+i*7.5; box('bm', (26,.4,.8), (0,y,10.4), st, None, .02); [box('cl', (.6,.6,11), (s*12.6,y,5.5), wl, None, .03) for s in (-1, 1)]; [box('wn', (.1,4.6,3.2), (s*12.78,y+3.75,6.6), glow('#e9f3fb', 3.2), None, 0) for s in (-1, 1)]; box('lt', (1.6,.5,.12), (0,y+3.7,9.8), glow('#fff4de', 14), None, 0)
    [area((x,y,8.5), 900, '#f4f7ff', 5, (x*.6,y+3,0)) for y in (-4,14,36,62) for x in (-5,)]
    [clone(('pump',), pump_build, (1.0,i*8.2+2,0)) for i in range(n)]
    for i in range(n): y = i*8.2+2; tube('dp', [(-.55,y+1.5,1.75),(-.55,y+2.6,1.75),(-1.6,y+3.1,1.9),(-3.4,y+3.1,2.0),(-5.6,y+3.1,2.0)], .42, pipeskin('#2b7a4b'), None, 5)
    P_ = pipeskin('#1e5a86'); cyl('hd', (-6.6,-12,2.0), (-6.6,100,2.0), 1.15, P_, None, 48, 0); [revolve('hf', [(1.16,-.12),(1.45,-.12),(1.45,.12),(1.16,.12)], pipeskin('#184a70'), None, 48, (-6.6,y,2.0)) for y in np.arange(-8, 100, 8.2)]; [box('hs', (2.4,.8,1.2), (-6.6,y,.6), concrete('#b9b3a6', 4, 1.2), None, .04) for y in np.arange(-5, 100, 8.2)]; [box('pn', (1.0,2.2,2.3), (8.6,i*8.2+2,1.15), simple('#c9cdca', .4, .2, name='pnl', bump=.03), None, .03) for i in range(n)]; [cyl('ld', (8.08,i*8.2+2+q,1.8), (8.04,i*8.2+2+q,1.8), .05, glow(c, 6), None, 12, 0) for i in range(n) for q, c in ((-.5, GREEN), (0, AMBER), (.5, RED))]; box('ln', (.15,110,.01), (3.0+2.6,45,.006), simple('#e0b52a', .5, name='yl'), None, 0)
# ------------------------------------------------------------------ village with small water works
def vh_(x, y):
    """valley with one stream along +y"""
    x, y = np.asarray(x, float), np.asarray(y, float); c = 24*np.sin(y/95)+8*np.sin(y/37); d = np.abs(x-c); return np.interp(d, [0, 5, 13, 40, 160, 420], [-3.2,-2.8,0,2.0,11,26])+nz(x, y, 90, 5, 4)*3.2*np.clip((d-14)/60, 0, 1)+(y+60)*.020
def village(t, dams_=(20, 110, 205, 310), houses=True, full=True):
    H = vh_; a = np.arange(-330, 331, 2.2); X, Y = np.meshgrid(a, a+190); Z = H(X, Y)
    PD = [(-95,60,17,3.4),(92,130,20,3.6),(-120,190,19,3.4),(120,250,22,3.8),(-70,300,15,3.0),(70,20,13,2.6)]
    for x, y, r, h in PD: d = np.maximum(np.abs(X-x), np.abs(Y-y)*1.25); base = float(H(x, y)); Z = np.where(d < r+9, np.interp(d, [0, r-6, r, r+2.5, r+9], [base-h, base-h, base+1.1, base+1.1, base-1.0])*(d < r+6)+Z*(d >= r+6), Z)
    k = np.abs(X-(24*np.sin(Y/95)+8*np.sin(Y/37))); gridm('vl', X, Y, Z.astype(np.float32), farm(.72, .42, .22)); b = np.arange(-6000, 6001, 75.0); X2, Y2 = np.meshgrid(b, b+190); gridm('vf', X2, Y2, (H(np.clip(X2, -420, 420), Y2*.25)+nz(X2, Y2, 700, 5, 3)*16-3).astype(np.float32), farm(.5, .6), ~((np.abs(X2[:-1,:-1]+37) < 290)&(np.abs(Y2[:-1,:-1]+37-190) < 290)))
    for x, y, r, h in PD: lake(t, (x-r-1,x+r+1,y-r*.85,y+r*.85), float(H(x, y))-.2, .08, '#2a6f7c', '#4f7f74', .3)
    st = pbrm('rock_wall_02', 2.6, '#b9a88e', .8, .9, .08, .5, 1.35); cc = concrete('#c6bfae', 4, 1.3)
    for y in dams_:
        c = float(24*math.sin(y/95)+8*math.sin(y/37)); z = float(H(c, y)); prism('bd', [(-1.3,-2),(-.7,2.6),(.7,2.6),(2.2,-2)], -19, 19, st, None, .05, (c,y,z), (0,0,-PI/2)); box('cp', (24,1.7,.22), (c,y,z+2.7), cc, None, .03); [box('ab', (4.5,2.4,1.6), (c+s*14.5,y,z+3.1), cc, None, .06) for s in (-1, 1)]; lake(t, (c-26,c+26,y+.9,y+92), z+2.35 if full else z-1, .10, '#2c6b73', '#5f7d62', .5)
    lake(t, (-26,14,-120,18), float(H(0, -30))+.7, .10, '#3a6a64', '#6c7a58', .7)
    q = np.random.default_rng(3); P = np.stack([q.uniform(-150, 150, 900), q.uniform(-40, 420, 900)], 1); cc_ = 24*np.sin(P[:, 1]/95)+8*np.sin(P[:, 1]/37); ok = (np.abs(P[:, 0]-cc_) > 17)
    for x, y, r, h in PD: ok &= np.maximum(np.abs(P[:, 0]-x), np.abs(P[:, 1]-y)) > r+8
    hc = (62, 78)
    if houses: g = np.array([(hc[0]+i*14+q.normal(0, 1), hc[1]+j*13+q.normal(0, 1)) for i in range(-2, 4) for j in range(-2, 4) if q.random() < .85]); g = g[np.abs(g[:, 0]-(24*np.sin(g[:, 1]/95)+8*np.sin(g[:, 1]/37))) > 22]; g = np.array([p for p in g if all(max(abs(p[0]-x), abs(p[1]-y)*1.1) > r+12 for x, y, r, h in PD)]); housefield(np.stack([g[:, 0], g[:, 1], H(g[:, 0], g[:, 1])-.15], 1), s=(.72, .9), low=True); ok &= ~((np.abs(P[:, 0]-hc[0]-6) < 52)&(np.abs(P[:, 1]-hc[1]-6) < 48)&(q.random(len(P)) < .8))
    P = P[ok]; forest(np.stack([P[:, 0], P[:, 1], H(P[:, 0], P[:, 1])-.2], 1), q.uniform(.35, .85, len(P)), 'vt', seed=2, a='#36501f', b='#7a8f3c', leaves=1100); bushes(lambda x, y: H(np.clip(x, -420, 420), y*.25)-2, 3000, 2600, (0,1500), 9, (.4, 1.0), lambda x, y: (np.abs(x) < 330)&(y < 520)); return H

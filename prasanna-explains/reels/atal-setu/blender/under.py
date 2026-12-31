"""cutaways, night, steel details, noise barriers, toll plaza"""
from sea import *
YF = -3.0; WD_, MD = 9.0, 36.0          # cut face, water depth, level of the rock below the sea
CLIP = lambda e: [o for o in e.children_recursive if o.type == 'MESH']
def mudface():
    def f():
        n = N('mudf'); c, r, h = scan(n, 'brown_mud_03', 11, '#c4baa8', 1, None, .4, 1.7); c2, _, _ = scan(n, 'aerial_beach_01', 34, '#bfae95', 1, None, .45, 1.25, False); c = n.mix(.5, c, c2); o = n.coord('Object', (.10,.10,1.1)); q = n.noise(.55, 6, .6, o); c = n.mix(n.math('MULTIPLY', n.ramp(q, .40, .62), .5), c, srgb('#5a4c3c')); s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); dp = n.ramp(n.math('DIVIDE', s.outputs[2], -MD), .1, 1.0); c = n.mix(n.math('MULTIPLY', dp, .45), c, srgb('#3b3127')); n.p(Base_Color=c, Roughness=n.math('ADD', .42, n.math('MULTIPLY', q, .4)), Specular_IOR_Level=.35); n.bump(n.math('ADD', n.math('MULTIPLY', h, .5), n.math('MULTIPLY', q, .7)), .45, .12); return n.m
    return pmat(('mudf',), f)
def basalt():
    """nearly black rock with cracks and paler weathered bands"""
    def f():
        n = N('bas'); c, r, h = scan(n, 'rock_face_03', 13, '#8f949a', 1, None, .12, .62); c2, _, h2 = scan(n, 'cliff_side', 30, '#8a8f96', 1, None, .10, .55, False); c = n.mix(n.ramp(n.noise(.10, 5, .65, n.coord('Object', (.5,.5,2.0))), .40, .62), c, c2); c = n.mix(.35, c, srgb('#17191c')); n.p(Base_Color=c, Roughness=.62, Specular_IOR_Level=.45); n.bump(n.math('ADD', h, h2), .9, .45); return n.m
    return pmat(('bas',), f)
def waterface(depth=WD_, night=False):
    def f():
        n = N('wface'); n.p(Base_Color=srgb('#2d4c4b'), Roughness=.12, Coat_Weight=.5); s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); d = n.math('DIVIDE', s.outputs[2], -depth, True); q = n.noise(.12, 4, .6, n.coord('Object', (1,1,2.4))); c = n.mix(n.math('ADD', d, n.math('MULTIPLY', n.math('SUBTRACT', q, .5), .5)), srgb('#5a8f92' if not night else '#1c3f4c'), srgb('#1b3d45' if not night else '#08161e')); n.p(Base_Color=c, Emission_Color=c, Emission_Strength=.10 if not night else .30); n.bump(n.noise(.5, 3, .5, n.coord('Object')), .12, .2); return quiet(n.m)
    return pmat(('wface', depth, night), f)
def strata(t, depth=WD_, X=260, zb=-150, night=False, md=MD, chop=.8, bore=None):
    """sea, mud and basalt cut open at y = YF, camera on the -y side. bore = (x, r, zbottom) leaves an open hole"""
    xs = np.linspace(-X, X, 200); bx, br_, bz = bore or (0, 0, 0)
    if bore: xs = np.sort(np.concatenate([xs[np.abs(xs-bx) > br_], [bx-br_, bx+br_]]))
    bed = -depth+nz(xs, xs*0, 30, 4, 2)*.7; rk = -md+nz(xs, xs*0, 26, 5, 6)*2.0+np.floor(nz(xs, xs*0+5, 40, 3, 9)*2)*.9; R = list(zip(xs, rk))
    parts = [xs <= bx-br_+1e-6, xs >= bx+br_-1e-6] if bore else [xs > -1e9]
    if bore: L_ = [p for p in R if p[0] <= bx-br_+1e-6]; Q_ = [p for p in R if p[0] >= bx+br_-1e-6]; R = L_+[(bx-br_, bz), (bx+br_, bz)]+Q_
    facepoly('rf', [(-X,zb),(X,zb)]+R[::-1], [], basalt(), YF)
    for k in parts: x = xs[k]; facepoly('mf', list(zip(x, rk[k]))+list(zip(x, bed[k]))[::-1], [], mudface(), YF+.02); facepoly('wf', list(zip(x, bed[k]))+[(x[-1],0.0),(x[0],0.0)], [], waterface(depth, night), YF+.04)
    if bore: h = half_tube(br_, bz, -md, basalt(), th=.02); h.location = (bx, YF, 0); q = box('hb', (2*br_,2*br_,.1), (bx,YF+br_,bz-.05), basalt(), None, 0)
    sea(t, chop=chop, rect=(-26000,26000,YF+.04,26000), **(dict(c='#0a1418', c2='#0d1a1c') if night else {}))
def pilem(): return pmat(('pilem',), lambda: (lambda n: (lambda c: (n.p(Base_Color=c[0], Roughness=.7), n.bump(c[2], .4, .03), n.m)[-1])(scan(n, 'concrete_wall_006', 5, '#cbc7bb', 1, None, .3, 1.5)))(N('pilem')))
def pile_group(z0, z1, r=1.0, dx=(-2.4,2.4)):
    e = empty('pg', (0,0,0)); [cyl('pl', (x,YF,z0), (x,YF,z1), r, pilem(), e, 28, .05) for x in dx]; [box('sh', (2*r+.12,2*r+.12,.0+.25), (x,YF,z1-.4), simple('#6d6a62', .6, name='clr'), e, .02) for x in dx]; return e
def bay(x0, n=3, z=DZ, on=0.0, segs=True, y=BY):
    """viaduct with its near piles standing in the cut face"""
    S, P_ = [], []
    for i in range(n):
        x = x0+i*50
        if segs: S.append(clone(('seg', on, True), seg_build(50, True, on), (x,y,z)))
        P_.append(clone(('pierc', z), pier_build(z, -.5, True, True), (x,y,0)))
    if n: P_.append(clone(('pierc', z), pier_build(z, -.5, True, True), (x0+n*50,y,0)))
    return S, P_
# ------------------------------------------------------------------ drilling
def platform(x=0):
    """jack-up barge with crane and drill head"""
    e = empty('jk', (x,YF+1,0)); Y = pbrm('rusty_metal_02', 4, '#d9a441', 1, .2, .02, .9, 1.1); G = steel_mat('#6d7a80', .35); box('dk', (26,16,1.6), (0,9,5.4), G, e, .1); [cyl('lg', (dx,dy,-WD_-2), (dx,dy,16), .75, G, e, 16, 0) for dx in (-11,11) for dy in (2.6,15.4)]; [tube('rl', [(-13,1.0,z),(13,1.0,z)], .04, simple('#d9b23a', .5, name='rly'), e, 1, False) for z in (6.8,7.3)]
    box('cb', (3.4,3,3), (-8,10,7.7), Y, e, .15); box('cw', (.1,2.2,1.4), (-6.26,10,8.1), simple('#101820', .05, coat=1, name='dgls'), e, 0); [tube('bm', [(-7.6,9+s*.6,8.8),(1.5,3+s*.4,27)], .13, Y, e, 1, False) for s in (-1,1)]; [tube('bx', [(-7.6+9.1*u,9-6*u-.5*q,8.8+18.2*u),(-7.6+9.1*(u+.07),9-6*(u+.07)+.5*q,8.8+18.2*(u+.07))], .06, Y, e, 1, False) for i, u in enumerate(np.arange(.03, .93, .07)) for q in ((1 if i % 2 else -1),)]; box('gn', (3,3,2.4), (8.5,11,7.4), simple('#4c6a7c', .5, name='gen', bump=.1), e, .1); cyl('tk', (5,13,6.2), (5,13,9.4), 1.7, simple('#9a958a', .5, name='tnk', bump=.1), e, 24, .05); return e
def half_tube(r, z0, z1, m, parent=None, a0=0.0, a1=PI, n=24, th=.10, name='ht'):
    """tube with its front half removed: angles a0..a1 on the +y side"""
    V, Fc = [], []
    for z in (z0, z1):
        for rr in (r, r+th): V += [(rr*math.cos(a), rr*math.sin(a), z) for a in np.linspace(a0, a1, n)]
    for i in range(n-1): Fc += [(i,i+1,2*n+i+1,2*n+i),(n+i,3*n+i,3*n+i+1,n+i+1),(2*n+i,2*n+i+1,3*n+i+1,3*n+i),(i,n+i,n+i+1,i+1)]
    Fc += [(0,2*n,3*n,n),(n-1,2*n-1,4*n-1,3*n-1)]; return mesh(name, V, Fc, m, parent, True, angle=50)
def drillbit(parent=None, R=1.45):
    """reverse-circulation bit: roller cutters under a ribbed body, suction mouth in the middle. z = 0 is the tip"""
    e = empty('bit', (0,0,0), parent); S = pmat(('bits',), lambda: (lambda n: (lambda c: (n.p(Base_Color=n.mix(n.ramp(n.noise(1.6, 6, .7, n.coord('Object')), .42, .62), srgb('#8b8f90'), c[0]), Metallic=.75, Roughness=.42), n.bump(c[2], .3, .01), n.m)[-1])(scan(n, 'rust_coarse_01', 2.2, None, 1, None, .7, .9)))(N('bits'))); Y = pbrm('rusty_metal_02', 2.0, '#e0a83a', 1, .2, .01, .8, 1.1); K = simple('#2b2d30', .45, .8, name='bitk')
    revolve('bd', [(.36,.55),(R*.96,.62),(R,.80),(R,1.15),(R*.86,1.3),(.55,1.55),(.42,2.0),(.36,2.0)], Y, e, 48, axis='Z'); revolve('st', [(R*.92,2.7),(R*1.0,2.75),(R*1.0,3.5),(R*.92,3.55),(R*.92,2.7)], S, e, 48, axis='Z'); [box('sr', (R*.95,.10,.8), (math.cos(a)*R*.5,math.sin(a)*R*.5,3.12), S, e, .01, rot=(0,0,a)) for a in np.arange(6)*PI/3]; pass
    for i in range(12):
        a = i*2.4; r = (.55,.85,1.12)[i % 3]; c = empty('cn', (r*math.cos(a), r*math.sin(a), .30), e, (0,0,a)); revolve('ct', [(.001,-.24),(.17,-.24),(.26,-.12),(.27,.10),(.19,.24),(.001,.24)], S, c, 20, rot=(0,0,-PI/2)); V, Fc = ico(1); T = [(.27*math.cos(q+j*.3)*(1 if j < 2 else .86), .27*math.sin(q+j*.3)*(1 if j < 2 else .86), (-.10,.04,.17)[j]) for j in range(3) for q in np.arange(9)*2*PI/9]; merged('tt', V, Fc, TRS([(z,x,y) for x, y, z in T], np.full((27,1), .045)), K, c); box('sd', (.62,.12,.42), (0,.0,.26), Y, c, .02)
    bake(e); return e
def slurry(z0, z1, a, b, n=46, r=.20, x=0, y=0, seed=2, v=5.5, s=.10):
    q = np.random.default_rng(seed); V, Fc = ico(2, .25, 3); m = rockm('#6d6459', '#2f2a26'); base = merged('sl', V, Fc, TRS([(0,0,0)], [[1,1,1]]), m); base.location = (0,0,-990); T = (z1-z0)/v
    for i in range(n):
        o = base.copy(); C.collection.objects.link(o); d = s*q.uniform(.4, 1.1); o.scale = (d,)*3; ph = q.uniform(0, T); aa = q.uniform(0, 6.28); rr = r*math.sqrt(q.uniform(0, 1)); t = a-ph
        while t < b: o.location = (x+rr*math.cos(aa), y+rr*math.sin(aa), z0); o.keyframe_insert('location', frame=F(t)); o.location = (x+rr*math.cos(aa+1), y+rr*math.sin(aa+1), z1); o.keyframe_insert('location', frame=F(t+T-.034)); t += T
        linear(o)
def rings(p, t0, t1, R=60, n=4, col=RED, tilt=(0,0,0), w=.012, every=.45, es=2.2):
    """sound waves: thin glowing rings that grow and thin out"""
    k = 0
    for t in np.arange(t0, t1, every):
        o = mesh('rg', [(rr*math.cos(a), rr*math.sin(a), 0) for a in np.linspace(0, 2*PI, 65)[:-1] for rr in (1-w, 1)], [(2*i, 2*((i+1) % 64), 2*((i+1) % 64)+1, 2*i+1) for i in range(64)], glow(col, es), None, False); o.location = p; o.rotation_euler = tilt; o.visible_shadow = False; o.visible_glossy = False; keys(o, 'scale', [(t, (.01,)*3), (t+1.3, (R,)*3)], True); vis(o, [(t-20, False), (t, True), (t+1.3, False)]); k += 1
def dim(p0, p1, lab, t, col=AMBER, w=30, th=.35, yaw=0, dz=8, tick=5):
    """dimension line that grows from its middle"""
    a, b = Vector(p0), Vector(p1); c = (a+b)/2; e = empty('dim', c); m = glow(col, 2.4); cyl('l', a-c, b-c, th, m, e, 8, 0); [cyl('q', p-c-Vector((0,0,tick)), p-c+Vector((0,0,tick)), th, m, e, 8, 0) for p in (a, b)]; keys(e, 'scale', [(t-.03, (.001,.001,.001)), (t, (.001,1,1)), (t+.45, (1,1,1))]); vis(e, [(t-20, False), (t, True)]); return sign([(lab,1.0,col)], w, (c.x,c.y-1,c.z+dz), yaw, col, t=t+.2)
# ------------------------------------------------------------------ football pitch
def pitch(L=88, W=46):
    def f():
        def pm():
            n = N('pitch'); c, r, h = scan(n, 'leafy_grass', 6, '#8fb070', 1, None, .9, .85); s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); st = n.math('GREATER_THAN', n.math('FRACT', n.math('ADD', n.math('DIVIDE', s.outputs[0], 11.0), 100.0)), .5); c = n.mix(n.math('MULTIPLY', st, .30), c, srgb('#39502a')); n.p(Base_Color=c, Roughness=.95); n.bump(h, .5, .05); return n.m
        e = empty('pt', (0,0,0)); box('g', (L,W,1.0), (0,0,-.5), pmat(('pitchm',), pm), e, .05); w = simple('#e9ebe4', .8, name='chalk'); a, b = L/2-3, W/2-3; Q = [((0,s*b),(2*a,.35)) for s in (-1,1)]+[((s*a,0),(.35,2*b)) for s in (-1,0,1)]+[((s*(a-14),0),(.35,26)) for s in (-1,1)]+[((s*(a-7),q*13),(14,.35)) for s in (-1,1) for q in (-1,1)]
        [box('w', (sx,sy,.02), (x,y,.03), w, e, 0) for (x, y), (sx, sy) in Q]; R = 7.5; mesh('c', [(r*math.cos(t), r*math.sin(t), .04) for t in np.linspace(0, 2*PI, 49)[:-1] for r in (R-.35, R)], [(2*i, 2*((i+1) % 48), 2*((i+1) % 48)+1, 2*i+1) for i in range(48)], w, e, False)
        for s in (-1,1): [cyl('gp', (s*a,y,0), (s*a,y,2.6), .10, w, e, 8, 0) for y in (-3.8,3.8)]; cyl('gb', (s*a,-3.8,2.6), (s*a,3.8,2.6), .10, w, e, 8, 0)
        return e
    return f
def sag_span(t0, t1, S=17, L=180):
    """concrete span that bends under its own weight"""
    x, d = haunch(L, 4.2, 7.0, 40); O = []
    def loft_(prof, m, name):
        V, Fc = [], []; k = len(prof(0))
        for i, xx in enumerate(x): V += [(xx, a, b) for a, b in prof(i)]
        for i in range(len(x)-1): Fc += [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for j in range(k)]
        o = mesh(name, V, Fc+[tuple(range(k)), tuple(range((len(x)-1)*k, len(x)*k))], m, None, True, angle=30); o.location = (0,0,NZ); O.append(o)
    for s in (-1,1):
        loft_(lambda i: [(s*BY+a, b) for a, b in ((-BW/2,-.40),(-BW/2,-.10),(BW/2,-.10),(BW/2,-.40),(3.9,-.62),(3.0,-d[i]),(-3.0,-d[i]),(-3.9,-.62))], girder_mat(), 'sg'); loft_(lambda i: [(s*BY-BW/2+.5,-.1),(s*BY-BW/2+.5,.02),(s*BY+BW/2-.5,.02),(s*BY+BW/2-.5,-.1)], road_mat(), 'sr'); [loft_(lambda i: [(s*BY+q*(BW/2-.3)+a, b) for a, b in ((-.26,-.05),(-.1,1.05),(.1,1.05),(.26,-.05))], concrete('#c9c6bc', 4, 1.25), 'sp') for q in (-1,1)]
        q = np.random.default_rng(3+s)
        for j in range(9):
            xx = q.normal(0, 26); dd = float(np.interp(xx, x, d)); h = dd*q.uniform(.35, .75); z = -dd; V = []; m = 7
            for i in range(m+1): u = i/m; c = xx+q.normal(0, .45); w = .34*(1-u)+.03; V += [(c-w, s*BY-3.92-.3*u if s < 0 else s*BY-3.95-.3*u, z+h*u), (c+w, s*BY-3.92-.3*u if s < 0 else s*BY-3.95-.3*u, z+h*u)]
            o = mesh('ck', V, [(2*i,2*i+1,2*i+3,2*i+2) for i in range(m)], simple('#0c0b0a', 1, name='crk'), None, False); o.location = (0,0,NZ); o.visible_shadow = False; vis(o, [(t0-20, False), (t0+(t1-t0)*q.uniform(.25, .7), True)]); O.append(o)
    for o in O:
        me = o.data; n = len(me.vertices); v = np.empty(n*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3).copy(); v[:, 2] -= S*np.clip(1-(2*v[:, 0]/L)**2, 0, 1)**1.25; o.shape_key_add(name='B'); k = o.shape_key_add(name='s'); k.data.foreach_set('co', v.ravel())
        for t, u in ((t0, 0), (t0+(t1-t0)*.35, .22), (t0+(t1-t0)*.75, .80), (t1, 1)): k.value = u; k.keyframe_insert('value', frame=F(t))
    B = np.random.default_rng(8)
    for j in range(16): t = t0+(t1-t0)*B.uniform(.45, .9); o = boulders([(0,0,0)], [B.uniform(.4, 1.3)], concrete('#a8a498', 3, 1.1), 30+j)[0]; x_ = B.normal(0, 18); y_ = B.choice([-1,1])*BY+B.uniform(-4, 2); keys(o, 'location', [(t+u, (x_,y_,13-4.9*u*u)) for u in (0,.4,.8,1.2,1.7)]); vis(o, [(t0-20, False), (t, True)]); dust((x_,y_,.6), t+1.55, 3.0, 2, '#e6ecec', .8, j+3, .6, .8)
# ------------------------------------------------------------------ orthotropic deck
def osd(ts, L=9.0):
    """deck plate, closed trapezoid ribs, cross beams; pieces arrive at ts = (plate, ribs, beams, asphalt)"""
    M = steel_mat('#99a5a9'); Mr = steel_mat('#7f9098'); Mb = steel_mat('#6d7f88'); W = 7.2; y0, y1 = 0, 14
    P_ = box('dp', (W,y1-y0,.07), (0,(y0+y1)/2,0), M, None, .01); As = box('as', (W,y1-y0-.8,.13), (0,(y0+y1)/2+.4,.10), road_mat(), None, .01); R = []; V, Fc = [], []; X = np.arange(-3, 3.1, 1.0)
    for i, x in enumerate(X):
        a = [(x-.26,-.035),(x-.16,-.62),(x+.16,-.62),(x+.26,-.035)]; bb = [(x+.21,-.035),(x+.125,-.575),(x-.125,-.575),(x-.21,-.035)]; R.append(prism('ur', a+bb, y0-.35, y1, Mr, None, .008))
    Bm = []
    for y in (2.9, 6.2, 9.5, 12.8):
        out = [(-W/2,-.035)]
        for x in X: out += [(x-.30,-.035),(x-.20,-.67),(x+.20,-.67),(x+.30,-.035)]
        out += [(W/2,-.035),(W/2,-1.45),(-W/2,-1.45)]; Bm.append(prism('cb', out, y-.04, y+.04, Mb, None, 0)); Bm.append(box('cf', (W,.55,.06), (0,y,-1.48), Mb, None, .008))
    for o, t, dz in [(P_, ts[0], 4)]+[(r, ts[1]+i*.05, -5) for i, r in enumerate(R)]+[(q, ts[2]+(i//2)*.06, -7) for i, q in enumerate(Bm)]+[(As, ts[3], 4)]: p = tuple(o.location); keys(o, 'location', [(t, (p[0],p[1],p[2]+dz)), (t+.42, p)]); vis(o, [(t-20, False), (t, True)])
# ------------------------------------------------------------------ BARC shore: hill, generic dome, stack, low blocks
def barc(yc=950, x0=0):
    h = lambda x, y: np.interp(y-yc+nz(x, y, 240, 4, 3)*50, [-90,0,60,260,620,1200], [-4,.4,3,14,120,165])*(1-.55*np.clip(np.abs(x-x0+260)/1500, 0, 1))+nz(x, y, 300, 5, 5)*34*np.clip((y-yc-170)/400, 0, 1)+nz(x, y, 46, 4, 6)*2.4*np.clip((y-yc)/200, 0, 1)
    a, b = np.arange(x0-2600, x0+2601, 16.0), np.arange(yc-140, yc+1300, 12.0); X, Y = np.meshgrid(a, b); fl = np.clip(1-np.hypot((X-x0)/170, (Y-yc-150)/90), 0, .35)/.35; Z = h(X, Y)*(1-fl)+7*fl; gridm('bs', X, Y, Z, ground_mat())
    r = np.random.default_rng(6); n = 60000; x, y = r.uniform(x0-1500, x0+1500, n), r.uniform(yc, yc+900, n); f = np.clip(1-np.hypot((x-x0)/170, (y-yc-150)/90), 0, .35)/.35; z = h(x, y)*(1-f)+7*f; k = (z > 1.2)&(f < .1)&(nz(x, y, 130, 4, 9) > r.uniform(-.55, .1, n)); mangroves(np.stack([x, y, z-.4], 1)[k], r.uniform(.7, 1.5, k.sum()), 'bf')
    e = empty('dome', (x0,yc+150,7)); w = concrete('#d5d2c8', 9, 1.35, 5.0); revolve('dm', [(24,0),(24,26)]+[(24*math.cos(t), 26+21*math.sin(t)) for t in np.linspace(0, PI/2, 14)][1:-1]+[(.01,47)], w, e, 64, axis='Z', angle=40); cyl('st', (62,14,0), (62,14,74), 3.0, w, e, 24, 0, 1.9); [box('sr', (.1,.1,.1), (62,14,z), simple('#a23a2c', .6, name='sred'), e, 0) for z in ()]; revolve('sb', [(2.02,66),(2.16,66),(2.10,72),(1.96,72)], simple('#a23a2c', .6, name='sred'), e, 24, (62,14,0), axis='Z')
    for i, (x, y, sx, sy, sz) in enumerate(((-56,10,52,26,14),(-118,-6,44,30,11),(40,-26,34,20,10),(104,8,46,30,16),(150,-14,30,22,9),(-20,42,60,18,18))): box('bk', (sx,sy,sz), (x,y,sz/2), wall('#c4beb0', .0, (3.6,3.6), '#3d4850'), e, 0); box('bt', (sx+1,sy+1,.8), (x,y,sz), concrete('#aeaa9f', 6, 1.1), e, 0)
    return e
# ------------------------------------------------------------------ noise and vision barriers
BH = 4.2
def barrier_build(L=50):
    def f():
        def bm():
            n = N('bar'); s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); a, r, h = scan(n, 'blue_metal_plate', 4, None, 1, None, .0, 2.0); c = n.mix(.4, srgb('#8c9a92'), n.mix(1.0, srgb('#8c9a92'), a, 'MULTIPLY')); rb = n.math('SINE', n.math('MULTIPLY', s.outputs[2], 34.0)); st = n.noise(1, 5, .7, n.coord('Object', (1.6,1.6,.1))); c = n.mix(n.math('MULTIPLY', n.ramp(st, .50, .74), .4), c, srgb('#55574f')); n.p(Base_Color=c, Roughness=.55); n.bump(rb, .5, .03); return n.m
        e = empty('bar', (0,0,0)); m = pmat(('barm',), bm); P_ = simple('#5d676b', .45, .5, name='bpost', bump=.05); G = pmat(('bgl',), lambda: (lambda n: (n.p(Base_Color=srgb('#a9bcc0'), Roughness=.30, Specular_IOR_Level=.6), n.m)[1])(N('bgl')))
        for s in (-1,1):
            y = s*(BY+BW/2-.12); box('p1', (L,.12,BH*.72), (L/2,y,.95+BH*.36), m, e, 0); box('p2', (L,.05,BH*.26), (L/2,y,.95+BH*.86), G, e, 0); box('tp', (L,.2,.12), (L/2,y,.98+BH), P_, e, 0); [box('ps', (.18,.26,BH+.1), (x,y,.95+BH/2), P_, e, 0) for x in np.arange(2, L, 4)]
        return e
    return f
def barriers(x0, x1, ts=None, z=DZ):
    for i, x in enumerate(np.arange(x0, x1-.1, 50)):
        e = clone(('bar',), barrier_build(), (x,0,z)); t = ts(i) if ts else None
        if t is not None: keys(e, 'scale', [(t, (1,1,.02)), (t+.36, (1,1,1.04)), (t+.46, (1,1,1))]); vis(e, [(t-20, False), (t, True)])
# ------------------------------------------------------------------ night
def night(k=.10): hdri('eve', 40, k, (34, 200), .22, '#9fb6dc', 1.0)
def beam(p, tgt, r1, col='#ffdba0', a=.055):
    """visible light cone"""
    p, q = Vector(p), Vector(tgt); d = q-p; L = d.length; n = N('cone'); n.m['fog'] = 1; s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); lw = n.add('LayerWeight', i_Blend=.5).outputs['Facing']; f = n.math('MULTIPLY', n.math('POWER', n.math('SUBTRACT', 1.0, n.math('DIVIDE', s.outputs[2], L), True), 1.6), n.math('POWER', n.math('SUBTRACT', 1.0, lw, True), 3.0)); n.p(Base_Color=(0,0,0,1), Specular_IOR_Level=0, Roughness=1, Emission_Color=srgb(col), Emission_Strength=4.0, Alpha=n.math('MULTIPLY', f, a*2)); k = 28; V = [(rr*math.cos(t), rr*math.sin(t), z) for z, rr in ((0, .2), (L, r1)) for t in np.linspace(0, 2*PI, k+1)[:-1]]; o = mesh('cn', V, [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], quiet(n.m), None, True, angle=180); o.location = p; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.visible_shadow = False; o.visible_glossy = False; o.visible_diffuse = False; return o
def lamp_spot(p, tgt, e=9000, deg=70, col='#ffe0ae', blend=.4): o = light('SPOT', p, e, col, .15, tgt, None, deg, blend); return o
def fish_build(c='#8fb3b8'):
    def f(): e = empty('fs', (0,0,0)); m = pmat(('fish', c), lambda: quiet((lambda n: (n.p(Base_Color=srgb(c), Roughness=.3, Metallic=.3, Emission_Color=srgb(c), Emission_Strength=.22), n.m)[1])(N('fish')))); ell('b', (0,0,0), (.75,.12,.24), m, e, 14); prism('t', [(-.62,0),(-1.02,.28),(-.92,0),(-1.02,-.28)], -.015, .015, m, e, 0); prism('f', [(-.2,.2),(.25,.22),(-.05,.42)], -.012, .012, m, e, 0); ell('e', (.52,-.075,.06), (.035,.03,.035), simple('#0a0a0a', .2, name='feye'), e, 8); return e
    return f
def fishes(a, b, n=46, x=(-26,26), z=(-17,-2.5), panic=1.0, seed=3, y=YF-.35, cols=('#8fb3b8','#b7a98a','#7f98a8')):
    q = np.random.default_rng(seed)
    for i in range(n):
        c = cols[i % 3]; e = clone(('fish', c), fish_build(c), (0,0,0), 0, None, q.uniform(.7, 1.6)); x0, z0 = q.uniform(*x), q.uniform(*z); w, ph, R = q.uniform(2.2, 4.4)*(1 if panic else .25), q.uniform(0, 6.28), q.uniform(1.4, 4.0); vx = q.uniform(1.2, 2.2)*(1 if q.uniform() > .5 else -1); prev = None
        for t in np.arange(a-.2, b+.3, .1):
            if panic: px, pz = x0+R*math.cos(w*t+ph)+.8*math.sin(5.1*t+ph), z0+R*.55*math.sin(w*t*1.13+ph*2); dx, dz = -R*w*math.sin(w*t+ph)+4*math.cos(5.1*t+ph), R*.55*w*1.13*math.cos(w*t*1.13+ph*2)
            else: px, pz = x0+vx*(t-a), z0+.3*math.sin(t+ph); dx, dz = vx, .1
            pz = min(pz, -1.2); an = math.atan2(dz, dx); an = an if prev is None else an+round((prev-an)/(2*PI))*2*PI; prev = an; e.location = (px, y-.02*(i % 9), pz); e.rotation_euler = (0,-an,0); e.keyframe_insert('location', frame=F(t)); e.keyframe_insert('rotation_euler', frame=F(t))
# ------------------------------------------------------------------ steel, rust, coats
def rusting(t0, t1):
    """paint that breaks into rust between t0 and t1"""
    n = N('rusting'); o = n.coord('Object'); ru, rr, rh = scan(n, 'rust_coarse_01', 2.6, None, 1, None, .9, 1.15); pt, _, ph = scan(n, 'blue_metal_plate', 5, None, 1, None, 0, 2.0); pt = n.mix(.4, srgb('#8d999d'), n.mix(1.0, srgb('#8d999d'), pt, 'MULTIPLY')); f = n.math('ADD', n.math('MULTIPLY', n.noise(.9, 8, .72, o), .75), n.math('MULTIPLY', n.noise(1.0, 5, .7, n.coord('Object', (2.2,2.2,.25))), .25)); v = n.add('Value')
    for t, x in ((t0, .30), (t1, .60)): v.outputs[0].default_value = x; v.outputs[0].keyframe_insert('default_value', frame=F(t))
    d = n.math('SUBTRACT', v.outputs[0], f); k = n.ramp(n.math('ADD', d, .5), .49, .515); ed = n.ramp(n.math('ADD', d, .5), .42, .50); c = n.mix(n.math('MULTIPLY', ed, .75), pt, srgb('#8a5a30')); n.p(Base_Color=n.mix(k, c, ru), Roughness=n.mix(k, (.38,)*3+(1,), (.92,)*3+(1,)), Coat_Weight=n.math('MULTIPLY', n.math('SUBTRACT', 1.0, k), .2)); n.bump(n.math('ADD', n.math('MULTIPLY', k, .6), n.math('MULTIPLY', rh, k)), .7, .03); return n.m
def ibeam(m, L=16, parent=None):
    """riveted plate girder along x"""
    e = empty('ib', (0,0,0), parent); box('w', (L,.10,3.2), (0,0,0), m, e, .01); [box('f', (L,1.3,.14), (0,0,s*1.62), m, e, .02) for s in (-1,1)]; [box('s', (.10,.55,3.1), (x,-.32,0), m, e, .01) for x in np.arange(-L/2+1.2, L/2, 2.4)]; V, Fc = ico(2); P = [(x,-.07,z) for x in np.arange(-L/2+.3, L/2, .30) for z in (-1.32,1.32)]+[(x,-.4,1.53) for x in np.arange(-L/2+.3, L/2, .3)]; merged('rv', V, Fc, TRS(P, np.full((len(P),1), .055)), m, e); return e
def coats(ts):
    """four stepped layers on a steel plate, tilted towards the camera"""
    Z = pmat(('znc',), lambda: (lambda n: (n.p(Base_Color=n.mix(n.noise(14, 5, .7, n.coord('Object')), srgb('#a9adad'), srgb('#d4d6d4')), Metallic=.55, Roughness=.5), n.m)[1])(N('znc'))); mk = lambda c, r, nm: pmat(('coat', c), lambda: (lambda n: (n.p(Base_Color=n.mix(n.math('MULTIPLY', n.noise(3, 6, .7, n.coord('Object')), .5), srgb(c), srgb('#5a5750')), Roughness=r, Coat_Weight=.35, Coat_Roughness=.15), n.bump(n.noise(24, 3, .6, n.coord('Object')), .12, .01), n.m)[-1])(N(nm)))
    L = [('steel', steel_mat('#6f7577', .9), .5), ('z', Z, .22), ('e', mk('#8e3f2c', .45, 'epx'), .22), ('p', mk('#93a3a8', .28, 'pux'), .22)]; O = []; z = 0
    for i, (k, m, h) in enumerate(L): z += h/2; o = box(k, (13-i*2.6,6.2,h), (-i*1.3,0,z), m, None, .04); z += h/2; O.append((o, z)); 
    for (o, z), t in zip(O[1:], ts): p = tuple(o.location); keys(o, 'location', [(t, (p[0]-19,p[1],p[2]+1.2)), (t+.38, (p[0],p[1],p[2]+.25)), (t+.5, p)]); vis(o, [(t-20, False), (t, True)])
    return O
# ------------------------------------------------------------------ toll
TL = (4.6, 9.4, 14.2, 19.0)          # lane centres at the plaza, all +x
def landroad(t, X=(-330,520)):
    """end of the bridge on land: fields, trees, one wide road"""
    h = lambda x, y: np.clip((np.abs(y-6)-34)/70, 0, 1)*(1.2+nz(x, y, 80, 4, 3)*2.2)-.25; a, b = np.arange(X[0]-400, X[1]+900, 9.0), np.arange(-700, 701, 7.0); A, B = np.meshgrid(a, b); gridm('lr', A, B, h(A, B), ground_mat(2, .8)); r = np.random.default_rng(5); n = 9000; x, y = r.uniform(-500, 1100, n), r.uniform(-600, 600, n); k = (np.abs(y-6) > 42)&(nz(x, y, 90, 4, 2) > r.uniform(-.2, .5, n)); mangroves(np.stack([x, y, h(x, y)-.2], 1)[k], r.uniform(.8, 1.7, k.sum()), 'lt')
    box('rd', (X[1]-X[0]+700,24,.3), ((X[0]+X[1])/2,11.8,-.14), pbrm('asphalt_04', 5, '#aeb0b2', 1, .35, .02, .3, .72), None, 0); box('r2', (X[1]-X[0]+700,18,.3), ((X[0]+X[1])/2,-13,-.14), pbrm('asphalt_04', 5, '#aeb0b2', 1, .35, .02, .3, .72), None, 0); parapet(X[0]-300, X[1]+300, -1.8, concrete('#c9c6bc', 4, 1.25), None); V, Fc = [], []
    def q(a, b, y, w=.16): k = len(V); V.extend([(a,y-w/2,.02),(b,y-w/2,.02),(b,y+w/2,.02),(a,y+w/2,.02)]); Fc.append((k,k+1,k+2,k+3))
    [q(X[0]-300, X[1]+300, y) for y in (.6,23,-4.6,-21)]; [q(a, a+3.2, y) for a in np.arange(X[0]-300, X[1]+300, 10) for y in (7.0,11.8,16.6,-10,-15.5)]; mesh('ln', V, Fc, line(), None, False)
def plaza():
    """canopy, booths, booms. returns (canopy, booths, [boom pivots])"""
    cn = empty('cnp', (0,0,0)); W_ = simple('#cfd3d2', .45, name='cnw', bump=.05); box('rf', (17,29,1.1), (0,11.8,7.2), W_, cn, .15); box('rb', (17.3,29.3,.35), (0,11.8,6.75), simple('#2f5f86', .4, coat=.3, name='cnb'), cn, .05); B = empty('bth', (0,0,0)); bm = []
    for y in (2.2,7.0,11.8,16.6,21.4): [cyl('cl', (x,y,.2), (x,y,6.8), .20, W_, cn, 14, 0) for x in (-5.5,5.5)]; box('is', (16,1.15,.28), (0,y,.13), concrete('#c4b98e', 4, 1.2), B, .08); box('bo', (2.6,1.05,2.3), (.5,y,1.4), simple('#d9d7cf', .5, name='boo', bump=.05), B, .06); box('bg', (2.62,1.07,.95), (.5,y,1.75), simple('#182028', .06, coat=1, name='dgls'), B, .02); box('br', (3.1,1.5,.14), (.5,y,2.62), simple('#2f5f86', .4, name='cnb2'), B, .03)
    for y in TL:
        p = empty('bmp', (3.4,y-1.85,1.05)); box('bx', (.4,.35,1.1), (0,-.12,-.5), simple('#d8a11f', .4, name='bmx'), p, .04)
        for i in range(8): box('bm', (.07,.45,.12), (0,.25+i*.45,0), simple(('#c8281c','#e9e7e0')[i % 2], .45, name='bm%d' % (i % 2)), p, 0)
        bm.append(p)
    bake(cn); bake(B); [bake(p) for p in bm]; return cn, B, bm
def gantry(x, z=0.0, y0=-1.8, y1=25.0, parent=None):
    """free-flow gantry: lattice beam with cameras, radar and readers over every lane"""
    e = empty('gan', (x,0,z), parent); S = steel_mat('#9ba6aa'); K = simple('#1b1f23', .35, coat=.4, name='gbox'); W_ = simple('#e1e3e0', .4, name='gwh'); [box('po', (.55,.55,8.0), (dx,y,4.0), S, e, .04) for y in (y0,y1) for dx in (-.9,.9)]; [box('ch', (.28,y1-y0,.28), (dx,(y0+y1)/2,h), S, e, .02) for dx in (-.9,.9) for h in (6.6,8.0)]; n = int((y1-y0)/1.7); d = (y1-y0)/n
    for i in range(n): a, b = y0+i*d, y0+(i+1)*d; [cyl('dg', (dx,a,6.6 if i % 2 else 8.0), (dx,b,8.0 if i % 2 else 6.6), .06, S, e, 6, 0) for dx in (-.9,.9)]; cyl('dt', (-.9,a,6.6), (.9,b,6.6), .05, S, e, 6, 0)
    for y in TL:
        box('rd', (.5,1.0,.55), (-1.25,y,6.2), W_, e, .05); [(box('cm', (.75,.26,.28), (-1.35,y+dy,6.75), K, e, .03, rot=(0,.42,0)), cyl('cl', (-1.70,y+dy,6.60), (-1.76,y+dy,6.57), .09, simple('#0a1420', .04, coat=1, name='lens'), e, 14, 0)) for dy in (-1.1,1.1)]; box('fl', (.3,.5,.12), (1.2,y,6.35), glow('#dff2ff', 4), e, 0)
    bake(e); return e

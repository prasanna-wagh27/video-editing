"""Atal Setu sets, real metres. Bridge along x, sea level z = 0, +x traffic on the +y carriageway (India keeps left).
Open sea with wind waves, precast viaduct, coast with mudflat, mangroves and city, steel navigation span, container ship, flamingos."""
from tunnels import *
from cars import ell
BY, BW, DZ = 8.3, 15.4, 13.0         # carriageway centre, width, road level of the viaduct
AS_ = (-3.6, 0.0, 3.6)
def lin(n):
    for fc in fcurves(n.t):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
# ------------------------------------------------------------------ sea
def wave_png(seed=1, k0=9.0, wind=.5, N_=1024):
    """tileable height field of wind waves (random phases, Phillips-like spectrum)"""
    p = f'{CACHE}/wave_{seed}_{k0}_{wind}.exr'
    if not os.path.exists(p):
        import OpenImageIO as oiio
        q = np.random.default_rng(seed); f = np.fft.fftfreq(N_, 1/N_); kx, ky = np.meshgrid(f, f); k = np.hypot(kx, ky)+1e-6; c = (kx*math.cos(wind)+ky*math.sin(wind))/k
        P = np.exp(-(k0/k)**2)/k**3.3*(.12+.88*np.abs(c)**2.5)*np.exp(-(k/(N_*.33))**2); P[0, 0] = 0; h = np.fft.ifft2(np.sqrt(P)*(q.normal(size=(N_, N_))+1j*q.normal(size=(N_, N_)))).real; h = h/h.std(); h = h+.16*(h**2-1); h = np.clip(.5+h*.13, 0, 1).astype(np.float32)
        t = f'{p}.{os.getpid()}.exr'; o = oiio.ImageOutput.create(t); s = oiio.ImageSpec(N_, N_, 3, oiio.HALF); o.open(t, s); o.write_image(np.repeat(h[..., None], 3, 2)); o.close(); os.replace(t, p)
    return p
def sea_nodes(n, t, c, c2, chop=1.0, rough=.07, mud=.5):
    def layer(png, tile, v, rot):
        tc = n.add('TexCoord'); m = n.add('Mapping'); n.l.new(tc.outputs['Object'], m.inputs[0]); m.inputs['Scale'].default_value = (1/tile,)*3; m.inputs['Rotation'].default_value = (0,0,rot)
        for tt in (t[0]-8, t[1]+1): m.inputs['Location'].default_value = (v[0]*(tt-t[0])/tile+.13*rot, v[1]*(tt-t[0])/tile, 0); m.inputs['Location'].keyframe_insert('default_value', frame=F(tt))
        return n.tex(png, m.outputs[0], False).outputs[0]
    a = layer(wave_png(1, 9), 165, (3.2,1.0), .2); b = layer(wave_png(2, 14), 61, (-1.6,2.1), 1.1); d = layer(wave_png(3, 7), 19, (1.3,.7), 2.3); lin(n)
    cd = n.add('CameraData').outputs['View Distance']; near = lambda L: n.math('EXPONENT', n.math('DIVIDE', cd, -L))
    h = n.math('ADD', n.math('MULTIPLY', a, 2.6), n.math('ADD', n.math('MULTIPLY', b, 1.15), n.math('MULTIPLY', n.math('MULTIPLY', d, .36), near(260)))); h = n.math('MULTIPLY', h, chop)
    o = n.coord('Object'); gust = n.noise(.0024, 4, .6, n.coord('Object', (1,1.9,1), (0,0,.4))); silt = n.noise(.0011, 5, .62, n.coord('Object', (1,2.6,1), (0,0,-.3)))
    col = n.mix(n.math('MULTIPLY', n.ramp(silt, .30, .80), mud*.7), srgb(c), srgb(c2)); cap = n.math('MULTIPLY', n.math('GREATER_THAN', n.math('ADD', n.math('MULTIPLY', a, .55), n.math('MULTIPLY', b, .45)), .80), n.math('MULTIPLY', n.ramp(gust, .50, .68), n.math('GREATER_THAN', d, .45))); cap = n.math('MULTIPLY', cap, min(1, chop)*.75)
    n.p(Base_Color=n.mix(cap, col, srgb('#dfe5e4')), Roughness=n.math('ADD', n.math('ADD', rough, n.math('MULTIPLY', n.math('SUBTRACT', 1.0, near(1500)), .20)), n.math('ADD', n.math('MULTIPLY', gust, .10), n.math('MULTIPLY', cap, .5))), Specular_IOR_Level=.5)
    bp = n.add('Bump'); bp.inputs['Distance'].default_value = 1.0; n.set(bp.inputs['Height'], h); n.set(bp.inputs['Strength'], n.math('ADD', .42, n.math('MULTIPLY', near(1800), .55))); n.set(n.b.inputs['Normal'], bp.outputs[0]); return n.m
SEA = ('#26444a', '#6b7362')
def sea(t=(0,5), c=SEA[0], c2=SEA[1], chop=1.0, rough=.07, rect=(-26000,26000,-26000,26000), z=0.0, mud=.6):
    n = N('sea'); m = sea_nodes(n, t, c, c2, chop, rough, mud); x0, x1, y0, y1 = rect; return mesh('sea', [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)], [(0,1,2,3)], m, None, False)
def foam_mat(k=1.0):
    def f(): n = N('foam'); s = n.add('SeparateXYZ'); n.l.new(n.coord('UV'), s.inputs[0]); q = n.noise(.55, 6, .72, n.coord('Object')); e = n.math('MULTIPLY', n.math('SUBTRACT', 1.0, s.outputs[1]), k); a = n.ramp(n.math('ADD', q, n.math('SUBTRACT', n.math('MULTIPLY', e, .55), .55)), .30, .52); n.p(Base_Color=srgb('#e3e9e8'), Roughness=.85, Alpha=n.math('MULTIPLY', a, .85)); return n.m
    return pmat(('foam', k), f)
def foam_ring(x, y, rx, ry, w=3.0, parent=None, k=1.0, z=.05):
    V, Fc, U = [], [], []; m = 28
    for i in range(m+1): a = 2*PI*i/m; q = lambda e: tuple(np.array([x+math.copysign(abs(math.cos(a))**.5, math.cos(a))*(rx+e), y+math.copysign(abs(math.sin(a))**.5, math.sin(a))*(ry+e), z])); V += [q(-.2), q(w)]
    for i in range(m): Fc.append((2*i,2*i+1,2*i+3,2*i+2)); U += [(i/m,0),(i/m,1),((i+1)/m,1),((i+1)/m,0)]
    o = mesh('fr', V, Fc, foam_mat(k), parent, False, uv=U); o['uvok'] = 1; o.visible_shadow = False; return o
def wake(L, w0, w1, parent, k=1.0):
    """foam trail behind a hull that moves along +x of its parent"""
    n = 24; V, Fc, U = [], [], []
    for s in (-1, 1):
        b = len(V)
        for i in range(n+1): u = i/n; y = s*(w0+(w1-w0)*u); V += [(-L*u, y-s*(.5+1.5*u)*w0*.35, .06), (-L*u, y+s*(.5+2*u)*w0*.35, .06)]
        for i in range(n): q = [b+2*i,b+2*i+2,b+2*i+3,b+2*i+1]; w = [(0,.15+.8*i/n),(0,.15+.8*(i+1)/n),(0,.35+.65*(i+1)/n),(0,.35+.65*i/n)]; Fc.append(tuple(q if s < 0 else q[::-1])); U += w if s < 0 else w[::-1]
    b = len(V); V += [(0,-w0*.8,.05),(0,w0*.8,.05),(-L*.8,w0*.9,.05),(-L*.8,-w0*.9,.05)]; Fc.append((b,b+1,b+2,b+3)); U += [(0,.1),(0,.1),(0,1.0),(0,1.0)]
    o = mesh('wk', V, Fc, foam_mat(k), parent, False, uv=U); o['uvok'] = 1; o.visible_shadow = False; return o
# ------------------------------------------------------------------ clones of baked parts
_PR = {}
def clone(key, build, loc=(0,0,0), rot=0, parent=None, scale=1.0):
    """build() -> empty; baked once, then linked copies"""
    if key not in _PR: e = build(); bake(e); e.location = (0,0,-900); _PR[key] = e
    e = empty('cl', loc, parent, (0,0,rot)); e.scale = (scale,)*3
    for c in _PR[key].children_recursive:
        if c.type == 'MESH': q = c.copy(); link(q, e); q.location = c.location; q.rotation_euler = c.rotation_euler; q.matrix_parent_inverse.identity()
    return e
# ------------------------------------------------------------------ viaduct
def girder_mat(c='#b9b7af'):
    """precast segments: joint every 3.1 m, each with its own tone, rain streaks from the edge, soot"""
    def f():
        n = N('gird'); cc, r, h = scan(n, 'brushed_concrete', 5, None, 1, None, .25, 1.75); cc = n.mix(1.0, cc, srgb(c), 'MULTIPLY'); s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); u = n.math('ADD', n.math('DIVIDE', s.outputs[0], 3.125), 400.0); fr = n.math('FRACT', u); wn = n.add('TexWhiteNoise', noise_dimensions='1D'); n.set(wn.inputs['W'], n.math('FLOOR', u)); cc = n.mix(n.math('MULTIPLY', wn.outputs[0], .20), cc, srgb('#7d7a72'))
        st = n.noise(1.0, 5, .65, n.coord('Object', (1.3,1.3,.06))); cc = n.mix(n.math('MULTIPLY', n.ramp(st, .46, .70), .45), cc, srgb('#4e4a43')); j = n.math('LESS_THAN', fr, .014); cc = n.mix(n.math('MULTIPLY', j, .65), cc, srgb('#35332f')); n.p(Base_Color=cc, Roughness=.82); n.bump(h, .3, .03); return n.m
    return pmat(('gird', c), f)
def road_mat(val=.62):
    """asphalt with polished wheel tracks, patches, oil and cracks"""
    def f():
        n = N('roadm'); c, r, h = scan(n, 'asphalt_04', 5, '#b4b5b6', 1.0, None, .3, val*1.15); c2, _, _ = scan(n, 'aerial_asphalt_01', 17, '#9a9a9c', 1.0, None, .15, val*.95, False); c = n.mix(n.math('MULTIPLY', n.ramp(n.noise(.09, 4, .6, n.coord('Object')), .42, .62), .55), c, c2); s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0])
        y = n.math('ABSOLUTE', s.outputs[1]); lane = n.math('FRACT', n.math('DIVIDE', n.math('ADD', n.math('SUBTRACT', y, BY), 1.8+36.0), 3.6)); tr = n.math('ABSOLUTE', n.math('SUBTRACT', n.math('ABSOLUTE', n.math('SUBTRACT', lane, .5)), .22)); tr = n.math('SUBTRACT', 1.0, n.ramp(tr, .02, .13)); wob = n.noise(.35, 4, .6, n.coord('Object', (.08,1,1))); c = n.mix(n.math('MULTIPLY', n.math('MULTIPLY', tr, wob), .75), c, srgb('#1b1c1e')); oil = n.math('MULTIPLY', n.math('SUBTRACT', 1.0, n.ramp(n.math('ABSOLUTE', n.math('SUBTRACT', lane, .5)), .02, .09)), n.ramp(n.noise(.6, 5, .7, n.coord('Object', (.12,1,1))), .50, .70)); c = n.mix(n.math('MULTIPLY', oil, .5), c, srgb('#101113'))
        n.p(Base_Color=c, Roughness=n.math('SUBTRACT', .86, n.math('MULTIPLY', tr, .22)), Specular_IOR_Level=.4); n.bump(h, .35, .02); return n.m
    return pmat(('roadm', val), f)
def parapet(x0, x1, y, m, parent, h=1.05): prism('pp', [(-.26,0),(-.26,.09),(-.12,.40),(-.09,h),(.09,h),(.12,.40),(.26,.09),(.26,0)], -x1, -x0, m, parent, .02, (0,y,0), (0,0,PI/2))
GP_ = lambda d=2.9: [(-BW/2,-.42),(-BW/2,-.10),(BW/2,-.10),(BW/2,-.42),(BW/2-3.4,-.75),(3.5,-d),(-3.5,-d),(-BW/2+3.4,-.75)]
def road_top(e, L, x0=0.0, marks=True):
    for s in (-1, 1): box('as', (L,BW-1.0,.12), (x0+L/2,s*BY,-.05), road_mat(), e, 0); [parapet(x0, x0+L, s*BY+q*(BW/2-.30), concrete('#c9c6bc', 4, 1.25), e) for q in (-1, 1)]
    if not marks: return
    V, Fc = [], []
    def q(a, b, y, w): k = len(V); V.extend([(a,y-w/2,.016),(b,y-w/2,.016),(b,y+w/2,.016),(a,y+w/2,.016)]); Fc.append((k,k+1,k+2,k+3))
    for s in (-1, 1): [q(x0, x0+L, s*BY+u, .15) for u in (-5.6, 5.6)]; [q(a, a+3.2, s*BY+u, .15) for a in np.arange(x0+1, x0+L-3, 10) for u in (-1.8, 1.8)]
    mesh('ln', V, Fc, line(), e, False)
def pole(e, x, y, s, h=10.0, on=0.0):
    """tapered lamp post on the parapet; arm points to the road"""
    m = simple('#9aa1a6', .4, .8, name='pole'); cyl('lp', (x,y,.9), (x,y,h), .11, m, e, 8, 0, .06); tube('la', [(x,y,h-.1),(x,y-s*.7,h+.35),(x,y-s*2.2,h+.45)], .05, m, e, 1); box('lh', (.32,.95,.10), (x,y-s*2.4,h+.42), m, e, 0); box('lb', (.24,.75,.02), (x,y-s*2.4,h+.35), glow('#fff0d2', 60*on) if on else simple('#e6e6e0', .3, name='lboff'), e, 0)
def seg_build(L=50, lamps_=True, on=0.0, side=(-1,1)):
    def f():
        e = empty('seg', (0,0,0)); [prism('gd', GP_(), -L, 0, girder_mat(), e, .05, (0,s*BY,0), (0,0,PI/2)) for s in (-1,1)]; road_top(e, L)
        if lamps_: [pole(e, x, s*(BY+BW/2-.3), s, 10, on) for s in (-1,1) for x in (12.5, 37.5)]
        [box('ej', (.16,BW-1.0,.03), (.0,s*BY,.013), simple('#2a2b2d', .5, name='ej'), e, 0) for s in (-1,1)]; return e
    return f
def pier_build(h=DZ, zb=-2.5, piles=True, foam=True):
    def f():
        e = empty('pier', (0,0,0)); m = concrete('#b5b1a6', 6, 1.25, 3.2); cp = pmat(('capm',), lambda: (lambda n: (lambda c: (lambda s: (n.l.new(n.coord('Object'), s.inputs[0]), n.p(Base_Color=n.mix(n.ramp(n.math('ADD', s.outputs[2], n.math('MULTIPLY', n.noise(.8, 4, .6, n.coord('Object')), 1.4)), 1.0, 2.3), n.mix(.75, c[0], srgb('#2c2c22')), c[0]), Roughness=.8), n.bump(c[2], .4, .04), n.m)[-1])(n.add('SeparateXYZ')))(scan(n, 'brushed_concrete', 5, '#a9a598', 1, None, .3, 1.7)))(N('capm')))
        for s in (-1, 1):
            top = h-2.95-.35; prism('pr', [(-1.25,2.4),(1.25,2.4),(1.25,top-2.8),(1.6,top),(-1.6,top),(-1.25,top-2.8)], -2.5, 2.5, m, e, .25, (0,s*BY,0)); prism('ph', [(-2.5,top-2.8),(2.5,top-2.8),(3.7,top-.5),(3.7,top),(-3.7,top),(-3.7,top-.5)], -1.55, 1.55, m, e, .15, (0,s*BY,0), (0,0,PI/2)); [box('br', (.8,.8,.35), (dx,s*BY+dy,top+.17), simple('#1b1c1e', .6, name='brg'), e, 0) for dx in (-.8,.8) for dy in (-2.3,2.3)]
            box('cap', (7.6,9.2,2.3), (0,s*BY,1.45), cp, e, .15)
            if piles: [cyl('pl', (dx,s*BY+dy,zb), (dx,s*BY+dy,.5), .85, cp, e, 18, 0) for dx in (-2.4,2.4) for dy in (-3.0,3.0)]
            if foam: foam_ring(0, s*BY, 3.6, 4.4, 2.6, e, .8)
        return e
    return f
def viaduct(x0, x1, z=DZ, step=50, on=0.0, lamps_=True, piers=True, skip=()):
    for i, x in enumerate(np.arange(x0, x1-.1, step)):
        clone(('seg', on, lamps_), seg_build(step, lamps_, on), (x,0,z))
        if piers and i not in skip: clone(('pier', z), pier_build(z), (x,0,0))
LN = {1: [(BY+q) for q in AS_], -1: [-(BY+q) for q in AS_]}
def flow_cars(n, a, b, x=(-200, 600), v=27.0, z=DZ, seed=3, lamp=0.0, clear=None, sides=(-1,1), kinds=('suv','hatch','sedan'), trucks=0):
    """x = where the cars are half way through the shot; no two share a slot in a lane"""
    r = np.random.default_rng(seed); used = {}
    for i in range(n):
        s = sides[i % len(sides)]; l = int(r.integers(0, 3)); vv = v*(1.06,1.0,.9)[l]; xm = r.uniform(*x); xa = xm-s*vv*(b-a)/2
        if any(abs(xa-q) < 17 for q in used.get((s, l), [])) or (clear and s == clear[2] and clear[0] < xa < clear[1]): continue
        used.setdefault((s, l), []).append(xa); y = LN[s][l]; roll(car(COL[r.integers(0, 8)], kinds[r.integers(0, len(kinds))], lamp=lamp), [(a-.2, (xa-s*vv*.2, y, z+.02), 0 if s > 0 else PI), (b+.2, (xa+s*vv*(b-a+.2), y, z+.02), 0 if s > 0 else PI)])
def drive(col, kind, a, b, x0, lane, v, z=DZ, s=1, lamp=0.0): c = car(col, kind, lamp=lamp); y = LN[s][lane]; roll(c, [(a-.2, (x0-s*v*.2,y,z+.02), 0 if s > 0 else PI), (b+.2, (x0+s*v*(b-a+.2),y,z+.02), 0 if s > 0 else PI)]); return c
# ------------------------------------------------------------------ coast
def ground_mat(k=0, sc=1.0):
    """wet mud below 1.3 m, muted grass and bare soil above"""
    def f():
        n = N('gnd'); s = n.add('SeparateXYZ'); n.l.new(n.add('NewGeometry').outputs['Position'], s.inputs[0]); s = type('Z', (), dict(outputs=[0, 0, n.math('ADD', s.outputs[2], 3.0 if k == 2 else 0.0)])); o = n.coord('Object'); nz_ = n.noise(.03/sc, 6, .65, o)
        m, mr, mh = scan(n, 'brown_mud_03', 14*sc, '#aca89e', .95, None, .3, 1.7); m2, _, _ = scan(n, 'aerial_beach_01', 60*sc, '#9a978c', 1, None, .3, 1.25, False); m = n.mix(n.ramp(n.noise(.018/sc, 5, .6, n.coord('Object', (1,2.2,1))), .30, .75), m, m2)
        g, _, gh = scan(n, 'leafy_grass', 11*sc, '#c3c095', .9, None, .60, 1.15); g2, _, _ = scan(n, 'sparse_grass', 17*sc, '#d2c8a6', 1, None, .6, 1.7, False); g3, _, _ = scan(n, 'dirt_aerial_02', 38*sc, '#b8a48c', .9, None, .55, 1.15, False); g = n.mix(n.ramp(nz_, .36, .56), g, g2); g = n.mix(n.ramp(n.noise(.012/sc, 6, .68, o), .52, .64), g, g3)
        k_ = n.ramp(n.math('ADD', n.math('MULTIPLY', s.outputs[2], .25), n.math('MULTIPLY', n.math('SUBTRACT', nz_, .5), .5)), .22, .42); wet = n.ramp(n.math('ADD', s.outputs[2], n.math('MULTIPLY', n.math('SUBTRACT', nz_, .5), 1.6)), .05, .75); n.p(Base_Color=n.mix(k_, n.mix(wet, n.mix(.55, m, srgb('#1d1a17')), m), g), Roughness=n.mix(k_, n.math('ADD', .16, n.math('MULTIPLY', wet, .5)), (.95,.95,.95,1)), Specular_IOR_Level=.4); n.bump(n.mix(k_, mh, gh), .8, .35*sc); return n.m
    return pmat(('gnd', k, sc), f)
def ch(x, y):
    """Mumbai side: land at x < -300, tidal flat to about x = 350"""
    sh = -300+nz(y, y*0, 900, 4, 3)*170+nz(x, y, 160, 5, 4)*46; d = sh-x
    return np.interp(d, [-800, -620, -60, 0, 60, 260, 4000], [-4.5, -1.0, .75, 1.3, 3.0, 5.0, 9.0])+nz(x, y, 70, 5, 5)*np.interp(d, [-620, -300, 0, 80], [.25, .55, .5, 1.1])
def mangroves(P, S, name='mg'): return scatter(name, [tree_proto(70+i, 6.5, 2600, .30, True, leafmat('#3b4527', '#747b4c', 3)) for i in range(5)], P, S, seed=4)
def city_protos():
    O = []; q = np.random.default_rng(4)
    for i in range(12):
        w, d, h = q.uniform(16, 30), q.uniform(14, 24), (22,30,38,48,60,72,24,34,90,120,18,15)[i]; e = empty('bp', (0,0,-950)); m = wall(('#c2bbad','#b1aca3','#a8a39b','#c9c1b0')[i % 4], .0, (3.4,3.2), '#3a444c'); cc = concrete('#b5b0a5', 6, 1.1); box('b', (w,d,h), (0,0,h/2), m, e, 0); box('c', (w*.35,d+3.0,h-2), (w*.2,0,(h-2)/2), m, e, 0); box('t', (w+.6,d+.6,1.1), (0,0,h), cc, e, 0); box('l', (5,5,4), (w*.15,0,h+2), cc, e, 0); [cyl('k', (x,3,h+.5), (x,3,h+2.8), 1.1, simple('#22262a', .6, name='tank'), e, 10, 0) for x in (-w*.3,-w*.18)]; bake(e); o = [c for c in e.children][0]; o.parent = None; o.location = (0,0,-950); O.append(o)
    return O
def coast(trees=1.0, city=True, x0=-2600, y_=2600, fine=9.0, near=None):
    a, b = np.arange(x0, 520, fine), np.arange(-y_, y_+1, fine); X, Y = np.meshgrid(a, b); Z, = cached(('coast', x0, y_, fine, 5), lambda: [ch(X, Y).astype(np.float32)]); gridm('cst', X, Y, Z, ground_mat())
    r = np.random.default_rng(7); n = int(230000*trees); x, y = r.uniform(-1100, -200, n), r.uniform(-y_, y_, n); h = ch(x, y); k = (h > .9)&(np.abs(y) > 26)&(nz(x, y, 120, 4, 8)+np.interp(h, [.9,1.6,4.0,5.5], [.9,.95,.35,-.15]) > r.uniform(-.15, .45, n)); mangroves(np.stack([x, y, h-.3], 1)[k], r.uniform(.34, .86, k.sum()))
    if city:
        n = 5200; x, y = r.uniform(x0, -760, n), r.uniform(-y_, y_, n); g = 46; x, y = np.round(x/g)*g+r.uniform(-7, 7, n), np.round(y/g)*g+r.uniform(-7, 7, n); _, u = np.unique(np.stack([np.round(x/g), np.round(y/g)], 1), axis=0, return_index=True); x, y = x[u], y[u]; k = (np.abs(y) > 45)&(nz(x, y, 300, 3, 6) > -.25)&(x < -800+nz(x, y, 200, 3, 2)*120); x, y = x[k], y[k]; m = len(x); ix = r.choice(12, m, p=np.array([14,13,10,8,5,3,14,10,1.5,.8,12,12])/103.3); scatter('city', city_protos(), np.stack([x, y, ch(x, y)-.5], 1), r.uniform(.85, 1.15, m), R=r.integers(0, 4, m)*PI/2+r.normal(0, .06, m), idx=ix)
    clone(('aprch',), lambda: approach(x0), (0,0,0))
def approach(x0):
    e = empty('ap', (0,0,0)); L = -400-x0; return e
def far_hills(x0=7600, seed=5, H=210, side=1, y_=9000, trees=True, col='#8f9673'):
    """Raigad side: flat shore, then hills"""
    a, b = np.arange(0, 5200, 40.0), np.arange(-y_, y_+1, 60.0); A, B = np.meshgrid(a, b); Z = np.interp(A, [0, 60, 900, 2600, 5200], [-3, 3, 8, 90, 150])+np.clip((A-700)/1600, 0, 1)*(np.maximum(0, nz(A, B, 2100, 5, seed)+.25)*H*1.5+nz(A, B, 420, 5, seed+1)*34); m = pmat(('hills', col), lambda: (lambda n: (lambda c, d: (n.p(Base_Color=n.mix(n.ramp(n.noise(.004, 6, .65, n.coord('Object')), .42, .62), c[0], d[0]), Roughness=.95), n.m)[1])(scan(n, 'forrest_ground_01', 130, col, .9, None, .6, .8), scan(n, 'dirt_aerial_02', 210, '#a8967c', .9, None, .6, .8, False)))(N('hills'))); return gridm('hl', A*side+x0, B, Z, m)
def boat(loc, yaw, a, b, v=4.0, s=1.0, seed=1):
    """small wooden fishing boat with its wake"""
    q = np.random.default_rng(seed); c = ('#2f5f7c','#7c3a2c','#c9c0ac','#3f6a55')[seed % 4]
    def f():
        e = empty('bt', (0,0,0)); V, Fc = [], []; S = [(-6.5,1.1,1.5,-.5),(-5,1.6,1.5,-.8),(-1,1.95,1.45,-.9),(3,1.6,1.7,-.8),(5.6,.8,2.2,-.5),(7.2,.06,2.8,.3)]
        for x, w, zt, zb in S: V += [(x,-w,zt),(x,-w*.8,zt*.3),(x,0,zb),(x,w*.8,zt*.3),(x,w,zt),(x,w*.86,zt),(x,w*.7,.5),(x,-w*.7,.5),(x,-w*.86,zt)]
        for i in range(5): Fc += [(i*9+j, i*9+(j+1) % 9, (i+1)*9+(j+1) % 9, (i+1)*9+j) for j in range(9)]
        mesh('h', V, Fc+[tuple(range(9))], pbrm('rusty_metal_02', 3, c, 1, .2, .02, .5, 1.3), e, True, angle=40); box('cb', (2.6,2.0,1.7), (-3.4,0,1.7), simple('#cfc8b6', .6, name='bcb', bump=.1), e, .05); box('rf', (3.2,2.6,.12), (-3.4,0,2.6), simple('#34607a', .6, name='brf'), e, .02); cyl('ms', (1.5,0,.5), (1.5,0,5.2), .06, simple('#5b4a3a', .8, name='mst'), e, 8, 0); wake(46, 1.7, 10, e); return e
    e = clone(('boat', c), f, loc, yaw, None, s); d = Vector((math.cos(yaw), math.sin(yaw), 0)); p = Vector(loc); keys(e, 'location', [(a-.2, tuple(p-d*v*.2)), (b+.2, tuple(p+d*v*(b-a+.2)))], True); return e
# ------------------------------------------------------------------ steel navigation span
NZ = 31.0
def steel_mat(c='#8d989c', rust=.0):
    """painted steel: plate seams every 6 m, dull patches, a little rust along the welds"""
    def f():
        n = N('stl'); o = n.coord('Object'); c0, r, h = scan(n, 'blue_metal_plate', 6, None, 1, None, .0, 1.9); s = n.add('SeparateXYZ'); n.l.new(o, s.inputs[0]); cc = n.mix(.35, srgb(c), n.mix(1.0, srgb(c), c0, 'MULTIPLY')); j = n.math('LESS_THAN', n.math('FRACT', n.math('ADD', n.math('DIVIDE', s.outputs[0], 6.0), 400.0)), .010); cc = n.mix(n.math('MULTIPLY', n.ramp(n.noise(1.0, 5, .65, n.coord('Object', (1.1,1.1,.05))), .5, .72), .35), cc, srgb('#565a58')); cc = n.mix(n.math('MULTIPLY', j, .55), cc, srgb('#4a4f52')); rr = n.math('MULTIPLY', n.ramp(n.noise(.9, 7, .75, o), .60, .68), .55 if rust == 0 else rust); cc = n.mix(rr, cc, srgb('#6e4325')); n.p(Base_Color=cc, Roughness=n.math('ADD', .36, n.math('MULTIPLY', rr, .4)), Metallic=0.0, Coat_Weight=.15); n.bump(h, .15, .02); return n.m
    return pmat(('stl', c, rust), f)
def haunch(L, d0=4.6, d1=7.6, n=28):
    x = np.linspace(-L/2, L/2, n+1); return x, d0+(d1-d0)*np.abs(2*x/L)**2.2
def nav_girder(L=180, parent=None, m=None, sides=(-1,1), top=True, d0=4.6, d1=7.6):
    e = empty('nav', (0,0,0), parent); m = m or steel_mat()
    for s in sides:
        x, d = haunch(L, d0, d1); V, Fc = [], []; k = 8
        for xx, dd in zip(x, d): V += [(xx, s*BY+a, b) for a, b in ((-BW/2,-.40),(-BW/2,-.10),(BW/2,-.10),(BW/2,-.40),(3.9,-.62),(3.0,-dd),(-3.0,-dd),(-3.9,-.62))]
        for i in range(len(x)-1): Fc += [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for j in range(k)]
        mesh('ng', V, Fc+[tuple(range(k)), tuple(range((len(x)-1)*k, len(x)*k))], m, e, True, angle=30); [prism('rb', [(3.95,-.6),(BW/2-.1,-.42),(3.75,-1.5)], xx-.05, xx+.05, m, e, 0, (0,s*BY,0), (0,0,PI/2 if q > 0 else -PI/2)) for xx in np.arange(-L/2+3, L/2, 4.5) for q in (-1,1)]
    if top: road_top(e, L, -L/2)
    return e
def nav(L=180, on=0.0, n=4, girder=True, spans=True):
    """main span centred on x = 0, side spans of 90 m on tall piers"""
    if girder: clone(('navg', L), lambda: nav_girder(L), (0,0,NZ))
    if spans:
        for s in (-1, 1):
            for i in range(n):
                xc = s*(L/2+45+i*90); clone(('navs',), lambda: nav_girder(90, d0=5.2, d1=7.6), (xc,0,NZ)); clone(('npier',), pier_tall, (s*(L/2+i*90),0,0))
def pier_tall():
    e = empty('np', (0,0,0)); m = concrete('#b5b1a6', 6, 1.25, 4.0); top = NZ-7.6-.4
    for s in (-1, 1):
        prism('pr', [(-1.9,2.6),(1.9,2.6),(1.7,top-3),(2.2,top),(-2.2,top),(-1.7,top-3)], -3.0, 3.0, m, e, .3, (0,s*BY,0)); prism('ph', [(-3,top-3),(3,top-3),(4.2,top-.6),(4.2,top),(-4.2,top),(-4.2,top-.6)], -2.2, 2.2, m, e, .2, (0,s*BY,0), (0,0,PI/2)); box('bg', (2,5,.5), (0,s*BY,top+.2), simple('#1b1c1e', .6, name='brg'), e, 0); box('cp', (12,14.5,3.0), (0,s*BY,1.4), concrete('#8d897c', 6, 1.0), e, .3); foam_ring(0, s*BY, 5.8, 7.0, 3.4, e, .8)
    return e
# ------------------------------------------------------------------ container ship, bow +x, waterline z = 0
def ship_build(L=172, W=26, hull='#22394f', seed=2, air=1.0):
    def f():
        e = empty('ship', (0,0,0)); k = L/2; S = [(-k,.50,9,2.0),(-k+4,.80,9,-1),(-k+18,.98,9,-6),(-k*.5,1.0,9,-7),(k*.55,1.0,9,-7),(k*.78,.80,9.6,-7),(k*.92,.42,10.8,-7),(k*.985,.14,12,-4),(k*1.03,.02,12.8,6)]; V, Fc = [], []; n = 9
        for x, w, zt, zb in S: h = W/2*w; V += [(x,-h,zt),(x,-h*.99,3.5),(x,-h*(.96 if w > .9 else .72),.0),(x,-h*(.9 if w > .9 else .4),zb*.7),(x,0,zb),(x,h*(.9 if w > .9 else .4),zb*.7),(x,h*(.96 if w > .9 else .72),.0),(x,h*.99,3.5),(x,h,zt)]
        for i in range(len(S)-1): Fc += [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for j in range(n-1)]+[(i*n+n-1, i*n, (i+1)*n, (i+1)*n+n-1)]
        def hm():
            q = N('hull'); s = q.add('SeparateXYZ'); q.l.new(q.coord('Object'), s.inputs[0]); st = q.noise(1, 6, .7, q.coord('Object', (.5,.5,.03))); ru, _, _ = scan(q, 'rust_coarse_01', 9, '#a5735a', .8, None, .7, 1.0); c = q.mix(q.math('MULTIPLY', q.ramp(st, .55, .74), .75), srgb(hull), ru); lo = q.math('LESS_THAN', s.outputs[2], 1.6); c = q.mix(lo, c, q.mix(.4, srgb('#5a2520'), ru)); c = q.mix(q.math('MULTIPLY', q.math('LESS_THAN', q.math('ABSOLUTE', q.math('SUBTRACT', s.outputs[2], 1.75)), .12), .8), c, srgb('#c9c5ba')); q.p(Base_Color=c, Roughness=.5); q.bump(q.noise(.3, 3, .5, q.coord('Object', (1,1,.4))), .15, .2); return q.m
        mesh('hl', V, Fc+[tuple(range(n))], pmat(('hull', hull), hm), e, True, angle=30); r = np.random.default_rng(seed); cols = ['#7e2b22','#2b4f74','#8f8a80','#a5652a','#365e4a','#b5aea0','#5b2f3c','#3b4a58']; cm = [cont_mat(c) for c in cols]
        nx = int((L-46)/12.6); ny = int(W/2.55)-0
        for i in range(nx):
            x = -k+34+i*12.6; mx = 4 if .1 < i/nx < .85 else 3
            for j in range(ny):
                y = (j-(ny-1)/2)*2.52; hh = max(1, mx-int(r.integers(0, 2 if air < 1 else 3) == 0))
                if x > k*.72 and abs(y) > W*.36: continue
                for z in range(hh): box('c', (12.15,2.42,2.55), (x,y,10.6+z*2.62), cm[r.integers(0, 8)], e, 0)
        w = simple('#d8d6cd', .5, name='sup', bump=.1); box('s1', (11,W*.92,13), (-k+15,0,15.5), w, e, .1); box('s2', (8,W*1.04,2.8), (-k+16,0,23.2), w, e, .1); box('sg', (.1,W*.95,1.3), (-k+20.06,0,23.5), simple('#101820', .06, coat=1, name='dgls'), e, 0); [box('sw', (.1,W*.8,1.0), (-k+20.55,0,12.5+i*2.9), simple('#101820', .1, coat=1, name='dgls'), e, 0) for i in range(3)]; prism('fn', [(-3,0),(3,0),(2.4,6),(-2,6)], -2.6, 2.6, simple('#5b2520', .5, name='fun'), e, .3, (-k+8,0,21)); cyl('mt', (-k+16,0,24.6), (-k+16,0,25.9), .22, w, e, 8, 0); cyl('mf', (k*.93,0,11), (k*.93,0,20), .25, w, e, 8, 0); wake(L*1.5, W*.42, W*1.2, e, .7).location = (-k+6,0,0); foam_ring(0, 0, k*.985, W*.46, 2.2, e, .8); return e
    return f
def cont_mat(c):
    def f(): n = N('cont'); s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); a, r, h = scan(n, 'rusty_metal_02', 7, None, 1, None, .7, 1.25); w = n.math('SINE', n.math('MULTIPLY', n.math('ADD', s.outputs[0], s.outputs[1]), 20.0)); q = n.math('LESS_THAN', n.noise(.4, 4, .6, n.coord('Object')), .40); cc = n.mix(n.math('MULTIPLY', q, .35), srgb(c), a); n.p(Base_Color=n.mix(n.math('MULTIPLY', n.noise(.25, 5, .6, n.coord('Object')), .35), cc, srgb('#4c4a46')), Roughness=.6); n.bump(w, .5, .05); return n.m
    return pmat(('cont', c), f)
def ship(a, b, p0, yaw, v, **k):
    e = clone(('ship',)+tuple(sorted(k.items())), ship_build(**k), p0, yaw); d = Vector((math.cos(yaw), math.sin(yaw), 0)); p = Vector(p0); keys(e, 'location', [(a-.2, tuple(p-d*v*.2)), (b+.2, tuple(p+d*v*(b-a+.2)))], True); return e
# ------------------------------------------------------------------ flamingos, about 1.5 m tall, facing +x
def feather(c, c2, k=0):
    def f(): n = N('fea'); r = n.add('ObjectInfo').outputs['Random']; q = n.noise(9, 5, .7, n.coord('Object', (.35,1,1))); c_ = n.mix(n.math('MULTIPLY', q, .8), srgb(c), srgb(c2)); n.p(Base_Color=n.mix(n.math('MULTIPLY', r, .45), c_, srgb('#efe3dc')), Roughness=.75, Specular_IOR_Level=.2, Sheen_Weight=.3); n.bump(q, .4, .01); return n.m
    return pmat(('fea', c, c2, k), f)
def bird_build(pose='up', wings=True):
    def f():
        e = empty('bird', (0,0,0)); B = feather('#e8b8b0', '#dd8f87'); Wm = feather('#d9766f', '#c45a58', 1); K = simple('#1a1516', .5, name='bblk'); P_ = simple('#d98d8f', .5, name='bleg'); fly = pose == 'fly'
        ell('bd', (0,0,1.02), (.31,.15,.17), B, e, 16, (0,-.10 if not fly else 0,0)); ell('tl', (-.30,0,.98), (.15,.07,.06), B, e, 12, (0,.25,0))
        if not fly: [ell('wg', (-.05,s*.115,1.05), (.31,.055,.13), Wm, e, 14, (0,.14,0)) for s in (-1,1)]; ell('wt', (-.33,0,.985), (.13,.06,.035), K, e, 10, (0,.3,0))
        nk = dict(up=[(.24,0,1.06),(.40,0,1.13),(.42,0,1.30),(.33,0,1.46),(.36,0,1.62),(.46,0,1.67)], look=[(.24,0,1.06),(.42,0,1.10),(.47,0,1.28),(.42,0,1.48),(.44,0,1.66),(.53,0,1.70)], feed=[(.24,0,1.02),(.42,0,1.00),(.54,0,.80),(.52,0,.50),(.56,0,.26),(.55,0,.18)], rest=[(.22,0,1.06),(.36,0,1.10),(.34,0,1.26),(.16,.04,1.28),(.05,.08,1.24)], fly=[(.26,0,1.03),(.5,0,1.07),(.8,0,1.05),(1.05,0,1.06)])[pose]; tube('nk', nk, .036, B, e, 3); h = Vector(nk[-1])
        if pose != 'rest':
            d = -1 if pose == 'feed' else 1; ell('hd', tuple(h+Vector((.03,0,0))), (.065,.040,.043), B, e, 12); dn = Vector((.0,0,-1)) if pose != 'feed' else Vector((-1,0,.1)); a0 = h+Vector((.075,0,-.005)) if pose != 'feed' else h+Vector((.03,0,-.05)); a1 = a0+(Vector((.065,0,-.02)) if pose != 'feed' else Vector((-.01,0,-.07))); a2 = a1+dn*.06; tube('bk', [tuple(a0), tuple(a1), tuple((a1+a2)/2)], .017, simple('#e7c4b4', .4, name='bbk'), e, 2); tube('bt', [tuple((a1+a2)/2), tuple(a2)], .014, K, e, 2)
        if fly: [cyl('lg', (-.25,s*.035,.98), (-1.05,s*.03,1.0), .013, P_, e, 6, 0) for s in (-1,1)]
        else:
            for s in ((-1,1) if pose != 'rest' else (1,)): tube('lg', [(-.02,s*.05,.90),(-.06,s*.05,.48),(.0,s*.05,.0)], .013, P_, e, 1, False); ell('kn', (-.06,s*.05,.48), (.02,.02,.026), P_, e, 8); prism('ft', [(-.03,0),(.11,0),(.02,.02)], s*.05-.035, s*.05+.035, P_, e, 0)
        return e
    return f
def flock(P, R=None, S=None, seed=3, name='flk'):
    r = np.random.default_rng(seed); O = []
    for p in ('up','feed','look','rest','feed'):
        e = bird_build(p)(); bake(e); o = e.children[0]; o.parent = None; o.location = (0,0,-990); O.append(o)
    n = len(P); return scatter(name, O, P, r.uniform(.85, 1.12, n) if S is None else S, R=r.uniform(0, 6.28, n) if R is None else R, idx=r.choice(5, n, p=(.28,.26,.22,.06,.18)), seed=seed)
def wing_mesh(s):
    B = feather('#e39a93', '#d9716c', 2); K = simple('#1a1516', .55, name='bblk2'); mk = lambda nm, V, m: mesh(nm, V, [(0,1,2,3)], m, None, False)
    a = [(.16,0,0),(.20,s*.40,0),(-.16,s*.40,0),(-.16,0,0)]; ab = [(-.10,0,-.004),(-.10,s*.40,-.004),(-.24,s*.38,-.004),(-.22,0,-.004)]; b = [(.20,0,0),(.05,s*.46,0),(-.10,s*.40,0),(-.16,0,0)]; bb = [(.10,s*.30,-.004),(-.02,s*.58,-.004),(-.26,s*.34,-.004),(-.24,0,-.004)]; return a, ab, b, bb, B, K
def flying(p0, p1, t0, t1, hz=2.6, ph=0.0, s=1.0, start=None):
    """one bird from p0 to p1 with beating two-part wings"""
    e = empty('fly', p0); d = Vector(p1)-Vector(p0); yaw = math.atan2(d.y, d.x); e.rotation_euler = (0,-math.atan2(d.z, math.hypot(d.x, d.y))*.55,yaw); e.scale = (s,)*3; clone(('bird','fly'), bird_build('fly'), (0,0,-1.03), 0, e)
    keys(e, 'location', [(t0, tuple(p0)), (t0+(t1-t0)*.25, tuple(Vector(p0)+d*.17)), (t1, tuple(p1))])
    for q in (-1, 1):
        a, ab, b, bb, B, K = wing_mesh(q); i = empty('w1', (.02,q*.10,.10), e); mesh('a', a, [(0,1,2,3)], B, i, False); mesh('ab', ab, [(0,1,2,3)], K, i, False); o = empty('w2', (0,q*.40,0), i); mesh('b', b, [(0,1,2,3)], B, o, False); mesh('bb', bb, [(0,1,2,3)], K, o, False)
        for f in range(int(F(t0))-1, int(F(t1))+2, 2): w = 2*PI*hz*(f/30)+ph; i.rotation_euler = (q*(.15+.62*math.sin(w)),0,0); i.keyframe_insert('rotation_euler', frame=f); o.rotation_euler = (q*(-.12+.55*math.sin(w-.9)),0,0); o.keyframe_insert('rotation_euler', frame=f)
    return e
def mudflat(R=130, seed=3, step=.7, c=(0,0)):
    """rippled wet mud with shallow pools; sea level z = 0"""
    a = np.arange(-R, R+step, step); X, Y = np.meshgrid(a+c[0], a+c[1]); Z = nz(X, Y, 26, 5, seed)*.20+nz(X, Y, 4.5, 4, seed+1)*.055+.16; gridm('mf', X, Y, Z, ground_mat(1, .32)); return lambda x, y: nz(x, y, 26, 5, seed)*.20+nz(x, y, 4.5, 4, seed+1)*.055+.16

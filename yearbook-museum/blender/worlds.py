"""the places behind the photos. DUR[0] = length of the shot in seconds"""
from anim import *
R_ = lambda s: np.random.default_rng(s)
def petal(L, W, curl=.5, n=9, k=5, tip=1.0, wave=0.0):
    """a flower petal along +y, base at the origin, bending down towards the tip"""
    V = []; uv = []
    for i in range(n):
        t = i/(n-1); w = W*math.sin(PI*min(1, t*.86+.10))**.8*(1-.25*t*tip)
        for j in range(k): u = j/(k-1)*2-1; V.append((u*w, L*t, L*(.35*t-curl*t*t)+w*.35*u*u+wave*math.sin(t*14+u*3)*abs(u)*w)); uv.append((u*.5+.5, t))
    F = [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(n-1) for j in range(k-1)]; return V, F, [uv[q] for f in F for q in f]
def petalmat(edge, core, name):
    N = Nodes(name); s = N.n('SeparateXYZ'); N.l(N.coord('UV'), s.inputs[0]); a = N.n('Math', operation='SUBTRACT'); N.l(s.outputs[0], a.inputs[0]); a.inputs[1].default_value = .5; b = N.n('Math', operation='ABSOLUTE'); N.l(a.outputs[0], b.inputs[0]); c = N.n('Math', operation='MAXIMUM'); N.l(b.outputs[0], c.inputs[0]); d = N.n('Math', operation='MULTIPLY'); N.l(s.outputs[1], d.inputs[0]); d.inputs[1].default_value = .48; N.l(d.outputs[0], c.inputs[1]); N.set(Base_Color=N.mix(N.ramp(c.outputs[0], .30, .49), srgb(core), srgb(edge)), Roughness=.42, Subsurface_Weight=.15, Subsurface_Radius=(.05,.02,.02), Subsurface_Scale=.05); return N.m
def heart2(n=48): return [(16*math.sin(t)**3/17, (13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/17) for t in np.linspace(0, 2*PI, n, endpoint=False)]
def heart3(size=1.0, m=None, depth=.42):
    """puffy heart, faces -y"""
    H = np.array(heart2(64)); V, F = [], []; rings = 10; c = np.array([0, .12])
    for sgn in (-1, 1):
        b = len(V)
        for i in range(rings+1): q = i/rings; s = math.cos(q*PI/2); d = depth*math.sin(q*PI/2)**.8; V += [((c[0]+(x-c[0])*s)*size, sgn*d*size, (c[1]+(z-c[1])*s)*size) for x, z in H]
        F += [(b+i*64+j, b+i*64+(j+1) % 64, b+(i+1)*64+(j+1) % 64, b+(i+1)*64+j) for i in range(rings) for j in range(64)]
    o = mesh('heart', V, F, m, smooth=True); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002*size); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth(); return o
def giftheart(size, loc):
    """the heart with a ribbon: pink heart, golden ribbon and bow"""
    e = link(D.objects.new('gift', None)); pink = plain('#f2487f', .22, 0, .10, Coat_Weight=.8); yel = plain('#ffc83a', .28, 0, .10, Coat_Weight=.5); P = [heart3(size, pink)]
    H = heart2(64); w = .13
    band = []
    for k in range(65):   # vertical ribbon hugs the heart's section at x = 0
        a = k/64*2*PI; top, bot = H[0][1], -1.0; zc, hz = (top+bot)/2, (top-bot)/2; z = zc+hz*math.cos(a); q = abs((z-.12)/((top if z > .12 else -bot)-(.12 if z > .12 else -.12))); y = .42*max(0, 1-min(1, q)**2)**.42+.014; band.append((y*math.copysign(1, math.sin(a)), z*1.012))
    HZ = np.array(H); hw = lambda z: min(w, .96*max([.004]+[abs(x) for x, q in HZ if abs(q-z) < .045 and q < 0])) if z < -.5 else w
    V = [(s*hw(z)*size, y*size, max(z, -.90)*size) for y, z in band for s in (-1, 1)]; P.append(mesh('rib', V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(64)], yel, smooth=True))
    for s in (-1, 1):   # bow
        V = [((s*(.03+.46*math.sin(t)*(1 if True else 0))+0)*size, (-.45-.13*math.sin(2*t)+v*0)*size, (.36+.17*math.sin(t)*.9+.20*math.cos(t)*math.sin(t)*1.6+v)*size) for t in np.linspace(0, PI, 24) for v in (-.075, .075)]; P.append(mesh('bow', V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(23)], yel, smooth=True)); P[-1].modifiers.new('s', 'SOLIDIFY').thickness = .02*size
        V = [((s*(.04+.26*t)+v)*size, (-.45-.04*math.sin(t*5))*size, (.34-.42*t)*size) for t in np.linspace(0, 1, 12) for v in (-.07, .07)]; P.append(mesh('tail', V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(11)], yel, smooth=True)); P[-1].modifiers.new('s', 'SOLIDIFY').thickness = .02*size
    k = mesh('knot', *ico(.10*size, 2), yel, smooth=True); k.location = (0, -.47*size, .36*size); k.scale = (1, .8, 1.1); P.append(k)
    for o in P: o.parent = e
    e.location = loc; return e
# =============================================================== birthday table
def w_cake():
    T = DUR[0]; world('warm_restaurant_night', .8, 2.3, .5); r = R_(5); lathe([(0,-.05),(.98,-.05),(1.0,-.04),(1.0,-.008),(.992,0),(0,0)], (0,.05,0), scan('wood_table_worn', 1.3, '#cdb8a2', .7, .38, coat=.25, val=1.15), 128)
    dots([(r.uniform(-1.6, 1.6), 3.0+r.uniform(-.3, .3), z+.05*math.sin(x*4)) for z in np.linspace(.3, 2.2, 6) for x in np.linspace(-1.6, 1.6, 9)], .010, '#ffcf8a', 26, sub=1)
    for k, (x, y, sc, a) in {'strawberry_chocolate': (-.42, .52, 1, .4), 'carrot': (.45, .60, 1, 2.0)}.items(): put(scans('carved_wooden_plate')[0], (x, y, 0), 1.25); put(scans(k)[0], (x, y, .03), sc, (0, 0, a))
    cream = plain('#f7e8da', .42, real=('white_rough_plaster', .16, .16), Subsurface_Weight=.35, Subsurface_Radius=(1.0,.6,.4), Subsurface_Scale=.012); board = plain('#c9c6c8', .22, .8); lathe([(0,0),(.225,0),(.23,.004),(.23,.01),(.225,.013),(0,.013)], (0,0,0), board, 96)
    lathe([(.165,.012),(.168,.02),(.168,.105),(.165,.116),(.156,.123),(.14,.125),(0,.125)], (0,0,0), cream, 96)
    P = plain('#fff4ee', .12, .1, Coat_Weight=1); V, F = ico(1, 2); pts = [(r.uniform(.05,.155), r.uniform(0, 2*PI)) for _ in range(60)]; many('pearl', V, F, [TRS((q*math.cos(a), q*math.sin(a), .127), r.uniform(.0022,.0045)) for q, a in pts]+[TRS((.168*math.cos(a), .168*math.sin(a), z), r.uniform(.002,.0042)) for a, z in zip(r.uniform(0, 2*PI, 90), r.uniform(.02,.1, 90)**1.0)], P)
    many('goldleaf', V, F, [TRS((q*math.cos(a), q*math.sin(a), .1262), (.004,.003,.0015)) for q, a in zip(r.uniform(.06,.15,22), r.uniform(0,2*PI,22))], gold('#f0c050', .2))
    pv, pf, _ = petal(.075, .028, .25); 
    for a0 in (-2.2, -1.15, -.35): many('icing', pv, pf, [TRS((.172*math.cos(a0), .172*math.sin(a0), .055), (1,1,1), np.array(Matrix.Rotation(a0+PI/2, 3, 'Z') @ Matrix.Rotation(PI/2-.12, 3, 'X') @ Matrix.Rotation(b, 3, 'Z'))) for b in np.linspace(-1.1, 1.1, 5)], plain('#f3cfc3', .45, real=('white_rough_plaster', .10, .14), Subsurface_Weight=.3, Subsurface_Scale=.006))
    pink = plain('#b8124a', .35, real=None); s = 'Pratiksha turns 26'; span = 2.2
    for i, c in enumerate(s):
        if c != ' ': a = -PI/2+span*((i+.5)/len(s)-.5); text(c, .050, (.199*math.cos(a), .199*math.sin(a), .0142), (0, 0, a+PI/2), pink, 'Cormorant-600', .0004)
    # the lily opens
    lm = petalmat('#f7c9d8', '#b30d50', 'lily'); e = link(D.objects.new('lily', None)); e.location = (.0, .0, .127); e.rotation_euler = (math.radians(12), 0, .3)
    for i in range(6):
        pv, pf, uv = petal(.150 if i % 2 else .145, .034 if i % 2 else .027, .52, 13, 7, wave=.05); o = mesh('petal', pv, pf, lm, uv, True); o.parent = e; o.rotation_mode = 'ZXY'; az = i*PI/3; bake(o, 'rotation_euler', lambda t, az=az, i=i: np.array([math.radians(78-(56 if i % 2 else 62)*float(ease((t-.1-.04*i)/2.2))), 0, az]))
    for i in range(6): a = i*PI/3+.5; q = [(math.cos(a)*.05*t**1.4, math.sin(a)*.05*t**1.4, .10*t) for t in np.linspace(0, 1, 8)]; o = curve_obj(q, .0013, plain('#c9d98a', .4)); o.parent = e; k = mesh('anther', *ico(.0045, 2), plain('#8a3a1a', .7), smooth=True); k.location = q[-1]; k.scale = (2.0, .8, .8); k.rotation_euler = (0, 0, a+PI/2); k.parent = e
    o = curve_obj([(0, 0, .115*t) for t in (0, .5, 1)], .002, plain('#b9d07a', .4)); o.parent = e
    # candles
    for x, y, h, k in ((.36,.12,.07,1), (-.37,.20,.08,1), (.30,-.20,.05,.75), (-.33,-.13,.05,.75), (.62,.55,.1,1.1), (-.7,.6,.1,1.1)):
        lathe([(0,0),(.05*k,0),(.052*k,h),(.049*k,h),(.047*k,h*.72),(0,h*.72)], (x,y,0), plain('#ffb24a', .3, 0, .9), 40); f = mesh('flame', *ico(1, 3), glow('#ffd28a', 26), smooth=True); f.location = (x, y, h*.72+.022*k); bake(f, 'scale', lambda t, x=x, k=k: np.array([.0058, .0058, .019+.0025*math.sin(t*17+x*40)+.0015*math.sin(t*31+x*9)])*k, 2)
        L = D.lights.new('c', 'POINT'); L.energy = .8*k; L.color = srgb('#ffc890')[:3]; L.shadow_soft_size = .02; l = link(D.objects.new('c', L)); l.location = (x, y, h+.05)
    # confetti hearts drift down
    hv = np.array(heart2(20)); V = [(x, 0, z) for x, z in hv]; m = [plain(c, .3, .6) for c in ('#f7c65a', '#f2789f', '#ffe9dc')]
    for i in range(70):
        o = mesh('conf', V, [tuple(range(20))], m[i % 3]); x, y, z0, v, p = r.uniform(-.5,.5), r.uniform(-.35,.7), r.uniform(.05,1.0), r.uniform(.05,.10), r.uniform(0, 9); o.scale = (r.uniform(.004,.008),)*3; bake(o, 'location', lambda t: np.array([x+.02*math.sin(t*1.7+p), y, max(.003 if math.hypot(x,y) > .2 else .13, z0-v*t)]), 4); bake(o, 'rotation_euler', lambda t: np.array([t*1.3+p, p, t*.9]), 4)
    area((-.9,-1.2,1.5), (0,0,.1), 9, .7, '#f4f0ff'); area((1.2,.9,1.1), (0,0,.1), 9, .5, '#ffb98a')
    camk([(0, (.16,-.92,.62), (0,.0,.10)), (T, (-.12,-.98,.44), (0,.0,.135))], 42, 3.6, e=lin)
# =============================================================== deodar forest
def firs(pts, s, seed=2): scatter(plants('fir_tree_01_c'), pts, seed, s, .02)
def undergrowth(h, xr, yr, n, seed, skip=lambda x, y: False, kinds=('grass_medium_01_large','grass_medium_01_mid','grass_medium_02','fern_02'), s=(.9, 1.7)):
    r = R_(seed); P = [(x, y, h(x, y)-.01) for x, y in zip(r.uniform(*xr, n), yr[0]+(yr[1]-yr[0])*r.uniform(0, 1, n)**1.6) if not skip(x, y)]; scatter(plants(*kinds), P, seed, s, .08)
def w_deodar():
    T = DUR[0]; world('kloofendal_misty_morning_puresky', 2.1, 1.2); sun(33, 38, 9, '#ffe3b4', 1.0); hh = lambda X, Y: fb(X, Y, 9, 4, 1)*1.1+np.clip(np.abs(X)-6, 0, 40)*.10+np.clip(np.asarray(Y)-20, 0, 90)*.05; h1 = lambda x, y: float(hh(np.array([x]), np.array([y]))[0])
    land((-60, 60), (-8, 110), hh, ground('forrest_ground_01', 'brown_mud_leaves_01', 2.6, 3.0, '#d8cfb4', '#cdbd9c', .3), 420)
    path = lambda x, y: abs(x-.8*math.sin(y*.16)) < 1.35; r = R_(7); P = []
    while len(P) < 250:
        x, y = r.uniform(-34, 34), 3+82*r.uniform()**.85
        if abs(x) > 2.5+.028*y and all((x-a)**2+(y-b)**2 > 3.0**2 for a, b, _ in P): P.append((x, y, h1(x, y)-.25))
    cm = plants('fir_tree_01_c')[0].data.copy(); bm = bmesh.new(); bm.from_mesh(cm); ti = [i for i, m in enumerate(cm.materials) if 'trunk' in m.name]; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in ti], context='FACES'); bm.to_mesh(cm); bm.free()
    # big bare trunks near the path, like the deodars of the photo, with fir crowns above
    bark = scan('pine_bark', 2.4, '#b79c84', 1.0, .9, val=1.05)
    for i, (x, y, z) in enumerate(sorted(P, key=lambda p: p[1])[:46]):
        R0 = r.uniform(.30, .52); H_ = 34; tw = r.uniform(0, 9); prof = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2*PI, 19)]; lx, ly = r.normal(0, .5, 2); sweep('trunk', prof, [(lambda u, w, k=k, q=q: (x+u*q+lx*(k/H_)**1.3, y+w*q+ly*(k/H_)**1.3, z+k)) for k, q in [(k, R0*(1-.55*k/H_+.55*math.exp(-k*1.6))*(1+.05*math.sin(k*2+tw))) for k in np.r_[0:2:.25, 2:H_:2]]], bark)
        for j in range(3): o = link(D.objects.new('crown', cm)); o.location = (x, y, z+5.6+j*7+r.uniform(-.8, .8)); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, r.uniform(0, 6)); o.scale = (1.15-.12*j,)*2+(1.0,)
    firs(sorted(P, key=lambda p: p[1])[46:], (1.3, 2.1)); firs([(x, 88+r.uniform(0, 14), h1(x, 88)-.5) for x in np.linspace(-40, 40, 46)], (1.6, 2.3), 9)
    undergrowth(h1, (-9, 9), (.4, 30), 1500, 3, path); undergrowth(h1, (-9, 9), (2, 26), 200, 4, lambda x, y: abs(x-.8*math.sin(y*.16)) < 1.8, ('periwinkle',), (1.4, 2.4)); scatter(plants('rock_moss'), [(-2.7, 5.4, h1(-2.7, 5.4)-.25), (2.6, 7.4, h1(2.6, 7.4)-.3), (-3.6, 12, h1(-3.6, 12)-.2)], 5, (.45, .7), .1); scatter(plants('shrub_02'), [(x, y, h1(x, y)-.05) for x, y in zip(r.choice([-1, 1], 40)*r.uniform(3.2, 9, 40), r.uniform(6, 40, 40))], 6, (.6, 1.1))
    B = scans('rock_moss_set_02', 'namaqualand_boulder_05', 'dead_tree', sat=.8, val=.9); scatter([o for o in B if 'dead' not in o.name], [(x, y, h1(x, y)-.12) for x, y in zip(r.choice([-1, 1], 26)*r.uniform(1.9, 7, 26), r.uniform(3, 26, 26))], 8, (.3, .75), .2); [put(o, (-2.9, 7.6, h1(-2.9, 7.6)-.02), 1.5, (0, .05, .5)) for o in B if 'dead' in o.name]
    # soft light shafts
    N = Nodes('shaft'); N.t.nodes.remove(N.b); em = N.n('Emission'); em.inputs[0].default_value = srgb('#ffe9bf'); em.inputs[1].default_value = 1.5; tr = N.n('BsdfTransparent'); mx = N.n('MixShader'); sp = N.n('SeparateXYZ'); N.l(N.coord('UV'), sp.inputs[0]); a = N.n('Math', operation='SUBTRACT'); N.l(sp.outputs[0], a.inputs[0]); a.inputs[1].default_value = .5; b = N.n('Math', operation='ABSOLUTE'); N.l(a.outputs[0], b.inputs[0]); c = N.ramp(b.outputs[0], .5, .0); d = N.n('Math', operation='MULTIPLY'); N.l(c, d.inputs[0]); d.inputs[1].default_value = .035; N.l(d.outputs[0], mx.inputs[0]); N.l(tr.outputs[0], mx.inputs[1]); N.l(em.outputs[0], mx.inputs[2]); N.l(mx.outputs[0], N.out.inputs[0]); N.m.cycles.emission_sampling = 'NONE'
    for i in range(11): x, y, wd = r.uniform(-5, 4), 9+i*2.3, r.uniform(.5, 1.5); mesh('shaft', [(x-wd, y, -.5), (x+wd, y, -.5), (x+wd+11, y+5, 17), (x-wd+11, y+5, 17)], [(0,1,2,3)], N.m, uv=[(0,0),(1,0),(1,1),(0,1)])
    dots([(r.uniform(-3, 3), r.uniform(1.5, 14), r.uniform(.4, 4)) for _ in range(160)], .006, '#fff0c8', 3)
    camk([(0, (.1, -4.2, 1.25), (.3, 10, 3.2)), (T, (.45, .6, 1.75), (-.1, 14, 6.4))], 24, 5.6, focus=[(0, 9), (T, 9)], e=lin, shake=.02)
    return dict(fog=('#d9dcc8', 16, 85, .80))
# =============================================================== boat lake
def hills(ks, m, tree=('island_tree_01', 'island_tree_02'), n=420, seed=3, s=(2.2, 3.6), xr=(-120, 120), yr=(30, 170), n_=300):
    """ks = [(x, y, height, radius)]; returns the height function"""
    hh = lambda X, Y: np.maximum.reduce([z*np.exp(-(((X-x)/r)**2+((Y-y)/(r*.8))**2)) for x, y, z, r in ks])+fb(X, Y, 22, 4, seed)*3.0-1.6
    land(xr, yr, hh, m, n_); r = R_(seed); P = []; c = 0
    while len(P) < n and c < 40000:
        c += 1; x, y = r.uniform(xr[0]*.95, xr[1]*.95), yr[0]+(yr[1]-yr[0])*r.uniform()**1.3; z = float(hh(np.array([x]), np.array([y]))[0])
        if z > .5 and abs(x) < 12+y*.62: P.append((x, y, z-.5))
    scatter(plants(*tree), P, seed, s, .06); return hh
def boat(col, loc, rot=0, seats=True):
    e = link(D.objects.new('boat', None)); O = []; m = plain(col, .34, real=('weathered_planks', 1.5, .42), Coat_Weight=.25); wh = plain('#e9e6dc', .45, real=('worn_plaster_wall', .8, .5))
    hull = [(lambda u, w, t=t: (u*(.78*math.sin(PI*min(.97, t*.9+.08))**.45), -1.7+3.4*t, .02+w*(.42+.25*abs(2*t-1)**3))) for t in np.linspace(0, 1, 15)]; O.append(sweep('hull', [(-1.05,1),(-1.12,.92),(-1,.3),(-.75,-.35),(0,-.5),(.75,-.35),(1,.3),(1.12,.92),(1.05,1),(.92,.95),(.8,.25),(0,.1),(-.8,.25),(-.92,.95),(-1.05,1)], hull, m))
    for x in (-.62, .62):
        for y in (-.9, .9): O.append(curve_obj([(x, y, .3), (x, y, 1.65)], .022, wh))
    O.append(sweep('roof', [(-.85,0),(-.83,.05),(-.4,.17),(0,.21),(.4,.17),(.83,.05),(.85,0),(0,.12),(-.85,0)], [(lambda u, w, y=y: (u, y, 1.62+w)) for y in np.linspace(-1.2, 1.2, 6)], m)); O.append(box((1.2,.4,.3), (0,.3,.35), wh, .05)); O.append(box((1.2,.08,.45), (0,.52,.65), wh, .03))
    for o in O: o.parent = e
    e.location, e.rotation_euler = loc, (0,0,rot); p = loc[0]; bake(e, 'location', lambda t: np.array(loc)+np.array([0, 0, .035*math.sin(t*1.9+p)]), 3); bake(e, 'rotation_euler', lambda t: np.array([.012*math.sin(t*1.5+p), .022*math.sin(t*1.2+p*2), rot]), 3); return e
def w_lake():
    T = DUR[0]; world('kloofendal_48d_partly_cloudy_puresky', 1.15, 2.6); sun(42, 215, 5.2, '#fff0d6'); G = ground('aerial_grass_rock', 'forrest_ground_01', 14, 6, '#b9cc8a', '#a8b878', .06)
    mesh('w', [(-150,-20,0),(150,-20,0),(150,90,0),(-150,90,0)], [(0,1,2,3)], water('#4a6e50', '#263f31', .8, .30, .05)); hills([(-38,70,22,26),(4,96,40,34),(44,74,24,26),(-80,105,46,45),(85,110,52,50)], G, n=560, seed=4, s=(1.9, 3.3), yr=(27, 170))
    C = ['#1f64c8', '#d8343a', '#f2b81e', '#1f64c8', '#2ea36a', '#d8343a', '#f2b81e', '#ee7a2c', '#1f64c8']
    for i, c in enumerate(C): boat(c, (-11+i*2.75, 24.5+.4*(i % 2), -.02), .1*(-1)**i)
    boat('#d8343a', (3.0, 11.5, -.02), 1.05); boat('#f2b81e', (-3.6, 15.5, -.02), -.7)
    r = R_(3); scatter(plants('shrub_02'), [(x, 28+r.uniform(-.6, 1.4), -.05) for x in np.linspace(-26, 26, 80)], 3, (.9, 1.7)); scatter(plants('periwinkle'), [(x, 27.0+r.uniform(-.3, .5), .02) for x in np.linspace(-16, 16, 90)], 4, (2.4, 3.6)); box((60, 1.0, .25), (0, 27.0, .02), scan('stone_tiles_02', 1.5, '#d8d2c4', .6, .8), .04)
    camk([(0, (-1.8, 0, 1.05), (.6, 22, 3.6)), (T, (.5, 5.2, 1.5), (-.3, 26, 4.6))], 26, 5.6, focus=[(0, 14), (T, 9)], e=lin, shake=.03)
    return dict(fog=('#c4d6de', 45, 260, .55))
# =============================================================== hill town at night
def spiral(c, r, turns, a0=0, n=60, s=1, k=.86): return [(c[0]+s*r*(1-k*t)*math.cos(a0+turns*2*PI*t), c[1], c[2]+r*(1-k*t)*math.sin(a0+turns*2*PI*t)) for t in np.linspace(0, 1, n)]
def railing(x0, x1, y):
    ir = plain('#5a5148', .36, .55); w = 1.35; n = int(round((x1-x0)/w))
    for i in range(n+1): x = x0+i*w; box((.055,.055,1.12), (x, y, .56+.22), ir, .008); lathe([(0,0),(.03,0),(.035,.02),(.015,.05),(.04,.09),(.012,.17),(0,.2)], (x, y, 1.33), ir, 10)
    for z in (.32, 1.30): box((x1-x0, .04, .035), ((x0+x1)/2, y, z), ir, .006)
    P = []
    for sx in (-1, 1):
        for cx in (.2, .47):
            a = [(sx*(cx+.0), 0, .02)]+[(sx*(cx+.10*math.sin(t*PI*2)), 0, .06+.86*t) for t in np.linspace(0, 1, 26)]; P.append(a)
            for z, g in ((.16, 1), (.46, -1), (.78, 1)): P.append(spiral((sx*(cx+.07*g*sx*sx), 0, z), .078, 1.35, PI/2 if g > 0 else -PI/2, 26, sx*g))
    P += [[(0,0,0),(0,0,.95)]]+[[(s*.0,0,.52),(s*.07,0,.60),(s*.05,0,.70),(0,0,.82)] for s in (-1,1)]+[[(0,0,.45),(s*.06,0,.38),(s*.05,0,.30),(0,0,.2)] for s in (-1,1)]
    pro = [curve_obj(p, .0115, ir, res=2) for p in P]
    for i in range(n):
        for q in pro: o = link(D.objects.new('sc', q.data)); o.location = (x0+(i+.5)*w, y, .34)
    for q in pro: q.hide_render = True
def lamp(x, y, s=1, on=60):
    ir = plain('#4a4540', .36, .55); lathe([(0,0),(.17,0),(.17,.05),(.13,.09),(.12,.5),(.10,.55),(.075,.6),(.07,2.55),(.10,2.6),(.11,2.66),(.07,2.72),(.052,2.8),(.045,4.2),(.075,4.24),(.06,4.32),(.075,4.42),(.03,4.5),(.028,4.75),(.05,4.8),(.012,5.0),(0,5.05)], (x,y,.3), ir, 28); box((.5,.5,.32), (x,y,.16), plain('#6b675f', .9), .03)
    for r, p in ((.024, [(x-s*(.0+.98*math.sin(a)*1.0), y, 3.72+.98*(1-math.cos(a))*.62) for a in np.linspace(0, 1, 2)]),): pass
    arc = [(x+s*(-.60+.62*math.cos(a)), y, 3.65+.95*math.sin(a)) for a in np.linspace(.12, PI-.02, 40)]; curve_obj(arc, .026, ir); curve_obj(spiral((x-s*.52, y, 3.85), .40, 2.3, 0, 90, s), .017, ir); curve_obj(spiral((x-s*.17, y, 3.45), .13, 1.4, PI/2, 40, s), .012, ir); lx = x-s*1.22; lz = 3.60
    for k in range(4): a = k*PI/2+PI/4; curve_obj([(lx+.17*math.cos(a), y+.17*math.sin(a), lz-.05), (lx+.105*math.cos(a), y+.105*math.sin(a), lz-.46)], .010, ir)
    lathe([(0,.16),(.03,.12),(.05,.09),(.10,.06),(.21,-.02),(.21,-.05),(.16,-.05)], (lx,y,lz), ir, 4, 'hood').rotation_euler = (0,0,PI/4); lathe([(.165,-.06),(.10,-.45),(0,-.45)], (lx,y,lz), glow('#ffd99a', 14), 4).rotation_euler = (0,0,PI/4); lathe([(.12,-.46),(.05,-.5),(.03,-.56),(0,-.6)], (lx,y,lz), ir, 12)
    L = D.lights.new('l', 'POINT'); L.energy = on; L.color = srgb('#ffc67a')[:3]; L.shadow_soft_size = .12; o = link(D.objects.new('l', L)); o.location = (lx, y-.05, lz-.72); return (lx, y, lz-.25)
def w_lamp():
    T = DUR[0]; w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#27345c'); w.node_tree.nodes['Background'].inputs[1].default_value = .42; r = R_(8)
    box((30, 9, .1), (0, -1.6, -.05), scan('stone_tiles_02', 2.2, '#8f8d88', .8, .42, val=.9), 0); box((30, .5, .3), (0, 2.7, .1), plain('#77736b', .85), .02); railing(-9.45, 9.45, 2.7); lamp(.55, 2.35, 1, 170); lamp(-8, 2.35, 1, 90); lamp(9, 2.35, 1, 90)
    hh = lambda X, Y: -26+np.clip(Y-60, 0, 900)*.115+fb(X, Y, 160, 4, 3)*70+34*np.exp(-((X-150)/90)**2-((Y-260)/110)**2)+22*np.exp(-((X+170)/90)**2-((Y-330)/120)**2); land((-520, 520), (20, 760), hh, plain('#0c1410', .95), 260)
    n = 5200; cx = r.normal(0, 1, (26, 2))*np.array([150, 110])+np.array([30, 300]); k = r.integers(0, 26, n); X = cx[k, 0]+r.normal(0, 34, n); Y = np.clip(cx[k, 1]+r.normal(0, 26, n), 60, 700); Z = hh(X, Y)+r.uniform(1, 5, n)
    for c, e, q in (('#ffc070', 22, .62), ('#fff1d8', 24, .28), ('#9fc4ff', 20, .10)): m = r.uniform(0, 1, n) < q; dots(np.c_[X, Y, Z][m], .16+.0011*Y[m]*r.uniform(.5, 1.25, m.sum()), c, e*.55, sub=1)
    dots([(1500*math.sin(a)*math.cos(b), 1500*math.cos(a)*math.cos(b), 1500*math.sin(b)) for a, b in zip(r.uniform(-.7, .7, 700), r.uniform(.12, 1.15, 700))], r.uniform(.6, 1.7, 700), '#dfe8ff', 3)
    for i in range(12): x = r.choice([-1,1])*r.uniform(5, 15); firs([(x, r.uniform(8, 20), -9)], (1.0, 1.4), i)
    area((-3.5, -3.5, 3.6), (0, 2.6, .9), 240, 2.2, '#ffd9a6'); area((4, -3, 3), (1, 2.6, 1), 90, 2.0, '#a8bcf0'); area((0, 8, 3.5), (0, 2.7, 1), 120, 3, '#ffcf98')
    camk([(0, (-1.3, -3.2, 1.3), (-.05, 3, 2.45)), (T, (.35, -2.2, 1.65), (.0, 4, 2.35))], 25, 2.8, focus=[(0, 5.7), (T, 4.7)], e=lin)
# =============================================================== daisies
def daisy_proto():
    V, F, uv = petal(.034, .0062, .30, 6, 3, .2); T_ = [TRS((.007*math.sin(-a), .007*math.cos(a), 0), 1, np.array(Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(.12*((i % 2)*2-1), 3, 'X'))) for i, a in enumerate(np.linspace(0, 2*PI, 21, endpoint=False))]; a = many('daisy', V, F, T_, plain('#fbfaf5', .5, 0, .03, Subsurface_Weight=.0)); c = mesh('eye', *ico(.0115, 3), scan('coast_sand_01', .05, '#f0a81c', 1.0, .7, sat=0, val=1.9), smooth=True); c.data.transform(Matrix.Diagonal((1, 1, .55, 1))); _join(a, c); s = curve_obj([(0,0,-.001),(.006,.004,-.12),(.0,.01,-.26),(-.01,.0,-.42)], .0016, leafy('#3f6a24', '#5c8a34'), res=1); bpy.context.view_layer.update(); sm = D.meshes.new_from_object(s.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(s); s = link(D.objects.new('st', sm)); _join(a, s); a.hide_render = True; return a
from anim import _join
def w_daisies():
    T = DUR[0]; world('qwantani_dusk_2_puresky', .85, 2.2); sun(7, 330, 1.7, '#ffb27a', 2); hh = lambda X, Y: fb(X, Y, 6, 3, 2)*.9+np.clip(np.asarray(Y)-5, 0, 60)*.05; h1 = lambda x, y: float(hh(np.array([x]), np.array([y]))[0]); land((-30, 30), (-2, 60), hh, ground('aerial_grass_rock', 'forrest_ground_01', 3, 2, '#7f9458', '#8a8456', .5), 300); r = R_(4); d = daisy_proto()
    n = 5200; X = r.uniform(-1, 1, n); Y = .1+15*r.uniform(0, 1, n)**1.9; X = X*(.7+Y*.62); k = (fb(X, Y, 1.4, 3, 6) > -.10); Z = hh(X, Y)
    for x, y, z in np.c_[X, Y, Z][k]: o = link(D.objects.new('d', d.data)); q = r.uniform(.8, 1.35); o.location = (x, y, z+.40*q); o.rotation_euler = (r.normal(.38, .28), r.normal(0, .25), r.uniform(-.8, .8)); o.scale = (q,)*3
    undergrowth(h1, (-6, 6), (.1, 13), 1800, 3, kinds=('grass_medium_01_tall','grass_medium_01_mid','grass_medium_02'), s=(1.2, 2.0))
    X, Y = np.meshgrid(np.linspace(-900, 900, 500), np.linspace(150, 900, 260)); Zm = (np.clip(fb(X, Y, 420, 6, 11)+.5, 0, 2)**1.6)*330*np.clip((Y-150)/420, 0, 1)-12; grid('mt', X, Y, Zm, plain('#33405c', .95)); firs([(x, y, h1(x, y)-.2) for x, y in zip(r.uniform(-26, 26, 60), r.uniform(24, 55, 60))], (.45, .8), 6)
    for i in range(46):
        o = mesh('ff', *ico(1, 1), glow('#ffe48a', 26), smooth=True); y = r.uniform(.8, 7); x = r.uniform(-.55, .55)*(1+y*.7); z = h1(x, y)+r.uniform(.35, 1.5); p = r.uniform(0, 9); o.scale = (.0045+.0011*y,)*3; bake(o, 'location', lambda t: np.array([x+.12*math.sin(t*.9+p), y+.08*math.cos(t*.7+p), z+.09*math.sin(t*1.3+p*2)]), 3)
    area((-1.5, -.8, 2.2), (0, 2, .4), 22, 1.6, '#ffe6c8')
    camk([(0, (-.25, -.55, h1(-.25, 0)+.72), (.05, 3, h1(0, 3)+.55)), (T, (.18, .35, h1(.18, .35)+.92), (0, 8, h1(0, 8)+1.55))], 26, 2.4, focus=[(0, 1.15), (T, 1.9)], e=lin)
    return dict(fog=('#c58f8a', 60, 900, .55))

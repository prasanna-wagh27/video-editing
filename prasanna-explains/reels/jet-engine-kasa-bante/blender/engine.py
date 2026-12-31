"""the engine, grown out of a plain pipe. Local axis = x: air comes in at -x and leaves at +x (metres). Order of parts and shapes from cutaway photos of airliner turbofans; stage counts are reduced, the blades are fewer and the clearances larger, so that every part can be read.
Angles go round the axis: y = r cos a, z = r sin a; the cut-open side faces the camera (-y) and up."""
from field import *
AX = 2.15; CUT = (212, 443); FULL = (0, 360)     # axis height above the ground; metal that stays in the cutaway
CAP_ = lambda: coat('#cf3a28', .38, .3)
# outer and inner wall of the core (x, r)
CO = [(-1.78,.655),(-1.60,.640),(-1.0,.585),(-.45,.540),(-.18,.530),(.0,.585),(.35,.610),(.66,.590),(.80,.565),(1.25,.600),(1.42,.600)]
CI = [(-1.78,.625),(-1.60,.605),(-1.0,.550),(-.45,.505),(-.18,.495),(.0,.550),(.35,.575),(.66,.555),(.80,.530),(1.25,.565),(1.42,.565)]
HUBR = [(-1.62,.20),(-1.0,.30),(-.45,.375),(-.18,.40),(.66,.36),(.80,.345),(1.25,.30)]
Ri = lambda x: float(np.interp(x, *zip(*CI))); Rh = lambda x: float(np.interp(x, *zip(*HUBR)))
def cut(name, prof, m, parent=None, a=CUT, seg=96, cap=True, angle=35):
    """closed profile [(x, r)] swept round the axis between two angles, cut faces painted"""
    full = a[1]-a[0] >= 359.9; n = len(prof); k = max(8, int(seg*(a[1]-a[0])/360)); A = np.radians(np.linspace(a[0], a[1], k+1))[:k if full else k+1]; m_ = len(A); V = [(x, r*math.cos(q), r*math.sin(q)) for q in A for x, r in prof]; Fc = [(i*n+j, i*n+(j+1) % n, ((i+1) % m_)*n+(j+1) % n, ((i+1) % m_)*n+j) for i in range(m_ if full else m_-1) for j in range(n)]
    o = mesh(name, V, Fc, m, parent, True, angle=angle)
    if cap and not full:
        from mathutils.geometry import tessellate_polygon
        T = tessellate_polygon([[Vector((x, r, 0)) for x, r in prof]])
        for q, s in ((A[0], 1), (A[-1], -1)): mesh(name+'c', [(x, r*math.cos(q)+s*.0006*math.sin(q), r*math.sin(q)-s*.0006*math.cos(q)) for x, r in prof], T, CAP_() if cap is True else cap, parent, False)
    return o
wallp = lambda O, I: list(O)+list(I)[::-1]
def stage(name, x, r0, r1, n, ch, m, parent, st0=35, st1=58, th=.10, camber=.10, a=None, rows=5, np_=9, lean=0.0, sweep=0.0, wide=None):
    """one ring of blades as a single mesh. ch = chord, st = stagger from the axis at root and tip, wide = chord factor along the span"""
    u = (1-np.cos(np.linspace(0, PI, np_)))/2; t = 5*(.2969*np.sqrt(u)-.126*u-.3516*u**2+.2843*u**3-.1036*u**4)*th; c = camber*4*u*(1-u); P = np.concatenate([np.stack([u-.5, c+t], 1), np.stack([u-.5, c-t], 1)[-2:0:-1]]); k = len(P); V, Fc = [], []; Q = np.linspace(0, 2*PI, n, endpoint=False) if a is None else np.radians(np.linspace(a[0], a[1], n))
    for q in Q:
        b = len(V)
        for i in range(rows):
            s = i/(rows-1); r = r0+(r1-r0)*s; w = math.radians(st0+(st1-st0)*s); C_ = ch*(np.interp(s, *zip(*wide)) if wide else 1); X = P*C_; ax = X[:, 0]*math.cos(w)-X[:, 1]*math.sin(w)+sweep*s*s; tg = X[:, 0]*math.sin(w)+X[:, 1]*math.cos(w); g = q+tg/max(r, .08)+lean*s
            V += list(zip(x+ax, r*np.cos(g), r*np.sin(g)))
        for i in range(rows-1): Fc += [(b+i*k+j, b+i*k+(j+1) % k, b+(i+1)*k+(j+1) % k, b+(i+1)*k+j) for j in range(k)]
        Fc += [tuple(range(b, b+k)), tuple(range(b+(rows-1)*k, b+rows*k))]
    return mesh(name, V, Fc, m, parent, True, angle=50)
BL = lambda: metal('#a9cbe8', .24); HB = lambda: coat('#2f6ea8', .3); TBm = lambda: metal('#e39a5c', .28); THb = lambda: coat('#a8531f', .32); STEEL = lambda: metal('#b4bac1', .27); DARK = lambda: metal('#474d55', .36)
def bolts(x, r, n, parent, a=FULL, s=.022, sg_=-1):
    for q in np.radians(np.linspace(a[0], a[1], n, endpoint=a != FULL)): cyl('blt', (x, r*math.cos(q), r*math.sin(q)), (x+sg_*s*1.1, r*math.cos(q), r*math.sin(q)), s, metal('#d3d6da', .22), parent, 6, .003)
def pipe(parent, a=FULL, L=(-1.78, 1.78), r=.62, th=.035):
    """the plain metal pipe we start with"""
    e = empty('pipe', (0,0,0), parent); x0, x1 = L; cut('pp', [(x0,r),(x1,r),(x1,r-th),(x0,r-th)], metal('#b3b8be', .33), e, a, 120)
    for x, s in ((x0, 1), (x1, -1)): cut('pf', [(x,r+.055),(x+s*.06,r+.055),(x+s*.06,r-.002),(x,r-.002)], metal('#8c939b', .3), e, a, 120); bolts(x if s > 0 else x, r+.028, 24 if a == FULL else 16, e, a, .015, -s)
    cut('pw', [(-.012,r+.006),(.012,r+.006),(.012,r-.001),(-.012,r-.001)], metal('#7d7468', .45), e, a, 120, False); return e
def case(parent, a=CUT, nozzle=True):
    e = empty('case', (0,0,0), parent); M = metal('#c9ced4', .30); cut('cs', wallp(CO, CI), M, e, a, 128)
    for x, r in ((-1.70,.655), (-.18,.535), (.02,.592), (.72,.585), (1.40,.605)): cut('cf', [(x-.028,r+.04),(x+.028,r+.04),(x+.028,r-.004),(x-.028,r-.004)], metal('#8c939b', .3), e, a, 128); bolts(x-.028, r+.018, 26, e, a, .012)
    for x in np.linspace(-1.38, -.42, 5): r = float(np.interp(x, *zip(*CO))); cut('rb', [(x-.012,r+.018),(x+.012,r+.018),(x+.012,r-.002),(x-.012,r-.002)], M, e, a, 128)
    q0 = math.radians(300); tube('fp', [(-1.5,.70*math.cos(q0),.70*math.sin(q0)),(-.7,.66*math.cos(q0),.66*math.sin(q0)),(-.05,.68*math.cos(q0),.68*math.sin(q0))], .022, metal('#b87840', .3), e, 4); return e
SX = np.linspace(-1.50, -.30, 7)      # compressor stages
def comp(parent, n=7, vanes=True, a=CUT):
    """returns [(mount, spin)] per stage; the hub drum belongs to each stage"""
    S = []; d = SX[1]-SX[0]
    for i in range(n):
        x = SX[i]; mo = empty('cm', (0,0,0), parent); sp = empty('cs', (0,0,0), mo); cut('dr', [(x-d*.42,Rh(x-d*.42)),(x+d*.30,Rh(x+d*.30)),(x+d*.30,.07),(x-d*.42,.07)], HB(), sp, FULL, 64); stage('cb', x-.02, Rh(x)-.01, Ri(x)-.014, 20+i*3, .135-.008*i, BL(), sp, 38, 60, .09, .08); cut('dm', [(x-d*.30,Rh(x-d*.3)+.004),(x-d*.22,Rh(x-d*.22)+.004),(x-d*.22,.2),(x-d*.30,.2)], simple('#ffffff', .4, name='wm'), sp, (i*40, i*40+36), 64, False)
        if vanes: stage('cv', x+d*.52, Rh(x+d*.5)+.012, Ri(x+d*.5)+.004, 17, .075, metal('#7f868e', .33), mo, -28, -34, .09, -.08, (a[0]+4, a[1]-4), 3)
        S.append((mo, sp))
    return S
def shaft(parent, x0=-1.60, x1=1.06, r=.062):
    e = empty('shf', (0,0,0), parent); revolve('sh', [(.001,x0),(r,x0),(r,x1),(.001,x1)], metal('#d8dbdf', .18), e, 40, rot=(0,0,-PI/2)); H_ = np.linspace(x0+.05, x1-.05, 90); tube('shs', [(x, (r+.001)*math.cos(x*9), (r+.001)*math.sin(x*9)) for x in H_], .009, glow(AMBER, 1.1), e, 3); return e
def comb(parent, a=CUT, noz=14):
    """annular burner with holes, fuel nozzles on the front wall"""
    e = empty('cmb', (0,0,0), parent); L = metal('#b98f63', .36); O = [(.03,.470),(.10,.505),(.45,.515),(.62,.500)]; cut('lo', wallp(O, [(x, r-.013) for x, r in O]), L, e, a, 110); I = [(.03,.385),(.10,.350),(.45,.345),(.62,.372)]; cut('li', wallp(I, [(x, r-.013) for x, r in I]), L, e, a, 110); cut('lf', [(.018,.472),(.034,.472),(.034,.384),(.018,.384)], L, e, a, 110)
    cut('ic', [(-.16,.300),(.70,.300),(.70,.286),(-.16,.286)], DARK(), e, a, 96)
    dk = simple('#1a1310', .8, name='hole')
    for x, r, n in ((.18,.5125,26), (.32,.5155,26), (.46,.516,26)):
        for q in np.radians(np.linspace(a[0]+5, a[1]-5, n)): cyl('lh', (x, (r-.02)*math.cos(q), (r-.02)*math.sin(q)), (x, (r+.002)*math.cos(q), (r+.002)*math.sin(q)), .013, dk, e, 10, 0)
    A = np.radians(np.linspace(a[0]+10, a[1]-10, noz))
    for q in A: c, s = math.cos(q), math.sin(q); cyl('fn', (-.05,.43*c,.43*s), (.045,.43*c,.43*s), .024, metal('#d9b45a', .25), e, 14); cyl('ft', (.045,.43*c,.43*s), (.075,.43*c,.43*s), .017, metal('#d9b45a', .25), e, 14, .002, .010); cyl('fs', (-.03,.43*c,.43*s), (-.03,.60*c,.60*s), .012, metal('#b87840', .3), e, 8)
    e['A'] = 1; return e, A
def turb(parent, stages=2):
    """two turbine wheels with a row of fixed vanes in front"""
    mo = empty('tm', (0,0,0), parent); sp = empty('ts', (0,0,0), mo)
    for i in range(stages): x = .90+i*.25; cut('td', [(x-.07,Rh(x)),(x+.07,Rh(x)-.012),(x+.05,.20),(x+.07,.07),(x-.07,.07),(x-.05,.20)], THb(), sp, FULL, 72); stage('tb', x, Rh(x)-.01, Ri(x)-.012, 34, .115, TBm(), sp, -30, -52, .16, -.16); [cyl('tw', (x-.078,.27*math.cos(q),.27*math.sin(q)), (x-.05,.27*math.cos(q),.27*math.sin(q)), .02, simple('#ffffff', .4, name='wm') if j == 0 else DARK(), sp, 12) for j, q in enumerate(np.linspace(0, 2*PI, 9)[:-1])]
    return mo, sp
def tvanes(parent, a=CUT): return stage('tv', .755, Rh(.75)+.01, Ri(.75)+.004, 20, .075, metal('#8a6a50', .35), parent, 30, 34, .13, .12, (a[0]+4, a[1]-4), 3)
def nozzle(parent, a=CUT, r1=.40, x1=2.05, plug=True):
    """tail pipe; r1 = radius of the mouth. Built around x = 1.42"""
    e = empty('nz', (0,0,0), parent); u = np.linspace(0, 1, 9); O = [(1.42+(x1-1.42)*t, .600+(r1-.600)*float(ss(t, 0, 1))) for t in u]; cut('nz', wallp(O, [(x, r-.022) for x, r in O]), metal('#9a7b66', .34), e, a, 120)
    if plug: revolve('pl', [(.001,1.26),(.275,1.26),(.28,1.34),(.235,1.60),(.13,1.88),(.02,2.08),(.001,2.09)], metal('#6d5a4c', .38), e, 56, rot=(0,0,-PI/2))
    return e
def fan(parent, R=1.42, x=-2.28, n=18):
    """the giant front fan: wide curved blades, spinner with a painted spiral. returns (mount, spin)"""
    mo = empty('fm', (0,0,0), parent); sp = empty('fs', (0,0,0), mo); cut('fh', [(x-.20,.30),(x+.24,.40),(x+.24,.07),(x-.20,.07)], DARK(), sp, FULL, 72); revolve('fsp', [(.001,x-.74),(.05,x-.72),(.15,x-.60),(.235,x-.42),(.29,x-.25),(.305,x-.18),(.001,x-.18)], coat('#17181b', .22, .8), sp, 64, rot=(0,0,-PI/2))
    T = np.linspace(0, 1, 40); rr = lambda s: .028+.235*s; xx = lambda r: float(np.interp(r, [0,.05,.15,.235,.29], [x-.74,x-.72,x-.60,x-.42,x-.25]))-.006; tube('spi', [(xx(rr(s)), rr(s)*math.cos(s*7), rr(s)*math.sin(s*7)) for s in T], .016, glow('#ffffff', .8), sp, 3); stage('fb', x+.02, .33, R, n, .44, metal('#9aa7b6', .26), sp, 24, 62, .055, .07, None, 9, 13, .10, .10, [(0,.75),(.45,1.0),(.8,1.12),(1,.92)])
    tip = stage('ft', x+.02+.075, R*.955, R+.002, n, .44, coat(AMBER, .3), sp, 60.3, 62, .062, .07, None, 2, 13, .0, .02, [(0,.97),(1,.93)])
    D().objects.remove(tip, do_unlink=True); return mo, sp
def nacelle(parent, a=FULL, x0=-3.05, x1=-.05, R=1.45):
    """intake lip, cover, outlet guide vanes and struts"""
    e = empty('nac', (0,0,0), parent); O = [(x0,1.50),(x0+.03,1.555),(x0+.12,1.61),(x0+.40,1.685),(x0+.95,1.735),(x0+1.7,1.72),(x0+2.4,1.63),(x1,1.505)]; I = [(x0,1.50),(x0+.05,1.462),(x0+.18,1.435),(x0+.5,1.455),(x0+1.2,1.455),(x0+1.9,1.455),(x0+2.5,1.46),(x1,1.485)]; W = coat('#eef1f4', .20, .8); cut('nc', wallp(O[3:], I[3:]), W, e, a, 160); cut('nl', wallp(O[:4], I[1:4]), metal('#dfe3e7', .12), e, a, 160)
    cut('ns', [(x0+1.02,1.739),(x0+1.12,1.740),(x0+1.12,1.70),(x0+1.02,1.70)], coat(AMBER, .25, .6), e, a, 160, False); return e
def ogv(parent, a=CUT): return stage('og', -1.42, .655, 1.462, 22 if a == FULL else 15, .20, metal('#8d959e', .3), parent, 6, 4, .09, .03, None if a == FULL else (a[0]+5, a[1]-5), 3)
def stand(parent, big=False, wheels=True):
    """yellow engine stand on castors; local z = 0 is the axis"""
    e = empty('std', (0,0,0), parent); Y, K = coat(AMBER, .34, .3), simple('#1b1d20', .7, name='rub'); z0 = -AX+.20
    for x in ((-1.15, 1.25) if not big else (1.02, 1.36)):
        rr = float(np.interp(x, *zip(*CO)))+.052 if not big else .655
        cut('cr', [(x-.05,rr+.09),(x+.05,rr+.09),(x+.05,rr),(x-.05,rr)], Y, e, (215, 325), 90, False)
        for s in (1, -1): cyl('lg', (x, s*.50, -.50 if not big else -.52), (x, s*.98, z0), .045, Y, e, 16)
        cyl('br', (x,-.86,z0+.35), (x,.86,z0+.35), .035, Y, e, 14)
    for s in (1, -1): box('bs', (3.3 if not big else 2.0,.12,.12), (.05 if not big else 1.2,s*.98,z0), Y, e, .015)
    for x in ((-1.45, 1.55) if not big else (.35, 2.05)):
        box('bc', (.12,2.0,.10), (x,0,z0), Y, e, .015); [revolve('cw', [(.001,-.035),(.075,-.04),(.085,0),(.075,.04),(.001,.035)], K, e, 24, (x,s*.98,-AX+.085)) for s in (1, -1)]; [box('cb', (.05,.10,.10), (x,s*.98,-AX+.14), DARK(), e, .008) for s in (1, -1)]
    if big:
        for s in (1, -1): cyl('nl', (-1.35,s*.95,-1.40), (-1.35,s*1.25,z0), .05, Y, e, 16); box('nb', (2.2,.12,.12), (-.75,s*1.25,z0), Y, e, .015)
        cut('ncr', [(-1.43,1.83),(-1.27,1.83),(-1.27,1.745),(-1.43,1.745)], Y, e, (232, 308), 90, False); box('nbc', (.12,2.5,.10), (-1.8,0,z0), Y, e, .015); [revolve('cw', [(.001,-.035),(.075,-.04),(.085,0),(.075,.04),(.001,.035)], K, e, 24, (-1.8,s*1.25,-AX+.085)) for s in (1, -1)]
    bake(e); return e
# ------------------------------------------------------------------ fire and gas: emission + tinted transparency, no random alpha
def gasm(key, cols, k=3.0, sc=(3.0,5.0), v=2.5, t=(0,5), op=.7, edge=True):
    """uv.x = along the flow (0..1), uv.y = round. cols = colour at the start, middle and end"""
    n = N('gas'); n.m['fog'] = 1; n.n.remove(n.b); uv = n.add('TexCoord').outputs['UV']; mp = n.add('Mapping'); n.l.new(uv, mp.inputs[0]); mp.inputs['Scale'].default_value = (sc[0], sc[1], 1)
    for tt in (t[0]-1, t[1]+1): mp.inputs['Location'].default_value = (-tt*v, key*3.1, tt*.6); mp.inputs['Location'].keyframe_insert('default_value', frame=F(tt))
    for fc in fcurves(n.t): [setattr(x, 'interpolation', 'LINEAR') for x in fc.keyframe_points]
    ns = n.noise(1.6, 4, .6, mp.outputs[0]); sx = n.add('SeparateXYZ'); n.l.new(uv, sx.inputs[0]); u = sx.outputs[0]; fade = n.math('MULTIPLY', n.ramp(u, 0, .06), n.math('SUBTRACT', 1.0, n.ramp(u, .25, 1.0))); vl = n.add('Value'); vl.name = 'on'; vl.outputs[0].default_value = 1.0
    a = n.math('MULTIPLY', n.math('MULTIPLY', n.ramp(ns, .36, .66), fade), n.math('MULTIPLY', vl.outputs[0], op))
    if edge: lw = n.add('LayerWeight'); lw.inputs[0].default_value = .5; a = n.math('MULTIPLY', a, n.math('POWER', n.math('SUBTRACT', 1.0, lw.outputs[1], True), 1.5))
    r = n.add('ValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = 0, 1; e[0].color, e[1].color = srgb(cols[0]), srgb(cols[2]); q = e.new(.4); q.color = srgb(cols[1]); n.set(r.inputs[0], u); em = n.add('Emission'); n.set(em.inputs[0], r.outputs[0]); n.set(em.inputs[1], n.math('MULTIPLY', a, k)); tr = n.add('BsdfTransparent'); n.l.new(n.math('SUBTRACT', 1.0, a), tr.inputs[0]); ad = n.add('AddShader'); n.l.new(em.outputs[0], ad.inputs[0]); n.l.new(tr.outputs[0], ad.inputs[1]); n.l.new(ad.outputs[0], n.out.inputs[0]); n.m['cln'] = 1; return quiet(n.m)
FIRE = ('#ffd060', '#ff7a10', '#d02a04'); HOT = ('#ff9a2a', '#ff5a0a', '#b82404'); BLUEH = ('#9fd0ff', '#ff9a3a', '#e8480f')
def gas(parent, prof, m, seg=40, a=FULL, name='gas'):
    """surface of revolution [(x, r)] with uv along x"""
    full = a == FULL; A = np.radians(np.linspace(a[0], a[1], seg+1)); n = len(prof); V = [(x, r*math.cos(q), r*math.sin(q)) for q in A for x, r in prof]; L = [p[0] for p in prof]; U = [(x-L[0])/(L[-1]-L[0]) for x in L]; Fc, UV = [], []
    for i in range(seg):
        for j in range(n-1): Fc.append((i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j)); UV += [(U[j], i/seg), (U[j+1], i/seg), (U[j+1], (i+1)/seg), (U[j], (i+1)/seg)]
    me = D().meshes.new(name); me.from_pydata(V, [], Fc); me.uv_layers.new().data.foreach_set('uv', np.array(UV, np.float32).ravel()); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True]*len(Fc)); me.update(); o = link(D().objects.new(name, me), parent); o['uvok'] = 1; o['nobake'] = 1; o.visible_shadow = False; o.visible_diffuse = False; return o
def gas_on(m, ks):
    v = m.node_tree.nodes['on'].outputs[0]
    for t, k in ks: v.default_value = k; v.keyframe_insert('default_value', frame=F(t))
def flames(parent, A, t, on=None, k=5.0):
    """one flame behind each fuel nozzle plus a glowing ring"""
    m = gasm(1, FIRE, k, (2.2,2.0), 3.2, t, .95); r_ = gasm(2, FIRE, k*.55, (2.0,16), 2.2, t, .55, False)
    for q in A:
        e = empty('fle', (.07, .43*math.cos(q), .43*math.sin(q)), parent, (0,0,0)); gas(e, [(0,.010),(.06,.034),(.16,.052),(.30,.046),(.46,.024),(.56,.004)], m, 14)
    gas(parent, [(.10,.43),(.3,.44),(.6,.44),(.72,.44)], r_, 60, (CUT[0]+4, CUT[1]-4)); [gas_on(x, on) for x in (m, r_) if on]
    return m, r_
def jet(parent, x0, L, r0, r1, t, k=2.6, op=.55, cols=HOT, on=None, n=3, v=4.0):
    """hot jet: nested cones that fade"""
    M = []
    for i in range(n): s = 1-i*.27; m = gasm(10+i, cols, k*.62*(1+.45*i), (1.7,9), v, t, op); o = gas(parent, [(x0+L*u*(1-.12*i), (r0+(r1-r0)*u)*s) for u in np.linspace(0, 1, 9)], m, 36); M.append(m); on and gas_on(m, on)
    return M
def AIRC(col='#7fd0ff', base='#9fdcff', s=1.6, op=.75): return pmat(('airc', col, s, op), lambda: quiet((lambda n: (n.p(Base_Color=srgb(base), Roughness=.4, Emission_Color=srgb(col), Emission_Strength=s, Alpha=op), n.m)[1])(N('air'))))
COLD = lambda s=1.8, op=.8: AIRC('#7fd0ff', '#9fdcff', s, op); HOTA = lambda s=2.2, op=.85: AIRC('#ff8a24', '#ffb060', s, op)
def ann(n, r0, r1, x, seed=1, a=FULL, jx=.2):
    """points in a ring around the axis"""
    q = np.random.default_rng(seed); g = np.radians(q.uniform(*a, n)); r = np.sqrt(q.uniform(r0*r0, r1*r1, n)); return np.stack([np.full(n, float(x))+q.uniform(-jx, jx, n), r*np.cos(g), r*np.sin(g)], 1)
def path(P, m, parent, t0, t1, w=.012, L=.16, n=8, life=1.0, seed=1):
    w, L = w*.62, L*1.7
    """bright pulses running along a polyline (list of 3D points), n at a time"""
    P = [np.array(p, float) for p in P]; D_ = np.concatenate([[0], np.cumsum([np.linalg.norm(b-a) for a, b in zip(P, P[1:])])]); at = lambda s: np.array([np.interp(s*D_[-1], D_, [p[i] for p in P]) for i in range(3)])
    for i in range(n):
        o = mesh('pt', [(-w,0,-L/2),(0,-w,-L/2),(w,0,-L/2),(0,w,-L/2),(0,0,-L),(0,0,L*.1)], [(0,1,5),(1,2,5),(2,3,5),(3,0,5),(1,0,4),(2,1,4),(3,2,4),(0,3,4)], m, parent, False); o['nobake'] = 1; o.visible_shadow = False; o.rotation_mode = 'QUATERNION'; pq = None
        for t in np.arange(t0-.05, t1+.1, 1/30):
            s = ((t-t0)/life+i/n) % 1; p = at(s); d = Vector(at(min(1, s+.02))-at(max(0, s-.02))); qn = d.to_track_quat('Z', 'Y'); o.location = p; o.rotation_quaternion = qn; k = float(ss(s, 0, .08)*(1-ss(s, .92, 1)))+.001; o.scale = (k,k,k); [o.keyframe_insert(x, frame=F(t)) for x in ('location', 'rotation_quaternion', 'scale')]
        linear(o)
def turn(o, t0, t1, f, psi0=0.0, step=1/30):
    """spin about x at f(t) turns a second (number or function)"""
    fn = f if callable(f) else (lambda t: f); y = psi0
    for t in np.arange(t0-.1, t1+.2, step): o.rotation_euler = (y,0,0); o.keyframe_insert('rotation_euler', index=0, frame=F(t)); y += fn(t+step/2)*step*2*PI
    linear(o)
def root(z=AX, loc=(0,0), yaw=0.0): return empty('engine', (loc[0],loc[1],z), None, (0,0,yaw))
def fuelspray(parent, A, t0, t1, seed=4, r=.43, x=.07):
    """orange mist cones of small drops from the nozzles"""
    q = np.random.default_rng(seed); m = pmat(('fuel',), lambda: quiet((lambda n: (n.p(Base_Color=srgb('#ffb21a'), Roughness=.15, Emission_Color=srgb('#ff9a10'), Emission_Strength=.8), n.m)[1])(N('fuel')))); V, Fc = ico(1)
    for a in A:
        c = np.array([x, r*math.cos(a), r*math.sin(a)])
        for i in range(5):
            d = np.stack([q.uniform(.5, 1, 14), q.normal(0, .16, 14), q.normal(0, .16, 14)], 1); o = merged('fd', V, Fc, TRS(d*.10, q.uniform(.003, .0065, 14)[:, None]), m, parent); o['nobake'] = 1; o.visible_shadow = False; ph = i/5*.35; t = t0+ph
            o.scale = (.001,)*3; o.keyframe_insert('scale', frame=F(t-.03))
            while t < t1:
                for u in (0, 1): o.location = c+np.array([.02+.10*u,0,0]); o.scale = (.25+3.2*u,)*3; o.keyframe_insert('location', frame=F(t+u*.32)); o.keyframe_insert('scale', frame=F(t+u*.32))
                o.scale = (.001,)*3; o.keyframe_insert('scale', frame=F(t+.335)); t += .36
            linear(o)

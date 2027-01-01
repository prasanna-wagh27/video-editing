"""Tower crane that climbs inside a lift shaft (hammerhead, 50 m jib, 2 m mast), and the cranes that take it down: roof derrick, light derrick, hand crane, mobile crane.
Real metres. Shapes and counts follow common machines of this class; no maker's livery. Jib points along +x of the 'slew' empty."""
from arch import *
YEL, REDC, BLU, GRN = '#e6b012', '#c23a22', '#2a5f9e', '#3f7a52'
A = lambda *p: np.array(p, float)
def cpaint(c=YEL, chip=.6, rough=.44):
    """machine paint: sun-faded patches, chips down to primer and rust at edges, dust on top faces, rust runs"""
    def f():
        n = N('cpaint'); M = n.math; o = n.coord('Object'); g = n.add('NewGeometry'); s = n.add('SeparateXYZ'); n.l.new(g.outputs['Normal'], s.inputs[0]); a = n.noise(.9, 5, .62, o); b = n.noise(9, 7, .72, o); sc_, sr, sh = scn(n, 'white_rough_plaster', 1.6, c, .45); rs_, _, _ = scn(n, 'rusty_painted_metal', 2.2, c, .28, None, False); cc = n.mix(M('MULTIPLY', rgm(n, a, .35, .7), .55), sc_, rs_); cc = n.mix(M('MULTIPLY', rgm(n, a, .4, .7), .16), cc, n.mix(.5, srgb(c), srgb('#d8cfb8')))
        run = rgm(n, n.noise(2.0, 5, .7, n.coord('Object', (5,5,.35))), .58, .80); cc = n.mix(M('MULTIPLY', run, .35*chip), cc, srgb('#6a3c1e')); ch = rgm(n, b, .66, .70); cc = n.mix(M('MULTIPLY', ch, chip), cc, n.mix(a, srgb('#5d2f17'), srgb('#4a4643'))); up = rgm(n, s.outputs[2], .5, .95); cc = n.mix(M('MULTIPLY', M('MULTIPLY', up, rgm(n, a, .3, .6)), .30), cc, srgb('#a08d72'))
        n.p(Base_Color=cc, Roughness=M('ADD', rough, M('ADD', M('MULTIPLY', ch, .35), M('MULTIPLY', a, .15))), Coat_Weight=.06, Coat_Roughness=.35); n.bump(M('SUBTRACT', M('ADD', M('MULTIPLY', b, .2), M('MULTIPLY', sh, .10)), M('MULTIPLY', ch, .5)), .22, .005); return n.m
    return pmat(('cpaint', c, chip, rough), f)
steelm = lambda: alum('#8b8f92', .32, .95)
darkm = lambda: simple('#1d2023', .55, .5, name='cdark', bump=.1)
ropem = lambda: simple('#4a4b4c', .5, .7, name='crope')
galv = lambda: alum('#a9adaf', .45, .8)
cglass = lambda: simple('#0d1a20', .04, coat=1, spec=.8, name='cglass')
def warn():
    """yellow and black stripes"""
    return pmat(('warn',), lambda: (lambda n: (lambda s: (n.l.new(n.coord('Object'), s.inputs[0]), n.p(Base_Color=n.mix(n.math('GREATER_THAN', n.math('FRACT', n.math('MULTIPLY', n.math('ADD', n.math('ADD', s.outputs[0], s.outputs[1]), s.outputs[2]), 3.2)), .5), srgb('#e8ad12'), srgb('#15161a')), Roughness=.45), n.m)[2])(n.add('SeparateXYZ')))(N('warn')))
def obj(g, name, parent=None, loc=(0,0,0), bev=0):
    o = g.mesh(name); o.parent = parent; o.location = loc
    if bev: m = o.modifiers.new('b', 'BEVEL'); m.width = bev; m.segments = 2; m.limit_method = 'ANGLE'
    return o
X_, Y_ = (1.0, 0.0), (0.0, 1.0)
def bx(g, c, s, m): g.obox((c[0], c[1]), X_, Y_, -s[0]/2, s[0]/2, -s[1]/2, s[1]/2, c[2]-s[2]/2, c[2]+s[2]/2, m)
def rail_(g, P, m, h=1.05, mid=True):
    """handrail along points"""
    P = np.asarray(P, float); up = A(0,0,h); g.cyls(P[:-1]+up, P[1:]+up, .022, m, 6); mid and g.cyls(P[:-1]+up*.5, P[1:]+up*.5, .018, m, 6)
    for a, b in zip(P[:-1], P[1:]): k = max(1, int(round(np.linalg.norm(b-a)/1.5))); Q = a+(b-a)*np.linspace(0, 1, k+1)[:, None]; g.cyls(Q, Q+up, .022, m, 6)
# ------------------------------------------------------------------ lattice pieces
def mast_section(c=YEL, w=2.0, h=3.0, ladder=True, t=.17, fine=True):
    """one mast section, base at z = 0"""
    g = Geo(); m = cpaint(c); q = (w-t)/2; K = [A(x, y, 0) for x, y in ((-q,-q),(q,-q),(q,q),(-q,q))]; U = A(0,0,h); g.bars(K, [k+U for k in K], t, t, m)
    for i in range(4):
        a, b = K[i], K[(i+1) % 4]
        for z in (.10, h-.10): g.bars([a+A(0,0,z)], [b+A(0,0,z)], .09, .11, m)
        mid = (a+b)/2+A(0,0,h*.5); g.bars([a+A(0,0,.14), b+A(0,0,.14), mid, mid], [mid, mid, a+A(0,0,h-.14), b+A(0,0,h-.14)], .08, .08, m); g.bars([a+A(0,0,h*.5)], [b+A(0,0,h*.5)], .07, .07, m)
        if fine:
            n_ = (mid-A(0,0,h*.5))/np.linalg.norm(mid-A(0,0,h*.5)); d = (b-a)/np.linalg.norm(b-a); [g.obox((p+n_*.04)[:2], d[:2], n_[:2], -.17, .17, 0, .025, z_-.17, z_+.17, m) for p, z_ in ((mid, h*.5),)]
            for k, s in ((a, 1), (b, -1)): [g.obox((k+n_*.07)[:2], (d*s)[:2], n_[:2], .02, .32, 0, .022, z_-.16, z_+.16, m) for z_ in (.16, h-.16)]; [g.cyls([k+n_*.07+d*s*u_+A(0,0,z_)], [k+n_*.125+d*s*u_+A(0,0,z_)], .022, steelm(), 6) for z_ in (.10, .24, h-.24, h-.10) for u_ in (.12, .24)]
    if ladder: x, y = -.55, q-.28; g.cyls([A(x-.2,y,0), A(x+.2,y,0)], [A(x-.2,y,h), A(x+.2,y,h)], .02, galv(), 6); z = np.arange(.15, h, .3); g.cyls(np.c_[np.full(len(z), x-.2), np.full(len(z), y), z], np.c_[np.full(len(z), x+.2), np.full(len(z), y), z], .013, galv(), 6); ladder == 2 and g.obox((0,0), X_, Y_, -q, q, -.1, q, h-.05, h-.02, galv())
    return g
def truss(g, x0, x1, m, w=1.35, h=1.55, t=.11, bay=1.25, z0=0.0, walk=False):
    """triangular jib truss between x0 and x1: bottom chords at y = +-w/2, top chord at z0+h"""
    n = max(1, int(round((x1-x0)/bay))); x = np.linspace(x0, x1, n+1); xm = (x[:-1]+x[1:])/2; g.bars([A(x0,-w/2,z0), A(x0,w/2,z0), A(x0,0,z0+h)], [A(x1,-w/2,z0), A(x1,w/2,z0), A(x1,0,z0+h)], [t, t, t*1.15], [t, t, t*1.15], m); E = np.ones(n)
    for s in (-1, 1): L = np.c_[x[:-1], E*s*w/2, E*z0]; R_ = np.c_[x[1:], E*s*w/2, E*z0]; T = np.c_[xm, E*0, E*(z0+h)]; g.bars(np.r_[L, R_], np.r_[T, T], .058, .058, m)
    k = np.arange(n); s = np.where(k % 2, 1, -1); g.bars(np.c_[x, np.full(n+1, -w/2), np.full(n+1, z0)], np.c_[x, np.full(n+1, w/2), np.full(n+1, z0)], .06, .06, m); g.bars(np.c_[x[:-1], s*w/2, E*z0], np.c_[x[1:], -s*w/2, E*z0], .045, .045, m)
    for xe, d in ((x0, 1), (x1, -1)):
        for p in (A(xe,-w/2,z0), A(xe,w/2,z0), A(xe,0,z0+h)): g.obox(p[:2], X_, Y_, min(0, d*.26), max(0, d*.26), -t*.75, t*.75, p[2]-t*.8, p[2]+t*.8, m); g.cyls([p+A(d*.1,-.13,0)], [p+A(d*.1,.13,0)], .035, steelm(), 8)
    if walk: g.obox((0,0), X_, Y_, x0, x1, -.28, .28, z0+.05, z0+.08, galv())
def hookblock(parent, c=REDC, s=1.0):
    """two-sheave block with a forged hook; origin at the top of the block"""
    e = empty('hook', (0,0,0), parent); m = cpaint(c, .7); w = warn(); pts = [(-.34,0),(-.40,-.35),(-.26,-.82),(.26,-.82),(.40,-.35),(.34,0)]; [prism('hp', pts, y-.03, y+.03, w if abs(y) > .1 else m, e, .012) for y in (-.20, -.0, .20)]; [revolve('sh', [(.05,y-.05),(.26,y-.07),(.24,y-.02),(.24,y+.02),(.26,y+.07),(.05,y+.05)], steelm(), e, 32, (0,0,-.32)) for y in (-.10, .10)]; cyl('pn', (0,-.27,-.32), (0,.27,-.32), .06, steelm(), e, 16); box('sw', (.30,.26,.20), (0,0,-.90), m, e, .03)
    a = np.linspace(-.55*PI, 1.12*PI, 22); tk = [(0,0,-.98),(0,0,-1.10),(.015,0,-1.18)]; P = tk+[(-.19*math.sin(t)*1.0+0.0, 0, -1.40+.19*math.cos(t)) for t in np.linspace(.15, -4.3, 20)]; cu = tube('hk', P, .055, simple('#2f3236', .38, .9, name='hksteel', bump=.1), e, 5); [setattr(b, 'radius', float(np.interp(i, [0, 4, 11, 19, 22], [.9, 1.0, 1.35, .8, .45]))) for i, b in enumerate(cu.data.splines[0].bezier_points)]; e.scale = (s,)*3; return e
# ------------------------------------------------------------------ the big crane
NJ, JL = 5, 10.0           # jib sections
def tower_crane(parent=None, free=27.0, below=21.0, c=YEL, name='TOWER CRANE 01', lamp=0.0, ropes=True, fine=True):
    """origin = shaft axis at roof level. returns a dict of empties: root, lift (everything that climbs), mast[], slew, jib[], cjib, head, cab, cw[], ties, trolley, hook"""
    R = {}; root = empty('tc', (0,0,0), parent); L = empty('tc_lift', (0,0,0), root); R.update(root=root, lift=L, mast=[], jib=[], cw=[], free=free); m = cpaint(c); n = int(round((free+below)/3)); S = [obj(mast_section(c, ladder=1+(i % 2), fine=fine), 'mast%d' % i) for i in range(2)]
    for i in range(n): o = S[i % 2] if i < 2 else link(S[i % 2].copy()); o.parent = L; o.location = (0,0,-below+i*3.0); R['mast'].append(o)
    top = -below+n*3.0; R['top'] = top; g = Geo(); bx(g, (0,0,top+.20), (2.15,2.15,.4), m); [g.bars([A(x*.95,y*.95,top+.4)], [A(x*.75,y*.75,top+1.35)], .2, .2, m) for x in (-1, 1) for y in (-1, 1)]; bx(g, (0,0,top+1.42), (2.0,2.0,.16), m); g.cyls([A(0,0,top+1.5)], [A(0,0,top+1.64)], 1.12, steelm(), 48); rail_(g, [(-1.6,-1.6,top+.42),(1.6,-1.6,top+.42),(1.6,1.6,top+.42),(-1.6,1.6,top+.42),(-1.6,-1.6,top+.42)], galv()); [g.obox((0,0), X_, Y_, *q, top+.38, top+.42, galv()) for q in ((-1.6,1.6,-1.6,-1.08),(-1.6,1.6,1.08,1.6),(-1.6,-1.08,-1.08,1.08),(1.08,1.6,-1.08,1.08))]; R['ring'] = obj(g, 'slewbase', L)
    V = empty('slew', (0,0,top+1.64), L); R['slew'] = V; g = Geo(); t_ = 2*PI*np.arange(72)/72; g.obox((0,0), X_, Y_, -1.15, 1.15, -1.0, 1.0, .18, .52, m); g.cyls([A(0,0,0)], [A(0,0,.2)], 1.06, darkm(), 48); g.bars(np.c_[1.06*np.cos(t_), 1.06*np.sin(t_), np.full(72,.02)], np.c_[1.06*np.cos(t_), 1.06*np.sin(t_), np.full(72,.16)], .05, .05, steelm()); [bx(g, (x,.72,.85), (.45,.45,.7), darkm()) for x in (-.6, .6)]
    for x, y in ((-.85,-.8),(.85,-.8),(.85,.8),(-.85,.8)): g.bars([A(x,y,.5)], [A(x,y,2.6)], .18, .18, m)
    for z in (1.0, 2.5): g.bars([A(-.85,-.8,z),A(.85,-.8,z),A(.85,.8,z),A(-.85,.8,z)], [A(.85,-.8,z),A(.85,.8,z),A(-.85,.8,z),A(-.85,-.8,z)], .11, .13, m)
    g.bars([A(-.85,-.8,.6),A(.85,.8,.6)], [A(.85,-.8,2.4),A(-.85,.8,2.4)], .09, .09, m); R['turn'] = obj(g, 'turntable', V); JZ = 1.55; R['JZ'] = JZ
    # cathead
    H = empty('head', (0,0,0), V); R['head'] = H; g = Geo(); ap = [A(x*.16,y*.30,9.6) for x, y in ((-1,-1),(1,-1),(1,1),(-1,1))]; ft = [A(x*.85,y*.8,2.6) for x, y in ((-1,-1),(1,-1),(1,1),(-1,1))]; g.bars(ft, ap, .15, .15, m); ks = np.linspace(0, 1, 6)
    for i in range(4):
        for j in range(5): a0, a1, b0, b1 = [ft[q]+(ap[q]-ft[q])*ks[w_] for q, w_ in ((i, j), (i, j+1), ((i+1) % 4, j), ((i+1) % 4, j+1))]; g.bars([a1, a0 if j % 2 else b0], [b1, b1 if j % 2 else a1], .06, .06, m)
    bx(g, (0,0,9.72), (.55,.85,.28), m); [g.cyls([A(x,-.45,9.75)], [A(x,.45,9.75)], .09, steelm(), 12) for x in (-.18, .18)]; g.cyls([A(0,0,9.8)], [A(0,0,11.0)], .03, galv(), 6); g.cyls([A(0,0,11.0)], [A(0,0,11.18)], .09, simple('#c01a10', .2, emit='#ff2a14', es=3+8*lamp, name='avl'), 12); x_ = [A(.45-.05*i, -.2, 2.8+i*.3) for i in range(22)]; g.cyls([q-A(0,.18,0) for q in x_], [q+A(0,.18,0) for q in x_], .012, galv(), 5); obj(g, 'cathead', H)
    # counter jib
    Cj = empty('cjib', (0,0,0), V); R['cjib'] = Cj; g = Geo(); [(g.obox((0,y), X_, Y_, -14.5, -.95, -.09, .09, JZ-.05, JZ+.0, m), g.obox((0,y), X_, Y_, -14.5, -.95, -.09, .09, JZ+.34, JZ+.39, m), g.obox((0,y), X_, Y_, -14.5, -.95, -.02, .02, JZ, JZ+.34, m)) for y in (-.75, .75)]; x = np.arange(-14.3, -1, 1.45); g.bars(np.c_[x, np.full(len(x), -.75), np.full(len(x), JZ+.17)], np.c_[x, np.full(len(x), .75), np.full(len(x), JZ+.17)], .08, .12, m); g.obox((0,0), X_, Y_, -11.3, -1, -1.35, 1.35, JZ+.40, JZ+.44, galv()); [rail_(g, [(-11.3,y,JZ+.44), (-1.1,y,JZ+.44)], galv()) for y in (-1.33, 1.33)]
    zf = JZ+.44; g.cyls([A(-8.2,-.55,zf+.62)], [A(-8.2,.55,zf+.62)], .36, ropem(), 28); [g.cyls([A(-8.2,y-.03,zf+.62)], [A(-8.2,y+.03,zf+.62)], .55, m, 32) for y in (-.58, .58)]; bx(g, (-8.2,0,zf+.10), (1.5,1.5,.2), darkm()); bx(g, (-7.1,.3,zf+.45), (.9,.55,.6), simple('#2f6aa3', .4, .2, name='mot')); g.cyls([A(-7.1,.0,zf+.5)], [A(-7.1,-.5,zf+.5)], .25, darkm(), 16); bx(g, (-4.9,-.75,zf+.95), (1.7,.6,1.8), simple('#d5d6d2', .4, .2, name='ecab', bump=.1)); [bx(g, (-5.3+i*.8,-1.06,zf+.95), (.72,.02,1.6), simple('#c6c8c5', .4, .2, name='ecd')) for i in (0, 1)]; bx(g, (-4.9,-1.08,zf+1.4), (.16,.02,.16), simple('#e0b010', .5, name='haz')); obj(g, 'cj', Cj)
    for i in range(4):
        g = Geo(); cc = concrete('#b9b5ab', 2.2, 1.2); x = -14.1+i*.66; g.obox((x,0), X_, Y_, 0, .58, -.66, .66, JZ-2.5, JZ+.62, cc); g.obox((x,0), X_, Y_, .05, .53, -1.0, 1.0, JZ+.42, JZ+.66, cc); [g.cyls([A(x+.29,y,JZ+.62)], [A(x+.29,y,JZ+.86)], .035, steelm(), 6) for y in (-.4, .4)]; o = obj(g, 'cw%d' % i, V, bev=.03); R['cw'].append(o)
    # name board on the counter jib
    from PIL import ImageFont
    def dr(d, Fn, im): d.rectangle([0,0,1500,250], fill='#f3f1ea'); d.rectangle([0,0,1500,14], fill='#12336b'); d.rectangle([0,236,1500,250], fill='#12336b'); d.text((750,128), 'PRASANNA EXPLAINS', font=Fn(160), fill='#12336b', anchor='mm')
    png = paint('craneboard', (1500,250), dr); [box('bdb', (6.1,.03,1.06), (-4.4, y*1.355, JZ+1.02), galv(), Cj, 0) for y in (-1, 1)]; [pic(png, 6.0, 1.0, (-4.4, y*1.38, JZ+1.02), (PI/2,0,0 if y < 0 else PI), Cj, 0, .45, False, 'board') for y in (-1, 1)]
    # cab
    Cb = empty('cab', (1.1,-1.75,.55), V); R['cab'] = Cb; W_ = cpaint('#e7e5dd', .3); box('fl', (2.1,1.45,.14), (0,0,0), m, Cb, .03); box('rf', (2.2,1.55,.12), (-.02,0,2.1), W_, Cb, .04); [box('po', (.07,.07,2.0), (x,y,1.05), W_, Cb, .015) for x, y in ((-1.0,-.68),(-1.0,.68),(.98,-.68),(.98,.68),(.1,-.68))]; box('gf', (.03,1.30,1.9), (1.0,0,1.05), cglass(), Cb, .0, rot=(0,-.06,0)); [box('gs', (1.9,.02,1.25), (0,y,1.40), cglass(), Cb, 0) for y in (-.69, .69)]; [box('pl', (1.95,.05,.62), (0,y,.42), W_, Cb, .01) for y in (-.69, .69)]; box('bk', (.05,1.38,1.9), (-1.02,0,1.05), W_, Cb, .01); box('ac', (.55,.8,.35), (-.5,0,2.33), simple('#dcdcd6', .5, name='cac', bump=.1), Cb, .04); box('seat', (.5,.5,.9), (-.2,0,.6), darkm(), Cb, .08); tube('wip', [(1.04,-.1,.35),(1.08,.15,1.1)], .012, darkm(), Cb); g = Geo(); g.bars([A(-.9,1.0,-.05)], [A(.9,1.0,-.05)], .1, .1, m); rail_(g, [(-1.05,-.72,.05),(-2.0,-.72,.05),(-2.0,.9,.05)], galv()); g.obox((0,0), X_, Y_, -2.0, -1.05, -.72, .9, .0, .05, galv()); obj(g, 'cabw', Cb)
    # jib
    for i in range(NJ): g = Geo(); x0 = .95 if i == 0 else i*JL; truss(g, x0, (i+1)*JL, m, t=.13-.012*i, z0=JZ-.02, walk=(i == 0)); i == NJ-1 and (g.cyls([A(50.2,-.35,JZ+.1)], [A(50.2,.35,JZ+.1)], .22, steelm(), 20), bx(g, (50.2,0,JZ+.1), (.5,1.3,.12), m), g.cyls([A(49.9,0,JZ+1.5)], [A(49.9,0,JZ+2.6)], .025, galv(), 6), g.cyls([A(49.9,0,JZ+2.6)], [A(49.9,0,JZ+2.76)], .08, simple('#c01a10', .2, emit='#ff2a14', es=3+8*lamp, name='avl'), 10)); R['jib'].append(obj(g, 'jib%d' % i, V))
    T = empty('ties', (0,0,0), V); R['ties'] = T; g = Geo(); hz = 9.75
    for x in (18.0, 38.0): a, b = A(.18,0,hz), A(x,0,JZ+1.6); [g.bars([a+A(0,y,0)], [b+A(0,y,0)], .05, .09, m) for y in (-.16, .16)]; k = int(np.linalg.norm(b-a)/6); P = a+(b-a)*np.linspace(0, 1, k+1)[1:-1, None]; len(P) and g.obox((0,0), X_, Y_, P[:,0]-.18, P[:,0]+.18, -.22, .22, P[:,2]-.07, P[:,2]+.07, m)
    [g.bars([A(-.18,y*.4,hz)], [A(-13.0,y*.75,JZ+.5)], .05, .09, m) for y in (-1, 1)]; obj(g, 'tie', T)
    # trolley, ropes, hook
    Tr = empty('trolley', (30,0,JZ-.14), V); R['trolley'] = Tr; g = Geo(); [g.bars([A(-.8,y,0)], [A(.8,y,0)], .10, .14, m) for y in (-.62, .62)]; [g.bars([A(x,-.62,0)], [A(x,.62,0)], .09, .12, m) for x in (-.75, 0, .75)]; [g.cyls([A(x,y-.05,.18)], [A(x,y+.05,.18)], .12, steelm(), 16) for x in (-.6, .6) for y in (-.72, .72)]; [g.cyls([A(x,-.09,-.06)], [A(x,.09,-.06)], .20, steelm(), 20) for x in (-.42, .42)]; g.obox((0,0), X_, Y_, -.9, .9, .68, 1.2, -.08, -.04, galv()); rail_(g, [(-.9,1.2,-.04), (.9,1.2,-.04)], galv()); obj(g, 'troll', Tr); R['hook'] = hookblock(Tr); R['hook'].location = (0,0,-18); R['falls'] = []
    for x in (-.42, .42): r_ = cyl('fall', (0,0,-1), (0,0,0), .016, ropem(), Tr, 8, 0); r_.location = (x*.75,0,-.1); R['falls'].append(r_)
    if ropes: g = Geo(); g.cyls([A(-8.2,0,JZ+1.4), A(.1,0,JZ+1.9), A(1,.12,JZ+.02), A(1,-.12,JZ+.02)], [A(.1,0,JZ+1.9), A(1.2,0,JZ+.05), A(50,.12,JZ+.02), A(50,-.12,JZ+.02)], .012, ropem(), 6); R['rope'] = obj(g, 'rope', V)
    hookto(R, 18); return R
def hookto(R, d, t=None):
    """hook hangs d metres under the trolley (keyed when t is given)"""
    h = R['hook']; h.location[2] = -d
    for r in R['falls']: r.rotation_euler = (0,0,0); r.scale = (1,1,d-.35); r.location[2] = -d+.3
    if t is not None:
        h.keyframe_insert('location', frame=F(t)); [(r.keyframe_insert('scale', frame=F(t)), r.keyframe_insert('location', frame=F(t))) for r in R['falls']]
# ------------------------------------------------------------------ climbing gear
def collar(c='#b4462c', w=3.9, beam=.42, span=6.4, pins=True):
    """steel frame on a floor: two I-beams across the shaft, box ring around the mast, guide shoes, locking pins. origin = mast axis, top of the slab"""
    g = Geo(); m = cpaint(c, .55); ib = lambda y: (g.obox((0,y), X_, Y_, -span/2, span/2, -.17, .17, 0, .035, m), g.obox((0,y), X_, Y_, -span/2, span/2, -.17, .17, beam-.035, beam, m), g.obox((0,y), X_, Y_, -span/2, span/2, -.015, .015, .035, beam-.035, m), g.obox((0,y), X_, Y_, np.arange(-span/2+.5, span/2, .9), np.arange(-span/2+.5, span/2, .9)+.02, -.16, .16, .035, beam-.035, m)); ib(-1.32); ib(1.32)
    [g.obox((x,0), X_, Y_, -.15, .15, -1.15, 1.15, .04, beam-.04, m) for x in (-1.24, 1.24)]; r = 1.02
    for x in (-1, 1):
        for y in (-1, 1): bx(g, (x*1.075,y*1.075,beam+.16), (.13,.13,.5), steelm()); bx(g, (x*1.2,y*1.2,beam+.10), (.26,.26,.22), m); pins and g.cyls([A(x*1.55,y*.55,beam+.12)], [A(x*.86,y*.55,beam+.12)], .06, steelm(), 16); bx(g, (x*1.38,y*.55,beam+.12), (.26,.26,.24), m); bx(g, (x*(span/2-.3),y*1.32,beam+.04), (.4,.42,.06), darkm()); g.cyls([A(x*(span/2-.3)+u,y*1.32+v,beam+.04) for u in (-.13,.13) for v in (-.13,.13)], [A(x*(span/2-.3)+u,y*1.32+v,beam+.13) for u in (-.13,.13) for v in (-.13,.13)], .026, steelm(), 6)
    return obj(g, 'collar', None, bev=.006)
def jack(ext=1.0, c=BLU, name='jack'):
    """hydraulic cylinder that pushes the crane up: barrel (base at z=0), chrome rod driven by the returned empty"""
    e = empty(name); cyl('brl', (0,0,.25), (0,0,2.5), .17, cpaint(c, .35), e, 40, .012); cyl('cap', (0,0,2.42), (0,0,2.58), .205, cpaint(c, .35), e, 40, .015); cyl('bot', (0,0,.16), (0,0,.34), .205, cpaint(c, .35), e, 40, .015); revolve('ey', [(.05,-.1),(.15,-.1),(.15,.1),(.05,.1)], steelm(), e, 28, (0,0,.06)); [cyl('bo', (.175*math.cos(a), .175*math.sin(a), 2.58), (.175*math.cos(a), .175*math.sin(a), 2.62), .02, steelm(), e, 6) for a in np.arange(8)*PI/4]
    r = empty('rod', (0,0,0), e); cyl('rd', (0,0,.6), (0,0,2.75), .095, simple('#dfe3e6', .09, 1.0, name='rodchr'), r, 40, .004); box('hd', (.38,.34,.26), (0,0,2.86), cpaint('#b4462c', .4), r, .03); cyl('hp', (0,-.25,2.86), (0,.25,2.86), .05, steelm(), r, 20, .004)
    [tube('hose', [(.17,s*.05,z),(.34,s*.10,z+.05),(.42,s*.14,z-.5),(.40,s*.2,-.25),(.8,s*.3,-.38)], .026, simple('#131416', .6, name='hose', bump=.2), e, 4) for s, z in ((1, 2.3), (-1, .45))]; [cyl('nip', (.14,s*.05,z), (.22,s*.05,z), .04, simple('#b08a3c', .3, .9, name='brass'), e, 12) for s, z in ((1, 2.3), (-1, .45))]; e['rod'] = r.name; return e, r
# ------------------------------------------------------------------ cranes that take it down
def lat4(g, P0, P1, w0, w1, m, t=.06, bay=.8):
    """square lattice boom from P0 to P1, tapered at both ends"""
    P0, P1 = A(*P0), A(*P1); d = P1-P0; L = np.linalg.norm(d); d = d/L; s = np.cross(d, A(0,0,1)); s = s/np.linalg.norm(s) if np.linalg.norm(s) > .05 else A(0,1,0); u = np.cross(s, d); n = max(2, int(round(L/bay))); k = np.linspace(0, 1, n+1); W = np.interp(k, [0, .18, .82, 1], [w0*.45, w0, w1, w1*.35])/2; c = [P0+d*(k*L)[:, None]+(s*a+u*b)*W[:, None] for a, b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for i in range(4): a, b = c[i], c[(i+1) % 4]; g.bars(a[:-1], a[1:], t, t, m); g.bars(a, b, t*.65, t*.65, m); z = np.arange(n) % 2 == 0; g.bars(np.where(z[:, None], a[:-1], b[:-1]), np.where(z[:, None], b[1:], a[1:]), t*.6, t*.6, m)
def winch(g, x, y, z, s, m, c2=None): g.cyls([A(x,y-.42*s,z+.42*s)], [A(x,y+.42*s,z+.42*s)], .24*s, ropem(), 24); [g.cyls([A(x,y+q-.02,z+.42*s)], [A(x,y+q+.02,z+.42*s)], .40*s, m, 28) for q in (-.44*s, .44*s)]; bx(g, (x,y,z+.05*s), (1.1*s,1.2*s,.1*s), m); [bx(g, (x,y+q,z+.25*s), (.5*s,.05*s,.42*s), m) for q in (-.52*s, .52*s)]; bx(g, (x-.62*s,y,z+.35*s), (.55*s,.5*s,.5*s), c2 or darkm())
def derrick(c=REDC, boom=19.0, mast=6.5, s=1.0, ang=52, parent=None):
    """stiff-leg roof derrick: steel grillage, mast, two raking legs, luffing lattice boom (+x), winches, hook. boom angle in degrees. returns root, slew, boom(empty), hook, falls"""
    R = {}; e = empty('der', (0,0,0), parent); m = cpaint(c, .4); g = Geo(); st = cpaint('#6f7377', .5); L = 7.0*s
    for a in (PI*.75, -PI*.75): d = A(math.cos(a), math.sin(a), 0); q = (-math.sin(a), math.cos(a)); g.obox((0,0), d[:2], q, -.4, L, -.16*s, .16*s, .12, .16, st); g.obox((0,0), d[:2], q, -.4, L, -.16*s, .16*s, .44*s, .48*s, st); g.obox((0,0), d[:2], q, -.4, L, -.02, .02, .16, .46*s, st); [g.obox((0,0), d[:2], q, x-.3*s, x+.3*s, -.35*s, .35*s, 0, .12, concrete('#a9a59b', 2)) for x in (0, L*.5, L*.95)]; lat4(g, d*(L-.3)+A(0,0,.5*s), A(0,0,mast), .42*s, .42*s, m, .07*s, .7*s); g.obox((0,0), d[:2], q, L-.9*s, L-.0, -.9*s, .9*s, .5*s, 1.7*s, concrete('#aaa69c', 2.2))
    g.obox((0,0), X_, Y_, -L*.70, -L*.70+.3*s, -L*.7, L*.7, .2, .5*s, st); winch(g, -L*.42, 0, .5*s, 1.0*s, m); g.obox((0,0), X_, Y_, -L*.6, -.4, -.5*s, .5*s, .46*s, .5*s, galv()); bx(g, (0,0,.3), (1.2*s,1.2*s,.5), st); R['base'] = obj(g, 'dbase', e)
    V = empty('dslew', (0,0,.55*s), e); g = Geo(); lat4(g, (0,0,.1), (0,0,mast-.6*s), .75*s, .75*s, m, .09*s, .7*s); g.cyls([A(0,0,0)], [A(0,0,.15)], .55*s, steelm(), 32); g.cyls([A(0,0,mast-.7*s)], [A(0,0,mast-.3*s)], .2*s, steelm(), 20); obj(g, 'dmast', V); B_ = empty('dboom', (.45*s,0,.45*s), V); B_.rotation_euler = (0,-math.radians(ang),0); g = Geo(); lat4(g, (0,0,0), (boom,0,0), .78*s, .78*s, m, .075*s, .85*s); g.cyls([A(boom,-.25*s,0)], [A(boom,.25*s,0)], .24*s, steelm(), 24); obj(g, 'dboomm', B_); R.update(root=e, slew=V, boom=B_, L=boom, s=s, mast=mast); luff(R, ang); return R
def luff(R, ang, drop=None):
    """boom angle, luffing ropes and hook; static"""
    V, B_, s, L, mast = R['slew'], R['boom'], R['s'], R['L'], R['mast']; B_.rotation_euler = (0,-math.radians(ang),0); tip = A(.45*s+L*math.cos(math.radians(ang)), 0, .45*s+L*math.sin(math.radians(ang))); R['tip'] = tip
    if 'lr' in R: D().objects.remove(R['lr'], do_unlink=True)
    g = Geo(); g.cyls([A(0,y,mast-.5*s) for y in (-.12*s, .12*s)], [tip+A(-.2,y,.05) for y in (-.12*s, .12*s)], .014*s+.004, ropem(), 6); g.cyls([A(-.1,0,mast-.5*s)], [A(-2.8*s,0,.6*s)], .014*s+.004, ropem(), 6); R['lr'] = obj(g, 'lr', V)
    if 'hook' not in R: R['hook'] = hookblock(V, '#d9a514', .8*s); R['falls'] = [cyl('fall', (0,0,-1), (0,0,0), .011+.004*s, ropem(), V, 8, 0) for _ in range(2)]
    R['hook'].location = (tip[0], 0, 0); [setattr(r, 'location', (tip[0]+x*s, 0, 0)) for r, x in zip(R['falls'], (-.2, .2))]; dhook(R, drop if drop is not None else 6*s)
def dhook(R, d, t=None):
    z = R['tip'][2]-.2*R['s']; h = R['hook']; h.location[2] = z-d
    for r in R['falls']: r.location[2] = z-d; r.scale = (1,1,d)
    if t is not None: h.keyframe_insert('location', frame=F(t)); [(r.keyframe_insert('scale', frame=F(t)), r.keyframe_insert('location', frame=F(t))) for r in R['falls']]
def handcrane(c=GRN, parent=None):
    """last one: bolted tube crane about 2.6 m high with a hand winch. returns list of (name, object) parts that come apart"""
    e = empty('hc', (0,0,0), parent); m = cpaint(c, .5); P = {}
    def part(k, fn, loc=(0,0,0)): g = Geo(); fn(g); P[k] = obj(g, 'hc_'+k, e, loc, .004)
    part('base', lambda g: ([g.obox((0,0), (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)), 0, 1.15, -.05, .05, .04, .14, m) for a in np.arange(3)*2*PI/3+PI/3], g.cyls([A(0,0,.04)], [A(0,0,.55)], .085, m, 24), [g.cyls([A(1.08*math.cos(a),1.08*math.sin(a),0)], [A(1.08*math.cos(a),1.08*math.sin(a),.04)], .09, darkm(), 16) for a in np.arange(3)*2*PI/3+PI/3]))
    part('post', lambda g: (g.cyls([A(0,0,.45)], [A(0,0,2.35)], .062, m, 24), g.cyls([A(0,0,.55)], [A(0,0,.60)], .10, steelm(), 20))); part('arm', lambda g: (g.bars([A(-.25,0,2.30)], [A(1.75,0,2.62)], .09, .13, m), g.bars([A(.05,0,1.45)], [A(.85,0,2.42)], .05, .05, m), g.cyls([A(1.75,-.06,2.58)], [A(1.75,.06,2.58)], .09, steelm(), 24)))
    part('winch', lambda g: (g.cyls([A(-.16,-.14,1.25)], [A(-.16,.14,1.25)], .075, ropem(), 20), [g.cyls([A(-.16,y-.01,1.25)], [A(-.16,y+.01,1.25)], .13, m, 24) for y in (-.15, .15)], g.bars([A(-.16,.2,1.25)], [A(-.38,.2,1.50)], .03, .03, steelm()), g.cyls([A(-.38,.2,1.50)], [A(-.38,.36,1.50)], .022, simple('#15161a', .6, name='grip'), 12)))
    part('rope', lambda g: g.cyls([A(-.10,0,1.28), A(.0,0,2.45), A(1.83,0,2.58)], [A(.0,0,2.45), A(1.75,0,2.70), A(1.83,0,1.55)], .007, ropem(), 6)); h = hookblock(e, '#d9a514', .22); h.location = (1.83,0,1.56); P['hook'] = h; P['root'] = e; return P
def mobile_crane(boom=52.0, ang=74, c='#e8e6de', c2='#1f5f9c', parent=None):
    """all-terrain crane, nose +x, telescopic boom over the rear"""
    e = empty('mob', (0,0,0), parent); m, b = cpaint(c, .25, .3), cpaint(c2, .25, .3); K = darkm(); box('ch', (13.2,1.5,.55), (0,0,1.35), K, e, .05); box('dk', (12.4,2.75,.14), (-.3,0,1.72), simple('#5b6064', .6, .3, name='mdk', bump=.3), e, .02); prism('cb', [(5.0,.75),(7.1,.75),(7.2,1.6),(6.95,2.95),(6.6,3.12),(5.0,3.12)], -1.35, 1.35, m, e, .08); prism('ws', [(7.19,1.72),(7.24,1.72),(7.0,2.86),(6.95,2.86)], -1.2, 1.2, cglass(), e, .01); [prism('sg', [(5.5,1.75),(6.95,1.75),(6.75,2.8),(5.5,2.8)], y*1.355-.005, y*1.355+.005, cglass(), e, 0) for y in (-1, 1)]; box('st', (12,2.78,.18), (-.6,0,1.55), b, e, .02); box('bp', (.3,2.7,.5), (7.15,0,.85), b, e, .06); [ell_lamp(e, 7.28, y, .95) for y in (-1.05, 1.05)]
    for x in (5.4, 3.7, -.6, -2.3, -4.0): [cars.wheel(e, x, y*1.12, .72, .5, y, '#a9adb0') for y in (-1, 1)]
    for x in (1.6, -5.9):
        box('ot', (.42,6.6,.36), (x,0,1.05), m, e, .03); [(cyl('oj', (x,y*3.2,.2), (x,y*3.2,1.5), .11, steelm(), e, 20), box('op', (.9,.9,.14), (x,y*3.2,.10), K, e, .03), box('wd', (1.3,1.3,.1), (x,y*3.2,.03), simple('#7a5a38', .8, name='wdp', bump=.3), e, .01)) for y in (-1, 1)]
    V = empty('mslew', (-2.2,0,1.85), e); box('sp', (5.2,2.3,.9), (-.3,0,.6), m, V, .08); box('cw', (1.5,2.7,1.5), (-3.2,0,.85), b, V, .08); box('oc', (1.9,.95,1.7), (1.5,1.45,.95), m, V, .07); box('og', (1.5,.02,.9), (1.6,1.93,1.3), cglass(), V, 0); box('og2', (.03,.8,1.2), (2.46,1.45,1.15), cglass(), V, .0); B_ = empty('mboom', (-1.6,0,1.5), V); B_.rotation_euler = (0,-math.radians(ang),0); n = 5; l0 = 12.5; st = (boom-l0)/(n-1); x = 0
    for i in range(n): w, h = .95-i*.13, 1.15-i*.15; x1 = l0+i*st; prism('tb%d' % i, [(max(0,x-1.5),-h/2),(x1,-h/2),(x1,h/2),(max(0,x-1.5),h/2)], -w/2, w/2, m if i else b, B_, .05); box('tc', (.30,w+.10,h+.10), (x1-.12,0,0), b, B_, .03); x = x1
    box('hd', (.9,.5,.9), (boom+.2,0,-.1), m, B_, .05); revolve('hs', [(.05,-.1),(.3,-.14),(.3,.14),(.05,.1)], steelm(), B_, 24, (boom+.35,0,-.3)); a = math.radians(ang); cyl('lc', (1.2,0,.3), (-1.6+7.5*math.cos(a), 0, 1.5+7.5*math.sin(a)-.5), .19, steelm(), V, 24); cyl('lb', (1.2,0,.3), (-1.6+4.5*math.cos(a)+.9, 0, 1.5+4.4*math.sin(a)-.9), .26, b, V, 24); return dict(root=e, slew=V, tip=(-2.2-1.6+(boom+.35)*math.cos(a), 0, 1.85+1.5+(boom+.35)*math.sin(a)))
def ell_lamp(e, x, y, z): box('hl', (.06,.42,.22), (x,y,z), simple('#eef3f6', .08, coat=1, emit='#fff3d8', es=.5, name='mhl'), e, .03)

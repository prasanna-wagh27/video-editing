"""Props of the panipuri-hisab reel (full-size 3D, bright colours): puri, matka, cart, coins, clock, signs. Sets and people: psets.py.
Shared kit (materials, steam, text, sweep backdrop, pawns, tags) comes from godva-amruttulya/blender (kit.py, gprops.py) and vadapav-brand (props.py). Everything is at real size."""
import sys, os
ME = os.path.dirname(os.path.abspath(__file__)); GD = os.path.abspath(ME+'/../../godva-amruttulya/blender'); sys.path.insert(0, GD)
import gprops as G; from gprops import *; from gprops import _goo, _crumb; import kit, props as V
HERE = ME; kit.TX = ME+'/tex'; kit.FD = os.path.abspath(ME+'/../fonts'); os.makedirs(kit.TX, exist_ok=True)
YEL, PINK, TURQ, BLUE, ORG, GRN, VIO, REDC, NAVY, WHITE = '#ffbf00', '#ff1f74', '#00b3a6', '#1545ff', '#ff5a0a', '#12a83f', '#6a17d6', '#e80f28', '#150a45', '#ffffff'
DG = str.maketrans('0123456789', '०१२३४५६७८९')
def mr(n):
    """1234567 -> १२,३४,५६७"""
    s = str(int(n)); h, t = s[:-3], s[-3:]; p = []
    while h: p.insert(0, h[-2:]); h = h[:-2]
    return ','.join(p+[t]).translate(DG)
def gl(c, r=.22, coat=.9): return simple(c, r, coat=coat, name='gl'+c)
def mt(c, r=.55): return simple(c, r, name='mt'+c)
# ------------------------------------------------------------------ backdrop
def cycb(c, k=1.0, hl=None, spot=True):
    """bright one-colour sweep; hl = lighter halo behind the subject"""
    cyc(c, None, k, .38, '#ffffff', '#fff2dc', hl)
def night(c='#2a0f7a', hl='#ff3d8f', k=.55): cyc(c, None, k, .30, '#ffe9d0', '#ff9ad0', hl)
def sunny(loc=(.0,1.45,.62), R=.17, parent=None, rays=14, t=None, es=1.5):
    """toy sun: disc and rays"""
    e = empty('sun', loc, parent); revolve('d', [(.0001,-.02),(R,-.02),(R+.008,0),(R,.02),(.0001,.02)], emis('#ffc400', es), e, 72, axis='Y'); r = empty('rs', (0,0,0), e)
    for i in range(rays): a = 2*PI*i/rays; box('ry', (R*.17,.018,R*(.42 if i % 2 else .30)), ((R*1.42)*math.sin(a),0,(R*1.42)*math.cos(a)), emis('#ff9d00', es), r, .006, (0,a,0))
    if t: keys(r, 'rotation_euler', [(t[0], (0,0,0)), (t[1], (0,.35*(t[1]-t[0]),0))], True)
    return e
def moon(loc, R=.12, parent=None): e = empty('moon', loc, parent); o = kit._orb((0,0,0), R, '#fff2c0', 1.6); o.parent = e; return e
# ------------------------------------------------------------------ puri
def _pcrust():
    def f():
        n = N('puric'); v = n.coord(); a = n.noise(60, 6, .62, v); b = n.noise(150, 4, .7, v); g = n.noise(420, 3, .6, v)
        c = n.mix(n.ramp(a, .30, .70), srgb('#c97a04'), srgb('#ffbe2e')); c = n.mix(n.math('MULTIPLY', n.ramp(n.noise(95, 4, .6, v), .60, .70), .8), c, srgb('#8a3304')); c = n.mix(n.math('MULTIPLY', n.ramp(g, .62, .8), .30), c, srgb('#ffd873'))
        n.p(Base_Color=c, Roughness=.30, Coat_Weight=.5, Coat_Roughness=.16, Subsurface_Weight=0); n.bump(n.math('ADD', n.math('MULTIPLY', a, .5), n.math('MULTIPLY', b, .8)), .55, .0009); return n.m
    return mat(('puric',), f)
PR = .024
def _pshell(seed, hole):
    """crisp hollow ball, a little flat; hole = a jagged thumb hole on top. inner wall included"""
    nu, nv = 84, 44; q0 = .84 if hole else 0.0; VV = []
    rim = lambda t: q0+(.10*MN_.noise(Vector((math.cos(t)*2.6+seed*3, math.sin(t)*2.6, 1)))+.09*MN_.noise(Vector((math.cos(t)*7+seed, math.sin(t)*7, 4))) if hole else 0)
    for sd, k in ((0, 1.0), (1, .945)) if hole else ((0, 1.0),):
        for j in range(nv+1):
            for i in range(nu):
                t = 2*PI*i/nu; r0 = rim(t); p = r0+(PI-r0)*j/nv; d = Vector((math.sin(p)*math.cos(t), math.sin(p)*math.sin(t), math.cos(p))); h = .030*MN_.noise(d*1.5+Vector((seed*2.3,0,0)))+.010*MN_.noise(d*4+Vector((seed,2,0)))+.055*max(0, MN_.noise(d*6.5+Vector((0,seed,0)))-.28); R = PR*(k+h)
                VV.append((d.x*R, d.y*R, d.z*R*.88))
    Fc = []; n1 = (nv+1)*nu
    for sd in range(2 if hole else 1):
        for j in range(nv):
            for i in range(nu): a = sd*n1+j*nu+i; b = sd*n1+j*nu+(i+1) % nu; q = (a, a+nu, b+nu, b); Fc.append(q if sd == 0 else q[::-1])
    if hole: Fc += [(i, (i+1) % nu, n1+(i+1) % nu, n1+i) for i in range(nu)]
    return VV, Fc
def _pi(key, fn, parent):
    """mesh cached per scene"""
    if key in MESHC and MESHC[key].name in D().meshes: return link(D().objects.new(key, MESHC[key]), parent)
    o = fn(); MESHC[key] = o.data; return o
def puri(loc=(0,0,0), parent=None, s=1.0, rot=(0,0,0), seed=1):
    """whole puri, centred"""
    sd = seed % 5; e = _pi('puri%d' % sd, lambda: mesh('pu', *_pshell(sd, False), _pcrust(), parent, True, angle=180), parent); e.location = loc; e.rotation_euler = rot; e.scale = (s,)*3; return e
def pani_m(c1='#3f9a12', c2='#7ccb1f', name='pani'):
    def f(): n = N(name); v = n.coord(); a = n.noise(30, 5, .6, v); b = n.noise(190, 3, .7, v); n.p(Base_Color=n.mix(n.math('MULTIPLY', n.ramp(b, .60, .68), .8), n.mix(n.ramp(a, .3, .7), srgb(c1), srgb(c2)), srgb('#1e5a0a')), Roughness=.05, Coat_Weight=1.0, Coat_Roughness=.03, Emission_Color=srgb(c2), Emission_Strength=.10); n.bump(a, .25, .003); return n.m
    return mat(('panim', name), f)
def ragda_m(): return island('ragda', ('#f0b63c','#ffd46a','#e59a24','#ffe08e'), .35, 0, .5)
def sev_m(): return island('sevm', ('#ffb81f','#ffcf4a','#f59a0c'), .5)
def bits(P, nr, bm, m, parent, s, seed=1, tilt=.5):
    r = np.random.default_rng(seed); n = len(P); VV, Fc = kit._merge(bm[0], bm[1], kit._mats(kit._basis(nr, r.uniform(0, 6.28, n), np.full(n, tilt), r), P, r.uniform(*s, n))); return kit._obj('bt', VV, Fc, m, parent)
def dome(R, H, n, r): q = np.sqrt(r.uniform(0, 1, n)); t = r.uniform(0, 6.28, n); return np.stack([R*q*np.cos(t), R*q*np.sin(t), H*(1-q*q)], 1), np.stack([q*np.cos(t)*.6, q*np.sin(t)*.6, np.ones(n)], 1)
def _disc(R, m, parent, z=0, g=48, name='dsc'): return mesh(name, [(0,0,z)]+[(R*q*math.cos(2*PI*i/g), R*q*math.sin(2*PI*i/g), z) for q in (.6,1) for i in range(g)], [(0,1+i,1+(i+1) % g) for i in range(g)]+[(1+i,1+g+i,1+g+(i+1) % g,1+(i+1) % g) for i in range(g)], m, parent, True, angle=180)
def pp(loc=(0,0,0), parent=None, s=1.0, rot=0, seed=1, fill='all', lite=False, shell=True):
    """the hero: open puri. fill: 'all' ragda+pani+sev, 'ragda', 'pani', None. origin at the base. returns empty with ['parts']"""
    e = empty('pp', loc, parent, (0,0,rot)); e.scale = (s,)*3; sd = seed % 4; o = _pi('ppo%d' % sd, lambda: mesh('po', *_pshell(sd+1, True), _pcrust(), e, True, angle=180), e); o.location = (0,0,PR*.86); r = np.random.default_rng(seed); zt = PR*1.33; q = 1 if not lite else .4
    if fill in ('all', 'ragda'):
        g = empty('rg', (0,0,zt), e); P, n_ = dome(.0125, .0060, int(60*q), r); bits(P-[0,0,.0005], n_, kit._blob(.0031, .0031, .0027, 12, 8), ragda_m(), g, (.8, 1.2), seed); fill == 'ragda' and _disc(.0180, _goo('#c97a12', '#f0a92a', 'ragb', .3), g, .0005)
    if fill in ('all', 'pani'): g = empty('pn', (0,0,zt-.001), e); _disc(.0185, pani_m(), g, .0014 if fill == 'all' else .001)
    if fill == 'all' or fill == 'sev':
        g = empty('sv', (0,0,zt+.002), e); P, n_ = dome(.0100, .0100, int(110*q), r); bits(P, n_, kit._blob(.0046, .0007, .0007, 6, 4, 60), sev_m(), g, (.6, 1.3), seed+3, .8); P, n_ = dome(.0125, .0105, int(26*q), r); bits(P, n_, kit._blob(.0026, .0017, .0003, 6, 4, 50), island('cori', ('#2fae1c','#1f8a14','#58cc33'), .45), g, (.7, 1.4), seed+5, .7); P, n_ = dome(.010, .0110, int(12*q), r); bits(P, n_, kit._blob(.0019, .0017, .0015, 8, 6), gl('#e0142d'), g, (.7, 1.2), seed+6)
    return e
def heapp(n, R, H, parent=None, loc=(0,0,0), seed=1, s=1.0):
    """pile of whole puris in a cone of radius R"""
    r = np.random.default_rng(seed); e = empty('hp', loc, parent); d = PR*1.72*s; k = 0; z = PR*.8*s; lay = 0
    while k < n:
        q = R*(1-lay*d*.80/max(H, d)); 
        if q < d*.3 and lay: puri((0,0,z), e, s, tuple(r.uniform(-1, 1, 3)), k); break
        rr = q
        while rr > -d*.2 and k < n:
            m = max(1, int(2*PI*max(rr, 0)/d)); a0 = r.uniform(0, 6)
            for i in range(m):
                if k >= n: break
                a = a0+2*PI*i/m; puri((max(rr,0)*math.cos(a)+r.normal(0,.0015), max(rr,0)*math.sin(a)+r.normal(0,.0015), z+r.normal(0,.0012)), e, s, tuple(r.uniform(-1.5, 1.5, 3)), k); k += 1
            rr -= d
        z += d*.80; lay += 1
    return e
def dron(loc=(0,0,0), parent=None, s=1.0, rot=0, col='#2f9a34'):
    """leaf bowl"""
    e = empty('drn', loc, parent, (0,0,rot)); e.scale = (s,)*3; n, m = 72, 10; VV = []
    for sd in (0, .0012):
        for j in range(m+1):
            u = j/m
            for i in range(n): a = 2*PI*i/n; R = (.022+.030*u**.8)*(1+.05*u*math.cos(a*8)); VV.append((R*math.cos(a), R*math.sin(a), .026*u**1.7+.0022*u*math.cos(a*8)+sd))
    q = (m+1)*n; Fc = [(o_+j*n+i, o_+j*n+(i+1) % n, o_+(j+1)*n+(i+1) % n, o_+(j+1)*n+i) for o_ in (0, q) for j in range(m) for i in range(n)]+[tuple(range(q, q+n))]
    def f(): k = N('drn'); v = k.coord(); a = k.noise(40, 5, .6, v); k.p(Base_Color=k.mix(a, srgb('#1f7a28'), srgb('#58b838')), Roughness=.38, Coat_Weight=.4); k.bump(k.noise(90, 3, .6, v), .3, .001); return k.m
    mesh('d', VV, Fc, mat(('drn',), f), e, True, angle=180); return e
def plate6(loc=(0,0,0), parent=None, s=1.0, n=6, fill='all', lite=False, col=None):
    """steel plate with n panipuris in a ring + a cup of pani"""
    e = empty('pl6', loc, parent); e.scale = (s,)*3; R = .094; revolve('pl', [(.0001,.003),(R*.80,.003),(R*.86,.006),(R*.96,.012),(R,.0125),(R*.99,.0142),(R*.94,.0135),(R*.84,.0075),(R*.78,.0050),(.0001,.0050)], gl(col, .15) if col else steel(.16), e, 96, axis='Z', angle=60); L = []
    for i in range(n): a = 2*PI*i/n-PI/2; L.append(pp((.056*math.cos(a), .056*math.sin(a), .0055), e, .98, i, i+1, fill, lite))
    return e, L
def katori(loc=(0,0,0), parent=None, s=1.0, liq=None): e = empty('kt', loc, parent); e.scale = (s,)*3; revolve('k', [(.0001,0),(.018,0),(.026,.010),(.029,.026),(.0302,.0275),(.0275,.0265),(.0245,.011),(.017,.0015),(.0001,.0015)], steel(.14), e, 64, axis='Z', angle=60); liq and _disc(.0272, liq, e, .022); return e
def matka(loc=(0,0,0), parent=None, s=1.0, lid=False, cloth=True, level=True, col='#ff5a0a'):
    """round water pot wrapped in red cloth, full of green pani; .19 m tall"""
    e = empty('mtk', loc, parent); e.scale = (s,)*3; pr = [(.0001,0),(.045,0),(.080,.025),(.100,.070),(.095,.115),(.070,.148),(.056,.160),(.058,.170),(.074,.182),(.076,.187),(.072,.189),(.053,.172),(.050,.160),(.0001,.158)]
    revolve('m', pr, gl(col, .30, .5), e, 96, axis='Z', angle=60)
    if cloth: n = 96; VV = [((.1035 if j == 1 else .1015 if j == 0 else .1000)*(1+.018*math.sin(i*2*PI/n*18))*math.cos(2*PI*i/n), (.1035 if j == 1 else .1015 if j == 0 else .1000)*(1+.018*math.sin(i*2*PI/n*18))*math.sin(2*PI*i/n), (.050,.078,.108)[j]+.004*math.sin(i*2*PI/n*6)) for j in range(3) for i in range(n)]; mesh('cl', VV, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(2) for i in range(n)], mt('#e8102c', .7), e, True, angle=180)
    if level: _disc(.056, pani_m(), e, .172); r = np.random.default_rng(3); P = np.stack([.045*np.sqrt(r.uniform(0,1,26))*np.cos(q := r.uniform(0,6.28,26)), .045*np.sqrt(r.uniform(0,1,26))*np.sin(q), np.full(26, .1735)], 1); bits(P, np.tile([0,0,1.], (26,1)), kit._blob(.0050, .0030, .0004, 8, 4, 30), island('cori', ('#2fae1c','#1f8a14','#58cc33'), .45), e, (.6, 1.3), 2, .2)
    return e
def patela(loc=(0,0,0), parent=None, s=1.0, level=.85, full=True):
    """wide steel pot of ragda; .11 m tall, R .13. returns empty, surface"""
    e = empty('ptl', loc, parent); e.scale = (s,)*3; R, H = .13, .11; revolve('p', [(.0001,0),(R-.020,0),(R-.004,.010),(R,.030),(R,H),(R+.012,H+.003),(R+.012,H+.006),(R-.004,H+.004),(R-.004,.030),(R-.022,.006),(.0001,.006)], steel(.17), e, 96, axis='Z', angle=50); [tube('h', [(sg*R,-.035,H-.02),(sg*(R+.030),-.030,H-.012),(sg*(R+.030),.030,H-.012),(sg*R,.035,H-.02)], .0050, steel(.17), e, 4) for sg in (-1, 1)]; g = empty('rs', (0,0,H*level), e)
    if full: r = np.random.default_rng(2); _disc(R-.004, _goo('#d98a16', '#ffb62e', 'ragb2', .22), g); P, n_ = dome(R-.012, .006, 620, r); bits(P, n_, kit._blob(.0050, .0050, .0042, 10, 7), ragda_m(), g, (.7, 1.15), 4); P, n_ = dome(R-.015, .0085, 110, r); bits(P, n_, kit._blob(.0052, .0033, .0006, 7, 4, 40), island('cori', ('#2fae1c','#1f8a14','#58cc33'), .45), g, (.7, 1.5), 5, .4); P, n_ = dome(R-.02, .0085, 60, r); bits(P, n_, kit._blob(.0040, .0036, .0030, 8, 6), gl('#ff3a1a'), g, (.6, 1.2), 6)
    return e, g
# ------------------------------------------------------------------ the cart
def cart(parent=None, sign='पाणीपुरी', price='₹३०', c1=TURQ, c2=YEL, c3=PINK, lamps=1.0, umb=True, full=True, grey=False, lite=False):
    """street panipuri cart, real size: body 1.7 x .85 m, sign top at 2.75 m, front -y. returns dict"""
    e = parent or empty('cart'); g = dict(root=e)
    if grey: c1, c2, c3 = '#8d8f98', '#c9cad0', '#74767f'
    A, B_, K = gl(c1, .25), gl(c2, .25), gl(c3, .25); br = gl('#ffd23a', .2) if not grey else mt('#a5a6ad'); W, Dp = 1.7, .85
    b = empty('body', (0,0,0), e); box('fl', (W,Dp,.06), (0,0,.42), B_, b, .015); n = 9
    for i in range(n): x = -W/2+W*(i+.5)/n; [box('st', (W/n-.004,.03,.50), (x,y,.70), A if i % 2 == 0 else gl(WHITE, .3), b, .006) for y in (-Dp/2, Dp/2)]
    [box('sd', (.03,Dp-.03,.50), (s*W/2,0,.70), A, b, .006) for s in (-1, 1)]; box('tp', (W+.12,Dp+.12,.05), (0,0,.975), B_, b, .018, seg=3); [box('bd', (W+.05,.04,.045), (0,-Dp/2-.01,z), K, b, .01) for z in (.47,.93)]
    pl = box('pl', (1.06,.03,.30), (0,-Dp/2-.028,.70), gl(NAVY if not grey else '#55565e', .3), b, .03); decal(paint_png('cartpl'+('g' if grey else ''), (1400,390), lambda d, Fn, im: d.text((700,205), 'Tarun Udyojak', font=Fn(196, A8), fill='#ffd23a' if not grey else '#d8d8dc', anchor='mm')), 1.0, .2786, (0,-Dp/2-.0445,.70), (PI/2,0,0), b, .4)
    Wh = []
    for x in (-.52,.52):
        for y in (-Dp/2-.02, Dp/2+.02):
            w = empty('wh', (x,y,.29), b); revolve('ty', [(.24,-.035),(.29,-.035),(.29,.035),(.24,.035),(.24,-.035)], mt('#17181c', .6), w, 48); revolve('rm', [(.21,-.02),(.245,-.025),(.245,.025),(.21,.02),(.21,-.02)], br, w, 48); [box('sp', (.44,.022,.028), (0,0,0), br, w, .006, (0,a,0)) for a in np.linspace(0, PI, 4, endpoint=False)]; revolve('hb', [(.0001,-.045),(.05,-.04),(.05,.04),(.0001,.045)], A, w, 24); Wh.append(w)
    g['wheels'] = Wh; [box('hn', (.34,.045,.045), (W/2+.17,y,.90), B_, b, .015) for y in (-.28,.28)]; cyl('hg', (W/2+.33,-.31,.90), (W/2+.33,.31,.90), .026, A, b, 20)
    H = 2.16; [cyl('po', (x,y,1.0), (x,y,H), .024, br, b, 16) for x in (-W/2+.07, W/2-.07) for y in (-Dp/2+.07, Dp/2-.07)]
    r = empty('roof', (0,0,0), e); g['roof'] = r; m = 11; y0, z0, y1, z1 = .10, H+.20, -Dp/2-.28, H-.06
    for i in range(m):
        x0, x1 = -(W+.3)/2+(W+.3)*i/m, -(W+.3)/2+(W+.3)*(i+1)/m; M = A if i % 2 == 0 else (B_ if not grey else gl(WHITE, .3)); c = (x0+x1)/2; q = (x1-x0)/2
        mesh('aw', [(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1),(x1,-y1,z1),(x0,-y1,z1)], [(0,1,2,3),(1,0,5,4)], M, r, False)
        for sg in (1, -1): mesh('sc', [(x0,sg*y1,z1),(x1,sg*y1,z1)]+[(c+q*math.cos(PI*j/10), sg*(y1-.002), z1-.05-q*.8*math.sin(PI*j/10)) for j in range(11)], [(0,)+tuple(range(12, 1, -1))+(1,)], M, r, False)
    if sign:
        s_ = empty('sign', (0,-.12,H+.42), e); g['sign'] = s_; box('b', (1.72,.10,.52), (0,0,0), gl(NAVY if not grey else '#5d5e66', .3), s_, .05, seg=4); box('fr', (1.80,.07,.60), (0,.01,0), br, s_, .06, seg=4); decal(paint_png('csg_'+str(len(sign))+sign[:1]+('g' if grey else ''), (1600,480), lambda d, Fn, im: d.text((800, 285), sign, font=Fn(min(380, 1500/d.textlength(sign, font=Fn(100, A8))*100), A8), fill='#ffd23a' if not grey else '#e6e6ea', anchor='mm')), 1.64, .492, (0,-.0515,0), (PI/2,0,0), s_, .4, emit=.45 if not grey else 0); n_ = 0
        if lamps and not lite:
            for i in range(15): o = kit._orb((-.84+.12*i,-.055,.275), .022, '#fff0b0', 5*lamps); o.parent = s_; o = kit._orb((-.84+.12*i,-.055,-.275), .022, '#fff0b0', 5*lamps); o.parent = s_
        [cyl('sp', (x,-.12,H+.0), (x,-.12,H+.3), .02, br, r, 10) for x in (-.6,.6)]
    if price: q = empty('pr', (.63,-Dp/2-.10,1.13), e); g['price'] = q; plank(price, 'cp'+str(len(price))+price[-1], (0,0,0), q, .36, REDC if not grey else '#6a6b72', WHITE, 250, None, (PI/2-.12,0,0), (900,560), .03)
    f = empty('food', (0,0,1.0), e); g['food'] = f
    if full:   # glass case with puris, matka, ragda pot
        gx = -.40; heapp(38 if lite else 95, .30, .34, f, (gx,.02,.0), 3, 2.35); [box('gp', (.018,.018,.46), (gx+sx*.37,sy*.33+.02,.23), br, f, .003) for sx in (-1,1) for sy in (-1,1)]; [box('gt', (.76,.018,.018), (gx,sy*.33+.02,.46), br, f, .003) for sy in (-1,1)]; [box('gs', (.018,.68,.018), (gx+sx*.37,.02,.46), br, f, .003) for sx in (-1,1)]
        if not lite: p = box('gl', (.72,.006,.44), (gx,-.31,.23), glass('#f2ffff', .10), f, 0); p.visible_shadow = False
        matka((.23,.02,0), f, 1.55); patela((.60,.12,0), f, 1.35)[0]
    if lamps: [(_l := kit._orb((x,-.30,H-.14), .055, '#ffe9a0', 9*lamps), setattr(_l, 'parent', r)) for x in (-.55,0,.55)]; kit._light('POINT', (0,-.25,H-.25), 26*lamps, '#ffe2a8', .06, None, e)
    _fl = area((.05,-.30,H-.10), 26, '#fff0d8', .5, (.05,.80,1.55)); _fl.parent = e
    return g
def minic(k=.115, loc=(0,0,0), rot=0, **kw): e = empty('mc', loc, None, (0,0,rot)); e.scale = (k,)*3; kw.setdefault('lamps', .5); g = cart(e, **kw); fixl(e, k); return e, g
def fixl(e, k):
    for o in e.children_recursive:
        if o.type == 'LIGHT': o.data.energy *= k*k
def umbrella(loc=(0,0,0), parent=None, s=1.0, cols=(PINK, YEL, TURQ, YEL), rot=(0,0,0)):
    e = empty('um', loc, parent, rot); e.scale = (s,)*3; n = 12; m = 6; cyl('p', (0,0,0), (0,0,.36), .004, steel(), e, 12)
    for i in range(n):
        VV = []; a0, a1 = 2*PI*i/n, 2*PI*(i+1)/n
        for j in range(m+1): q = j/m*1.15; R = .17*math.sin(q); z = .25+.12*math.cos(q); VV += [(R*math.cos(a0), R*math.sin(a0), z), (R*math.cos(a1), R*math.sin(a1), z)]
        mesh('u', VV, [(2*j, 2*j+2, 2*j+3, 2*j+1) for j in range(m)], gl(cols[i % len(cols)], .4, .4), e, True, angle=180)
    return e
# ------------------------------------------------------------------ coins, notes, people
def cstack(n, loc=(0,0,0), parent=None, s=1.0, seed=1):
    """n coins piled; returns list bottom to top. pitch .0043"""
    r = np.random.default_rng(seed); L = []
    for i in range(n): o = coin(); o.parent = parent; o.location = (loc[0]+r.normal(0,.0005)*s, loc[1]+r.normal(0,.0005)*s, loc[2]+i*.0043*s); o.rotation_euler = (0,0,r.normal(0,.25)); o.scale = (s,)*3; L.append(o)
    return L
def fifteen(n=15, last=10, y=.03, s=1.0):
    """the running stack picture: 1 coin = ₹1,000, 1 stack = ₹10,000; 5 columns x 3 rows. returns list of coins in the order they go"""
    out = []
    for k in range(n): c, r_ = k % 5, k//5; out += cstack(last if k == n-1 else 10, ((c-2)*.044*s, y+.040*s*r_, 0), None, s, k)
    return out
def note(parent=None, s=1.0, col=GRN):
    """play money: flat colour, ₹ and rays only"""
    k = 'nt'+col
    if k in MESHC and MESHC[k].name in D().meshes: o = link(D().objects.new('nt', MESHC[k]), parent)
    else:
        p = paint_png(k.replace('#', ''), (900,420), lambda d, Fn, im: (d.rectangle([0,0,900,420], fill=col), d.rounded_rectangle([22,22,877,397], 30, outline=WHITE, width=12), d.ellipse([310,70,590,350], fill=WHITE), d.text((450,222), '₹', font=Fn(250, A8), fill=col, anchor='mm'), [d.text((x,212), '₹', font=Fn(120, A8), fill='#ffe25a', anchor='mm') for x in (150,750)]))
        n = 10; L, W = .075, .035; VV, Fc, UV = [], [], []
        for i in range(n+1): t = i/n; z = .022*(t-.5)**2*2+.0016*math.sin(t*9); VV += [(L*(t-.5),-W/2,z),(L*(t-.5),W/2,z)]
        for i in range(n): Fc.append((2*i,2*i+2,2*i+3,2*i+1)); UV += [(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)]
        me = D().meshes.new('nt'); me.from_pydata(VV, [], Fc); me.uv_layers.new().data.foreach_set('uv', np.array(UV, np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True]*n)
        def f(): q = N(k); t = q.tex(p, q.coord('UV')); q.p(Base_Color=t.outputs[0], Roughness=.5, Emission_Color=t.outputs[0], Emission_Strength=.12); return q.m
        me.materials.append(mat((k,), f)); MESHC[k] = me; o = link(D().objects.new('nt', me), parent)
    o.scale = (s,)*3; return o
def throw(o, t, p0, p1, d=.6, h=.18, spin=3.0, seed=1, land=None):
    """fly from p0 to p1 on an arc, spinning; land = final rotation"""
    r = np.random.default_rng(seed); w_ = r.uniform(-spin, spin, 3); R0 = tuple(o.rotation_euler)
    for i in range(9):
        u = i/8; o.location = tuple(p0[k]+(p1[k]-p0[k])*u+(h*4*u*(1-u) if k == 2 else 0) for k in range(3)); o.rotation_euler = tuple(R0[k]+w_[k]*u for k in range(3)) if land is None or i < 8 else land; o.keyframe_insert('location', frame=F(t+d*u)); o.keyframe_insert('rotation_euler', frame=F(t+d*u))
PC = (PINK, YEL, TURQ, BLUE, ORG, GRN, VIO, WHITE)
def crowd(P, parent=None, t0=None, dt=.01, s=1.0, face=None, cols=PC, h=.02, seed=1, t1=None):
    """pawns at points P; pop up one after another from t0 (or spread to t1) and bounce softly"""
    r = np.random.default_rng(seed); L = []; n = len(P); dt = (t1-t0)/max(1, n-1) if t1 else dt
    for i, p in enumerate(P):
        o = pawn((*p[:2], p[2] if len(p) > 2 else 0), parent, cols[int(r.integers(len(cols)))], s*r.uniform(.92, 1.08)); L.append(o)
        if t0 is not None: pop(o, t0+i*dt, .22)
    return L
def bounce(L, a, b, amp=.006, hz=1.7, seed=1):
    r = np.random.default_rng(seed)
    for o in L:
        p = tuple(o.location); ph = r.uniform(0, 1)
        for i in range(int((b-a)*8)+2): t = a+i/8; o.location = (p[0], p[1], p[2]+amp*abs(math.sin((t*hz+ph)*PI))); o.keyframe_insert('location', frame=F(t))
def cap(parent, loc=(0,0,.068), s=1.0, col=REDC):
    """little cap for the helper pawn"""
    e = empty('cap', loc, parent); e.scale = (s,)*3; revolve('c', [(.0128,-.008),(.0132,-.003),(.011,.004),(.006,.0075),(.0001,.0085)], gl(col), e, 32, axis='Z', angle=60); box('v', (.018,.014,.0018), (0,-.0150,-.0070), gl(col), e, .0008); return e
def clock5(loc=(0,0,0), parent=None, R=.12, rot=(PI/2,0,0), h=None, t=None, wedge=None, face=WHITE, rim=PINK, ink=NAVY):
    """clock face; h = [(sec, hours)], wedge = (from, to, colour)"""
    e = empty('ck5', loc, parent, rot); k = R/.12; nm = 'ck5'+face.strip('#')+(f'_{wedge[0]}_{wedge[1]}' if wedge else '')
    def f(d, Fn, im):
        c = 700; d.ellipse([4,4,1395,1395], fill=face)
        if wedge: d.pieslice([60,60,1340,1340], wedge[0]*30-90, wedge[1]*30-90, fill=wedge[2])
        [d.text((c+530*math.sin(i*PI/6), c-530*math.cos(i*PI/6)+10), str(i).translate(DG), font=Fn(185, A8), fill=ink, anchor='mm') for i in range(1, 13)]; [d.ellipse([c+660*math.sin(i*PI/30)-(13 if i % 5 == 0 else 6), c-660*math.cos(i*PI/30)-(13 if i % 5 == 0 else 6), c+660*math.sin(i*PI/30)+(13 if i % 5 == 0 else 6), c-660*math.cos(i*PI/30)+(13 if i % 5 == 0 else 6)], fill=ink) for i in range(60)]
    revolve('r', [(R-.003*k,0),(R+.002*k,.016*k),(R+.012*k,.019*k),(R+.018*k,.009*k),(R+.017*k,-.018*k),(.0001,-.018*k),(.0001,-.001*k),(R-.003*k,-.001*k)], gl(rim, .2), e, 96, axis='Z', angle=40); decal(paint_png(nm, (1400,1400), f), R*2, R*2, (0,0,.0006*k), (0,0,0), e, .45); H_, M_ = empty('hh', (0,0,.0055*k), e), empty('mm', (0,0,.0085*k), e); H_.scale = M_.scale = (k,)*3; box('h', (.0115,.062,.0026), (0,.022,0), gl(ink), H_, .001); box('m', (.0075,.092,.0026), (0,.036,0), gl(REDC), M_, .001); revolve('hb', [(.0001,.013*k),(.009*k,.012*k),(.010*k,.002*k)], gl(rim), e, 28, axis='Z')
    if h:
        for (t0, a), (t1, b) in zip(h, h[1:]):
            m = max(4, int((t1-t0)*30))
            for i in range(m+1): u = i/m; x = a+(b-a)*u*u*(3-2*u); H_.rotation_euler = (0,0,-x*PI/6); M_.rotation_euler = (0,0,-x*2*PI); H_.keyframe_insert('rotation_euler', frame=F(t0+(t1-t0)*u)); M_.keyframe_insert('rotation_euler', frame=F(t0+(t1-t0)*u))
    return e
def big(s, size, loc, parent=None, col='#ffd000', dark=NAVY, t=None, d=.30, ext=None):
    """thick 3D number, bright face, dark outline slab behind; t = slam-in time"""
    e = empty('big', loc, parent, (PI/2,0,0)); x = ext or size*.12; stext(s, size, (0,0,0), (0,0,0), simple(col, .25, coat=.9, name='bg'+col, emit=col, es=.22), e, A8, ext=x, bevel=size*.012); stext(s, size, (0,0,-x*1.3), (0,0,0), gl(dark, .35), e, A8, ext=x*.9, bevel=size*.055)
    if t is not None: pop(e, t, d)
    return e
def signp(txt, name, loc, parent=None, w=.13, col=NAVY, fg=WHITE, sz=190, sub=None, wh=(900,300), pole=0, rot=(PI/2,0,0), t=None):
    """plank on a pole; loc = centre of the plank"""
    e = empty('sp', loc, parent); plank(txt, name, (0,0,0), e, w, col, fg, sz, sub, rot, wh, .012, '#ffe25a'); pole and cyl('po', (0,.008,-pole), (0,.008,0), .0035, gl(WHITE), e, 12); t is not None and pop(e, t, .28); return e
def stampx(loc, t, s=1.0, col=REDC, parent=None, txt=None):
    """big 3D cross that slams in"""
    e = empty('sx', loc, parent); e.scale = (s,)*3; [box('x', (.030,.018,.20), (0,0,0), gl(col, .25), e, .006, (0,q,0)) for q in (PI/4, -PI/4)]; [box('xb', (.044,.012,.214), (0,.008,0), gl(WHITE, .3), e, .006, (0,q,0)) for q in (PI/4, -PI/4)]; pop(e, t, .24, s); return e
# ------------------------------------------------------------------ market
def bunch(loc=(0,0,0), parent=None, s=1.0, rot=(0,0,0), seed=1, mint=False):
    """bunch of coriander or mint tied with a red string, leaves up"""
    k = 'bun%d%d' % (mint, seed % 3); e = empty('bc', loc, parent, rot); e.scale = (s,)*3; r = np.random.default_rng(seed % 3+10*mint); n = 46; P = []; N_ = []; g1 = gl('#4fae2a', .5, .1)
    if k+'s' in MESHC and MESHC[k+'s'].name in D().meshes: [link(D().objects.new(k, MESHC[k+q]), e) for q in 'sl']
    else:
        bv, bf = [], []
        for i in range(n):
            a, q = r.uniform(0, 6.28), .5*math.sqrt(r.uniform(0, 1)); tip = Vector((math.sin(q*1.1)*math.cos(a), math.sin(q*1.1)*math.sin(a), math.cos(q)))*r.uniform(.075, .115); b0 = Vector((math.cos(a)*q*.012, math.sin(a)*q*.012, -.045)); pts = [b0.lerp(Vector((math.cos(a)*q*.018, math.sin(a)*q*.018, 0)), u/2) for u in range(2)]+[Vector((math.cos(a)*q*.018, math.sin(a)*q*.018, 0)).lerp(tip, u/3) for u in range(4)]; o0 = len(bv)
            for p in pts: bv += [(p.x+.0009*math.cos(c), p.y+.0009*math.sin(c), p.z) for c in (0, 2.1, 4.2)]
            bf += [(o0+j*3+c, o0+j*3+(c+1) % 3, o0+(j+1)*3+(c+1) % 3, o0+(j+1)*3+c) for j in range(len(pts)-1) for c in range(3)]
            for u in np.linspace(.35, 1, 9): p = Vector((0,0,0)).lerp(tip, u); P += [tuple(p+Vector(r.normal(0, .0055, 3))) for _ in range(3)]; N_ += [tuple((tip.normalized()*.5+Vector(r.normal(0, .6, 3))).normalized()) for _ in range(3)]
        o = mesh('st', bv, bf, g1, e, True, angle=180); MESHC[k+'s'] = o.data; o = bits(np.array(P), np.array(N_), kit._blob(*((.0092,.0058,.0010) if mint else (.0066,.0050,.0008)), 8, 4, 25), island('lf%d' % mint, ('#0f8a22','#19ab2e','#2fc83a') if mint else ('#2fae1c','#58cc33','#1f9a18'), .4, 0, .3), e, (.7, 1.3), seed, .3); MESHC[k+'l'] = o.data
    revolve('tie', [(.011,-.010),(.0125,-.007),(.0125,-.001),(.011,.002)], gl(REDC), e, 24, axis='Z'); return e
def onion(loc=(0,0,0), parent=None, s=1.0, rot=(0,0,0), seed=1):
    def mk():
        def f(): n = N('onion'); v = n.coord(); q = n.add('SeparateXYZ'); n.l.new(v, q.inputs[0]); a = n.math('ARCTAN2', q.outputs[1], q.outputs[0]); w = n.noise(3, 2, .5, _c3(n, n.math('MULTIPLY', a, 5.0), n.math('MULTIPLY', q.outputs[2], 14.0))); n.p(Base_Color=n.mix(n.ramp(w, .35, .65), srgb('#c4125a'), srgb('#f0478f')), Roughness=.22, Coat_Weight=.7, Coat_Roughness=.12); return n.m
        return revolve('on', [(.0001,-.021),(.006,-.0205),(.016,-.015),(.023,-.004),(.0225,.006),(.015,.0155),(.006,.021),(.0032,.027),(.0036,.034),(.0001,.034)], mat(('onionm',), f), parent, 40, axis='Z', angle=180)
    o = _pi('onionq', mk, parent); o.location = loc; o.rotation_euler = rot; o.scale = (s,)*3; return o
def _c3(n, x, y): c = n.add('CombineXYZ'); n.set(c.inputs[0], x); n.set(c.inputs[1], y); return c.outputs[0]
def crate(loc=(0,0,0), parent=None, s=1.0, col=YEL, rot=0, W=.13, Dp=.10, H=.055):
    e = empty('crt', loc, parent, (0,0,rot)); e.scale = (s,)*3; m = gl(col, .4, .3); box('bt', (W,Dp,.005), (0,0,.0025), m, e, .001)
    for z in (.012,.031,.050): [box('s', (W+.006,.005,.013), (0,y,z), m, e, .0015) for y in (-Dp/2,Dp/2)]; [box('s', (.005,Dp,.013), (x,0,z), m, e, .0015) for x in (-W/2,W/2)]
    [box('p', (.009,.009,H+.004), (x,y,H/2), m, e, .002) for x in (-W/2,W/2) for y in (-Dp/2,Dp/2)]; return e
def stall(loc=(0,0,0), parent=None, s=1.0, c=PINK, rot=0):
    """market stall roof on four poles, .30 wide"""
    e = empty('stl', loc, parent, (0,0,rot)); e.scale = (s,)*3; [cyl('p', (x,y,0), (x,y,.30 if y > 0 else .252), .005, gl(WHITE), e, 10) for x in (-.15,.15) for y in (-.09,.09)]; n = 7
    for i in range(n): x0 = -.18+.36*i/n; x1 = x0+.36/n; M = gl(c if i % 2 == 0 else WHITE, .4, .3); mesh('r', [(x0,-.13,.245),(x1,-.13,.245),(x1,.12,.315),(x0,.12,.315)], [(0,1,2,3)], M, e, False); q = (x1-x0)/2; mesh('sc', [(x0,-.13,.245),(x1,-.13,.245)]+[(x0+q+q*math.cos(PI*j/8), -.131, .235-q*.8*math.sin(PI*j/8)) for j in range(9)], [(0,)+tuple(range(10, 1, -1))+(1,)], M, e, False)
    return e
def bin_(loc=(0,0,0), parent=None, s=1.0, col=GRN, txt='वाया'):
    """dustbin with a hinged lid. returns empty, lid hinge; mouth at z .150"""
    e = empty('bin', loc, parent); e.scale = (s,)*3; revolve('b', [(.0001,0),(.052,0),(.055,.004),(.068,.145),(.072,.147),(.072,.153),(.066,.153),(.052,.008),(.0001,.008)], gl(col, .3), e, 64, axis='Z', angle=50); decal(paint_png('bin'+txt, (700,320), lambda d, Fn, im: d.text((350,170), txt, font=Fn(175, A8), fill=WHITE, anchor='mm')), .088, .040, (0,0,.080), (PI/2,0,0), e, .4, curve=lambda v: .0550+.0131*((.060+.040*v)/.145)+.0009); l = empty('ld', (0,.070,.154), e); revolve('l', [(.0001,.018),(.040,.014),(.070,.003),(.074,0),(.0001,-.001)], gl(col, .3), l, 64, (0,-.070,0), axis='Z', angle=50); box('hn', (.030,.012,.010), (0,-.070,.021), gl(YEL), l, .004); return e, l
def gas(loc=(0,0,0), parent=None, s=1.0): e = empty('gas', loc, parent); e.scale = (s,)*3; m = gl(REDC, .25); revolve('b', [(.0001,.006),(.026,.006),(.034,.014),(.036,.024),(.036,.064),(.030,.078),(.010,.085),(.0001,.085)], m, e, 64, axis='Z', angle=60); revolve('f', [(.026,0),(.030,0),(.030,.012),(.026,.012)], m, e, 48, axis='Z'); [cyl('p', (.019*math.cos(a),.019*math.sin(a),.076), (.019*math.cos(a),.019*math.sin(a),.100), .0022, m, e, 10) for a in np.linspace(.8, 7.08, 4, endpoint=False)]; revolve('r', [(.018,.099),(.022,.099),(.022,.104),(.018,.104),(.018,.099)], m, e, 40, axis='Z'); cyl('v', (0,0,.083), (0,0,.097), .006, brass(), e, 14); return e
def spice(loc=(0,0,0), parent=None, s=1.0, col='#ff3d0a'): e = empty('spc', loc, parent); e.scale = (s,)*3; revolve('k', [(.0001,0),(.018,0),(.029,.012),(.031,.022),(.029,.022),(.026,.014),(.0001,.010)], steel(.14), e, 56, axis='Z', angle=60); revolve('h', [(.0290,.019),(.020,.030),(.010,.040),(.0001,.045)], simple(col, .9, name='sph'+col, bump=.6), e, 48, axis='Z', angle=180); return e
def galla(loc=(0,0,0), parent=None, s=1.0, col=PINK):
    """open cash box, slot tray inside; .20 x .14 x .07"""
    e = empty('gla', loc, parent); e.scale = (s,)*3; m = gl(col, .25); L, W, H, t = .20, .14, .062, .005; box('b', (L,W,t), (0,0,t/2), m, e, .002); [box('w', a, l, m, e, .002) for a, l in (((L,t,H),(0,-W/2,H/2)),((L,t,H),(0,W/2,H/2)),((t,W,H),(-L/2,0,H/2)),((t,W,H),(L/2,0,H/2)))]; ld = empty('ld', (0,W/2,H), e, (-1.75,0,0)); box('l', (L+.006,W+.006,.010), (0,-W/2,.004), m, ld, .004); decal(paint_png('galla', (1000,640), lambda d, Fn, im: (d.text((500,260), 'गल्ला', font=Fn(330, A8), fill=YEL, anchor='mm'), d.text((500,520), 'Tarun Udyojak', font=Fn(100, HB), fill=WHITE, anchor='mm'))), .175, .112, (0,-W/2,-.0016), (PI,0,0), ld, .4); box('in', (L-.012,W-.012,.002), (0,0,.007), mt(NAVY), e, 0); return e, ld
def weight(txt, name, loc, parent=None, col=REDC, s=1.0): e = empty('wt', loc, parent); e.scale = (s,)*3; prism('b', [(-.055,0),(.055,0),(.042,.085),(-.042,.085)], -.032, .032, gl(col, .25), e, .008, seg=3); tube('h', [(-.022,0,.083),(-.026,0,.112),(0,0,.122),(.026,0,.112),(.022,0,.083)], .0065, gl(col, .25), e, 4); decal(paint_png('wt'+name, (700,420), lambda d, Fn, im: d.text((350,220), txt, font=Fn(250, A8), fill=WHITE, anchor='mm')), .082, .049, (0,-.0328,.040), (PI/2,0,0), e, .4); return e
def cloud(loc, parent=None, s=1.0, col='#b9c0dc'):
    e = empty('cld', loc, parent); e.scale = (s,)*3
    for x, z, r in ((-.085,0,.050),(-.03,.028,.066),(.045,.020,.060),(.100,-.002,.042),(.01,-.012,.055)): revolve('c', [(max(.0001, r*math.sin(q)), r*math.cos(q)) for q in np.linspace(0, PI, 15)], mt(col, .7), e, 32, (x,0,z), axis='Z', angle=180)
    return e
def rainfx(a, b, n=240, box_=((-.45,.45),(-.35,.55)), top=.95, seed=1, v=2.6, L=.045):
    """falling drops as thin bright streaks"""
    r = np.random.default_rng(seed); m = simple('#d8f0ff', .1, name='rain', emit='#bfe4ff', es=.9)
    for g in range(16):
        k = n//16; P = np.stack([r.uniform(*box_[0], k), r.uniform(*box_[1], k), r.uniform(0, top, k)], 1); bv, bf = kit._blob(.0009, .0009, L/2, 6, 4); VV, Fc = kit._merge(bv, bf, kit._mats(np.repeat(np.eye(3)[None], 2*k, 0), np.concatenate([P, P+[0,0,top]]), r.uniform(.6, 1.2, 2*k))); o = kit._obj('rn', VV, Fc, m); o.visible_shadow = False; vv = v*r.uniform(.85, 1.15); t = a; ph = r.uniform(0, top)
        N_ = int((b-a)*30)+2
        for i in range(N_): tt = a+i/30; o.location = (0,0,-((ph+vv*(tt-a)) % top)); o.keyframe_insert('location', frame=F(tt))
        for fc in fcurves(o):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
def grad(loc=(0,0,0), parent=None, s=1.0): e = empty('grd', loc, parent); e.scale = (s,)*3; m = gl('#1a1240', .4, .3); revolve('c', [(.020,0),(.023,.0),(.021,.014),(.0001,.016)], m, e, 48, axis='Z'); box('b', (.066,.066,.0035), (0,0,.017), m, e, .001, (0,0,PI/4)); g = gl(YEL); revolve('bt', [(.0001,.004),(.003,.003),(.004,0)], g, e, 16, (0,0,.0185), axis='Z'); tube('t', [(0,0,.0205),(.022,-.012,.021),(.034,-.018,.014),(.035,-.019,-.006)], .0012, g, e, 3); cyl('ts', (.035,-.019,-.004), (.035,-.019,-.022), .0028, g, e, 12, .001, .0042); return e

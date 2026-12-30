"""Props and sets of the godva-amruttulya reel: the amruttulya cup (modelled on the client's photo), chai, bun maska, jaggery, Manashanti packs and badge, the 'Godva' shop, pawns, tags.
Table-top props in metres; the shop is modelled at real size (3.05 m wide) and scaled where it is a miniature."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
sys.path.append(os.path.abspath(HERE+'/../../vadapav-brand/blender')); import props as V
from props import A8, HB, HS, cardbox, tower, tag, tu, crumbs, smear, _crumb, _goo
from mathutils import noise as MN_
TEAL, DTEAL, JAG, DJAG, INK, RED, GREEN = '#0f5f6b', '#093c45', '#c96f1c', '#8a4310', '#2a120a', '#c00d0d', '#1f8a3b'
AS_ = os.path.abspath(HERE+'/../assets')
def cream(): return pcoat(CREAM)
def note(name, *a, **k): return kit.note(name, *a, **k)
# ------------------------------------------------------------------ surfaces
def marble():
    def f():
        n = N('marble'); v = n.coord(); w = n.noise(2.2, 6, .6, v, out='Color'); m = n.add('VectorMath', operation='ADD'); n.set(m.inputs[0], v); sc = n.add('VectorMath', operation='SCALE'); n.set(sc.inputs[0], w); sc.inputs[3].default_value = .55; n.l.new(sc.outputs[0], m.inputs[1])
        a = n.noise(3.4, 8, .58, m.outputs[0]); r = n.math('ABSOLUTE', n.math('SUBTRACT', a, .5)); vein = n.math('SUBTRACT', 1.0, n.ramp(r, .0, .030)); soft = n.math('SUBTRACT', 1.0, n.ramp(r, .0, .16)); c = n.mix(n.math('MULTIPLY', soft, .30), srgb('#e2d8c8'), srgb('#a5988a')); c = n.mix(n.math('MULTIPLY', vein, .45), c, srgb('#8a7c70')); n.p(Base_Color=c, Roughness=.16, Coat_Weight=.3, Coat_Roughness=.06); return n.m
    return mat(('marble',), f)
def teak(t='#8a4f28', s=1.5): return textured('wood-color.jpg', 'wood-normal.jpg', s*1.3, .30, t, .78, nstr=.30, vary=.10, name='teak'+t)
def copper(r=.17): return kit._m(('copper', r), lambda: (lambda n: (n.p(Base_Color=n.mix(n.ramp(n.noise(6, 5, .6, n.coord()), .35, .75), srgb('#e08a56'), srgb('#b45a2c')), Metallic=1.0, Roughness=n.math('ADD', r, n.math('MULTIPLY', n.noise(11, 5, .7, n.coord()), .14))), n.bump(n.noise(70, 2, .5, n.coord()), .05, .0015), n.m)[2])(N('copper')))
def ceramic(c='#fbf7ef'): return simple(c, .12, coat=1.0, name='cer'+c)
TT = ('#0c4d58', '#126a78', '#187f8c', '#0f5c69', '#2396a0')
def ztiles(w=.075, h=.15): return tiles(TT, w, h, '#062a31')
# ------------------------------------------------------------------ chai
def chai_m(c1='#8f5a2a', c2='#b5834c', skin='#cfa36c', name='chai'):
    def f():
        n = N(name); v = n.coord(); a = n.noise(26, 5, .55, v); b = n.noise(75, 3, .6, v); n.p(Base_Color=n.mix(n.math('MULTIPLY', n.ramp(b, .58, .75), .5), n.mix(n.ramp(a, .35, .68), srgb(c1), srgb(c2)), srgb(skin)), Roughness=.13, Coat_Weight=.6, Coat_Roughness=.05); n.bump(a, .10, .0012); return n.m
    return mat(('chaim', name), f)
def milk_m(): return simple('#fffaf0', .16, coat=.7, name='milk')
def water_m():
    def f(): n = N('water'); n.p(Base_Color=srgb('#bfe6ee'), Roughness=.03, Transmission_Weight=.75, IOR=1.33, Coat_Weight=1.0, Coat_Roughness=.02); n.bump(n.noise(40, 3, .5, n.coord()), .35, .002); return n.m
    return mat(('water',), f)
# the cup in the client's photo: small foot, round belly, flaring lip, thick loop handle, a brown-red ring inside
CR = .039; CP = [(.0,.030),(.46,.030),(.47,.0),(.53,.0),(.545,.030),(.60,.055),(.70,.13),(.765,.24),(.80,.40),(.825,.65),(.855,.95),(.895,1.20),(.945,1.38),(1.0,1.50)]
def cup_r(z):
    """outer radius at height z (metres, scale 1)"""
    P = CP[4:]; return CR*float(np.interp(z/CR, [p[1] for p in P], [p[0] for p in P]))
def on_cup(png, w, z0, z1, ang=0, parent=None, off=.00035, wipe=None, rough=.16, name='cupart'):
    """print wrapped round the cup wall between heights z0 and z1; ang 0 faces -y"""
    o, n = decal(png, w, z1-z0, (0,0,0), (0,0,0), parent, rough, wipe=wipe, name=name); me = o.data; nu, nv = 40, 14; VV, FC, UV = [], [], []
    for j in range(nv+1):
        z = z0+(z1-z0)*j/nv; R = cup_r(z)+off
        for i in range(nu+1): th = (i/nu-.5)*w/cup_r((z0+z1)/2)+ang-PI/2; VV.append((R*math.cos(th), R*math.sin(th), z))
    for j in range(nv):
        for i in range(nu): a = j*(nu+1)+i; FC.append((a, a+1, a+nu+2, a+nu+1)); UV += [(p/nu, q/nv) for p, q in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
    m = me.materials[0]; m2 = D().meshes.new(name); m2.from_pydata(VV, [], FC); m2.uv_layers.new().data.foreach_set('uv', np.array(UV, np.float32).ravel()); m2.materials.append(m); m2.polygons.foreach_set('use_smooth', [True]*len(FC)); o.data = m2; n.b.inputs['Coat Weight'].default_value = 1.0; return o
def _gd2d(d, Fn, im, tagl=True):
    W, H = im.size; d.text((W/2, H*.30), 'गोडवा', font=Fn(H*.46, A8), fill=JAG, anchor='mm'); d.text((W/2, H*.62), 'अमृततुल्य', font=Fn(H*.20, HB), fill=TEAL, anchor='mm')
    if tagl: d.text((W/2, H*.86), 'चहा गुळाचा, नाद रोजचा!', font=Fn(H*.125, HB), fill=INK, anchor='mm')
def _tagl(d, Fn, im): W, H = im.size; d.text((W/2, H*.27), 'चहा गुळाचा,', font=Fn(H*.42, A8), fill=JAG, anchor='mm'); d.text((W/2, H*.73), 'नाद रोजचा!', font=Fn(H*.42, A8), fill=TEAL, anchor='mm')
LOGO = AS_+'/manashanti_logo.png'
def set_level(o, u, z0=.0040, z1=.050): z = z0+(z1-z0)*u; r = cup_r(z)-.0020; o.location.z = z; o.scale = (r/.030, r/.030, 1)
def cup(loc=(0,0,0), parent=None, rot=0, s=1.0, level=.9, art='ms', back=None, chai=None, foam=True, wipe=None, col='#fbf7ef', lite=False):
    """returns (empty, chai surface). art/back: 'ms' Manashanti logo, 'gd' Godva mark, 'tl' tagline, None plain"""
    e = empty('cup', loc, parent, (0,0,rot)); e.scale = (s,)*3; m = ceramic(col); k = 'cupm'+col+str(lite)
    if k in MESHC and MESHC[k].name in D().meshes: link(D().objects.new('cb', MESHC[k]), e)
    else:
        out = [(r*CR, z*CR) for r, z in CP]; inn = [(max(.0001, r*CR-.0026), z*CR) for r, z in CP[6:-1]]; pr = [(max(.0001, a), b) for a, b in out]+[(CR*1.0,CR*1.525),(CR*.985,CR*1.54),(CR*.965,CR*1.52)]+inn[::-1]+[(.020,.0042),(.0001,.0035)]; o = revolve('cb', pr, m, e, 24 if lite else 96, axis='Z', angle=60); MESHC[k] = o.data
    hk = k+'h'
    if hk in MESHC and MESHC[hk].name in D().curves: link(D().objects.new('ch', MESHC[hk]), e)
    else: h = tube('ch', [(cup_r(.0475)-.002,0,.0475),(CR*1.12,0,.0520),(CR*1.42,0,.0445),(CR*1.42,0,.0310),(CR*1.13,0,.0205),(cup_r(.0185)-.002,0,.0185)], .0044, m, e, 2 if lite else 5); MESHC[hk] = h.data
    if not lite: ring = revolve('rr', [(cup_r(.0515)-.0028,.0515),(cup_r(.0530)-.0027,.0530)], simple('#a3402a', .25, coat=.8, name='cring'), e, 96, axis='Z', angle=180)
    sf = None
    if level is not None:
        g = 72 if not lite else 20; VV = [(0,0,0)]+[(.030*q*math.cos(2*PI*i/g), .030*q*math.sin(2*PI*i/g), .0008*(q > .97)) for q in (.35,.7,.93,1.0) for i in range(g)]; FC = [(0,1+i,1+(i+1) % g) for i in range(g)]+[(1+j*g+i,1+(j+1)*g+i,1+(j+1)*g+(i+1) % g,1+j*g+(i+1) % g) for j in range(3) for i in range(g)]; sf = mesh('chai', VV, FC, chai or chai_m(), e, True, angle=180); set_level(sf, level)
        if foam and not lite: r = np.random.default_rng(int(abs(loc[0])*1000)+3); q = 90; a = r.uniform(0, 6.28, q); d = .030*(1-np.abs(r.normal(0, .05, q))-.02); P = np.stack([d*np.cos(a), d*np.sin(a), np.full(q, .0004)], 1); bv, bf = kit._blob(.0008, .0008, .0006, 8, 5); VV, Fc = kit._merge(bv, bf, kit._mats(np.repeat(np.eye(3)[None], q, 0), P, r.uniform(.4, 1.6, q))); kit._obj('fm', VV, Fc, simple('#e2ab6a', .1, coat=1, name='foam'), sf)
    for w_, a in ((art, 0), (back, PI)):
        if w_ == 'ms': on_cup(LOGO, .046, .0145, .0145+.046*.527, a, e, wipe=wipe if a == 0 else None)
        elif w_ == 'gd': on_cup(paint_png('cup_gd', (1200,700), _gd2d), .050, .011, .011+.050*.583, a, e, wipe=wipe if a == 0 else None)
        elif w_ == 'tl': on_cup(paint_png('cup_tl', (1200,560), _tagl), .052, .013, .013+.052*.467, a, e, wipe=wipe if a == 0 else None)
    return e, sf
def fill(sf, t0, t1, u0=.05, u1=.9):
    for i in range(9): q = i/8; set_level(sf, u0+(u1-u0)*q); sf.keyframe_insert('location', frame=F(t0+(t1-t0)*q)); sf.keyframe_insert('scale', frame=F(t0+(t1-t0)*q))
def saucer(loc=(0,0,0), parent=None, s=1.0, col='#fbf7ef'): e = empty('sau', loc, parent); e.scale = (s,)*3; revolve('s', [(.0001,.004),(.022,.004),(.024,.006),(.045,.009),(.060,.0155),(.0615,.016),(.060,.0135),(.044,.006),(.026,.001),(.0001,.001)], ceramic(col), e, 96, axis='Z', angle=60); revolve('sr', [(.0545,.0135),(.0572,.0147)], simple('#a3402a', .25, coat=.8, name='cring'), e, 96, axis='Z', angle=180); return e
def stream(pts, r, m, t0=None, t1=None, parent=None, d=.10):
    """liquid falling along pts; appears top-down at t0, breaks off top-down at t1"""
    o = tube('str', pts, r, m, parent, 6); cu = o.data
    for i, p in enumerate(cu.splines[0].bezier_points): p.radius = 1.25-.45*i/(len(pts)-1)+(.10*(-1)**i)
    if t0 is not None:
        for t, v in ((t0-.034, .001), (t0+d, 1.0)): cu.bevel_factor_end = v; cu.keyframe_insert('bevel_factor_end', frame=F(t))
        for t, h in ((t0-9, True), (t0, False)): o.hide_render = h; o.keyframe_insert('hide_render', frame=F(t))
    if t1 is not None:
        for t, v in ((t1, 0), (t1+d, .999)): cu.bevel_factor_start = v; cu.keyframe_insert('bevel_factor_start', frame=F(t))
        o.hide_render = True; o.keyframe_insert('hide_render', frame=F(t1+d+.02))
    return o
def splash(t0, loc, m, s=.5, clip=.050, n=64, parent=None, speed=1.0):
    """simulated crown (prep_splash.py), one mesh per frame; the puddle outside radius clip is cut away"""
    e = empty('spl', loc, parent); e.scale = (s,)*3; f0 = int(round(F(t0)))
    for i in range(n):
        k = min(64, 1+int(i*speed)); p = f'{HERE}/assets/splash/f{k:03d}.npz'
        if not os.path.exists(p): continue
        z = np.load(p); v = z['v'].astype(np.float32); f = z['t']; bad = (v[:, 2] < .0075) & (np.hypot(v[:, 0], v[:, 1]) > clip); f = f[~bad[f].any(1)]
        if len(f) < 4: continue
        o = kit._obj('sp%d' % i, v, f, m, e); o.hide_render = True; o.keyframe_insert('hide_render', frame=f0+i-1); o.hide_render = False; o.keyframe_insert('hide_render', frame=f0+i); o.hide_render = True; o.keyframe_insert('hide_render', frame=f0+i+1)
    return e
def drops(p, t0, m, n=26, v=1.0, seed=1, s=.0022, d=.7, floor=.002, up=1.0):
    """separate droplets on ballistic arcs"""
    r = np.random.default_rng(seed); bv, bf = kit._blob(s, s, s*1.15, 12, 8)
    for i in range(n):
        o = kit._obj('dr', np.asarray(bv)*r.uniform(.4, 1.4), np.asarray(bf), m); a = r.uniform(0, 6.28); vh = v*r.uniform(.12, .5); vz = v*up*r.uniform(.6, 1.35)
        for k in range(8): u = k/7*d; o.location = (p[0]+vh*math.cos(a)*u, p[1]+vh*math.sin(a)*u, max(floor, p[2]+vz*u-2.6*u*u)); o.keyframe_insert('location', frame=F(t0+u))
        for t, h in ((t0-9, True), (t0, False)): o.hide_render = h; o.keyframe_insert('hide_render', frame=F(t))
# ------------------------------------------------------------------ food
def _jag():
    def f():
        n = N('jag'); v = n.coord(); a = n.noise(55, 6, .68, v); b = n.noise(260, 4, .7, v); g = n.add('NewGeometry'); pt = n.ramp(g.outputs['Pointiness'], .44, .58); c = n.mix(n.ramp(a, .32, .70), srgb('#a3520f'), srgb('#e08f2c')); c = n.mix(n.math('MULTIPLY', pt, .45), c, srgb('#f3b65a')); n.p(Base_Color=c, Roughness=n.math('ADD', .26, n.math('MULTIPLY', b, .3)), Coat_Weight=.35, Coat_Roughness=.25); n.bump(n.math('ADD', a, n.math('MULTIPLY', b, .5)), 1.0, .05); return n.m
    return mat(('jag',), f)
def jaggery(loc=(0,0,0), parent=None, s=.022, rot=(0,0,0), seed=1):
    """broken cube of jaggery, side s, centred"""
    k = 'jag%d' % (seed % 5)
    if not (k in MESHC and MESHC[k].name in D().meshes):
        r = np.random.default_rng(seed % 5); n = 26; VV, FC = [], []; idx = {}
        def vid(p):
            q = tuple(np.round(p, 5))
            if q not in idx:
                x = np.array(p, float); l = np.abs(x)**6; x = x*(.5/max(1e-6, l.sum()**(1/6)))*1.0; d = Vector(x*3.2)+Vector((seed*2.7,1,4)); h = .20*MN_.noise(d)+.13*MN_.noise(d*2.3)+.07*MN_.noise(d*5.5); idx[q] = len(VV); VV.append(tuple(x*(1+h)))
            return idx[q]
        for ax in range(3):
            for sg in (-1, 1):
                for i in range(n):
                    for j in range(n):
                        c = []
                        for a, b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1)): p = [0,0,0]; p[ax] = sg*1.0; p[(ax+1) % 3] = a/n*2-1; p[(ax+2) % 3] = b/n*2-1; c.append(vid(p))
                        FC.append(tuple(c))
        o = mesh(k, VV, FC, _jag(), parent, True, angle=180); MESHC[k] = o.data
    else: o = link(D().objects.new(k, MESHC[k]), parent)
    o.location = loc; o.rotation_euler = rot; o.scale = (s, s*(.85+.1*(seed % 3)), s*(.8+.08*(seed % 4))); return o
def jagbowl(loc=(0,0,0), parent=None, s=1.0, seed=1):
    e = empty('jb', loc, parent); e.scale = (s,)*3; revolve('b', [(.0001,.002),(.022,.0),(.024,.004),(.042,.022),(.050,.040),(.048,.040),(.040,.024),(.020,.007),(.0001,.006)], copper(), e, 72, axis='Z', angle=50); r = np.random.default_rng(seed)
    for i, (x, y, z) in enumerate(((-.018,-.012,.028),(.016,-.016,.029),(.0,.018,.030),(-.026,.014,.034),(.026,.012,.035),(.0,-.004,.047),(.012,.012,.052),(-.012,.004,.054))): jaggery((x,y,z), e, .023, tuple(r.uniform(-.7, .7, 3)), i)
    return e
def bun_half(top, h, R=.050, parent=None, loc=(0,0,0), rot=(0,0,0), seed=1):
    """soft round Irani bun: glossy egg-washed dome (top) or flat-bottomed base"""
    e = empty('bun', loc, parent, rot); nu, nv = 72, 20; VV = []
    for j in range(nv+1):
        u = j/nv; q = u*PI/2; rr, z = (math.cos(q)**.62 if j < nv else 0, h*math.sin(q)**.90) if top else ((.0 if j == 0 else .86 if j == 1 else min(1, .90+.10*math.sin(min(1, u*1.6)*PI/2))), 0 if j < 2 else h*u)
        for i in range(nu): t = 2*PI*i/nu; w = 1+.022*MN_.noise(Vector((math.cos(t)*1.4+seed*2, math.sin(t)*1.4, u*1.4))); VV.append((R*rr*math.cos(t)*w, R*rr*math.sin(t)*w, z*(1+.03*MN_.noise(Vector((math.cos(t)*rr*2+seed, math.sin(t)*rr*2, 3))))))
    mesh('r', VV, [(j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+(i+1) % nu, (j+1)*nu+i) for j in range(nv) for i in range(nu)], V._bread(True) if top else _bbot(), e, True, angle=180); zc = -.0002 if top else h+.0002; mesh('c', [(0,0,zc)]+[(R*.985*math.cos(2*PI*i/nu), R*.985*math.sin(2*PI*i/nu), zc) for i in range(nu)], [(0, 1+i, 1+(i+1) % nu) for i in range(nu)], _crumb(), e, False); return e
def _bbot():
    def f(): n = N('bbot'); v = n.coord(); q = n.add('SeparateXYZ'); n.l.new(v, q.inputs[0]); a = n.noise(26, 5, .6, v); z = n.math('ADD', q.outputs[2], n.math('MULTIPLY', n.math('SUBTRACT', a, .5), .010)); n.p(Base_Color=n.mix(n.ramp(z, .004, .020), n.mix(a, srgb('#9a4c12'), srgb('#c07426')), srgb('#ecc487')), Roughness=.6, Coat_Weight=.12, Coat_Roughness=.35); n.bump(n.noise(190, 4, .7, v), .35, .0012); return n.m
    return mat(('bbot',), f)
def butter_m(): return _goo('#ffc933', '#ffdd70', 'maska', .16)
def bunmaska(loc=(0,0,0), parent=None, rot=0, s=1.0, seed=1, pat=True, parts=False, tilt=.10):
    """bun split and packed with butter; a pat melts on top"""
    e = empty('bm', loc, parent, (0,0,rot)); e.scale = (s,)*3; b = bun_half(False, .021, parent=e, seed=seed); g = empty('mk', (0,0,.0215), e); smear(butter_m(), .0485, .0, g, seed+2, .45, .0100, .97); t = empty('lid', (0,.044,.0320), e, (-tilt,0,0)); u = bun_half(True, .036, parent=t, loc=(0,-.044,0), seed=seed+1); p = None
    if pat: p = empty('pat', (0,-.044,.0350), t); smear(butter_m(), .019, .0, p, seed+5, 1.5, .0022, .9); box('cu', (.020,.018,.010), (0,.001,.0060), butter_m(), p, .0028, (0,0,.3), 3)
    return (e, dict(bot=b, mid=g, lid=t, pat=p)) if parts else e
def plate(loc=(0,0,0), parent=None, R=.075, col='#fbf7ef'): return revolve('pl', [(.0001,.002),(R*.62,.002),(R*.66,.004),(R*.95,.010),(R,.0125),(R*.985,.0135),(R*.93,.0115),(R*.64,.0062),(.0001,.0045)], ceramic(col), parent, 96, loc, axis='Z', angle=60)
# ------------------------------------------------------------------ vessels
def pan(loc=(0,0,0), parent=None, R=.105, H=.095, rot=0, level=.0, liq=None):
    """copper-bottomed saucepan with a long handle. returns empty, liquid surface"""
    e = empty('pan', loc, parent, (0,0,rot)); S = steel(.16); revolve('w', [(.0001,0),(R-.010,0),(R-.002,.006),(R,.016),(R,H),(R+.005,H+.004),(R+.004,H+.006),(R-.003,H+.002),(R-.003,.016),(R-.012,.004),(.0001,.004)], S, e, 96, axis='Z', angle=40); revolve('cb', [(.0001,-.001),(R-.009,-.001),(R-.001,.006),(R+.0012,.016),(R+.0012,.030),(R+.0002,.030)], copper(), e, 96, axis='Z', angle=40); box('hb', (.055,.018,.006), (R+.022,0,H-.012), S, e, .002); cyl('hh', (R+.045,0,H-.012), (R+.205,0,H+.012), .0105, teak('#5a3018', 6), e, 24, .004); sf = None
    if liq is not None: g = 72; sf = mesh('lq', [(0,0,0)]+[((R-.0035)*q*math.cos(2*PI*i/g), (R-.0035)*q*math.sin(2*PI*i/g), 0) for q in (.5,1) for i in range(g)], [(0,1+i,1+(i+1) % g) for i in range(g)]+[(1+i,1+g+i,1+g+(i+1) % g,1+(i+1) % g) for i in range(g)], liq, e, True, angle=180); sf.location.z = .006+(H-.02)*level
    return e, sf
def boil(sf, R, a, b, seed=1, n=420, dens=1.0):
    """rolling boil: foam domes swelling and bursting in groups, more at the rim"""
    r = np.random.default_rng(seed); fm = _goo('#b07a45', '#d9b383', 'bfoam', .14); bv, bf = kit._blob(.0040, .0040, .0024, 14, 8)
    for g in range(8):
        m = int(n*dens/8); q = 1-r.power(1.6, m)*.0; d = R*np.sqrt(r.uniform(.02, 1, m))*.94; d = np.where(r.random(m) < .45, R*r.uniform(.80, .955, m), d); t = r.uniform(0, 6.28, m); P = np.stack([d*np.cos(t), d*np.sin(t), np.zeros(m)], 1); VV, Fc = kit._merge(bv, bf, kit._mats(np.repeat(np.eye(3)[None], m, 0), P, r.uniform(.22, 1.35, m)**1.3)); o = kit._obj('bub', VV, Fc, fm if g % 3 else chai_m(), sf); ph = r.uniform(0, 6)
        for k in range(int((b-a)*12)+3): tt = a+k/12; o.scale = (1, 1, .55+.55*abs(math.sin(tt*6.5+ph))); o.rotation_euler = (0,0,.10*math.sin(tt*2.2+ph)); o.keyframe_insert('scale', frame=F(tt)); o.keyframe_insert('rotation_euler', frame=F(tt))
def kettle(loc=(0,0,0), parent=None, rot=0, s=1.0, m=None):
    """the classic tapri kettle; origin at the base centre, spout to +x. mouth of the spout at (.128,0,.108)*s"""
    e = empty('ket', loc, parent, (0,0,rot)); e.scale = (s,)*3; m = m or copper(); revolve('b', [(.0001,0),(.062,0),(.070,.006),(.078,.030),(.074,.060),(.056,.088),(.040,.100),(.038,.106),(.0001,.106)], m, e, 96, axis='Z', angle=50); revolve('l', [(.0001,.128),(.006,.127),(.009,.121),(.006,.115),(.012,.113),(.030,.110),(.041,.105),(.0001,.105)], brass(), e, 64, axis='Z', angle=50); o = tube('sp', [(.064,0,.032),(.088,0,.050),(.104,0,.082),(.128,0,.108)], .0115, m, e, 6)
    for p, r_ in zip(o.data.splines[0].bezier_points, (1.55,1.15,.85,.72)): p.radius = r_
    tube('h', [(-.046,0,.094),(-.054,0,.140),(-.030,0,.176),(.022,0,.176),(.046,0,.140),(.040,0,.098)], .0042, brass(), e, 4); cyl('hg', (-.026,0,.1785), (.020,0,.1785), .0085, teak('#5a3018', 6), e, 20, .003); return e
def boiler(loc=(0,0,0), parent=None, s=1.0):
    """amruttulya copper vessel with tap, brass bands and dome lid; .30 m tall at scale 1"""
    e = empty('blr', loc, parent); e.scale = (s,)*3; c = copper(); revolve('b', [(.0001,.020),(.070,.020),(.074,.026),(.098,.055),(.104,.10),(.104,.17),(.092,.21),(.074,.225),(.0001,.225)], c, e, 96, axis='Z', angle=50); [revolve('r', [(q,z-.004),(q+.004,z),(q,z+.004)], brass(), e, 96, axis='Z', angle=60) for q, z in ((.104,.10),(.104,.17),(.0745,.225))]; revolve('ld', [(.0001,.292),(.007,.290),(.010,.282),(.006,.272),(.016,.268),(.050,.255),(.074,.232),(.074,.226),(.0001,.226)], c, e, 96, axis='Z', angle=50); revolve('ft', [(.062,.021),(.080,.0),(.074,.0),(.056,.021)], brass(), e, 64, axis='Z'); cyl('tp', (0,-.100,.062), (0,-.140,.062), .007, brass(), e, 20); cyl('td', (0,-.134,.064), (0,-.134,.042), .0055, brass(), e, 20); box('tk', (.030,.006,.007), (0,-.122,.074), brass(), e, .002); [tube('hd', [(sg*.098,0,.185),(sg*.126,0,.190),(sg*.126,0,.150),(sg*.102,0,.140)], .005, brass(), e, 4) for sg in (-1, 1)]; return e
def jug(loc=(0,0,0), parent=None, rot=0, s=1.0, liq=None, txt='५०० ml', lv=.72):
    """glass measuring jug, spout to +x"""
    e = empty('jug', loc, parent, (0,0,rot)); e.scale = (s,)*3; R, H = .042, .115; g = glass('#f3fbfa', .34); o = revolve('g', [(.0001,.0),(R-.004,0),(R,.004),(R,H-.006),(R+.003,H),(R,H),(R-.002,H-.008),(R-.002,.006),(.0001,.004)], g, e, 72, axis='Z', angle=50); o.visible_shadow = False; box('sp', (.016,.018,.004), (R+.006,0,H-.002), g, e, .0018, (0,-.35,0)); tube('h', [(-R,0,H-.014),(-R-.030,0,H-.016),(-R-.034,0,H*.5),(-R-.024,0,.026),(-R,0,.022)], .0052, glass('#dff1ef', .7), e, 4)
    if liq: revolve('lq', [(.0001,.0045),(R-.0032,.0045),(R-.0026,.010),(R-.0026,H*lv),(.0001,H*lv)], liq, e, 72, axis='Z', angle=50)
    def f(d, Fn, im): W, H_ = im.size; [d.line([(60, y), (60+(170 if i % 2 == 0 else 100), y)], fill=RED, width=9) for i, y in enumerate(range(60, 560, 70))]; d.text((W*.62, 95), txt, font=Fn(118, A8), fill=RED, anchor='mm')
    decal(paint_png('jug_'+str(abs(hash(txt)) % 9999 if 0 else len(txt)), (700,600), f), .056, .048, (0,0,H*.52), (PI/2,0,0), e, .3, curve=R+.0006); return e
# ------------------------------------------------------------------ the client's brand
def pouch(kind='cardamom', loc=(0,0,0), parent=None, rot=0, s=1.0, tilt=0):
    """stand-up pouch with the client's real artwork; .165 x .266 m, bottom at z=0"""
    e = empty('pch', loc, parent, (tilt,0,rot)); e.scale = (s,)*3; p = f'{AS_}/pack_{kind}.png'; W, H = .165, .266; nu, nv = 30, 48; VV, FC, UV = [], [], []
    dp = lambda x, z: (.034*max(0, 1-abs(x)**2.6)**.62)*(np.clip((1-z)/.80, 0, 1)**.62)*(1 if z < .885 else 0)+.0012
    for sd in (-1, 1):
        for j in range(nv+1):
            z = j/nv
            for i in range(nu+1): x = i/nu*2-1; w = 1-.012*math.sin(z*PI); y = sd*(dp(x, z)+.0010*MN_.noise(Vector((x*2.4, z*5, sd*3)))*(z < .88)); VV.append((x*W/2*w, y, z*H-.004*(1-abs(x)**2)*(z < .02)*0))
    q = (nu+1)*(nv+1)
    for sd in (0, 1):
        for j in range(nv):
            for i in range(nu): a = sd*q+j*(nu+1)+i; c = (a, a+1, a+nu+2, a+nu+1); u = [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; FC.append(c if sd == 0 else c[::-1]); u = [(.014+.972*k/nu, .016+.982*l/nv) for k, l in u]; UV += u if sd == 0 else [(1-k, l) for k, l in u][::-1]
    for j in range(nv):
        for i in (0, nu): a = j*(nu+1)+i; FC.append((a, a+nu+1, q+a+nu+1, q+a)); UV += [(.02,.5)]*4
    for i in range(nu): FC.append((i, q+i, q+i+1, i+1)); UV += [(.02,.1)]*4
    def f(): n = N('pk'+kind); t = n.tex(p, n.coord('UV')); n.p(Base_Color=t.outputs[0], Roughness=.30, Metallic=.12, Coat_Weight=.35, Coat_Roughness=.18); return n.m
    me = D().meshes.new('pouch'); me.from_pydata(VV, [], FC); me.uv_layers.new().data.foreach_set('uv', np.array(UV, np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True]*len(FC)); me.materials.append(mat(('pack', kind), f)); link(D().objects.new('pouch', me), e); return e
def badge(loc=(0,0,0), parent=None, w=.30, rot=(PI/2,0,0), th=.10):
    """the client's logo as a thick gold-edged plaque, local XY facing +Z, centred"""
    e = empty('bdg', loc, parent, rot); P = np.load(AS_+'/logo_outline.npy')*w; t = w*th; a = mesh('bk', [(x,y,-t) for x, y in P]+[(x,y,0) for x, y in P], [tuple(range(len(P)))[::-1], tuple(range(len(P), 2*len(P)))]+[(i,(i+1) % len(P),len(P)+(i+1) % len(P),len(P)+i) for i in range(len(P))], simple('#d9a02c', .22, .9, name='bgold'), e, True, w*.010, 3, angle=50); o, n = decal(LOGO, w*.992, w*.992*.527, (0,0,w*.0030), (0,0,0), e, .22, name='bface'); n.b.inputs['Coat Weight'].default_value = .8; return e
# ------------------------------------------------------------------ small things
def pawn(loc=(0,0,0), parent=None, col=JAG, s=1.0): e = empty('pwn', loc, parent); e.scale = (s,)*3; k = 'pw'+col; m = simple(col, .22, coat=.9, name='pw'+col); pr = [(.0001,0),(.016,0),(.0165,.004),(.0135,.008),(.0095,.018),(.0065,.034),(.0068,.037),(.0105,.039),(.0105,.041),(.0060,.043)]+[(.0112*math.sin(q), .0520-.0112*math.cos(q)) for q in np.linspace(.55, PI, 14)]; revolve('p', [(max(.0001, r), z) for r, z in pr], m, e, 40, axis='Z', angle=50); return e
def hop(o, pts, h=.03):
    """pts = [(sec, (x,y,z))] with a jump arc between neighbours"""
    for (t0, p0), (t1, p1) in zip(pts, pts[1:]):
        for i in range(5): u = i/4; o.location = tuple(p0[k]+(p1[k]-p0[k])*u+(h*4*u*(1-u) if k == 2 else 0) for k in range(3)); o.keyframe_insert('location', frame=F(t0+(t1-t0)*u))
def bubble(txt, name, loc, parent=None, w_=.13, col='#ffffff', fg=INK, sz=120, two=None, side=-1):
    """speech bubble card standing upright, facing -y"""
    e = empty('bub', loc, parent); h = w_*(.36 if not two else .56); c = simple(col, .35, coat=.4, name='bb'+col); box('b', (w_,.012,h), (0,0,h/2), c, e, h*.22 if 0 else .0055); x = side*w_*.20; mesh('t', [(x-w_*.08,-.005,.003),(x+w_*.06,-.005,.003),(x+side*w_*.06,-.005,-w_*.14),(x-w_*.08,.005,.003),(x+w_*.06,.005,.003),(x+side*w_*.06,.005,-w_*.14)], [(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2),(0,3,4,1)], c, e, False)
    def f(d, Fn, im):
        W, H = im.size
        if two: d.text((W/2, H*.30), txt, font=Fn(sz, HB), fill=fg, anchor='mm'); d.text((W/2, H*.70), two, font=Fn(sz*1.12, A8), fill=JAG if fg == INK else fg, anchor='mm')
        else: d.text((W/2, H*.53), txt, font=Fn(sz, A8), fill=fg, anchor='mm')
    decal(paint_png('bb_'+name, (900, 324 if not two else 504), f), w_*.96, h*.96, (0,-.0066,h/2), (PI/2,0,0), e, .5); return e
def plank(txt, name, loc, parent=None, w=.13, col=TEAL, fg=CREAM, sz=150, sub=None, rot=(PI/2,0,0), wh=(900,300), th=.010, subc='#ffd98a'):
    """printed slab"""
    def f(d, Fn, im): W, H = im.size; d.rounded_rectangle([0,0,W-1,H-1], 30, fill=col); d.text((W/2, H*(.53 if not sub else .40)), txt, font=Fn(sz, A8), fill=fg, anchor='mm'); sub and d.text((W/2, H*.79), sub, font=Fn(sz*.42, HB), fill=subc, anchor='mm')
    return cardbox('pk_'+name, wh, f, loc, rot, parent, w, th, col)
def ptag(txt, name, loc, parent=None, w=.10, col=MARI, fg=INK, stand=True, sz=250, sub=None):
    """price card on a brass foot; origin on the table"""
    e = empty('ptg', loc, parent); h = w*.42; plank(txt, 'pt_'+name, (0,0,.016+h/2), e, w, col, fg, sz, sub, (PI/2-.10,0,0), (900,378), .007, fg)
    if stand: box('st', (w*.5,.026,.007), (0,.004,.0035), brass(), e, .002); box('sn', (w*.36,.005,.018), (0,.004,.011), brass(), e, .001)
    return e
def coin():
    e = MESHC.get('coinm')
    if e is None or e.name not in D().meshes:
        o = revolve('coinm', [(.0001,.0030),(.0118,.0030),(.0126,.0040),(.0150,.0040),(.0155,.0032),(.0155,.0008),(.0150,0),(.0001,0)], simple('#f0b02c', .20, .95, name='gcoin'), None, 56, axis='Z', angle=40); MESHC['coinm'] = o.data; e = o.data; D().objects.remove(o)
    o = link(D().objects.new('coin', e)); t = decal(paint_png('rs1', (300,300), lambda d, Fn, im: d.text((150,160), '₹', font=Fn(230, A8), fill='#8a5206', anchor='mm')), .019, .019, (0,0,.00306), (0,0,0), o, .3)[0]; return o
def led(loc, parent, w, vals, name, unit='', rot=(PI/2-.35,0,0), col='#ffb020'):
    """display showing vals = [(sec, text)] one after another"""
    e = empty('led', loc, parent, rot); h = w*.32; box('b', (w*1.06,h*1.16,.008), (0,0,-.0045), simple('#0d0f10', .2, coat=.8, name='ledb'), e, .003); L = []
    for i, (t, s) in enumerate(vals):
        o = decal(paint_png(f'led_{name}{i}', (900,288), lambda d, Fn, im: d.text((450,154), s+unit, font=Fn(200, A8), fill=col, anchor='mm')), w, h, (0,0,.0006), (0,0,0), e, .4, emit=1.5)[0]
        for tt, hh in [(t-9, i > 0)]+([(t, False)] if i else [])+([(vals[i+1][0], True)] if i+1 < len(vals) else []): o.hide_render = hh; o.keyframe_insert('hide_render', frame=F(tt))
    return e
def num3d(s, size, loc, parent=None, m=None, ext=None, rot=(PI/2,0,0)):
    """big extruded number: gold face, dark edge"""
    e = empty('num', loc, parent, rot); x = ext or size*.11; stext(s, size, (0,0,0), (0,0,0), m or simple('#ffb41f', .20, .35, coat=.9, name='numg', emit='#ff9a10', es=.12), e, A8, ext=x, bevel=size*.012); stext(s, size, (size*.0,0,-x*1.35), (0,0,0), simple('#7a2f08', .4, coat=.4, name='numb'), e, A8, ext=x*.9, bevel=size*.026); return e
def notes_rain(n, box_, a, b, seed=1, vel=.55, s=.55):
    import env; r = np.random.default_rng(seed)
    for i in range(n):
        o = env.note_sheet(None, r.uniform(.1, .5)); o.scale = (s,)*3; x, y = r.uniform(*box_[0]), r.uniform(*box_[1]); z0 = r.uniform(*box_[2])+vel*(b-a)*.6; rr = r.uniform(-1, 1, 3); w_ = r.uniform(-2.2, 2.2, 3)
        for k in range(7): u = k/6; t = a+(b-a)*u; o.location = (x+.03*math.sin(u*5+i), y, z0-vel*(b-a)*1.2*u); o.rotation_euler = tuple(rr+w_*u*(b-a)*.6); o.keyframe_insert('location', frame=F(t)); o.keyframe_insert('rotation_euler', frame=F(t))
def confetti(n, box_, a, b, seed=1, vel=.8, s=.012):
    r = np.random.default_rng(seed); C5 = ('#f6a51e','#c00d0d','#1f8a3b','#fff3dc','#1b8c99')
    for g in range(24):
        m = n//24; P = np.stack([r.uniform(*q, m)*.35 for q in ((box_[0][0]-box_[0][1], box_[0][1]-box_[0][0]), (box_[1][0]-box_[1][1], box_[1][1]-box_[1][0]), (box_[2][0]-box_[2][1], box_[2][1]-box_[2][0]))], 1); nr = r.normal(size=(m, 3)); nr /= np.linalg.norm(nr, axis=1, keepdims=True); bv = np.array([(-s/2,-s*.3,0),(s/2,-s*.3,0),(s/2,s*.3,0),(-s/2,s*.3,0)]); VV, Fc = kit._merge(bv, [(0,1,2,3)], kit._mats(kit._basis(nr, r.uniform(0, 6.28, m), np.full(m, .3), r), P, r.uniform(.6, 1.3, m))); o = kit._obj('cf', VV, Fc, simple(C5[g % 5], .35, coat=.4, name='cf'+C5[g % 5])); c = [r.uniform(*q) for q in box_]; w_ = r.uniform(-2.5, 2.5, 3)
        for k in range(6): u = k/5; o.location = (c[0]+.05*math.sin(u*4+g), c[1], c[2]+vel*(b-a)*(.5-u)); o.rotation_euler = tuple(w_*u); o.keyframe_insert('location', frame=F(a+(b-a)*u)); o.keyframe_insert('rotation_euler', frame=F(a+(b-a)*u))
def leaf(loc, parent=None, s=.03, rot=(0,0,0)):
    n = 14; VV, FC = [], []
    for i in range(n+1): u = i/n; w = .30*math.sin(PI*u**.85)*s; [VV.append((x*w, (u-.5)*s, abs(x)*w*.35+.10*s*math.sin(u*PI))) for x in (-1, 0, 1)]
    for i in range(n): a = i*3; FC += [(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)]
    return mesh('lf', VV, FC, simple('#3f8a2c', .35, coat=.4, name='leaf'), parent, True, loc=loc, rot=rot, angle=180)
# ------------------------------------------------------------------ the mark
def godva(loc=(0,0,0), parent=None, h=.10, rot=(PI/2,0,0), sub=True, m=None):
    """गोडवा as three thick caramel letters joined by one head line + ribbon अमृततुल्य. returns empty, letters, ribbon"""
    from PIL import ImageFont
    e = empty('gdv', loc, parent, rot); m = m or simple('#d9791c', .16, coat=1.0, name='gdvm'); c = simple(CREAM, .35, coat=.4, name='gdvc'); f = ImageFont.truetype(f'{FD}/{A8}', 700); G = ['गो','ड','वा']; bb = [f.getbbox(g, anchor='ls') for g in G]; k = h/700; top = min(b[1] for b in bb); bot = max(b[3] for b in bb); W = sum(b[2]-b[0] for b in bb)-24; x = -W/2; L = []
    for g, b in zip(G, bb):
        w = b[2]-b[0]; q = empty('g', ((x+w/2)*k, -((b[1]+b[3])/2-(top+bot)/2)*k, 0), e); stext(g, h, (0,0,0), (0,0,0), m, q, A8, ext=h*.085, bevel=h*.014); stext(g, h, (0,0,-h*.10), (0,0,0), c, q, A8, ext=h*.07, bevel=h*.040); L.append(q); x += w-12
    rb = None
    if sub: rb = empty('rb', (0,-h*.60,h*.02), e); plank('अमृततुल्य', 'amrt', (0,0,0), rb, h*1.45, TEAL, '#ffd98a', 190, None, (0,0,0), (1000,250), h*.10)
    return e, L, rb
# ------------------------------------------------------------------ the shop: गोडवा अमृततुल्य, 100 sq ft
def _sign(d, Fn, im): W, H = im.size; d.text((W/2, H*.36), 'गोडवा', font=Fn(H*.62, A8), fill='#ffc24a', anchor='mm'); d.text((W/2, H*.82), 'अमृततुल्य', font=Fn(H*.27, A8), fill=CREAM, anchor='mm')
def _poster(d, Fn, im): W, H = im.size; from PIL import Image; d.rectangle([0,0,W,H], fill='#fff6e4'); l = Image.open(LOGO).convert('RGBA'); w = int(W*.78); l = l.resize((w, int(w*.527)), Image.LANCZOS); im.alpha_composite(l, ((W-w)//2, int(H*.06))); d.text((W/2, H*.58), 'गुळाचा चहा', font=Fn(W*.17, A8), fill=JAG, anchor='mm'); d.text((W/2, H*.76), '₹१५', font=Fn(W*.26, A8), fill=RED, anchor='mm'); d.rectangle([14,14,W-15,H-15], outline='#d9a02c', width=12)
def shop(parent=None, lamps=1.0, sign=True, shutter=False, food=True, name=None, col=None, plain=False):
    """real size, front towards -y. returns dict of the groups that fly in one by one"""
    e = parent or empty('shop'); W, Dp, H = 3.05, 1.9, 2.62; br = brass(); wd = teak('#7a4422'); G = dict(root=e); g = lambda n: G.setdefault(n, empty('g_'+n, (0,0,0), e)); c1 = col or TEAL
    b = g('base'); box('ct', (W,.60,.98), (0,-.55,.49), simple(col, .4, coat=.3, name='shc'+col) if col else ztiles(), b, .006); box('tp', (W+.12,.74,.055), (0,-.56,1.008), marble(), b, .012, seg=3); box('kick', (W-.02,.54,.10), (0,-.565,.05), simple('#1a0f0a', .5, name='kick'), b, .003); [box('bd', (W+.006,.016,.022), (0,-.852,z), br, b, .003) for z in (.13,.93)]
    if not plain: decal(paint_png('front', (2000,330), lambda d, Fn, im: d.text((1000,170), 'चहा गुळाचा, नाद रोजचा!', font=Fn(200, A8), fill='#ffe2a6', anchor='mm')), 2.1, .3465, (0,-.8535,.60), (PI/2,0,0), b, .4); tag(b, (0,-.8537,.30), w=.85, col='#ffffff')
    k = g('back'); box('bk', (W,.05,H), (0,.95,H/2), boards('#f7e3b8'), k, 0); [box('sd', (.05,Dp-.35,H), (s*W/2,.20,H/2), simple(c1, .5, coat=.2, name='sside'+c1), k, .006) for s in (-1, 1)]
    if not plain: [wm_plate((s*(W/2+.028),.12,1.62), (PI/2,0,s*PI/2), k, 1.10) for s in (-1, 1)]
    p = g('posts'); [box('post', (.075,.075,H), (s*W/2,-.84,H/2), wd, p, .010) for s in (-1, 1)]
    r = g('roof'); box('rf', (W+.30,2.1,.10), (0,.02,H+.05), wd, r, .014); n = 13; y0, z0, y1, z1 = -.98, H+.05, -1.55, H-.24
    for i in range(n):
        x0, x1 = -(W+.34)/2+(W+.34)*i/n, -(W+.34)/2+(W+.34)*(i+1)/n; m = simple(c1, .6, name='aws'+c1) if i % 2 == 0 else pcoat(CREAM, .6); mesh('aw', [(x0,y0,z0),(x1,y0,z0),(x1,(y0+y1)/2,(z0+z1)/2+.045),(x0,(y0+y1)/2,(z0+z1)/2+.045),(x1,y1,z1),(x0,y1,z1)], [(0,1,2,3),(3,2,4,5)], m, r, False); c = (x0+x1)/2; q = (x1-x0)/2; mesh('sc', [(x0,y1,z1),(x1,y1,z1)]+[(c+q*math.cos(PI*j/10), y1-.002, z1-.06-q*.75*math.sin(PI*j/10)) for j in range(11)], [(0,)+tuple(range(12, 1, -1))+(1,)], m, r, False)
    for i in range(11): x = -W/2+.05+(W-.10)*i/10; o = kit._orb((x,-1.50,H-.42-.05*math.sin(i*PI/2.0)**2), .030, '#ffcf80', 7*lamps+.15); o.parent = r
    tube('wr', [(-W/2,-1.50,H-.36)]+[(-W/2+.05+(W-.10)*i/10,-1.50,H-.385-.05*math.sin(i*PI/2.0)**2) for i in range(11)]+[(W/2,-1.50,H-.36)], .006, iron(), r, 1)
    if sign:
        s_ = g('sign'); box('b', (2.35,.12,.98), (0,-1.02,H+.62), simple(col or '#0a434d', .32, coat=.5, name='sgb'+c1), s_, .05, seg=4)
        for a in ((2.42,.05,.030,0,.505),(2.42,.05,.030,0,-.505),(.030,.05,1.03,1.195,0),(.030,.05,1.03,-1.195,0)): box('fr', (a[0],.14,a[2]), (a[3],-1.02,H+.62+a[4]), br, s_, .006)
        if name: decal(paint_png('sg_'+name[0], (1500,560), lambda d, Fn, im: [d.text((750, 290 if len(L) == 1 else 155+260*i), x, font=Fn(min(400, 1380/max(1, d.textlength(x, font=Fn(100, A8)))*100) if len(L) == 1 else 270, A8), fill=CREAM, anchor='mm') for L in [name[1].split('|')] for i, x in enumerate(L)]), 2.1, .784, (0,-1.084,H+.62), (PI/2,0,0), s_, .4, emit=.25)
        else:
            q = empty('sl', (0,-1.090,H+.74), s_); l, L, rb = godva((0,0,0), q, .62, sub=False, m=simple('#ffb02a', .3, coat=.6, name='sgm', emit='#ff9010', es=.10)); G['letters'] = L; decal(paint_png('sg_sub', (1200,260), lambda d, Fn, im: d.text((600,140), 'अमृततुल्य', font=Fn(215, A8), fill=CREAM, anchor='mm')), 1.05, .2275, (0,-1.086,H+.285), (PI/2,0,0), s_, .4, emit=.35)
    if food:
        f = g('food'); boiler((.95,-.52,1.036), f, 1.75); pan((.30,-.50,1.105), f, .13, .12, -.5, .7, chai_m())[0]; stove((.30,-.50,1.036), f, .42, t=(T_[0], T_[1])); [bunmaska((-.98+.20*i,-.70+.17*j,1.055+.0), f, .3*i, 1.45, i+j, pat=False) for i in range(3) for j in range(2)]; box('tr', (.66,.40,.018), (-.78,-.61,1.045), steel(.2), f, .006)
        for j in range(3): [cup((-.18+.0*i+.13*i,-.70+.13*j,1.036), f, .4, 1.45, .9 if j == 0 else None, 'ms' if j == 0 else None, foam=False, lite=True) for i in range(2)]
        for z, x0 in ((1.50,-.95),(1.86,-.95)):
            box('sh', (1.05,.24,.035), (x0,.80,z), wd, f, .006)
            for i in range(5):
                x = x0-.42+.21*i
                if z < 1.6: pouch(('cardamom','basundi','rose','cardamom','basundi')[i], (x,.78,z+.018), f, 0, 1.12)
                elif i % 2: revolve('jar', [(.0001,0),(.060,0),(.066,.02),(.066,.13),(.050,.15),(.050,.17),(.0001,.17)], copper(), f, 32, (x,.78,z+.018), axis='Z')
                else: [cup((x,.78,z+.018+.045*j), f, j*.7, 1.5, None, None, lite=True) for j in range(3)]
        box('pf', (.80,.03,1.02), (.62,.918,1.80), wd, f, .008); decal(paint_png('poster', (900,1150), _poster), .74, .9456, (.62,.900,1.80), (PI/2,0,0), f, .5, emit=.12)
    G['lamps'] = [lampshade((x,-.40,2.0), p, H-2.0, lamps) for x in (-1.0,1.15)] if not plain else []
    if shutter: s_ = empty('shut', (0,-.80,H-.02), e); G['shutter'] = s_; hh = H-1.06; m = simple('#8f9aa0', .38, .8, name='shtr'); [box('sl', (W-.10,.030,hh/16*.94), (0,0,-hh*(i+.5)/16), m, s_, .008) for i in range(16)]; box('sb', (W-.10,.05,.07), (0,0,-hh), iron(), s_, .008)
    return G
T_ = [0.0, 3.0]
def mini(k=.10, loc=(0,0,0), rot=0, **kw): e = empty('mini', loc, None, (0,0,rot)); e.scale = (k,)*3; kw.setdefault('lamps', .05); return e, shop(e, **kw)
# ------------------------------------------------------------------ sets
def world(c, s):
    w = D().worlds.new('w'); C.scene.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes.get('Background') or t.nodes.new('ShaderNodeBackground'); q = t.nodes.get('World Output') or t.nodes.new('ShaderNodeOutputWorld'); t.links.new(bg.outputs[0], q.inputs[0]); bg.inputs[0].default_value = srgb(c); bg.inputs[1].default_value = s
def soft(loc, e, col, size, tgt=(0,0,.05), k=1.0): return area(loc, e*k, col, size, tgt)
def sunl(e, col='#ffe0b4', d=(-.8,-.7,1.0), ang=2.5): l = D().lights.new('sun', 'SUN'); l.energy = e; l.angle = math.radians(ang); l.color = srgb(col)[:3]; o = link(D().objects.new('sun', l)); o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); return o
def garland(x0, x1, y, z, sag=.12, n=34, R=.030, parent=None):
    r = np.random.default_rng(int(abs(x0*10)+abs(z*7))); cs = ('#f59a12','#ffc02e')
    for i in range(n): u = i/(n-1); o = revolve('mg', [(max(.0002, R*math.sin(q)), R*.8*math.cos(q)) for q in np.linspace(0, PI, 7)], simple(cs[i % 2], .8, name='mg'+cs[i % 2]), parent, 9, (x0+(x1-x0)*u, y, z-sag*4*u*(1-u)), tuple(r.uniform(0, 3, 3)), axis='Z', angle=10)
def bar(mood='day', top=None, back=True, k=1.0):
    """hero set: marble counter of the amruttulya, teal tiles and copper on shelves far behind"""
    M = dict(day=('#cfe0e0', .42, 2.7, '#ffe6c4'), warm=('#a58a70', .55, 3.4, '#ffd2a0'), night=('#0d1a20', .30, 0, '#ffb060'))[mood]; world(M[0], M[1]*k); M[2] and sunl(M[2]*k, M[3], (-.9,.25,.75)); lo = .25 if mood == 'night' else 1
    soft((-.75,-.85,.80), 11*lo, '#fff2e0', .9, k=k); soft((.95,.55,.70), 17*lo, '#ffd2a0', .5, (0,0,.06), k); soft((.9,-.9,.5), 5*lo, '#cfeef2', .9, k=k)
    box('tb', (6,1.6,.06), (0,-.15,-.03), top or teak('#e2b27c', 1.0), None, .008, seg=3); box('te', (6,.02,.4), (0,-.945,-.27), ztiles(), None, 0)
    if back:
        box('wl', (7,.05,3.4), (0,2.35,.8), ztiles(.11, .22), None, 0); [box('sh', (6,.30,.045), (0,2.15,z), teak('#7a4422', 1.0), None, .006) for z in (.42,1.02)]
        for i in range(13):
            x = -2.1+.35*i; z = (.445,1.045)[i % 2]
            if i % 3 == 0: boiler((x,2.12,z), None, 1.15)
            elif i % 3 == 1: [revolve('jr', [(.0001,0),(.080,0),(.086,.02),(.086,.17),(.064,.20),(.064,.22),(.0001,.22)], simple(('#d9791c','#f0ddb0','#a3281c')[(i//3+q) % 3], .22, coat=.9, name='jr%d' % ((i//3+q) % 3)), None, 28, (x+.0,2.12-.0,z+.23*q), axis='Z') for q in range(2)]
            else: [cup((x+.09*q,2.10,z+.055*j), None, .5, 1.7, None, None, lite=True) for q in (-.6,.8) for j in range(3)]
        for i in range(7): x = -1.35+.45*i; kit._orb((x,1.55,.95+.07*(i % 2)), .034, '#ffc878', 9 if mood != 'day' else 5); cyl('wr', (x,1.55,.98+.07*(i % 2)), (x,1.55,2.4), .003, iron(), None, 6)
        garland(-1.5, 1.5, 1.70, .86, .10, 46)
def cyc(c='#e0862a', c2=None, k=1.0, gloss=.32, key='#fff1dd', rim='#ffd9a8', hl=None):
    """seamless coloured sweep, product-photo light"""
    world(c, .42*k); R, y0 = .7, 1.1; P = [(-2.2, 0), (y0, 0)]+[(y0+R*math.sin(q), R-R*math.cos(q)) for q in np.linspace(.15, PI/2, 12)]+[(y0+R, 4.0)]
    def f(): n = N('cyc'+c); g = n.add('NewGeometry'); s = n.add('SeparateXYZ'); n.l.new(g.outputs['Position'], s.inputs[0]); z = s.outputs[2]; dx = n.math('ABSOLUTE', s.outputs[0]); dz = n.math('ABSOLUTE', n.math('SUBTRACT', z, .52)); d = n.math('POWER', n.math('ADD', n.math('POWER', dx, 2.0), n.math('POWER', dz, 2.0)), .5); wall = n.ramp(z, .03, .20); halo = n.math('MULTIPLY', n.math('SUBTRACT', 1.0, n.ramp(d, .05, 1.0)), wall); c3 = n.mix(n.ramp(z, .05, 1.0), srgb(c), srgb(c2 or c)); n.p(Base_Color=n.mix(n.math('MULTIPLY', halo, .55), c3, srgb(hl or c)), Roughness=n.mix(wall, (gloss,)*3+(1,), (1,1,1,1)), Specular_IOR_Level=n.mix(wall, (.5,.5,.5,1), (0,0,0,1))); return n.m
    mesh('cy', [(x, y, z) for y, z in P for x in (-5, 5)], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(P)-1)], mat(('cyc', c, c2, gloss, hl), f), None, True, angle=60)
    soft((-.85,-.95,1.05), 20, key, .9, k=k); soft((.95,.60,.85), 21, rim, .5, (0,0,.06), k); soft((.75,-1.0,.45), 6, '#ffffff', 1.0, k=k); soft((0,.5,1.5), 14, key, 1.0, (0,1.3,.5), k)
def desk(k=1.0): bar('warm', None, True, k)
def outdoor(mood='day'):
    """full-size lane with office blocks"""
    world('#bcd8e2', .7); studio_ = dict(day=(('#ffeccb','#a9d6e0','#3f8fb0'), .75, 3.6, '#ffe8c4', (-.9,-1.2,1.3)), dusk=(('#ffa050','#d0604a','#2a3560'), .75, 1.4, '#ff9a50', (-1.4,-1.0,.5)), dawn=(('#ffd9a0','#f7b48a','#6a9ac0'), .75, 2.6, '#ffcf98', (-1.2,-1.0,.7)))[mood]; skyg(*studio_[0], studio_[1]); sunl(*studio_[2:5]); mesh('fl', [(-18,-18,0),(18,-18,0),(18,18,0),(-18,18,0)], [(0,1,2,3)], textured('paving-color.jpg', 'paving-normal.jpg', .42, .5, '#b8aa98', .7, 'FLAT', .8), smooth=False)
    for i, (x, h, c) in enumerate(((-6.6,.62,'#2f7f8a'),(-4.0,.86,'#c06a34'),(-1.5,.72,'#e0c9a0'),(1.3,.98,'#2f7f8a'),(3.9,.70,'#d9952f'),(6.5,.90,'#8a5240'))): tower((x,6.9+.5*(i % 2),0), None, .27, .16, h, c, i+2, None, 8.4)
    ks = 1 if mood != 'dusk' else .7; soft((2.0,-4.6,3.4), 150*ks, '#fff0dc', 2.4, (0,0,1.3)); soft((-3.4,-3.8,2.6), 110*ks, '#ffe0c0', 2.2, (0,0,1.2)); soft((.2,-.9,2.45), 45, '#ffd9a0', 1.4, (0,.6,1.0))
def tree(loc, s=1.0, parent=None):
    e = empty('tr', loc, parent); e.scale = (s,)*3; cyl('t', (0,0,0), (0,0,1.5), .09, teak('#5a3a20', 2), e, 12); r = np.random.default_rng(int(abs(loc[0])*10)+1)
    for i in range(9): revolve('c', [(max(.001, .55*math.sin(q)), .5*math.cos(q)) for q in np.linspace(0, PI, 9)], simple(('#3f8a3a','#57a044','#2f7434')[i % 3], .8, name='tl%d' % (i % 3)), e, 14, (r.uniform(-.55,.55), r.uniform(-.45,.45), 1.9+r.uniform(-.3,.55)), axis='Z', angle=180)
    return e

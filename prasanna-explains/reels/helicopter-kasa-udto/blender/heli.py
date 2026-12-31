"""the helicopter: nose +x, left +y, skids on z = 0, mast at x = y = 0. Shapes and counts from photos of a light single-engine machine (three blades, two-blade tail rotor, skids); the rotor head is simplified and its angles are exaggerated.
The swashplate really drives the blades: blade angle = height of the plate under its link / length of the pitch horn."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../../../kit')
from real import *
from scipy.interpolate import PchipInterpolator as PCH
HUB = 3.42; RAD = 5.35; HORN = .40; ZP = -.58      # hub height, blade radius, pitch horn, swashplate below the hub
sm_ = lambda x: (lambda u: u*u*(3-2*u))(max(0., min(1., x)))
def ramp(*ks):
    """smooth function of time through (t, v) points"""
    def f(t):
        if t <= ks[0][0]: return ks[0][1]
        for (a, u), (b, v) in zip(ks, ks[1:]):
            if t <= b: return u+(v-u)*sm_((t-a)/(b-a))
        return ks[-1][1]
    return f
# ------------------------------------------------------------------ materials
def metal(c='#b9bec4', r=.28, k=1.0):
    def f():
        n = N('metal'); o = n.coord('Object'); a = n.noise(9, 5, .65, o); b = n.noise(90, 2, .5, n.coord('Object', (1,1,.08))); n.p(Base_Color=n.mix(n.math('MULTIPLY', n.ramp(a, .4, .75), .35), srgb(c), srgb('#4b4a47')), Roughness=n.math('ADD', r, n.math('MULTIPLY', a, .18)), Metallic=k); n.bump(b, .10, .002); return n.m
    return pmat(('metal', c, r, k), f)
def coat(c, r=.26, k=.5):
    def f():
        n = N('coat'); o = n.coord('Object'); a = n.noise(3, 6, .65, o); g = n.noise(140, 2, .5, o); d = n.ramp(n.noise(11, 6, .7, o), .56, .78); n.p(Base_Color=n.mix(n.math('MULTIPLY', d, .22), srgb(c), srgb('#5a4a3c')), Roughness=n.math('ADD', r, n.math('MULTIPLY', a, .16)), Coat_Weight=k, Coat_Roughness=.10); n.bump(g, .05, .001); return n.m
    return pmat(('coat', c, r, k), f)
BLD = lambda: coat('#3b3f45', .42, .15)
# ------------------------------------------------------------------ fuselage loft with a computed paint map
#        x     half w  bottom  top
FU = [(3.42, .02, 1.12, 1.16), (3.36, .20, .98, 1.30), (3.20, .40, .87, 1.46), (2.90, .60, .77, 1.68), (2.45, .77, .69, 2.00), (1.95, .87, .64, 2.27), (1.40, .92, .61, 2.43), (.80, .94, .60, 2.50), (0, .94, .61, 2.52), (-.80, .92, .66, 2.52), (-1.45, .84, .77, 2.50), (-2.05, .68, .98, 2.46), (-2.60, .47, 1.28, 2.42), (-3.10, .31, 1.58, 2.39), (-3.7, .235, 1.80, 2.36), (-5.2, .19, 1.90, 2.31), (-6.75, .14, 1.98, 2.25), (-6.95, .08, 2.03, 2.20)]
NAVY, CREAM = '#17305a', '#f1eee6'
def fus(parent):
    x = np.array([p[0] for p in FU])[::-1]; W, B, T = [PCH(x, np.array([p[i] for p in FU])[::-1]) for i in (1, 2, 3)]
    U = lambda u: np.interp(u, [0, .62, 1], [3.42, -2.6, -6.95]); G = 1536; q = np.concatenate([np.linspace(0, .05, 10)[:-1], np.linspace(.05, .62, 60)[:-1], np.linspace(.62, 1, 22)]); S = 72
    def pos(u, v):   # v 0..1 = bottom, left (+y), top, right
        xx = U(u); a = 2*PI*v; e = np.clip(np.interp(xx, [-3.4, -1.6, 2.4, 3.3], [1.0, .72, .74, .95]), .6, 1); s, c = np.sin(a), -np.cos(a); zc, zh = (T(xx)+B(xx))/2, (T(xx)-B(xx))/2; return xx, W(xx)*np.sign(s)*np.abs(s)**e, zc+zh*np.sign(c)*np.abs(c)**e
    def tex(d, Fn, im):
        from PIL import Image, ImageDraw
        w, h = im.size; u, v = np.meshgrid((np.arange(w)+.5)/w, 1-(np.arange(h)+.5)/h); x_, y_, z_ = pos(u, v); ay = np.abs(y_); c3 = lambda c: np.array([int(c[i:i+2], 16) for i in (1, 3, 5)], float); I = np.ones((h, w, 3))*c3(CREAM); px = 7/w
        lowband = 1.06+.10*np.clip((1.4-x_)/4, -1, 1)**2+np.clip(-x_-1.2, 0, 9)*.30; m = z_ < lowband; I[m] = c3(NAVY); I[(z_ >= lowband)&(z_ < lowband+.075)] = c3(AMBER); I[x_ < -6.2] = c3(AMBER); I[(x_ < -5.7)&(x_ > -5.85)] = c3(NAVY)
        sill = 1.36+.03*x_; roof = np.minimum(2.26, T(np.clip(x_, -6.9, 3.4))-.17); gl = (z_ > sill)&(z_ < roof)
        ws = (x_ > 1.62)&(z_ > sill+.10*np.clip(x_-2.6, 0, 1))&(z_ < T(np.clip(x_, -6.9, 3.4))+.1)&(ay > .035)&(x_ < 3.22)&(x_-1.62 > .42*(ay/.9)**2-.1); pil = np.abs((x_-1.55)-(2.25-z_)*.62) < .055       # sloping A pillar
        d1 = gl&(x_ > .55)&(x_-1.55 < (2.25-z_)*.62); d2 = gl&(x_ < .42)&(x_ > -.86+.35*np.clip((z_-1.9)/.4, 0, 1)); roofw = (z_ > 2.36)&(ay < .62)&(ay > .10)&(x_ > .95)&(x_ < 1.5)
        chin = (x_ > 2.35)&(x_ < 3.05)&(z_ < 1.10)&(z_ > .80)&(ay > .16)&(ay < .62); g = (ws|d1|d2|roofw|chin)&~pil; import cv2
        g8 = g.astype(np.uint8); ed = cv2.dilate(g8, np.ones((9, 9), np.uint8)) > g8; I[ed] = c3('#20242b'); I[g] = c3('#0d141c')
        for xa in (.485, -.93, 1.60): I[(np.abs(x_-xa-(0 if xa < 1.5 else 0)) < .008)&(z_ > .82)&(z_ < 2.34)&~g] = c3('#5a6068')
        I[(np.abs(z_-.83) < .007)&(x_ < 1.6)&(x_ > -.93)] = c3('#39445a')
        for xa in (.62, -.80): I[(np.abs(x_-xa) < .085)&(np.abs(z_-1.24) < .022)&(ay > .5)] = c3('#c9ccd0')
        im.paste(Image.fromarray(I.astype(np.uint8)).convert('RGBA'))
        for s in (0, 1):    # name on the boom, both sides
            t_ = Image.new('RGBA', (1500, 190), (0,0,0,0)); ImageDraw.Draw(t_).text((750, 100), 'PRASANNA EXPLAINS', font=Fn(150), fill=NAVY, anchor='mm'); uu = lambda X: np.interp(X, [-6.95, -2.6, 3.42], [1, .62, 0]); a, b = int(uu(-3.02)*w), int(uu(-4.75)*w); H_ = int(h*.105); t_ = t_.resize((b-a, H_)); t_ = t_.transpose(Image.ROTATE_180) if s else t_; cy = int(h*(1-(.755 if s else .245))); im.alpha_composite(t_, (a, cy-H_//2))
    png = paint('heli8', (4096, 2048), tex); V, Fc, UV = [], [], []
    for u in q:
        for j in range(S): V.append(tuple(float(t) for t in pos(u, j/S)))
    for i in range(len(q)-1):
        for j in range(S): Fc.append((i*S+j, (i+1)*S+j, (i+1)*S+(j+1) % S, i*S+(j+1) % S)); UV += [(q[i], j/S), (q[i+1], j/S), (q[i+1], (j+1)/S), (q[i], (j+1)/S)]
    n0 = len(q)-1; Fc += [tuple(range(S)), tuple(n0*S+j for j in range(S-1, -1, -1))]; UV += [(q[0], j/S) for j in range(S)]+[(1, j/S) for j in range(S-1, -1, -1)]
    def fm():
        n = N('heli'); t = n.tex(png, n.coord('UV')); o = n.coord('Object'); g = n.noise(1.6, 6, .65, o); lum = n.add('RGBToBW'); n.l.new(t.outputs[0], lum.inputs[0]); gl = n.math('LESS_THAN', lum.outputs[0], .009); d = n.math('MULTIPLY', n.ramp(n.noise(7, 6, .7, o), .55, .8), .16)
        c = n.mix(n.math('MULTIPLY', d, n.math('SUBTRACT', 1.0, gl)), t.outputs[0], srgb('#6f5b48')); n.p(Base_Color=c, Roughness=n.mix(gl, n.math('ADD', .20, n.math("MULTIPLY", g, .16)), (.035,.035,.035,1)), Coat_Weight=.55, Coat_Roughness=.05, Specular_IOR_Level=.55); n.bump(g, .03, .01); return n.m
    me = D().meshes.new('fus'); me.from_pydata(V, [], Fc); me.uv_layers.new().data.foreach_set('uv', np.array(UV, np.float32).ravel()); me.materials.append(pmat(('heli8',), fm)); me.polygons.foreach_set('use_smooth', [True]*len(Fc)); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = link(D().objects.new('fus', me), parent); o['uvok'] = 1; return o
def loftx(name, secs, m, parent, e=.62, n=40, loc=(0,0,0)):
    """rounded box loft along x: (x, half width, bottom, top)"""
    V, Fc = [], []
    for x, w, b, t in secs:
        for j in range(n): a = 2*PI*j/n; s, c = math.sin(a), -math.cos(a); V.append((x, w*math.copysign(abs(s)**e, s), (t+b)/2+(t-b)/2*math.copysign(abs(c)**e, c)))
    for i in range(len(secs)-1): Fc += [(i*n+j, (i+1)*n+j, (i+1)*n+(j+1) % n, i*n+(j+1) % n) for j in range(n)]
    k = len(secs)-1; Fc += [tuple(range(n)), tuple(k*n+j for j in range(n-1, -1, -1))]; return mesh(name, V, Fc, m, parent, True, loc=loc, angle=50)
def body(parent, tailrotor=True, engine_smoke=False):
    """returns (body empty, tail rotor spin empty, tail rotor holder)"""
    e = empty('hb', (0,0,0), parent); fus(e); CR, NV, DK, CH, AM = coat(CREAM), coat(NAVY), simple('#15181c', .5, name='hdk', bump=.1), metal('#c8ccd1', .2), coat(AMBER)
    # engine cowling behind the mast, intake, exhaust
    loftx('cw', [(.62,.10,2.44,2.52),(.42,.34,2.42,2.66),(.05,.47,2.40,2.70),(-.6,.50,2.38,2.80),(-1.6,.47,2.36,2.84),(-2.3,.36,2.34,2.72),(-2.75,.20,2.34,2.56)], CR, e)
    for s in (1, -1):
        for i in range(7): box('lv', (.05,.02,.24), (-.62-i*.085,s*.497,2.62), DK, e, .006, (0,.45,0))
        box('lf', (.66,.012,.31), (-.88,s*.485,2.62), DK, e, .004); box('st', (.5,.02,.03), (-1.7,s*.462,2.74), AM, e, .005)
    ex = empty('exh', (-2.62,0,2.66), e, (0,-PI/2-.20,0)); revolve('ex', [(.13,-.35),(.145,0),(.15,.42),(.135,.42),(.12,.05),(.001,.02)], metal('#6d5a4c', .38), ex, 32, axis='Z')
    # fairing ring under the mast
    revolve('mf', [(.40,2.56),(.36,2.67),(.27,2.70),(.17,2.705),(.001,2.705)], coat('#8d949c', .34), e, 48, axis='Z')
    # tail: fin, stabiliser, bumper
    W4 = lambda nm, L, m: (lambda o: (o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))), o.data.flip_normals(), o.data.update()))(wingm(nm, L, m, e))      # sections run aft from the leading edge; mirrored because the nose is +x
    W4('fin', [((6.30,0,2.16),1.10,.10,1),((7.0,0,3.20),.52,.09,1)], NV); W4('fn2', [((6.84,0,2.96),.64,.105,1),((7.0,0,3.215),.515,.10,1)], AM); W4('fl', [((6.38,0,2.08),.88,.10,1),((6.88,0,1.28),.42,.09,1)], NV); W4('hs', [((5.0,-1.22,2.12),.46,.11,0),((5.0,1.22,2.12),.46,.11,0)], CR)
    [box('ep', (.56,.03,.26), (-5.24,s*1.23,2.14), AM, e, .012) for s in (1, -1)]; tube('bmp', [(-6.75,0,1.92),(-7.05,0,1.42),(-7.32,0,1.18),(-7.5,0,1.24)], .022, CH, e)
    # skids
    SK = coat('#2b2f35', .4, .2)
    for s in (1, -1):
        tube('sk', [(2.75,s*1.08,.42),(2.45,s*1.08,.13),(2.0,s*1.08,.055),(.5,s*1.08,.05),(-1.55,s*1.08,.05),(-1.75,s*1.08,.07)], .05, SK, e, 4); box('stp', (.55,.16,.03), (.9,s*1.02,.34), SK, e, .01); cyl('sp1', (.9,s*1.05,.06), (.9,s*1.0,.34), .018, SK, e, 10)
    for x in (1.35, -.95): tube('cr', [(x,-1.08,.06),(x,-1.0,.30),(x,-.62,.62),(x,0,.66),(x,.62,.62),(x,1.0,.30),(x,1.08,.06)], .042, SK, e, 4)
    # lights, antennas, mirror, wipers
    revolve('bcn', [(.001,.0),(.055,.0),(.05,.05),(.001,.085)], glow('#ff2a1a', 5), e, 16, (-6.75,0,3.22), axis='Z'); revolve('ll', [(.085,-.03),(.09,.02),(.001,.03)], glow('#fff4dc', 5), e, 20, (2.62,0,.70), (PI,0,0), axis='Z'); cyl('ant', (-1.9,0,2.80), (-2.12,0,3.12), .008, DK, e, 6); cyl('pit', (3.28,.18,1.0), (3.66,.18,1.0), .012, CH, e, 8)
    for s, c in ((1, '#ff3030'), (-1, '#30ff70')): revolve('nl', [(.001,-.03),(.03,0),(.001,.03)], glow(c, 8), e, 10, (-5.15,s*1.26,2.27), axis='Z')
    # tail rotor (left side) with gearbox
    revolve('tg', [(.001,-.16),(.10,-.15),(.12,0),(.10,.12),(.055,.14),(.05,.30),(.001,.30)], metal('#8d949b', .35), e, 28, (-6.55,.06,2.14)); H = empty('trh', (-6.55,.40,2.14), e); R = None
    if tailrotor: R = tailr(H)
    return e, R, H
def tailr(H, r=.93, disc=False):
    """two-blade tail rotor turning about y; origin on its hub"""
    R = empty('trs', (0,0,0), H); c = metal('#a9afb6', .3); revolve('th', [(.001,-.08),(.075,-.07),(.085,.02),(.06,.07),(.001,.08)], c, R, 24); BW, RD = coat('#eceae4', .32), coat('#c2261c', .32)
    for s in (0, PI):
        b = empty('tb', (0,0,0), R, (0,s,0)); cyl('tr', (0,0,.05), (0,0,.24), .032, c, b, 14)
        for i, (a, z) in enumerate(zip((.20, .42, .60, .76), (.42, .60, .76, r))): blade_seg(b, a, z, .19, BW if i % 2 == 0 else RD, up=True, twist=12)
    return R
def blade_seg(parent, r0, r1, c, m, up=False, twist=0, tw=lambda r: 0.0, th=.12, n=12, steps=2, sweep=0.0):
    """piece of a blade along +x (or +z): leading edge towards +y (or +x)"""
    u = (1-np.cos(np.linspace(0, PI, n)))/2; t = 5*(.2969*np.sqrt(u)-.126*u-.3516*u**2+.2843*u**3-.1036*u**4); pr = [(-a, b) for a, b in zip(u, t)]+[(-a, -b*.8) for a, b in zip(u[-2:0:-1], t[-2:0:-1])]; k = len(pr); V, Fc = [], []
    for r in np.linspace(r0, r1, steps):
        w = math.radians(twist+tw(r)); ca, sa = math.cos(w), math.sin(w)
        for a, b in pr: y, z = (a+.26)*c, b*c*th; y, z = y*ca-z*sa, y*sa+z*ca; V.append((r, y-sweep*max(0, r-4.9)**2, z) if not up else (y, z, r))
    for i in range(steps-1): Fc += [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for j in range(k)]
    Fc += [tuple(range(k)), tuple(range((steps-1)*k, steps*k))]; return mesh('bs', V, Fc, m, parent, True, angle=50)
# ------------------------------------------------------------------ blurred discs
def discm(kind='main', op=.5):
    from PIL import Image
    p = f'{TX}/disc4_{kind}.png'
    if not os.path.exists(p):
        S = 1024; y, x = np.mgrid[0:S, 0:S]/(S/2)-1+1/S; r = np.hypot(x, y); a = (np.arctan2(-y, x) % (2*PI)); nb = 3 if kind == 'main' else 2; w = ((a/(2*PI)*nb) % 1); tail = .30+.70*np.exp(-np.minimum(w, 1-w)**2/.012)*.75; rng = np.random.default_rng(1).normal(0, 1, 512); st = np.interp(r*511, np.arange(512), np.convolve(rng, np.ones(5)/5, 'same')); al = np.clip(tail*(.80+.12*st), 0, 1)*ss(r, .06 if kind == 'main' else .1, .14)*(1-ss(r, .985, .998)); c = np.ones((S, S, 3))*np.array([46, 50, 56]); tip = (r > .945); c[tip] = (255, 190, 40)
        if kind != 'main': c[:] = (206, 200, 194); c[(r > .62)&(r < .80)] = (196, 60, 50)
        Image.fromarray(np.dstack([c, al*255]).clip(0, 255).astype(np.uint8)).save(p+f'.{os.getpid()}.png'); os.replace(p+f'.{os.getpid()}.png', p)
    def f():
        n = N('disc'); t = n.tex(p, n.coord('UV')); v = n.add('Value'); v.name = 'op'; v.outputs[0].default_value = op; n.p(Base_Color=t.outputs[0], Roughness=.5, Specular_IOR_Level=.2, Alpha=n.math('MULTIPLY', t.outputs[1], v.outputs[0])); return n.m
    return f()
def disc(parent, r, kind='main', op=.5, z=0.0, rot=(0,0,0)):
    n = 64; m = discm(kind, op); V = [(0, 0, 0)]+[(r*math.cos(2*PI*i/n), r*math.sin(2*PI*i/n), z*1.0) for i in range(n)]; Fc = [(0, 1+i, 1+(i+1) % n) for i in range(n)]; UV = []
    for f in Fc: UV += [(.5+V[i][0]/r/2, .5+V[i][1]/r/2) for i in f]
    me = D().meshes.new('disc'); me.from_pydata(V, [], Fc); me.uv_layers.new().data.foreach_set('uv', np.array(UV, np.float32).ravel()); me.materials.append(m); o = link(D().objects.new('disc', me), parent); o.rotation_euler = rot; o['uvok'] = 1; o.visible_diffuse = False; o['opn'] = 1; return o
def disc_op(o, ks):
    v = o.data.materials[0].node_tree.nodes['op'].outputs[0]
    for t, k in ks: v.default_value = k; v.keyframe_insert('default_value', frame=F(t))
# ------------------------------------------------------------------ rotor head
def rotor(parent, t0, t1, rps=.4, coll=0.0, tilt=0.0, flap=None, dirn=0.0, blades=True, z=HUB, plates=True, psi0=0.0, step=1/15, R=RAD, blur=0.0, cone=2.0, hl=None, drop=None, seen=None):
    """coll, tilt, flap: numbers or functions of time (degrees); tilt leans the swashplate towards azimuth dirn; rps number or function. blur > 0 draws the blurred disc instead of blades"""
    fn = lambda v: v if callable(v) else (lambda t: v); coll, tilt = fn(coll), fn(tilt); flap = fn(flap) if flap is not None else (lambda t: tilt(t)*.55); rp = fn(rps); A = {}
    top = empty('rot', (0,0,z), parent); ST, AL, YE, BU, BK = metal('#a7adb4', .26), metal('#d3d6da', .22), coat(AMBER, .3), coat('#2f7fc4', .3), metal('#3c4147', .34)
    sp = empty('rsp', (0,0,0), top)       # turns with the mast
    revolve('mast', [(.001,.20),(.055,.20),(.085,.17),(.085,-1.02),(.001,-1.02)], ST, sp, 40, axis='Z'); revolve('hubc', [(.001,.26),(.07,.25),(.13,.17),(.16,.08),(.24,.055),(.25,0),(.24,-.055),(.13,-.08),(.10,-.12),(.001,-.12)], BK, sp, 48, axis='Z')
    for i in range(6): a = i*PI/3; revolve('blt', [(.001,.028),(.02,.026),(.022,0),(.001,0)], AL, sp, 6, (.19*math.cos(a),.19*math.sin(a),.055), axis='Z', angle=20)
    arms, pits, linkE = [], [], []
    for i in range(3):
        a = empty('ra', (0,0,0), sp, (0,0,i*2*PI/3)); box('ay', (.34,.20,.045), (.32,0,.045), BK, a, .012); box('ay', (.34,.20,.045), (.32,0,-.045), BK, a, .012); cyl('ap', (.44,0,-.085), (.44,0,.085), .032, AL, a, 20)
        fl = empty('rf', (.44,0,0), a); p = empty('rp', (0,0,0), fl); arms.append(fl); pits.append(p); cyl('gr', (.03,0,0), (.34,0,0), .062, ST, p, 24, .008); box('gb', (.30,.155,.085), (.43,0,0), ST, p, .02); [cyl('gbt', (.36+.13*k,.0,-.062), (.36+.13*k,.0,.062), .024, AL, p, 14) for k in (0, 1)]
        # pitch horn: from the grip forward to the link point (0, +HORN) in the blade frame
        tube('ph', [(.16,.05,0),(.10,.20,0),(-.18,HORN-.05,0),(-.44,HORN,0)], .022, YE, p, 4); revolve('pe', [(.001,-.045),(.04,-.035),(.048,0),(.04,.035),(.001,.045)], AL, p, 20, (-.44,HORN,0), axis='Z')
        if blades and not blur:
            tw = lambda r: 6-8*(r/RAD); m = BLD(); L0 = .52; col = (AMBER if hl is None else hl[i]); blade_seg(p, L0, R*.60-.44, .36, m, tw=tw, steps=6); blade_seg(p, R*.60-.44, R*.93-.44, .36, m, tw=tw, steps=5); blade_seg(p, R*.93-.44, R-.44, .36, coat(col, .3), tw=tw, steps=2); box('rt', (.20,.30,.05), (.60,-.075,.012), ST, p, .012, (math.radians(5),0,0))
        lk = empty('lk', (0,0,0), sp); linkE.append(lk)
    if plates:
        T = empty('swt', (0,0,ZP), top)    # tilts and slides, does not turn
        revolve('swl', [(.13,-.115),(.385,-.115),(.41,-.095),(.41,-.030),(.385,-.008),(.13,-.008)], BU, T, 64, axis='Z'); revolve('ball', [(.09,-.11),(.135,-.075),(.145,0),(.135,.075),(.09,.11)], AL, T, 40, axis='Z'); revolve('bear', [(.36,-.010),(.405,-.010),(.405,.012),(.36,.012)], AL, T, 64, axis='Z')
        U = empty('swu', (0,0,0), T); revolve('swp', [(.15,.012),(.37,.012),(.395,.028),(.395,.062),(.37,.080),(.15,.080)], YE, U, 64, axis='Z')
        for i in range(3): a = math.radians(i*120+90); box('lug', (.13,.10,.06), (HORN*.99*math.cos(a),HORN*.99*math.sin(a),.05), YE, U, .015, (0,0,a)); revolve('ln', [(.001,-.05),(.035,-.04),(.043,0),(.035,.04),(.001,.05)], AL, U, 18, (HORN*1.02*math.cos(a),HORN*1.02*math.sin(a),.085), axis='Z')
        for i in range(12): a = i*PI/6+.2; revolve('sb', [(.001,.012),(.016,.010),(.018,0),(.001,0)], AL, U, 6, (.27*math.cos(a),.27*math.sin(a),.080), axis='Z', angle=20)
        for i in range(3):
            a = math.radians(i*120+30); box('lg2', (.11,.09,.05), (.44*math.cos(a),.44*math.sin(a),-.065), BU, T, .012, (0,0,a)); act = empty('act', (0,0,0), top); act['i'] = i; cyl('ab', (0,0,-.60), (0,0,-.30), .045, coat('#8c939b', .3), act, 20, .008); ro = empty('acr', (0,0,0), top); cyl('ar', (0,0,-.42), (0,0,0), .022, AL, ro, 16); revolve('arb', [(.001,-.04),(.036,0),(.001,.04)], AL, ro, 16, axis='Z'); A.setdefault('act', []).append((act, ro, a))
        for lk in linkE: cyl('lkr', (0,0,.06), (0,0,.92), .017, AL, lk, 14); cyl('lk1', (0,0,.02), (0,0,.20), .027, BK, lk, 14); cyl('lk2', (0,0,.80), (0,0,.98), .027, BK, lk, 14)
        A.update(T=T, U=U)
    tt = np.arange(t0, t1+step, step); ps = [psi0]
    for t in tt[:-1]: ps.append(ps[-1]+rp(t+step/2)*step*2*PI)
    K = lambda o, p, t: o.keyframe_insert(p, frame=F(t)); d0 = math.radians(dirn)
    of = lambda t, a: 3.4*(1-max(0, min(1, (t-a)/.5)))**2.4
    for t, y in zip(tt, ps):
        if drop: sp.location = (0,0,of(t, drop[2])); K(sp, 'location', t)
        sp.rotation_euler[2] = y; K(sp, 'rotation_euler', t); c, k, fl_ = coll(t), math.radians(tilt(t)), math.radians(flap(t)); zc = HORN*math.sin(math.radians(c)); gx, gy = -math.tan(k)*math.cos(d0), -math.tan(k)*math.sin(d0)    # plane z = zc+gx x+gy y
        for i in range(3):
            az = y+i*2*PI/3; la = az+PI/2; h = zc+gx*HORN*math.cos(la)+gy*HORN*math.sin(la); th = math.asin(max(-.9, min(.9, h/HORN))); be = math.radians(cone)-fl_*math.cos(az-d0)
            arms[i].rotation_euler = (0,-be,0); pits[i].rotation_euler = (th,0,0); K(arms[i], 'rotation_euler', t); K(pits[i], 'rotation_euler', t)
            if plates:
                l = i*2*PI/3; p0 = Vector((HORN*1.02*math.cos(l+PI/2), HORN*1.02*math.sin(l+PI/2), ZP+.085+h)); q = Vector((0, HORN*math.cos(th), HORN*math.sin(th))); p1 = Matrix.Rotation(l, 3, 'Z')@(q+Vector((0,0,0))); lk = linkE[i]; dv = p1-p0; lk.location = p0; lk.scale = (1,1,dv.length); lk.rotation_euler = dv.to_track_quat('Z', 'Y').to_euler('XYZ', lk.rotation_euler); [K(lk, x, t) for x in ('location', 'scale', 'rotation_euler')]
        if plates:
            nrm = Vector((-gx, -gy, 1)).normalized(); T.rotation_euler = nrm.to_track_quat('Z', 'Y').to_euler('XYZ', T.rotation_euler); T.rotation_euler = (math.atan2(-nrm.y, math.hypot(nrm.x, nrm.z))*1.0, math.atan2(nrm.x, nrm.z), 0); T.location = (0,0,ZP+zc+(of(t, drop[0]) if drop else 0)); U.rotation_euler = (0,0,y); K(T, 'rotation_euler', t); K(T, 'location', t); K(U, 'rotation_euler', t)
            if drop: U.location = (0,0,of(t, drop[1])-of(t, drop[0])); K(U, 'location', t)
            for act, ro, a in A['act']: x_, y_ = .42*math.cos(a), .42*math.sin(a); act.location = (x_, y_, ZP); ro.location = (x_, y_, ZP-.07+zc+gx*x_+gy*y_); K(act, 'location', t); K(ro, 'location', t)
    for o in top.children_recursive:
        if o.animation_data and o.animation_data.action: linear(o)
    bake(top)
    if blur: dk = empty('dk', (0,0,.06), top); A['disc'] = disc(dk, R, 'main', blur, .18); A['dk'] = dk; keys(dk, 'rotation_euler', [(t, (0, math.radians(flap(t)), y*.22)) for t, y in zip(tt[::4], ps[::4])], True); dk.rotation_mode = 'XYZ'
    A.update(top=top, sp=sp, pits=pits, arms=arms); return A
def heli(loc=(0,0,0), yaw=0.0, t=(0,5), blur=.5, tail=True, rot=True, tblur=.6, **kw):
    """complete machine in flight trim. returns dict(e = root, at = attitude empty, R = rotor, tr = tail rotor)"""
    e = empty('heli', loc, None, (0,0,yaw)); at = empty('att', (0,0,HUB-.6), e); b0 = empty('bo', (0,0,-(HUB-.6)), at); b, tr, H = body(b0, tail)
    bake(e) if not tblur else None
    if tail and tblur: [D().objects.remove(o, do_unlink=True) for o in list(tr.children_recursive) if o.name.startswith('bs')]; bake(e); q = empty('tdk', (0,.01,0), tr, (PI/2,0,0)); disc(q, .93, 'tail', tblur)
    r = None
    if tail: keys(tr, 'rotation_euler', [(t[0]-.2, (0,0,0)), (t[1]+.2, (0,2*PI*(.7 if tblur else kw.pop('trps', 1.2))*(t[1]-t[0]+.4),0))], True)
    kw.pop('trps', None)
    if rot: r = rotor(b0, t[0]-.1, t[1]+.15, blur=blur, **kw)
    return dict(e=e, at=at, b0=b0, body=b, tr=tr, H=H, R=r)
# ------------------------------------------------------------------ arrows, wind
def arrow(P, m, w=.10, parent=None, t0=None, t1=None, flat=False, name='arr'):
    """tube arrow along points P; grows between t0 and t1"""
    P = [Vector(p) for p in P]; L = [0.0]
    for a, b in zip(P, P[1:]): L.append(L[-1]+(b-a).length)
    e = empty('ar', (0,0,0), parent); cut = L[-1]-w*4.2; Q = [p for p, l in zip(P, L) if l < cut]; k = len(Q); u = (cut-L[k-1])/(L[k]-L[k-1]); Q.append(P[k-1].lerp(P[k], u)); o = tube(name, Q, w, m, e, 5, False); cu = o.data
    hd = cyl('ah', (0,0,0), (0,0,w*4.4), w*2.5, m, e, 28, .0, r2=.004); hd.visible_shadow = o.visible_shadow = False
    def put(s):
        d = max(.002, s*cut); j = max(1, next((i for i, l in enumerate(L) if l >= d), len(L)-1)); u = (d-L[j-1])/(L[j]-L[j-1]); hd.location = P[j-1].lerp(P[j], u); dr = (P[j]-P[j-1]).normalized(); hd.rotation_mode = 'QUATERNION'; hd.rotation_quaternion = dr.to_track_quat('Z', 'Y')
    if t0 is None: put(1.0)
    else:
        cu.bevel_factor_mapping_end = 'SPLINE'
        for i in range(13):
            s = sm_(i/12); t = t0+(t1-t0)*i/12; cu.bevel_factor_end = max(.001, s); cu.keyframe_insert('bevel_factor_end', frame=F(t)); put(s); hd.keyframe_insert('location', frame=F(t)); hd.keyframe_insert('rotation_quaternion', frame=F(t))
        for q in (hd, o): q.hide_render = True; q.keyframe_insert('hide_render', frame=F(t0-20)); q.keyframe_insert('hide_render', frame=F(t0-.04)); q.hide_render = False; q.keyframe_insert('hide_render', frame=F(t0))
    return e
def arc(c, r, a0, a1, z=0.0, n=40): return [(c[0]+r*math.cos(a), c[1]+r*math.sin(a), c[2]+z) for a in np.linspace(math.radians(a0), math.radians(a1), n)]
AIR = lambda s=1.6, op=.75: pmat(('air', s, op), lambda: quiet((lambda n: (n.p(Base_Color=srgb('#9fdcff'), Roughness=.4, Emission_Color=srgb('#7fd0ff'), Emission_Strength=s, Alpha=op), n.m)[1])(N('air'))))
def wind(P, V, t0, t1, L=.9, w=.022, life=.7, m=None, parent=None, seed=1, per=1.0):
    """short streaks: each starts at a point of P, flies with velocity V(p) or V, and starts again. P (n,3)"""
    q = np.random.default_rng(seed); m = m or AIR(); s0 = None
    for p in P:
        v = Vector(V(p) if callable(V) else V); o = mesh('wd', [(-w,0,0),(0,-w,0),(w,0,0),(0,w,0),(0,0,-L),(0,0,L*.35)], [(0,1,5),(1,2,5),(2,3,5),(3,0,5),(1,0,4),(2,1,4),(3,2,4),(0,3,4)], m, parent, False) if s0 is None else link(D().objects.new('wd', s0), parent); s0 = o.data; o.visible_shadow = False; o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); ph = q.uniform(0, life*per); t = t0-ph
        while t < t1:
            for u, s in ((0, .02), (life*.3, 1), (life*.7, 1), (life, .02)): o.location = Vector(p)+v*u; o.scale = (max(s, .02), max(s, .02), s); o.keyframe_insert('location', frame=F(t+u)); o.keyframe_insert('scale', frame=F(t+u))
            o.location = p; o.scale = (.001,)*3; o.keyframe_insert('scale', frame=F(t+life+.02)); o.keyframe_insert('location', frame=F(t+life+.03)); t += life*per+.08
        linear(o)
def ring_pts(n, r0, r1, z, seed=1, c=(0,0)): q = np.random.default_rng(seed); a = q.uniform(0, 2*PI, n); r = np.sqrt(q.uniform(r0*r0, r1*r1, n)); return np.stack([c[0]+r*np.cos(a), c[1]+r*np.sin(a), np.full(n, float(z))+q.uniform(-.3, .3, n)], 1)

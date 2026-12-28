"""Modern multi-axle AC sleeper coach (own design after a photo the client sent; no maker's badge). Body = loft of plan outlines over z, artwork painted onto four projections."""
import sys; from bksets import *
from mathutils.geometry import delaunay_2d_cdt
_h = HERE = os.path.dirname(os.path.abspath(__file__)); UI = os.path.join(_h, '../ui'); os.makedirs(UI, exist_ok=True); POP = lambda w='ExtraBold': os.path.join(FONTS, f'Poppins-{w}.ttf')
NAME = 'Prasanna Travels'; NAVY, ORG, SKY_, PEARL = '#1b3f9c', '#f07a1c', '#8d9299', '#f1f3f5'
X0, X1 = -6.7, 6.5; ZB = .34; AX = (3.72, -3.05, -4.42); WR = .52; ZT = 3.74
def curve(zs, vs):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(zs, vs)
XF = curve([.34,.5,.9,1.3,1.65,2.1,2.6,3.0,3.28], [6.30,6.43,6.50,6.47,6.38,6.21,5.98,5.77,5.58]); XR = curve([.34,.5,1.2,2.2,3.0,3.28], [-6.52,-6.62,-6.70,-6.68,-6.58,-6.50]); HW = curve([.34,.5,1.0,2.0,3.0,3.28], [1.25,1.285,1.295,1.29,1.245,1.215]); NF, DF = 3.0, .75
def front(y, z): w = float(HW(z)); return float(XF(z))-DF+DF*max(0., 1-(abs(y)/w)**NF)**(1/NF)
def outline(z, k=1.0):
    """plan outline at height z (k shrinks it for the roof)"""
    w = float(HW(z))*k; xf = float(XF(z))-(1-k)*2.1; xr = float(XR(z))+(1-k)*.9; P_ = []
    sg = lambda v, p: math.copysign(abs(v)**p, v)
    for t in np.linspace(-PI/2, PI/2, 41): P_.append((xf-DF+DF*abs(math.cos(t))**(2/NF), w*sg(math.sin(t), 2/NF)))
    for x in np.linspace(xf-DF, xr+.35, 28)[1:-1]: P_.append((x, w))
    for t in np.linspace(PI/2, -PI/2, 21): P_.append((xr+.35-.35*abs(math.cos(t))**(2/5), w*sg(math.sin(t), 2/5)))
    for x in np.linspace(xr+.35, xf-DF, 28)[1:-1]: P_.append((x, -w))
    return P_
# ------------------------------------------------------------------ artwork
K_ = 420; SW, SH = int((X1-X0)*K_), int(3.5*K_)
def _q(x, z): return ((x-X0)*K_, SH-(z-.3)*K_)
def _curtain(d, im, x0, x1, z0, z1, tie, seed, col=(226,205,160)):
    """gathered cream curtain between x0..x1, tied at height z=tie"""
    r = np.random.default_rng(seed); (a, b), (c, e) = _q(x0, z1), _q(x1, z0); W, H = int(c-a), int(e-b)
    if W < 4: return
    zz = np.linspace(z1, z0, H)[:, None]; k = 1-.42*np.exp(-((zz-tie)/.16)**2); u = (np.linspace(-.5, .5, W)[None])/k; f = .70+.30*np.sin(u*38+r.uniform(0, 6)+.5*np.sin(zz*3)); a_ = (np.abs(u) < .5); rgb = np.stack([np.broadcast_to(c_*f, (H, W)) for c_ in col], -1); g = np.abs(zz-tie) < .022; rgb = np.where(g[..., None], np.array([150,120,60]), rgb)
    im.paste(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)), (int(a), int(b)), Image.fromarray((a_*255).astype(np.uint8)))
def side_art(door):
    p = os.path.join(UI, f'side{int(door)}.png')
    if os.path.exists(p): return p
    im = Image.new('RGB', (SW, SH), PEARL); gl = Image.new('L', (SW, SH), 0); d = ImageDraw.Draw(im); g = ImageDraw.Draw(gl); q = _q; r = np.random.default_rng(3)
    def poly(pts, c, glass=False): d.polygon([q(*p_) for p_ in pts], fill=c); (g.polygon([q(*p_) for p_ in pts], fill=255) if glass else None)
    def line(a, b, w=.008, c='#9a9ea3'): d.line([q(*a), q(*b)], fill=c, width=max(1, int(w*K_)))
    def rect(x0, z0, x1, z1, c, rad=0, glass=False):
        (a, b), (c_, e) = q(x0, z1), q(x1, z0); d.rounded_rectangle([a, b, c_, e], int(rad*K_), fill=c); (g.rounded_rectangle([a, b, c_, e], int(rad*K_), fill=255) if glass else None)
    # crescents
    def cres(xa, za, xb, zb, bend, th, c, up=1):
        t = np.linspace(0, 1, 90); x = xa+(xb-xa)*t; z = za+(zb-za)*(t*t*(3-2*t))+bend*np.sin(PI*t); h = th*np.sin(PI*t)**.8; poly(list(zip(x, z+h/2))+list(zip(x[::-1], (z-h/2)[::-1])), c)
    cres(.6, .86, -4.3, 1.52, -.10, .17, NAVY); cres(-3.1, 1.40, -6.3, 1.58, .22, .13, NAVY); cres(-1.6, 1.12, -4.0, 1.70, .03, .09, SKY_); cres(-4.0, 1.36, -6.0, 1.63, .06, .07, SKY_)
    for a, b in ((X0,-5.12),(-2.36,3.03),(4.42,6.1)): rect(a, .44, b, .50, '#eeb01c')
    # window band with the dip behind the door
    t = np.linspace(0, 1, 30); dip = [(4.02+.62*u, 1.97-.70*(u*u*(3-2*u))) for u in t]; poly([(-6.55,1.97)]+dip+[(4.64,1.27),(4.64,3.32),(-6.50,3.32)], '#07080a', True); poly([(4.6,3.32),(5.75,3.32),(5.75,3.06),(4.6,3.06)], '#07080a', True)
    n = 7; xa, xb = -6.40, 3.98; w = (xb-xa)/n
    for i in range(n):
        x0 = xa+i*w+.018; x1 = xa+(i+1)*w-.018; (a, b), (c, e) = q(x0, 3.24), q(x1, 2.05); W, H = int(c-a), int(e-b); z = np.linspace(3.24, 2.05, H)[:, None]; x = np.linspace(0, 1, W)[None]
        base = 20+12*np.exp(-((z-3.1)/.16)**2)+10*x; rgb = np.stack([base*np.ones((H, W))*c_ for c_ in (.92, 1.0, 1.12)], -1); im.paste(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)), (int(a), int(b)))
        for z0 in (2.09, 2.68):   # two berths: mattress, pillow, folded blanket
            rect(x0+.02, z0, x1-.02, z0+.10, '#8d97a3'); rect(x0+.02, z0-.045, x1-.02, z0, '#1c2638'); rect(x1-.62, z0+.09, x1-.26, z0+.22, '#c3cad1', .05); rect(x0+.28, z0+.09, x0+.62, z0+.17, ('#7a2433','#24468f')[i % 2], .03)
        line((x0, 3.17), (x1, 3.17), .012, '#4f8dff'); line((x0, 2.62), (x1, 2.62), .010, '#4f8dff')
        cw = .17+.05*r.random(); _curtain(d, im, x0, x0+cw, 2.05, 3.24, 2.50, 10*i); _curtain(d, im, x1-cw, x1, 2.05, 3.24, 2.50, 10*i+1)
    # door / driver's window
    if door:
        for x in (4.72, 5.70): line((x, .42), (x, 3.06), .012, '#3a3d42')
        line((4.72, .42), (5.70, .42), .012, '#3a3d42'); poly([(4.76,1.42),(4.98,1.42),(5.62,1.74),(5.66,3.02),(4.76,3.02)], '#07080a', True); poly([(4.86,1.55),(5.0,1.55),(5.54,1.82),(5.57,2.92),(4.86,2.92)], '#26323c', True); _curtain(d, im, 5.12, 5.30, 1.75, 2.92, 2.2, 77); rect(4.86, 1.90, 5.05, 2.45, '#3b4653'); poly([(4.86,.66),(5.10,.70),(5.62,1.14),(5.60,1.30),(5.30,1.22),(4.86,.96)], '#07080a', True); rect(5.42, 1.36, 5.56, 1.48, '#15171a', .02)
    else: poly([(4.70,1.60),(5.05,1.60),(5.74,1.86),(5.72,3.02),(4.70,3.02)], '#07080a', True); poly([(4.80,1.72),(5.05,1.72),(5.62,1.94),(5.62,2.92),(4.80,2.92)], '#26323c', True); rect(4.95, 1.90, 5.30, 2.60, '#39434f', .08)
    # panel joints, handles, markers, grille
    for x in (2.95,1.75,.55,-.65,-1.85,-2.42): line((x, .52), (x, 1.70), .007)
    line((-6.55, 1.74), (4.6, 1.74), .010, '#b4b8bc'); line((-6.55, 1.755), (4.6, 1.755), .006, '#ffffff'); line((-5.25,.40),(-5.25,1.70),.007)
    for x in (2.35,1.15,-.05,-1.25): rect(x-.075, .66, x+.075, .84, '#111316', .012); rect(x-.05, .70, x+.05, .78, '#ff8a10', .008)
    for x in (-3.73, 4.50): rect(x-.03, 1.33, x+.03, 1.41, '#e2571a', .01)
    for x0 in (-5.72, -6.20): rect(x0, .62, x0+.36, 1.52, '#8d9196', .01); [line((x0+.02, z), (x0+.34, z), .010, '#3b3e42') for z in np.arange(.66, 1.50, .036)]
    im.putalpha(gl); im.save(p); return p
FK = 640; FW, FH = int(2.64*FK), int(3.5*FK)
def front_art():
    p = os.path.join(UI, 'front.png')
    if os.path.exists(p): return p
    im = Image.new('RGB', (FW, FH), PEARL); gl = Image.new('L', (FW, FH), 0); d = ImageDraw.Draw(im); g = ImageDraw.Draw(gl); q = lambda y, z: ((y+1.32)*FK, FH-(z-.3)*FK)
    def sym(pts): return [q(y, z) for y, z in pts]+[q(-y, z) for y, z in pts[::-1]]
    t = np.linspace(0, 1, 24); low = [(.72*math.sin(u*PI/2)**.9 if u < 1 else .72, 1.12+.02*u) for u in t]; edge = [(.72+.31*math.sin(u*PI/2), 1.14+.56*(1-math.cos(u*PI/2))) for u in t]; blk = low+edge+[(1.05,2.3),(1.02,3.0),(.98,3.22),(.90,3.32),(0,3.36)]
    P_ = sym(blk); d.polygon(P_, fill='#07080a'); g.polygon(P_, fill=255)
    ws = [(0,1.72),(.88,1.76),(.97,1.84),(.98,2.5),(.94,2.98),(0,3.02)]; m = Image.new('L', (FW, FH), 0); ImageDraw.Draw(m).polygon(sym(ws), fill=255)
    z = np.linspace(3.8, .3, FH)[:, None]; b_ = np.clip(30+46*np.clip((2.9-z)/1.0, 0, 1), 0, 255); inn = Image.fromarray(np.clip(np.stack([b_*np.ones((FH, FW))*c for c in (.78, .95, 1.10)], -1), 0, 255).astype(np.uint8)); e = ImageDraw.Draw(inn)
    R = lambda y0, z0, y1, z1, c, rad=.03: e.rounded_rectangle([*q(y0, z1), *q(y1, z0)], int(rad*FK), fill=c)
    R(-.42,2.05,.42,2.86,'#4b5a66'); R(-.30,2.0,.30,2.80,'#2b3640'); R(-.012,2.0,.012,2.8,'#5fa0ff',0)                                    # partition and aisle
    for y0, c in ((-.86,'#39434f'),(.42,'#39434f')): R(y0,1.80,y0+.44,2.46,c,.08); R(y0+.05,2.40,y0+.39,2.62,'#59636e',.05)
    R(-1.1,1.66,1.1,1.88,'#1a1e23',.05); e.ellipse([*q(-.86,2.06), *q(-.40,1.80)], outline='#0b0c0e', width=int(.03*FK))                    # dashboard, wheel
    for y0 in (-1.0, .84):
        W, H = int(.16*FK), int(1.05*FK); u = np.linspace(-.5, .5, W)[None]; f = .70+.30*np.sin(u*30)*np.ones((H, 1)); inn.paste(Image.fromarray(np.stack([f*c for c in (226, 205, 160)], -1).astype(np.uint8)), tuple(int(v) for v in q(y0, 2.95)))
    im.paste(inn, (0, 0), m); d.line([q(-1.06, 1.68), q(1.06, 1.68)], fill='#1c1f23', width=int(.012*FK))
    d.line([q(y, .80+.05*abs(y)**2) for y in np.linspace(-.98, .98, 40)], fill='#9da1a6', width=int(.010*FK)); d.line([q(y, .745+.05*abs(y)**2) for y in np.linspace(-.5, .5, 30)], fill='#2a2c30', width=int(.022*FK))
    for s in (1, -1): d.polygon([q(s*y, z_) for y, z_ in ((.74,.70),(1.16,.72),(1.18,.62),(1.02,.55),(.90,.56))], fill='#101215')
    for t_, sz, z_, c_, w_ in ((NAME, .150, 3.165, '#ffc04a', 'Bold'), (NAME, .150, 1.375, '#ffffff', 'ExtraBold')): d.text(q(0, z_), t_, font=ImageFont.truetype(POP(w_), int(sz*FK*1.28)), fill=c_, anchor='mm')
    im.putalpha(gl); im.save(p); return p
def rear_art():
    p = os.path.join(UI, 'rear.png')
    if os.path.exists(p): return p
    im = Image.new('RGB', (FW, FH), PEARL); gl = Image.new('L', (FW, FH), 0); d = ImageDraw.Draw(im); q = lambda y, z: ((y+1.32)*FK, FH-(z-.3)*FK); box_ = [*q(-1.0, 3.22), *q(1.0, 2.36)]; d.rounded_rectangle(box_, int(.10*FK), fill='#0a0c0f'); ImageDraw.Draw(gl).rounded_rectangle(box_, int(.10*FK), fill=255)
    d.rounded_rectangle([*q(-.80, 1.62), *q(.80, .98)], int(.03*FK), fill='#26292d'); [d.line([q(-.77, z), q(.77, z)], fill='#0c0d0f', width=int(.016*FK)) for z in np.arange(1.02, 1.60, .055)]; d.polygon([q(-1.3,1.68),q(-.2,1.76),q(1.3,1.98),q(1.3,1.86),q(-.2,1.68)], fill=NAVY); d.line([q(-1.3,.86),q(1.3,.86)], fill='#9da1a6', width=6); im.putalpha(gl); im.save(p); return p
def skin(kind, png, lit):
    def f():
        n = N('skin'); s = n.add('SeparateXYZ'); n.set(s.inputs[0], n.coord('Object')); c = n.add('CombineXYZ'); a, a0, a1 = ((0, X0, X1), (1, -1.32, 1.32), (1, 1.32, -1.32))[('side','front','rear').index(kind)]
        n.set(c.inputs[0], n.math('DIVIDE', n.math('SUBTRACT', s.outputs[a], a0), a1-a0)); n.set(c.inputs[1], n.math('DIVIDE', n.math('SUBTRACT', s.outputs[2], .3), 3.5)); t = n.tex(png, c.outputs[0]); t.extension = 'EXTEND'; t.image.alpha_mode = 'CHANNEL_PACKED'; al = t.outputs[1]
        dirt = n.math('MULTIPLY', n.math('SUBTRACT', 1.0, n.math('DIVIDE', s.outputs[2], .75), True), .30, True); n.p(Base_Color=n.mix(dirt, t.outputs[0], srgb('#8b7b66')), Roughness=n.math('SUBTRACT', .30, n.math('MULTIPLY', al, .27)), Coat_Weight=n.math('SUBTRACT', 1.0, n.math('MULTIPLY', al, .75)), Coat_Roughness=.02, Specular_IOR_Level=n.math('SUBTRACT', .5, n.math('MULTIPLY', al, .15)), Emission_Color=t.outputs[0], Emission_Strength=n.math('MULTIPLY', al, .35*lit)); return n.m
    return mat(('skin', png, lit), f)
def loft(b, lit):
    lv = [(z, 1.0) for z in (.34,.37,.42,.5,.62,.75,.9,1.05,1.2,1.35,1.5,1.65,1.8,1.95,2.1,2.25,2.4,2.55,2.7,2.85,3.0,3.1,3.2,3.28)]; V = []; F = []
    for z, k in lv: V += [(x, y, z) for x, y in outline(z, .985 if z < .35 else 1.0)]
    for t in np.linspace(0, 1, 13)[1:-1]: k = math.cos(t*PI/2)**.62; V += [(x, y, 3.28+(ZT-3.28)*math.sin(t*PI/2)**.9) for x, y in outline(3.28, k)]; lv.append((0, 0))
    n = len(outline(1.0)); L = len(lv)
    for i in range(L-1):
        for j in range(n): F.append((i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j))
    F.append(tuple(range(n))[::-1]); F.append(tuple((L-1)*n+j for j in range(n))); return mesh('shell', V, F, skin('side', side_art(True), lit), b)
def patch(poly, off, m, b, name='pt', th=.0, step=.05, bevel=0):
    """flat polygon in (y, z) laid onto the curved front"""
    P_ = [Vector(p) for p in poly]; n = len(P_); D_ = []
    for i in range(n): a, c = P_[i], P_[(i+1) % n]; k = max(1, int((c-a).length/step)); D_ += [a.lerp(c, j/k) for j in range(k)]
    E_ = [(i, (i+1) % len(D_)) for i in range(len(D_))]; ys = [p.x for p in D_]; zs = [p.y for p in D_]; G = [Vector((y, z)) for y in np.arange(min(ys), max(ys), step) for z in np.arange(min(zs), max(zs), step)]
    v, _, f, *_ = delaunay_2d_cdt(D_+G, E_, [], 1, 1e-4); return mesh(name, [(front(p.x, p.y)+off, p.x, p.y) for p in v], [tuple(q) for q in f], m, b)
def wheel(e, x, y, s, dual=False):
    """alloy truck wheel, outer side s"""
    T = simple('#17181a', .82, name='crb'); A = simple('#d6d9dc', .16, 1.0, name='alloy'); D_ = simple('#0b0c0d', .7, name='wdk'); CH = simple('#e8eaec', .08, 1.0, name='nut'); h = empty('hub', (x, y, WR), e); w = .145; R0 = .295
    revolve('tr', [(R0,-w*.80),(R0+.03,-w*.96),(.41,-w*1.04),(.475,-w*.99),(.508,-w*.86),(.518,-w*.62)]+[(r_, w*k) for k0 in (-.50,-.18,.18,.50) for r_, k in ((.520,k0-.09),(.508,k0-.045),(.508,k0+.045),(.520,k0+.09))]+[(.518,w*.62),(.508,w*.86),(.475,w*.99),(.41,w*1.04),(R0+.03,w*.96),(R0,w*.80)], T, h, 72); [revolve('rg', [(r_, s*w*1.035), (r_+.006, s*w*1.06), (r_+.012, s*w*1.035)], T, h, 60) for r_ in (.355, .43)]
    for i in range(56): a = 2*PI*i/56; [box('sp', (.012,.05,.018), (.512*math.cos(a), t*w*.80, .512*math.sin(a)), T, h, 0, rot=(0,-a,0)) for t in (1,-1)]
    dp = .30 if dual else .82    # face depth: drive axle is dished
    f = w*dp; revolve('rm', [(R0+.004,s*w*.86),(R0+.012,s*w*.97),(R0-.004,s*w*.97),(R0-.020,s*w*.80),(.262,s*w*.50),(.252,s*min(f,w*.6)),(.235,s*(f-.006)),(.150,s*(f+.012)),(.120,s*(f+.010)),(.112,s*(f+.040)),(.085,s*(f+.052)),(.001,s*(f+.055))], A, h, 72, angle=50); revolve('bk', [(.29,-s*w*.7),(.001,-s*w*.7)], D_, h, 40)
    for i in range(10): a = 2*PI*i/10; r_ = .200; cyl('ho', (r_*math.cos(a), s*(f-.012), r_*math.sin(a)), (r_*math.cos(a), s*(f+.0062), r_*math.sin(a)), .024, D_, h, 18, 0); a += PI/10; r_ = .138; cyl('nu', (r_*math.cos(a), s*(f+.004), r_*math.sin(a)), (r_*math.cos(a), s*(f+.034), r_*math.sin(a)), .0125, CH, h, 6, .002)
    return h
def bus(loc=(0,0,0), rot=0, lit=1.0, heads=1.0, beams=False, tail=1.0, bake_=True, door=0, spin=None):
    """13.2 m three-axle sleeper coach, nose along +x. returns (empty, wheel hubs)"""
    e = empty('bus'); b = empty('body', (0,0,0), e); hubs = []; lit = min(lit, .6)
    K = simple('#0d0e10', .45, name='ck'); W_ = simple(PEARL, .28, coat=1, name='cwh'); GL = simple('#060709', .04, coat=1, name='cgl'); CH = simple('#dfe2e5', .10, 1.0, name='cch'); T = simple('#17181a', .82, name='crb')
    o = loft(b, lit); cut = [cyl('cut', (x,s*.62,WR+.02), (x,s*2,WR+.02), .655, K, None, 56, 0) for x in AX for s in (1,-1)]
    for c in cut: m = o.modifiers.new('c', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c; m.solver = 'EXACT'
    C.view_layer.update(); me = D().meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; me.materials.clear(); [me.materials.append(m) for m in (skin('side', side_art(True), lit), skin('side', side_art(False), lit), skin('front', front_art(), lit), skin('rear', rear_art(), lit), W_, K)]
    for f in me.polygons:
        n, c = f.normal, f.center; arch = any((c.x-x)**2+(c.z-WR-.02)**2 < .650**2 for x in AX) and abs(c.y) < 1.27; f.material_index = 5 if arch or n.z < -.7 else 4 if c.z > 3.33 and n.z > .35 and c.x < 5.2 else 2 if n.x > .62 and c.x > 4.6 else 3 if n.x < -.62 and c.x < -6 else 0 if c.y > 0 else 1; f.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(32)); [D().objects.remove(c) for c in cut]
    for i, x in enumerate(AX):
        for s in (1, -1):
            hubs.append(wheel(e, x, s*1.105, s, i == 1)); (hubs.append(wheel(e, x, s*.79, s, True)) if i == 1 else None)
            tube('lip', [(x+.672*math.cos(t), s*1.283, WR+.02+.672*math.sin(t)) for t in np.linspace(-.16, PI+.16, 30)], .030, W_, b, 3); box('mud', (.03,.34,.34), (x-.66,s*1.08,.40), K, b, .006)
    # front: wipers, lamps, plate, name
    X = lambda y, z, o_=0: (front(y, z)+o_, y, z)
    for y0, y1, z1 in ((-.12,-.86,2.02),(.62,-.06,1.98)): tube('wp', [X(y0,1.60,.03), X((y0+y1)/2,1.72,.045), X(y1,1.92,.035)], .012, K, b, 3); tube('wb', [X(y1+.36,1.80,.022), X(y1+.05,1.90,.022), X(y1-.20,z1,.022)], .009, K, b, 2)
    hl = emis('#fff4e0', 14*heads) if heads else simple('#eef2f4', .05, 1.0, name='hof'); dr = emis('#f2f8ff', 5*heads+.6)
    for s in (1, -1):
        patch([(s*y, z) for y, z in ((.74,.86),(.86,.835),(1.13,.90),(1.215,1.40),(1.18,1.46),(1.03,1.22))][::s], .012, GL, b, 'hlp', step=.03)
        for y, z, r_ in ((.93,.945,.070),(1.03,1.10,.080),(1.115,1.26,.055)):
            nrm = Vector((1, (front(y,z)-front(y+.01,z))/.01*s, .12)).normalized(); p0 = Vector(X(s*y, z, .012)); cyl('hr', p0, p0+nrm*.010, r_, CH, b, 28, .003); cyl('hl', p0+nrm*.004, p0+nrm*.014, r_*.74, hl, b, 24, .003)
        tube('dl', [X(s*y, z, .020) for y, z in ((.80,.865),(.98,.872),(1.12,.915))], .009, dr, b, 2); p0 = Vector(X(s*1.02, .635, .004)); cyl('fg', p0, p0+Vector((.012,0,0)), .052, CH, b, 24, .003); cyl('fg2', p0, p0+Vector((.016,0,0)), .040, hl if heads else CH, b, 24, .002)
        if beams: light('SPOT', (6.55,s*1.0,1.05), 500*heads, '#fff0d2', .15, (34,s*1.6,-.2), b, 46, 1.0)
        # white mirror arms with black heads
        z0 = 3.16; x0 = front(1.02, z0); arm = [(x0-.10,s*1.05,z0+.06),(x0+.20,s*1.17,z0+.17),(x0+.52,s*1.31,z0+.14),(x0+.70,s*1.39,z0-.02),(x0+.73,s*1.42,z0-.22)]
        tube('arm', arm, .082, W_, b, 6); cyl('cl', (x0+.728,s*1.418,z0-.20), (x0+.73,s*1.42,z0-.26), .088, K, b, 24, .01); box('mir', (.19,.27,.58), (x0+.70,s*1.43,z0-.52), K, b, .075, seg=5); box('mg', (.008,.20,.44), (x0+.602,s*1.43,z0-.52), simple('#9fb4c2', .03, 1.0, name='mig'), b, .003)
        [box('rf', (.012,.05,.05), X(s*y, 3.42 if False else 3.26, .004), simple('#ff9a1f', .3, emit='#ff8a10', es=.6, name='mkr'), b, .008) for y in (.98,)]
    tl = lambda z: math.atan2(float(XF(z-.05))-float(XF(z+.05)), .1)
    box('pl', (.014,.62,.17), (front(0,.60)+.008,0,.605), simple('#f2b705', .4, name='ypl'), b, .006, rot=(0,-tl(.6),0)); label('MH 00 PT 0036', .092, (front(0,.60)+.0175,0,.605), (PI/2-tl(.6),0,PI/2), '#111111', b, fn=POP('Bold'))
    # name along both sides + small line on the black band
    for s in (1, -1): label(NAME, .50, (1.02,s*1.303,1.27), (PI/2,0,0 if s < 0 else PI), NAVY, b, fn=POP('ExtraBold'), rough=.3); label('AC SLEEPER', .125, (4.34,s*(float(HW(2.62))+.010),2.66), (PI/2-.02*s*0,0,0 if s < 0 else PI), '#ffffff', b, fn=POP('Bold'), rough=.3, emit=.2)
    # rear
    label(NAME, .225, (-6.712,0,2.06), (PI/2,0,-PI/2), NAVY, b, fn=POP('ExtraBold'), rough=.3); label('AC SLEEPER', .14, (-6.655,0,2.80), (PI/2-.08,0,-PI/2), '#ffffff', b, fn=POP('Bold'), emit=.4); R_ = simple('#b00d0d', .15, coat=1, emit='#ff1a0a', es=1.6*tail+.15, name='crl%.1f' % tail); A_ = simple('#d07a16', .15, coat=1, emit='#ff8a10', es=.5, name='cam')
    for s in (1, -1): box('tl', (.05,.17,.52), (-6.685,s*1.03,1.36), R_, b, .035, seg=4); box('ta', (.05,.17,.16), (-6.68,s*1.03,.98), A_, b, .03, seg=3); box('th', (.03,.26,.05), (-6.555,s*.85,3.27), R_, b, .01)
    box('pr', (.014,.56,.14), (-6.655,0,.66), simple('#f2b705', .4, name='ypl'), b, .006); label('MH 00 PT 0036', .080, (-6.664,0,.66), (PI/2,0,-PI/2), '#111111', b, fn=POP('Bold'))
    # roof units
    for x, l in ((2.4,1.7),(-1.2,2.6),(-4.6,1.4)): box('ac', (l,1.55,.17), (x,0,ZT+.045), W_, b, .075, seg=4)
    [cyl('fan', (x,0,ZT+.125), (x,0,ZT+.137), .27, K, b, 28, .004) for x in (-2.0,-1.2,-.4)]; box('htc', (.9,1.1,.05), (4.35,0,ZT-.02), GL, b, .02, rot=(0,.05,0))
    if bake_: bake(e)
    e.location = loc; e.rotation_euler = (0,0,rot); C.view_layer.update(); return e, hubs   # moved only now: the wheel-arch cutters work in world space

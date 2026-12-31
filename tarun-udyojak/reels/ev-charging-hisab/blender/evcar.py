"""a compact electric SUV (no real brand), 4.05 x 1.80 x 1.62 m, nose along +x. The body is one smooth parametric surface; glass, lamps, panel gaps and
cladding are painted into 4K maps from the 3D position of every texel, so edges stay sharp in close-ups. Cached in PE_CACHE."""
from props2 import *
import cv2, hashlib
XF, XR, LE = 1.58, -1.55, .46; AX = (1.27, -1.30); RW = .335; ZW = .335
def _sm(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def _ip(x, tab):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator([t[0] for t in tab], [t[1] for t in tab])(np.clip(x, tab[0][0], tab[-1][0]))
TOP = [(-1.60,1.535),(-1.2,1.585),(-.6,1.615),(-.1,1.615),(.18,1.575),(.42,1.445),(.70,1.255),(.95,1.085),(1.06,1.035),(1.18,1.015),(1.40,.985),(1.60,.945)]
def xu(u):
    """u 0..1 -> x before the end caps, cap angle front, cap angle rear"""
    u = np.asarray(u, float); a, b = .13, .87; return XR+(XF-XR)*np.clip((u-a)/(b-a), 0, 1), np.clip((u-b)/(1-b), 0, 1)*PI/2, np.clip((a-u)/a, 0, 1)*PI/2
def body(u, v):
    """half section: v 0 = floor centre ... 1 = roof centre. returns x, y, z"""
    x, tf, tr = xu(u); z0 = .215+0*x; belt = 1.0-.035*_sm(x, .3, 1.5)+.03*_sm(-x, .5, 1.5); w_ = .895-.012*_sm(np.abs(x), .8, 1.6); top = np.maximum(_ip(x, TOP), belt+.004)
    y = np.zeros(np.broadcast(u, v).shape); z = y.copy(); x = np.broadcast_to(x, y.shape); v = np.broadcast_to(v, y.shape); u = np.broadcast_to(u, y.shape); z0, belt, w_, top = [np.broadcast_to(q, y.shape) for q in (z0, belt, w_, top)]; tf, tr = np.broadcast_to(tf, y.shape), np.broadcast_to(tr, y.shape)
    s = np.clip(v/.08, 0, 1); y = s*(w_-.09); z = z0+0*s                                                         # floor
    s = np.clip((v-.08)/.04, 0, 1); y = y+.055*np.sin(s*PI/2); z = z+.05*(1-np.cos(s*PI/2))                         # rocker radius
    s = np.clip((v-.12)/.40, 0, 1); zz = (z0+.05)+(belt-.035-z0-.05)*s; k = s > 0
    prof = .035*np.sin(np.clip((zz-.265)/.50, 0, 1)*PI/2)-.018*_sm(zz, .84, .97)-.016*np.exp(-((zz-.56)/.075)**2)*_sm(1.05-np.abs(x), 0, .5)+.010*np.exp(-np.maximum(zz-.845, 0)/.03)*(zz > .845)+.010*_sm(zz, .79, .845)*(zz <= .845)
    y = np.where(k, w_-.035+prof, y); z = np.where(k, zz, z); ys, zs = y, z
    hood = _sm(x, .75, 1.10); yb = (w_-.075)*(1-hood)+(w_-.030)*hood                                             # width where the cabin (or bonnet) starts
    s = np.clip((v-.52)/.05, 0, 1); k = s > 0; y1 = w_-.035+.035-.018*1.0; y = np.where(k, y1+(yb-y1)*s, y); z = np.where(k, belt-.035+.035*np.sin(s*PI/2), z)
    ph = np.clip((v-.57)/.43, 0, 1)*PI/2; n = 5.2*(1-hood)+3.0*hood; k = v > .57; h = top-belt; Z = h*np.sin(ph)**(2/n); Y = yb*np.cos(ph)**(2/n)-.235*(1-hood)*Z*np.cos(ph)**.25; crown = .030*(1-hood)+.0*hood; Z = Z-crown*(np.clip(Y, 0, 9)/.8)**2*np.sin(ph)
    y = np.where(k, np.maximum(Y, 0), y); z = np.where(k, belt+Z, z)
    # end caps: rounded box ends
    for t, sg, zc, p, sh in ((tf, 1, .60, 4.6, .16), (tr, -1, .86, 5.5, .20)):
        q_ = t/(PI/2); c = np.where(q_ < .68, np.cos(np.minimum(t, .68*PI/2))**(2/p), math.cos(.68*PI/2)**(2/p)*(1-np.clip((q_-.68)/.32, 0, 1))); xi = np.clip(1-c**p, 0, 1)**(1/p); on = t > 0; y = np.where(on, y*c**1.15*(1-.085*xi**2), y); z = np.where(on, zc+(z-zc)*c, z)
        x = np.where(on, x+sg*LE*xi, x)
    x = x-.20*_sm(-x, 1.35, 2.0)*-1*np.clip(z-1.02, 0, 1)*1.35-.17*_sm(x, 1.45, 2.05)*np.clip(z-.60, 0, 1); x = x-.10*_sm(np.abs(x), 1.55, 2.05)*np.sign(x)*np.clip(.42-z, 0, 1)*1.2
    x = x-np.sign(x)*.10*_sm(np.abs(x), 1.5, 2.0)*(y/.9)**2.2
    return x, y, z
def _maps(W=4096, H=3072):
    d = pe.TX; F_ = [f'{d}/evc_{k}.png' for k in ('col', 'par', 'hgt', 'emi')]
    if all(os.path.exists(p) for p in F_): return F_
    U, V = np.meshgrid((np.arange(W)+.5)/W, 1-(np.arange(H)+.5)/H); X, Y, Z = [q.astype(np.float32) for q in body(U, V)]
    du = np.stack([np.gradient(q, axis=1) for q in (X, Y, Z)], -1); dv = np.stack([np.gradient(q, axis=0) for q in (X, Y, Z)], -1); N_ = np.cross(du, dv); N_ /= np.linalg.norm(N_, axis=-1, keepdims=True)+1e-9; N_ *= np.where((N_*np.stack([X*.3, Y, (Z-.7)], -1)).sum(-1, keepdims=True) < 0, -1, 1); nx, ny, nz_ = N_[..., 0], N_[..., 1], N_[..., 2]
    x0, tf, tr = xu(U); aa = lambda d_, e=.0022: np.clip(.5-d_/e, 0, 1)          # signed distance (negative = inside) -> coverage
    def poly(P, A, B, r=.0):
        """signed distance to a polygon with rounded corners in the plane (A, B)"""
        P = np.array(P, np.float32); n = len(P); d_ = np.full(A.shape, 1e9, np.float32); s = np.ones(A.shape, np.float32)
        for i in range(n):
            a, b = P[i], P[i-1]; e = b-a; wx, wy = A-a[0], B-a[1]; t = np.clip((wx*e[0]+wy*e[1])/(e@e), 0, 1); d_ = np.minimum(d_, (wx-e[0]*t)**2+(wy-e[1]*t)**2); c1, c2, c3 = B >= a[1], B < b[1], e[0]*wy > e[1]*wx; s = np.where((c1 & c2 & c3)|(~c1 & ~c2 & ~c3), -s, s)
        return s*np.sqrt(d_)-r
    def seg(P, A, B, wd): 
        d_ = np.full(A.shape, 1e9, np.float32); P = np.array(P, np.float32)
        for a, b in zip(P, P[1:]): e = b-a; wx, wy = A-a[0], B-a[1]; t = np.clip((wx*e[0]+wy*e[1])/(e@e), 0, 1); d_ = np.minimum(d_, np.hypot(wx-e[0]*t, wy-e[1]*t))
        return d_-wd/2
    big = 9.0; side = np.where((ny > .45)&(np.abs(nx) < .8), -big, big); frontw = np.where(X > 1.50, -big, big); rear = np.where((V > .57)&(X < -1.4)&(nx < -.15), -big, big); rearw = np.where(X < -1.60, -big, big); topf = np.where(nz_ > .5, -big, big)
    col = np.zeros(X.shape+(3,), np.float32); paint_ = np.ones(X.shape, np.float32); rough = np.full(X.shape, .22, np.float32); metal = np.zeros(X.shape, np.float32); hgt = np.full(X.shape, .5, np.float32); emi = np.zeros(X.shape+(3,), np.float32)
    def lay(m, c, r, me=0, h=None):
        c = np.array([int(c[i:i+2], 16)/255 for i in (1,3,5)], np.float32); col[:] = col*(1-m[..., None])+c*m[..., None]; paint_[:] = paint_*(1-m); rough[:] = rough*(1-m)+r*m; metal[:] = metal*(1-m)+me*m
        if h is not None: hgt[:] = hgt*(1-m)+h*m
    def glow_(m, c, k=1): c = np.array([int(c[i:i+2], 16)/255 for i in (1,3,5)], np.float32)*k; emi[:] = emi*(1-m[..., None])+c*m[..., None]
    # cladding: arches, sills, bumpers low
    da = np.minimum(np.hypot(X-AX[0], Z-ZW), np.hypot(X-AX[1], Z-ZW))-(RW+.118); clad = np.minimum(np.where(ny > .2, da, big), Z-.385); lay(aa(clad), '#1b1d1f', .62, 0, .40)
    lay(aa(np.maximum(Z-.232, -big)), '#0c0d0e', .9)
    # front: lower intake, skid plate, lamp pods, closed nose band
    ff = lambda d_: np.maximum(d_, frontw)
    lay(aa(ff(poly([(-.2,.30),(.60,.30),(.68,.375),(.60,.455),(0,.455)], Y, Z))), '#0b0c0d', .5, 0, .30)
    slot = np.abs(((Z-.30)/.031) % 1-.5)*.031-.0055; lay(aa(np.maximum(ff(poly([(-.2,.315),(.58,.315),(.64,.375),(.58,.44),(0,.44)], Y, Z)), slot)), '#2c2f32', .4, 0, .42)
    lay(aa(ff(poly([(-.2,.235),(.42,.235),(.48,.285),(0,.285)], Y, Z))), '#a9adb0', .35, .8, .55)
    pod = ff(poly([(.565,.515),(.80,.535),(.835,.685),(.60,.655)], Y, Z, .012)); lay(aa(pod), '#08090a', .10, 0, .38)
    for cy, cz in ((.655,.592),(.752,.606)): q = ff(np.hypot(Y-cy, Z-cz)-.036); lay(aa(q), '#aeb6bb', .10, .9, .42); q = ff(np.hypot(Y-cy, Z-cz)-.027); lay(aa(q), '#dfe9ee', .05, 0, .60); glow_(aa(q), '#fff6e4', .55)
    band = ff(poly([(-.2,.795),(.55,.800),(.87,.835),(.87,.890),(.50,.858),(0,.845)], Y, Z, .004)); lay(aa(band), '#07080a', .08, 0, .42); drl = ff(seg([(-.2,.832),(.50,.842),(.86,.873)], Y, Z, .013)); lay(aa(drl), '#f4fbff', .1); glow_(aa(drl), '#eaf6ff', 1.0)
    # bonnet shut lines
    gap = lambda d_: lay(aa(d_, .0016), '#050505', .9, 0, .0)
    gap(np.maximum(np.maximum(seg([(1.02,.80),(1.30,.785),(1.62,.735),(1.80,.66),(1.90,.40),(1.925,0)], X, Y, .0055), -big), np.where((Z > .86)&(X > 1.0), -big, big)))
    # glass
    k = V > .57; Vq = 1-.43*.5; iu = np.arange(W); xe, ye, ze = body((iu+.5)/W, np.full(W, .57+.43*.42)); Ye, Ze = ye[None].astype(np.float32), ze[None].astype(np.float32)
    dlo = poly([(.93,1.055),(.62,1.29),(.30,1.468),(-.10,1.505),(-1.02,1.485),(-1.33,1.425),(-1.455,1.22),(-1.40,1.085),(-.4,1.050)], X, Z); dlo = np.maximum(np.maximum(dlo, Z-(Ze-.030)), np.where(k, -big, big)); lay(aa(dlo-.020), '#0a0b0c', .30, 0, .46); lay(aa(dlo), '#05070a', .03, 0, .40)
    for a, b in (((-.255,1.02),(-.30,1.55)),((-1.10,1.02),(-1.20,1.52)),((.66,1.02),(.60,1.35))): lay(aa(np.maximum(dlo-.001, seg([a,b], X, Z, .055 if a[0] == -.255 else .020))), '#0b0c0e', .22, 0, .46)
    ws = np.maximum(np.maximum(poly([(.215,-1),(.215,1),(1.03,1),(1.03,-1)], X, Y), Y-(Ye-.030)), np.where(k, -big, big)); lay(aa(ws-.022), '#090a0b', .30, 0, .47); lay(aa(ws), '#06090c', .03, 0, .43); lay(aa(np.maximum(ws, .965-X)), '#0a0b0c', .75)
    pr = np.maximum(poly([(-1.02,-.50),(-1.02,.50),(.06,.50),(.06,-.50)], X, Y, .02), topf); lay(aa(pr), '#07090b', .04, 0, .45)
    rg = np.maximum(np.maximum(poly([(-.2,1.115),(.60,1.115),(.60,1.42),(0,1.44)], Y, Z, .012), Y-(Ye*0+.66-.35*(Z-1.1))), rear); lay(aa(rg-.020), '#0a0b0c', .30, 0, .46); lay(aa(rg), '#06080b', .04, 0, .42)
    # doors
    sd = lambda P, wd=.0052: np.maximum(seg(P, X, Z, wd), side)
    for P_ in ([(.93,1.02),(.955,.88),(.94,.62),(.90,.47),(.82,.40),(-1.0+.12,.40)],[(-.27,1.03),(-.275,.42),(-.27,.40)],[(-1.13,1.04),(-1.12,.90),(-1.02,.80),(-.90,.62),(-.86,.40)]): gap(sd(P_))
    for x_ in (-.02, -.90): h_ = np.maximum(poly([(x_-.105,.905),(x_+.105,.905),(x_+.105,.932),(x_-.105,.932)], X, Z, .004), side); gap(h_-.004); lay(aa(h_), '#000000', .22, 0, .56); paint_[:] = np.maximum(paint_, aa(h_))
    # rear: full-width lamp, bumper, hatch lines
    fr = lambda d_: np.maximum(d_, rearw); lb = fr(poly([(-.2,.925),(.60,.925),(.88,.895),(.88,1.005),(.60,.985),(0,.965)], Y, Z, .004)); lay(aa(lb-.006), '#0a0a0b', .2, 0, .44); lay(aa(lb), '#3a0605', .06, 0, .52); r_ = fr(seg([(-.2,.945),(.60,.955),(.86,.950)], Y, Z, .020)); lay(aa(r_), '#ff1c0c', .1); glow_(aa(r_), '#ff1206', 1.0)
    lay(aa(fr(np.maximum(Z-.50, -big))), '#1b1d1f', .62, 0, .42); lay(aa(fr(poly([(-.2,.25),(.40,.25),(.46,.33),(0,.33)], Y, Z))), '#a9adb0', .35, .8, .52); rf = fr(poly([(.60,.43),(.78,.44),(.78,.465),(.60,.455)], Y, Z)); lay(aa(rf), '#7a0c08', .12)
    lay(aa(fr(poly([(-.2,.62),(.29,.62),(.31,.80),(0,.80)], Y, Z, .012))), '#000000', .25, 0, .30); paint_[:] = np.maximum(paint_, aa(fr(poly([(-.2,.62),(.29,.62),(.31,.80),(0,.80)], Y, Z, .012)))); gap(fr(seg([(-.2,.515),(.55,.525),(.66,.60),(.70,.88)], Y, Z, .0055)))
    # shade and dust close to the ground, soft occlusion under the shoulder of the arches
    hgt = cv2.GaussianBlur(hgt, (0, 0), 1.1)
    sv = lambda p, a: (cv2.imwrite(p+'.t.png', a), os.replace(p+'.t.png', p)); sv(F_[0], (np.clip(col, 0, 1)*255).astype(np.uint8)[..., ::-1]); sv(F_[1], (np.clip(np.stack([metal, rough, paint_], -1), 0, 1)*255).astype(np.uint8)); sv(F_[2], (np.clip(hgt, 0, 1)*65535).astype(np.uint16)); sv(F_[3], (np.clip(emi, 0, 1)*255).astype(np.uint8)[..., ::-1]); return F_
def bodym(col, lamp, dust=.16):
    """two-layer car paint: flakes under clear lacquer, thin road dust low down"""
    def f():
        c_, p_, h_, e_ = _maps(); n = N('evb'); uv = n.coord('UV'); c = n.tex(c_, uv).outputs[0]; p = n.tex(p_, uv, False).outputs[0]; sp = n.add('SeparateColor'); n.l.new(p, sp.inputs[0]); pm, ro, me = sp.outputs[0], sp.outputs[1], sp.outputs[2]; o = n.coord('Object'); s = n.add('SeparateXYZ'); n.l.new(o, s.inputs[0])
        fl = n.noise(900, 1, .5, o); base = n.mix(n.math('MULTIPLY', fl, .22), srgb(col), tuple(min(1, x*1.5+.03) for x in srgb(col)[:3])+(1,)); d_ = n.math('MULTIPLY', n.math('MULTIPLY', n.ramp(n.math('ADD', s.outputs[2], n.math('MULTIPLY', n.noise(5, 6, .7, o), .35)), .45, .95, (1,1,1,1), (0,0,0,1)), n.ramp(n.noise(9, 6, .7, o), .3, .7)), dust)
        cc = n.mix(pm, c, base); cc = n.mix(d_, cc, srgb('#8d7a62')); met = n.math('MAXIMUM', me, n.math('MULTIPLY', pm, .38)); rr = n.math('ADD', n.mix(pm, ro, (.34,.34,.34,1)), n.math('MULTIPLY', d_, .5)); n.p(Base_Color=cc, Metallic=met, Roughness=rr, Coat_Weight=n.math('MULTIPLY', pm, n.math('SUBTRACT', 1, d_)), Coat_Roughness=.025, Coat_IOR=1.55)
        em = n.tex(e_, uv).outputs[0]; n.p(Emission_Color=em, Emission_Strength=.9+7*lamp); n.bump(n.tex(h_, uv, False).outputs[0], .9, .006); return quiet(n.m)
    return pmat(('evbody', col, lamp, dust), f)
def _wheel(parent, x, y, side):
    h = empty('wh', (x,y,RW), parent); R_, w = RW, .215; hw = w/2; TY = pmat(('tyr',), lambda: (lambda n: (n.p(Base_Color=n.mix(n.noise(9, 5, .7), srgb('#17181a'), srgb('#2b2927')), Roughness=.82), n.m)[1])(N('tyr'))); AL = simple('#b4b9be', .24, 1.0, name='alw'); DK = simple('#0d0e10', .22, coat=1, name='alk'); rr = .228
    revolve('t', [(rr,-hw*.86),(rr+.014,-hw*.98),(R_*.88,-hw*1.02),(R_*.955,-hw*.90),(R_*.992,-hw*.66),(R_,-hw*.3),(R_,hw*.3),(R_*.992,hw*.66),(R_*.955,hw*.90),(R_*.88,hw*1.02),(rr+.014,hw*.98),(rr,hw*.86)], TY, h, 72)
    for g in (-.055,-.018,.018,.055): revolve('tg', [(R_+.0008,g-.004),(R_-.004,g),(R_+.0008,g+.004)], simple('#050506', .9, name='grv'), h, 72)
    revolve('rm', [(rr+.004,side*hw*.86),(rr-.006,side*hw*.90),(rr-.014,side*hw*.80),(rr-.020,side*hw*.1),(rr-.020,-side*hw*.8)], AL, h, 72); revolve('bk', [(.001,-side*hw*.1),(rr-.018,-side*hw*.1)], simple('#08090a', .8, name='rbk'), h, 40); revolve('ds', [(.05,side*hw*.12),(.150,side*hw*.12),(.150,side*hw*.04),(.05,side*hw*.04)], simple('#7b7f83', .3, 1, name='dsc'), h, 48); box('cal', (.07,.05,.12), (.115,side*hw*.14,0), simple('#3a3d40', .5, .6, name='cal'), h, .01)
    yo, yi = side*hw*.78, side*hw*.52
    for i in range(5):
        a = i*2*PI/5+.3
        for q in (-1, 1):
            r0, r1 = .040, rr-.012; a0, a1 = a+q*.16, a+q*.235; wa0, wa1 = .30, .115; P_ = []
            for r_, ac, wd in ((r0,a0,wa0),(.12,a+q*.20,.15),(r1,a1,wa1)): P_.append([(r_*math.cos(ac-wd/2), r_*math.sin(ac-wd/2)), (r_*math.cos(ac+wd/2), r_*math.sin(ac+wd/2))])
            V = []; D_ = (.010, .002, .0); [V.extend([(p[0], yo-side*D_[k], p[1]) for p in pr]+[(p[0], yi-side*D_[k], p[1]) for p in pr]) for k, pr in enumerate(P_)]; Fc = [(0,1,3,2),(8,10,11,9)]; [Fc.extend([(4*k,4*k+4,4*k+5,4*k+1),(4*k+2,4*k+3,4*k+7,4*k+6),(4*k,4*k+2,4*k+6,4*k+4),(4*k+1,4*k+5,4*k+7,4*k+3)]) for k in (0,1)]; mesh('sp', V, Fc, AL if q > 0 or 1 else DK, h, False, .003)
        cyl('nt', (.052*math.cos(a+.6),yo-side*.022,.052*math.sin(a+.6)), (.052*math.cos(a+.6),yo-side*.006,.052*math.sin(a+.6)), .0085, steel_(.3), h, 6, .001)
    revolve('hb', [(.001,yo),(.030,yo-side*.001),(.036,yo-side*.008),(.055,yo-side*.014),(.062,yo-side*.030)], DK, h, 40); return h
def _mesh():
    """body with wheel arches cut out, as plain arrays"""
    def fn():
        nu, nv = 330, 190; u = np.linspace(0, 1, nu); u = np.unique(np.concatenate([u, np.linspace(0,.13,70), np.linspace(.87,1,70)])); v = np.unique(np.concatenate([np.linspace(0,1,nv), np.linspace(.08,.14,14), np.linspace(.50,.60,24)])); U, V_ = np.meshgrid(u, v, indexing='ij'); X, Y, Z = body(U, V_); a, b = U.shape
        M_ = simple('#111111', .5, name='bdt'); Vt = np.stack([X, Y, Z], -1).reshape(-1, 3); Vm = Vt*[1,-1,1]; i = np.arange(a*b).reshape(a, b); q = np.stack([i[:-1,:-1], i[1:,:-1], i[1:,1:], i[:-1,1:]], -1).reshape(-1, 4); Fc = np.concatenate([q, q[:, ::-1]+a*b]); uv = np.stack([U, V_], -1).reshape(-1, 2); uvl = np.concatenate([uv, uv])[Fc.ravel()]
        me = D().meshes.new('b'); me.from_pydata(np.concatenate([Vt, Vm]).tolist(), [], Fc.tolist()); me.uv_layers.new(name='uv').data.foreach_set('uv', uvl.astype(np.float32).ravel()); me.materials.append(M_); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = link(D().objects.new('b', me)); K = simple('#070708', .9, name='arch'); o.data.materials.append(K)
        for x in AX:
            for s in (-1, 1): c = cyl('cut', (x,s*.52,ZW+.012), (x,s*1.3,ZW+.012), RW+.062, K, None, 96, 0); m = o.modifiers.new('w', 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.material_mode = 'TRANSFER'; c['cut'] = 1
        C.view_layer.update(); ev_ = o.evaluated_get(C.evaluated_depsgraph_get()); m2 = ev_.to_mesh(); nvx = len(m2.vertices); P = np.empty(nvx*3, np.float32); m2.vertices.foreach_get('co', P); li = np.empty(len(m2.loops), np.int32); m2.loops.foreach_get('vertex_index', li); ls = np.empty(len(m2.polygons), np.int32); m2.polygons.foreach_get('loop_start', ls); mi = np.empty(len(m2.polygons), np.int32); m2.polygons.foreach_get('material_index', mi); u2 = np.empty(len(m2.loops)*2, np.float32); m2.uv_layers[0].data.foreach_get('uv', u2); nn = np.empty(len(m2.loops)*3, np.float32); m2.corner_normals.foreach_get('vector', nn)
        for q in [q for q in D().objects if q.get('cut')]+[o]: D().objects.remove(q, do_unlink=True)
        return P.reshape(-1, 3), li, ls, mi, u2
    return cached(('evbody', 9), fn)
_EV = {}
def _build(col, lamp, txt):
    e = empty('evp', (0,0,-500)); P, li, ls, mi, uv = _mesh(); me = D().meshes.new('evb'); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel()); me.loops.add(len(li)); me.loops.foreach_set('vertex_index', li); me.polygons.add(len(ls)); me.polygons.foreach_set('loop_start', ls); me.polygons.foreach_set('material_index', np.clip(mi, 0, 1)); me.polygons.foreach_set('use_smooth', mi == 0); me.uv_layers.new().data.foreach_set('uv', uv); me.materials.append(bodym(col, lamp)); me.materials.append(simple('#070708', .9, name='arch')); me.update(); me.validate(); o = link(D().objects.new('evb', me), e); o['nobake'] = 1; o['uvok'] = 1
    b = empty('evx', (0,0,0), e); PM = simple(col, .2, .35, coat=1, name='mir'+col); K = simple('#121315', .4, name='blkp')
    for s in (-1, 1):
        prism('mr', rrect(.21, .135, .05, 8), -.045, .045, PM, b, .022, (.70,s*1.005,1.075), (0,0,PI/2-s*.12), seg=4); prism('mg', rrect(.17, .10, .035, 8), -.002, .002, simple('#9fb4c0', .02, 1, name='mrg'), b, 0, (.652,s*1.002,1.075), (0,0,PI/2-s*.12)); tube('ma', [(.72,s*.86,1.035),(.715,s*.94,1.045)], .018, K, b); tube('rr', [(-1.20,s*.560,1.560),(-1.10,s*.565,1.598),(-.80,s*.565,1.618),(-.45,s*.565,1.624),(-.12,s*.560,1.614),(.04,s*.550,1.565)], .0135, simple('#a7abaf', .3, .9, name='rrl'), b, 4)
    prism('fin', [(-.10,0),(.09,0),(-.055,.07),(-.09,.07)], -.018, .018, PM, b, .008, (-1.18,0,1.585)); [tube('wp', [(1.02,y0,1.062),(.99,y0+.12,1.078),(.93,y0+.52,1.112)], .006, K, b, 2) for y0 in (-.52,.02)]
    # number plates, green for electric
    GP, X1, X2 = simple('#0f7a3c', .35, name='npg'), surfx(.1, .60)+.006, surfx(.1, .71, False)-.004
    for x, z, r in ((X1,.60,PI/2),(X2,.71,-PI/2)): box('np', (.010,.50,.112), (x,0,z), GP, b, .004); label(txt, .078, (x+math.copysign(.0062,x),0,z-.002), (PI/2,0,r), '#ffffff', b, fn='Anek-700.ttf')
    H_ = [_wheel(e, x, s*.785, s) for x in AX for s in (-1, 1)]; bake(e); return e, H_
def ev(loc=(0,0,0), rot=0, col='#e9ebec', kind='', lamp=0.0, txt='MH 12 EV 2026', port=0, steer=0):
    """returns (empty, wheel hubs). port = -1 or 1: charging flap open on that side of the nose"""
    k = (col, lamp)
    if k not in _EV: _EV[k] = _build(col, lamp, txt)
    e0, h0 = _EV[k]; e = empty('ev', loc, None, (0,0,rot)); hubs = []
    for c in e0.children_recursive:
        if c.type != 'MESH': continue
        n = c.copy(); link(n)
        if c.parent in h0: q = empty('wh', c.parent.location, e); q.rotation_euler = (0, .7*len(hubs), 0); n.parent = q; hubs.append(q)
        else: n.parent = e
        n.location = (0,0,0); n.matrix_parent_inverse.identity()
    if port: p = PORT(port); K = simple('#0c0d0f', .5, name='prt'); revolve('po', [(.001,-.012),(.052,-.012),(.056,.0),(.066,.004),(.068,-.002)], K, e, 40, (p[0]-.004,p[1],p[2]), (0,0,-PI/2)); prism('fl', rrect(.135,.135,.05,8), -.004, .004, simple(col, .2, .35, coat=1, name='mir'+col), e, .003, (p[0]+.055,p[1]+port*.105,p[2]), (0,0,PI/2+port*1.9*0+.25*port))
    return e, hubs
def surfx(y, z, front=True):
    """x of the body skin at (y, z) on the nose or the tail"""
    U, V = np.meshgrid(np.linspace(.87, 1, 400) if front else np.linspace(0, .13, 400), np.linspace(0, 1, 500)); X, Y, Z = body(U, V); return float(X.ravel()[np.argmin((Y-abs(y))**2+(Z-z)**2)])
def PORT(s): return (surfx(.36, .705), s*.36, .705)
def drivev(v, ks): return roll(v, ks, RW)

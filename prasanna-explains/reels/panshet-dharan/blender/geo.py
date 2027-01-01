"""real terrain of the Panshet valley in metres. origin = middle of the earth dam, z = 0 at the river bed (587 m above sea).
x runs along the dam (towards north-west), +y = lake side (upstream), -y = river side (downstream).
1961: the Varasgaon lake next door did not exist, its valley is opened again. Terrain: AWS terrain tiles; ground colour: Sentinel-2 cloudless 2016 by EOX (CC BY 4.0)."""
import sys, os; HB = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HB); sys.path.insert(1, HB+'/../../missing-link/blender'); sys.path.insert(1, HB+'/../../../kit')
import trees
from tunnels import *
from trees import grove, tree_real
from scipy.ndimage import map_coordinates, distance_transform_edt, gaussian_filter
import cv2
M0 = (73.61328, 18.37795); KX, KY = 105640.0, 110650.0; Z0 = 587.0
_A, _B = np.array([73.61136, 18.3797]), np.array([73.6152, 18.3762]); _d = (_A-_B)*np.array([KX, KY]); HALF = float(np.linalg.norm(_d))/2; EX = _d/np.linalg.norm(_d); EY = np.array([-EX[1], EX[0]])       # EX to NW; EY = EX turned left = SW = lake
CREST, FULL = 53.0, 49.0
def lonlat(x, y): e = np.asarray(x)*EX[0]+np.asarray(y)*EY[0]; n = np.asarray(x)*EX[1]+np.asarray(y)*EY[1]; return M0[0]+e/KX, M0[1]+n/KY
def xy(lon, lat): e, n = (lon-M0[0])*KX, (lat-M0[1])*KY; return e*EX[0]+n*EX[1], e*EY[0]+n*EY[1]
GV = 6
def _dem():
    z = np.load(PH+'geo_pan.npz'); h = z['h']; lo, la, lo1, la1 = z['box']; m = cv2.medianBlur(h, 5); h = np.where(np.abs(h-m) > 12, m, h); h = cv2.medianBlur(h.astype(np.float32), 3); H, W = h.shape; px = (lo1-lo)*KX/W
    lon = lo+(np.arange(W)+.5)/W*(lo1-lo); lat = la1-(np.arange(H)+.5)/H*(la1-la); LO, LA = np.meshgrid(lon, lat); X, Y = xy(LO, LA)
    im = cv2.resize(cv2.imread(PH+'geo_pan.jpg'), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); wat = (cv2.GaussianBlur(im, (0, 0), 1.2).max(-1) < 62)&(h > 612)&(h < 650); wat = cv2.morphologyEx(wat.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7)))
    nl, lab, st, _ = cv2.connectedComponentsWithStats(wat, connectivity=4); big = [i for i in range(1, nl) if st[i, 4] > 9000]; P = np.zeros((H, W), bool); V = np.zeros((H, W), bool)
    i0 = lab[np.unravel_index(np.argmin(np.hypot(X-0, Y-330)), h.shape)]
    for i in big:
        if i == i0: P |= lab == i
        else: V |= lab == i
    foot = (np.abs(X) < HALF+25)&(np.abs(Y-20) < 175); emb = foot|P; d = distance_transform_edt(emb)*px; h2 = h.copy()
    h2[P] = np.minimum(h[P], Z0+FULL+2)-np.minimum(58, d[P]*.30)            # lake bed
    # natural valley under the dam: cross profile between the two hill ends
    c = -35+.05*Y; r = np.abs(X-c)/(HALF+10); prof = Z0+1+58*np.clip((r-.16)/.84, 0, 1)**1.25; w = np.clip((200-np.abs(Y-20))/60, 0, 1)*np.clip((HALF+60-np.abs(X))/60, 0, 1); h2 = h2*(1-w)+np.where(Y < 60, prof, np.minimum(prof, h2+6))*w
    dv = distance_transform_edt(cv2.dilate(V.astype(np.uint8), np.ones((9, 9))) > 0)*px; h2 = np.where(dv > 0, np.minimum(h2, Z0+50)-np.minimum(44, dv*.24), h2)          # Varasgaon valley without its lake
    s = gaussian_filter(h2, 2.2); steep = np.clip((np.hypot(*np.gradient(s))/px-.10)/.25, 0, 1); h2 = s*(1-steep)+gaussian_filter(h2, 1.0)*steep
    col = im.copy(); hole = cv2.dilate((P|V).astype(np.uint8), np.ones((9, 9))); q = cv2.inpaint(cv2.resize(col, (W//4, H//4)).astype(np.uint8), cv2.resize(hole, (W//4, H//4), interpolation=cv2.INTER_NEAREST), 5, cv2.INPAINT_TELEA); big_ = np.roll(im, (210, 330), (0, 1)); okr = np.roll(hole, (210, 330), (0, 1)) == 0
    f = cv2.resize(q, (W, H)).astype(np.float32); f = np.where(okr[..., None], f*.35+big_*.65, f); a = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 3)[..., None]; col = col*(1-a)+f*a; return [(h2-Z0).astype(np.float32), col.astype(np.float32), np.array([lo, la, lo1, la1])]
def dem(): return cached(('dem', GV), _dem)
def _ij(x, y): lo, la, lo1, la1 = dem()[2]; H, W = dem()[0].shape; lon, lat = lonlat(x, y); return (la1-lat)/(la1-la)*H-.5, (lon-lo)/(lo1-lo)*W-.5
_S = {}
def th(x, y, detail=True):
    """ground height without the dam"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if 'c' not in _S: from scipy.ndimage import spline_filter; _S['c'] = spline_filter(dem()[0].astype(np.float64), 2)
    i, j = _ij(x, y); h = map_coordinates(_S['c'], [i, j], order=2, mode='nearest', prefilter=False)
    if detail: h = h+nz(x, y, 46, 5, 6)*2.2*np.clip((h-2)/14, .05, 1)+nz(x, y, 9, 3, 11)*.45
    return h
def colpng():
    """monsoon version of the satellite colour: green fields, dark forest, red soil"""
    p = f'{CACHE}/pancol{GV}.png'
    if not os.path.exists(p):
        c = dem()[1]; v = c.max(-1); red = np.clip((c[..., 2]-c[..., 1]+2)/22, 0, 1)[..., None]; dk = np.clip((92-v)/36, 0, 1)[..., None]; L = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (5, 3, 1)], np.float32); nn = cv2.GaussianBlur(np.random.default_rng(1).normal(size=v.shape).astype(np.float32), (0, 0), 7); nn = np.clip(.5+nn*9, 0, 1)[..., None]; gr = L('#7f9a48')*(1-nn)+L('#a5a65c')*nn; c2 = gr*(1-red)+L('#b08a5e')*red; c2 = c2*(1-dk)+L('#42592a')*dk; loc = v/(cv2.GaussianBlur(v, (0, 0), 14)+1); c = c2*np.clip(.35+.65*loc, .6, 1.6)[..., None]; c = cv2.resize(c, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); cv2.imwrite(p+'.%d.png' % os.getpid(), np.clip(c*255, 0, 255).astype(np.uint8)); os.replace(p+'.%d.png' % os.getpid(), p)
    return p
def suv(x, y): lo, la, lo1, la1 = dem()[2]; lon, lat = lonlat(x, y); return np.stack([(lon-lo)/(lo1-lo), (lat-la)/(la1-la)], -1)
def dark(x, y):
    """0..1 how much forest the satellite sees"""
    if 'f' not in _S: c = dem()[1]; v = cv2.GaussianBlur(c.max(-1), (0, 0), 1.0); g = c[..., 1]-c[..., 2]; _S['f'] = np.clip((g+6)/16, 0, 1)*np.clip((88-v)/34, 0, 1)
    i, j = _ij(x, y); return map_coordinates(_S['f'], [i, j], order=1, mode='nearest')
# ------------------------------------------------------------------ the earth dam as part of the height field
XE = HALF+40
def emb(y, crest=CREST, x=0.0):
    """cross section: 9 m road on top, 1:2.6 stone side to the lake, 1:2.2 earth side to the river with three steps"""
    y = np.asarray(y, float); up = crest-np.maximum(0, y-4.5)/2.6; dn = -y-4.5; b = np.interp(dn, [-20, 0, 26, 30.5, 56.5, 61, 87, 91.5, 130, 200], [crest, crest, crest-12, crest-12.2, crest-24.2, crest-24.4, crest-36.4, crest-36.6, crest-54, crest-90]); return np.where(y > 0, up, b)
def vsub(o, uv=None, **at):
    li = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', li)
    if uv is not None: lay = o.data.uv_layers.new(); lay.data.foreach_set('uv', uv.reshape(-1, 2)[li].astype(np.float32).ravel()); o['uvok'] = 1
    for k, v in at.items(): a = o.data.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.ascontiguousarray(v, np.float32).ravel())
    return o
UPD = []
def on_frame(f): UPD.append(f)
def _hook(sc, *_):
    t = T0[0]+(sc.frame_current-1)/30
    for f in UPD: f(t)
def hook():
    bpy.app.handlers.frame_change_pre.clear()
    if UPD: bpy.app.handlers.frame_change_pre.append(_hook)
def setco(o, V): o.data.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); o.data.update()
def setat(o, k, v): o.data.attributes[k].data.foreach_set('value', np.ascontiguousarray(v, np.float32).ravel())
def lin(n):
    for fc in fcurves(n.t):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def landm(wet=0.0, lush=1.0, rip=1.0, key=0, grassy=0.0):
    """satellite colour far away, photo-scanned grass, soil and rock near by; the dam itself: murum earth, stone pitching on the lake side"""
    def f():
        n = N('land'); g = n.add('NewGeometry'); s = n.add('SeparateXYZ'); n.l.new(g.outputs['Normal'], s.inputs[0]); p = n.add('SeparateXYZ'); n.l.new(g.outputs['Position'], p.inputs[0]); o = n.coord('Object'); A = lambda k: n.add('Attribute', attribute_name=k).outputs[2]; a, b, c_ = n.noise(.030, 7, .68, o), n.noise(.011, 6, .62, o), n.noise(.24, 5, .7, o); cd = n.add('CameraData').outputs['View Distance']; nearf = n.math('EXPONENT', n.math('DIVIDE', cd, -420.0))
        sat = n.tex(colpng(), n.coord('UV'), True).outputs[0]
        g1, _, gh = scan(n, 'leafy_grass', 9, '#c4d08a', .85, None, .95, 1.55); g2, _, _ = scan(n, 'sparse_grass', 15, '#cfd098', .9, None, .9, 1.7, False); g3, _, _ = scan(n, 'dirt_aerial_02', 33, '#c49a78', .9, None, .85, 1.15, False); G = n.mix(n.ramp(a, .46, .72), g1, g2); G = n.mix(n.math('MULTIPLY', n.ramp(b, .52, .68), .7/lush), G, g3)
        bw = n.add('RGBToBW'); n.l.new(G, bw.inputs[0]); lum = n.math('ADD', .45, n.math('MULTIPLY', bw.outputs[0], 2.3)); cc = n.add('CombineColor'); [n.set(cc.inputs[i], lum) for i in range(3)]; far = n.mix(1.0, sat, cc.outputs[0], 'MULTIPLY'); G = n.mix(n.math('SUBTRACT', 1.0, n.math('MULTIPLY', nearf, .55)), G, far)
        r1, _, rh = scan(n, 'cliff_side', 34, '#c9b096', .8, None, .65, .95); k = n.ramp(n.math('ADD', s.outputs[2], n.math('MULTIPLY', n.math('SUBTRACT', a, .5), .30)), .66, .80); c = n.mix(k, r1, G)
        # dam
        m1, _, mh = scan(n, 'brown_mud_03', 13, '#cdb39a', .9, None, .62, 1.55); m2, _, _ = scan(n, 'dirt_aerial_02', 47, '#a88f78', .9, None, .55, 1.25, False); E_ = n.mix(n.ramp(n.noise(.035, 7, .72, o), .40, .62), m1, m2); lay = n.ramp(n.noise(1.0, 4, .6, n.coord('Object', (.004,.004,.45))), .42, .62); E_ = n.mix(n.math('MULTIPLY', lay, .28), E_, srgb('#6a5443')); ru = n.ramp(n.noise(1.0, 6, .74, n.coord('Object', (.16,.012,.02))), .54, .72); E_ = n.mix(n.math('MULTIPLY', ru, .5), E_, srgb('#4c3c30')); gg = n.math('MULTIPLY', n.ramp(n.math('ADD', n.math('MULTIPLY', n.noise(.022, 7, .78, o), .7), n.math('MULTIPLY', n.noise(.35, 5, .7, o), .3)), .50, .66), .45); E_ = n.mix(gg, E_, n.mix(.55, g1, srgb('#5c5f38')))
        if grassy: E_ = n.mix(grassy, E_, n.mix(n.ramp(a, .42, .66), n.mix(.5, g1, srgb('#5d7434')), n.mix(.6, g1, srgb('#456128'))))
        st, _, sh = scan(n, 'rock_wall_02', 5, '#aba59a', .9, None, .35, 1.9); R_ = st
        rd, _, _ = scan(n, 'aerial_mud_1', 9, '#b58a68', .9, None, .8, 1.3)
        D_ = n.mix(A('rip'), E_, R_); D_ = n.mix(A('road'), D_, rd); c = n.mix(A('dam'), c, D_); mud, _, _ = scan(n, 'brown_mud_03', 12, '#a87d5c', .9, None, .9, 1.35); c = n.mix(A('mud'), c, mud)
        r = n.math('SUBTRACT', .93-.42*wet, n.math('MULTIPLY', A('mud'), .35)); n.p(Base_Color=n.mix(.28*wet, c, (.02,.02,.02,1)), Roughness=r, Specular_IOR_Level=.3+.2*wet); n.bump(n.mix(A('dam'), n.mix(k, rh, gh), n.mix(A('rip'), mh, sh)), .9, .6); return n.m
    return pmat(('land', wet, lush, key, grassy), f)
def ss1(v, a, b): t = np.clip((v-a)/(b-a), 0, 1); return t*t*(3-2*t)
def damattrs(X, Y, Z, E, rip=1.0, top=None):
    d = ss1(E-Z, -.6, .8); r = ss1(Y, 5.0, 6.5)*d*(1 if top is None else ss1(top+nz(X, Y, 40, 4, 3)*5-E, -.5, .5))*rip; rd = d*ss1(4.6-np.abs(Y), -.4, .5); be = sum(ss1(2.6-np.abs(-Y-4.5-q), -.8, 1.0) for q in (28.2, 58.7, 89.2)); return d, r, np.maximum(rd, d*be*.75)
SADDLE = xy(73.62055, 18.37235)      # spillway cut at the far end of the ridge
def ground(wet=0.0, lush=1.0, dam=True, rip=1.0, top=None, notch=None, sag=None, crest=CREST, step=3.0, R=560, forest_=1.0, seed=3, far=True, mud=None, shape=None, clear=None, bush=True, grassy=0.0, x0=None, leaf=('#33521c','#7f9a42')):
    """near mesh (step m), middle and far rings. notch(x, y, t) -> metres taken out of the dam, per frame. shape(X, Y, E) -> other dam surface (building site)"""
    m = landm(wet, lush, grassy=grassy); a = np.arange(-R, R+.1, step); X, Y = np.meshgrid(a if x0 is None else np.arange(x0, R+.1, step), a); Z, = cached(('gn', GV, step, R, x0), lambda: [th(X, Y).astype(np.float32)]); E = emb(Y, crest)-np.where(np.abs(X) < XE, 0, 999); E = E+nz(X, Y, 5, 3, 8)*.16*(np.abs(Y) > 5); E = shape(X, Y, E) if shape else E; E = E if dam else E*0-999; d, r, rd = damattrs(X, Y, Z, E, rip, top); T = np.maximum(Z, E); mu = np.zeros_like(X) if mud is None else mud(X, Y, T); o = vsub(gridm('near', X, Y, T, m), suv(X, Y), dam=d, rip=r, road=rd, mud=mu)
    if notch:
        def up(t, r=r, rd=rd, mu=mu, T=T, Z=Z, X=X, Y=Y, o=o): zc = notch(X, Y, t); T2 = np.minimum(T, np.maximum(Z-.5, zc)); q = T-T2; setco(o, np.stack([X, Y, T2], -1)); w = ss1(q, .3, 2.0); setat(o, 'rip', r*(1-w)); setat(o, 'road', rd*(1-w)); setat(o, 'mud', np.maximum(mu, w*.55))
        on_frame(up); up(T0[0])
    for nm, R0, R1, st in (('mid', R, 2400, 12.0),)+((('far', 2400, 6200, 40.0),) if far else ()):
        a = np.arange(-R1, R1+.1, st); X2, Y2 = np.meshgrid(a if x0 is None else np.arange(x0, R1+.1, st), a); Z2, = cached(('gf', GV, nm, R, x0), lambda: [th(X2, Y2).astype(np.float32)]); cx, cy = (X2[:-1,:-1]+X2[1:,1:])/2, (Y2[:-1,:-1]+Y2[1:,1:])/2; z = X2*0; vsub(gridm(nm, X2, Y2, Z2-(1.0 if nm == 'mid' else 4.0), m, ~((cx < R0-st*.6)&(cx > -R0+st*.6)&(np.abs(cy) < R0-st*.6))), suv(X2, Y2), dam=z, rip=z, road=z, mud=z)
    if forest_:
        def pts():
            r = np.random.default_rng(seed); n = 520000; x, y = r.uniform(-2300, 2300, n), r.uniform(-2300, 2300, n); k = r.uniform(0, 1, n) < .10+1.0*dark(x, y)*(1+nz(x, y, 70, 4, 21)); x, y = x[k], y[k]; h = th(x, y); e = 4.0; sl = np.hypot(th(x+e, y)-th(x-e, y), th(x, y+e)-th(x, y-e))/(2*e); lake = (y > 0)&(h < FULL+2.5)&(x > -1900); ok = ~lake&(sl < .9)&(h > 2.5)&~((np.abs(x) < XE)&(np.abs(y+10) < 130)); return np.stack([x, y, h-.3], 1)[ok].astype(np.float32), np.clip(r.lognormal(-.25, .33, ok.sum()), .3, 1.4).astype(np.float32)
        P, S = cached(('pts', GV, seed), pts); k = np.random.default_rng(1).uniform(0, 1, len(P)) < forest_*.55
        if clear is not None: k &= ~clear(P[:, 0], P[:, 1])
        if x0 is not None: k &= P[:, 0] > x0+5
        P, S = P[k], S[k]; C.scene['lf'] = 1; q = np.hypot(P[:, 0], P[:, 1]) < 560; grove(P[q], S[q], 'grN', 5, 9000, 2, *leaf); grove(P[~q], S[~q], 'grF', 4, 2600, 3, *leaf, ls=1.0)
        if bush:
            r = np.random.default_rng(9); n = 30000; x, y = r.uniform(-540, 540, n), r.uniform(-540, 540, n); h = th(x, y); kk = ~((y > -5)&(h < FULL+1.5))&(h > 2.2)&~((np.abs(x) < XE)&(np.abs(y+10) < 125))&(nz(x, y, 40, 4, 31)+.2 > r.uniform(0, .8, n))
            if clear is not None: kk &= ~clear(x, y)
            if x0 is not None: kk &= x > x0+2
            grove(np.stack([x, y, h-.15], 1)[kk], r.uniform(.10, .30, kk.sum()), 'shr', 3, 2000, 5, '#55692a', '#a3ac58', ls=1.35)
    return o

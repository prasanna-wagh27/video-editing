"""all shots of the reel. python3 shots.py <shot> still out.png "%.2,%.8" [w h spp] | python3 shots.py <shot> render <exr_dir> 720 1280 4 [first last step]"""
import json; from scenes import *
import scenes as Q, city; from tunnels import smoke
HERE = os.path.dirname(os.path.abspath(__file__)); S_ = json.load(open(HERE+'/shots.json')); CUTS = {k: tuple(v) for k, v in S_['cuts'].items()}; WD = json.load(open(HERE+'/../public/words.json'))
def tm(l, p, k=0): return [a for w, a, e, i in WD if i+1 == l and w.strip("'").startswith(p)][k]
FAST = {'s04','s18','s21','s22','s25','s33','s34','s35','s38','s42','s43','s46','s48','s51'}      # every frame rendered
P3 = lambda p, q, k: tuple(p[i]+(q[i]-p[i])*k for i in range(3))
def go(a, b, p0, t0, p1, t1, lens=26, f=16, haze=(26000, '#a8cfe4', .9, .7), clip=60000):
    """drone move with even speed; faces puffs to the camera"""
    HZ(*haze); C.scene['fc'] = 1; e = .6/(b-a); o = cam([(a-.6, P3(p0, p1, -e), P3(t0, t1, -e)), (b+.6, P3(p0, p1, 1+e), P3(t0, t1, 1+e))], lens, f)
    for x in (o, o.data): 
        try: linear(x)
        except Exception: pass
    far(clip); return o
def sg(tx, w, p, cp, col=AMBER, t=None, out=None, pitch=0.0): return sign([(x if isinstance(x, tuple) else (x, 1.0 if i == 0 else .62, WHITE if i == 0 else col, 'Anek-800.ttf' if i == 0 else 'Anek-500.ttf')) for i, x in enumerate(tx if isinstance(tx, list) else [tx])], w, p, yaw_to(p, cp), col, t=t, out=out, pitch=pitch)
def zkey(o, ks): b = o.location.z; keys(o, 'location', [(t, b+z) for t, z in ks], False, 2)
def lineto(name, P, r, m, t0=None, t1=None):
    """glowing line that draws itself"""
    o = tube(name, P, r, m, None, 2); o.visible_shadow = False
    if t0 is not None: c = o.data if hasattr(o.data, 'bevel_factor_end') else None
    if t0 is not None and c is not None: c.bevel_factor_end = 0; c.keyframe_insert('bevel_factor_end', frame=F(t0)); c.bevel_factor_end = 1; c.keyframe_insert('bevel_factor_end', frame=F(t1))
    elif t0 is not None: vis(o, [(t0-30, False), (t0+.05, True)])
    return o
storm = lambda k=1.1, e=1.1, g=.45: world('kloofendal_overcast_puresky', rot=40, k=k, sat=1.25, sun=(48, 220), e=e, col='#dfe8f0', grad=(g, '#9fb4c4', '#8fa7ba', '#6e8aa3', '#46617c'))
dayw = lambda: world('kloofendal_48d_partly_cloudy_puresky', rot=250, k=.85, sat=1.4, sun=(34, 235), e=7.5, col='#fff0d8', grad=(.35, '#cfe6f2', '#cfe6f2', '#58b2e6', '#1767ae'))
def lights_off(): city.LIT[0] = 0.0; Q.LG[0] = 0.0
# ------------------------------------------------------------------ today
def farland(z0=2.0):
    d = np.load(GEO+'far.npz'); XX, YY = np.meshgrid(d['x'], d['y']); z = cv2.GaussianBlur(d['z'].astype(float), (0,0), 1.3); kp = (YY > 8150)|(XX > 5600); z = np.where(z < 3.2, -12, z+z0); gridm('farl', XX, YY, z, terrain_mat(1.0, 220, 160, '#c8ee78'), kp[:-1,:-1])
def oldmask():
    """1 where today's land was sea or mud on the 1843 map"""
    L, e, r = land_old(); G = load('ground'); xx, yy = np.meshgrid(e[0]+(np.arange(L.shape[1])+.5)*r, e[3]-(np.arange(L.shape[0])+.5)*r); w = samp(G['water'], G['ext'], xx, yy); m = ((L < 128)&(w < 128)&(yy < 10000)&(xx < 6500)).astype(np.uint8)*255; m[(yy > 8200)|((xx > 4600)&(yy > 3500))] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((13,13), np.uint8)); return cv2.GaussianBlur(m, (0,0), 4), e
def ghost(col='#0468c8', em=.22, op=.80, step=14.0, name='ghost', foam_=True):
    """the sea in its old place, over today's city"""
    m, e = oldmask(); X, Y = np.meshgrid(np.arange(e[0], e[1], step), np.arange(e[2], 9000, step)); v = samp(m, e, X, Y); k = v > 128
    def f(): n = N('ghost'); n.p(Base_Color=srgb(col), Roughness=.3, Specular_IOR_Level=.25, Emission_Color=srgb(col), Emission_Strength=em, Alpha=op); n.bump(n.noise(.03, 6, .6, n.coord('Object')), .5, 6); return quiet(n.m)
    o = gridm(name, X, Y, X*0, pmat((name, col), f), k[:-1,:-1]&k[1:,1:]&k[1:,:-1]&k[:-1,1:]); o.visible_shadow = False; return o
VIV = ['#f6ead0','#f0c98c','#e8a87c','#f3efe6','#d98a63','#cfe0dc','#8fc1c4','#f2d27a','#e9b7a6','#c7d3a4','#fbf6ea','#b9cbe2']
def today(a, b, ext, cx=None, rise=True, wd=dayw, r=1.0, trees=200000, cars=True, seed=3, seac=('#04606e','#0f8a86')):
    lights_off(); city.PAINT_ = VIV; wd(); full = ext[1]-ext[0] > 6000; full and farland(); trees = trees*2 if full else trees; S, Rd, Gr, B, lines = ground_today(ext, r, 'td%d' % int(ext[0]+7*ext[2]), 6.0 if ext[1]-ext[0] > 6000 else 3.5); q = np.random.default_rng(seed)
    buildings(ext, cx=cx, rise=(lambda x_, y_: .0 if y_ < -2400 else .035 if y_ < -1200 else .07) if rise else None); sea((a, b), *seac, 1.5, mud=.6, rough=.10); surf(B, ext, w=22, S=S, k=1.2, step=7.0); tint_sea((.2, .85, 1.0), .10)
    im = np.zeros((int((ext[3]-ext[2])/2), int((ext[1]-ext[0])/2)), np.uint8)
    for Q_, *_ in pickle.load(open(GEO+'bld.pkl', 'rb')):
        if ext[0] < Q_[0,0] < ext[1] and ext[2] < Q_[0,1] < ext[3]: cv2.fillPoly(im, [np.round(np.stack([(Q_[:,0]-ext[0])/2, (ext[3]-Q_[:,1])/2], 1)).astype(np.int32)], 255)
    x, y = q.uniform(ext[0], ext[1], trees), q.uniform(ext[2], ext[3], trees); s = S(x, y); hl = ridge(x, y, MAL_, 58, 210); p = np.where(hl > 14, .7, np.where(Gr(x, y) > 128, .14, .34)); k = (s > 14)&(Rd(x, y) < 40)&(q.random(trees) < p)&(samp(cv2.dilate(im, np.ones((3,3))), ext, x, y) < 60); forest(np.c_[x, y, 3.2+hl*np.clip(s/60, 0, 1)][k], q.uniform(.8, 1.4, k.sum())*(1.7 if full else 1), 'park', leaves=900, a='#16431a', b='#3f7d2a')
    if cars:
        TP = traffic_protos(0.0); A, B_, H, dt = [], [], [], b-a
        for kc, stp in (('trunk', 17), ('primary', 17), ('secondary', 22)):
            for Q_ in lines[kc]:
                if len(Q_) < 2: continue
                for off_ in (-3.4,): x, y, an = along(Q_, stp, off_, 5, q); v = 9*dt; A.append(np.c_[x-np.cos(an)*v/2, y-np.sin(an)*v/2, x*0+3.45]); B_.append(np.c_[x+np.cos(an)*v/2, y+np.sin(an)*v/2, x*0+3.45]); H.append(an)
        A, B_, H = map(np.concatenate, (A, B_, H)); k = (S(A[:,0], A[:,1]) > 4)&(S(B_[:,0], B_[:,1]) > 4)&(A[:,0] > ext[0])&(A[:,0] < ext[1])&(A[:,1] > ext[2])&(A[:,1] < ext[3]); movers('cars', TP, A[k], B_[k], H[k], q.choice(9, k.sum(), p=[.14,.19,.15,.13,.08,.15,.07,.07,.02]), a, b)
    return S, lines
VLP = [(-1400,353),(-1253,600),(-1080,833),(-1067,1033),(-1167,1333),(-1187,1667),(-1100,2033)]
WEST = (-2700, 1900, -1100, 3600); FULL = (-3400, 4200, -6200, 8200)
# ------------------------------------------------------------------ islands extras
def fill(I, mid=False, step=16.0):
    """new land between the islands; rises out of the water by its z"""
    e = I['e']; G = load('ground'); X, Y, s = I['X'], I['Y'], I['s']; w = cv2.GaussianBlur(G['water'], (0,0), 6); t = (samp(w, G['ext'], X, Y) < 128)&(Y < 9900)&(X < 5200); g = (s < 20)&t
    if mid: g &= (X > ll(0,72.8095)[0])&(X < ll(0,72.8395)[0])&(Y > ll(18.9540,0)[1])&(Y < ll(19.022,0)[1])
    g = cv2.morphologyEx(g.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5,5), np.uint8)); d = cv2.distanceTransform(g, cv2.DIST_L2, 5)*step; Z = np.interp(d, [0, 40, 160], [-3, 1.4, 3.6])+nz(X, Y, 500, 5, 77)*1.2; k = cv2.dilate(g, np.ones((5,5), np.uint8)) > 0
    return gridm('fill', X, Y, Z, pmat(('oldg',), I['gm']), k[:-1,:-1]&k[1:,1:])
def causeway(p0, p1, t0, d=1.1, w=95, z=16):
    p0, p1 = np.array(p0), np.array(p1); L = np.linalg.norm(p1-p0); an = math.atan2(*(p1-p0)[::-1]); e = empty('cwy', (p0[0],p0[1],0), None, (0,0,an)); mk = pbrm('medieval_blocks_05', 60, '#d9b98a', 1, .6, 3, .8, 1.3)
    prism('cw', [(-w*.75,-8),(w*.75,-8),(w*.5,z),(-w*.5,z)], -L, 0, mk, e, 3, (0,0,0), (0,0,PI/2)); box('rd', (L,w*.62,1.5), (L/2,0,z+.8), simple('#ffcf7a', .7, name='cwr', emit='#ffb32a', es=.35), e, 0); keys(e, 'scale', [(t0, (.001,1,1)), (t0+d, (1,1,1))]); return e
def water_arrow(P, w, t0, d=1.0, col='#37c4ff', z=26):
    """flat arrow on the water, follows a path"""
    P = np.array(P, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, u[-1], 40); Q_ = np.stack([np.interp(t, u, P[:,0]), np.interp(t, u, P[:,1])], 1); Q_ = np.stack([cv2.GaussianBlur(Q_[:, i:i+1], (1,0), sigmaX=1, sigmaY=4, borderType=cv2.BORDER_REPLICATE)[:,0] if False else np.convolve(np.pad(Q_[:,i], 4, mode='edge'), np.ones(9)/9, 'valid') for i in (0,1)], 1)
    dd = np.gradient(Q_, axis=0); dd /= np.linalg.norm(dd, axis=1, keepdims=True); nn = np.stack([-dd[:,1], dd[:,0]], 1); ww = np.r_[np.linspace(.5, 1, 30)*w/2, np.linspace(1.9, 0.02, 10)*w/2]; V = np.r_[np.c_[Q_+nn*ww[:,None], np.full(40, z)], np.c_[Q_-nn*ww[:,None], np.full(40, z)]]; m = quiet(emis('#0a9cff', .62)); m.name = 'sgarr'
    O = []
    for i in range(39): o = mesh('se', V[[i, 40+i, 41+i, i+1]], [(0,1,2,3)], m, None, False); vis(o, [(t0-30, False), (t0+d*i/39, True)]); O.append(o)
    return O
BR = ((-1800,-60), (-1290,1450))      # the Great Breach: Mahalaxmi end, Worli end
NEARW = lambda: world('kloofendal_48d_partly_cloudy_puresky', rot=200, k=.75, sat=1.5, sun=(30, 258), e=8.5, col='#ffdcae')
IH = (420000, '#8fc0e0', .9, .8)
# ------------------------------------------------------------------ mudflat between two islands
def mudset(a, b, tide=None, crown_=False):
    world('kloofendal_48d_partly_cloudy_puresky', rot=120, k=.8, sat=1.4, sun=(34, 110), e=8.0, col='#ffd9a4', grad=(.35, '#ffe0b0', '#ffe0b0', '#6bbbe6', '#1f74b8')); q = np.random.default_rng(9)
    def h(x, y): d = np.hypot(x-.9*np.sin(y/6.0), 0); return nz(x, y, 26, 5, 3)*.34+nz(x, y, 5, 4, 4)*.07+nz(x, y, 1.1, 3, 6)*.018+np.clip((y-150)/60, 0, 1)*4+np.clip((np.abs(x)-70)/60, 0, 1)*2.5-.02
    def mm():
        n = N('tmud'); M = n.math; sp = n.add('SeparateXYZ'); n.l.new(n.add('NewGeometry').outputs['Position'], sp.inputs[0]); c, _, hh = scan(n, 'brown_mud_03', 3.2, '#b08058', 1, None, .9, 1.35); c2, _, _ = scan(n, 'coast_sand_rocks_02', 4.5, '#9a6f4c', 1, None, .9, 1.05); c = n.mix(n.ramp(n.noise(.35, 5, .65), .42, .62), c, c2); g, _, _ = scan(n, 'leafy_grass', 4, '#86b04a', 1, None, 1.1, .9); c = n.mix(n.rg(M('ADD', sp.outputs[2], M('MULTIPLY', n.noise(.3, 4), .8)), 1.0, 1.7), c, g); wet = n.rg(sp.outputs[2], -.25, .25); n.p(Base_Color=n.mix(wet, n.mix(.4, c, srgb('#3a2a1e')), c), Roughness=M('ADD', .16, M('MULTIPLY', wet, .55)), Specular_IOR_Level=.5); n.bump(hh, .7, .05); return n.m
    m = pmat(('tmud',), mm); X, Y = np.meshgrid(np.arange(-160, 160, .8), np.arange(-14, 300, .8)); Z = h(X, Y); K = (np.abs(X) < 6)&(Y < 34); Z[K] -= .25; gridm('mud', X, Y, Z, m)
    X, Y = np.meshgrid(np.arange(-7, 7.01, .035), np.arange(-9, 35, .035)); Z = h(X, Y)
    yy = np.arange(-8, 34, .62)
    for i, y in enumerate(yy):      # footprints pressed into the mud: heel, ball, toes
        for tr, (ox, ph) in enumerate(((0, 0), (1.5, .3))):
            y1 = y+ph; x1 = ox+.9*math.sin(y1/6.0)+(.13 if i % 2 else -.13); s_ = 1 if i % 2 else -1; j0, j1 = int((y1-.35+9)/.035), int((y1+.4+9)/.035); i0, i1 = int((x1-.3+7)/.035), int((x1+.3+7)/.035)
            if j0 < 0 or j1 >= Z.shape[0]: continue
            u, v = X[j0:j1, i0:i1]-x1, Y[j0:j1, i0:i1]-y1; el = lambda cx, cy, rx, ry: np.exp(-(((u-cx)/rx)**2+((v-cy)/ry)**2)**2); d = np.maximum.reduce([el(0, -.10, .05, .07), el(.0, .07, .065, .075)]+[el(s_*(-.055+.028*k), .165-.012*k, .015, .02) for k in range(5)]+[.6*el(s_*.02, -.01, .04, .09)]); Z[j0:j1, i0:i1] += -.055*d+.016*np.clip(el(0, 0, .13, .24)-d, 0, 1)
    gridm('mudn', X, Y, Z, m)
    n = N('tide'); mw = sea_nodes(n, (a, b), '#1b6f7c', '#3a8f8c', .22, .04, .7); w = mesh('seaT', [(-900,-60,0),(900,-60,0),(900,900,0),(-900,900,0)], [(0,1,2,3)], mw, None, False); w.location.z = -.17
    if tide: keys(w, 'location', [(t, z) for t, z in tide], False, 2)
    n_ = 9000; x, y = q.uniform(-158, 158, n_), q.uniform(100, 298, n_); zz = h(x, y); k = zz > 1.7; Pn = np.c_[x, y, zz-.05][k]; hh = q.random(len(Pn)) < .16; scatter('pl', [palm(i, 10+i) for i in range(5)], Pn[hh], q.uniform(.8, 1.2, hh.sum())); forest(Pn[~hh], q.uniform(.25, .8, (~hh).sum()), 'sh', leaves=2500, a='#1f5516', b='#5f9a2c')
    x, y = q.uniform(-60, 60, 500), q.uniform(6, 150, 500); k = np.abs(x-1) > 5; scatter('rk', [phm('namaqualand_boulder_02', .05, size=.35), phm('namaqualand_boulder_03', .05, size=.3)], np.c_[x, y, h(x, y)-.05][k], q.uniform(.2, .9, k.sum()))
    return h, w
gold = lambda: pbrm('metal_plate', .5, '#ffc63a', 1, .15, None, 1.0, 1.0) if False else simple('#ffb51c', .30, .85, name='goldm', bump=.03, emit='#ff9a10', es=.07)
def crown(loc, s=1.0, rot=(0,0,0)):
    e = empty('crown', loc, None, rot); g = gold(); n = 64; V, Fc = [], []
    for i in range(n):
        t = 2*PI*i/n; up = .42+.34*abs(math.cos(4*t))**2.2
        for r_, z in ((.50,0),(.56,.16),(.60,up),(.555,up),(.515,.16),(.46,0)): V.append((r_*math.cos(t)*s, r_*math.sin(t)*s, z*s))
    for i in range(n): j = (i+1) % n; Fc += [(i*6+k, j*6+k, j*6+(k+1) % 6, i*6+(k+1) % 6) for k in range(6)]
    mesh('cr', V, Fc, g, e); [revolve('rg', [((.56+.03*math.cos(q))*s, (z+.03*math.sin(q))*s) for q in np.linspace(0, 6.28, 9)], g, e, 64, axis='Z') for z in (.05, .19)]
    for i in range(8):
        t = 2*PI*i/8; c = ('#c4142c','#1550c4')[i % 2]; o = mesh('jw', *[list(map(tuple, ico(2)[0]*np.array([.055,.055,.06])*s)), ico(2)[1]], simple(c, .05, coat=1, name='jewel'), e); o.location = (.585*math.cos(t)*s, .585*math.sin(t)*s, .12*s); o = mesh('bl', list(map(tuple, ico(2)[0]*.065*s)), ico(2)[1], g, e); o.location = (.60*math.cos(t)*s, .60*math.sin(t)*s, .80*s)
    return e
# ------------------------------------------------------------------ writing table
def mapsheet(name, plan=False):
    """old-style chart of the seven islands drawn from the 1843 outline"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    p = f'{IMG}{name}.png'; L, e, r = land_old(); H0 = int((e[3]-9300)/r); L = L[H0:int((e[3]+8600)/r), int((-4600-e[0])/r):int((4600-e[0])/r)]; W, H = 1400, int(1400*L.shape[0]/L.shape[1]); m = cv2.resize(L, (W, H), interpolation=cv2.INTER_AREA); q = np.random.default_rng(3)
    pap = np.ones((H, W, 3), np.float32)*np.array([232, 209, 160], np.float32); g = sum(cv2.resize(q.normal(size=(int(H/s)+2, int(W/s)+2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)*k for s, k in ((200,9),(60,5),(9,2.5),(2,1.5))); pap += g[..., None]*np.array([1,1.1,1.3]); yy, xx = np.mgrid[0:H, 0:W]; ed = np.minimum(np.minimum(xx, W-xx), np.minimum(yy, H-yy)); pap -= (np.exp(-ed/45.0)*60)[..., None]*np.array([.7,1,1.2])
    d = sdf(m > 127, 1.0); ink = np.array([74, 44, 20], np.float32)
    for k in range(1, 6): a_ = np.exp(-((d+k*k*2.6+k*4)/1.1)**2)*(.95-.13*k); pap = pap*(1-a_[..., None])+np.array([46,96,120])*a_[..., None]
    a_ = np.clip(d/8, 0, 1)*.72; pap = pap*(1-a_[..., None])+np.array([122,146,58])*a_[..., None]; a_ = np.exp(-(d/1.9)**2); pap = pap*(1-a_[..., None])+ink*a_[..., None]
    im = Image.fromarray(np.clip(pap, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im); FD_ = HERE+'/../../../kit/fonts/'; Fn = lambda s: ImageFont.truetype(FD_+'Anek-700.ttf', s, layout_engine=ImageFont.Layout.RAQM); px = lambda x, y: ((x+4600)/9200*W, (9300-y)/17900*H); I_ = (74,44,20)
    dr.rectangle((38,38,W-38,H-38), outline=I_, width=5); dr.rectangle((52,52,W-52,H-52), outline=I_, width=2)
    if not plan:
        for t, la, lo, dx, w in NM: x, y = px(*ll(la, lo)); dr.text((x+(150 if t != 'वरळी' else -150), y), t, font=Fn(54), fill=I_, anchor='mm')
    dr.text((W*.74, H*.93), 'मुंबई बेटं', font=Fn(92), fill=I_, anchor='mm'); cx, cy, R_ = W*.17, H*.80, 105
    for k in range(16): t = k*PI/8; l_ = R_*(1 if k % 4 == 0 else .7 if k % 2 == 0 else .45); dr.polygon([(cx+l_*math.sin(t), cy-l_*math.cos(t)), (cx+13*math.sin(t+1.2), cy-13*math.cos(t+1.2)), (cx+13*math.sin(t-1.2), cy-13*math.cos(t-1.2))], fill=I_ if k % 2 == 0 else (150,60,30))
    dr.ellipse((cx-R_*.6,cy-R_*.6,cx+R_*.6,cy+R_*.6), outline=I_, width=3); im.save(p); return p, W/H, (lambda x, y: ((x+4600)/9200-.5, .5-(9300-y)/17900))
def paperm(png):
    def f(): n = N('paper'); c = n.tex(png, n.coord('UV')).outputs[0]; n.p(Base_Color=c, Roughness=.85, Specular_IOR_Level=.2); n.bump(n.noise(16, 6, .7), .25, .004); return n.m
    return pmat(('paper', png), f)
def sheet(png, w, h, loc, yaw=0.0, curl=.05, z=.004):
    u, v = np.meshgrid(np.linspace(-.5, .5, 60), np.linspace(-.5, .5, 80)); Z = z+curl*(np.clip(np.abs(u)*2-.78, 0, 1)*4.5)**2*.55+curl*.4*(np.clip(np.abs(v)*2-.85, 0, 1)*6)**2*.4+.003*nz(u*4, v*4, 1, 3, 2); V = np.stack([u*w, v*h, Z], -1).reshape(-1, 3); i = np.arange(79)[:, None]*60+np.arange(59); i = i.ravel(); Fc = np.c_[i, i+1, i+61, i+60]; U = np.stack([u+.5, v+.5], -1).reshape(-1, 2)[Fc.ravel()]
    o = raw('sheet', V, Fc, paperm(png), U, None, True); o.location = loc; o.rotation_euler = (0,0,yaw); return o
def deskset(a, b, warm=1.0):
    """real units: metres. dark wood table, brass, candles, window light"""
    world('evening_road_01_puresky', rot=60, k=.9, sat=1.2, sun=(32, 235), e=5.0, col='#ffd9a6', ang=2.0); box('tbl', (3.4,2.4,.09), (0,0,-.046), pbrm('wood_table_worn', 1.1, '#b0683a', 1, .5, .003, 1.0, .9, .45), None, .01); box('wl', (9,.2,5), (0,3.2,1.2), pbrm('peeling_painted_wall', 2.4, '#3f9a92', 1, .5, .01, 1.0, 1.5), None, 0); box('fl', (9,9,.1), (0,0,-1.0), pbrm('wood_table_worn', 2, '#5a3a24'), None, 0)
    for x, y in ((-.86,.62),(.92,.70)):
        g = gold(); revolve('cs', [(.0,0),(.075,0),(.078,.012),(.02,.03),(.013,.10),(.022,.12),(.013,.14),(.03,.17),(.034,.185),(.0,.186)], g, None, 40, (x,y,0), axis='Z'); cyl('cd', (x,y,.18), (x,y,.36), .016, simple('#f3e6c8', .5, name='wax'), None, 20, .003); o = mesh('flm', [tuple(p*np.array([.012,.012,.034])) for p in ico(2)[0]], ico(2)[1], quiet(emis('#ffb347', 30)), None); o.location = (x,y,.40); light('POINT', (x,y-.02,.43), 9*warm, '#ff9a40', .03)
    area((-1.6,-1.0,2.0), 95, '#ffe9cd', 1.4, (0,0,0))
def quill(loc, yaw):
    e = empty('ql', loc, None, (0,0,yaw)); w = simple('#f4f1ea', .6, name='quill'); P = [(0,0,.004),(.08,.0,.03),(.18,.0,.055),(.30,.01,.06)]; tube('qs', P, .0022, w, e, 2); V, Fc = [], []
    for i, t in enumerate(np.linspace(.3, 1, 26)): x = .30*t; z = .062*math.sin(t*1.5); ww = .030*math.sin(PI*min(1, (t-.28)/.74))**.6; V += [(x-.02,-ww,z+.004),(x,0,z),(x-.02,ww*.7,z+.004)]
    for i in range(25): Fc += [(3*i,3*i+1,3*i+4,3*i+3),(3*i+1,3*i+2,3*i+5,3*i+4)]
    mesh('qf', V, Fc, w, e, False)
def coins(P, a, r=.036, h=.007):
    """P = [(x, y, z, t)], each falls onto its place"""
    g = gold(); c0 = revolve('coin', [(0,0),(r,0),(r,h),(r*.86,h),(r*.84,h*.78),(0,h*.78)], g, None, 48, axis='Z', loc=(0,0,-90)); crown_ = None
    for i, (x, y, z, t) in enumerate(P): o = c0.copy(); link(o); keys(o, 'location', [(t, (x,y,z+.55)), (t+.22, (x,y,z)), (t+.27, (x,y,z+.018)), (t+.33, (x,y,z))]); keys(o, 'rotation_euler', [(t, (.9,.4,i*1.3)), (t+.22, (.05,0,i*1.3+.6)), (t+.33, (0,0,i*1.3+.7))]); vis(o, [(a-30, False), (t, True)])
def seal(loc, r=.045): m = simple('#b0101c', .3, coat=.6, name='wax2', bump=.1); revolve('sl', [(0,0),(r*1.02,0),(r,.007),(r*.8,.011),(r*.7,.007),(0,.007)], m, None, 40, loc, axis='Z'); revolve('sl2', [(0,0),(r*.35,.0),(r*.3,.004),(0,.005)], m, None, 6, (loc[0],loc[1],loc[2]+.007), axis='Z')
def ring(loc, r=.03):
    g = gold(); revolve('rn', [(r+.004*math.cos(q), .004*math.sin(q)) for q in np.linspace(0, 6.28, 13)], g, None, 48, loc, (PI/2-.12,0,.5), axis='Z'); o = mesh('dm', [tuple(p*np.array([.011,.011,.010])) for p in ico(1)[0]], ico(1)[1], simple('#dff4ff', .02, coat=1, name='diam', emit='#bfe8ff', es=.4), None, False); o.location = (loc[0],loc[1],loc[2]+r+.006)
def chest(loc, yaw):
    e = empty('ch', loc, None, (0,0,yaw)); w = pbrm('wood_table_worn', .6, '#8a4a22', 1, .5, .003, 1, .9); g = gold(); box('c1', (.42,.26,.18), (0,0,.09), w, e, .01); [box('b1', (.028,.268,.186), (x,0,.092), g, e, .003) for x in (-.15,.15)]; pr = [(-.13,0),(.13,0)]+[(.13*math.cos(t), .11*math.sin(t)) for t in np.linspace(0, PI, 14)]; l = prism('ld', pr[2:], -.21, .21, w, e, .006, (0,.13,.185), (-1.15,0,PI/2)); q = np.random.default_rng(2); c0 = revolve('cn', [(0,0),(.022,0),(.022,.004),(0,.004)], g, None, 24, axis='Z', loc=(0,0,-90))
    for i in range(150): o = c0.copy(); link(o, e); x, y = q.uniform(-.17, .17), q.uniform(-.10, .10); o.location = (x, y, .175+.035*math.cos(x*8)*math.cos(y*12)+q.uniform(0, .01)); o.rotation_euler = (q.normal(0, .35), q.normal(0, .35), 0)
    return e
def letter(name, lines, stamp=None):
    from PIL import Image, ImageDraw, ImageFont
    p = f'{IMG}{name}.png'; W, H = 1000, 1350; q = np.random.default_rng(5); g = sum(cv2.resize(q.normal(size=(int(H/s)+2, int(W/s)+2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)*k for s, k in ((200,8),(50,4),(3,2))); im = np.clip(np.array([238,219,176], np.float32)+g[..., None], 0, 255); im = Image.fromarray(im.astype(np.uint8)); d = ImageDraw.Draw(im); FD_ = HERE+'/../../../kit/fonts/'; Fn = lambda s, w=700: ImageFont.truetype(FD_+f'Anek-{w}.ttf', s, layout_engine=ImageFont.Layout.RAQM)
    for t, s, y, c in lines: d.text((W/2, y), t, font=Fn(s), fill=c, anchor='mm')
    for i in range(9):
        x = 110; y = 620+i*62
        while x < 880: l_ = q.integers(30, 110); pts = [(x+k*6, y+9*math.sin(k*1.7+i)+q.normal(0, 2)) for k in range(int(l_/6))]; d.line(pts, fill=(80,52,30), width=4, joint='curve'); x += l_+24
    im.save(p); return p
def stampdown(txt, loc, yaw, t, w=.44):
    from PIL import Image, ImageDraw, ImageFont
    p = f'{IMG}st_{abs(hash(txt)) % 9999}.png'; im = Image.new('RGBA', (900, 330)); d = ImageDraw.Draw(im); f = ImageFont.truetype(HERE+'/../../../kit/fonts/Anek-800.ttf', 190, layout_engine=ImageFont.Layout.RAQM); d.rounded_rectangle((14,14,886,316), 40, outline=(200,16,24,255), width=20); d.text((450,178), txt, font=f, fill=(200,16,24,255), anchor='mm'); im.save(p); o = pic(p, w, w*.367, loc, (0,0,yaw), None, .25, .8); vis(o, [(t-30, False), (t, True)]); pop(o, t, .2, 1)
    e = empty('sth', (loc[0],loc[1],loc[2])); wd = simple('#5b2d14', .35, coat=.6, name='sthw'); box('sb1', (w,w*.36,.05), (0,0,.03), wd, e, .008); revolve('sh', [(0,.05),(.05,.05),(.03,.10),(.026,.18),(.05,.23),(.045,.28),(0,.295)], wd, e, 32, axis='Z'); e.rotation_euler = (0,0,yaw); x, y, z = loc; keys(e, 'location', [(t-.35, (x+.1,y-.05,z+.75)), (t, (x,y,z)), (t+.09, (x,y,z)), (t+.45, (x+.25,y-.2,z+.8)), (t+.5, (x,y,z+50))])
# ------------------------------------------------------------------ boxes with real facades
def blocks_(B, name='bld'):
    """B = [(x, y, w, d, h, z, colour)] -> houses with windows, balconies, slabs and roof"""
    V, Fc, U, Cc, RV, RF, RC, SV, SF, SC = [], [], [], [], [], [], [], [], [], []; q = np.random.default_rng(4); TK = []
    for x, y, w, d, h, z, col in B:
        P = np.array([(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)]); L = np.linalg.norm(np.roll(P, -1, 0)-P, axis=1); s = np.r_[0, np.cumsum(L)[:-1]]+q.integers(0, 900)*3.3; b = len(V)*8; i = np.arange(4); j = (i+1) % 4; V.append(np.r_[np.c_[P, np.full(4, z)], np.c_[P, np.full(4, z+h)]]); Fc.append(np.c_[b+i, b+j, b+4+j, b+4+i]); U.append(np.stack([np.c_[s, s*0], np.c_[s+L, s*0], np.c_[s+L, s*0+h], np.c_[s, s*0+h]], 1).reshape(-1, 2)); c = np.array(srgb(col)); Cc.append(np.tile(c, (4, 1))); RF.append([len(RV)*4+k for k in range(4)]); RV.append(np.c_[P, np.full(4, z+h)]); RC.append(c)
        for f in [z+k*3.25 for k in range(1, int(h/3.25)+1)]+[z+h+.6]:
            o = .45; b2 = len(SV)*16; Q_ = P+np.array([(-o,-o),(o,-o),(o,o),(-o,o)]); th = .32 if f < z+h else 1.0; SV.append(np.r_[np.c_[P, np.full(4, f-th)], np.c_[Q_, np.full(4, f-th)], np.c_[Q_, np.full(4, f)], np.c_[P, np.full(4, f)]]); SF += [np.c_[b2+k*4+i, b2+k*4+j, b2+(k+1)*4+j, b2+(k+1)*4+i] for k in range(3)]; SC.append(np.tile(np.r_[np.clip(c[:3]*1.1, 0, .9), 1], (12, 1)))
        for _ in range(3): TK.append((x+q.uniform(-.35, .35)*w, y+q.uniform(-.35, .35)*d, z+h, q.choice([0,1,2,2,3]), q.uniform(0, 3)))
    raw(name, np.concatenate(V), np.concatenate(Fc), facade(0), np.concatenate(U), np.concatenate(Cc)); raw('roof', np.concatenate(RV), np.array(RF), roofm(), None, np.array(RC)); raw('slab', np.concatenate(SV), np.concatenate(SF), pmat(('slabk',), lambda: (lambda n: (n.p(Base_Color=n.mix(n.math('MULTIPLY', n.ramp(n.noise(.6, 5, .7, n.coord('Object', (1,1,.3))), .45, .7), .5), attr(n), srgb('#5a544a')), Roughness=.8), n.m)[1])(N('slabk'))), None, np.concatenate(SC))
    T = np.array(TK); hut = box('hut', (3.0,2.6,2.6), (0,0,1.3), concrete('#cdc5b5', 5, 1.2), None, .05); tk = cyl('tk', (0,0,.4), (0,0,2.0), .8, simple('#16181a', .5, name='tank'), None, 16, .1); tw = box('tw', (2.4,1.8,1.3), (0,0,1.4), simple('#c8c4b8', .8, name='wtank', bump=.1), None, .05); trp = box('trp', (4.2,3.2,.12), (0,0,2.2), simple('#1c5fae', .6, name='tarp', bump=.3), None, .03, rot=(.06,.08,0))
    for o in (hut, tk, tw, trp): solid(o)
    scatter('roofs', [hut, tk, tw, trp], T[:, :3], np.ones(len(T)), R=T[:, 4], idx=T[:, 3].astype(int))
PC = ['#f0cf7e','#d9884a','#57a9b4','#ea9a78','#a3bf6a','#efe6cf','#c9603c','#7aa2cf','#f2c23e','#d77f86']
# ------------------------------------------------------------------ the city as a cut model: sea, wall with a sluice, low basin
CX = [-4, 16, 40, 62, 88, 118, 170]; CZ = [-4.4, -4.8, -5.2, -4.8, -1.5, 5.0, 9.0]; cz_ = lambda x: np.interp(x, CX, CZ)
def cutset(a, b, sea_=5.4, tide=None, gate=None, flood=(-4.4, -4.4), rain_=True, wdk=None):
    (wdk or storm)(); q = np.random.default_rng(6); D_ = 95.0
    def em():
        n = N('earth'); M = n.math; sp = n.add('SeparateXYZ'); n.l.new(n.add('NewGeometry').outputs['Position'], sp.inputs[0]); z = M('ADD', sp.outputs[2], M('MULTIPLY', M('SUBTRACT', n.noise(.06, 5, .6), .5), 7.0)); c1, _, h = scan(n, 'brown_mud_03', 9, '#8a5f3c', 1, None, .8, 1.25); c2, _, _ = scan(n, 'rock_face_03', 18, '#a88f78', 1, None, .8, 1.5); c3, _, _ = scan(n, 'brown_mud_leaves_01', 7, '#c08a52', 1, None, .9, 1.4); c = n.mix(n.rg(z, -17, -15.5), c2, n.mix(n.rg(z, -8.8, -8.0), srgb('#2f5f66'), c3)); c = n.mix(n.math('MULTIPLY', M('LESS_THAN', M('FRACT', M('MULTIPLY', z, .45)), .10), .35), c, srgb('#2c2018')); c = n.mix(.30, c, c1); n.p(Base_Color=c, Roughness=.9); n.bump(h, .8, .25); return n.m
    E = pmat(('earth',), em); st = pbrm('medieval_blocks_05', 5.5, '#c9ab82', 1, .8, .12, .7, 1.25); W = pbrm('leafy_grass', 9, '#8fae58')
    xs = np.linspace(-4, 170, 60); prism('ear', [(-160,-220),(170,-220)]+[(x, float(cz_(x))) for x in xs[::-1]]+[(-4,-4.4),(-16,-4.4),(-26,-11),(-160,-13)], 0, D_, E, None, 0)
    prism('wal', [(-17,-.4),(-4,-.4),(-4,9.4),(-13,9.4)], 0, D_, st, None, .15); box('wbk', (13,D_-5,4.4), (-10.5,5+(D_-5)/2,-2.3), st, None, 0); prism('par', [(-13,9.4),(-12.3,9.4),(-12.3,10.6),(-13,10.6)], 0, D_, st, None, .08); prism('prr', [(-4.7,9.4),(-4,9.4),(-4,10.6),(-4.7,10.6)], 0, D_, st, None, .08); box('rdd', (7.4,D_,.1), (-8.5,D_/2,9.46), asphaltm(4, .8), None, 0)
    # sea body: clear blue front face and wavy top
    lvl = sea_; n = N('wface'); sp = n.add('SeparateXYZ'); n.l.new(n.add('NewGeometry').outputs['Position'], sp.inputs[0]); n.p(Base_Color=n.mix(n.rg(sp.outputs[2], -12, 6), srgb('#063f56'), srgb('#1797ac')), Roughness=.05, Specular_IOR_Level=.5, Emission_Color=n.mix(n.rg(sp.outputs[2], -12, 6), srgb('#04384e'), srgb('#0f8ea6')), Emission_Strength=.32); quiet(n.m); sm = N('sea'); mw = sea_nodes(sm, (a, b), '#0b5a72', '#1a8a98', .8, .06, .6)
    e = empty('sea_', (0,0,0)); mesh('wf', [(-160,-.05,-30),(-18.0,-.05,-30),(-18.0,-.05,-.3),(-16.96,-.05,-.3),(-17+(lvl+.4)*.408,-.05,lvl),(-160,-.05,lvl)], [(0,1,2,3,4,5)], n.m, e, False); X, Y = np.meshgrid(np.arange(-160, -8.9, .8), np.arange(-.05, D_, .8)); gridm('wt', X, Y, lvl+(nz(X, Y, 12, 3, 3)*.55+nz(X, Y, 4, 3, 5)*.18)*np.clip(Y/2.5, 0, 1), mw).parent = e
    # hide the part of the water that would stand in front of the sea bed and wall
    prism('bed', [(-160,-221),(-16.02,-221),(-16.02,-4.4),(-26,-11),(-160,-13)], -.12, 0, E, None, 0); prism('wfr', [(-17,-.4),(-4,-.4),(-4,9.4),(-13,9.4)], -.14, .02, st, None, 0); prism('bfr', [(-16.1,-221),(170,-221)]+[(x, float(cz_(x))) for x in xs[::-1]]+[(-4,-4.4),(-16.1,-4.4)], -.13, 0, E, None, 0)
    if tide: keys(e, 'location', [(t, (0,0,z)) for t, z in tide], False)
    # city in the bowl
    B = []; 
    for r_, y in enumerate((14, 34, 55, 76)):
        x = 14+q.uniform(-2, 3)
        while x < 150: w = q.uniform(8, 13); d = q.uniform(10, 13); B.append((x+w/2, y, w, d, float(q.choice([9.8,13,16.3,19.5,13]))*(1+.35*(r_ > 1)), float(cz_(x+w/2))-.8, PC[q.integers(0, 10)])); x += w+q.uniform(2.5, 6)
    blocks_(B); X, Y = np.meshgrid(np.arange(-4, 170, 1.5), np.arange(.0, D_, 1.5)); gridm('grd', X, Y, cz_(X)+.05, asphaltm(5, .8))
    T = [tree_proto(40+i, 6.0, 2600, .26, True, leafmat('#175016', '#4a962a', 6)) for i in range(3)]; tx = q.uniform(8, 150, 46); ty = q.choice([5.0, 24, 45, 66], 46); scatter('tr', T, np.c_[tx, ty, cz_(tx)], q.uniform(.6, 1.0, 46)); cx_ = np.arange(12, 96, 8.5)+q.uniform(-1.5, 1.5, 10); scatter('cars', traffic_protos(1.0), np.c_[cx_, np.full(10, 3.4), cz_(cx_)+.05], np.ones(10), R=np.zeros(10), idx=q.choice([0,1,2,3,4,5,8], 10))
    m2 = sea_nodes(N('floodw'), (a, b), '#3f5a56', '#5f6b52', .25, .05, .5); f = mesh('fl', [(-4,-.2,0),(110,-.2,0),(110,D_,0),(-4,D_,0)], [(0,1,2,3)], m2, None, False); keys(f, 'location', [(a, (0,0,flood[0])), (b, (0,0,flood[1]))], True); ff = mesh('ff', [(-4,-.2,-9),(110,-.2,-9),(110,-.2,0),(-4,-.2,0)], [(0,1,2,3)], quiet(simple('#3f6f70', .1, name='fface', emit='#2c5c60', es=.25)), None, False); keys(ff, 'location', [(a, (0,0,flood[0])), (b, (0,0,flood[1]))], True); prism('bfr2', [(-4.2,-221),(170,-221)]+[(x, float(cz_(x))) for x in xs[::-1]], -.32, -.2, E, None, 0)
    # sluice gate
    sr = pbrm('rusty_painted_metal', 2.2, '#d8482a', 1, .5, .02, .9, 1.2); g = empty('gate', (-17.6,2.4,-2.4)); box('gp', (.8,5.4,4.6), (0,0,0), sr, g, .05); [box('gr', (.35,5.4,.4), (-.35,0,z), sr, g, .03) for z in (-1.6,-.4,.8,2.0)]; [box('gf', (1.2,.5,12), (-17.6,y,2.6), simple('#3a4046', .5, .6, name='frame'), None, .05) for y in (-.35,5.2)]; box('gt', (1.6,6.4,.7), (-17.6,2.4,8.8), simple('#3a4046', .5, .6, name='frame'), None, .06); cyl('gs', (0,0,2.3), (0,0,11), .16, simple('#b9bec4', .25, 1, name='spd'), g, 14, 0); o = revolve('whl', [(1.1+.1*math.cos(t), .1*math.sin(t)) for t in np.linspace(0, 6.28, 9)], simple('#e8b21a', .4, name='whl'), None, 40, (-17.6,2.4,9.6), axis='Z')
    if gate: keys(g, 'location', [(t, (-17.6,2.4,-2.4+z)) for t, z in gate])
    return e
def jet(a, b, t0):
    """sea that shoots through the open sluice into the low city"""
    m = sea_nodes(N('jetw'), (a, b), '#1688a0', '#59b7bd', 1.6, .08, .6); P = [(-17.4,-.5),(-4,-.7),(3,-1.2),(9,-2.4),(16,-3.6),(28,-4.6)]; B_ = [(28,-5.5),(16,-5.2),(3,-4.7),(-17.4,-4.5)]; o = prism('jet', P+B_, -.3, 4.9, m, None, .05); keys(o, 'scale', [(t0, (.02,1,1)), (t0+.55, (1,1,1))]); keys(o, 'location', [(t0, (-16.6,0,0)), (t0+.55, (0,0,0))]); vis(o, [(a-30, False), (t0, True)])
    for i in range(int((b-t0)/.16)): t = t0+.2+i*.16; dust((4+3*(i % 5), 2.4, -3.2), t, 2.6, 5, '#eef6f6', 1.2, i+3, .7, .8)
    spray((-3, 2, -1.6), t0+.15, b, 46, 10, (13,0,2.2), 2.0, 9.8, .9, .16, None, 3, None, .8)
# ------------------------------------------------------------------ saucer
def saucer(a, b):
    storm(1.15, 2.0); q = np.random.default_rng(12); cer = simple('#f6f4ee', .08, coat=1, name='ceramic'); blu = simple('#1f58b8', .1, coat=1, name='cerb'); pr = lambda r: .5+3.6*max(0, (r-4.5)/8.5)**1.8; R = np.linspace(0, 13, 30)
    revolve('dish', [(r, pr(r)) for r in R]+[(13.35, pr(13)+.05), (13.3, pr(13)-.25)]+[(r, pr(r)-.42) for r in R[::-1] if r > 5]+[(5, -.1), (4.3, -.1), (4.3, .1), (0, .1)], cer, None, 128, axis='Z'); [revolve('bl', [(r-.09, pr(r-.09)+.012), (r+.09, pr(r+.09)+.012), (r+.09, pr(r+.09)+.03), (r-.09, pr(r-.09)+.03)], blu, None, 128, axis='Z') for r in (12.4, 11.9)]
    B = []
    for x in np.arange(-8, 8.1, 2.15):
        for y in np.arange(-8, 8.1, 2.15):
            r = math.hypot(x, y)
            if r < 8.6 and q.random() < .86: B.append((x, y, 1.35, 1.35, float(q.uniform(1.4, 4.2))*(1.15-r/14), pr(r)-.1, PC[q.integers(0, 10)]))
    k = 5.0      # small houses: build big, shrink
    blocks_([(x*k,y*k,w*k,d*k,h*k,z*k,c) for x,y,w,d,h,z,c in B], 'bldm')
    for nm in ('bldm','roof','slab','roofs'):
        o = D().objects.get(nm); o.scale = (1/k,)*3
    m = sea_nodes(N('sauw'), (a, b), '#2a7f8c', '#4a9a98', .10, .03, .5); V = [(0,0,0)]+[(math.cos(t), math.sin(t), 0) for t in np.linspace(0, 2*PI, 96, endpoint=False)]; w = mesh('sw', V, [(0,i,i % 96+1) for i in range(1, 97)], m, None, False); rz = lambda r: (r, r, 1); keys(w, 'location', [(a, (0,0,pr(5.2))), (b, (0,0,pr(8.6)))], True); keys(w, 'scale', [(a, rz(5.2)), (b, rz(8.6))], True)
    box('tb', (90,60,1), (0,0,-.62), pbrm('wood_table_worn', 14, '#a8643a', 1, .5, .05, 1.0, .9, .4), None, 0)
# ------------------------------------------------------------------ flooded street
def street(a, b, lvl=.62, bus=True):
    storm(1.25, .9); q = np.random.default_rng(8); B, n = [], 0
    for s in (-1, 1):
        y = -30
        while y < 330: d = q.uniform(13, 21); w = q.uniform(12, 16); B.append((s*(12.5+w/2), y+d/2, w, d, float(q.choice([13,16.25,19.5,22.75])), 0, PC[(n*3+(s > 0)) % 10])); n += 1; y += d+q.choice([.4,.4,3.0])
        for i in range(24): B.append((s*q.uniform(34, 90), q.uniform(-20, 330), 15, 15, float(q.choice([22.75,29.25,42,55])), 0, PC[q.integers(0, 10)]))
    blocks_(B); box('gr', (260,420,.1), (0,150,-.05), asphaltm(5, .8), None, 0); [box('fp', (4.4,420,.25), (s*10.4,150,.12), pbrm('concrete_pavement', 3, '#b9b1a4'), None, .02) for s in (-1, 1)]
    AW = ['#c6282c','#1e6fb8','#e0a019','#1d8a55','#7b2f86','#d9622b']; sh = pbrm('painted_metal_shutter', 3.0, '#8fa7b8'); 
    for s in (-1, 1):
        for i, y in enumerate(np.arange(-24, 200, 4.6)): c = AW[q.integers(0, 6)]; box('sh', (.12,3.8,2.8), (s*12.42,y,1.5), sh if q.random() < .6 else simple(('#3a2c20','#23262b')[i % 2], .6, name='shopin', emit='#ffb866', es=.25), None, 0); box('aw', (1.9,4.2,.10), (s*11.5,y,3.25), simple(c, .6, name='awn', bump=.2), None, .02, rot=(0,s*.30,0)); box('bd', (.16,4.0,.9), (s*12.30,y,3.75), simple(AW[q.integers(0, 6)], .5, name='bdd'), None, .02)
    m = sea_nodes(N('floodw'), (a, b), '#4c4030', '#6e5d44', .20, .04, .7); w = mesh('fw', [(-120,-60,lvl),(120,-60,lvl),(120,360,lvl),(-120,360,lvl)], [(0,1,2,3)], m, None, False)
    TP = traffic_protos(1.0); yy = [6,15,24,34,45,56,68,80,95,110,128]; P, H, I = [], [], []
    for i, y in enumerate(yy): P.append((-2.6-(i % 2)*3.3, y, .02)); H.append(PI/2); I.append([1,2,0,5,1,4,3,2,6,1,0][i]); P.append((2.6+(i % 2)*3.3, y+5, .02)); H.append(-PI/2); I.append([2,3,1,0,2,7,1,5,2,4,1][i])
    P, H, I = np.array(P, float), np.array(H), np.array(I); dv = np.stack([H*0, np.sin(H)*1.2*(b-a), H*0], 1); movers('cars', TP, P, P+dv, H, I, a, b)
    if bus: movers('busx', [TP[8]], np.array([(3.2,41.0,.02)]), np.array([(3.2,41-3.6*(b-a),.02)]), np.array([-PI/2]), np.array([0]), a, b)
    T = [tree_proto(40+i, 8.0, 5200, .26, True, leafmat('#175016', '#4a962a', 6)) for i in range(4)]; y = np.arange(4, 250, 13.0); scatter('tr', T, np.r_[np.c_[y*0-9.4, y, y*0], np.c_[y*0+9.4, y+6, y*0]], q.uniform(.7, 1.0, 2*len(y))); y = np.arange(24, 260, 30.0); scatter('lp', [lamp_post(1.0)], np.r_[np.c_[y*0, y, y*0]], np.ones(len(y)), R=np.zeros(len(y))+PI/2)
    box('md', (.9,420,.7), (0,150,.35), concrete('#d8d0bd', 3, 1.2), None, .05); wm_ = simple('#101010', .7, name='wire'); [tube('wr', [(-12.4,y0,z0),(0,y0+3,z0-1.2),(12.4,y0+5,z0+.4)], .03, wm_, None, 2) for y0, z0 in ((20,9),(31,10.5),(52,9.6),(75,11),(101,10))]
    rr = np.random.default_rng(3); [dust((x, y, lvl+.1), a+rr.uniform(-.3, b-a), .5, 3, '#dfe8ea', .6, k, .35, .4) for k, (x, y) in enumerate(rr.uniform([-8, 3], [8, 40], (26, 2)))]
# ------------------------------------------------------------------ quarry
def quarry(a, b, kegs=True):
    world('kloofendal_48d_partly_cloudy_puresky', rot=60, k=.85, sat=1.4, sun=(36, 150), e=7.0, col='#ffe2b8', grad=(.35, '#ffe0b0', '#ffe0b0', '#58b2e6', '#1767ae')); q = np.random.default_rng(5); X, Y = np.meshgrid(np.arange(-150, 150, .9), np.arange(-40, 230, .9)); ed = 56+nz(X, 0*Y, 40, 4, 2)*13+nz(X, Y, 9, 4, 3)*2.4; st = np.clip((Y-ed)/5.5, 0, 1); Z = st**.8*(27+nz(X, Y, 60, 3, 5)*8)+np.clip((Y-ed-6)/110, 0, 1)*26+nz(X, Y, 14, 5, 6)*1.0+np.where(st > 0, nz(X, Y*2, 5, 4, 7)*1.6*np.sin(st*PI), 0); X2 = X+0
    def rm():
        n = N('quar'); M = n.math; g_ = n.add('NewGeometry'); s = n.add('SeparateXYZ'); n.l.new(g_.outputs['Normal'], s.inputs[0]); sp = n.add('SeparateXYZ'); n.l.new(g_.outputs['Position'], sp.inputs[0]); c, _, h = scan(n, 'cliff_side', 15, '#c9a27a', 1, None, .75, 1.35); c2, _, _ = scan(n, 'rock_boulder_cracked', 9, '#a8876a', 1, None, .7, 1.2); c = n.mix(n.ramp(n.noise(.06, 5, .6), .4, .6), c, c2); g, _, _ = scan(n, 'leafy_grass', 7, '#86b04a', 1, None, 1.15, .95); d, _, _ = scan(n, 'dirt_aerial_02', 22, '#d08a52', 1, None, .95, 1.1); fl = n.mix(n.rg(M('ADD', sp.outputs[2], M('MULTIPLY', n.noise(.09, 5), 6.0)), 12, 16), d, g); n.p(Base_Color=n.mix(n.rg(s.outputs[2], .55, .80), c, fl), Roughness=.9); n.bump(h, .9, .25); return n.m
    gridm('hill', X, Y, Z, pmat(('quar',), rm)); BL = [phm('namaqualand_boulder_02', .06, size=.9), phm('namaqualand_boulder_03', .06, size=.8), phm('namaqualand_boulder_05', .06, size=1.5)]; n_ = 1500; x, y = q.uniform(-90, 90, n_), 56-np.abs(q.normal(0, 15, n_)); zz = samp(Z[::-1].astype(np.float32), (-150, 150, -40, 230), x, y); k = np.hypot(x-2, y+4) > 14; scatter('bo', BL, np.c_[x, y, zz-.1][k], np.exp(q.normal(-.35, .5, k.sum())))
    n_ = 26000; x, y = q.uniform(-149, 149, n_), q.uniform(62, 228, n_); zz = samp(Z[::-1].astype(np.float32), (-150, 150, -40, 230), x, y); k = (zz > 27)&(q.random(n_) < .3); Pn = np.c_[x, y, zz-.2][k]; hh = q.random(len(Pn)) < .08; scatter('pl', [palm(i, 10+i) for i in range(4)], Pn[hh], q.uniform(.8, 1.1, hh.sum())); forest(Pn[~hh], q.uniform(.35, 1.0, (~hh).sum()), 'sh', leaves=2200, a='#1f5516', b='#5f9a2c')
    if kegs:
        w = pbrm('wood_table_worn', .8, '#8a5228', 1, .5, .004, 1, 1.0); ir = simple('#22262a', .45, .9, name='hoop')
        for x, y, z in ((-1.5,8,0),(-.4,8.6,0),(.8,8,0),(1.9,8.5,0),(-.9,8.3,1.12),(.3,8.4,1.12),(1.4,8.3,1.12),(-.3,8.35,2.24),(.8,8.35,2.24)):
            zf = float(samp(Z[::-1].astype(np.float32), (-150, 150, -40, 230), np.array([0.]), np.array([8.]))[0]); x += .05; e = empty('kg', (x,y,z+zf)); revolve('k', [(0,0),(.40,0),(.47,.30),(.50,.55),(.47,.80),(.40,1.1),(.36,1.1),(.36,1.05),(0,1.05)], w, e, 36, axis='Z'); [revolve('hp', [(r_+.0, h_-.035),(r_+.022,h_-.035),(r_+.022,h_+.035),(r_,h_+.035)], ir, e, 36, axis='Z') for r_, h_ in ((.425,.10),(.477,.34),(.477,.78),(.425,1.0))]
    return Z
def debris(P, t0, n=26, v=(0,-8,17), sp=6.0, sz=(.4, 1.5), seed=1, floor=0.0):
    """scanned rocks thrown out by a blast"""
    q = np.random.default_rng(seed); BL = [phm('namaqualand_boulder_02', .06, size=1.0), phm('namaqualand_boulder_03', .06, size=1.0), phm('namaqualand_boulder_05', .06, size=1.9)]
    for i in range(n):
        o = BL[i % 3].copy(); link(o); s = q.uniform(*sz)**1.5; o.scale = (s*q.uniform(.8, 1.2), s, s*q.uniform(.8, 1.2)); p = np.array(P[i % len(P)], float)+q.normal(0, 1.6, 3); vv = np.array(v)+q.normal(0, sp, 3); w = q.normal(0, 4, 3); t = t0+q.uniform(0, .12)
        for k in range(16):
            u = k*.2; L = p+vv*u+np.array([0,0,-4.9*u*u]); L[2] = max(L[2], floor+s*.3); o.location = L; o.rotation_euler = w*u; o.keyframe_insert('location', frame=F(t+u)); o.keyframe_insert('rotation_euler', frame=F(t+u))
        linear(o); vis(o, [(t-60, False), (t, True)])
def rockfall(P, t0, seed=1, zw=2.6, sz=(.7, 1.6), side=None):
    """boulders that drop into the sea, each with its splash. P = [(x, y, z, delay)]"""
    q = np.random.default_rng(seed); BL = [phm('namaqualand_boulder_02', .06, size=1.0), phm('namaqualand_boulder_03', .06, size=1.0), phm('namaqualand_boulder_05', .06, size=1.9)]
    for i, (x, y, z, dl) in enumerate(P):
        o = BL[i % 3].copy(); link(o); s = q.uniform(*sz); o.scale = (s,)*3; t = t0+dl; T = math.sqrt(2*(z-zw)/9.8); vx, vy = side if side else (0, 0); K = 7
        for k in range(K+1): u = T*1.35*k/K; o.location = (x+vx*u, y+vy*u, z-4.9*u*u); o.rotation_euler = (u*2.2+i, u*1.5, i); o.keyframe_insert('location', frame=F(t+u)); o.keyframe_insert('rotation_euler', frame=F(t+u))
        vis(o, [(t-60, False), (t, True), (t+T*1.35, False)]); p = (x+vx*T, y+vy*T, zw+.2); dust(p, t+T, 1.5*s, 8, '#f3f8f8', 1.1, i+7, .85, 1.7); spray(p, t+T, t+T+.12, 8, 9, (0,0,7.5*s**.5), 1.7, 9.8, 1.2, .10, None, i+2, simple('#f4fafa', .2, name='drop2'), .5)
def harbour(a, b):
    world('kloofendal_48d_partly_cloudy_puresky', rot=20, k=.85, sat=1.4, sun=(28, 250), e=7.0, col='#ffd9a4', grad=(.4, '#ffd9a0', '#ffd9a0', '#58b2e6', '#1767ae')); q = np.random.default_rng(4); sea((a, b), '#045a74', '#0f8f92', 1.1, mud=.6, rough=.07); tint_sea((.3, .9, 1.0), .06); X, Y = np.meshgrid(np.arange(60, 2400, 9.0), np.arange(-700, 3200, 9.0)); sh = 150+120*np.sin(Y/420.0)+nz(X, Y, 260, 5, 3)*70+np.clip((Y-900)/900, 0, 1)*-300; s = X-sh; Z = np.interp(s, [-60, 0, 40, 200], [-5, .1, 2.6, 7])+np.clip((s-160)/500, 0, 1)*(np.maximum(nz(X, Y, 620, 5, 8)+.4, 0)*120); gridm('hl', X, Y, Z, terrain_mat(1.0, 26, 14, '#a8b56a'))
    n_ = 90000; x, y = q.uniform(70, 2390, n_), q.uniform(-690, 3190, n_); zz = samp(Z[::-1].astype(np.float32), (60, 2400, -700, 3200), x, y); k = (zz > 2.4)&(q.random(n_) < .5); Pn = np.c_[x, y, zz-.3][k]; hh = q.random(len(Pn)) < .3; scatter('pl', [palm(i, 11+i) for i in range(5)], Pn[hh], q.uniform(.9, 1.3, hh.sum())); forest(Pn[~hh], q.uniform(.7, 1.5, (~hh).sum()), 'sh', leaves=1100, a='#1a5016', b='#549a2c')
    P = np.array([(-26,52,-.8),(-95,170,-.8),(30,230,-.8),(-150,360,-.8),(-30,430,-.8),(60,560,-.8),(-240,640,-.8),(-90,760,-.8)], float); R = np.array([1.9,1.5,2.2,1.3,1.7,1.9,1.4,1.6]); d = np.stack([np.cos(R), np.sin(R), R*0], 1)*2.2*(b-a); movers('ships', [phm('dutch_ship_large_01', .8)], P-d/2, P+d/2, R, np.zeros(len(P), int), a, b); boat((14,70,0), 2.6, a, b, 2.0, 1.0, 1); boat((-60,95,0), .4, a, b, 2.0, 1.0, 3)
# ================================================================== shots
MDC = ((-112,-4520,66), (-150,-3900,-66))
def s01(a, b):
    marine(a, b); p = (-205, -4060, 60); sg(['मरीन ड्राईव्ह'], 100, p, MDC[0]); go(a, b, (-118,-4600,74), (-150,-3980,-60), (-108,-4470,58), (-150,-3850,-62), 25, haze=(30000, '#c98f6e', .55, .6))
def s02(a, b):
    today(a, b, WEST); sg([('महालक्ष्मी',1.0,WHITE),('वरळी',1.0,WHITE)], 330, (-1230,1450,330), (-2100,-500,300)); go(a, b, (-2230,-560,330), (-1200,900,-30), (-2060,-250,285), (-1120,1180,-20), 27, haze=(16000, '#a9cde0', .85, .75))
def s03(a, b):
    today(a, b, FULL, None, r=2.0, trees=120000, cars=False); g = ghost(); keys(g, 'location', [(a, (0,0,-1)), (a+.5, (0,0,-1)), (a+1.7, (0,0,30))]); sg(['३०० वर्षांपूर्वी','इथे समुद्र होता'], 2700, (-200,1700,1500), (-1200,-9000,6500), '#4aa8ff', t=a+.5, pitch=-.3); go(a, b, (-1500,-9400,6200), (200,-300,0), (-1100,-8700,5900), (250,0,0), 34, haze=(90000, '#a9d2ea', .85, .8), clip=160000)
def s04(a, b):
    vel(a, b, -200, puffs=[], heaps=(), ships=((-105,170,2.4),(-190,420,1.0)), sw=3.4, fk=.62); go(a, b, (-64,-92,9.5), (-112,60,3), (-70,-72,8.2), (-116,80,3.2), 24)
def s05(a, b):
    I = isl(a, b); f = fill(I); keys(f, 'location', [(a, (0,0,0)), (a+.7, (0,0,0)), (a+2.3, (0,0,-11))]); go(a, b, (-2500,-15500,11200), (300,-1500,0), (-2600,-16600,12600), (330,-1800,0), 41, haze=IH, clip=160000)
def s06(a, b):
    isl(a, b); ts = [tm(2,'कुलाबा,')-.05, tm(2,'धाकटा')-.05, tm(2,'बॉम्बे')-.05, tm(2,'माझगाव')-.05, tm(2,'परळ')-.05, tm(2,'वरळी')-.05, tm(2,'माहीम')-.05]; names(ts); go(a, b, (-2700,-17000,13200), (400,-1900,0), (-2950,-18800,15300), (400,-2350,0), 41, haze=IH, clip=160000)
def s08(a, b):
    isl(a, b); p = ll(19.004, 72.829); sg(['खाडी','दलदल'], 1150, (p[0]+200,p[1],640), (-300,-2900,1400), '#4aa8ff', t=a+.7); go(a, b, (-300,-3300,1500), (450,2900,-260), (-60,-2500,1250), (480,3300,-260), 27, haze=IH, clip=160000)
def s09(a, b):
    mudset(a, b); sg(['ओहोटी'], 9.5, (-4.5,34,8.2), (1,-6,3), AMBER, t=a+.25); go(a, b, (1.2,-7.5,2.3), (.5,20,.9), (1.6,-1.8,2.5), (.4,26,.9), 23, haze=(4000, '#cfe3ee', .8, .5))
def s10(a, b):
    mudset(a, b, [(a, -.17), (a+.4, -.10), (a+2.4, .42), (b+.3, .5)]); sg(['भरती'], 9.5, (3.6,34,8.0), (1,-6,3), '#4aa8ff', t=a+.25); go(a, b, (.6,-4.5,2.5), (.4,14,.2), (1.0,-2.6,2.3), (.4,18,.6), 23, haze=(4000, '#cfe3ee', .8, .5))
def table1(a, b, plan=False): p, r, px = mapsheet('chart2' if plan else 'chart', plan); w = .86; sheet(p, w, w/r, (0,.02,.002), .04); f = lambda la, lo: (lambda q_: (q_[0]*w*math.cos(.04)-q_[1]*w/r*math.sin(.04), .02+q_[0]*w*math.sin(.04)+q_[1]*w/r*math.cos(.04)))(px(*ll(la, lo))); return f
def s11(a, b):
    deskset(a, b); table1(a, b); chest((.80,.30,0), -.5); ring((-.60,-.10,0), .045); seal((-.30,-.74,.012), .05); quill((.45,-.60,.02), 2.2); t = tm(4,'इंग्लंड')-.1; sg(['१६६१','हुंडा'], .62, (.02,.78,.42), (0,-1.7,1.5), AMBER, t=a+.3); go(a, b, (-.35,-1.75,1.62), (.02,-.02,.02), (.12,-1.42,1.32), (.05,.05,.04), 32, 8, (900, '#c8a070', .6, .0))
def s12(a, b):
    mudset(a, b); crown((.35,2.2,.02), .62, (.34,-.22,.4)); go(a, b, (-.9,-.5,1.05), (.35,2.3,.28), (-.2,-.15,.85), (.36,2.3,.30), 27, 5.6, (4000, '#cfe3ee', .8, .5))
def s13(a, b):
    deskset(a, b); table1(a, b); t0 = tm(4,'वर्षाला'); P = [(-.13+.13*(i % 3)+.02*(i//3), -.36+.10*(i//3), .012, t0+.1+i*.13) for i in range(9)]+[(.02,-.05,.012,t0+1.27)]; coins(P, a, .046, .009); quill((.42,-.52,.02), 2.0); seal((-.32,-.72,.012), .05); chest((.86,.34,0), -.5); sg(['१६६८','ईस्ट इंडिया कंपनी'], .72, (0,.80,.40), (0,-1.7,1.5), AMBER, t=a+.4); sg(['वर्षाला फक्त १० पौंड'], .66, (0,.32,.20), (0,-1.5,1.3), GREEN, t=tm(4,'फक्त')); go(a, b, (.18,-1.72,1.68), (.0,.02,.05), (-.08,-1.45,1.34), (.0,.02,.06), 32, 8, (900, '#c8a070', .6, .0))
def s14(a, b):
    harbour(a, b); sg(['नैसर्गिक बंदर'], 58, (2,230,60), (-10,-40,24), GREEN, t=tm(5,'नैसर्गिक')-.05); go(a, b, (-14,-62,24), (14,130,9), (-10,-24,17), (12,170,14), 25, haze=(22000, '#b5d6e6', .9, .75))
def s15(a, b):
    isl(a, b); g = quiet(emis('#ffab12', 1.15)); g.name = 'sglink'; A = [ll(q_[1], q_[2]) for q_ in NM]; t = tm(5,'ही')-.1
    for i, (p, q_) in enumerate(((0,1),(1,2),(2,3),(3,4),(4,6),(6,5),(5,2))): u = np.linspace(0, 1, 15); P = [(A[p][0]*(1-v)+A[q_][0]*v, A[p][1]*(1-v)+A[q_][1]*v, 120+900*math.sin(PI*v)) for v in u]; lineto('se', P, 42, g, t+i*.24, t+i*.24+.4)
    [mesh('se', [tuple(v*150+np.array([x,y,170])) for v in ico(2)[0]], ico(2)[1], g) for x, y in A]; go(a, b, (-3600,-14500,10800), (300,-1100,0), (-2300,-15000,11600), (330,-1200,0), 41, haze=IH, clip=160000)
def s16(a, b):
    isl(a, b); m = ((BR[0][0]+BR[1][0])/2, (BR[0][1]+BR[1][1])/2); cp = (-3900,-2600,2300); sg(['वरळी'], 640, (-1050,2300,640), cp, AMBER, t=tm(5,'वरळी')-.05); sg(['महालक्ष्मी'], 760, (-2050,-560,640), cp, AMBER, t=tm(5,'महालक्ष्मी')-.05); r_ = quiet(emis('#ff2a1a', 1.2)); r_.name = 'sgred'; t = tm(5,'एक')-.05; o = tube('se', [(m[0]+720*math.cos(u)*.75, m[1]+820*math.sin(u), 60) for u in np.linspace(0, 2*PI, 60)], 20, r_, None, 2); vis(o, [(a-30, False), (t, True), (t+.25, False), (t+.4, True)]); go(a, b, (-5200,-4600,3500), (-1200,800,0), (-4250,-2600,2300), (-1300,900,0), 34, haze=IH, clip=160000)
def s17(a, b):
    vel(a, b, -200, puffs=[], heaps=(), ships=(), sw=2.2); go(a, b, (-14,-85,14), (-30,200,-6), (-14,-73,12), (-30,210,-6), 24)
def s18(a, b):
    I = isl(a, b); keys(I['sea'], 'location', [(a, (0,0,0)), (a+.8, (0,0,0)), (a+3.4, (0,0,3.4))]); t = a+.3; water_arrow([(-4100,1350),(-2700,1200),(-1500,1000),(-300,1300),(700,1750)], 460, t, 1.5); water_arrow([(-4200,-700),(-2700,100),(-1500,480),(-500,250),(250,-250)], 380, t+.7, 1.3); sg([('परळ',1.0,WHITE),('भायखळा',1.0,WHITE)], 1350, (1300,2500,1000), (-3000,-5200,4200), '#ff6154', t=tm(5,'परळ')-.05); go(a, b, (-3500,-6300,5000), (-300,500,0), (-2900,-5200,4100), (-150,800,0), 32, haze=IH, clip=160000)
def s19(a, b):
    deskset(a, b); f = table1(a, b, True); r_ = simple('#d01422', .3, coat=.4, name='redline', emit='#d01422', es=.5); p0, p1 = f(18.9740,72.8077), f(18.9884,72.8128); t = tm(6,'भिंत')-.35; pr = [(p0[0]+(p1[0]-p0[0])*u, p0[1]+(p1[1]-p0[1])*u, .017+.004*math.sin(PI*u)) for u in np.linspace(0, 1, 8)]; lineto('ln', pr, .008, r_, t, t+.6); m = ((p0[0]+p1[0])/2, (p0[1]+p1[1])/2); quill((m[0]-.33,m[1]-.35,.03), -.7); seal((-.32,-.74,.012), .05); brass = gold(); cyl('rl', (-.62,-.30,.012), (-.54,.38,.012), .010, brass, None, 16, .002); sg(['१७८२','गव्हर्नर हॉर्नबींचा प्लॅन'], .80, (.0,.80,.42), (0,-1.7,1.5), AMBER, t=a+.35); sg(['दगडी भिंत'], .34, (m[0]+.26,m[1]-.10,.10), (0,-1.2,1.0), RED, t=t+.45); go(a, b, (.16,-1.80,1.70), (.0,.02,.05), (-.06,-1.38,1.28), (.0,.06,.06), 32, 8, (900, '#c8a070', .6, .0))
def s20(a, b):
    deskset(a, b); p = letter('letter', [('लंडन', 130, 170, (60,34,18)), ('ईस्ट इंडिया कंपनी', 84, 300, (60,34,18)), ('खर्च फार जास्त आहे', 76, 470, (120,20,20))]); sheet(p, .74, 1.0, (0,.02,.003), -.05, .04); seal((.25,-.38,.012), .045); quill((-.62,-.35,.02), .9); stampdown('विरोध', (.0,-.12,.02), .16, tm(6,'लंडनच्या')+.25); go(a, b, (.16,-1.42,1.52), (0,.0,.02), (.02,-1.16,1.26), (0,.02,.03), 32, 8, (900, '#c8a070', .6, .0))
def s21(a, b):
    vel(a, b, 60, heaps=(14,34), puffs=[(20,5,a-.3),(50,6,a+1.0)], ships=((-150,420,2.2),(-260,620,1.2))); q = np.random.default_rng(5); c0 = float(cw(66)); rockfall([(c0+q.uniform(-5, 5), 62+q.uniform(0, 8), 12+q.uniform(0, 4), i*.13) for i in range(17)], a-.5, 2, sz=(.8, 1.7)); go(a, b, (26,-24,28), (4,62,2), (20,-10,22), (4,66,2), 25)
def s22(a, b):
    vel(a, b, 40, heaps=(12,30), puffs=[(14,6,a-.2),(36,6,a+1.1)], ships=((-150,420,2.2),), fk=.36, wd=lambda: world('kloofendal_48d_partly_cloudy_puresky', rot=10, k=.85, sat=1.35, sun=(34, 262), e=7.5, col='#ffd9a4', grad=(.35, '#ffd9a0', '#ffd9a0', '#58b2e6', '#1767ae'))); q = np.random.default_rng(7); c0 = float(cw(44)); rockfall([(c0+q.uniform(-4, 6), 43+q.uniform(0, 5), 11+q.uniform(0, 3), i*.18) for i in range(12)], a-.4, 4, sz=(.7, 1.4)); go(a, b, (-30,72,7.5), (0,34,5), (-24,66,6.2), (0,32,5.4), 25)
def s23(a, b):
    vel(a, b, puffs=[(18,6,a-.4),(74,8,a+.4),(150,8,a+1.2),(262,11,a)]); cp = (25,-52,33); sg(['हॉर्नबी वेलार्ड','१७८४'], 78, (16,300,46), cp, AMBER, t=a+.5); go(a, b, (31,-72,42), (8,150,-23), (22,-36,27), (8,160,-17), 24)
def s24(a, b):
    today(a, b, WEST); P = np.array(VLP, float); t = np.linspace(0, 1, 60); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; Pp = [(float(np.interp(v*u[-1], u, P[:,0])), float(np.interp(v*u[-1], u, P[:,1])), 34) for v in t]; g = quiet(emis('#ffa010', 1.5)); g.name = 'sgvl'; o = tube('se', Pp, 11, g, None, 2); t0 = tm(6,'हॉर्नबी',2)-.1; o.data.bevel_factor_end if hasattr(o.data, 'bevel_factor_end') else None; vis(o, [(a-30, False), (a+.35, True)]); sg(['हॉर्नबी वेलार्ड','आज: हाजी अली रस्ता'], 430, (-1200,1350,300), (-2700,-300,500), AMBER, t=t0); go(a, b, (-2950,-250,560), (-1100,950,0), (-2650,100,470), (-1080,1080,0), 27, haze=(16000, '#a9cde0', .85, .75))
def s25(a, b):
    vel(a, b, puffs=[(20,7,a-.2),(44,8,a+.6),(66,8,a+1.4),(100,9,a+.2),(150,9,a+1.0)], sw=1.7); go(a, b, (-20,-22,12.5), (-1,70,3), (-17,-6,10.5), (0,90,4), 23)
def s26(a, b):
    I = isl(a, b); causeway(BR[0], BR[1], a-3, 1, 120); f = fill(I, True); keys(f, 'location', [(a, (0,0,-9)), (a+.5, (0,0,-9)), (a+2.6, (0,0,0))]); sg(['शेकडो एकर','नवी जमीन'], 1350, (500,2600,1000), (-2900,-4900,4400), GREEN, t=tm(7,'शेकडो')-.05); go(a, b, (-3300,-5200,4700), (-100,1300,0), (-2700,-4500,4200), (0,1500,0), 32, haze=IH, clip=160000)
def linked(a, b): I = isl(a, b); causeway(BR[0], BR[1], a-3, 1, 120); fill(I, True); return I
SIC, COC, MAC = (ll(19.0415,72.8665), ll(19.0625,72.8775)), (ll(18.9125,72.8195), ll(18.9335,72.8305)), (ll(19.0400,72.8385), ll(19.0545,72.8345))
def s27(a, b):
    linked(a, b); causeway(*SIC, a+.7, .9, 130, 22); cp = (1500,3300,2900); sg(['सायन कॉजवे','१८०३'], 1450, (4200,8900,800), cp, AMBER, t=a+.25); go(a, b, (900,2600,3000), (4550,8700,0), (1250,3100,2800), (4600,8800,0), 30, haze=IH, clip=160000)
def s28(a, b):
    linked(a, b); causeway(*COC, a+.7, .9, 130, 22); cp = (-2600,-10800,2700); sg(['कुलाबा कॉजवे','१८३८'], 1350, (-300,-4600,850), cp, AMBER, t=a+.25); go(a, b, (-2900,-11100,2900), (0,-5700,0), (-2500,-10500,2700), (20,-5600,0), 30, haze=IH, clip=160000)
def s29(a, b):
    linked(a, b); causeway(*SIC, a-3, 1, 130, 22); causeway(*COC, a-3, 1, 130, 22); causeway(*MAC, a+.8, .9, 130, 22); cp = (-1900,2800,2700); sg(['माहीम कॉजवे','१८४५'], 1500, (1300,8800,900), cp, AMBER, t=a+.25); go(a, b, (-1900,2700,2500), (1250,7900,0), (-2700,-900,4900), (900,6000,0), 30, haze=IH, clip=160000)
def s30(a, b):
    isl(a, b); sg([('?', 1.6, AMBER)], 700, (300,2500,760), (-900,-2700,2600), AMBER, t=a+.45); go(a, b, (-1000,-3000,2900), (300,2100,0), (-700,-2300,2500), (330,2300,0), 28, haze=IH, clip=160000)
def s31(a, b):
    vel(a, b, 40, heaps=(10,24), puffs=[(24,6,a+1)], ships=((-150,420,2.2),(-260,620,1.2))); q = np.random.default_rng(9); c0 = float(cw(46)); rockfall([(c0+q.uniform(-7, 9), 45+q.uniform(0, 15), 14+q.uniform(0, 6), i*.15) for i in range(34)], a-.6, 6, sz=(.8, 1.9)); sg(['लाखो टन','दगड आणि माती'], 21, (6,74,26), (18,0,20), AMBER, t=tm(8,'लाखो')-.05); go(a, b, (24,2,25), (3,58,3), (15,14,17), (3,62,5), 25)
def s32(a, b):
    quarry(a, b); go(a, b, (4.8,.6,2.1), (-.2,9,1.7), (3.4,1.6,1.9), (-.2,9,1.7), 25, 6)
def s33(a, b):
    quarry(a, b, False); t = tm(9,'दारूगोळ्याने')+.35
    for i, (x, y, z, dl) in enumerate(((-16,54,8,0),(6,55,10,.10),(26,57,8,.22),(-34,56,9,.30),(-26,55,20,.12),(20,56,17,.05),(14,60,22,.16),(-8,60,20,.05))):
        dust((x,y-9,z), t+dl, 15, 22, ('#f0d6b4','#e3bd92','#f6e4cc')[i % 3], 3.4, i+3, .92, 1.5); debris([(x,y-4,z)], t+dl, 24, seed=i+5); o = mesh('fb', [tuple(v*np.array([6,6,6])) for v in ico(2)[0]], ico(2)[1], quiet(emis('#ffb040', 14)), None); o.location = (x,y-1,z); keys(o, 'scale', [(t+dl-.02, (.05,)*3), (t+dl+.07, (1,)*3), (t+dl+.2, (.05,)*3)]); vis(o, [(a-30, False), (t+dl-.02, True), (t+dl+.2, False)])
    l = light('POINT', (0,44,14), 0, '#ff9a40', 3); [(setattr(l.data, 'energy', v), l.data.keyframe_insert('energy', frame=F(u))) for u, v in ((t-.02,0),(t+.06,900000),(t+.4,0))]; sg(['दारूगोळा'], 26, (-3,48,44), (4,-22,9), RED, t=tm(9,'दारू')-.35, out=t+.05); go(a, b, (8,-34,10), (0,60,17), (3,-22,8), (0,60,17), 22)
def s34(a, b):
    vel(a, b, 30, heaps=(12,), puffs=[], ships=((-150,420,2.2),), fk=.62, wd=lambda: world('kloofendal_48d_partly_cloudy_puresky', rot=10, k=.85, sat=1.35, sun=(34, 262), e=7.5, col='#ffd9a4', grad=(.35, '#ffd9a0', '#ffd9a0', '#58b2e6', '#1767ae'))); q = np.random.default_rng(11); c0 = float(cw(34)); rockfall([(c0+q.uniform(-6, 6), 32+q.uniform(0, 7), 13+q.uniform(0, 5), i*.09) for i in range(22)], a-.8, 8, sz=(1.0, 2.1)); go(a, b, (-13,58,4.6), (1,34,7), (-11,54,4.4), (1,34,6.4), 23)
def s35(a, b):
    linked(a, b); cp = (-2600,-3900,3300); C1, C2 = ll(18.989,72.8390), ll(18.9715,72.8415)
    for (x, y), t, tx in ((C1, tm(9,'चिंचपोकळी')+.15, 'चिंचपोकळी'), (C2, tm(9,'भायखळ्याचे')+.15, 'भायखळा')): dust((x,y,150), t, 330, 22, '#e2b98f', 2.8, int(t*7), .8, 1.3); dust((x+150,y-200,150), t+.18, 260, 14, '#d3a479', 2.6, int(t*9), .8, 1.3); sg([tx], 980, (x+(-450 if tx == 'भायखळा' else -300),y+(-500 if tx == 'भायखळा' else 900),(820 if tx == 'भायखळा' else 1250)), cp, RED, t=t-.2)
    go(a, b, (-2500,-4700,3900), (1100,800,0), (-1900,-3900,3300), (1350,850,0), 33, haze=IH, clip=160000)
def s36(a, b):
    I = linked(a, b); [causeway(*c, a-3, 1, 130, 22) for c in (SIC, COC, MAC)]; f = fill(I); f.name = 'fill2'; keys(f, 'location', [(a, (0,0,-10)), (a+.35, (0,0,-10)), (a+2.2, (0,0,.9))]); sg(['१८४५','सात बेटं झाली एक'], 3300, (800,2500,1900), (-2900,-18000,14500), GREEN, t=tm(9,'एक')-.05, pitch=-.3); go(a, b, (-2900,-18400,14900), (400,-2250,0), (-2500,-16600,13200), (380,-1900,0), 41, haze=IH, clip=160000)
def s37(a, b):
    lights_off(); marine(a, b, lambda: (lights_off(), world('kloofendal_48d_partly_cloudy_puresky', rot=250, k=.85, sat=1.4, sun=(38, 262), e=7.5, col='#fff0d8', grad=(.35, '#cfe6f2', '#cfe6f2', '#58b2e6', '#1767ae')))); cp = (-720,-2950,300); sg(['मरीन ड्राईव्ह'], 190, (-440,-3750,130), cp, AMBER, t=tm(9,'मरीन')-.05); sg(['नरिमन पॉइंट'], 300, (-330,-5150,240), cp, AMBER, t=tm(9,'नरिमन')-.05); go(a, b, (-800,-2650,330), (-110,-4000,0), (-700,-2980,270), (-150,-4350,0), 25, haze=(20000, '#b5d8ea', .9, .8))
def murky(c=(.62,.55,.42)):
    for m in D().materials:
        if m.name.startswith('sea'):
            nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Strength'].default_value = .03; k = b.inputs['Base Color'].links; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MIX'; x.inputs[0].default_value = .62; x.inputs[7].default_value = srgb('#4b5a50')
            if k: nt.links.new(k[0].from_socket, x.inputs[6]); nt.links.new(x.outputs[2], b.inputs['Base Color'])
def wetmarine(a, b, P): lights_off(); marine(a, b, lambda: (lights_off(), storm(.95, 1.5, .85))); tint_sea((.75, .85, .85)); murky(); [dust((x,y,3.2), t, r_, 12, '#f1f6f7', 1.7, i+5, .85, 1.9) for i, (x, y, t, r_) in enumerate(P)]; [spray((x,y,3.4), t, t+.25, 14, 10, (3,0,11), 2.6, 9.8, 1.7, .075, None, i+3, simple('#f4fafa', .2, name='drop2'), 1.4) for i, (x, y, t, r_) in enumerate(P)]
def shore(y, o): 
    """point beside Marine Drive: o metres seaward of the sea wall at northing y"""
    G = load('ground'); xs = np.arange(-1100, 100, 2.0); w = samp(G['water'], G['ext'], xs, xs*0+y); return float(xs[np.nonzero(w < 128)[0][0]])-o
def s38(a, b):
    P = [(shore(y, 6), y, a+dt, r_) for y, dt, r_ in ((-4390,-.4,5),(-4350,.8,6),(-4300,2.1,6),(-4240,.2,7),(-4180,1.5,7),(-4100,2.8,8),(-4000,.6,9),(-3900,2.0,10),(-4365,3.4,6))]; wetmarine(a, b, P); x = shore(-4440, 0); go(a, b, (x-24,-4490,20), (x-20,-4250,-6), (x-20,-4452,15), (x-26,-4200,-4), 24, haze=(4200, '#9db1bf', .85, .85))
def s39(a, b):
    cutset(a, b, 5.4, wdk=dayw); t = tm(11,'पातळी')-.1; sg(['समुद्र'], 18, (-26,3,15), (2,-120,32), '#4aa8ff', t=a+1.0); sg(['जुनी खाडी','समुद्रापेक्षा खाली'], 40, (10,-2,-21), (2,-120,32), AMBER, t=t); g = quiet(emis('#ff2a1a', 1.3)); g.name = 'sglvl'; o = tube('se', [(-9,-1.2,5.4),(110,-1.2,5.4)], .28, g, None, 1); vis(o, [(a-30, False), (t-.1, True)]); go(a, b, (-6,-128,36), (3,20,-10), (4,-112,28), (4,20,-9), 26, haze=(5000, '#b5d8ea', .85, .5))
def s40(a, b):
    today(a, b, FULL, None, r=2.0, trees=120000, cars=False); cp = (-3900,-600,3000); PL = (('हिंदमाता',19.0065,72.8425,900),('परळ',18.9960,72.8375,-500),('दादर',19.0190,72.8440,-600),('सायन',19.0390,72.8620,500)); ks = ('हिंदमाता','परळ','दादर','सायन'); g = ghost('#0468c8', .2, .55, name='ghost2'); g.location.z = 12
    for i, (t, la, lo, dx) in enumerate(PL): x, y = ll(la, lo); t0 = tm(11, ks[i])-.05; h_ = (700,420,1050,1500)[i]; sg([t], (1000,640,980,1150)[i], (x+dx,y,h_), cp, RED if i == 0 else AMBER, t=t0); o = tube('pin', [(x,y,5),(x+dx*.8,y,h_-90)], 12, glow(AMBER, 1.2), None, 1); vis(o, [(a-30, False), (t0, True)])
    go(a, b, (-1900,-1900,3000), (2050,4400,0), (-1300,-1150,2650), (2150,4600,0), 27, haze=(60000, '#a9d2ea', .85, .8), clip=160000)
def s41(a, b): saucer(a, b); go(a, b, (4,-34,24), (0,0,1.4), (1,-27,17.5), (0,0,1.7), 30, haze=(4000, '#b5d8ea', .85, .3))
def s42(a, b): street(a, b); go(a, b, (.9,-9,3.6), (-1.5,40,4.6), (.7,-5.4,3.1), (-1.2,40,4.8), 21, haze=(420, '#a7b7c1', .85, .8))
def s43(a, b):
    P = [(shore(y, 5), y, a+dt, r_) for y, dt, r_ in ((-4356,.35,7),(-4338,.55,8),(-4318,1.5,8),(-4290,.8,9),(-4346,2.1,8),(-4250,1.9,10),(-4200,.2,10))]; wetmarine(a, b, P); x = shore(-4380, 0); go(a, b, (x-15,-4394,9.5), (x-2,-4330,7), (x-13,-4386,8.5), (x-2,-4326,7.6), 23, haze=(4200, '#9db1bf', .85, .85))
def s44(a, b):
    cutset(a, b, 5.4, [(a, (-7)), (a+.2, -7), (a+1.9, 0)], flood=(-4.2, -3.4)); cp = (2,-118,31); sg(['समुद्र वर'], 21, (-24,3,15.5), cp, '#4aa8ff', t=a+1.0); sg(['शहर खाली'], 26, (14,-2,-17), cp, RED, t=tm(12,'शहरापेक्षा')-.05); g = quiet(emis('#ff2a1a', 1.3)); g.name = 'sglvl'; o = tube('se', [(-9,-1.2,5.4),(110,-1.2,5.4)], .28, g, None, 1); vis(o, [(a-30, False), (a+1.9, True)]); go(a, b, (0,-124,34), (3,20,-10), (4,-110,27), (4,20,-9), 26, haze=(2600, '#a7b7c1', .85, .6))
def s45(a, b):
    cutset(a, b, 5.4, flood=(-3.6, -3.0)); sg(['गेट बंद'], 9, (-9,-1.5,13.2), (0,-34,7), RED, t=a+.35); go(a, b, (8,-46,9), (-8,6,.0), (3,-38,7), (-9,6,.2), 26, haze=(2600, '#a7b7c1', .85, .6))
def s46(a, b):
    t = tm(12,'उघडले')-.1; cutset(a, b, 5.4, gate=[(a, 0), (t, 0), (t+.55, 4.9)], flood=(-3.2, -.6)); jet(a, b, t+.25); sg(['गेट उघडलं'], 9.5, (-9,-1.5,13.4), (4,-36,8), RED, t=t-.1); go(a, b, (5,-42,9), (-7,6,.0), (15,-56,14), (3,6,-.8), 26, haze=(2600, '#a7b7c1', .85, .6))
def s47(a, b):
    vel(a, b, puffs=[(22,7,a),(58,8,a+1.0),(88,8,a+2.2),(130,9,a+.6),(200,10,a+1.8),(38,7,a+2.9)], sw=1.5); cp = (40,-30,46); sg(['२४० वर्षांपूर्वी'], 62, (8,250,40), cp, AMBER, t=a+.4); go(a, b, (-46,-46,30), (6,120,-6), (-34,-20,24), (6,140,-4), 24)
def s48(a, b): street(a, b, .8, False); sg(['हिंदमाता'], 9.5, (-1,38,14), (0,-4,7), RED, t=a+.3); go(a, b, (-4.6,-6,8.6), (2.0,40,2.6), (-4.0,-1.5,7.6), (2.2,40,3.0), 22, haze=(420, '#a7b7c1', .85, .8))
def s49(a, b): today(a, b, (-1500, 3600, 1600, 6400), (300,3300,900)); go(a, b, (900,2050,330), (300,4300,-60), (760,2500,290), (200,4700,-60), 25, haze=(14000, '#b5d8ea', .9, .8))
def s50(a, b):
    today(a, b, FULL, None, r=2.0, trees=120000, cars=False); g = ghost('#ff9a0a', .40, .74, name='made'); t = tm(13,'तर')-.1; keys(g, 'location', [(a, (0,0,-2)), (t, (0,0,-2)), (t+1.0, (0,0,34))]); sg(['माणसाने बनवलेली','जमीन'], 3000, (0,1900,1500), (-1200,-9000,6500), AMBER, t=t+.6, pitch=-.3); go(a, b, (-3700,-8000,6000), (300,400,0), (-3000,-8500,6300), (300,200,0), 34, haze=(90000, '#a9d2ea', .85, .8), clip=160000)
def s51(a, b): street(a, b, .95, True); go(a, b, (7.6,-14,20), (-1.5,36,1), (4.5,-9,13.5), (-1.5,40,1.5), 22, haze=(420, '#a7b7c1', .85, .8))
def s52(a, b):      # the first picture again: the sea takes back its place
    marine(a, b); m = next(o for o in D().objects if o.name.startswith('sea') and o.type == 'MESH').data.materials[0]; w = mesh('seaback', [(-1200,-6000,0),(3000,-6000,0),(3000,1500,0),(-1200,1500,0)], [(0,1,2,3)], m, None, False); t = tm(14,'समुद्र')-.2; keys(w, 'location', [(a, (0,0,2.6)), (t, (0,0,2.6)), (b-.35, (0,0,10.5))]); go(a, b, (-108,-4470,58), (-150,-3850,-62), (-118,-4600,74), (-150,-3980,-60), 25, haze=(30000, '#c98f6e', .55, .6))
# ================================================================== quality pass: shots rendered again (OLDLOOK=1 gives the first version)
if not os.environ.get('OLDLOOK'):
    FAST |= {'s01','s02','s03'}      # the opening: 30 real frames a second
    import v2
    DAY2 = lambda: world('kloofendal_48d_partly_cloudy_puresky', rot=10, k=.85, sat=1.35, sun=(34, 262), e=7.5, col='#ffe3bd', grad=(.35, '#ffd9a0', '#ffd9a0', '#58b2e6', '#1767ae'))
    def sea2(a, b): v2.calm_far(); v2.patches(a, b)
    import city2; from city2 import today2
    from flood2 import street2
    import map2; from map2 import marine2, full2, soil; map2.oldmask = oldmask
    def s01(a, b): marine2(a, b); v2.calm_far(1200); p = (-205, -4060, 60); sg(['मरीन ड्राईव्ह'], 100, p, MDC[0]); go(a, b, (-118,-4600,74), (-150,-3980,-60), (-108,-4470,58), (-150,-3850,-62), 25, haze=(30000, '#c98f6e', .55, .6))
    def s03(a, b): full2(a, b, dayw); g = ghost(em=.14); keys(g, 'location', [(a, (0,0,-1)), (a+.5, (0,0,-1)), (a+1.7, (0,0,30))]); sg(['३०० वर्षांपूर्वी','इथे समुद्र होता'], 2700, (-200,1700,1500), (-1200,-9000,6500), '#4aa8ff', t=a+.5, pitch=-.3); go(a, b, (-1500,-9400,6200), (200,-300,0), (-1100,-8700,5900), (250,0,0), 34, haze=(90000, '#a9d2ea', .85, .8), clip=160000)
    def s50(a, b): full2(a, b, dayw); g = soil(); t = tm(13,'तर')-.1; keys(g, 'location', [(a, (0,0,-16)), (t, (0,0,-16)), (t+1.0, (0,0,22))]); sg(['माणसाने बनवलेली','जमीन'], 3000, (0,1900,1500), (-1200,-9000,6500), AMBER, t=t+.6, pitch=-.3); go(a, b, (-3700,-8000,6000), (300,400,0), (-3000,-8500,6300), (300,200,0), 34, haze=(90000, '#a9d2ea', .85, .8), clip=160000)
    def s42(a, b): street2(a, b, storm=storm); go(a, b, (.9,-9,3.6), (-1.5,40,4.6), (.7,-5.4,3.1), (-1.2,40,4.8), 21, haze=(420, '#a7b7c1', .85, .8))
    def s51(a, b): street2(a, b, .95, True, storm); go(a, b, (7.6,-14,20), (-1.5,36,1), (4.5,-9,13.5), (-1.5,40,1.5), 22, haze=(420, '#a7b7c1', .85, .8))
    def s02(a, b):
        today2(a, b, WEST, (-2500, -100, -500, 2600), None, dayw); sg([('महालक्ष्मी',1.0,WHITE),('वरळी',1.0,WHITE)], 330, (-1230,1450,330), (-2100,-500,300)); v2.calm_far(1500); go(a, b, (-2230,-560,330), (-1200,900,-30), (-2060,-250,285), (-1120,1180,-20), 27, haze=(16000, '#a9cde0', .85, .75))
    def s49(a, b): today2(a, b, (-1500, 3600, 1600, 6400), (-700, 1900, 2000, 5000), None, dayw); v2.calm_far(1500); go(a, b, (900,2050,330), (300,4300,-60), (760,2500,290), (200,4700,-60), 25, haze=(14000, '#b5d8ea', .9, .8))
    def s04(a, b):
        Q.LACE[0] = 1; v2.arm(); vel(a, b, -200, puffs=[], heaps=(), ships=((-105,170,2.4),(-190,420,1.0)), sw=3.4, fk=.55); sea2(a, b); go(a, b, (-64,-92,9.5), (-112,60,3), (-70,-72,8.2), (-116,80,3.2), 24, haze=(9000, '#b4d3e4', .9, .75))
    def s22(a, b):
        Q.LACE[0] = 1; v2.arm(); vel(a, b, 40, heaps=(12,30), puffs=[], ships=((-150,420,2.2),), fk=.36, wd=DAY2); q = np.random.default_rng(7); c0 = float(cw(40)); I = []
        for i in range(11): y_ = q.uniform(24, 39.5); I.append((a-.9+i*.27, (float(cw(y_))-4.8, y_, 7.0+q.uniform(0, .6)), (q.uniform(-7.0, -4.4), q.uniform(-.5, 3.2), q.uniform(1.6, 3.6)), float(q.uniform(1.0, 1.9)), int((i*4) % 11), (q.uniform(-2, 2), q.uniform(-6, -2), q.uniform(-1, 1))))
        v2.rubble(40, cw, 2.7); v2.rocks(I, 40, cw, a, b, 2.7, kspl=1.15); sea2(a, b); go(a, b, (-30,72,7.5), (0,34,5), (-24,66,6.2), (0,32,5.4), 25, haze=(9000, '#c3d6de', .9, .7))
    def s25(a, b):
        Q.LACE[0] = 1; v2.arm(); vel(a, b, puffs=[], sw=1.7, fk=.5); [v2.burst(y, t, s_, cw, 2.9) for y, t, s_ in ((22, a-.55, 1.05), (47, a+.45, 1.25), (72, a+1.35, 1.35), (108, a-.1, 1.5), (155, a+.8, 1.6))]; sea2(a, b); go(a, b, (-20,-22,12.5), (-1,70,3), (-17,-6,10.5), (0,90,4), 23, haze=(9000, '#b4d3e4', .9, .75))
    def s31(a, b):
        Q.LACE[0] = 1; v2.arm(); vel(a, b, 40, heaps=(10,24), puffs=[], ships=((-150,420,2.2),(-260,620,1.2)), fk=.5); q = np.random.default_rng(9); c0 = float(cw(41)); I = []
        for i in range(30):
            t = a-1.6+i*.225
            if i % 4 == 3: I.append((t, (c0+q.uniform(-4, 7), 40+q.uniform(6, 15), 15.5), (q.uniform(-.6, .6), q.uniform(0, 1.2), 0), float(q.uniform(1.5, 2.3)), int((i*5) % 11), (q.uniform(-2, 2), q.uniform(-2, 2), 1)))
            else: I.append((t, (c0+q.uniform(-3.8, 3.8), 39.6, 6.5+q.uniform(0, .5)), (q.uniform(-1.6, 3.0), q.uniform(3.4, 8.0), q.uniform(1.4, 3.6)), float(q.uniform(.9, 1.8)), int((i*5) % 11), (q.uniform(-6, -2), q.uniform(-2, 2), q.uniform(-1, 1))))
        v2.rubble(40, cw, 2.7); v2.rocks(I, 40, cw, a, b, 2.7, kspl=1.1); sg(['लाखो टन','दगड आणि माती'], 21, (6,74,26), (18,0,20), AMBER, t=tm(8,'लाखो')-.05); sea2(a, b); go(a, b, (24,2,25), (3,58,3), (15,14,17), (3,62,5), 25, haze=(9000, '#b4d3e4', .9, .75))
    def s34(a, b):
        Q.LACE[0] = 1; v2.arm(); vel(a, b, 30, heaps=(12,), puffs=[], ships=((-150,420,2.2),), fk=.5, wd=DAY2); q = np.random.default_rng(11); c0 = float(cw(34)); I = []
        for i in range(15): x1, y1, T_ = c0+q.uniform(-10, 9), 30+q.uniform(-1, 10), q.uniform(1.8, 2.3); x0, y0, z0 = c0+q.uniform(-5, 6)+4, -4+q.uniform(-6, 4), 9.0; I.append((a-1.75+i*.175, (x0, y0, z0), ((x1-x0)/T_, (y1-y0)/T_, (2.7-z0)/T_+4.9*T_), float(q.uniform(1.0, 2.3)), int((i*4) % 11), tuple(q.normal(0, 3.2, 3))))
        v2.rubble(30, cw, 2.7); v2.rocks(I, 30, cw, a, b, 2.7, kspl=1.2); sea2(a, b); go(a, b, (-13,58,4.6), (1,34,7), (-11,54,4.4), (1,34,6.4), 23, haze=(9000, '#c3d6de', .9, .7))
    def s47(a, b):
        Q.LACE[0] = 1; v2.arm(); vel(a, b, puffs=[], sw=1.5, fk=.5); [v2.burst(y, t, s_, cw, 2.9) for y, t, s_ in ((24, a-.2, 1.1), (60, a+.9, 1.3), (92, a+2.1, 1.35), (134, a+.4, 1.6), (205, a+1.7, 1.9), (40, a+2.8, 1.2), (310, a+.1, 2.2))]; cp = (40,-30,46); sg(['२४० वर्षांपूर्वी'], 62, (8,250,40), cp, AMBER, t=a+.4); sea2(a, b); go(a, b, (-46,-46,30), (6,120,-6), (-34,-20,24), (6,140,-4), 24, haze=(9000, '#b4d3e4', .9, .75))
# ------------------------------------------------------------------ run
def campath(out, n):
    """exact camera rotation of every frame -> cam.json; grade.py turns the sky with it"""
    import json; s = C.scene; c = s.camera; k = [o for o in D().objects if o != c and o.type in ('MESH', 'CURVE', 'POINTCLOUD', 'VOLUME') and not o.hide_viewport]
    for o in k: o.hide_viewport = True
    R = []
    for f in range(1, n+2): s.frame_set(f); R.append([list(v) for v in c.matrix_world.to_3x3().normalized()])
    for o in k: o.hide_viewport = False
    vf = c.data.view_frame(scene=s); json.dump(dict(f=.5/max(abs(v[1]/v[2]) for v in vf), R=R), open(f'{out}/cam.json', 'w')); s.frame_set(1); print('cam', n, flush=True)
def make(name):
    reset(); a, b = CUTS[name]; T0[0] = a; pe.T0[0] = a; globals()[name](a, b); setup(bounces=4); s = C.scene; c = s.cycles; c.denoising_prefilter = 'FAST'; c.denoising_quality = 'BALANCED'; c.adaptive_min_samples = 3; c.diffuse_bounces = 1; s.frame_start = 1; face_cam(); c.transparent_max_bounces = 80 if any(o.get('face') for o in D().objects) else 24; return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), flush=True); s.view_settings.exposure = .12+S_['expo'].get(name, 0)
    if mode == 'still':
        w, h, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 6); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n
        for i, x in enumerate(sys.argv[4].split(',')): t = a+(b-a)*float(x[1:]) if x[0] == '%' else float(x); t1 = time.time(); s.frame_set(int(round(F(t)))); s.render.filepath = out.replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True); print(f'  {name} {t:.2f} {time.time()-t1:.1f}s', flush=True)
    else:
        w, h, n = [int(x) for x in sys.argv[4:7]]; s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True; im = s.render.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'DWAA' if name in FAST else 'ZIP'; W = sys.argv[7:]; s.frame_step = int(W[2]) if len(W) > 2 else (1 if name in FAST else 2); s.frame_start = int(W[0]) if W else 1; s.frame_end = int(W[1]) if W else round(b*30)-round(a*30)+(0 if name in FAST else 1)
        s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        campath(out, round(b*30)-round(a*30)+1); bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)

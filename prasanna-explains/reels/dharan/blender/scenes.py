"""one function per shot. scenes.py <shot> still out.png t[,t..] [w h spp] | render outdir w h spp [f0 f1 step]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dam import *
import json
ME = os.path.dirname(os.path.abspath(__file__)); S_ = json.load(open(ME+'/shots.json')); CUTS = S_['cuts']; WD = json.load(open(ME+'/../public/words.json')); END = S_['dur']
def tm(l, p, k=0): return [a for w, a, e, i in WD if i+1 == l and w.startswith(p)][k]
FAST = {'s05','s06','s07','s13','s22','s24','s25','s26','s28','s29','s30','s31','s32','s33','s34','s36','s37','s38','s39','s42','s43'}      # every frame rendered (moving water)
HZC = '#b3cadd'
def HZ(L=5200, c=HZC, s=.95, mx=.90): fog(L, c, s, 60, mx)
def day(**k): d = dict(rot=205, k=1.08, sun=(42, 232), e=5.0, col='#fff0d8'); d.update(k); hdri('day', **d)      # sun from downstream left: lights the dam face
def back(**k): day(**dict(dict(rot=20, sun=(44, 58)), **k))                                                        # sun from the lake side
def sect(**k): day(**dict(dict(rot=120, sun=(40, 300), e=5.4), **k))                                               # sun on the cut face
def gold(): hdri('gold', 35, 1.35, (24, 238), 5.4, '#ffd9a6')
def storm(): hdri('storm', 0, .72, (46, 250), 1.9, '#e6ebee', 5)
SY = -PI/2
def ss_(t, a, b): return float(ss(t, a, b))
def bays_water(t, v=16, gates=BAYS, vf=None, th=.9, tint='#eef3f2', c='#7fa3a2', cut=False, wide=True, body=.62, xs=None):
    top = [(-2.6,22.3)]+OG[2:8]; low = OG[5:]
    for i, x in enumerate(gates):
        a, b = x-5.35, x+5.35
        if cut:
            if x < -.1: continue
            a = max(a, .06)
        sheet(top, a, b, t, v*.7, th*1.3, amp=.14, seed=i, vf=vf, tint=tint, c=c, body=body*.8, stretch=7, alpha=lambda U, S, L: np.clip((L-S)/5, 0, 1))
    if wide: a = .06 if cut else -HW+.4; sheet(low, a, HW-.4, t, v, th*.8, amp=.34, seed=9, vf=[(q, z-15) for q, z in vf] if vf else None, tint=tint, c=c, body=body, alpha=lambda U, S, L: np.clip(np.minimum(U-a+(9 if cut else 0), HW-.4-U)/1.2, 0, 1), nx=70)
def foamriver(t, y0=-190, y1=-27, x=HW-.6, amp=1.0, **k): return churn(-x if not k.pop('cut', False) else .06, x, y0, y1, TAIL, t, amp, **k)
# ------------------------------------------------------------------ 1: build a wall
CA, CB, TG = (26,-228,62), (14,-196,49), (0,-6,13)
def valley_empty(t): day(); ground(); rocks(); river(t); HZ()
def s01(a, b):   # slabs drop into the river and make a wall
    day(); ground(level=2); rocks(); river((a, b)); t1 = tm(1,'करा')-.35; xs = np.linspace(-112, 112, 9); order = [3,4,5,2,6,1,7,0]; m = damc('#d2cec4', .55)
    for k, i in enumerate(order):
        o = ext('sl', THIN, xs[i]+.04, xs[i+1]-.04, m, None, None, .08); t = tm(1,'एक')-.55+(t1+.10-tm(1,'एक'))*k/7; keys(o, 'location', [(t-.45, (0,0,120)), (t, (0,0,0))]); vis(o, [(a-9, False), (t-.45, True)])
        for fc in fcurves(o):
            for kp in fc.keyframe_points: kp.interpolation = 'QUAD'; kp.easing = 'EASE_IN'
        if abs(xs[i]+12) < 60: smoke([(xs[i]+q*9+4, -4, 3) for q in range(3)], t-.03, t+1.7, '#dfe6e4' if abs(xs[i]+12) < 40 else '#c9ab88', .5, (8, 13), (0,-3,3), 1.8, k, (.08, .6)); C.scene['fc'] = 1
    HZ(); fly([(a, CA, TG), (b, CB, TG)], 27)
def s02(a, b):   # done, a dam
    day(); ground(level=2); rocks(); river((a, b)); thin(); sign([('धरण तयार!',1.0,GREEN)], 44, (0,-14,19), 0, GREEN, t=tm(1,'धरण')-.12); HZ(); fly([(a, (-20,-122,9), (0,0,17)), (b, (-14,-108,10), (0,0,18))], 25)
def s03(a, b):   # the lake fills behind it
    back(); ground(level=2); thin(); lake((a, b), tz=[(a, 3.0), (b, 28.5)], flow=(.2,-1.0)); HZ(); fly([(a, (74,205,72), (0,20,8)), (b, (44,168,60), (0,14,14))], 26)
# ------------------------------------------------------------------ 2: pressure breaks it
def push(a, b, t, n=6, k=.72, z0=1.0, z1=25.5, base=2.0, x=-.5, r=.95, es=1.0):
    for i, z in enumerate(np.linspace(z1, z0, n)): L = base+(FULL-z)*k; e = arrow((L+.4, z), (-1,0), L, r, RED, t+i*.13, es=es, x=x); pulse(e, t+i*.13+.55, b+.2, .07, 1.3, -i*.5)
def s04(a, b):   # deeper = harder
    sect(); section((a, b), 'thin', 28.5, [(a, 6.0), (tm(2,'तसतसा'), 24.0), (tm(2,'दाब'), 28.5)]); push(a, b, tm(2,'तळाशी')-.15); sign([('पाण्याचा दाब',1.0,WHITE)], 24, (-3,16,38), SY, RED, t=tm(2,'पाण्याचा')-.1); HZ(); fly([(a, (-104,6,22), (0,4,16)), (b, (-84,5,15), (0,4,14))], 26)
def s05(a, b):   # bottle with three holes, on the crest of the dam, lake behind
    day(sun=(40, 222)); ground(trees=.6); gravity(); lake((a, b)); B = (0,-6.62,H_+1.55); box('pl', (.19,.19,.40), (0,-6.62,H_+1.35), pbrm('concrete_wall_006', .9, '#d9d5ca', 1, .6, .006, .25, 1.6), None, .008); e = empty('bot', B); R = [(.001,.004),(.030,.004),(.036,.012),(.037,.05),(.0355,.075),(.037,.10),(.037,.15),(.0355,.165),(.037,.18),(.034,.205),(.022,.232),(.0145,.243),(.0142,.262)]; revolve('bt', R, glass('#e4f1f4', .16), e, 56, axis='Z', angle=60); revolve('cp', [(.001,.279),(.0150,.279),(.0162,.276),(.0162,.258),(.0145,.258)], simple('#1f6fd0', .35, coat=.4, name='cap', bump=.05), e, 40, axis='Z')
    wl = .212; Rw = [(.001,.006)]+[(r-.0016, z) for r, z in R[2:9]]+[(.0322,wl),(.001,wl)]; wm = pmat(('bw',), lambda: quiet((lambda n: (n.p(Base_Color=srgb('#2f9bc4'), Roughness=.05, Specular_IOR_Level=.6, Alpha=.72, Emission_Color=srgb('#1d86b5'), Emission_Strength=.18), n.m)[1])(N('bw')))); revolve('wa', Rw, wm, e, 56, axis='Z', angle=50); revolve('lb', [(.0374,.108),(.0374,.146)], simple('#f2efe6', .5, name='lbl'), e, 56, axis='Z'); 
    jm = pmat(('jet',), lambda: quiet((lambda n: (n.p(Base_Color=srgb('#9fdcf0'), Roughness=.04, Coat_Weight=.8, Emission_Color=srgb('#5fc4ea'), Emission_Strength=.45), n.m)[1])(N('jet')))); t0 = tm(2,'छिद्र')
    for i, (z, t) in enumerate(((.188, t0+.55), (.085, t0+.30), (.022, t0))):
        v = math.sqrt(2*9.8*max(.004, wl-z))*.95; yaw = (.34, .0, -.34)[i]; dr = np.array([math.cos(yaw+PI), math.sin(yaw+PI)]); P = []
        for u in np.linspace(0, .36, 22): s = .037+v*u; P.append((dr[0]*s*1.0, dr[1]*s*.35-.012, z-4.9*u*u))
        r = np.random.default_rng(i); n = 90; ph = r.uniform(0, .36, n); Vb, Fb = ico(1); sz = r.uniform(.0014, .0034, n)
        V0 = np.concatenate([Vb*q for q in sz]); o = merged('jt', Vb, Fb, TRS(np.zeros((n,3)), sz), jm, e); o.visible_shadow = False
        def up(q, P=np.array(P), ph=ph, sz=sz, o=o, t=t): u = (ph+(q-t)) % .36; ok = (q-t) > u; i_ = u/.36*21; c = np.stack([np.interp(i_, np.arange(22), P[:, k]) for k in range(3)], 1); setco(o, (c[:, None]+Vb[None]*(sz*ok)[:, None, None]*np.array([1.7,1,1])).reshape(-1, 3))
        on_frame(up); up(a); q = 13; tb = tube('js', P[:q], .0026-.0002*i, jm, e, 3); vis(tb, [(a-9, False), (t+.12, True)]); ell_o = cyl('hl', (P[0][0]*.985,P[0][1]*.9,z), (P[0][0]*1.03,P[0][1],z), .0048, simple('#14181c', .6, name='hole'), e, 14, 0); vis(ell_o, [(a-9, False), (t-.05, True)])
    bx = concrete('#d6d2c6', 1.2, 1.2); sign([('सगळ्यात जास्त जोर तळाशी',1.0,WHITE)], .42, (-.13,-6.67,B[2]+.36), 0, SKY, t=tm(2,'धार')-.1); HZ(); fly([(a, (-.02,-8.02,B[2]+.17), (-.07,-6.62,B[2]+.07)), (b, (-.10,-7.86,B[2]+.13), (-.13,-6.62,B[2]+.04))], 42, 4, [(a, 1.40), (b, 1.24)])
def s06(a, b):   # the wall is pushed off its place
    day(); ground(); rocks(); river((a, b), up=False, y1=-3); lake((a, b), 28.6, y0=-9); P = empty('pv', (0,-3,0)); thin(parent=P).location = (0,3,0); t = tm(2,'धक्क्याने')-.1; keys(P, 'location', [(t, (0,-3,0)), (t+.18, (0,-4.2,0)), (tm(2,'ढकलली'), (0,-4.6,0)), (b, (0,-8.6,0))]); keys(P, 'rotation_euler', [(t, (0,0,0)), (t+.18, (.03,0,0)), (tm(2,'ढकलली'), (.035,0,0)), (b, (.14,0,0))])
    for i, (p, q) in enumerate((((-8,-1),(-20,33)),((-14,16),(-52,30)),((10,-1),(16,33)),((13,14),(50,24)),((-16,20),(14,18)))): facecrack(jag(p, q, 22, 2.0, 20+i), -.06, .7, (t+.05*i, t+.7+.1*i), P)
    for i, (x, z) in enumerate(((-10,5),(11,6),(-17,16),(14,15))): chop_drops((x,-7,z), (0,-13,1), (a, b), 420, .30, i, life=1.3, sp=(1.6,3,1.4), spread=(.5,.5,1.4))
    mist((-22, 22), (-22, -8), (1, 4), (t, b), 10, (6, 11), .4, v=(0,-3,2)); HZ(); fly([(a, (66,-128,34), (0,-4,17)), (b, (50,-108,27), (0,-6,17))], 26)
def s07(a, b):   # it topples
    day(); ground(); rocks(500); t0 = a+.02; r = np.random.default_rng(3); m = damc('#d2cec4', .55); xs = np.linspace(-112, 112, 23); zs = [-7,1,7,13,19,25.5,32]
    for i in range(22):
        for j in range(6):
            x0, x1, z0, z1 = xs[i], xs[i+1], zs[j], zs[j+1]; q = r.uniform(-1.3, 1.3, 4); pts = [(x0+q[0]*(i > 0), z0+q[1]*.6), (x1+q[2]*.7, z0+q[1]*.4), (x1+q[0]*.8, z1+q[3]*.5*(j < 5)), (x0+q[2]*.6, z1+q[3]*.4*(j < 5))]; c = np.mean(pts, 0); xm = abs(c[0])
            o = prism('fr', [(p[0]-c[0], p[1]-c[1]) for p in pts], -1.5, 1.5, m, None, .12, (c[0],-10.1-(z0+7)*.135,c[1])); o.rotation_euler = (.14,0,0)
            if xm > 66 or (j == 0 and xm > 30): continue
            t = t0+xm/85*.55+r.uniform(0, .10)+(5-j)*.03; v = np.array([r.normal(0, 2)+np.sign(c[0])*1.5, -(17-xm*.12)*r.uniform(.7, 1.15), r.uniform(-1, 5)]); w = r.normal(0, .8, 3)+np.array([1.5+j*.22,0,0]); p0 = np.array(o.location)
            for u in np.arange(0, b+.2-t, .066): p = p0+v*u+np.array([0,0,-4.9])*u*u; p[2] = max(p[2], -1.0+r.uniform(0, .2)); o.location = p; o.rotation_euler = tuple(np.array([.14,0,0])+w*u); o.keyframe_insert('location', frame=F(t+u)); o.keyframe_insert('rotation_euler', frame=F(t+u))
    X, Y = np.meshgrid(np.arange(-75, 76, 1.5), np.arange(34, -150, -1.5)); fm = foamm((a, b), 0, 1.0, '#e6ecea', '#6f9a98', stretch=2.6, body=.42, edge=False); o = gridm('surge', X, Y, X*0, fm); lay = o.data.uv_layers.new(); li = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', li); lay.data.foreach_set('uv', np.stack([X.ravel()[li], -Y.ravel()[li]], 1).astype(np.float32).ravel()); o['uvok'] = 1; at = o.data.attributes.new('al', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.ones(X.size, np.float32)); W = np.clip((66-np.abs(X))/22, 0, 1)
    def up(q):
        u = max(0, q-t0)*1.0; c = 62.0; s = -Y-6; f = 4+c*u; hb = (24*np.clip(1-(s+10)/34, 0, 1)**1.6+3.2)*W; hb = np.where(Y > -4, np.minimum(28.6, hb+np.clip((Y+6)/40, 0, 1)*9), hb); k = np.clip((f-s+2.2*nsamp(X, 0*s+9*u, 110))/30, 0, 1); k = k*k*(3-2*k)*(s > -8); n = nsamp(X, (s-30*u)*.6, 95)+.35*nsamp(X*1.1, (s-34*u)*.6, 44); setco(o, np.stack([X, Y, np.where(hb*k > .05, hb*k+n*.55*np.sqrt(k), -4)], -1))
    on_frame(up); up(a); river((a, b), up=False, y1=-3); lake((a, b), 28.4, y0=30); chop_drops((0,-14,16), (0,-20,8), (a, b), 1500, .55, 5, life=1.4, sp=(9,7,6), spread=(26,3,8)); mist((-40, 40), (-22, -10), (2, 14), (a, b), 34, (9, 17), .42, v=(0,-38,3), life=1.2); HZ(); fly([(a, (66,-146,36), (0,-14,14)), (b, (74,-164,42), (0,-30,10))], 25)
# ------------------------------------------------------------------ 3: gravity
T7 = [(0,-7),(0,H_),(-3,H_),(-3,26.5),(-3,24.2),(-3,-3),(-3,-7)]
def morph(a, t0, t1, z=26.0):
    o = ext('mo', T7, 0, 112, damc(), None, cutm()); A, B = np.array(T7, float), np.array(GRAV, float)
    def up(t):
        k = ss_(t, t0, t1); k2 = ss_(t, t0, t0+.5); w = np.array([0,0,k2,k2,k,k,k])[:, None]; P = A*(1-w)+B*w; setco(o, np.concatenate([np.c_[np.zeros(7), P], np.c_[np.full(7, 112.), P]]))
    on_frame(up); up(a); return o
def s08(a, b):   # thin on top, wide below
    sect(); section((a, b), None, 26.0); morph(a, tm(3,'पातळ'), tm(3,'रुंद')+.35); sign([('वर पातळ',1.0,WHITE)], 20, (-2,-16,40), SY, AMBER, t=tm(3,'वरून')-.05); sign([('खाली रुंद',1.0,AMBER)], 23, (-3,-15,-15), SY, AMBER, t=tm(3,'खालून')-.05); t = tm(3,'प्रचंड'); band([(-.3,-9.2),(-29.2,-9.2)], 1.0, AMBER, -.4, (t, t+.5)); HZ(); fly([(a, (-108,-12,22), (0,-10,9)), (b, (-100,-14,13), (0,-14,5))], 25)
def s09(a, b):   # a triangle
    sect(); section((a, b), 'grav', 26.0); t = a+.05; band([(-.0,-6.6),(-.0,35.5),(-31.5,-6.6),(-.0,-6.6)], 1.3, AMBER, -.5, (t, t+.75), 1.6); HZ(); fly([(a, (-92,-15,17), (0,-14,14)), (b, (-84,-15,14), (0,-14,14))], 26)
def s10(a, b):   # its own weight
    sect(); section((a, b), 'grav'); push(a, b, a+.15, 5, .42, 3, 25, r=.7); t = tm(3,'स्वतःचंच')-.1; e = arrow((-10.5,25), (0,-1), 25, 3.1, AMBER, t, x=-1.0, es=.9); pulse(e, t+.6, b+.2, .035, 1.0); sign([('स्वतःचं वजन',1.0,AMBER)], 25, (-3,-19,39), SY, AMBER, t=tm(3,'वजन')-.15); HZ(); fly([(a, (-98,-8,20), (0,-7,16)), (b, (-86,-9,16), (0,-9,15))], 26)
def s11(a, b):   # pressed by the whole lake, and it does not move
    back(rot=60, sun=(38, 82)); ground(); gravity(); lake((a, b)); rocks(300); river((a, b), up=False, y1=-28); [arrow((52,31.2), (-1,0), 34, 2.2, RED, a+.1+i*.1, x=x, es=.9).rotation_euler.__setitem__(1, PI/2) for i, x in enumerate((-44,0,44))]; sign([('हलत नाही!',1.0,GREEN)], 40, (0,-4,46), PI, GREEN, t=tm(3,'हलवू')-.1); HZ(); fly([(a, (-64,150,66), (0,4,30)), (b, (-48,128,58), (0,2,31))], 26)
def s12(a, b):   # concept
    day(); ground(); rocks(); river((a, b), up=False, y1=-28); gravity(); lake((a, b)); HZ(); fly([(a, (-118,-150,58), (0,4,24)), (b, (-96,-158,54), (0,4,24))], 27)
# ------------------------------------------------------------------ 4: water gets under it
def s13(a, b):   # skim over the lake to the crest
    back(rot=0, sun=(34, 75)); ground(); gravity(); lake((a, b), chop=.8, flow=(.4,-2.2)); HZ(); fly([(a, (34,215,37), (0,0,30)), (b, (16,92,33.6), (0,0,31))], 25)
SEEP = [((5,-1.6),(-3,-8.4),14,1.0,3),((-3,-8.4),(-18,-9.8),18,.9,4),((-18,-9.8),(-31,-8.0),12,.8,5),((-3,-8.4),(-12,-18),12,1.5,6),((-12,-18),(-27,-15),13,1.2,7),((12,-2),(4,-15),14,1.6,8),((4,-15),(-12,-18),12,1.3,9),((22,-2),(15,-13),12,1.4,10),((15,-13),(4,-15),10,1.0,11),((-27,-15),(-40,-5),12,1.4,12)]
def seep(t=None, w=.42, upto=None, blue=True, glow_=1.3):
    """cracks in the rock; water runs through them in order of distance"""
    for i, (p, q, n, am, sd) in enumerate(SEEP):
        P, W = crackline(p, q, n*2, am, sd, w); band(P, W*1.9, '#15110e', -.10, None, 0.0, 'crk')
        if blue and (upto is None or q[0] > upto):
            d0 = 26-p[0]; t0 = t[0]+(t[1]-t[0])*max(0, d0)/68; t1 = t[0]+(t[1]-t[0])*max(1, 26-q[0])/68; band(P, W*1.15, '#38b6f0', -.16, (t0, max(t1, t0+.1)), glow_, 'wtc')
def s14(a, b):   # through the hairline cracks
    sect(); section((a, b), 'grav'); seep((tm(4,'बारीक')-.9, tm(4,'लागतं')+.3)); sign([('खडकातल्या भेगा',1.0,WHITE)], 17, (-3,-8,7.5), SY, SKY, t=tm(4,'खडकातल्या')-.05); HZ(); fly([(a, (-74,-3,4), (0,-5,-2)), (b, (-52,-10,-5), (0,-10,-7))], 27)
def s15(a, b):   # lifts from below
    sect(); section((a, b), 'grav'); seep((a-9, a-8)); t = tm(4,'थेट')-.45; es = [arrow((-3.5-i*5.6,-22), (0,1), 14.0-i*1.3, 1.15, SKY, t+i*.09, x=-.8) for i in range(5)]; [pulse(e, t+.6+i*.09, b+.2, .08, 1.5, -i*.6) for i, e in enumerate(es)]; sign([('खालून वर दाब',1.0,WHITE)], 25, (-4,-15,38), SY, SKY, t=tm(4,'खालून')-.05); HZ(); fly([(a, (-100,-13,8), (0,-13,1)), (b, (-94,-14,5), (0,-14,0))], 26)
def follow(K):
    """the lake closes up behind a dam that moves away: K = [(t, dy)]"""
    for o in C.scene.objects:
        if o.type == 'MESH' and (o.name.startswith('lake') or o.name.startswith('wf')) and max(v.co.y for v in o.data.vertices) > 100: x, _, z = o.location; keys(o, 'location', [(t, (x, dy, z)) for t, dy in K], True)
def s16(a, b):   # slides off its base
    sect(); e = section((a, b), 'grav'); seep((a-9, a-8)); t = tm(4,'स्वतःच्याच'); keys(e, 'location', [(a, (0,0,0)), (t, (0,0,.25)), (t+.2, (0,-1.2,.55)), (tm(4,'निसटू')-.05, (0,-1.8,.55)), (b, (0,-7.0,.4))]); keys(e, 'rotation_euler', [(t, (0,0,0)), (b, (.028,0,0))]); follow([(a, 0), (t, 0), (t+.2, -1.3), (tm(4,'निसटू')-.05, -2.0), (b, -7.9)]); smoke([(-3+q*.1,-31-q,-1) for q in range(8)], t, b+.6, '#b9a589', .5, (4, 8), (0,-3,3), 1.6, 3); C.scene['fc'] = 1; arrow((30,14), (-1,0), 27, 2.4, RED, t-.2, x=-1); sign([('निसटतंय!',1.0,RED)], 22, (-3,-18,40), SY, RED, t=tm(4,'निसटू')-.1); HZ(); fly([(a, (-92,-14,12), (0,-13,12)), (b, (-86,-17,10), (0,-16,12))], 26)
# ------------------------------------------------------------------ 5: grout curtain and gallery
def front(t, fill=None):
    """ground sliced along the upstream face: the rock under the dam seen from the lake side"""
    f = 1.8; X, Y = np.meshgrid(np.arange(-250.2, 251, f), np.arange(-460, 1.0, f)); Y[-1] = 1.0; Z = dh(X, Y); gridm('near', X, Y, Z, landm(31)); q = 15.0; X2, Y2 = np.meshgrid(np.arange(-2700, 2701, q), np.arange(-2400, -14, q)); cx, cy = (X2[:-1,:-1]+X2[1:,1:])/2, (Y2[:-1,:-1]+Y2[1:,1:])/2; Z2 = dh(X2, Y2); gridm('far', X2, Y2, Z2-1.2, landm(31), ~((np.abs(cx) < 235)&(cy > -445))); xs = np.arange(-1400, 1401, 1.5); gridm('cf', np.stack([xs, xs]), np.full((2, len(xs)), 1.02), np.stack([np.full(len(xs), -140.), dh(xs, xs*0+1.0)]), rockface('damf', 21)); gravity()
    P, S = cached(('pts', VER, 3), lambda: [0, 0]); k = P[:, 1] < -5; grove(P[k], S[k], 'gr', 4, 6000, 2, '#4a6326', '#9aab52')
HX = np.arange(-39, 39.1, 6.0)
def s17(a, b):   # drill deep holes
    back(rot=0, sun=(44, 28), e=4.6); front((a, b)); st = simple('#c9ced2', .25, 1.0, name='rod', bump=.05); yl = simple('#f0a81c', .35, coat=.5, name='rig'); dk = simple('#0f0d0b', .95, name='bore_')
    for i, x in enumerate(HX):
        t0 = tm(5,'जमिनीत')-.75+abs(x)/39*.5; t1 = tm(5,'पाडून')+.25; g = float(dh(np.array([x]), np.array([1.]))[0]); D_ = 36+g; z0 = min(g, 6)
        h = box('hl', (1.5,.12,1.0), (x,1.08,0), dk, None, 0); h.data.transform(Matrix.Translation((0,0,-.5))); keys(h, 'location', [(t0, (x,1.08,g))]); keys(h, 'scale', [(t0, (1,1,.01)), (t1, (1,1,D_))], True)
        e = empty('rod', (x,1.35,g)); cyl('rd', (0,0,0), (0,0,60), .34, st, e, 12, 0); revolve('bit', [(.001,-1.3),(.55,-.5),(.72,.2),(.72,.9),(.34,1.2)], yl, e, 16, axis='Z'); [box('fl', (.95,.12,.5), (0,0,1.6+q*1.6), st, e, 0, (0,.5,q*.9)) for q in range(18)]; bake(e); keys(e, 'location', [(t0, (x,1.35,g+1)), (t1, (x,1.35,-36))], True); keys(e, 'rotation_euler', [(a-.1, (0,0,0)), (b+.1, (0,0,26*(b-a)))], True)
        smoke([(x,2.2,g+.5)]*2, t0, b+.4, '#bda88c', .45, (3, 5), (0,2,2.5), 1.6, 40+i)
    C.scene['fc'] = 1; sign([('खोल छिद्रं',1.0,WHITE)], 30, (0,7,24), PI, AMBER, t=tm(5,'खोल')-.1); HZ(); fly([(a, (22,104,14), (0,0,2)), (b, (10,88,-2), (0,0,-7))], 25)
def s18(a, b):   # fill them with cement: a wall inside the ground
    back(rot=0, sun=(44, 28), e=4.6); front((a, b)); dk = simple('#0f0d0b', .95, name='bore_'); gm = pbrm('concrete_wall_006', 9, '#ece4d2', 1, .8, .10, .15, 1.9, None, True, .2)
    for i, x in enumerate(HX):
        g = float(dh(np.array([x]), np.array([1.]))[0]); D_ = 36+g; box('hl', (1.5,.12,D_), (x,1.08,g-D_/2), dk, None, 0); c = cyl('gr', (0,0,0), (0,0,1), .92, gm, None, 20, 0); c.location = (x,1.15,-36); t0 = tm(5,'घट्ट')-.55+abs(x)/39*.35; keys(c, 'scale', [(t0, (1,1,.01)), (tm(5,'आतल्या')-.1, (1,1,D_))], True)
        t = tm(5,'आतल्या')+abs(x)/39*.45; w = box('cw', (6.04,1.7,1.0), (x,1.05,0), gm, None, 0); w.data.transform(Matrix.Translation((0,0,.5))); w.location = (x,1.05,-36); w.scale = (1,1,D_-.4); keys(w, 'scale', [(t-.03, (.01,.2,D_-.4)), (t+.55, (1,1,D_-.4))])
    sign([('सिमेंटची भिंत',1.0,WHITE)], 34, (0,7,-15), PI, GREEN, t=tm(5,'भिंत')-.05); HZ(); fly([(a, (10,88,0), (0,0,-6)), (b, (-14,94,8), (0,0,-3))], 25)
def curtain(): box('gc', (60,1.7,33), (29.7,-4.0,-7-16.4), pbrm('concrete_wall_006', 5, '#cfd6d8', 1, .5, .06, .15, 1.55, None, True, .2), None, .05); band([(-4,-7),(-4,-39.7)], 2.3, GREEN, -.05, None, .55)
def s19(a, b):   # concept: the curtain stops the water
    sect(); section((a, b), 'grav'); seep((a-9, a-8), upto=-4); curtain(); HZ(); fly([(a, (-84,-3,2), (0,-5,-5)), (b, (-74,-4,-2), (0,-5,-7))], 26)
def s20(a, b):   # a little still gets through
    sect(); section((a, b), 'grav'); seep((a-9, a-8), upto=-4); curtain(); t = tm(5,'थोडं')-.3; P, W = crackline((-4.8,-12), (-9.5,-6.4), 22, .6, 31, .22); band(P, W*2, '#15110e', -.10, None, 0, 'crk'); band(P, W*1.2, '#38b6f0', -.16, (t, t+.9), 1.4, 'wtc'); sign([('थोडी गळती',1.0,WHITE)], 9.5, (-2,-9,3.2), SY, SKY, t=tm(5,'पाणी')-.1); HZ(); fly([(a, (-46,-5,-6), (0,-6,-5)), (b, (-34,-7,-4), (0,-7,-4.5))], 27)
GY, GZ = -7.0, 1.0; GAL = [(GY-1.25,GZ),(GY-1.25,GZ+2.0)]+[(GY-1.25*math.cos(q), GZ+2.0+1.25*math.sin(q)) for q in np.linspace(.2, PI-.2, 11)]+[(GY+1.25,GZ+2.0),(GY+1.25,GZ)]
def facex(outer, holes, m, x=0.0): from mathutils.geometry import tessellate_polygon; L = [[Vector((a, b, 0)) for a, b in outer]]+[[Vector((a, b, 0)) for a, b in h] for h in holes]; T = tessellate_polygon(L); P = [p for l in L for p in l]; return mesh('fx', [(x,p.x,p.y) for p in P], T, m, None, False)
def gallery(t, L=100, lit=1.0):
    """section dam with a real tunnel in its belly"""
    n = len(GRAV); V = [(x,y,z) for x in (0,112) for y, z in GRAV]; mesh('gr', V, [(i,(i+1) % n,n+(i+1) % n,n+i) for i in range(n)], damc(), None, True, angle=30); parapets(0, 112); facex(GRAV, [GAL], cutm()); c = pbrm('concrete_wall_008', 3.2, '#d9d4c8', 1, .7, .05, .3, 1.35, None, True, .12); tube_yz('gt', GAL, 0, L, c, nx=30); mesh('gf', [(0,GY-1.25,GZ),(L,GY-1.25,GZ),(L,GY+1.25,GZ),(0,GY+1.25,GZ)], [(0,1,2,3)], pbrm('concrete_floor_02', 2.5, '#b9b4a8', 1, .6, .03, .3, 1.0, None, True, .45), None, False); box('end', (.3,4,5), (L,GY,GZ+1.6), c, None, 0)
    wm = water('#2f7f96', '#6fb9c8', .05, 3.0, t, .5); box('dr', (L,.42,.03), (L/2,GY+.92,GZ+.03), wm, None, 0); box('dk', (L,.10,.20), (L/2,GY+.66,GZ+.10), concrete('#c9c4b8', 2, 1.2), None, .02); st = simple('#e0a92a', .4, coat=.4, name='rail'); cyl('hr', (0,GY-1.12,GZ+1.0), (L,GY-1.12,GZ+1.0), .028, st, None, 8, 0); [cyl('hp', (x,GY-1.12,GZ), (x,GY-1.12,GZ+1.0), .02, st, None, 6, 0) for x in np.arange(1, L, 2.5)]; [cyl('pp', (x,GY+1.20,GZ+.2), (x,GY+1.20,GZ+2.3), .055, simple('#7f8a90', .4, .7, name='pipe'), None, 10, 0) for x in np.arange(3, L, 3)]; tube('cb', [(0,GY-1.0,GZ+2.55),(L,GY-1.0,GZ+2.55)], .035, simple('#22252a', .6, name='cable'), None, 1, False)
    for i, x in enumerate(np.arange(2.0, L, 5.0)): box('lb', (.9,.14,.07), (x,GY,GZ+3.16), glow('#fff0d8', 16), None, .01); area((x,GY,GZ+3.0), 130*lit, '#ffeed6', .8, (x,GY,GZ)) if i < 9 else None
def s21(a, b):   # fly into the tunnel in the belly of the dam
    sect(); section((a, b), None, trees=.6); curtain(); gallery((a, b)); HZ(); t = tm(5,'पोटातच'); g = lambda x, z=1.75: (x, GY, GZ+z); [chop_drops((x,GY+.95,GZ+2.5), (0,0,-.3), (a, b), 60, .018, i, life=.68, sp=(.04,.04,.1), spread=(.03,.03,.05)) for i, x in enumerate((9,15,22,30))]; sign([('लांब बोगदा',1.0,AMBER)], 1.5, (27,GY,GZ+2.45), SY, AMBER, t=tm(5,'बोगदे')-.3); cam([(a, (-74,-12,11), (0,-9,6)), (t-.1, (-17,GY-.2,GZ+2.2), (6,GY,GZ+1.75)), (t+.55, g(1.0), g(16)), (b, g(18), g(40, 1.6))], 24, 8, [(a, 70), (t, 18), (t+.6, 12), (b, 13)])
def s22(a, b):   # concept: the gallery in the section
    sect(); section((a, b), None, trees=.6); curtain(); gallery((a, b), lit=1.6); P, W = crackline((-4.8,-12), (-7.5,GZ), 22, .5, 31, .16); band(P, W*2, '#38b6f0', -.16, None, 1.2, 'wtc'); chop_drops((-.1,GY+.95,GZ+.1), (-3.0,0,.2), (a, b), 120, .05, 3, life=.9, sp=(.4,.1,.2), spread=(.1,.12,.03)); HZ(); fly([(a, (-34,-13,9), (0,-8,3.4)), (b, (-26,-11.5,7.4), (0,-8,3.0))], 26)
# ------------------------------------------------------------------ 6: flood over the top
FL = dict(c='#6e5a40', c2='#8d7654')
def s23(a, b):   # monsoon, the river rises
    storm(); ground(lush=1.5, wet=.6, leaf=('#33501c','#7a9442')); gravity(); lake((a, b), tz=[(a, 26.5), (b, 31.4)], chop=1.5, flow=(.3,-6.5), foam=.02, **FL); r = np.random.default_rng(3); sign([('महापूर!',1.0,WHITE)], 34, (-4,16,49), PI, RED, t=tm(6,'महापूर')-.1); HZ(1500, '#a9b4ba', .8, .93); fly([(a, (52,196,62), (0,10,24)), (b, (30,150,50), (0,4,30))], 25)
OV = [(1.5,32.7),(-1,32.75),(-6.0,32.7),(-7.6,32.0),(-8.4,29.5),(-9.0,26.0),(-10.6,22.8),(-30.2,-2.0)]
def over(t, x=94, cut=False, v=15, th=.6, body=.40): return sheet(OV, .06 if cut else -x, x, t, v, th, amp=.30, tint='#e6dcc8', c='#8a6f4c', body=body, seed=4, nx=150, alpha=lambda U, S, L: np.clip((x-np.abs(U))/5, 0, 1)*np.clip(1.0-.5*np.clip((np.abs(U)-60)/34, 0, 1), 0, 1), stretch=9)
def flood(t, dam=True, **k): storm(); ground(lush=1.5, wet=.6, leaf=('#33501c','#7a9442'), **k); gravity(lamps=False); lake(t, 32.9, chop=1.5, flow=(.3,-6.5), foam=.02, y0=1.2, **FL); river(t, up=False, y1=-24, z=2.6, chop=1.9, flow=(0,-8), foam=.12, **FL)
def s24(a, b):   # it pours over the whole crest
    flood((a, b)); over((a, b)); churn(-44, 44, -170, -25, 2.8, (a, b), 1.7, tint='#e2d8c4', c='#86694a', body=.42, v=11); mist((-42, 42), (-46, -28), (3, 9), (a, b), 18, (9, 17), .40, '#d9dad4'); HZ(1500, '#a9b4ba', .8, .93); fly([(a, (62,-150,52), (0,-8,19)), (b, (46,-126,42), (0,-8,19))], 26)
def s25(a, b):   # the edge breaks away
    flood((a, b)); over((a, b), v=17, body=.30, th=.35); r = np.random.default_rng(5); n = 24; m = pbrm('concrete_wall_008', 3, '#cfc8b8', 1, .9, .1, .3, 1.3); Vb = np.array([(x,y,z) for x in (-1,1) for y in (-1,1) for z in (-1,1)], float)+np.random.default_rng(8).uniform(-.35, .35, (8,3)); Fb = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    for i in range(n):
        x = r.uniform(-26, 30); t = r.uniform(a-.3, b-.2); s = r.uniform(.4, 1.2); o = merged('ch', Vb, Fb, TRS([(0,0,0)], [[s*1.4,s,s*.8]]), m); o.data.set_sharp_from_angle(angle=.5); v = np.array([r.normal(0, 1.2), r.uniform(-9, -5), r.uniform(0, 3)]); p0 = np.array([x,-7.6,31.0])
        for u in np.arange(0, 2.0, .1): p = p0+v*u+np.array([0,0,-4.9])*u*u; o.location = p; o.rotation_euler = (u*4+i,u*3,u*2); o.keyframe_insert('location', frame=F(t+u)); o.keyframe_insert('rotation_euler', frame=F(t+u))
        vis(o, [(a-9, False), (t, True)])
    chop_drops((0,-10,30), (0,-9,2), (a, b), 900, .22, 5, life=1.2, sp=(2,2.5,2), spread=(26,.7,1), col='#efe9dc'); mist((-20, 30), (-24, -14), (12, 20), (a, b), 8, (7, 12), .3, '#d9dad4'); sign([('कडा तुटतेय',1.0,WHITE)], 17, (2,-9,41), 0, RED, t=tm(6,'कडा')-.1); HZ(1500, '#a9b4ba', .8, .93); fly([(a, (24,-54,42), (3,-8,29)), (b, (17,-46,37), (2,-10,27))], 25)
def s26(a, b):   # and eats the ground at the foot
    A = lambda t: 13*ss_(t, a-.3, b-.2); hole = lambda x, y, t: A(t)*np.exp(-((y+42)/11)**2)*np.clip((48-np.abs(x))/16, 0, 1)*(1+.25*np.sin(x*.4)); flood((a, b), hole=hole); over((a, b), v=17); churn(-42, 42, -120, -26, 2.6, (a, b), 2.4, tint='#e2d8c4', c='#86694a', body=.42, v=13); r = np.random.default_rng(3); chop_drops((0,-40,2), (0,-9,17), (a, b), 130, .60, 7, life=2.4, sp=(5,5,5), spread=(24,5,1), rock=pbrm('rock_face_03', 2, '#9a8468', .9, .9, .1, .6, 1.0)); chop_drops((0,-38,3), (0,-8,14), (a, b), 1400, .26, 8, life=2.0, sp=(5,4,5), spread=(28,5,1), col='#efe9dc'); mist((-38, 38), (-50, -32), (3, 9), (a, b), 16, (8, 15), .4, '#cfc8ba'); sign([('जमीन कोरली जातेय',1.0,WHITE)], 38, (3,-30,44), 0, RED, t=tm(6,'जमीन')-.1); HZ(1500, '#a9b4ba', .8, .93); fly([(a, (52,-122,30), (0,-36,10)), (b, (36,-104,22), (0,-38,9))], 25)
# ------------------------------------------------------------------ 7: gates
def damday(t, gates=0.0, basin=False, lakez=FULL, sky=None, water_=True, trees=1.0, **k):
    (sky or day)(); ground(trees=trees, pit=-80 if basin else -36); rocks(700, y=(-330, -96 if basin else -40)); river(t, up=False, y1=-79 if basin else -33); e, G = spillway(gates=gates, basin=basin, **k); lake(t, lakez, y0=-3.3); return e, G
def s27(a, b):   # five gates drop into the middle
    e, G = damday((a, b)); t0, t1 = tm(7,'नियंत्रित')-.45, tm(7,'बसवा')-.4
    for i, g in enumerate((G[2], G[1], G[3], G[0], G[4])): p = tuple(g.location); t = t0+(t1-t0)*i/4.5; keys(g, 'location', [(t-.05, (p[0],p[1],p[2]+58)), (t+.42, p)]); vis(g, [(a-9, False), (t-.05, True)])
    sign([('दरवाजे',1.0,WHITE)], 30, (0,-22,45), 0, AMBER, t=tm(7,'दरवाजे')-.1); HZ(); fly([(a, (46,-132,50), (0,-6,21)), (b, (26,-104,42), (0,-6,22))], 26)
def lift(G, t0, t1, r=.50): [keys(g, 'rotation_euler', [(t0+i*.06, (0,0,0)), (t1+i*.06, (r,0,0))]) for i, g in enumerate(G)]
def front_drops(vf, t, n=170, s=.09, seed=4):
    """spray that rides on the running water front of every bay"""
    P = np.array([(-2.6,22.3)]+OG[2:]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; r = np.random.default_rng(seed); N_ = n*len(BAYS); x = np.repeat(BAYS, n)+r.uniform(-5, 5, N_); ph = r.uniform(0, .5, N_); off = r.normal(-1.2, 1.1, N_); vz = r.uniform(.8, 3.4, N_); sz = s*r.lognormal(-.3, .45, N_)*.42; Vb, Fb = ico(1); o = merged('drops', Vb, Fb, TRS(np.zeros((N_, 3)), sz), simple('#f2f7f7', .25, name='drp', emit='#f2f7f7', es=.10)); o.visible_shadow = False
    def up(q): u = (q-t[0]+ph) % .5; w = np.interp(q, *zip(*vf))-.6+off; k = sz*np.clip(w*2, 0, 1)*np.clip(u*12, 0, 1)*np.clip((.5-u)*8, 0, 1); c = np.stack([x, np.interp(w, d, P[:, 0])-.25-u*1.2, np.interp(w, d, P[:, 1])+.25+vz*u-4.9*u*u], 1); setco(o, (c[:, None]+Vb[None]*k[:, None, None]).reshape(-1, 3))
    on_frame(up); up(t[0]); return o
def s28(a, b):   # they lift, water starts
    vf = [(a-1, -3), (a+.12, -1), (b, 25), (b+1, 60)]; e, G = damday((a, b)); lift(G, a-.25, b+.3); bays_water((a, b), 14, vf=vf); front_drops(vf, (a, b)); HZ(); fly([(a, (10,-46,33), (0,-8,24)), (b, (7,-40,30), (0,-9,23))], 26)
def pour(t, basin=False, sky=None, gates=.5, v=17, trees=1.0, mistn=20, op=.40, tr=True):
    e, G = damday(t, gates, basin, sky=sky, trees=trees); bays_water(t, v)
    if basin: churn(-HW+.6, HW-.6, -96, -30, TAIL, t, 1.5, (.55, 1.2), v=6, prof=lambda S: 2.4*np.exp(-((S-16)/9)**2)-1.2*np.clip(1-S/6, 0, 1)); churn(-34, 34, -230, -80, TAIL, t, .35, (.05, .55), v=4, body=.45); mist((-30, 30), (-58, -38), (2, 6), t, mistn//2, (6, 11), op*.8)
    else: churn(-HW+.6, HW-.6, -200, -29, TAIL, t, 2.0, (.18, .7), v=9); mist((-32, 32), (-50, -30), (2, 9), t, mistn, (8, 16), op)
    return e
def s29(a, b):   # all five open
    pour((a, b)); HZ(); fly([(a, (-78,-150,62), (0,-14,16)), (b, (-48,-132,50), (0,-14,16))], 26)
def s30(a, b):   # concept
    pour((a, b)); HZ(); fly([(a, (54,-112,34), (0,-14,15)), (b, (44,-104,31), (0,-14,15))], 26)
# ------------------------------------------------------------------ 8: the falling water hits like a hammer
def s31(a, b):   # down from a hundred feet
    pour((a, b)); t = tm(8,'शंभर')-.1; m = glow(AMBER, 2.2); o = cyl('dm', (0,0,0), (0,0,1), .34, m, None, 10, 0); o.location = (15.5,-39,1.8); keys(o, 'scale', [(t, (1,1,.01)), (t+.5, (1,1,30.4))]); [box('dt', (2.6,.5,.5), (15.5,-39,z), m, None, 0) for z in (1.8, 32.2)]; sign([('१०० फूट',1.0,AMBER)], 14, (5.5,-42,27), .05, AMBER, t=t+.15); HZ(); cam([(a, (16,-66,56), (2,-14,20)), (t+.5, (12,-84,40), (5,-20,16)), (b, (6,-88,13), (2,-26,7))], 25, 11)
def s32(a, b):   # the blow
    pour((a, b), mistn=30, op=.5); chop_drops((0,-36,2.5), (0,-10,13), (a, b), 2200, .24, 5, life=1.9, sp=(5,5,4.5), spread=(26,4,.8)); HZ(); fly([(a, (12,-92,9), (0,-28,9)), (b, (7,-80,7.5), (0,-28,9))], 24)
HOLE = lambda A: (lambda x, y, t: A(t)*np.exp(-(np.where(y > -40, (y+40)/8.5, (y+40)/14))**2)*np.clip((44-np.abs(x))/14, 0, 1))
def spsec(t, A=None, basin=False, z=FULL, blocks=True):
    ground(True, 31, 1.0, HOLE(A) if A else None, pit=-80 if basin else None); cutrock(hole=HOLE(A) if A else None); rocks(300, cut=True, y=(-330, -100)); p = empty('pv', (0,-33,-7)); e = empty('dam', (0,33,7), p); spillway(0, 112, e, .5, basin, blocks, cut=True); lake(t, z, cut=True, y0=-3.3); waterface(t, -3.2, 520, z, zb=-30, x=.05); yt = -33.4 if not basin else -33.4; river(t, True, up=False, y1=-79.2 if basin else -33); waterface(t, -470, yt, TAIL, c='#4f9a94', c2='#23585c', zb=-30, x=.05); P = np.array(OG[1:]); band([(y-.3, zz+.55) for y, zz in P], 1.5, '#e9f1f0', -.05, None, .35, 'nap'); return p, e
def skirt(t, y0, y1, amp, fade, v, x=-.05):
    """cut face of the foam: closes the gap between churn() and the section water"""
    ys = np.linspace(y1, y0, 130); n = len(ys); S = y1-ys; q_ = S/(y1-y0); e = np.clip(1-np.clip((q_-fade[0])/(1.0001-fade[0]), 0, 1)**fade[1], 0, 1)**.8
    V = [(x,y,z) for y in ys for z in (-.4, 1.4, 2)]; Fc = [(3*i+k, 3*i+3+k, 3*i+4+k, 3*i+1+k) for i in range(n-1) for k in (0, 1)]; o = mesh('sk', V, Fc, foamm(t, v, stretch=1.6, body=.66), None, False, uv=[(V[j][2]*1.5, -V[j][1]) for f in Fc for j in f]); o['uvok'] = 1; o.visible_shadow = False; o.data.attributes.new('al', 'FLOAT', 'POINT').data.foreach_set('value', np.tile(np.float32([0, 1, 1]), n))
    def up(q): dt = q-t[0]; w = .8*nsamp(2*dt+0*S, S-v*dt, 46)+.35*nsamp(-2*dt+0*S, S-v*1.4*dt, 21); Q = np.empty((3*n, 3)); Q[:, 0] = x; Q[:, 1] = np.repeat(ys, 3); Q[0::3, 2] = TAIL-1.5*(.35+.65*e); Q[1::3, 2] = TAIL-.12; Q[2::3, 2] = TAIL+.16+min(amp, 1.0)*.55*e*np.maximum(w+.6, -.1); setco(o, Q)
    on_frame(up); up(t[0]); return o
def s33(a, b):   # a hole opens under the foot
    sect(); A = lambda t: 17*ss_(t, tm(8,'पायाखाली')-.5, tm(8,'पडू')+.4); spsec((a, b), A); bays_water((a, b), 17, cut=True); churn(.06, HW-.6, -130, -29, TAIL, (a, b), 2.0, (.2, .7), v=9, solid=True); skirt((a, b), -130, -29, 2.0, (.2, .7), 9); r = np.random.default_rng(2); chop_drops((3,-40,0), (0,-8,13), (tm(8,'पायाखाली')-.3, b), 60, .45, 7, life=2.2, sp=(2,5,3), spread=(3,5,1), rock=pbrm('rock_face_03', 2, '#9a8468', .9, .9, .1, .6, 1.0)); chop_drops((8,-38,2), (0,-8,11), (a, b), 700, .20, 6, life=1.6, sp=(3,4,3), spread=(7,4,.6)); mist((2, 26), (-48, -34), (2, 6), (a, b), 9, (5, 9), .32); sign([('मोठा खड्डा',1.0,WHITE)], 21, (-3,-36,24), SY, RED, t=tm(8,'खड्डा')-.15); HZ(); fly([(a, (-88,-28,16), (0,-27,8)), (b, (-70,-33,2), (0,-33,1))], 26)
def s34(a, b):   # and the whole dam starts to go
    sect(); A = lambda t: 17+3*ss_(t, a, b); p, e = spsec((a, b), A); bays_water((a, b), 17, cut=True, wide=False); churn(.06, HW-.6, -130, -29, TAIL, (a, b), 2.2, (.2, .7), v=9, solid=True); skirt((a, b), -130, -29, 2.2, (.2, .7), 9); t = tm(8,'हळूहळू')-.35; keys(p, 'rotation_euler', [(a, (0,0,0)), (t, (.012,0,0)), (b, (.13,0,0))]); keys(p, 'location', [(a, (0,-33,-7)), (t, (0,-33,-7.2)), (b, (0,-35,-10.5))]); follow([(a, 0), (t, 0), (b, -4.2)]); [band(jag(q0, q1, 20, 1.4, i), .55, '#17130f', -.12, (t-.4+.12*i, t+.4+.12*i), 0, 'ck').__setattr__('parent', e) for i, (q0, q1) in enumerate((((-1,14),(-24,-2)),((-9,18),(-13,-6)),((-1,5),(-16,1))))]; chop_drops((8,-38,2), (0,-8,11), (a, b), 700, .20, 6, life=1.6, sp=(3,4,3), spread=(7,4,.6)); mist((2, 26), (-48, -34), (2, 6), (a, b), 9, (5, 9), .32); sign([('कोसळतंय!',1.0,RED)], 24, (-3,-36,40), SY, RED, t=tm(8,'कोसळू')-.15); HZ(); fly([(a, (-92,-24,14), (0,-22,11)), (b, (-86,-27,11), (0,-24,10))], 26)
# ------------------------------------------------------------------ 9: stilling basin
def s35(a, b):   # concrete teeth and a curved floor
    day(); ground(pit=-80); rocks(400, y=(-330, -96)); river((a, b), up=False, y1=-79.2, z=1.0); e, G = spillway(basin=False, wallsz=8); lake((a, b), y0=-3.3); [ext('tw2', [(-35,-7),(-35,8),(-78,8),(-78,-7)], s*(HW+1.1)-1.1, s*(HW+1.1)+1.1, damc(), None, None, .08) for s in (-1, 1)]; B = basin_(e, -HW, True); t0 = tm(9,'मोठे')-.35; r = np.random.default_rng(3)
    for (x, y), q in zip(BLK, B): t = t0+abs(x)/34*.5+(-36-y)/30*.45; p = tuple(q.location); keys(q, 'location', [(t, (p[0],p[1],-4.5)), (t+.35, (p[0],p[1],.35)), (t+.45, p)]); vis(q, [(a-9, False), (t, True)])
    sign([('सिमेंटचे अडथळे',1.0,WHITE)], 32, (0,-58,15), 0, AMBER, t=tm(9,'अडथळे')-.15, out=tm(9,'खास')-.1); t = tm(9,'वळणदार')-.3; m = N('cv'); 
    for x in (-19.8,-6.6,6.6,19.8):
        P = [(x,y-.25,z+.45) for y, z in OG[6:]]+[(x,-40,-.4),(x,-47,-.4)]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(P), axis=0), axis=1))]; V = [(x+s*.55,p[1],p[2]) for p in P for s in (-1,1)]; o = mesh('cl', V, [(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(P)-1)], None, None, False, uv=[c for i in range(len(P)-1) for c in ((d[i]/d[-1],0),(d[i]/d[-1],1),(d[i+1]/d[-1],1),(d[i+1]/d[-1],0))]); o['uvok'] = 1; o.visible_shadow = False; n = N('cvl'); s = n.add('SeparateXYZ'); n.l.new(n.coord('UV'), s.inputs[0]); v = n.add('Value'); [(v.outputs[0].__setattr__('default_value', q), v.outputs[0].keyframe_insert('default_value', frame=F(tt))) for tt, q in ((t, 0.), (t+.8, 1.001))]; n.p(Base_Color=srgb(GREEN), Emission_Color=srgb(GREEN), Emission_Strength=1.6, Alpha=n.math('LESS_THAN', s.outputs[0], v.outputs[0])); o.data.materials.append(quiet(n.m))
    sign([('वळणदार तळ',1.0,GREEN)], 28, (0,-40,17), 0, GREEN, t=t+.15); HZ(); fly([(a, (30,-128,34), (0,-46,4)), (b, (14,-108,22), (0,-42,5))], 25)
def s36(a, b):   # the jump: speed breaks on the spot
    sect(); spsec((a, b), None, True); bays_water((a, b), 17, cut=True); pr = lambda S: 4.6*np.exp(-((S-19)/9.5)**2)-1.9*np.clip(1-S/7, 0, 1); churn(.0, HW-.6, -100, -30, TAIL, (a, b), 1.5, (.55, 1.1), v=6, prof=pr, solid=True); ys = np.linspace(-30, -79, 60); wf = foamm((a, b), 7, stretch=1.6, body=.62, c='#5fa7a6'); V = [(-.10,y,z) for y in ys for z in (-.8, 0)]; o = mesh('jf', V, [(2*i,2*i+2,2*i+3,2*i+1) for i in range(59)], wf, None, False, uv=[c for i in range(59) for c in ((0,-ys[i]),(0,-ys[i+1]),(5,-ys[i+1]),(5,-ys[i]))]); o['uvok'] = 1; o.data.attributes.new('al', 'FLOAT', 'POINT').data.foreach_set('value', np.ones(120, np.float32)); S = -30-ys
    def up(q): dt = q-a; e_ = np.clip(1-np.clip((S/70-.55)/.4501, 0, 1)**1.1, 0, 1)**.8; h = TAIL+.12+pr(S)+.55*e_*np.maximum(.8*nsamp(2*dt+0*S, S-6*dt, 46)+.35*nsamp(-2*dt+0*S, S-8.4*dt, 21)+.6, -.1); f = np.where(ys < -76.5, 2.4, np.where(ys < -74, .2, -.8)); Q = np.empty((120, 3)); Q[:, 0] = -.02; Q[0::2, 1] = ys; Q[1::2, 1] = ys; Q[0::2, 2] = f; Q[1::2, 2] = np.maximum(h, f+.1); setco(o, Q)
    on_frame(up); up(a); chop_drops((9,-46,5), (0,-2,7), (a, b), 900, .17, 6, life=1.3, sp=(3,4,2.2), spread=(8,7,.6)); mist((3, 26), (-56, -40), (4, 7), (a, b), 8, (5, 8), .28, v=(0,-1,2)); [ext('bk', [(y,-1.2),(y,2.7),(y-.9,2.7),(y-3.4,-1.2)], -.6, .3, cutm('#efd9a6')) for y in (-50, -60)]; ext('bk', [(-35,-1.2),(-38.6,1.0),(-38.6,-1.2)], -.6, .3, cutm('#efd9a6')); sign([('वेग मोडला',1.0,WHITE)], 21, (-3,-54,17), SY, GREEN, t=tm(9,'मोडतो')-.35); HZ(); fly([(a, (-76,-40,14), (0,-38,9)), (b, (-64,-48,9), (0,-46,5.5))], 26)
def s37(a, b):   # calm river
    pour((a, b), True, mistn=12); HZ(); fly([(a, (30,-34,46), (4,-112,2)), (b, (22,-66,38), (2,-160,2))], 25)
def s38(a, b):   # concept
    pour((a, b), True, mistn=16); HZ(); fly([(a, (-66,-150,30), (0,-42,9)), (b, (-54,-142,27), (0,-42,9))], 26)
# ------------------------------------------------------------------ 10: what it gives
def s39(a, b):   # the lake under control
    pour((a, b), True, mistn=10); HZ(); fly([(a, (-104,-176,96), (0,20,18)), (b, (-70,-150,88), (0,34,20))], 26)
def protos_city():
    O = []; q = np.random.default_rng(4)
    for i in range(10):
        w, d, h = q.uniform(13, 24), q.uniform(12, 20), (10,13,16,22,28,34,13,19,40,10)[i]; e = empty('bp', (0,0,-950)); m = wall(('#e3d3b8','#d9c3b0','#cfd5d6','#e9dfc8','#d3b8a2')[i % 5], .0, (3.2,3.1), '#46525c'); cc = concrete('#cfc8ba', 6, 1.1); box('b', (w,d,h), (0,0,h/2), m, e, 0); box('t', (w+.6,d+.6,1.0), (0,0,h), cc, e, 0); box('l', (4,4,3.2), (w*.15,0,h+1.9), cc, e, 0); [cyl('k', (x,3,h+.5), (x,3,h+2.6), 1.1, simple('#1d5f9c' if i % 2 else '#22262a', .5, name='tank%d' % (i % 2)), e, 10, 0) for x in (-w*.3,-w*.12)]; bake(e); o = [c for c in e.children][0]; o.parent = None; o.location = (0,0,-950); O.append(o)
    return O
def s40(a, b):   # drinking water for the city
    day(); gm = pbrm('leafy_grass', 14, '#d2d49a', .8, .6, .3, .8, 1.5); quad(-3000, 3000, -3000, 5000, 0, gm); far_h = np.meshgrid(np.arange(-4000, 4001, 60.), np.arange(1500, 4200, 60.)); gridm('hl', *far_h, np.clip((far_h[1]-1700)/900, 0, 1)*(120+nz(*far_h, 900, 5, 4)*120), landm(-50)); r = np.random.default_rng(7); g = 34; gx, gy = np.meshgrid(np.arange(-700, 701, g), np.arange(-60, 1500, g)); x, y = gx.ravel()+r.uniform(-4, 4, gx.size), gy.ravel()+r.uniform(-4, 4, gx.size); k = (np.abs(gx.ravel()) % 170 > 20)&(gy.ravel() % 204 > 20)&(np.hypot(x, y) > 40)&(r.uniform(0, 1, x.size) < .82); n = k.sum(); scatter('city', protos_city(), np.stack([x[k], y[k], x[k]*0], 1), r.uniform(.8, 1.15, n), R=r.integers(0, 4, n)*PI/2, idx=r.choice(10, n))
    ra = asphaltm(6, .9); [box('r', (9,1700,.1), (q*170+0,700,.05), ra, None, 0) for q in range(-4, 5)]; [box('r', (1500,9,.1), (0,q*204,.07), ra, None, 0) for q in range(0, 7)]; tx, ty = r.uniform(-600, 600, 5000), r.uniform(-90, 1200, 5000); kk = (np.abs((np.abs(tx)+85) % 170-85) > 7)&(np.abs((ty+102) % 204-102) > 7)&(np.hypot(tx, ty) > 24); grove(np.stack([tx, ty, tx*0-.1], 1)[kk], r.uniform(.5, 1.1, kk.sum()), 'ct', 4, 5000, 1, '#4a6326', '#9aab52')
    e = empty('tank', (0,0,0)); c = concrete('#e2ddd0', 6, 1.3); bl_ = simple('#2a78b8', .5, coat=.2, name='bluep', bump=.1); [cyl('lg', (8.6*math.cos(q),8.6*math.sin(q),0), (7*math.cos(q),7*math.sin(q),27), .62, c, e, 12, 0) for q in np.arange(8)*PI/4]; [revolve('br', [(8.6-i*.52-.4,z-.4),(8.6-i*.52+.4,z-.4),(8.6-i*.52+.4,z+.4),(8.6-i*.52-.4,z+.4),(8.6-i*.52-.4,z-.4)], c, e, 40, axis='Z') for i, z in enumerate((8,16,24))]; revolve('bw', [(.01,26),(7.4,26),(10.6,30),(10.8,37),(10.4,37.6)], c, e, 56, axis='Z'); revolve('bb', [(10.86,33.0),(10.88,35.2)], bl_, e, 56, axis='Z'); revolve('dm', [(10.6,37.4),(8.5,39.4),(5,40.8),(.01,41.4)], c, e, 56, axis='Z'); cyl('pp', (0,0,0), (0,0,26), .8, bl_, e, 16, 0); sign([('पिण्याचं पाणी',1.0,WHITE)], 30, (0,-4,49), 0, SKY, t=a+.1); HZ(3200); fly([(a, (32,-86,46), (0,8,36)), (b, (20,-78,43), (0,8,36))], 25)
def s41(a, b):   # canals for the fields
    day(); r = np.random.default_rng(3)
    def fm():
        n = N('fields'); o = n.coord('Object'); b_ = n.add('TexBrick'); m = n.add('Mapping'); n.l.new(o, m.inputs[0]); m.inputs['Rotation'].default_value = (0,0,.12); m.inputs['Scale'].default_value = (.018,)*3; n.l.new(m.outputs[0], b_.inputs['Vector']); b_.inputs['Color1'].default_value = (0,0,0,1); b_.inputs['Color2'].default_value = (1,1,1,1); b_.inputs['Mortar'].default_value = (.5,.5,.5,1); b_.inputs['Mortar Size'].default_value = .016; b_.inputs['Scale'].default_value = 1.0; g, _, h = scan(n, 'leafy_grass', 6, '#d8e09a', .8, None, .95, 1.6); g2, _, _ = scan(n, 'sparse_grass', 9, '#e6d79a', .9, None, .8, 1.9, False); c = n.mix(n.ramp(b_.outputs[0], .1, .55, srgb('#6f9a35'), srgb('#b9c25a')), g, g2) if False else n.mix(n.ramp(b_.outputs[0], .30, .75), g, g2); c = n.mix(.35, c, n.ramp(b_.outputs[0], .1, .9, srgb('#5c8f2c'), srgb('#c3bd58'))); s = n.add('SeparateXYZ'); n.l.new(m.outputs[0], s.inputs[0]); rows = n.math('SINE', n.math('MULTIPLY', s.outputs[0], 260.0)); c = n.mix(n.math('MULTIPLY', n.math('GREATER_THAN', rows, .35), .28), c, srgb('#3d5a20')); c = n.mix(b_.outputs[1], c, srgb('#8f7750')); n.p(Base_Color=c, Roughness=.95); n.bump(n.math('ADD', h, rows), .6, .3); return n.m
    m = pmat(('fields',), fm); [quad(*q, 0, m) for q in ((-2500,-11,-300,3000),(11,2500,-300,3000))]; X, Y = np.meshgrid(np.arange(-4000, 4001, 60.), np.arange(1700, 4200, 60.)); gridm('hl', X, Y, np.clip((Y-1800)/900, 0, 1)*(130+nz(X, Y, 900, 5, 4)*120), landm(-50)); c = concrete('#d3cec0', 5, 1.25, 0); [prism('bk', [(s*4.5,-2.2),(s*9.2,.55),(s*11.6,.55),(s*12.6,-.4),(s*4.5,-2.6)], -300, 3000, c, None, 0) for s in (-1, 1)]; quad(-9, 9, -300, 3000, -.55, waterm((a, b), '#1f6d7c', '#3f9a98', .5, flow=(0,3.0))); box('rd', (5,3300,.1), (16.5,1350,.05), pbrm('dirt_aerial_02', 8, '#d2b08c', .9, .5, .1, .8, 1.2), None, 0); y = np.arange(-40, 1500, 13.); P = np.concatenate([np.stack([np.full(len(y), 22.)+r.normal(0, .8, len(y)), y+r.normal(0, 2, len(y)), y*0], 1), np.stack([r.uniform(-700, 700, 700), r.uniform(80, 1700, 700), np.zeros(700)], 1)]); P = P[(np.abs(P[:, 0]) > 20)]; grove(P, r.uniform(.6, 1.1, len(P)), 'fl', 4, 9000, 1, '#4a6326', '#9aab52'); HZ(3200); fly([(a, (-6,-46,26), (0,50,2)), (b, (-4,-30,24), (0,70,2))], 24)
def s42(a, b):   # turbine makes power
    hdri('day', 205, .55, (40, 215), 2.4); st = pmat(('steel',), lambda: (lambda n: (n.p(Base_Color=n.mix(n.noise(.8, 6, .7, n.coord('Object')), srgb('#8d989f'), srgb('#c4ccd0')), Roughness=n.math('ADD', .20, n.math('MULTIPLY', n.noise(3, 5, .7, n.coord('Object', (1,1,6))), .28)), Metallic=.95), n.m)[1])(N('steel'))); bl_ = simple('#2d6ea6', .38, coat=.4, name='tblue', bump=.08); yl = simple('#e8a31d', .4, coat=.4, name='tyel', bump=.05); fl = pbrm('concrete_floor_02', 5, '#cfc9bd', 1, .5, .03, .3, 1.15); w = concrete('#ddd8cb', 5, 1.25); box('fl', (60,60,1), (0,10,-3.5), fl, None, 0); box('wl', (60,1,22), (0,26,7), w, None, 0); [box('wn', (4.5,.3,9), (x,25.4,8), glow('#d6ecff', 1.6), None, 0) for x in (-18,-9,0,9,18)]; [box('col', (1.4,1.6,22), (x,24.8,7), w, None, .05) for x in (-22.5,-13.5,-4.5,4.5,13.5,22.5)]
    e = empty('run', (0,0,0)); 
    for i in range(15):
        q0 = 2*PI*i/15; V, Fc = [], []
        for u in np.linspace(0, 1, 7):
            for v in np.linspace(0, 1, 6): R_ = 3.6-1.6*u*(1-.25*v); an = q0+u*.95+v*.35; V.append((R_*math.cos(an), R_*math.sin(an), 1.35-2.1*v*(.45+.55*u)))
        for i_ in range(6):
            for j in range(5): Fc.append((i_*6+j, i_*6+j+1, i_*6+j+7, i_*6+j+6))
        o = mesh('bl', V, Fc, st, e, True, angle=80); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .10
    revolve('cr', [(.01,2.0),(1.2,1.95),(2.2,1.62),(3.65,1.38),(3.65,1.52),(2.3,1.85),(1.2,2.3),(.01,2.35)], st, e, 72, axis='Z', angle=40); revolve('bd', [(3.6,-.62),(3.75,-.62),(3.05,-1.5),(2.9,-1.5),(3.6,-.62)], st, e, 72, axis='Z'); cyl('sh', (0,0,2.2), (0,0,10), .62, st, e, 32, .03); revolve('cp', [(.62,5.2),(1.15,5.2),(1.15,5.7),(.62,5.7)], yl, e, 40, axis='Z'); [cyl('bt', (.95*math.cos(q),.95*math.sin(q),5.7), (.95*math.cos(q),.95*math.sin(q),5.9), .08, st, e, 8, 0) for q in np.arange(10)*PI/5]; bake(e); keys(e, 'rotation_euler', [(a, (0,0,0)), (b, (0,0,-2*PI*.85*(b-a)))], True)
    for i in range(18): q = 2*PI*i/18; g = box('gv', (.95,.14,1.35), (4.35*math.cos(q),4.35*math.sin(q),.72), bl_, None, .04, (0,0,q+.95))
    V, Fc = [], []; ns = 64; k = 20      # open spiral case
    for i in range(ns+1):
        q = 2*PI*i/ns*.93+.4; r0 = 1.9-1.45*i/ns; Rm = 4.9+r0
        for j in range(k+1): z = PI*.5+PI*2*.62*j/k+.25; V.append(((Rm+r0*math.cos(z))*math.cos(q), (Rm+r0*math.cos(z))*math.sin(q), .7+r0*math.sin(z)))
    for i in range(ns): Fc += [(i*(k+1)+j, i*(k+1)+j+1, (i+1)*(k+1)+j+1, (i+1)*(k+1)+j) for j in range(k)]
    o = mesh('sc', V, Fc, bl_, None, True, angle=80); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .16; X, Y = [], []; t = (a, b); aa = np.linspace(.4, .4+2*PI*.93, 97); r0_ = 1.9-1.45*(aa-.4)/(2*PI*.93); A_ = np.repeat(aa[:, None], 12, 1); Q = 3.75+(4.9+r0_*1.72-3.75)[:, None]*np.linspace(0, 1, 12)[None]; fm = foamm(t, 9, stretch=3.0, body=.40, c='#3f93b0', edge=False, op=.96); o = gridm('sw', Q*np.cos(A_), Q*np.sin(A_), Q*0+.35, fm); lay = o.data.uv_layers.new(); li = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', li); lay.data.foreach_set('uv', np.stack([Q.ravel()[li]*1.3, -A_.ravel()[li]*5.4], 1).astype(np.float32).ravel()); o['uvok'] = 1; o.data.attributes.new('al', 'FLOAT', 'POINT').data.foreach_set('value', np.ones(Q.size, np.float32)); on_frame(lambda q: setco(o, np.stack([Q*np.cos(A_), Q*np.sin(A_), .30+.10*nsamp(Q*1.3, A_*5.4+9*(q-a), 6)], -1)))
    revolve('gn', [(1.4,8.6),(5.2,8.6),(5.4,9.0),(5.4,12.4),(5.0,12.9),(1.4,12.9)], yl, None, 72, axis='Z', angle=30); [box('gr', (.35,.5,3.2), (5.45*math.cos(q),5.45*math.sin(q),10.7), bl_, None, .04, (0,0,q)) for q in np.arange(16)*PI/8]; [cyl('cl', (5.6*math.cos(q),5.6*math.sin(q),-3), (5.0*math.cos(q),5.0*math.sin(q),8.6), .28, w, None, 14, 0) for q in np.arange(4)*PI/2+.9]; area((-9,-12,12), 2600, '#fff0d8', 7, (0,0,1)); area((10,-6,7), 1300, '#d6ecff', 5, (0,0,1)); sign([('वीज',1.0,AMBER)], 3.6, (-1.1,-6.2,6.9), -.1, AMBER, t=tm(10,'वीज')-.15); cam([(a, (3.6,-15.0,8.4), (0,0,2.4)), (b, (-3.4,-13.6,7.4), (0,0,3.0))], 24, 5.6, [(a, 14.5), (b, 13)])
# ------------------------------------------------------------------ 11: the whole thing, then back to the river
def s43(a, b): pour((a, b), True, gold, mistn=14); HZ(6000, '#e2cdb6', .95, .85); fly([(a, (40,-150,46), (0,-10,19)), (b, (70,-262,96), (0,0,12))], 26)
def s44(a, b):   # ends exactly on the first frame
    day(); ground(level=2); rocks(); river((END, END+1)); HZ(); k = 1.35; d = Vector(CA)-Vector(CB); fly([(a, tuple(Vector(CA)+d*(b-a)/3.1*k), TG), (b, CA, TG)], 27)
def cover_(a, b): pour((a, b), True, mistn=16); HZ(); fly([(a, (-70,-168,66), (0,-14,22)), (b, (-70,-168,66), (0,-14,22))], 25)
# ------------------------------------------------------------------ run
def clear_lens(a, b, r=16.0):
    """no foliage closer than r metres to the camera path; instances no frame can see are removed"""
    s = C.scene; P = []; M = []; cd = s.camera.data; ty = 18/cd.lens*1.10; tx = ty*9/16*1.08+.03
    for f in np.linspace(F(a), F(b), 14): s.frame_set(int(f)); w = s.camera.matrix_world; P.append(tuple(w.translation)); M.append(np.array(w.inverted()))
    s.frame_set(1); P = np.array(P); m = np.concatenate([P, (P[1:]+P[:-1])/2]); tot = [0, 0]
    for o in list(D().objects):
        if o.type != 'MESH' or 'sc' not in o.data.attributes or not o.modifiers: continue
        me = o.data; n = len(me.vertices); v = np.empty(n*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); A = {}
        for k, t in (('sc', np.float32), ('rz', np.float32), ('ix', np.int32)): q = np.empty(n, t); me.attributes[k].data.foreach_get('value', q); A[k] = q
        c = v+np.array([0,0,4.5])*A['sc'][:, None]; d = np.min([np.linalg.norm(c-p, axis=1) for p in m], 0); see = np.zeros(n, bool)
        for w in M: q = c@w[:3, :3].T+w[:3, 3]; z = -q[:, 2]; see |= (z > -12)&(np.abs(q[:, 0]) < np.maximum(z, 0)*tx+18)&(np.abs(q[:, 1]) < np.maximum(z, 0)*ty+18)
        k = np.nonzero((d >= r*np.clip(A['sc']*1.3, .35, 1.4))&see)[0]; tot[0] += n; tot[1] += len(k); nm = D().meshes.new(me.name+'c'); nm.vertices.add(len(k)); nm.vertices.foreach_set('co', v[k].ravel())
        for q, t in (('sc', 'FLOAT'), ('rz', 'FLOAT'), ('ix', 'INT')): nm.attributes.new(q, t, 'POINT').data.foreach_set('value', A[q][k])
        o.data = nm
    print('plants', tot, flush=True)
def make(name):
    reset(); trees.MATS = MATS; UPD.clear(); a, b = CUTS[name]; T0[0] = a; pe.T0[0] = a; globals()[name](a, b); setup(bounces=4); s = C.scene; c = s.cycles; c.denoising_prefilter = 'FAST'; c.denoising_quality = 'BALANCED'; c.adaptive_min_samples = 3; c.diffuse_bounces = 2 if name in ('s21','s22','s42') else 1; s.frame_start = 1
    for o in D().objects:
        if o.name.startswith(('sign','sb','se','pic')): o.visible_shadow = False
    s.camera.data.clip_end = 9000; clear_lens(a, b); hook()
    if s.get('fc'): face_cam()
    c.transparent_max_bounces = 64 if s.get('fc') else 12; return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True); s.view_layers[0].use_pass_vector = mode != 'still'
    if mode == 'still':
        w, h, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n
        for i, x in enumerate(sys.argv[4].split(',')): t = a+(b-a)*float(x[1:]) if x[0] == '%' else float(x); t1 = time.time(); s.frame_set(int(round(F(t)))); s.render.filepath = out.replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True); print(f'  {name} {t:.2f} {time.time()-t1:.1f}s', flush=True)
    else:
        w, h, n = [int(x) for x in sys.argv[4:7]] if len(sys.argv) > 6 else (720, 1280, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True; im = s.render.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'DWAA' if name in FAST else 'ZIP'; W = sys.argv[7:]; s.frame_step = int(W[2]) if len(W) > 2 else (1 if name in FAST else 2); s.frame_start = int(W[0]) if W else 1; s.frame_end = int(W[1]) if W else int(math.ceil((b-a)*30))+2
        s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)

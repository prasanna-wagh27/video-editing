"""38 shots of the villa-hisab reel. usage: python3 scenes.py <shot> still <out.png> <sec,sec..|mid> [w h spp] | python3 scenes.py <shot> render <outdir> [w h spp] [f0 f1 [step]]
Real places at real size (taja-dairy), bright colours and fast cuts (vadapav-brand). Cues are words: w('s12', 'वीकेंड'), so a new voice re-times everything.
Money is to scale: one bundle = ₹10,000 in every table shot (₹50,000 in s04-s05)."""
import sys, os, json, time, importlib.util; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from villa import *
from PIL import Image, ImageDraw, ImageFont
_s = importlib.util.spec_from_file_location('pscenes', HERE+'/../../petrol-pump/blender/scenes.py'); PS = importlib.util.module_from_spec(_s); _s.loader.exec_module(PS)
P, pop, vis, drop, slide, go, key_, walk, hop, F, linear = PS.P, PS.pop, PS.vis, PS.drop, PS.slide, PS.go, PS.key_, PS.walk, PS.hop, PS.F, PS.linear
SJ = json.load(open(HERE+'/shots.json')); CUTS = {k: tuple(v) for k, v in SJ['cuts'].items()}; WD = SJ['words']
CAST, FILL = [], 6.0
def P(*a, **k): CAST.append(1); return PS.P(*a, **k)
def w(s, t, end=False, n=0): r = [x for x in WD if x[3] == s and x[0].strip("',.-!?").startswith(t)][n]; return r[2 if end else 1]
AMIT, CARE, AGENT = 'h08', 'w02', 'sachin'; FT = lambda s, k=700: ImageFont.truetype(f'{HERE}/../fonts/Anek-{k}.ttf', s)
def png(name, fn): p = f'{UI}/{name}.png'; (None if os.path.exists(p) else fn().save(p)); return p
def cam(a, b, p0, t0, p1, t1, lens=30, f=None, focus=None, punch=.0):
    """drift from p0 to p1 with a fast start (cut energy) and a soft landing"""
    K = []
    for q in range(9): u = q/8; e = .55*(1-(1-u)**3)+.45*u; K.append((F(a)+(F(b)-F(a))*u, tuple(Vector(p0).lerp(Vector(p1), e)), tuple(Vector(t0).lerp(Vector(t1), e))))
    d = focus or (Vector(p1)-Vector(t1)).length; c = camera(K, lens, f, d)
    if ZONE[0] and p1[2] < 3.2: tufts(p0, p1, ZONE[0])
    if CAST and d < 7:
        l = light('AREA', (0,0,0), FILL*d*d, '#fff3e2', max(1.0, d*.35)); l.parent = c; l.location = (.25*d,.22*d,.0); l.rotation_euler = (-.20,.22,0)
    return c
def pic(p, wd, loc, rot=(PI/2,0,0), parent=None, emit=.12, rough=.55, alpha=True): im = Image.open(p); return card(p, wd, wd*im.size[1]/im.size[0], loc, rot, parent, emit, rough, alpha)
def tag(txt, sz, loc, col='#e5267d', fg='#ffffff', parent=None, rot=0, emit=.05): return label(txt, sz, loc, (PI/2,0,rot), fg, parent, bg=col, pad=(.45,.12), rad=.22, emit=emit)
ZONE = [None]; YARD = (-12,12,-60,PY0-1.03,None)
def day(**k): sky(**{**SUN, **k.pop('sk', {})}); ZONE[0] = YARD if not k.get('dry') else None; site(**k)
# ------------------------------------------------------------------ poolside table
TZ, TY = .78, -6.15
def ttable(x=0, y=TY, wd=1.7, d=.95):
    e = empty('tbl', (x,y,TZ)); W = TEAK('#c98545', .34); [box('tp', (wd,d/6-.004,.045), (0,-d/2+d/12+i*d/6,-.0225), W, e, .007) for i in range(6)]; [box('tl', (.07,.07,.74), (sx*(wd/2-.10),sy*(d/2-.09),-.41), W, e, .008) for sx in (-1,1) for sy in (-1,1)]; [box('ta', (wd-.2,.025,.09), (0,sy*(d/2-.09),-.09), W, e, .004) for sy in (-1,1)]; return e
def deskset(sk=None, **k):
    day(sk=sk or {}, trees=True, **k); ZONE[0] = None; plane('dk2', -8.6, 8.6, -9.5, PY0-1.0, .036, TILE('#f0e2c8', '#cdb994', (1.1,1.1), .4, False)); ttable(); light('AREA', (-1.0,TY-1.1,TZ+1.3), 16, '#fff2dc', 1.0, (0,TY,TZ)); 
def money(n, cols=3, x=0, y=TY, frac=0, s=1.35, seed=0, dy=0):
    """n bundles of ₹10,000 (thin: 20 notes of 500) in `cols` neat columns; returns list bottom -> top, column by column rows"""
    r = np.random.default_rng(seed); th = .0115; out = []; me = env.bundle_mesh(round(th, 4))
    for i in range(n+(1 if frac else 0)):
        c, lv = i % cols, i//cols; o = link(D().objects.new('bundle', me if i < n else env.bundle_mesh(round(th*max(.3, frac), 4)))); o.location = (x+(c-(cols-1)/2)*.166*s+r.normal(0,.0022), y+dy+r.normal(0,.0022), TZ+.001+lv*(th+.0010)*s); o.rotation_euler = (0,0,r.normal(0,.035)); o.scale = (s,)*3; out.append(o)
    return out
def plate(txt, loc, sz=.10, col='#0d6e6e', fg='#ffffff', parent=None, up=.0):
    """number plate on the table; up = height of the brass posts, so it reads above the pile in front of it"""
    e0 = empty('plt0', loc, parent); e = empty('plt', (0,0,up), e0); [cyl('ps', (s*.16,.015,0), (s*.16,.015,up+.03), .008, BRASS(), e0, 12) for s in (-1,1)] if up else None; o = label(txt, sz, (0,-.012,sz*.95), (PI/2-.10,0,0), fg, e, bg=col, pad=(.45,.16), rad=.16, emit=.10, border='#ffd873'); wd = max(v.co.x for v in o.data.vertices)*2; box('bk', (wd*.97,.012,sz*1.45), (0,.0,sz*.95), simple('#0b3a3a', .4, name='pbk'), e, .004, rot=(-.10,0,0)); box('ft', (wd*.55,.07,.018), (0,.02,.009), BRASS(), e0, .005); return e0
def note_rain(a, b, n=26, x=2.2, y0=0, z0=3.6, seed=0, zend=.1, v=1.5):
    r = np.random.default_rng(seed)
    for i in range(n):
        o = env.note_sheet(None, .6); X, Y, ph, sp = r.uniform(-x,x), y0+r.uniform(-1.4,1.4), r.uniform(0,1), r.uniform(.8,1.25)*v; o.scale = (1.5,)*3
        for q in range(int(F(a)), int(F(b))+3, 2): t = (q-F(a))/30; z = z0-((ph*z0+sp*t) % (z0-zend)); o.location = (X+.16*math.sin(t*3+i), Y, z); o.rotation_euler = (t*2.6+i, .7*math.sin(t*3.1+i), t*1.3+i*2); o.keyframe_insert('location', frame=q); o.keyframe_insert('rotation_euler', frame=q)
        linear(o)
        for fc in fcurves(o):   # wrap-around must not streak across the frame
            ks = fc.keyframe_points
            for k0, k1 in zip(ks, ks[1:]):
                if fc.data_path == 'location' and fc.array_index == 2 and k1.co[1]-k0.co[1] > .5: k0.interpolation = 'CONSTANT'
def confetti(a, b, n=70, x=2.6, y0=0, z0=3.4, seed=1):
    r = np.random.default_rng(seed); M = [simple(c, .5, name='cf'+c, emit=c, es=.25) for c in (PINK,YELO,TEAL,CORAL,LIME)]
    for i in range(n):
        o = mesh('cf', [(-.022,-.014,0),(.022,-.014,0),(.022,.014,0),(-.022,.014,0)], [(0,1,2,3)], M[i % 5], smooth=False); X, Y, zz, sp = r.uniform(-x,x), y0+r.uniform(-1.2,1.2), r.uniform(.6,z0+1.2), r.uniform(.5,1.0)
        for q in range(int(F(a))-1, int(F(b))+3, 3): t = (q-F(a))/30; o.location = (X+.12*math.sin(t*4+i),Y,zz-sp*t); o.rotation_euler = (t*7+i,t*5+i*2,i); o.keyframe_insert('location', frame=q); o.keyframe_insert('rotation_euler', frame=q)
        linear(o)
def floaty(o, a, b, z=PZ, amp=.02, dx=0, dy=0, spin=.05, seed=0):
    """bob on the water"""
    L = Vector(o.location); r0 = o.rotation_euler[2]
    for q in range(int(F(a))-1, int(F(b))+4, 4): t = (q-F(a))/30; o.location = (L.x+dx*t, L.y+dy*t, L.z+amp*math.sin(t*2.1+seed)); o.rotation_euler = (.03*math.sin(t*1.7+seed), .03*math.cos(t*1.9+seed), r0+spin*t); o.keyframe_insert('location', frame=q); o.keyframe_insert('rotation_euler', frame=q)
def guests(a, k=1.0, late=None):
    """weekend crowd around the pool"""
    L = [P('cust2', 'm_cheer_01', (-3.6,3.1,.04), .25, F(a), 20), P('w24', 'f_gestic_talk_neutral_01', (-2.5,3.4,.04), -.35, F(a), 10), P('w21', 'f_gestic_listen_relaxed_01', (-1.6,3.2,.04), .55, F(a), 30), P('v20', 'm_gestic_laugh_loud', (2.2,3.1,.04), .15, F(a), 15), P('w23', 'f_gestic_talk_neutral_01', (3.1,3.4,.04), -.5, F(a), 50), P('staff1', 'm_claphands_01', (5.9,.2,.04), 1.0, F(a), 25)]
    L += [P('w22', 'f_gestic_talk_neutral_01', (-1.22,-4.62,.04), -.45, F(a), 40), P('cust1', 'm_cheer_01', (1.30,-4.66,.04), .35, F(a), 14)]
    return L
# ------------------------------------------------------------------ calendar board (7 columns, Monday first): Fri-Sat-Sun of 4 weeks = 12 nights
CW, CH = .30, .285
def calboard(loc, rot=0, title='महिना'):
    e = empty('cal', loc, None, (0,0,rot)); W = TEAK('#c98545'); X, Z = 7*CW, 5*CH; box('bb', (X+.22,.05,Z+.74), (0,.035,Z/2+.95), simple('#fffaf0', .6, name='calb'), e, .02); [box('bf', (.07,.08,Z+.86), (s*(X/2+.14),.03,Z/2+.95), W, e, .01) for s in (-1,1)]; [box('bf', (X+.34,.08,.07), (0,.03,z), W, e, .01) for z in (.95-.40,Z+.95+.40)]; [box('lg', (.07,.07,.62), (s*(X/2-.1),.05,.28), W, e, .01) for s in (-1,1)]
    label('महिन्याच्या ३० रात्री', .185, (0,.004,Z+1.12), (PI/2,0,0), '#ffffff', e, bg=PINK, pad=(1.3,.12), rad=.1); D_ = ['सोम','मंगळ','बुध','गुरु','शुक्र','शनि','रवि']; T = []
    for i, d in enumerate(D_): label(d, .098, ((i-3)*CW,.004,Z+.90), (PI/2,0,0), '#c2185b' if i > 3 else '#4a5560', e)
    for i in range(30): c, r_ = i % 7, i//7; T.append(((c-3)*CW, .0, .95+Z-.13-(r_+.5)*CH+.02, i))
    return e, T
def tile(e, T, i, col, fg='#ffffff', y=0.0, sub=None):
    x, _, z, _ = T[i]; g = empty('tl', (x,y-.012,z), e); box('t', (CW-.028,.026,CH-.028), (0,0,0), simple(col, .38, coat=.4, name='ct'+col), g, .012); label('०१२३४५६७८९'[(i+1)//10]+'०१२३४५६७८९'[(i+1) % 10] if i > 8 else '०१२३४५६७८९'[i+1], .115, (0,-.0142,.02 if sub else 0), (PI/2,0,0), fg, g); (label(sub, .052, (0,-.0142,-.088), (PI/2,0,0), fg, g) if sub else None); return g
def flip(g, t, away=False, d=.16):
    f = F(t)
    for ff, r, s in (((f-1,0,1),(f,0,1),(f+d*30,PI/2,1),(f+d*30+1,PI/2,.0001)) if away else ((f-1,-PI/2,.0001),(f,-PI/2,1),(f+d*30*.8,.16,1.06),(f+d*30*1.3,0,1))): g.rotation_euler = (r,0,0); g.keyframe_insert('rotation_euler', frame=ff); g.scale = (s,)*3; g.keyframe_insert('scale', frame=ff)
WKND = [i for i in range(28) if i % 7 > 3]; EMP, FUL, GLD = '#e4ded2', '#17a05a', '#ff9e0f'
# ------------------------------------------------------------------ shots
def s01(a, b):   # hook: drone over the estate, swooping down and round towards the pool
    day(amp=1.1); estate(); car((12.1,-3.0,.03), PI/2, '#ffffff', 'suv'); f = flamingo((1.4,-2.0,.02), 2.5, 1.2); floaty(f, a, b); r = ring((-1.6,-1.2,-.02), CORAL, .52); floaty(r, a, b, seed=2); K = []
    for q in range(13):
        u = q/12; e = 1-(1-u)**1.9; an = math.radians(-128+52*e); R = 47-23.5*e; K.append((F(a)+(F(b)-F(a))*u, (R*math.cos(an)+1.0, R*math.sin(an)+3.0, 31-19.5*e), (.6*e, 5.0-1.0*e, 3.4-1.0*e)))
    camera(K, 27, 11, 30)
def s02(a, b):   # a tray of cash on the water, bundles fly off one by one
    day(); e = empty('tray', (0,-2.9,PZ+.04)); W = TEAK('#c98545'); box('t', (1.25,.62,.05), (0,0,0), W, e, .015); [box('r', (1.25,.03,.08), (0,s*.31,.04), W, e, .01) for s in (-1,1)]; [box('r', (.03,.62,.08), (s*.61,0,.04), W, e, .01) for s in (-1,1)]; floaty(e, a, b, dx=.10, spin=.06, amp=.015); B = env.stack((0,0,.027), 24, (4,2), 0, e, 1.75); t = w('s02','पैसे')
    for i, o in enumerate(reversed(B[6:])): L = Vector(o.location); f0 = F(t-.10+i*.040); [(setattr(o, 'location', L+Vector(((i % 5-2)*.22*u,.1*u,2.2*u*u))), setattr(o, 'rotation_euler', (u*(2+i % 3),u*1.5,u)), o.keyframe_insert('location', frame=f0+u*15), o.keyframe_insert('rotation_euler', frame=f0+u*15)) for u in (0,.25,.5,.75,1)]
    cam(a, b, (-.95,-6.0,1.12), (0,-2.6,.35), (.30,-5.4,.95), (.05,-2.6,.42), 30, 7, 2.7)
def ledger():
    im = Image.new('RGB', (1500, 1060), '#fffdf4'); d = ImageDraw.Draw(im)
    for y in range(190, 1040, 76): d.line([40,y,1460,y], fill='#bcd3ea', width=3)
    d.line([170,0,170,1060], fill='#ee7d8a', width=4); d.line([750,0,750,1060], fill='#d8d2c2', width=10); d.text((455,120), 'खरा हिशोब', font=FT(118,800), fill='#c2185b', anchor='mm'); [d.text((210,y), s, font=FT(74), fill='#22406e', anchor='lm') for s, y in (('कमाई',305),('कमिशन',457),('साफसफाई',609),('पगार',761),('हप्ता',913))]; [d.text((1230,y), '?', font=FT(84,800), fill='#c2185b', anchor='mm') for y in (305,457,609,761,913)]; return im
def calc(loc, rot=0):
    e = empty('calc', loc, None, (0,0,rot)); box('b', (.15,.20,.022), (0,0,.011), simple('#20404f', .35, coat=.5, name='clb'), e, .008); box('s', (.125,.040,.004), (0,.068,.023), simple('#a9c7a0', .2, coat=.6, name='cls'), e, .002); label('१,८०,०००', .024, (.05,.068,.0256), (0,0,0), '#1b2a1c', e, align='RIGHT'); [box('k', (.026,.020,.010), (-.048+i*.032,.028-j*.027,.025), simple((CORAL if i == 3 else '#f4f1e8'), .4, name='ck%d' % (i == 3)), e, .004) for i in range(4) for j in range(4)]; return e
def s03(a, b):
    deskset(); g = empty('lg', (-.12,TY-.05,TZ+.002), None, (0,0,.06)); box('cv', (.80,.57,.014), (0,0,.007), simple('#b3202c', .5, name='lcv'), g, .004); pic(png('ledger', ledger), .77, (0,0,.0155), (0,0,0), g, .05); c = calc((.40,TY-.10,TZ+.001), -.18); c.scale = (1.35,)*3; pn = empty('pn', (.17,TY-.12,TZ+.03), None, (0,0,-.5)); cyl('p', (0,-.10,0), (0,.09,.012), .0062, simple('#1550b0', .25, coat=.8, name='pen'), pn, 16); cyl('pt', (0,-.125,-.003), (0,-.10,0), .0022, BRASS(), pn, 10, 0, .006); drop(g, a+.12, .22, .16); drop(c, w('s03','खरा'), .25, .15); drop(pn, w('s03','हिशोब'), .2, .14); [ell('gl', (0,0,0), (.001,)*3, FRM(), None)]; cam(a, b, (-.35,TY-1.55,TZ+1.10), (0,TY+.03,TZ+.02), (.0,TY-1.30,TZ+1.02), (.03,TY-.06,TZ+.02), 30, 8, 1.4)
def plot(stk=True):
    sky(**SUN); ZONE[0] = (-12,12,-60,.95,None) if stk else None; plane('lawn', -120, 120, -60, 48, -.012, LAWN()); sahyadri(); [palm((x,y,0), h, s, 1.25) for x, y, h, s in ((-7.5,9,6.4,0),(8.2,8,6.8,2),(-10.5,3.5,5.4,1),(11,13,8,5))]; [tree(k, (x,y,-.1), h) for k, x, y, h in (('mango1',-15,20,8.5),('neem1',14.5,22,9.5),('mango2',-3,27,7))]; plane('dirt', -6, 6, 1.0, 11, -.004, pbr('soil', .28, .95, .9, 'FLAT', var=.5))
    if stk:
        P_ = [(-6,1,0),(6,1,0),(6,11,0),(-6,11,0)]; [box('stk', (.07,.07,.9), (x,y,.4), simple('#ffffff', .6, name='stk'), None, .01) for x, y, _ in P_]; [box('stt', (.075,.075,.22), (x,y,.75), simple(CORAL, .6, name='stt'), None, .01) for x, y, _ in P_]; [tube('rp', [Vector(P_[i])+Vector((0,0,.7)), Vector(P_[(i+1) % 4])+Vector((0,0,.7))], .012, simple(YELO, .6, name='rope'), None) for i in range(4)]; [bougain((x,y,.3), .8, PINK, i) for i, (x, y) in enumerate(((-7.6,3),(7.6,4)))]
def pile50(loc, s=2.0, rot=0):
    """₹50 lakh = 100 bundles of ₹50,000, on a crate"""
    e = empty('p50', loc, None, (0,0,rot)); W = TEAK('#c98545'); [box('pl', (1.75,.13,.03), (0,-.36+i*.18,.115), W, e, .006) for i in range(5)]; [box('pf', (.12,.86,.10), (x,0,.05), W, e, .006) for x in (-.75,0,.75)]; r = np.random.default_rng(2)
    B = [env.bundle(((i-2)*.156*s+r.normal(0,.003),(j-2)*.071*s+r.normal(0,.002),.132+k*.0229*s), r.normal(0,.02), e, s) for k in range(4) for j in range(5) for i in range(5)]; return e, B
def s04(a, b):
    plot(); e, B = pile50((.52,-1.0,0), 1.75, .10); P(AMIT, 'm_gestic_presentation_left_01', (-.72,-.70,0), .10, F(a), 12); t = w('s04','₹५०'); g = empty('tg', (.55,-1.56,.13)); tag('स्वतःचे', .15, (0,0,0), '#17a05a', parent=g); pop(g, w('s04','स्वतःचे')); [drop(o, a+.18+(i//25)*.13+(i % 25)*.010, .7, .16) for i, o in enumerate(B)]; cam(a, b, (-1.0,-5.3,1.35), (0,0,1.12), (.20,-5.3,1.25), (.08,0,1.10), 29, 8, 4)
def s05(a, b):
    plot(False); [bougain((x,2.0,.3), .85, PINK, i) for i, x in enumerate((-4.6,4.6))]; plane('pv', -30, 30, -8, 3.6, .0, TILE('#efe2ca', '#cbb893', (1.0,1.0), .45, False)); bankmini((0,6.2,0), 13.5, 'बँक', '#fff3dc', '#c8321c'); e, B = pile50((.05,-1.25,0), 2.05, -.06); e.location.y = 2.6; t0 = w('s05','₹५०')-.25; key(e, 'location', [(F(a),(.05,2.6,0)),(F(t0),(.05,2.3,0)),(F(t0+.42),(.05,-1.25,0))]); t = w('s05','कर्ज'); g = empty('wt', (.05,-1.25,.32)); ob = weight('कर्ज', 3.0, '#a3141d'); ob.location = (.05,-1.25,.318); drop(ob, t+.05, 2.4, .18); D().objects.remove(g); P(AGENT, 'm_gestic_presentation_right_01', (-1.12,-.35,0), .25, F(a), 10); cam(a, b, (1.2,-6.6,1.25), (0,1.6,1.75), (-.1,-5.5,1.25), (0,1.2,1.42), 28, 9, 4.6)
def s06(a, b):   # the villa builds itself
    sky(**SUN); PR = {}; site(parts=PR, furn=False); t0 = a+.10; st = (w('s06','३')+.35-t0)/5
    for i, k in enumerate(('plinth','ground','slab','upper','roof')):
        o = PR[k]; t = t0+i*st+.18; f = F(t); H = 5.0
        for ff, z, s in ((f-9,H,.0001),(f-8,H,1),(f-4,H*.62,1),(f,0,1)): o.location = (0,0,z); o.scale = (s,)*3; o.keyframe_insert('location', frame=ff); o.keyframe_insert('scale', frame=ff)
        for u, v in ((1,.985),(3,1.0)): o.scale = (1.006,1.006,v); o.keyframe_insert('scale', frame=f+u)
        linear(o)
    t = w('s06','पूल'); L = [lounger((-7.35,.9,.04), 0, YELO, TEAL), lounger((-6.35,.9,.04), 0, YELO, TEAL), umbrella((-6.85,2.35,.04), CORAL), lounger((7.0,1.2,.04), 0, YELO, CORAL), umbrella((7.95,2.4,.04), CORAL, 1.25)]; [pop(o, t-.1+i*.09, .22) for i, o in enumerate(L)]; f = flamingo((1.2,-1.4,.02), 2.6, 1.15); pop(f, t+.25, .24); cam(a, b, (-11.5,-15.5,8.6), (.2,4.6,1.6), (-5.4,-14.4,5.6), (.3,4.6,2.0), 27, 11, 17)
def s07(a, b):   # one night: dusk, all lights on
    sky(**DUSK); ZONE[0] = YARD; site(True, 1.0, amp=.7); e = empty('bd', (1.55,-5.35,.04)); W = TEAK('#8a4f28'); box('b', (1.95,.07,1.02), (0,0,1.02), W, e, .02); [box('l', (.08,.08,1.4), (s*.86,.05,.70), W, e, .01) for s in (-1,1)]; label('एका रात्रीचं भाडं', .185, (0,-.040,1.30), (PI/2,0,0), '#fff3d6', e, emit=.9); g = empty('n', (0,-.045,.92), e); label('₹१५,०००', .42, (0,0,0), (PI/2,0,0), '#ffd23f', g, emit=1.5); pop(g, w('s07','₹१५')-.04, .24); light('SPOT', (1.2,-7.2,2.6), 160, '#ffdca6', .3, (1.55,-5.3,1.0), None, 50); fl = flamingo((-1.8,-2.0,.02), .5); floaty(fl, a, b); light('SPOT', (-3,-9,4.5), 700, '#a9b6ff', 1.5, (0,-6.5,0), None, 95); cam(a, b, (3.1,-11.0,1.55), (.6,3,2.65), (1.0,-9.4,1.45), (.75,3,2.60), 25, 8, 4.4)
def calset(rot=.0, **k): day(**k); return calboard((0,-5.6,.04), rot)
def s08(a, b):
    e, T = calset(); [tile(e, T, i, EMP, '#7b7468') for i in range(30)]; t0, t1 = a+.12, w('s08','३०')+.22
    for i in range(30): flip(tile(e, T, i, FUL, y=-.014, sub='बुक'), t0+(t1-t0)*(i/29))
    cam(a, b, (-.85,-10.6,1.75), (0,-5.6,1.62), (.10,-9.6,1.70), (0,-5.6,1.55), 27, 8, 4.0)
def s09(a, b):   # everybody congratulates Amit
    day(furn=True); P(AMIT, 'm_cheer_03', (0,-5.55,.04), 0, F(a), 14); P('staff1', 'm_claphands_01', (-1.12,-5.1,.04), .55, F(a), 10); P('w22', 'f_gestic_talk_neutral_01', (1.08,-5.2,.04), -.55, F(a), 20); P('v20', 'm_cheer_01', (1.75,-4.75,.04), -.5, F(a), 34); P('w23', 'f_gestic_listen_accept_01', (-1.95,-4.8,.04), .5, F(a), 20); note_rain(w('s09','महिन्याला')-.15, b, 34, 2.1, -5.4, 3.7, 3, .15, 1.6); f = flamingo((2.2,-2.0,.02), 2.6); floaty(f, a, b); cam(a, b, (-1.3,-10.2,1.25), (0,-5.4,1.50), (.35,-8.9,1.20), (0,-5.4,1.38), 27, 7, 3.5)
def s10(a, b):   # the green nights flip away
    e, T = calset(); [tile(e, T, i, EMP, '#7b7468') for i in range(30)]; t0 = w('s10','खरं')
    for i in range(30): flip(tile(e, T, i, FUL, y=-.014, sub='बुक'), t0+.028*((i*11) % 30), True)
    cam(a, b, (.75,-9.4,1.55), (0,-5.6,1.55), (-.15,-9.8,1.72), (0,-5.6,1.55), 27, 8, 4.0)
def leaf(loc, rot, s=.10, col='#d98a1f'):
    m = simple(col, .6, name='lf'+col); V = [(math.cos(t)*s*(1.0),math.sin(t)*s*.42*(1-.25*math.cos(t)),.012*math.sin(3*t)*s*8) for t in np.linspace(0,2*PI,14)[:-1]]; return mesh('leaf', V, [tuple(range(13))], m, loc=loc, rot=(0,0,rot))
def s11(a, b):   # Monday to Thursday: nobody
    day(furn=False, amp=.55); [lounger((x,.9,.04), 0, YELO) for x in (-7.35,-6.35)]; umbrella((-6.85,2.35,.04), CORAL, 1.45, 2.45, .16); W = simple('#ffffff', .4, name='dplt'); r = np.random.default_rng(1)
    for i in range(16): o = leaf((r.uniform(-3.6,3.6),r.uniform(-3.9,.8),PZ+.012), r.uniform(0,6), r.uniform(.05,.09), ('#d98a1f','#b8651c','#9aa32a')[i % 3]); floaty(o, a, b, amp=.003, dx=.03, seed=i)
    t1, t2 = w('s11','सोमवार'), w('s11','गुरुवार')
    for i, d in enumerate(('सोम','मंगळ','बुध','गुरु')): g = empty('dp', ((i-1.5)*.90,-4.93,.04)); box('b', (.80,.10,.62), (0,.06,.36), simple('#fffaf0', .5, name='dplt'), g, .03); box('h', (.80,.104,.17), (0,.06,.585), simple(PINK, .4, name='dph'), g, .02); label(d, .20, (0,-.0005,.31), (PI/2,0,0), '#22303a', g); label('रिकामं', .105, (0,.0005,.585), (PI/2,0,0), '#ffffff', g); drop(g, t1+.05+(t2-t1+.15)*i/3, .9, .16)
    cam(a, b, (-1.35,-10.3,1.25), (0,1,1.75), (.15,-10.3,1.2), (0,1,1.72), 25, 9, 4.7)
def s12(a, b):   # weekend
    day(amp=1.5); guests(a); f = flamingo((-.9,-1.7,.02), .5); floaty(f, a, b, dx=.2, spin=.2); r = ring((1.5,-2.9,-.02), YELO, .5); floaty(r, a, b, dx=-.1, seed=1); r = ring((3.4,-.8,-.02), PINK, .46); floaty(r, a, b, seed=3); ball = ell('bl', (.1,-1.2,1.0), (.22,.22,.22), simple(YELO, .3, coat=.6, name='ball'), None, 24); [(setattr(ball, 'location', (.1-1.6*math.cos(u*5),-1.0+u,.25+1.7*abs(math.sin(u*5+.6)))), ball.keyframe_insert('location', frame=F(a)+u*60)) for u in np.linspace(0,1,24)]; confetti(w('s12','वीकेंड'), b, 80, 3.6, -3.2, 3.4); car_ = car((9.9,-7.6,0), 2.2, '#d81f2a', 'suv'); cam(a, b, (1.5,-10.6,1.25), (0,2.6,1.7), (-.25,-9.3,1.30), (0,2.6,1.65), 25, 9, 4.8)
def s13(a, b):
    e, T = calset(); [tile(e, T, i, EMP, '#7b7468') for i in range(30)]; t0, t1 = w('s13','महिन्याला')-.1, w('s13','१२')+.18
    for k, i in enumerate(WKND): flip(tile(e, T, i, GLD, y=-.014, sub='बुक'), t0+(t1-t0)*k/11)
    cam(a, b, (-1.0,-9.9,1.8), (0,-5.6,1.58), (.15,-9.35,1.66), (.10,-5.6,1.52), 27, 8, 3.8)
def s14(a, b):   # 18 bundles of ₹10,000
    deskset(); B = money(18, 2, 0, TY-.06, s=1.7); t0, t1 = w('s14','रात्रींचे'), w('s14','₹१')+.30; [drop(o, t0+(t1-t0)*i/17, .55, .13) for i, o in enumerate(B)]; pl = plate('₹१,८०,०००', (0,TY+.20,TZ), .115, '#0c7a4d', up=.27); pop(pl, w('s14','₹१')-.02, .22); key_((-1,TY-1,TZ+1), 8, tgt=(0,TY,TZ)); cam(a, b, (-.62,TY-1.62,TZ+.86), (0,TY,TZ+.15), (.09,TY-1.32,TZ+.66), (0,TY,TZ+.15), 30, 8, 1.45)
def bag(loc, col, s=1.0): e = empty('sc', loc); e.scale = (s,)*3; M = simple(col, .35, coat=.5, name='suit'+col); box('b', (.42,.26,.62), (0,0,.38), M, e, .06, seg=4); [box('r', (.425,.265,.02), (0,0,z), simple('#ffffff', .4, name='sr'), e, .004) for z in (.24,.52)]; tube('h', [(-.10,0,.68),(-.10,0,1.0),(.10,0,1.0),(.10,0,.68)], .012, CHROME(), e, 4, False); [cyl('wh', (x,-.10,.04), (x,.10,.04), .04, BLACK(.6), e, 14) for x in (-.16,.16)]; return e
def s15(a, b):   # guests arrive, the meter starts
    day(); ZONE[0] = (*YARD[:4],(1.2,30,-9.6,-5.35)); plane('drv', 1.2, 30, -9.6, -5.35, .02, TILE('#d9cbb0', '#a89a80', (1.4,1.4), .6, False)); v = car((3.0,-7.4,.03), PI-.10, '#d81f2a', 'suv'); PS.mv(v, a-.3, a+.75, -5.0, 0, True, .345); P('w21', 'f_gestic_listen_accept_01', (-1.05,-6.6,.04), .45, F(a), 10); P('v20', 'm_wave_01', (-1.95,-6.4,.04), .35, F(a), 10); [drop(bag((x,y,.04), c), t, .8, .15) for x, y, c, t in ((-.42,-7.2,YELO,a+.75),(-.05,-6.85,TEAL,a+.88))]; g = empty('mt', (.55,-6.0,2.85)); tag('खर्च चालू', .34, (0,0,0), '#d81f2a', '#ffffff', g, 0, .5); pop(g, w('s15','खर्च')-.03, .22); cam(a, b, (-3.4,-13.6,1.55), (0,-3,1.75), (-.5,-13.4,1.35), (.75,-3,1.80), 25, 9, 6)
def villapic():
    p = f'{UI}/villa_photo.jpg'; return Image.open(p).convert('RGB').resize((1080,1080)) if os.path.exists(p) else Image.new('RGB', (1080, 1080), '#39a7c9')
def bookapp():
    W, H = 1080, 2220; im = Image.new('RGB', (W, H), '#ffffff'); d = ImageDraw.Draw(im); v = villapic().resize((1080,1080)).crop((0,140,1080,960)); d.rectangle([0,0,W,210], fill='#0d6e6e'); d.text((60,130), 'बुकिंग ॲप', font=FT(78,800), fill='#ffffff', anchor='lm'); im.paste(v, (0,210)); d.text((60,1110), 'सह्याद्री व्हिला, मुळशी', font=FT(80,800), fill='#1b2226', anchor='lm'); d.text((60,1215), '३-बीएचके, खासगी पूल', font=FT(56), fill='#5d6870', anchor='lm'); d.line([60,1290,1020,1290], fill='#dfe5e6', width=4)
    for y, l, r_, c in ((1385,'एका रात्रीचं भाडं','₹१५,०००','#1b2226'),(1500,'१२ रात्री','₹१,८०,०००','#1b2226')): d.text((60,y), l, font=FT(60), fill=c, anchor='lm'); d.text((1020,y), r_, font=FT(66,800), fill=c, anchor='rm')
    d.rounded_rectangle([40,1590,1040,1850], 36, fill='#ffe3e6', outline='#d81f2a', width=7); d.text((80,1722), 'कमिशन १५%', font=FT(76,800), fill='#b3101c', anchor='lm'); d.text((1005,1722), '−₹२७,०००', font=FT(92,800), fill='#b3101c', anchor='rm'); d.rounded_rectangle([60,1950,1020,2110], 80, fill='#17a05a'); d.text((540,2034), 'बुकिंग पक्कं', font=FT(80,800), fill='#ffffff', anchor='mm'); return im
def s16(a, b):   # 2.7 bundles leave the pile
    deskset(); B = money(15, 1, .27, TY+.05, s=1.55); c = money(2, 1, .27, TY-.17, frac=.7, s=1.55, seed=4); t = w('s16','₹२७'); [go(o, t+.02+i*.03, (-1.55,-.12,.0), .42) for i, o in enumerate(c)]; [drop(o, w('s16','१५')+i*.07, .25, .12) for i, o in enumerate(c)]; q = empty('ph', (-.17,TY+.02,TZ+.36), None, (-.10,0,.14)); phone((0,0,0), (0,0,0), png('bookapp', bookapp), q, .33, 1.0, 1.15); box('st', (.22,.13,.02), (-.17,TY+.04,TZ+.010), TEAK(), None, .006); pop(q, a+.10, .24); tg = empty('t', (.27,TY+.02,TZ+.46)); tag('कमिशन\n१५%', .066, (0,0,0), '#d81f2a', parent=tg); pop(tg, w('s16','१५')-.02); cam(a, b, (.42,TY-1.66,TZ+.66), (.0,TY,TZ+.28), (.02,TY-1.36,TZ+.52), (.02,TY,TZ+.27), 29, 9, 1.4)
def bedroom(ac=True):
    """guest room with the lake in the window"""
    sky(**SUN); ZONE[0] = None; plane('lawn', -120, 120, 3.0, 48, -.6, LAWN()); sahyadri(); [palm((x,y,-.6), h, s, 1.25) for x, y, h, s in ((-3.4,8,5.4,0),(3.6,10,6.2,2))]; bougain((-1.2,4.2,-.05), .75, PINK); plane('fl', -3.2, 3.2, -4.2, 2.4, 0, TEAK('#c98545', .30, .9)); W = simple('#fff0d8', .9, name='rmw'); B_ = simple('#17898c', .9, name='rmt')
    for x0, x1, z0, z1 in ((-3.2,-1.9,0,3),(1.9,3.2,0,3),(-1.9,1.9,2.5,3),(-1.9,1.9,0,.35)): box('bw', (x1-x0,.16,z1-z0), ((x0+x1)/2,2.45,(z0+z1)/2), W, None, 0)
    sw = [box('sw', (.12,6.6,3), (s*3.2,-.9,1.5), B_ if s > 0 else W, None, 0) for s in (-1,1)]; c = box('cl', (6.4,6.6,.1), (0,-.9,3.05), simple('#ffffff', .9, name='clg'), None, 0)
    for o in [c]+sw: o.visible_shadow = False; o.visible_diffuse = False
    glassrow(-1.9, 1.9, 2.42, .35, 2.15, 3); [box('ct', (.34,.10,2.6), (s*2.05,2.28,1.35), simple(YELO, .95, name='cur', bump=.3), None, .04) for s in (-1,1)]; light('AREA', (-.5,-1.6,2.85), 70, '#fff1dc', 2.6, (0,0,0))
def s17(a, b):   # cleaning, laundry
    bedroom(); bed((.75,.95,0), 0, cover=CORAL); P('w23', 'f_gestic_listen_neutral_01', (-.95,-.25,0), .35, F(a), 10); t = w('s17','साफसफाई'); bk = empty('bkt', (-.28,-1.15,0)); revolve('b', [(.001,.0),(.13,0),(.17,.30),(.18,.31),(.165,.30),(.125,.02),(.001,.02)], simple('#1c6fd0', .3, coat=.5, name='bkt'), bk, 36, axis='Z'); tube('bh', [(-.17,0,.30),(-.12,0,.46),(.12,0,.46),(.17,0,.30)], .007, CHROME(), bk); cyl('mh', (.05,.02,.10), (.42,.16,1.42), .014, TEAK(), bk, 12); [ell('fm', (.10*math.cos(q),.10*math.sin(q),.30), (.05,.05,.04), simple('#ffffff', .9, name='foam'), bk, 12) for q in range(7)]; drop(bk, t, .8, .15)
    t = w('s17','लॉन्ड्री'); bs = empty('bas', (.72,-1.35,0)); revolve('b', [(.001,0),(.24,0),(.30,.46),(.31,.47),(.29,.46),(.23,.02),(.001,.02)], simple('#f0c27a', .8, name='wick', bump=1.0), bs, 32, axis='Z'); r = np.random.default_rng(2); [box('tw', (.34,.26,.075), (r.uniform(-.06,.06),r.uniform(-.05,.05),.40+i*.075), simple(c, .95, name='tow'+c, bump=.7), bs, .03, rot=(r.uniform(-.15,.15),r.uniform(-.15,.15),r.uniform(-.5,.5)), seg=4) for i, c in enumerate(('#ffffff',TEAL,'#ffffff',CORAL,'#ffffff'))]; drop(bs, t, .9, .15); cam(a, b, (-1.35,-4.9,1.55), (.05,.2,1.08), (-.15,-4.35,1.45), (.12,.2,1.02), 25, 9, 4)
def meter(loc, s=1.0, f0=None, f1=None, sp=.9):
    """old style energy meter, disc spins"""
    e = empty('mtr', loc); e.scale = (s,)*3; box('b', (.40,.16,.56), (0,0,0), simple('#e9ecee', .35, coat=.4, name='mtb'), e, .04, seg=4); box('w', (.32,.02,.26), (0,-.082,.10), simple('#10181c', .3, name='mtw'), e, .02); dg = empty('dg', (0,-.095,.16), e); label('०४८१५', .10, (0,0,0), (PI/2,0,0), '#ffffff', dg, emit=.5); label('युनिट', .045, (0,-.0945,.055), (PI/2,0,0), '#ffd23f', e, emit=.5); d_ = empty('dc', (0,-.10,-.02), e); cyl('d', (0,0,-.006), (0,0,.006), .13, simple('#d5dade', .2, 1.0, name='mtd'), d_, 48, .001); box('dm', (.05,.05,.0135), (0,-.108,0), simple('#e01b24', .5, name='mtr'), d_, 0); label('वीज मीटर', .062, (0,-.0815,-.18), (PI/2,0,0), '#c2185b', e)
    if f0 is not None: [(setattr(d_, 'rotation_euler', (0,0,(q-f0)*sp)), d_.keyframe_insert('rotation_euler', frame=q)) for q in (f0,f1)]; linear(d_)
    return e
def s18(a, b):   # AC full blast, meter spinning, the bill drops
    bedroom(); bed((-.9,1.0,0), 0, cover=TEAL); x = 1.02; pn = box('pn', (2.5,.10,3.0), (1.6,.35,1.5), simple('#ffb52e', .85, name='pan'), None, .01); e = empty('ac', (1.15,.16,2.30)); box('b', (1.05,.24,.31), (0,0,0), simple('#ffffff', .25, coat=.6, name='acb'), e, .06, seg=4); fl = empty('fl', (0,-.115,-.10), e); box('v', (.92,.012,.085), (0,-.012,-.03), simple('#dfe6e8', .3, name='acv'), fl, .004, rot=(.8,0,0)); label('१६°', .085, (.36,-.1215,.045), (PI/2,0,0), '#0b6f86', e, emit=.2)
    im = os.path.join(AS, 'tex', 'puff.png'); r = np.random.default_rng(1)
    for i in range(12):
        c = card(im, 1, 1, (1.15,-.1,2.1), (PI/2,0,0), None, .9, .9, True, 'puff'); ph = i/12; c.visible_shadow = False
        for q in range(int(F(a)), int(F(b))+3, 2): u = (q/26+ph) % 1; c.location = (1.15+((i*5) % 12/11-.5)*.95, .0-.65*u-.01*i, 2.16-.50*u); k = (.12+.30*u)*min(1,(1-u)*3)+.001; c.scale = (k,k,k); [c.keyframe_insert(p, frame=q) for p in ('location','scale')]
        linear(c)
    m = meter((1.55,.20,1.22), 1.25, F(a), F(b), .42); t = w('s18','₹१५'); bl = empty('bill', (.72,.20,1.18), None, (0,0,0)); box('p', (.52,.012,.66), (0,.012,0), simple('#fffdf4', .7, name='bp'), bl, .003); box('ph', (.52,.013,.15), (0,.0115,.255), simple('#d81f2a', .6, name='bph'), bl, .002); label('लाईट बिल', .088, (0,.004,.255), (PI/2,0,0), '#ffffff', bl); [box('l', (.40,.002,.008), (0,.005,.12-i*.055), simple('#b9bec2', .7, name='bln'), bl, 0) for i in range(3)]; label('₹१५,०००', .105, (0,.004,-.17), (PI/2,0,0), '#b3101c', bl); drop(bl, w('s18','लाईट'), 1.0, .16); cam(a, b, (-.35,-3.75,1.45), (.65,.2,1.62), (.35,-3.3,1.50), (.72,.2,1.60), 27, 9, 3.4)
def s19(a, b):   # 13.8 bundles stay
    deskset(); B = money(13, 2, 0, TY-.06, frac=.8, s=1.7); X = money(4, 2, 0, TY-.06, s=1.7, seed=5); 
    for i, o in enumerate(X): o.location.z += .0125*1.7*7+.002; go(o, a+.12+i*.07, ((-1.5,1.5)[i % 2],-.1,.55), .36)
    pl = plate('₹१,३८,०००', (0,TY+.20,TZ), .115, '#d9780a', up=.27); pop(pl, w('s19','₹१')-.02, .22); cam(a, b, (.66,TY-1.60,TZ+.84), (0,TY,TZ+.15), (-.08,TY-1.30,TZ+.64), (0,TY,TZ+.15), 30, 8, 1.42)
def s20(a, b):   # empty ... or full
    day(amp=1.0); t = w('s20','वा'); G = guests(a); f = flamingo((-.2,-1.9,.02), .5); r1, r2 = ring((1.5,-2.8,-.02), YELO, .5), ring((3.2,-.9,-.02), PINK); [vis(q[0], t+.02*i) for i, q in enumerate(G)]; [pop(o, t+.05*i, .2) for i, o in enumerate((f, r1, r2))]; cam(a, b, (-1.3,-10.4,1.4), (0,2.8,1.75), (.3,-9.4,1.3), (0,2.8,1.7), 25, 9, 4.8)
def s21(a, b):   # four bills nailed to the fence
    sky(**SUN); ZONE[0] = (-12,12,-20,-.05,None); plane('lawn', -60, 60, -20, 40, -.012, LAWN()); sahyadri(); W = TEAK('#c98545'); [box('fb', (3.6,.05,.235), (0,.05,.42+i*.25), W, None, .012) for i in range(9)]; [box('fp', (.12,.10,2.6), (x,.12,1.3), W, None, .01) for x in (-1.6,1.6)]; bougain((-1.75,.0,.25), .55, PINK); bougain((1.8,.05,.3), .60, PINK, 1); [palm((x,4,0), h, s, 1.2) for x, h, s in ((-3.2,4.6,0),(3.0,5.2,2))]; r = np.random.default_rng(1)
    t0, t1 = w('s21','फिक्स'), w('s21','चुकत')+.12
    for i, (n, v, c) in enumerate((('पगार','₹२५,०००',TEAL),('पूल + गार्डन','₹१८,०००','#17a05a'),('लाईट + वायफाय','₹१२,०००','#7a3fc0'),('बँक हप्ता','₹६५,०००','#d81f2a'))):
        g = empty('bl', ((-.42,.42)[i % 2],-.004,(1.98,1.16)[i//2]), None, (0,r.uniform(-.06,.06),0)); box('p', (.74,.010,.72), (0,.010,0), simple('#fffdf4', .7, name='bp'), g, .003); box('h', (.74,.011,.19), (0,.0095,.265), simple(c, .5, name='bh'+c), g, .002); label(n, .098 if len(n) < 9 else .080, (0,.0030,.265), (PI/2,0,0), '#ffffff', g); label(v, .165, (0,.0035,-.02), (PI/2,0,0), '#22303a', g); label('दर महिना', .075, (0,.0035,-.22), (PI/2,0,0), c, g); ell('nl', (0,-.010,.335), (.022,.018,.022), BRASS(), g, 14); t = t0+(t1-t0)*i/3; L = Vector(g.location); key(g, 'location', [(F(t)-5,L+Vector((0,-1.6,.1))),(F(t),L)]); key(g, 'scale', [(F(t)-6,(.0001,)*3),(F(t)-5,(1.5,)*3),(F(t),(1,1,1))])
    cam(a, b, (-.45,-3.2,1.40), (0,0,1.36), (.06,-2.65,1.40), (0,0,1.36), 27, 9, 2.7)
def broom(e): cyl('bs', (0,0,.32), (0,0,1.45), .014, TEAK(), e, 12); [cyl('br', (0,0,.36), (.17*math.sin(q*.7)*(.4+q/30),.07*math.cos(q*1.9),.0), .006, simple('#e0b04a', .8, name='brm'), e, 5, 0) for q in range(26)]
def s22(a, b):
    day(); e, k, _ = P(CARE, 'm_gestic_talk_relaxed_01', (-.35,-5.6,.04), .12, F(a), 10); g = empty('br', (-.82,-5.75,.04), None, (0,.10,0)); broom(g); B = env.stack((.62,-5.75,.60), 5, (1,1), .2, None, 1.7); box('sl', (.52,.46,.56), (.62,-5.75,.32), TEAK('#c98545'), None, .02); [drop(o, w('s22','₹२५')+i*.06, .5, .12) for i, o in enumerate(B)]; tg = empty('t', (.62,-6.0,.36)); tag('पगार', .12, (0,0,0), '#0d6e6e', parent=tg); f = flamingo((2.3,-2.1,.02), 2.6); floaty(f, a, b); cam(a, b, (1.15,-9.4,1.45), (0,-5,1.28), (.12,-8.35,1.30), (.05,-5,1.22), 28, 7, 2.9)
def s23(a, b):   # chemical goes into the pool
    day(amp=1.3); g = empty('dr', (.55,-4.15,.95), None, (0,-.5,0)); M = simple('#1762d8', .3, coat=.5, name='drm'); revolve('d', [(.001,-.26),(.21,-.26),(.23,-.24),(.23,.24),(.21,.27),(.18,.27),(.18,.22),(.001,.22)], M, g, 44, axis='Z'); label('क्लोरीन', .125, (0,-.2345,-.0), (PI/2,0,0), '#ffffff', g, bg='#e5267d'); key(g, 'rotation_euler', [(F(a)-2,(0,-.7,0)),(F(a)+7,(0,-1.95,0)),(F(b),(0,-2.10,0))]); r = np.random.default_rng(4); W = simple('#ffffff', .8, name='chl')
    k = ell('gr', (0,0,-9), (.018,.018,.018), W, None, 8)
    for i in range(170):
        o = link(D().objects.new('gr', k.data)); ph = r.uniform(0,1); X, Y = r.normal(0,.045), r.normal(0,.045)
        for q in range(int(F(a))+3, int(F(b))+3, 1): u = ((q-F(a))/15+ph) % 1; o.location = (.24-.30*u+X*(1+u),-4.02+Y*(1+u)+.10*u,.98-1.06*u*u); o.keyframe_insert('location', frame=q)
        o.scale = (r.uniform(.010,.022),)*3; linear(o)
    [revolve('rp', [(R,0),(R+.02,.012),(R+.04,0)], simple('#eaffff', .1, coat=1, name='rip'), None, 48, (0,-3.92,PZ+.004), axis='Z') for R in (.14,.30,.50)]; cam(a, b, (-1.55,-6.5,.72), (.10,-3.5,.62), (-1.05,-6.0,.62), (.12,-3.5,.58), 28, 8, 2.4)
def mower(e):
    R_ = simple('#e02222', .25, coat=.9, name='mow'); K = BLACK(.6); box('d', (.52,.72,.16), (0,0,.20), R_, e, .06, seg=4); cyl('en', (0,.05,.28), (0,.05,.46), .15, simple('#24282c', .4, name='mwe'), e, 28, .02); cyl('ct', (0,.05,.46), (0,.05,.50), .11, simple(YELO, .4, name='mwc'), e, 24, .01); [cyl('w', (sx*.29,sy*.27,.12), (sx*.35,sy*.27,.12), .12, K, e, 24, .01) for sx in (-1,1) for sy in (-1,1)]; tube('h', [(-.22,-.32,.26),(-.22,-.95,.98),(.22,-.95,.98),(.22,-.32,.26)], .016, CHROME(), e, 5, False); box('gb', (.42,.40,.30), (0,-.52,.42), simple('#17a05a', .9, name='mwb'), e, .06, seg=3, rot=(.3,0,0))
def s24(a, b):   # lawn mower across the garden
    day(); g = empty('mw', (-.9,-7.4,0), None, (0,0,.9)); mower(g); key(g, 'location', [(F(a),(1.15,-8.3,0)),(F(b),(-1.0,-6.6,0))]); linear(g); d = Vector((-2.15,1.7,0)).normalized(); r = np.random.default_rng(3); M = [simple(c, .7, name='clip'+c) for c in ('#6b8438','#8f9a50')]
    for i in range(110):
        o = mesh('cp', [(-.035,-.005,0),(.035,-.005,0),(.035,.005,0),(-.035,.005,0)], [(0,1,2,3)], M[i % 2], smooth=False); ph = r.uniform(0,1); vx, vy, vz = r.uniform(.3,1.1), r.uniform(-.9,.1), r.uniform(1.2,2.4)
        for q in range(int(F(a)), int(F(b))+2, 1): t = (q-F(a))/30; T_ = .5; u = ((t/T_+ph) % 1)*T_; tb = max(0, t-u); W_ = Vector((1.15,-8.3,0)).lerp(Vector((-1.0,-6.6,0)), min(1, tb/(b-a))); o.location = (W_.x+.3+vx*u,W_.y-.2+vy*u,max(.02,.25+vz*u-4.9*u*u)); o.rotation_euler = (u*20+i,u*9,i); o.keyframe_insert('location', frame=q); o.keyframe_insert('rotation_euler', frame=q)
        linear(o)
    B = blades(-3.2, 3.2, -10.2, -5.4, 5200); P(CARE, 'm_idle_neutral_01', (2.7,-5.2,.04), .5, F(a), 10); tg = empty('t', (0,-5.35,1.55)); cam(a, b, (1.0,-11.6,.95), (0,-5.5,1.05), (-.35,-10.7,.85), (-.05,-5.5,1.05), 26, 8, 3.6)
def blades(x0, x1, y0, y1, n, h=.085, seed=0):
    """real grass blades near the camera, as one mesh"""
    r = np.random.default_rng(seed); n *= 5; X, Y = r.uniform(x0,x1,n), r.uniform(y0,y1,n); A = r.uniform(0,6.28,n); L = h*r.uniform(.6,1.3,n); q = r.uniform(.2,.9,n); wd = .0042; c, s = np.cos(A), np.sin(A); V = np.empty((n,3,3), np.float32); V[:,0] = np.stack([X-s*wd,Y+c*wd,0*X-.012],1); V[:,1] = np.stack([X+s*wd,Y-c*wd,0*X-.012],1); V[:,2] = np.stack([X+c*L*q,Y+s*L*q,L],1); me = D().meshes.new('bld'); me.vertices.add(n*3); me.vertices.foreach_set('co', V.ravel()); me.loops.add(n*3); me.loops.foreach_set('vertex_index', np.arange(n*3, dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0,n*3,3, dtype=np.int32)); me.update()
    def f(): m = N('bld'); m.p(Base_Color=m.mix(m.noise(2.2, 3, .6, m.coord('Object')), srgb('#4d6a2a'), srgb('#8a9a4c')), Roughness=.6, Specular_IOR_Level=.2); return m.m
    me.materials.append(mat(('bld',), f)); return link(D().objects.new('bld', me))
def s25(a, b):   # power, wifi, repairs on a garden bench
    deskset(); m = meter((-.42,TY+.12,TZ+.33), .85, F(a), F(b), .30); t1, t2, t3 = w('s25','लाईट'), w('s25','वायफाय'), w('s25','किरकोळ'); drop(m, a+.16, .7, .15); bx = empty('bx', (-.42,TY+.12,TZ)); box('b', (.32,.16,.08), (0,0,.04), TEAK(), bx, .01)
    g = empty('rt', (.02,TY+.02,TZ)); g.scale = (1.35,)*3; box('b', (.27,.17,.045), (0,0,.026), simple('#ffffff', .3, coat=.5, name='rtb'), g, .02, seg=4); [cyl('an', (x,.07,.04), (x*1.25,.085,.27), .008, simple('#2a2f33', .4, name='ant'), g, 12, .003) for x in (-.11,0,.11)]; [ell('ld', (-.08+i*.04,-.086,.028), (.005,.003,.005), emis('#35e06a', 8), g, 10) for i in range(5)]; drop(g, t2, .6, .15)
    for i in range(3):
        R = .09+i*.075; q = empty('wv', (0,.05,.30), g); tube('w', [(R*math.sin(u),0,R*math.cos(u)) for u in np.linspace(-.75,.75,13)], .012, emis('#12b5c9', 2.2), q, 4)
        for ff in range(int(F(t2)), int(F(b))+3, 3): v = 1 if ((ff-F(t2))/9) % 4 > i else .0001; q.scale = (v,)*3; q.keyframe_insert('scale', frame=ff)
        for fc in fcurves(q):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    tb = empty('tb', (.46,TY+.0,TZ), None, (0,0,-.22)); tb.scale = (.85,)*3; M = simple('#e02222', .3, coat=.7, name='tbx'); box('b', (.44,.22,.17), (0,0,.085), M, tb, .02, seg=3); box('l', (.45,.23,.03), (0,0,.185), simple('#25292d', .4, name='tbl'), tb, .01); tube('h', [(-.12,0,.20),(-.11,0,.27),(.11,0,.27),(.12,0,.20)], .012, CHROME(), tb); [box('lt', (.05,.012,.06), (x,-.114,.15), CHROME(), tb, .004) for x in (-.13,.13)]; label('दुरुस्ती', .070, (0,-.1115,.075), (PI/2,0,0), '#ffffff', tb); drop(tb, t3, .7, .15); sp = empty('sp', (.30,TY-.28,TZ+.012), None, (0,0,.6)); box('s', (.26,.032,.012), (0,0,0), CHROME(), sp, .004); cyl('sh', (.13,0,-.006), (.13,0,.006), .034, CHROME(), sp, 6, .002); drop(sp, t3+.16, .5, .14); cam(a, b, (-.65,TY-1.95,TZ+.72), (0,TY,TZ+.25), (.08,TY-1.88,TZ+.60), (.02,TY,TZ+.24), 28, 8, 1.7)
def s26(a, b):   # the instalment lands on the pile
    deskset(); t = w('s26','₹६५')-.02; B = money(1, 1, -.0, TY+.0, frac=.8, s=1.6); B[0].location.x = B[1].location.x = .52; B[1].location.z = TZ+.001+.0125*1.6; X = money(6, 2, -.14, TY+.0, frac=.5, s=1.6, seed=3); r = np.random.default_rng(2)
    for i, o in enumerate(X):
        L = Vector(o.location); f0 = F(t); vx, vy, vz = r.uniform(-2.6,-.7)*(1 if i % 2 else -.9), r.uniform(-1.3,-.2), r.uniform(1.2,2.6)
        for q in range(0, 24, 2): u = q/30; o.location = L+Vector((vx*u,vy*u,vz*u-4.9*u*u)); o.rotation_euler = (u*(5+i),u*7,u*3); o.keyframe_insert('location', frame=f0+q); o.keyframe_insert('rotation_euler', frame=f0+q)
        linear(o)
    ob = weight('बँक हप्ता\n₹६५,०००', 1.55, '#b3101c'); ob.location = (-.14,TY+.0,TZ+.001); drop(ob, t, 1.5, .17); c = cam(a, b, (.55,TY-1.95,TZ+.50), (0,TY,TZ+.24), (.02,TY-1.55,TZ+.34), (0,TY,TZ+.215), 29, 8, 1.55); shake(c, t, .022)
def shake(c, t, amp=.02):
    f0 = int(F(t)); S = C.scene
    for q in range(0, 9): S.frame_set(f0+q); L = Vector(c.location); c.location = L+Vector((0,0,amp*math.sin(q*2.4)*math.exp(-q*.42))); c.keyframe_insert('location', frame=f0+q)
ROWS = (('कमाई','₹१,८०,०००','#0c7a4d'),('कमिशन','−२७,०००','#b3101c'),('सफाई + एसी','−१५,०००','#b3101c'),('केअरटेकर','−२५,०००','#b3101c'),('पूल + गार्डन','−१८,०००','#b3101c'),('लाईट, दुरुस्ती','−१२,०००','#b3101c'),('बँक हप्ता','−६५,०००','#b3101c'))
def row(i):
    def f(): n, v, c = ROWS[i]; im = Image.new('RGBA', (1100, 150), (255,253,244,255)); d = ImageDraw.Draw(im); d.text((40,82), n, font=FT(92,700), fill='#22303a', anchor='lm'); d.text((1060,82), v, font=FT(98,800), fill=c, anchor='rm'); d.line([30,146,1070,146], fill='#d3dbe0', width=4); return im
    return png(f'row{i}', f)
def s27(a, b):   # the whole sum on one sheet
    deskset(); g = empty('cb', (0,TY-.02,TZ+.002)); box('b', (.74,.93,.016), (0,0,.008), TEAK('#8a4f28'), g, .008); box('p', (.68,.85,.003), (0,-.015,.018), simple('#fffdf4', .8, name='bp'), g, .001); box('cl', (.24,.05,.022), (0,.435,.027), CHROME(), g, .008); label('अमितचा महिना', .050, (0,.352,.0205), (0,0,0), '#ffffff', g, bg=PINK, pad=(1.4,.42)); t0, t1 = a+.12, w('s27','व्हिला')+.05
    for i in range(7): o = pic(row(i), .64, (0,.235-i*.090,.0205+.0002*i), (0,0,0), g, .04); vis(o, t0+(t1-t0)*i/6)
    key_((-.9,TY-.9,TZ+1.1), 8, tgt=(0,TY,TZ)); c = calc((.50,TY-.30,TZ), -.25); cam(a, b, (-.25,TY-1.35,TZ+1.36), (0,TY+.06,TZ+.02), (.06,TY-1.02,TZ+1.18), (0,TY-.02,TZ+.02), 27, 9, 1.55)
def s28(a, b):   # ₹1 crore behind, ₹18,000 in front
    deskset(); B = money(1, 1, 0, TY-.05, frac=.8, s=1.5); [drop(o, w('s28','फक्त')+.02+i*.10, .5, .14) for i, o in enumerate(B)]; pl = plate('₹१८,०००', (0,TY+.18,TZ), .125, '#d81f2a', up=.12); pop(pl, w('s28','₹१८')-.03, .22); P(AMIT, 'm_gestic_shrug_01', (.78,TY+1.0,.04), -.12, F(a), 12); cam(a, b, (-.10,TY-1.35,TZ+.24), (0,TY,TZ+.18), (-.10,TY-1.95,TZ+.42), (.05,TY+.4,TZ+.42), 26, 8, 2.0)
def book(loc, col, txt, rot=0, s=1.0): e = empty('bk', loc, None, (0,0,rot)); e.scale = (s,)*3; box('pg', (.30,.215,.052), (.004,0,.033), simple('#fbf5e4', .9, name='bpg'), e, .002); [box('c', (.312,.225,.007), (0,0,z), simple(col, .5, coat=.2, name='bk'+col), e, .002) for z in (.0035,.0625)]; box('sp', (.312,.007,.066), (0,-.1115,.033), simple(col, .5, coat=.2, name='bk'+col), e, .003); label(txt, .040, (0,-.1156,.033), (PI/2,0,0), '#ffffff', e); return e
def s29(a, b):   # May heat, then exam books on the empty lounger table
    deskset(HOT, furn=False, dry=True, amp=.6); umbrella((-6.85,2.35,.04), CORAL, 1.45, 2.45, .16); t = w('s29','परीक्षांच्या'); [drop(book((-.06+.02*(i % 2),TY,TZ+.069*1.5*i), c, n, r_, 1.5), t+i*.10, .7, .14) for i, (c, n, r_) in enumerate((('#1762d8','गणित',.05),('#e02222','विज्ञान',-.08),('#17a05a','परीक्षा',.07)))]; cl = empty('ck', (.42,TY+.02,TZ+.20)); revolve('c', [(.001,.0),(.17,0),(.185,-.02),(.19,-.05),(.165,-.052),(.155,-.02),(.001,-.018)], simple('#ffffff', .4, name='ckf'), cl, 44, axis='Y'); [cyl('hd', (0,-.03,0), (.11*math.sin(q),-.03,.11*math.cos(q)), .006, BLACK(), cl, 8) for q in (.6,2.4)]
    th = empty('th', (-.42,TY+.02,TZ)); box('b', (.20,.03,.62), (0,.02,.31), simple('#ffffff', .4, coat=.5, name='thb'), th, .04, seg=4); cyl('tb', (0,-.006,.12), (0,-.006,.55), .013, simple('#f2d9d9', .2, name='tht'), th, 14); ell('bb', (0,-.006,.10), (.035,.025,.035), simple('#e01b24', .25, coat=.8, name='thr'), th, 18); m = cyl('mr', (0,-.010,0), (0,-.010,.42), .014, simple('#e01b24', .25, coat=.8, name='thr'), th, 14); m.location.z = .12; key(m, 'scale', [(F(a)-1,(1,1,.25)),(F(a)+14,(1,1,1))]); label('४२°', .058, (.0,.0045,.60) if False else (-.052,.0035,.40), (PI/2,0,0), '#e01b24', th); drop(th, a+.08, .4, .12); ell('sun', (3.2,30,16.5), (1.6,1.6,1.6), emis('#fff2b0', 14), None, 32); cam(a, b, (.55,TY-2.05,TZ+.50), (0,TY,TZ+.40), (-.03,TY-1.85,TZ+.44), (0,TY,TZ+.37), 27, 8, 1.8)
def s30(a, b):   # 12 nights become 6
    e, T = calset(sk=HOT, dry=True); [tile(e, T, i, EMP, '#7b7468') for i in range(30)]; t0 = w('s30','बुकिंग')+.05; G = [tile(e, T, i, GLD, y=-.014, sub='बुक') for i in WKND]; [flip(g, t0+.085*k, True) for k, g in enumerate(q for j, q in enumerate(G) if j % 2 == 1)]; cam(a, b, (.8,-9.5,1.7), (0,-5.6,1.56), (-.1,-9.2,1.62), (.05,-5.6,1.52), 27, 8, 3.6)
def s31(a, b):   # the last bundle is blown away
    deskset(HOT, dry=True); B = money(1, 1, 0, TY-.05, frac=.8, s=1.8); pl = plate('नफा', (0,TY+.18,TZ), .15, '#17a05a', up=.08); t = w('s31','नफा')+.12; [go(o, t+i*.03, (2.4,.4,.7), .34) for i, o in enumerate(B)]; key(pl, 'rotation_euler', [(F(t),(0,0,0)),(F(t)+6,(1.5,0,.2))]); go(pl, t, (0,.0,.012), .1); cam(a, b, (-.35,TY-1.55,TZ+.42), (0,TY,TZ+.12), (-.12,TY-1.42,TZ+.38), (.05,TY,TZ+.12), 30, 8, 1.4)
def s32(a, b):   # money leaves the wallet
    deskset(HOT, dry=True); wl, N_ = wallet((0,TY-.10,TZ+.001), .08, 0); wl.scale = (2.5,)*3; r = np.random.default_rng(6); t0, t1 = w('s32','खिशातून'), w('s32','भरावे')+.3
    for i in range(30):
        o = env.note_sheet(None, .35); o.scale = (1.7,)*3; t = t0+(t1-t0)*i/29; f0 = F(t); L = Vector((r.uniform(-.12,.12),TY+.03,TZ+.10)); sg = 1 if i % 2 else -1; vx, vy, vz = sg*r.uniform(.5,1.8), r.uniform(-.7,.5), r.uniform(2.6,3.8); vis(o, t)
        for q in range(0, 30, 2): u = q/30; o.location = L+Vector((vx*u,vy*u,vz*u-2.1*u*u)); o.rotation_euler = (.9+u*(4+i % 4),u*5*sg,u*3+i); o.keyframe_insert('location', frame=f0+q); o.keyframe_insert('rotation_euler', frame=f0+q)
        linear(o)
    pl = plate('−₹५१,०००', (0,TY+.22,TZ), .125, '#b3101c', up=.34); pop(pl, w('s32','₹५१')-.03, .22); P(AMIT, 'm_gestic_talk_nervous_01', (-.74,TY+1.25,.04), .18, F(a), 20); cam(a, b, (.40,TY-1.95,TZ+.68), (0,TY,TZ+.32), (.0,TY-1.72,TZ+.52), (0,TY,TZ+.30), 27, 8, 1.75)
def loandoc():
    im = Image.new('RGB', (1000, 1300), '#fffdf4'); d = ImageDraw.Draw(im); d.rectangle([0,0,1000,190], fill='#22406e'); d.text((500,102), 'बँक कर्ज', font=FT(118,800), fill='#ffffff', anchor='mm'); [d.text((80,y), l, font=FT(66), fill='#3b4650', anchor='lm') or d.text((920,y), v, font=FT(72,800), fill='#22303a', anchor='rm') for y, l, v in ((320,'कर्जाची रक्कम','₹५० लाख'),(440,'मासिक हप्ता','₹६५,०००'),(560,'बाकी','₹०'))]; [d.line([80,y,920,y], fill='#d3dbe0', width=5) for y in (380,500,620,1080,1160)]; return im
def stampimg(): im = Image.new('RGBA', (900, 420), (0,0,0,0)); d = ImageDraw.Draw(im); d.rounded_rectangle([18,18,882,402], 50, outline='#0f9a50', width=26); d.text((450,220), 'कर्ज फिटलं!', font=FT(170,800), fill='#0f9a50', anchor='mm'); return im
def s33(a, b):
    deskset(); g = empty('ld', (0,TY-.02,TZ+.003), None, (0,0,-.05)); box('p', (.62,.806,.004), (0,0,0), simple('#fffdf4', .8, name='bp'), g, .001); pic(png('loandoc', loandoc), .62, (0,0,.0025), (0,0,0), g, .05); t = w('s33','कर्ज')+.06; s = empty('sm', (0,-.12,.0040), g, (0,0,.16)); pic(png('stampimg', stampimg), .54, (0,0,0), (0,0,0), s, .15); vis(s, t); h = empty('st', (.02,TY-.16,TZ+.007), None, (0,0,.11)); box('b', (.56,.27,.05), (0,0,.030), TEAK('#8a4f28'), h, .012); revolve('hd', [(.001,.05),(.055,.05),(.035,.12),(.03,.18),(.062,.25),(.055,.31),(.001,.33)], simple('#e02222', .2, coat=1, name='sth'), h, 36, axis='Z'); key(h, 'location', [(F(a),(.05,TY-.22,TZ+.62)),(F(t)-4,(.02,TY-.17,TZ+.40)),(F(t),(.02,TY-.16,TZ+.007)),(F(t)+3,(.02,TY-.16,TZ+.007)),(F(t)+10,(.42,TY+.05,TZ+.55)),(F(b)+2,(.80,TY+.1,TZ+.70))]); c = cam(a, b, (-.40,TY-1.30,TZ+1.10), (0,TY-.02,TZ+.05), (-.08,TY-1.02,TZ+1.02), (0,TY-.04,TZ+.02), 28, 9, 1.4); shake(c, t, .012)
def insta():
    W, H = 1080, 2220; im = Image.new('RGB', (W, H), '#ffffff'); d = ImageDraw.Draw(im); v = villapic(); d.text((540,130), 'sahyadri.villa', font=FT(72,800), fill='#1b2226', anchor='mm'); a = v.resize((280,280)); m = Image.new('L', (280,280), 0); ImageDraw.Draw(m).ellipse([0,0,279,279], fill=255); d.ellipse([44,224,356,536], outline=PINK, width=12); im.paste(a, (60,240), m)
    for i, (n, l) in enumerate((('९६','पोस्ट'),('१२ ह.','फॉलोअर्स'))): d.text((560+i*290,345), n, font=FT(82,800), fill='#1b2226', anchor='mm'); d.text((560+i*290,435), l, font=FT(50), fill='#5d6870', anchor='mm')
    d.text((60,620), 'मुळशीतला खासगी पूल व्हिला', font=FT(60), fill='#1b2226', anchor='lm'); d.rounded_rectangle([60,690,1020,820], 30, fill='#2f7df0'); d.text((540,760), 'थेट बुकिंगसाठी मेसेज करा', font=FT(62,800), fill='#ffffff', anchor='mm'); q = 354; cr = ((0,0,700,700),(300,150,900,750),(150,300,850,1000),(420,280,1080,940),(0,350,600,950),(200,50,1000,850),(100,200,700,800),(350,350,1050,1050),(50,0,850,800))
    for i, c in enumerate(cr): im.paste(v.crop(c).resize((q-8,q-8)), (4+(i % 3)*(q+5), 880+(i//3)*(q+8)))
    return im
def s34(a, b):
    deskset(); q = empty('ph', (0,TY+.02,TZ+.42), None, (-.08,0,.0)); phone((0,0,0), (0,0,0), png('insta', insta), q, .40, 1.0, 1.1); box('st', (.26,.15,.025), (0,TY+.05,TZ+.012), TEAK(), None, .008); pop(q, a+.08, .22); t0, t1 = w('s34','डायरेक्ट'), w('s34','यायला')+.2
    for i, (s, x, z, c) in enumerate((('शनिवारी मोकळं आहे?',-.33,.62,'#17a05a'),('२ रात्री बुक करा',.33,.47,'#17a05a'),('आगाऊ पैसे पाठवले',-.34,.30,'#0d6e6e'),('पुढच्या महिन्यातही!',.34,.15,'#0d6e6e'))): g = empty('ms', (x,TY-.13-.02*i,TZ+z)); label(s, .056, (0,0,0), (PI/2,0,0), '#ffffff', g, bg=c, pad=(.55,.28), rad=.45, emit=.25); pop(g, t0+(t1-t0)*i/3, .2)
    cam(a, b, (-.50,TY-2.05,TZ+.55), (0,TY,TZ+.38), (.05,TY-1.72,TZ+.42), (0,TY,TZ+.375), 27, 8, 1.75)
def s35(a, b):   # 11 bundles: 1,80,000 - 15,000 - 55,000
    day(); ZONE[0] = None; plane('dk2', -8.6, 8.6, -9.5, PY0-1.0, .036, TILE('#f0e2c8', '#cdb994', (1.1,1.1), .4, False)); ttable(); light('AREA', (-1.0,TY-1.1,TZ+1.3), 16, '#fff2dc', 1.0, (0,TY,TZ)); f = flamingo((1.6,-2.4,.02), 2.6); floaty(f, a, b); B = money(11, 2, 0, TY-.06, s=1.7); t0, t1 = a+.2, w('s35','₹१')+.15; [drop(o, t0+(t1-t0)*i/10, .55, .13) for i, o in enumerate(B)]; pl = plate('₹१ लाख+', (0,TY+.20,TZ), .115, '#0c7a4d', up=.20); pop(pl, w('s35','₹१')-.02, .22); confetti(w('s35','₹१')-.1, b, 90, 1.1, TY+.2, 2.4, 4); P(AMIT, 'm_cheer_03', (-.80,TY+1.45,.04), .15, F(a), 10); cam(a, b, (-.65,TY-1.95,TZ+.62), (0,TY,TZ+.24), (.12,TY-1.62,TZ+.42), (-.02,TY,TZ+.23), 28, 8, 1.7)
def s36(a, b):   # the land itself goes up
    day(); estate(); E_ = [(-13,-7.5),(13,-7.5),(13,15.5),(-13,15.5)]; G_ = emis('#ffd21f', 3.0); [box('ln', (abs(E_[(i+1) % 4][0]-x)+.28,abs(E_[(i+1) % 4][1]-y)+.28,.12), ((x+E_[(i+1) % 4][0])/2,(y+E_[(i+1) % 4][1])/2,.08), G_, None, 0) for i, (x, y) in enumerate(E_)]; t = w('s36','वाढते')-.35
    M = simple('#17b35f', .3, coat=.7, name='arr', emit='#17b35f', es=.25)
    for i in range(4): h = 2.2+i*2.1; o = box('br', (1.5,1.5,h), (-5.6+i*2.7,-10.6,0), M, None, .08); o.data.transform(Matrix.Translation((0,0,h/2))); tt = w('s36','जमिनीची')+(t-w('s36','जमिनीची')+.35)*i/3; key(o, 'scale', [(F(tt)-1,(1,1,.0001)),(F(tt)+5,(1,1,1.06)),(F(tt)+8,(1,1,1))])
    g = empty('ld', (-3.2,-11.6,7.4)); tag('जमीन', 1.45, (0,0,0), PINK, parent=g, emit=.3); pop(g, w('s36','जमिनीची')-.02, .22); cam(a, b, (-11,-33,13.5), (0,0,3.6), (-3.5,-31,15.5), (0,0,4.0), 29, 11, 30)
def s37(a, b):   # looks, late sun
    sky(**WARM); ZONE[0] = YARD; site(lit=.45, amp=.9); f = flamingo((1.2,-2.0,.02), 2.4); floaty(f, a, b); cam(a, b, (6.8,-8.8,2.0), (.4,4.5,2.4), (3.6,-9.6,1.5), (.4,4.5,2.5), 24, 9, 10)
MON = ('जाने','फेब्रु','मार्च','एप्रिल','मे','जून','जुलै','ऑगस्ट','सप्टें','ऑक्टो','नोव्हें','डिसें')
def s38(a, b):   # twelve full months, then the end card over the villa at dusk
    sky(**DUSK); ZONE[0] = None; site(True, 1.0, amp=.7); tufts((.6,-9.6),(.3,-13.8), YARD); e = empty('yb', (0,-5.5,.04)); W = TEAK('#8a4f28'); box('b', (2.35,.07,1.95), (0,.05,1.42), W, e, .02); [box('l', (.08,.08,1.0), (s*.95,.07,.45), W, e, .01) for s in (-1,1)]; label('वर्षभर बुकिंग', .20, (0,.010,2.20), (PI/2,0,0), '#ffd23f', e, emit=1.0); t0, t1 = w('s38','वर्षभर'), w('s38','बुकिंगचा')+.25
    for i, m in enumerate(MON): x, z = (-.80+(i % 4)*.533), 1.83-(i//4)*.43; box('t0', (.50,.02,.39), (x,.005,z), simple('#6e655a', .7, name='mt0'), e, .02); g = empty('mt', (x,-.018,z), e); box('t', (.50,.026,.39), (0,0,0), simple('#19b765', .35, coat=.5, name='mtg', emit='#19b765', es=.55), g, .02); label(m, .135, (0,-.0145,.0), (PI/2,0,0), '#ffffff', g, emit=.9); flip(g, t0+(t1-t0)*i/11)
    light('SPOT', (-3,-9,4.5), 700, '#a9b6ff', 1.5, (0,-6.5,0), None, 95); light('SPOT', (.6,-9.0,3.0), 220, '#ffdca6', .4, (0,-5.5,1.4), None, 45); ve = WD[-1][2]; f = flamingo((-2.6,-1.9,.02), .5); floaty(f, a, b)
    P0, P1, P2 = (.6,-9.6,1.55), (.1,-9.0,1.5), (.3,-13.8,2.3); camera([(F(a),P0,(0,-5,1.55)),(F(ve+.12),P1,(0,-5,1.50)),(F(ve+.95),(.2,-12.9,2.1),(.2,3,2.4)),(F(b),P2,(.3,3,2.55))], 26, 8, 5.2)
# ------------------------------------------------------------------ driver
def make(name):
    a, b = CUTS[name]; PS.T0 = a; PS.J.T0 = a; CAST.clear(); ZONE[0] = None; reset(); bpy.app.handlers.frame_change_pre.clear(); setup(); C.scene.cycles.transparent_max_bounces = 10; globals()[name](a, b); C.scene.cycles.use_light_tree = name in ('s07', 's38'); return a, b   # the light tree costs 25% and only helps the shots with many lamps
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True)
    if mode == 'still':
        W_, H_, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W_, H_, n
        ts = [a+(b-a)*.80] if sys.argv[4] == 'mid' else [a+(b-a)*float(x[1:]) if x[0] == 'u' else float(x) for x in sys.argv[4].split(',')]
        for i, t in enumerate(ts): t1 = time.time(); s.frame_set(int(round(F(t)))); s.render.filepath = out.replace('.png', f'_{i}.png') if len(ts) > 1 else out; bpy.ops.render.render(write_still=True); print(f'  {name} {t:.2f} {time.time()-t1:.1f}s', flush=True)
    else:
        W_, H_, n = [int(x) for x in sys.argv[4:7]] if len(sys.argv) > 6 else (720, 1280, 6); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W_, H_, n; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'; im.exr_codec = 'DWAA'; im.color_mode = 'RGB'; R_ = sys.argv[7:]
        s.frame_start = int(R_[0]) if R_ else 1; s.frame_end = int(R_[1]) if R_ else round(b*30)-round(a*30); s.frame_step = int(R_[2]) if len(R_) > 2 else 1
        s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)

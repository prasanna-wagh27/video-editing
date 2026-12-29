"""39 shots of the petrol-pump reel. usage: python3 scenes.py <shot> still <out.png> <sec,sec..> [w h spp] | python3 scenes.py <shot> render <outdir> [w h spp] [f0 f1 [step]]
Times are absolute voiceover seconds. Every 2nd frame is rendered (grade.py rebuilds the in-betweens) except the windows listed in render_all.sh."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pprops import *
CUTS = {k: tuple(v) for k, v in json.load(open(HERE+'/shots.json'))['cuts'].items()}; T0 = 0
def F(t): return (t-T0)*30+1
P = people.person; HERO, SELL, FR, OWN, SHOP = 'h08', 'seller', 'sachin', 'v14', 'dukandar'
def pop(o, t, d=.2, s=1.0): J.popin(o, F(t), d*30, s)
def vis(o, t0=None, t1=None):
    """scale switch: appears at t0, gone at t1"""
    s0 = tuple(o.scale)
    for t, v0, v1 in ((t0, .0001, 1), (t1, 1, .0001)):
        if t is None: continue
        for f, v in ((F(t)-1, v0), (F(t), v1)): o.scale = tuple(a*v for a in s0); o.keyframe_insert('scale', frame=f)
    linear(o)
def drop(o, t, h=.5, d=.20):
    """fall from h above the current place, landing at time t"""
    x, y, z = o.location; f = F(t); s0 = tuple(o.scale)
    for q in range(6): u = q/5; o.location = (x, y, z+h*(1-u*u)); o.keyframe_insert('location', frame=f-d*30*(1-u))
    linear(o)
    for ff, v in ((f-d*30-1, .0001), (f-d*30, 1)): o.scale = tuple(a*v for a in s0); o.keyframe_insert('scale', frame=ff)
def slide(o, t, frm, d=.35):
    """ease in from offset frm, resting at time t"""
    L = Vector(o.location); f = F(t)
    for q in range(8): u = q/7; o.location = L+Vector(frm)*(1-u)**2.2; o.keyframe_insert('location', frame=f-d*30*(1-u))
    linear(o)
def go(o, t, to, d=.35):
    """accelerate away to offset `to`, starting at time t"""
    L = Vector(o.location); f = F(t)
    for q in range(8): u = q/7; o.location = L+Vector(to)*(u*u*(3-2*u)); o.keyframe_insert('location', frame=f+d*30*u)
    linear(o)
def key_(loc, e=110, col='#ffe6c8', s=2.2, tgt=(0,0,1.2)): return light('AREA', loc, e, col, s, tgt)
def fo(x, y, z): return empty('fo', (x,y,z))
DAY = dict(elev=32, az=222, strength=.10, dust=1.6, clouds=.55, sun_strength=4.6); MORN = dict(elev=24, az=140, strength=.17, dust=1.8, clouds=.4, sun_strength=3.6, ccol='#ffe2c4')
EVE = dict(elev=9, az=236, strength=.10, dust=2.2, clouds=.6, sun_strength=2.6, ccol='#ffcfa8'); DULL = dict(elev=36, az=215, strength=.095, dust=4, clouds=.9, sun_strength=1.2, sun_size=20, sat=.5, ccol='#cfd4d8'); IN = dict(elev=38, az=200, strength=.16, dust=1.5, clouds=.4, sun_strength=2.2)
def walk(who, loc, rot, t, clip='m_walk_neutral', pre=0):
    """continuous walk: the clip carries root motion for one double step, so the holder is moved on by one stride at every repeat. returns (empty, arm, metres per second)"""
    f0 = int(round(F(t)))-pre; e, arm, o = P(who, clip, loc, rot, f0, 0); d = D().objects[arm['drv']]; st = d.animation_data.nla_tracks[0].strips[0]; n = st.action_frame_end-st.action_frame_start; st.repeat = 6; S = C.scene
    S.frame_set(f0); C.view_layer.update(); p0 = d.matrix_world.translation.copy(); S.frame_set(int(f0+n)-1, subframe=.98); C.view_layer.update(); D_ = d.matrix_world.translation-p0; D_ *= n/(n-.02); D_.z = 0; L = Vector(e.location)
    for k in range(6): e.location = L+D_*k; e.keyframe_insert('location', frame=f0+k*n)
    for fc in fcurves(e):
        for q in fc.keyframe_points: q.interpolation = 'CONSTANT'
    return e, arm, D_/(n/30)

GOLD = dict(elev=11, az=236, strength=.19, dust=2.2, clouds=.5, sun_strength=5.4, ccol='#ffc79a'); DUSK = dict(elev=2.2, az=250, strength=.085, dust=2, clouds=.6, sun_strength=.35, ccol='#ff9a6a'); NITE = dict(elev=.5, az=250, strength=.05, dust=1.5, clouds=.5, sun_strength=.06, ccol='#7f8fc0'); NOON = dict(elev=62, az=200, strength=.10, dust=3.5, clouds=.25, sun_strength=4.0, sat=.7)
def spin(rows):
    """running displays: rows = [(text object, t0, v0, t1, v1, format)]"""
    def upd(s, *_):
        for o, t0, v0, t1, v1, f in rows: u = max(0, min(1, (s.frame_current-F(t0))/(F(t1)-F(t0)))); o.data.body = f(v0+(v1-v0)*u)
    bpy.app.handlers.frame_change_pre.append(upd)
f2 = lambda v: f'{v:.2f}'; f0_ = lambda v: f'{v:.0f}'
def mv(v, a, b, x0, x1, ease=False, R=.30): run(v, F(a), x0, F(b), x1, ease, R); return v
def desk(sk=DAY, bg=True, warm=26, w=1.7, d=1.05, busy=False, dy=8.0, night=False):
    """table-top (z=0) on the forecourt edge with the station out of focus behind it"""
    if bg:
        def st():
            station(night=night, far=True, tot=False, rd=False)
            if busy: car((-3.4,-5.0,0), 0, '#8f1a16', 'suv', lamp=1 if night else 0); bike((2.0,-5.2,0), 0, rider='cust1')
        behind(st, dy=dy)
    sky(**sk); table(w, d); key_((-1.2,-1.4,1.5), warm, '#ffe6c4', 1.0, (0,0,.1)); light('AREA', (1.4,-.3,1.3), warm*.4, '#dfe8ff', .9, (0,0,.1))
def hop(o, t, to, d=.34, h=.22, rot=0):
    """arc to an absolute place, leaving at t"""
    L = Vector(o.location); T_ = Vector(to); f = F(t); r0 = o.rotation_euler[2]
    for q in range(10): u = q/9; e = u*u*(3-2*u); o.location = L.lerp(T_, e)+Vector((0,0,h*4*u*(1-u))); o.rotation_euler[2] = r0+rot*e; o.keyframe_insert('location', frame=f+d*30*u); o.keyframe_insert('rotation_euler', frame=f+d*30*u)
    linear(o)
def pile(n, x, y, cols=1, frac=0, s=1.0, z=0, seed=0):
    """n bundles (+ a part bundle) in absolute coordinates, bottom -> top"""
    r = np.random.default_rng(seed); out = []
    for i in range(n+(1 if frac else 0)):
        c, lv = i % cols, i//cols; L = (x+(c-(cols-1)/2)*.158*s+r.normal(0,.0016), y+r.normal(0,.0016), z+lv*.0228*s)
        out.append(env.bundle(L, r.normal(0,.03), None, s) if i < n else part(frac, L, None, .02, s))
    return out
def crate(txt, x, y, col, s=1.0):
    e = empty('crt', (x,y,0)); M = paint(col, .45, .2); W, D__, H = .26*s, .15*s, .085*s
    for q in (-1, 1): box('a', (W,.008,H), (0,q*D__/2,H/2), M, e, .003); box('b', (.008,D__,H), (q*W/2,0,H/2), M, e, .003)
    box('c', (W,D__,.008), (0,0,.004), M, e, .002); label(txt, .050*s, (0,-D__/2-.005,H*.48), (PI/2,0,0), '#ffffff', e); return e
# ------------------------------------------------------------------ hook: the station at dusk
def s01(a, b):
    S = station(True); sky(**DUSK); mv(car((0,-5.2,0), 0, '#e9ebec', lamp=1), a-.7, 1.75, -15, -3.5, True); car((3.4,-.1,0), 0, '#8f1a16', 'suv', lamp=1); mv(bike((0,-13.6,0), 0, '#b01818', 1, 'cust1'), a, b, -7, 9); mv(tanker((0,-17.4,0), PI), a, b, -9, 4, R=.52)
    P('staff1', 'm_idle_neutral_01', (-2.0,-3.65,0), .4, F(a), 10); P('staff2', 'm_gestic_talk_neutral_01' if False else 'm_idle_neutral_03', (5.0,-3.7,0), -.2, F(a), 30); spin([(d[1][0], a, 120+q*310, b, 610+q*320, f2) for q, d in enumerate(S['disp'])]+[(d[1][1], a, 1+q*3, b, 6+q*3, f2) for q, d in enumerate(S['disp'])])
    camera([(F(a), (-9.0,-20.6,.85), (-.9,-1,3.3)), (F(1.0), (-6.2,-17.2,1.25), (-.4,-1,3.2)), (F(b), (-4.4,-15.2,1.7), (-.2,-1,3.0))], 26)
def s02(a, b):
    S = station(True, far=True, tot=False, out=-1); sky(**DUSK); t = S['disp'][0][1]; e = drum((-2.76,-4.25,0)); B = pile(10, -2.76, -4.28, 2, s=1.45, z=.872)
    [drop(o, a+.22+i*.12, .75, .16) for i, o in enumerate(B)]; spin([(t[0], a, 21000, 3.3, 500000, f0_), (t[1], a, 200, 3.3, 4784, f0_)]); car((-5.9,-5.2,0), 0, '#e9ebec', lamp=1); car((3.4,.0,0), 0, '#1d3c66', 'sedan', lamp=1)
    key_((-4.2,-6.0,2.6), 60, '#ffe2bc', 1.2, (-2.8,-3.8,1.1)); camera([(F(a), (-3.6,-6.6,1.75), (-3.12,-2.6,1.80)), (F(b), (-2.9,-6.05,1.60), (-2.95,-2.9,1.54))], 32, 6, fo(-2.8,-3.6,1.3))
def s03(a, b):
    station(True, tot=False); sky(**DUSK); P(HERO, 'm_gestic_talk_relaxed_01', (-1.0,-6.6,0), 0, F(a), 148); car((-4.8,-5.0,0), 0, '#e9ebec', lamp=1); car((4.0,-.0,0), 0, '#8f1a16', 'suv', lamp=1); P('staff1', 'm_idle_neutral_01', (1.6,-3.7,0), .2, F(a), 10); mv(bike((0,-5.2,0), 0, '#1d3c66', 1, 'cust1'), a, b, 1.6, 6.4)
    key_((-2.6,-9.8,2.0), 330, '#ffe6c8', 1.6, (-1,-6.6,1.3)); key_((1.6,-8.6,2.4), 50, '#bcd0ff', 1.2, (-1,-6.6,1.3)); camera([(F(a), (-1.5,-10.3,1.35), (-.9,-6,1.62)), (F(b), (-1.05,-9.2,1.5), (-.98,-6,1.52))], 34, 4, fo(-1,-6.6,1.4))
# ------------------------------------------------------------------ own land, ₹1 crore, the pump goes up
def s04(a, b):
    station(bare=True); sky(**MORN); m = env.soil_mat(0, .3, '#c9a27c', road=False); walk(HERO, (-.50,-5.6,0), .02, a, pre=20); key_((-2.6,-12.6,2.2), 260, '#ffeccc', 2.0, (-.6,-7,1.3)); r = np.random.default_rng(5)
    pl = plane('lot', -14.5, 14.5, -11, 16, .004, textured('ground-color.jpg', 'ground-normal.jpg', .30, .95, '#c08a5c', .9, 'FLAT', 1.0, vary=.3)); env.scatter_glb('grass', [(float(r.uniform(-14,14)), float(r.uniform(-10,15)), 0) for _ in range(130)], .12, .34)
    for x in range(-14, 15, 4): [cyl('ps', (x,y,0), (x,y,1.2), .045, simple('#d8d2c2', .8, name='post'), None, 10) for y in (-10.6, 15.6)]; 
    [tube('wr', [(-14,-10.6,z),(14,-10.6,z)], .006, simple('#8a8d90', .4, .8), None, 1, False) for z in (.45,.8,1.1)]
    e = empty('bd', (1.25,-5.6,0), None, (0,0,-.10)); [cyl('p', (x,0,0), (x,0,1.9), .04, simple('#7a5a3a', .8, name='wpst'), e, 12) for x in (-.75,.75)]; box('b', (1.9,.05,.85), (0,-.05,1.55), simple('#f4efe0', .5, name='bdw'), e, .01); label('स्वतःची जागा', .30, (0,-.08,1.66), (PI/2,0,0), '#a3190f', e); label('रोहित', .22, (0,-.08,1.31), (PI/2,0,0), '#1f4d8c', e)
    camera([(F(a), (1.2,-15.6,2.0), (.55,-4,1.5)), (F(b), (.55,-14.0,1.7), (.45,-4,1.45))], 32, 9, fo(0,-7,1.2))
def s05(a, b):
    S = station(); sky(**DAY); plane('lot', -14.5, 14.5, -11, 16, -.004, textured('ground-color.jpg', 'ground-normal.jpg', .30, .95, '#c08a5c', .9, 'FLAT', 1.0, vary=.3)); f = S['fc']; f.scale = (1,1,1)
    f.location.z = 0; key(f, 'scale', [(F(a), (.001,.001,1)), (F(a+.40), (1,1,1))]); slide(S['isl'], a+.75, (0,0,-1.2), .35); vis(S['isl'], a+.40); slide(S['canopy'], 9.95, (0,0,9), .60); [pop(e, 9.95+i*.13, .22) for i, (e, _) in enumerate(S['disp'])]; slide(S['office'], 9.55, (0,0,-4.5), .5); vis(S['office'], 9.05); slide(S['totem'], 10.75, (0,0,-7.5), .4); vis(S['totem'], 10.35)
    camera([(F(a), (-11.5,-21,8.6), (0,-.5,1.6)), (F(b), (-7.5,-23,5.6), (-.4,0,2.9))], 28)
# ------------------------------------------------------------------ 5,000 litres a day
def traffic(a, b, lamp=0, hw=False, busy=1):
    c = lambda i: CARS[i % 6]; mv(car((0,-5.2,0), 0, c(0), 'hatch', lamp=lamp), a-1, a+1.4, -17, 3.6, True); mv(car((0,-5.2,0), 0, c(1), 'suv', lamp=lamp), a-.2, a+2.2, -19, -3.4, True); car((3.5,-.1,0), 0, c(3), 'sedan', lamp=lamp); mv(bike((0,0,0), 0, '#b01818', lamp, 'cust2'), a-1.0, b+.5, -3, 14); mv(rick((0,-7.6,0), 0, lamp), a-.5, b, -12, 3)
    mv(tanker((0,-17.5,0), PI), a-.5, b, -14, 12, R=.52); mv(car((0,-13.4,0), 0, c(4), 'sedan', lamp=lamp), a, b, -16, 14); mv(bike((0,-12.6,0), 0, '#1d3c66', lamp, 'cust1'), a-.4, b, -6, 9)
    P('staff1', 'm_idle_neutral_01', (-2.0,-3.65,0), .4, F(a), 10); P('staff2', 'm_idle_neutral_03', (5.0,-3.7,0), -.2, F(a), 30); P('staff3', 'm_gestic_talk_right_01', (1.9,1.1,0), .2, F(a), 10)
def s06(a, b): station(); sky(**DAY); traffic(a, b); camera([(F(a), (8.5,-25,9.5), (.2,-3,1.2)), (F(b), (5.0,-22,6.4), (-.2,-2.5,1.8))], 29)
def s07(a, b):
    station(tot=False, rd=False); sky(**DAY); v1, l1 = vat((-.74,-6.8,0), h=2.5, col='#e0601a'); v2, l2 = vat((.74,-6.8,0), h=2.5, col='#e3b92e', name='डिझेल', bg='#1f4fa8'); car((-4.6,-5.0,0), 0, '#8f1a16', 'suv')
    for l, t0, t1, v in ((l1, 14.0, 15.1, .4), (l2, 15.4, 16.6, .6)): key(l, 'scale', [(F(a)-2, (1,1,.004)), (F(t0), (1,1,.004)), (F(t1), (1,1,v))])
    key_((-3.4,-10.4,3.2), 200, '#fff0dc', 2.0, (0,-6.8,1.2)); camera([(F(a), (-1.3,-13.4,1.75), (0,-6,1.05)), (F(b), (.6,-13.0,1.95), (0,-6,1.05))], 33, 6, fo(0,-7.3,1.2))
def tower(s=1.0, x=0, y=0):
    r = np.random.default_rng(2); return [[env.bundle((x+(i-1.5)*.156*s+r.normal(0,.0016), y+(j-1)*.071*s+r.normal(0,.0014), k*.0229*s), r.normal(0,.02), None, s) for j in range(3) for i in range(4)] for k in range(25)]
def s08(a, b):
    desk(busy=True); T = tower()
    for k, L in enumerate(T):
        for q, o in enumerate(L): drop(o, a+.25+k*.072+q*.004, .34, .12)
    camera([(F(a), (-.35,-1.45,.50), (0,0,.20)), (F(19.5), (.10,-1.75,.62), (0,0,.30)), (F(b), (.22,-1.70,.60), (0,0,.30))], 33, 5, fo(0,-.1,.25))
def s09(a, b):
    station(); sky(**DAY); P(HERO, 'm_gestic_presentation_right_01', (0,-7.0,0), 0, F(a), 8); car((-5.0,-5.0,0), 0, '#e9ebec'); car((4.6,-5.0,0), 0, '#1d3c66', 'sedan')
    for w, c, x, y, r, o in (('v14','m_claphands_01',-1.15,-6.5,.75,10),('cust1','m_cheer_01',1.15,-6.4,-.65,16),('w01','f_gestic_listen_accept_01',-1.85,-5.7,.6,20),('dukandar','m_claphands_01',1.95,-5.7,-.6,30),('cust2','m_claphands_01',-.75,-5.2,.2,22),('w02b','f_gestic_listen_relaxed_01',.80,-5.2,-.2,4)): P(w, c, (x,y,0), r, F(a), o)
    key_((-2.8,-10.6,3), 170, '#ffeccc', 2.0, (0,-7,1.3)); camera([(F(a), (-.8,-12.6,1.35), (0,-6,2.0)), (F(b), (.35,-11.2,1.55), (0,-6,1.72))], 32, 6, fo(0,-7,1.4))
# ------------------------------------------------------------------ 96 % leaves, commission stays
def s10(a, b):
    desk(busy=True); T = tower()
    for k, L in enumerate(T[1:]):
        for o in L: go(o, 24.35+(23-k)*.012, (1.9,.12,.42), .55)
    camera([(F(a), (.22,-1.70,.60), (0,0,.30)), (F(24.4), (.05,-1.50,.62), (0,0,.27)), (F(b), (-.05,-1.02,.42), (0,0,.08))], 33, 5, fo(0,-.1,.15))
def s11(a, b):
    desk(); oilco((-.245,.18,0), .74); bankmini((.255,.18,0), .74, 'टॅक्स', '#dfe3e6', '#2f4f7a'); r = np.random.default_rng(4)
    for i in range(34):
        left = i % 2 == 0; x = -.245 if left else .255; o = env.bundle((r.normal(0,.05), -.55, .012), r.normal(0,.4), None, 1.0); t = a+.10+i*.066; hop(o, t, (x+r.normal(0,.05), .13, .06), .34, .10, r.normal(0,1.2)); vis(o, t-.05 if i else None, t+.34)
    camera([(F(a), (-.30,-1.50,.60), (0,.06,.14)), (F(b), (.20,-1.42,.52), (.005,.08,.14))], 32, 5, fo(0,.02,.12))
def s12(a, b):
    station(tot=False); sky(**DAY); drum((.62,-7.05,0)); pile(12, .62, -7.08, 2, s=1.4, z=.872); P(HERO, 'm_gestic_listen_accept_01', (-.28,-7.0,0), .25, F(a), 6); car((-4.8,-5.0,0), 0, '#5d666d', 'sedan'); car((4.4,-.1,0), 0, '#8f1a16', 'suv')
    key_((-2.2,-10.0,2.0), 230, '#ffeccc', 1.6, (0,-7,1.3)); camera([(F(a), (.9,-11.0,1.55), (.12,-6.8,1.35)), (F(b), (.35,-9.75,1.50), (.15,-6.9,1.20))], 33, 4.5, fo(.1,-7.05,1.2))
def pour(a, b, col, gcol, coins, vals, sk=DAY):
    desk(sk); lq = jar((-.13,.04,0), col); key(lq, 'scale', [(F(a)-2, (1,1,.01)), (F(a+.15), (1,1,.01)), (F(a+1.45), (1,1,1))]); g = gun((-.105,.04,.42), (0,-.15,.15), None, gcol); st = cyl('strm', (-.158,.035,.225), (-.148,.036,.02), .006, fuel(col), None, 16, 0); vis(st, a+.12, a+1.45); hose([(.13,.075,.575),(.30,.10,.60),(.52,.16,.42),(.70,.22,.05),(.80,.26,-.3)])
    for i, (t, v) in enumerate(zip(coins, vals)): c = coin((.015+(i % 3)*.105+.03*(i//3),-.09-(i//3)*.105+.02*(i % 2),.0055), (0,0,.25*math.sin(i*2.1)), v, .050 if v == '1' else .042); drop(c, t, .30, .15)
    camera([(F(a), (-.12,-1.20,.44), (.01,0,.175)), (F(b), (.10,-1.15,.50), (.015,0,.150))], 34, 4.5, fo(.03,-.03,.08))
def s13(a, b): pour(a, b, '#e0601a', '#1f8a3c', (32.05,32.17,32.29,32.41,32.60), ('1','1','1','1','40p'))
def s14(a, b): pour(a, b, '#e3b92e', '#1f4fa8', (34.49,34.60,34.71), ('1','1','1'))
def s15(a, b):
    S = station(); sky(**GOLD); traffic(a, b); camera([(F(a), (-13,-20,13.5), (.4,-3.5,.8)), (F(b), (-7.5,-23,11.0), (.2,-3.5,1.0))], 29)
def s16(a, b):
    desk(busy=True); B = pile(10, 0, 0, 2, .68, 1.35); [drop(o, a+.05+i*.10, .34, .13) for i, o in enumerate(B)]; camera([(F(a), (-.32,-1.05,.40), (0,0,.10)), (F(b), (.18,-.92,.34), (0,0,.085))], 34, 4.5, fo(0,-.06,.08))
# ------------------------------------------------------------------ costs
BOX = (('पगार','#1f4fa8',-.255),('लाईट','#d98a14',0),('मेंटेनन्स','#2b7a4b',.255))
def s17(a, b):
    desk(); pile(10, 0, .16, 2, .68, 1.2); [slide(crate(t, x, -.22, c, .90), a+.42+i*.30, (0,-.9,0), .34) for i, (t, c, x) in enumerate(BOX)]; camera([(F(a), (0,-1.30,.54), (0,0,.09)), (F(b), (.06,-1.46,.62), (0,-.04,.07))], 33, 6, fo(0,-.12,.06))
def s18(a, b):
    station(tot=False); sky(**DAY); W = [('staff1',0,20),('staff2',0,5),('staff3',0,40),('staff2',.0,55),('staff1',.0,70),('staff3',0,15),('staff1',0,44),('staff3',0,66),('staff2',0,31)]
    for i, (w, _, o) in enumerate(W): row = i % 2; P(w, ('m_idle_neutral_01','m_idle_neutral_03')[i % 2], (-3.9+i*.62,-6.6+.95*row,0), .06*(4-i), F(a), o, scale=1-.02*(i % 3))
    P('v14', 'm_idle_neutral_01', (1.75,-5.7,0), -.25, F(a), 12); P('seller', 'm_gestic_talk_relaxed_01', (2.0,-7.3,0), -.45, F(a), 12); key_((-3.4,-11.2,3), 220, '#ffeccc', 2.4, (-1,-6.5,1.2)); camera([(F(a), (-3.2,-11.3,1.45), (-3.0,-6,1.45)), (F(44.4), (1.1,-11.5,1.5), (.9,-6,1.45)), (F(b), (1.5,-11.6,1.52), (1.2,-6,1.45))], 32, 7, fo(-.8,-6.6,1.2))
def s19(a, b): station(True); sky(**NITE); car((3.5,-.1,0), 0, '#8f1a16', 'suv', lamp=1); mv(car((0,-13.4,0), 0, '#e9ebec', 'hatch', lamp=1), a, b, -9, 4); camera([(F(a), (-9,-21,3.4), (-.5,0,2.9)), (F(b), (-7.4,-19.4,3.0), (-.5,0,2.9))], 29)
def s20(a, b):
    S = station(True, tot=False); sky(**NITE); genset((8.3,6.8,0), -.25); puffs((9.2,6.6,2.1), F(a), F(b), 9); drum((6.35,6.0,0), '#1f8a3c'); drum((6.95,6.35,0)); key_((6.6,1.6,3.2), 200, '#ffdcae', 1.4, (8.3,6.6,.8)); key_((11.6,4.0,2.8), 60, '#a9c4ff', 1.0, (8.3,6.6,1.0)); camera([(F(a), (7.6,-.6,1.9), (8.1,7,1.35)), (F(b), (8.6,-.2,1.65), (8.2,7,1.25))], 28, 6, fo(8.2,6.4,1))
def s21(a, b):
    S = station(tot=False, vals=('----','----','----')); sky(**DAY); e, t = S['disp'][0]; P('operator', 'm_gestic_talk_right_01', (-4.02,-3.75,0), 2.4, F(a), 12); P(HERO, 'm_gestic_thoughtful_01', (-2.42,-4.1,0), -.45, F(a), 10); cone(-4.2,-5.0); cone(-2.45,-5.3)
    bx = empty('tb', (-3.15,-4.45,0), None, (0,0,.2)); R = paint('#c8321c', .4); box('b', (.46,.22,.16), (0,0,.08), R, bx, .012); tube('h', [(-.12,0,.16),(-.12,0,.25),(.12,0,.25),(.12,0,.16)], .010, CHROME(), bx, 3, False); [box('w', (.26,.03,.012), (.05+q*.05,-.22-q*.06,.008), CHROME(), bx, .004, rot=(0,0,.3*q)) for q in range(3)]; key_((-5.4,-7.4,2.7), 90, '#ffeccc', 1.4, (-3.2,-3.6,1.2))
    camera([(F(a), (-2.1,-9.2,1.5), (-3.15,-3,1.32)), (F(b), (-3.3,-8.6,1.55), (-3.2,-3,1.30))], 31, 6, fo(-3.2,-3.7,1.2))
def s22(a, b):
    desk(busy=True); B = pile(10, 0, .16, 2, .68, 1.2); [crate(t, x, -.22, c, .90) for t, c, x in BOX]
    for i, (o, k) in enumerate(((B[10],0),(B[9],0),(B[8],0),(B[7],1),(B[6],2))): hop(o, a+.18+i*.24, (BOX[k][2], -.22, .012+.027*(i if k == 0 else 0)), .36, .26, .1)
    part(.48, (-.095,.16,.0274*3), None, .02, 1.2) if False else None
    camera([(F(a), (.06,-1.46,.62), (0,-.04,.07)), (F(54.6), (.0,-1.36,.56), (0,.02,.07)), (F(b), (-.12,-.86,.36), (0,.12,.06))], 33, 5, fo(0,.05,.06))
# ------------------------------------------------------------------ loan
def s23(a, b):
    desk(DULL); bankmini((-.21,.22,0), .80); w1 = weight('₹८० लाख\nकर्ज', 1.0); w1.location = (.10,-.06,0); w1.rotation_euler = (0,0,-.12); drop(w1, 58.60, .75, .24); w2 = weight('व्याज', .74, '#7a1f18'); w2.location = (.335,-.02,0); w2.rotation_euler = (0,0,-.22); drop(w2, 60.75, .75, .24); [o.keyframe_insert('location', frame=F(b)) for o in (w1, w2)]
    camera([(F(a), (-.34,-1.30,.42), (-.08,.08,.16)), (F(58.8), (-.10,-1.36,.44), (.01,.05,.14)), (F(b), (.10,-1.42,.46), (.03,.04,.13))], 33, 5, fo(.1,-.02,.12))
def s24(a, b):
    desk(DULL); bankmini((.21,.22,0), .80); B = pile(5, -.20, -.02, 1, .48, 1.25)
    for i, o in enumerate(B[:2:-1]): hop(o, 62.15+i*.26, (.20+.02*i,.02,.012+.028*i), .42, .20, .3)
    camera([(F(a), (-.28,-1.30,.46), (.0,.03,.12)), (F(b), (.10,-1.26,.42), (.02,.04,.12))], 33, 5, fo(.02,0,.1))
def s25(a, b):
    station(); sky(**GOLD); P(HERO, 'm_gestic_thoughtful_01', (-.45,-7.0,0), .12, F(a), 14); car((-5.2,-5.0,0), 0, '#5d666d', 'sedan'); key_((-2.4,-10.2,2.0), 230, '#ffe2bc', 1.6, (-.4,-7,1.3)); camera([(F(a), (.9,-11.6,1.3), (-.25,-5,2.05)), (F(b), (.2,-10.0,1.5), (-.35,-6,1.6))], 32, 5, fo(-.4,-7,1.4))
def s26(a, b):
    station(tot=False); sky(**GOLD); drum((.35,-7.6,0)); B = pile(3, .35, -7.62, 1, .08, 1.5, .872); P(HERO, 'm_gestic_listen_sad_01', (-.22,-6.6,0), .1, F(a), 8); key_((-1.8,-9.6,1.9), 110, '#ffdcb0', 1.2, (.1,-7.3,1.1)); camera([(F(a), (.75,-9.45,1.42), (.10,-7,1.16)), (F(b), (.45,-9.0,1.32), (.14,-7,1.12))], 33, 2.8, fo(.35,-7.7,.95))
# ------------------------------------------------------------------ quiet road
def s27(a, b):
    station(dry=True, lit=.15, wet=0); sky(**NOON); r = np.random.default_rng(6); env.scatter_glb('grass', [(float(r.uniform(-16,16)), float(r.uniform(-24,-20)), 0) for _ in range(60)], .15, .4)
    for i in range(7): c = mesh('lf', [(-.09,0,0),(0,-.045,.02),(.09,0,0),(0,.045,.02)], [(0,1,2,3)], simple('#a8742c', .8, name='leaf')); f0 = F(a); x0 = -6+i*1.5; [(setattr(c, 'location', (x0+q*.42, -13-i*.35+.3*math.sin(q+i), .10+.16*abs(math.sin(q*1.3+i)))), setattr(c, 'rotation_euler', (q*1.1, q*.8+i, q*.5)), c.keyframe_insert('location', frame=f0+q*5), c.keyframe_insert('rotation_euler', frame=f0+q*5)) for q in range(15)]
    camera([(F(a), (-3.0,-24,1.0), (0,-2,3.0)), (F(b), (-1.6,-23,1.15), (0,-2,2.9))], 27)
def s28(a, b):
    station(dry=True, lit=.15, wet=0, tot=False, vals=('0.00','0.00','104.50')); sky(**NOON); chair((-2.22,-4.05,0), .25); P('staff1', 'm_sit_chair_idle_neutral_01', (-2.22,-4.05,0), .25, F(a), 10); chair((-4.18,-4.05,0), -.2, '#1f4fa8'); P('staff2', 'm_sit_chair_gestic_thoughtful', (-4.18,-4.05,0), -.2+.3, F(a), 10) if os.path.exists(people.P+'/anim/m_sit_chair_gestic_thoughtful.fbx') else P('staff2', 'm_sit_chair_idle_nervous_01', (-4.18,-4.05,0), .1, F(a), 10)
    key_((-4.6,-8.4,2.6), 80, '#fff0dc', 1.6, (-3.2,-3.6,1.1)); camera([(F(a), (-2.4,-10.0,1.5), (-3.2,-3,1.38)), (F(b), (-3.3,-9.1,1.5), (-3.2,-3,1.30))], 31, 6, fo(-3.2,-3.6,1.2))
def s29(a, b):
    desk(DULL); B = pile(10, -.15, .02, 1, .68, 1.15); pile(5, .15, .02, 1, .2, 1.15)
    for i, o in enumerate(B[:3:-1]): go(o, a+.25+i*.09, (-1.3,.1,.30), .45)
    e = label('कमिशन', .050, (-.15,-.16,.035), (PI/2-.35,0,0), '#ffffff', None, bg='#1f8a3c', pad=(.4,.16)); e = label('खर्च', .050, (.15,-.16,.035), (PI/2-.35,0,0), '#ffffff', None, bg='#b01c1c', pad=(.4,.16))
    camera([(F(a), (-.10,-1.22,.44), (0,0,.13)), (F(b), (.05,-1.12,.38), (0,0,.09))], 33, 5, fo(0,-.05,.08))
def s30(a, b):
    desk(DULL); bankmini((.19,.24,0), .80); e, N_ = wallet((-.16,-.10,0), .12, 5); C.view_layer.update()
    for i, o in enumerate(reversed(N_)): M = o.matrix_world.copy(); o.parent = None; o.matrix_world = M; hop(o, 79.75+i*.30, (.19,.08,.08), .48, .20, .5); vis(o, None, 79.75+i*.30+.47)
    camera([(F(a), (-.34,-1.05,.46), (-.08,.0,.08)), (F(b), (.06,-1.24,.44), (.01,.05,.10))], 33, 5, fo(0,-.02,.08))
# ------------------------------------------------------------------ highway, loan gone
def s31(a, b):
    desk(DAY, busy=True); w = weight('₹८० लाख\nकर्ज', 1.25); K = CHROME(); tube('hk', [(0,0,.36),(.035,0,.33),(0,0,.30),(-.03,0,.33)], .010, K, w); cyl('ch', (0,0,.36), (0,0,3.2), .007, K, w); key(w, 'location', [(F(a), (0,.02,0)), (F(82.62), (0,.02,0)), (F(b), (0,.02,.62))]); env.stack((.0,.05,0), 0, (1,1)); camera([(F(a), (-.16,-1.10,.36), (0,0,.18)), (F(b), (.06,-1.18,.40), (0,0,.24))], 33, 5, fo(0,-.08,.12))
def hwy(a, b, lamp=0):
    L = b-a
    for i, (y, d, k, x, v) in enumerate(((-13.3,1,'c0',-14,13),(-13.3,1,'t',-34,11),(-13.3,1,'c3',4,13),(-17.6,1,'c1',-24,18),(-17.6,1,'c4',-5,18),(-24.4,-1,'c5',-14,17),(-24.4,-1,'tk',10,14),(-28.6,-1,'c2',0,13),(-28.6,-1,'t',-22,12),(-13.0,1,'b',-6,12))):
        rot = 0 if d > 0 else PI; loc = (0,y,0); R = .30
        if k == 't': o, _b = env.tipper(loc, rot, True, .3, ('#e2641c','#1f6fa8')[i % 2]); V = (o, [])
        elif k == 'tk': V = tanker(loc, rot)
        elif k == 'b': V = bike(loc, rot, '#b01818', lamp, 'cust2')
        else: n = int(k[1]); V = car(loc, rot, CARS[n], ('hatch','suv','sedan')[n % 3], lamp=lamp)
        mv(V, a, b, x, x+v*L, R=R)
    car((-3.4,-5.1,0), 0, '#e9ebec', lamp=lamp); car((3.4,-5.1,0), 0, '#1d3c66', 'sedan', lamp=lamp); car((-3.6,-.1,0), 0, '#8f1a16', 'suv', lamp=lamp); tanker((4.2,.2,0), 0) if False else sets.tempo((4.0,-.1,0), 0, 3, flag='सप्लाय'); P('staff1', 'm_idle_neutral_01', (-2.0,-3.7,0), .4, F(a), 10); P('staff2', 'm_idle_neutral_03', (5.0,-3.7,0), -.2, F(a), 30)
def s32(a, b): station(hw=True); sky(**GOLD); hwy(a, b); camera([(F(a), (-15,-39,15), (.5,-11,.5)), (F(b), (-9,-37,11.5), (.3,-9,1.0))], 31)
def s33(a, b):
    S = station(tot=False, out=-1); sky(**GOLD); t = S['disp'][0][1]; car((-3.3,-5.1,0), 0, '#e9ebec'); P('staff1', 'm_idle_neutral_01', (-1.65,-3.75,0), .5, F(a), 10); mv(bike((0,-7.4,0), 0, '#b01818', 0, 'cust1'), a, b, -7, 1); car((3.8,-5.1,0), 0, '#8f1a16', 'suv'); car((2.9,.0,0), 0, '#1d3c66', 'sedan'); o, _ = env.tipper((-10.4,-.2,0), 0, True, .3); mv((o, []), a, b, 0, 1.6); spin([(t[0], a, 900, b, 3900, f2), (t[1], a, 9, b, 38, f2)]); camera([(F(a), (3.6,-13.6,1.15), (-1.8,-3,2.0)), (F(b), (1.2,-13.0,1.4), (-1.6,-3,2.0))], 28)
def s34(a, b):
    station(); sky(**GOLD); drum((.40,-7.3,0)); drum((1.00,-7.05,0), '#1f8a3c'); B = pile(10, .40, -7.32, 2, s=1.35, z=.872); B2 = pile(4, 1.00, -7.07, 1, s=1.35, z=.872); [drop(o, a+.02+i*.045, .5, .13) for i, o in enumerate(B)]; [drop(o, 88.55+i*.09, .5, .13) for i, o in enumerate(B2)]; P(HERO, 'm_claphands_01', (-.40,-7.0,0), .22, F(a), 14); car((-4.9,-5.0,0), 0, '#8f1a16', 'suv')
    key_((-2.2,-10.0,2.0), 230, '#ffe2bc', 1.6, (.1,-7,1.2)); camera([(F(a), (.1,-11.4,1.35), (.24,-6.6,1.55)), (F(b), (.55,-10.7,1.45), (.26,-6.8,1.36))], 32, 5, fo(.2,-7.1,1.2))
# ------------------------------------------------------------------ closing
def s35(a, b): station(True); sky(**DUSK); camera([(F(a), (-6.4,-13.5,3.4), (-2.0,-6.2,5.7)), (F(b), (-1.2,-13.8,3.9), (.2,-6.2,5.75))], 31)
def s36(a, b):
    S = station(True, tot=False); sky(**DUSK); t = S['disp'][0][1]; spin([(t[0], a, 104500, b, 480000, f0_), (t[1], a, 1000, b, 5000, f0_)]); key_((-4.4,-5.6,2.4), 30, '#ffe2bc', 1.0, (-3.2,-2.7,1.6)); camera([(F(a), (-3.75,-4.75,1.72), (-3.10,-2.6,1.74)), (F(b), (-3.05,-4.45,1.72), (-3.12,-2.6,1.74))], 34, 6, fo(-3.2,-2.66,1.6))
def s37(a, b): station(True); sky(**DUSK); car((-3.4,-5.0,0), 0, '#e9ebec', lamp=1); camera([(F(a), (-14.6,-17.6,1.5), (-10.6,-8.6,4.0)), (F(b), (-13.6,-16.8,1.8), (-10.4,-8.6,3.8))], 29)
def s38(a, b):
    station(True, tot=False); sky(**DUSK); P(HERO, 'm_gestic_talk_relaxed_01', (-.6,-7.0,0), 0, F(a), 10); car((-5.0,-5.0,0), 0, '#e9ebec', lamp=1); car((3.6,-.1,0), 0, '#8f1a16', 'suv', lamp=1); P('staff1', 'm_idle_neutral_01', (1.7,-3.7,0), .2, F(a), 10); key_((-2.0,-10.2,2.0), 330, '#ffe6c8', 1.6, (-.6,-7,1.3)); key_((2.0,-9.0,2.4), 50, '#bcd0ff', 1.2, (-.6,-7,1.3)); camera([(F(a), (-.2,-10.9,1.5), (-.5,-6,1.62)), (F(b), (-.6,-9.7,1.55), (-.58,-6,1.55))], 34, 4, fo(-.6,-7,1.45))
def s39(a, b):
    S = station(True); sky(**DUSK); mv(car((0,-13.4,0), 0, '#8f1a16', 'suv', lamp=1), a, b, -12, 16); car((-3.4,-5.0,0), 0, '#e9ebec', lamp=1); car((3.5,-.1,0), 0, '#1d3c66', 'sedan', lamp=1); bike((.6,-5.3,0), 0, '#b01818', 1, 'cust1'); P('staff1', 'm_idle_neutral_01', (-2.0,-3.65,0), .4, F(a), 10); camera([(F(a), (-4.6,-17.5,1.7), (-.6,0,3.0)), (F(b), (-7.6,-25.5,3.4), (-.6,0,4.4))], 27)
# ------------------------------------------------------------------ driver
def make(name):
    global T0
    a, b = CUTS[name]; T0 = a; J.T0 = a; reset(); bpy.app.handlers.frame_change_pre.clear(); setup()
    c = C.scene.cycles; c.use_light_tree = False; c.transparent_max_bounces = 8; c.max_bounces = 3; c.glossy_bounces = 1; c.use_adaptive_sampling = False   # 12% faster, same noise
    globals()[name](a, b); return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True)
    if os.environ.get('THREADS'): s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ['THREADS'])
    if mode == 'still':
        w, h, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 12); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n
        for i, t in enumerate(float(x) for x in sys.argv[4].split(',')): t1 = time.time(); s.frame_set(int(round(F(t)))); s.render.filepath = out.replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True); print(f'  {t} {time.time()-t1:.1f}s', flush=True)
    else:
        w, h, n = [int(x) for x in sys.argv[4:7]] if len(sys.argv) > 6 else (720, 1280, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True; im = s.render.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'ZIP'; W = sys.argv[7:]
        s.frame_step = int(W[2]) if len(W) > 2 else 2; s.frame_start = int(W[0]) if W else 1; s.frame_end = int(W[1]) if W else int(math.ceil((b-a)*30))+1
        s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)

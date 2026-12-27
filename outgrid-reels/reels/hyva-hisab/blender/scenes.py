"""30 shots of the hyva-hisab reel. usage: python3 scenes.py <shot> still <out.png> <sec,sec..> [w h spp] | python3 scenes.py <shot> render <outdir> [w h spp] [f0 f1 [step]]
Times are absolute voiceover seconds. Every 2nd frame is rendered; grade.py rebuilds the in-betweens (render_all.sh adds real ones where motion is fast)."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
CUTS = {k: tuple(v) for k, v in json.load(open(HERE+'/shots.json'))['cuts'].items()}; FAST = set()
T0 = 0; AK, DRIVER = 'v07', 'sachin'      # Akshay the owner, his driver
def F(t): return (t-T0)*30+1
def pop(o, t, d=.2, s=1.0): popin(o, F(t), d*30, s)
def drop(o, t, h=.5, d=.20):
    x, y, z = o.location; f = F(t); s0 = tuple(o.scale)
    for q in range(6): u = q/5; o.location = (x, y, z+h*(1-u*u)); o.keyframe_insert('location', frame=f-d*30*(1-u))
    linear(o)
    for ff, v in ((f-d*30-1, 0), (f-d*30, 1)): o.scale = tuple(a*v for a in s0); o.keyframe_insert('scale', frame=ff)
def slide(o, t0, t1, d, z=.04):
    L = tuple(o.location)
    for q in range(8): u = q/7; k = (1-u)**2.4; o.location = (L[0]+d[0]*k, L[1]+d[1]*k, L[2]+z*k); o.keyframe_insert('location', frame=F(t0)+(F(t1)-F(t0))*u)
    linear(o)
def man(who, clip, x, y, rot, t, off=0, pitch=None, yaw=0, z=0):
    e, k, o = man_(who, clip, (x,y,z), rot, F(t), off)
    if pitch is not None: look(k, rot, pitch, yaw)
    return e, k, o
def put(r, x, y, rot=0): r['root'].location = (x,y,0); r['root'].rotation_euler[2] = rot; return r
def cam(a, b, p0, q0, p1, q1, lens=32, fs=5.6, foc=8): return camera([(F(a), p0, q0), (F(b), p1, q1)], lens, fs, foc)
def ride(r, a, b, p0, q0, p1, q1, lens=32, fs=5.6, foc=6):
    """camera that travels with the truck: offsets in world axes from the truck root"""
    K = []; n = int(F(b)-F(a))//2
    for i in range(n+1):
        f = F(a)+2*i; C.scene.frame_set(int(round(f))); L = r['root'].matrix_world.translation.copy(); u = i/n; K.append((f, tuple(L+Vector(p0).lerp(Vector(p1), u)), tuple(L+Vector(q0).lerp(Vector(q1), u))))
    c = camera(K, lens, fs, foc); linear(c); return c
DAY = dict(dust=1.8, clouds=.55, sun_strength=4.6); fill = lambda p, e, t, c='#ffe9cf', s=2.4: light('AREA', p, e, c, s, t)
def trail(cm, r, a, b, col='#c9a889', op=.30, every=4, life=34, s=(.3, 1.7), side=(1.0,-1.0), back=-1.3, n0=0):
    """dust behind the rear wheels while the truck rolls"""
    L = []; h = r['root'].rotation_euler[2]
    for f in np.arange(F(a)-26, F(b)-2, every): C.scene.frame_set(int(f)); w = r['root'].matrix_world; L += [(float(f), tuple(w @ Vector((back,s_*.95,.18)))) for s_ in side]
    puff_at(cm, L, s, op, col, life, .8, (0,0), n0)
# ------------------------------------------------------------------ hook
def s01(a, b):   # the truck comes at us
    land(track=(-1.0,1.0), clear=12, c=(5,-1), seed=2); r = build(dust=.45, load='gravel'); driver(r, who=DRIVER); drive(r, F(a)-34, -15.5, F(b)+4, 3.6); sky(20, 128, .11, **DAY); c = cam(a, b, (12.4,-4.8,1.0), (-3.2,.2,1.9), (11.2,-3.9,1.25), (4.6,-.1,1.60), 32, 5.6, 9); trail(c, r, a, b)
def s02(a, b):   # but what stays with the owner
    land(clear=9, c=(0,3), seed=4); put(build(dust=.4), 1.3, 5.8, -PI/2-.62); sky(24, 222, .11, **DAY); man(AK, 'm_gestic_thoughtful_01', -.18, 0, .14, a, 24, .05, .06); fill((-1.6,-2.8,2.3), 60, (0,0,1.4))
    cam(a, b, (.55,-3.35,1.52), (.02,0,1.46), (.18,-2.75,1.56), (-.06,0,1.50), 34, 2.8, 3.1)
def s03(a, b):   # down payment and loan
    desk(); r = np.random.default_rng(3)
    for i in range(20): o = env.bundle((-.36+(i % 2-.5)*.158+r.normal(0,.002), .10+((i//2) % 2-.5)*.073+r.normal(0,.002), (i//4)*.0228), r.normal(0,.03)); drop(o, 7.36+i*.050, .34, .16)
    for i in range(80): o = env.bundle((.20+(i % 4-1.5)*.158+r.normal(0,.002), .10+((i//4) % 2-.5)*.073+r.normal(0,.002), (i//8)*.0228), r.normal(0,.03)); drop(o, 9.30+i*.0135, .34, .16)
    pop(plate('डाउन पेमेंट', (-.36,-.10,0), '#1d7a4a', .044), 8.42); pop(plate('बँकेचं कर्ज', (.20,-.10,0), '#a8281f', .050), 10.30); cam(a, b, (-.40,-1.60,.68), (-.06,.03,.08), (.04,-1.80,.62), (.01,.03,.11), 33, 5.6, 1.75)
def s04(a, b):   # new truck, pooja garlands
    land(clear=11, c=(0,2), seed=6, rocks=40); r = put(build(dust=.02, wear=.0), 2.15, 4.9, -PI/2-.52); dress(r); sky(26, 206, .11, **DAY); man(AK, 'm_claphands_01', -1.30, -.55, .30, a, 6, -.02, -.1); fill((-3.2,-4.4,3.2), 170, (0,1,1.4)); cam(a, b, (1.5,-7.6,1.15), (.10,1.2,1.70), (.1,-6.4,1.40), (-.05,1.2,1.62), 32, 5.6, 6.8)
# ------------------------------------------------------------------ income
def s05(a, b):   # loading under the crusher bin
    land(clear=16, seed=8, c=(0,2), poles=False); quarry(); r = put(build(dust=.6), 0, 0, 0); bin_((.35,0,0)); conveyor((1.6,13.5,.6), (.35,1.6,7.7)); pilep((-9,9,0), 4.2, 2.6, 3); pilep((8.5,11,0), 4.6, 3.0, 4); L = heap(r, 'gravel'); key(L, 'scale', [(F(a)-6, (.78,.86,.42)), (F(b), (1,1,1))]); linear(L); q = np.random.default_rng(1); st = stones(); g = PB('gravel')
    for i in range(330):
        o = link(D().objects.new('fs', st[i % len(st)])); t = a-.7+(b-a+.7)*q.uniform(0, 1); x, y = q.normal(.35, .16), q.normal(0, .16); zt = 2.45+.35*(t-a)/(b-a); f = F(t); T = math.sqrt(2*(4.0-zt)/9.8); s0 = float(q.uniform(.03, .085)); vx, vy = q.normal(0, .35, 2)
        for k in range(7): u = T*k/6; o.location = (x+vx*u, y+vy*u, 4.0-4.9*u*u-.4*u); o.rotation_euler = (u*9+i, u*7, i); o.keyframe_insert('location', frame=f+u*30); o.keyframe_insert('rotation_euler', frame=f+u*30)
        o.location = (x+vx*T*2.0, y+vy*T*2.0, zt-.12); o.keyframe_insert('location', frame=f+T*30+6); linear(o)
        for ff, v in ((f-1, .001), (f, s0)): o.scale = (v,)*3; o.keyframe_insert('scale', frame=ff)
    sky(30, 206, .11, **DAY); c = cam(a, b, (1.5,-10.2,1.9), (.55,0,2.75), (.9,-9.2,2.6), (.45,0,2.75), 31, 5.6, 9.8); puff_at(c, [(F(a)-24+i*3.2, (.35+q.normal(0,.7),q.normal(-.3,.5),2.8)) for i in range(26)], (.35,1.5), .26, '#cfc6b8', 34, .7)
def s06(a, b):   # 40 km on the milestone
    land(road=True, seed=3); highway(); kmstone('४०\nकि.मी.', (.62,-4.75,-.12), .14, 1.18, size=.21); r = build(dust=.5, load='gravel'); driver(r, who=DRIVER); drive(r, F(a)-10, -19, F(b)+4, 22, PI, 1.75); sky(24, 214, .11, **DAY); fill((-1.2,-8.2,2.0), 45, (.6,-4.8,.5)); cam(a, b, (2.05,-9.2,1.05), (.10,-1.5,1.42), (1.35,-8.7,1.10), (.15,-1.5,1.40), 31, 5.6, 4.9)
def tipping(a, t0, t1, deg, x, y, rot):
    r = put(build(dust=.5), x, y, rot); N_ = 26; ease = lambda u: u*u*(3-2*u); th = lambda f: deg*ease(min(1, max(0, (f-F(t0))/(F(t1)-F(t0)))))
    for i in range(N_+1): f = F(t0)+(F(t1)-F(t0))*i/N_; tilt(r, th(f), f)
    tilt(r, 0, F(t0)-2); [linear(o) for o in [r['bed'], r['gate']]+r['st']]; return r, th
def s07(a, b):   # tipping at the building site
    land(clear=17, seed=9, c=(0,3), poles=False); frame((-5.5,12.5,0), .10); r, th = tipping(a, 19.05, 21.5, 47, 1.35, 1.6, .62); q = np.random.default_rng(2); st = stones(); O = []
    for i in range(1500): o = link(D().objects.new('ts', st[i % len(st)])); o.scale = (float(q.uniform(.03, .085)),)*3; O.append(o)
    pour(r, O, F(19.75), F(22.3), th, seed=3, pile=(1.8,1.15)); p = pilep((0,0,0), 1.75, 1.05, 5, loose=0); p.parent = r['root']; p.location = (HINGE[0]-1.15,0,0); key(p, 'scale', [(F(20.35), (.05,.05,.02)), (F(20.6), (.45,.5,.3)), (F(22.4), (1,1,1))])
    sky(28, 218, .11, **DAY); fill((-5,-6,3.5), 160, (0,0,1.5)); c = cam(a, b, (-2.4,-9.6,1.6), (.0,1.2,2.2), (-3.3,-8.7,1.8), (-.10,1.2,2.3), 31, 5.6, 9.8); W = r['root']; C.view_layer.update(); m = W.matrix_world.copy(); puff_at(c, [(F(20.25)+i*2.6, tuple(m @ Vector((HINGE[0]-1.1+q.normal(0,.5),q.normal(0,.7),.5)))) for i in range(26)], (.4,1.9), .30, '#cdbfae', 38, 1.0)
def s08(a, b):   # 25 working days
    desk(sun=(20,226)); t = [22.70+i*.062 for i in range(25)]; month([DEV(i+1) for i in range(30)], 6, 'महिना', marks=[(i, t[i]) for i in range(25)], dim=25); cam(a, b, (-.30,-1.52,.66), (0,.18,.335), (.06,-1.36,.58), (0,.18,.335), 33, 5.6, 1.6)
def s09(a, b):   # turnover, six bundles
    desk(); r = np.random.default_rng(5)
    for i in range(6): o = env.bundle((-.0+(i % 2-.5)*.17+r.normal(0,.004), .06+r.normal(0,.003), (i//2)*.0228*1.05), r.normal(0,.05), None, 1.06); drop(o, 25.20+i*.22, .42, .18)
    pop(plate('टर्नओव्हर', (0,-.13,0), '#1f4d8c', .058), 25.0); e = empty('hm', (.46,.20,0), None, (0,0,-.5)); box('gb', (.03,.03,.03), (0,0,.015), BRS(), e, .004); truck = None; cam(a, b, (.30,-1.22,.66), (.01,.02,.03), (-.05,-.92,.50), (0,.0,.03), 34, 5.6, 1.1)
def s10(a, b):   # the village cheers
    land(clear=10, c=(0,2), seed=6, rocks=30); r = put(build(dust=.15), 1.9, 5.9, -PI/2-.48); dress(r); sky(24, 214, .11, **DAY); env.house((-9.5,11.5,0), .2, '#d98f5a'); man(AK, 'm_gestic_laugh_low', .02, 0, .02, a, 12, -.04, 0); man('v10', 'm_cheer_01', -.98, .10, .55, a, 20); man('v20', 'm_claphands_01', 1.00, .05, -.6, a, 8); man('v14', 'm_claphands_01', -1.55, .85, .5, a, 28); man('v08', 'm_cheer_03', .80, 1.25, -.3, a, 14)
    fill((-2.2,-4.4,2.8), 110, (0,0,1.4)); cam(a, b, (.85,-5.6,1.42), (.03,.4,1.50), (.15,-4.7,1.45), (.02,.4,1.50), 31, 4.5, 5.0)
# ------------------------------------------------------------------ costs
def s11(a, b):   # as soon as the wheels turn, money leaks
    land(road=True, seed=12, trees=26); highway(-60, 120); r = build(dust=.45, load='gravel'); drive(r, F(a)-6, 2, F(b)+6, 19.5, 0, 1.75); sky(22, 206, .11, **DAY); q = np.random.default_rng(4); v = 17.5/(F(b)+12-F(a)); X = lambda f: 2+(f-F(a)+6)*v
    for i in range(76):
        o = env.note_sheet(None, q.uniform(.15,.5)); f0 = F(30.40)+i*.92; L = 30; x0 = X(f0)+q.uniform(-.9,.9); y0 = q.uniform(.30,.55); s0 = 1.65; d = q.uniform(.8,1.9)
        for k in range(9): u = k/8; o.location = (x0+v*L*u*(1-u)*.9-.7*u, y0-d*u, .35+1.7*math.sin(min(1,u*1.15)*PI*.62)*q.uniform(.9,1.1)); o.rotation_euler = (i+u*5, i*2+u*6, i*3+u*4); o.keyframe_insert('location', frame=f0+L*u); o.keyframe_insert('rotation_euler', frame=f0+L*u)
        linear(o)
        for ff, z in ((f0-1, .001), (f0+1, s0)): o.scale = (z,)*3; o.keyframe_insert('scale', frame=ff)
    c = ride(r, a, b, (1.9,-5.4,.82), (.15,-1.0,.92), (.7,-4.7,.75), (.0,-1.0,.90), 32, 4.0, 3.9); trail(c, r, a, b, '#c4b7a4', .16, 5, 26, (.2,1.0), (-1.0,), -1.2)
def s12(a, b):   # mileage
    land(road=True, seed=14, trees=30); highway(-60, 120); r = build(dust=.4, load='gravel'); driver(r, who=DRIVER); drive(r, F(a)-6, 0, F(b)+6, 24, 0, 1.75); sky(20, 200, .11, **DAY); ride(r, a, b, (9.6,-8.8,1.7), (2.0,0,1.75), (8.4,-9.2,1.4), (1.7,0,1.70), 31, 8, 11)
def s13(a, b):   # diesel
    land(clear=16, c=(0,4), seed=15, poles=False, rocks=10); box('apr', (16,9,.10), (0,3,-.02), PB('concrete'), None, .02); r = put(build(dust=.4), 2.05, 3.35, PI); e, tx = env.pump((-.62,.35,.18), .16, price='95.00'); box('isl', (3.0,1.1,.20), (-.62,.40,.10), PB('concrete', '#d8b23a', seed=106), None, .03)
    for x in (-5,5.5): box('cl', (.35,.35,5.2), (x,6.6,2.6), PB('paint', '#e9e6dc', wear=.1, seed=24), None, .02)
    box('can', (15,8.5,.55), (0,3.2,5.4), PB('paint', '#d9572b', wear=.05, seed=25), None, .04); box('can2', (15.05,8.55,.14), (0,3.2,5.18), PB('paint', '#f3efe6', wear=.05, seed=26), None, .02); [light('AREA', (x,2.0,5.0), 90, '#fff0dc', 1.6, (x,2.0,0)) for x in (-2.5,2.5)]
    tube('hose', [(-.17,.27,1.25),(.10,.05,.95),(.42,.35,.55),(.72,1.05,.72),(.93,1.72,1.28),(.86,2.02,1.34),(.80,2.24,1.24)] if False else [(-.17,.30,1.30),(.14,.02,1.0),(.30,.30,.55),(.20,1.1,.60),(.02,1.85,1.30),(-.02,2.20,1.36),(-.02,2.40,1.22)], .021, simple('#101113', .5, name='hose'), None, 3)
    def upd(s, *_):
        t = (s.frame_current+s.frame_subframe-1)/30+T0; u = min(1, max(0, (t-35.15)/(37.55-35.15))); u = 1-(1-u)**1.8; L_ = int(round(1000*u)); tx[0].data.body = str(L_*95); tx[1].data.body = str(L_)
    bpy.app.handlers.frame_change_pre.append(upd); sky(30, 214, .11, **DAY); fill((-2.6,-3.8,2.6), 70, (-.6,.3,1.4)); cam(a, b, (.55,-3.5,1.55), (-.36,.6,1.50), (-.20,-2.1,1.68), (-.58,.4,1.62), 32, 4.5, 2.7)
def lying(parent, loc, rot, dust=.7):
    M = mats(dust, .7, '#f1f2f0', '#1f5f97', 0); w = wheel('SP', False, M); w.location = loc; w.rotation_euler = rot; w.parent = parent; return w
def s14(a, b):   # tyres, service, repairs
    land(clear=16, c=(0,4), seed=16, poles=False, rocks=10); box('slab', (13,8,.10), (0,3.2,-.03), PB('concrete'), None, .02); put(build(dust=.6, wear=.6), -.2, 2.55, .0); lying(None, (-.72,.62,.545), (.16,0,.22)); lying(None, (-.98,.22,.158), (PI/2,0,.3)); sky(28, 212, .11, **DAY)
    e = empty('tb', (.46,-.10,.02), None, (0,0,-.25)); rd = PB('paint', '#b5281e', wear=.6, seed=27, coat=.2); box('t1', (.62,.28,.20), (0,0,.10), rd, e, .012)
    for y, z, tl in ((-.20,.30,.45),(.20,.30,-.45)): box('t2', (.60,.22,.07), (0,y,z), rd, e, .008, rot=(tl*.35,0,0)); box('t3', (.56,.18,.01), (0,y,z+.036), PB('steel', '#6d6f73', rust=.2, seed=28, metal=.8), e, .002, rot=(tl*.35,0,0))
    tube('th', [(-.24,0,.20),(-.24,0,.40),(.24,0,.40),(.24,0,.20)], .010, STEEL(), e, 3); q = np.random.default_rng(3)
    for i in range(5):
        L = .20+.04*i; g = empty('sp', (.02+i*.085,-.50,.03), None, (0,0,1.35+q.normal(0,.10))); box('sb', (L,.022,.008), (0,0,.004), STEEL(), g, .003); [revolve('se', [(.014*k,0),(.026*k,0),(.026*k,.011),(.014*k,.011),(.014*k,0)], STEEL(), g, 20, (s*L/2,0,0), axis='Z') for s, k in ((1,1.0),(-1,1.15))]
    d = empty('drum', (1.0,.80,.02)); cyl('dr', (0,0,0), (0,0,.88), .29, PB('paint', '#1f5f97', wear=.8, seed=29, dust=.3), d, 48, .012); [cyl('drr', (0,0,z), (0,0,z+.03), .302, PB('paint', '#1f5f97', wear=.8, seed=29, dust=.3), d, 48, .01) for z in (.02,.29,.57,.84)]; label('इंजिन ऑइल', .13, (0,-.305,.44), (PI/2,0,0), '#ffffff', d, bg='#a8281f'); f = empty('cn', (.86,.28,.02), None, (0,0,.3)); env.fuel_can((0,0,0), 0, f)
    for s_, t_, p_, c_, z_ in (('टायर', 38.62, (-.72,-.66,.02), '#1f4d8c', .10), ('सर्व्हिसिंग', 39.74, (.92,-.22,.02), '#1d7a4a', .085), ('मेंटेनन्स', 40.70, (.28,-.95,.02), '#a8281f', .10)): pop(plate(s_, p_, c_, z_), t_)
    fill((-2.2,-3.2,2.6), 80, (0,.2,.4)); cam(a, b, (-1.05,-4.5,1.6), (-.0,.2,.60), (.55,-4.2,1.4), (.05,.2,.56), 31, 5.6, 4.6)
RW = '#1c2a55'; RD = '#b3261e'; GR = '#17703a'
def s15(a, b):   # what is left
    desk(); ledger([('टर्नओव्हर','₹३,००,०००',RW,None,None),('डिझेल','− ₹९५,०००',RD,None,None),('टायर, मेंटेनन्स','− ₹४०,०००',RD,None,None),('उरले','₹१,६५,०००',GR,42.98,43.82)], 'महिन्याचा हिशोब', rot=.03, rule=(-.040,42.86)); cam(a, b, (-.10,-.95,1.10), (.05,.05,0), (.05,-.74,.88), (.05,.045,0), 34, 5.6, 1.15)
def s16(a, b):   # the driver
    land(clear=10, c=(0,2), seed=17); put(build(dust=.4), -2.6, 2.35, .16); sky(26, 216, .11, **DAY); man(DRIVER, 'm_gestic_listen_accept_01', .30, -.35, -.10, a, 10, -.02, .05); man(AK, 'm_gestic_talk_neutral_02', -.62, -.75, .85, a, 16, .0, .2); fill((-1.8,-3.8,2.4), 80, (0,-.3,1.4)); cam(a, b, (1.05,-4.55,1.46), (-.04,-.2,1.46), (.45,-3.85,1.50), (-.08,-.2,1.48), 32, 3.5, 3.9)
def s17(a, b):   # insurance, tax and the rest
    desk()
    for i, (ti, bd, x, rz, t) in enumerate((('इन्शुरन्स', [('वाहन','१० टायरी हायवा'),('मालक','अक्षय'),('प्रकार','व्यावसायिक')], -.22, .10, 49.10), ('टॅक्स', [('वाहन','१० टायरी हायवा'),('मालक','अक्षय'),('प्रकार','रोड टॅक्स')], .02, -.03, 49.98), ('इतर खर्च', [('परमिट','फिटनेस'),('पार्किंग','टोल'),('कागदपत्रे','इतर')], .25, -.14, 50.70))): s = card(J.paper(ti, bd), .36, .48, (x,.06-.02*i,.004+i*.003), (0,0,rz), rough=.8); slide(s, t-.32, t, (.55,-.7,0), .10)
    r = np.random.default_rng(4); o = env.bundle((.0,-.24,.012), .15, None, 1.1, ); o.scale = (1.1,1.1,.55); drop(o, 51.70, .35, .18); cam(a, b, (-.14,-.98,1.10), (.01,.0,0), (.06,-.88,.98), (.02,-.01,0), 33, 5.6, 1.32)
def chained(r, brk=None):
    """chains across the front with a big padlock; links lie in the cab's space"""
    K = r['cab']; f = lambda y, z, d=.06: 5.0-float(bowf(np.array(y)))+d-max(0, z-1.72)*.23*(z > 1.72); ys = np.linspace(-1.20, 1.20, 9); A = chain([(f(y, 2.55-(y+1.2)/2.4*1.45, .10 if abs(y) < 1.1 else .06), y, 2.55-(y+1.2)/2.4*1.45) for y in ys], K, 1.9); B_ = chain([(f(y, 1.10+(y+1.2)/2.4*1.45, .13 if abs(y) < 1.1 else .08), y, 1.10+(y+1.2)/2.4*1.45) for y in ys], K, 1.9); H = chain([(f(y, .62, .19), y, .62) for y in ys], K, 1.9) if False else []; L = padlock(K, (5.24,0,1.76), 1.75); return A, B_, H, L
def s18(a, b):   # the instalment locks him up
    land(clear=10, c=(0,2), seed=18); r = put(build(dust=.4), .85, 5.1, -PI/2-.20); A, B_, H, L = chained(r); sky(17, 214, .10, dust=2.4, clouds=.9, sun_strength=3.4, ccol='#c9c2bd')
    for i, o in enumerate(A+B_):   # chains snap on
        t = 52.95+(i % len(A))*.012+(.18 if i >= len(A) else 0); x, y, z = o.location; key(o, 'location', [(F(t)-7, (x+1.5,y*1.5,z+.9)), (F(t), (x,y,z))]); [(setattr(o, 'scale', (v,)*3), o.keyframe_insert('scale', frame=ff)) for ff, v in ((F(t)-8, .001), (F(t)-7, 1))]
    x, y, z = L.location; key(L, 'location', [(F(53.5)-8, (x+1.8,y,z+1.2)), (F(53.5), (x,y,z))]); [(setattr(L, 'scale', (v,)*3), L.keyframe_insert('scale', frame=ff)) for ff, v in ((F(53.5)-9, .001), (F(53.5)-8, 1.75))]
    man(AK, 'm_gestic_listen_sad_01', -1.28, -1.35, .35, a, 20, .10, -.2); fill((-2.6,-5.6,3.0), 150, (0,0,1.5), '#ffe9d9'); cam(a, b, (1.4,-7.5,1.35), (.0,0,1.58), (.35,-6.5,1.50), (-.12,0,1.60), 31, 5.6, 6.0)
def s19(a, b):   # ten stacks of 30,000: nine go
    desk(); r = np.random.default_rng(8); S_ = []
    for i in range(10): x, y = ((i % 5)-2)*.178, (.17 if i < 5 else .06); o = env.bundle((x+r.normal(0,.003),y+r.normal(0,.003),0), r.normal(0,.04), None, 1.08); o.scale = (1.08,1.08,.62*1.08); S_.append(o)
    keep = 7; o = S_[keep]; go = [i for i in (0,1,2,3,4,5,6,8,9)]
    for j, i in enumerate(go):
        p = S_[i]; t = 56.42+j*.19; x, y, z = p.location; s0 = tuple(p.scale); L = 15; rz = p.rotation_euler[2]
        for k in range(8): u = k/7; p.location = (x+(x*.8+(.9 if x >= 0 else -.9))*u*u, y-.30*u, z+.75*u-.1*u*u); p.rotation_euler = (u*2.2, u*(1.5 if x >= 0 else -1.5), rz+u*1.2); p.keyframe_insert('location', frame=F(t)+L*u); p.keyframe_insert('rotation_euler', frame=F(t)+L*u)
        linear(p)
        for ff, v in ((F(t)+L-1, 1), (F(t)+L, 0)): p.scale = tuple(c*v for c in s0); p.keyframe_insert('scale', frame=ff)
    x, y, z = o.location; key(o, 'location', [(F(58.25), (x,y,z)), (F(58.75), (0,-.05,0))]); pop(plate('हातात उरले', (0,-.215,0), '#1d7a4a', .042), 59.05); camera([(F(a), (-.22,-1.26,.86), (0,.08,.0)), (F(58.2), (-.05,-1.22,.80), (0,.05,.0)), (F(b), (.03,-.74,.56), (0,-.08,.0))], 33, 5.6, 1.15)
# ------------------------------------------------------------------ the monsoon
RAINY = dict(dust=5, clouds=1.0, sun_strength=.8, sun_size=40, ccol='#8d979f', cscale=.7, sat=.35, tint='#c4d0da')
def s20(a, b):   # standing in the mud
    land(clear=12, c=(0,3), seed=19, track=(-1.0,1.0), wet=1.0, haze='#9aa3a8', base='#3f5136', rough=1.2); r = put(build(dust=.75), -1.2, .0, 0); sky(28, 200, .115, **RAINY); fill((4,-7,3.4), 170, (1.5,0,1.4), '#dbe5f0'); cam(a, b, (8.2,-7.4,1.05), (1.7,0,1.55), (7.2,-6.9,1.25), (1.6,0,1.58), 31, 5.6, 8.5)
def s21(a, b):   # money goes out of his own pocket
    land(clear=12, c=(0,3), seed=20, wet=1.0, haze='#9aa3a8', base='#3f5136'); put(build(dust=.7), .9, 5.4, -PI/2-.55); sky(28, 200, .115, **RAINY); e, k, _ = man(AK, 'm_gestic_listen_sad_01', -.05, 0, .06, a, 24, .12, .0); fill((-1.8,-2.8,2.5), 64, (0,0,1.3), '#dbe5f0', 1.8); q = np.random.default_rng(6)
    for i in range(15):
        o = env.note_sheet(None, .4); o.scale = (1.35,)*3; t = 65.05+i*.17; dx = q.uniform(.5,1.5)*(1 if i % 2 else -1); fly(o, [((.12 if i % 2 else -.14),-.16,1.02), (dx*.6,-.6,1.35+q.uniform(0,.4)), (dx*1.5,-1.0,.25+q.uniform(0,.9))], F(t), F(t)+38, (2+i*.3,3,1.4))
    cam(a, b, (.55,-3.7,1.50), (.0,0,1.38), (.10,-3.05,1.54), (-.02,0,1.42), 33, 3.2, 3.1)
# ------------------------------------------------------------------ break-even and after the loan
def s22(a, b):   # at least 21 days
    desk(sun=(20,226)); month([DEV(i+1) for i in range(30)], 6, 'किमान किती दिवस?', marks=[(i, 69.15+i*.062) for i in range(20)]+[(20, 71.02, '#e08a12')], dim=21); camera([(F(a), (.26,-1.62,.70), (0,.18,.335)), (F(70.6), (.08,-1.46,.62), (0,.18,.335)), (F(b), (-.06,-1.12,.50), (-.04,.18,.30))], 33, 5.6, 1.5)
def s23(a, b):   # the loan is paid, chains fall
    land(clear=10, c=(0,2), seed=18); r = put(build(dust=.12), .85, 5.1, -PI/2-.20); A, B_, H, L = chained(r); sky(9, 150, .11, dust=2.0, clouds=.55, sun_strength=3.8, ccol='#ffcfa6'); q = np.random.default_rng(7); tb = 74.42; C.view_layer.update()
    for i, o in enumerate(A+B_+[L]):
        p = Vector(o.location); e0 = tuple(o.rotation_euler); f0 = F(tb)+(0 if o is L else abs(p.y)*5); v = Vector((q.uniform(.6,1.7), p.y*.7+q.normal(0,.3), q.uniform(.2,1.5))); w = q.uniform(-7, 7, 3)*(.35 if o is L else 1); zf = .10 if o is L else .03; T = (v.z+math.sqrt(v.z**2+2*9.8*(p.z-zf)))/9.8
        o.keyframe_insert('location', frame=f0); o.keyframe_insert('rotation_euler', frame=f0)
        for k in range(1, 9): t = T*k/8; o.location = p+v*t-Vector((0,0,4.9*t*t)); o.rotation_euler = [c+x*t for c, x in zip(e0, w)]; o.keyframe_insert('location', frame=f0+t*30); o.keyframe_insert('rotation_euler', frame=f0+t*30)
        linear(o)
    man(AK, 'm_cheer_01', -1.22, -1.75, .22, 74.0, 0, -.04, -.1); fill((-2.6,-5.6,3.0), 210, (0,0,1.5), '#ffd9b0'); cam(a, b, (.4,-6.6,1.40), (-.10,0,1.60), (.9,-7.5,1.25), (-.05,0,1.58), 31, 5.6, 6.1)
def s24(a, b):   # steady work, truck in good shape
    land(track=(-1.0,1.0), clear=13, c=(5,-2), seed=21, poles=False); quarry(y=26); pilep((-10,12,0), 4.5, 2.8, 6); pilep((3,14,0), 5, 3.2, 7); r = build(dust=.25, load='gravel'); driver(r, who=DRIVER); drive(r, F(a)-20, -13.5, F(b)+4, 5.4); sky(26, 150, .11, **DAY); c = cam(a, b, (9.8,-8.6,1.4), (-4.5,0,1.8), (9.6,-7.6,1.9), (4.6,0,1.55), 31, 5.6, 10); trail(c, r, a, b, op=.24, n0=500)
def s25(a, b):   # it tips out cash
    land(clear=17, seed=9, c=(0,3), poles=False); r, th = tipping(a, 79.75, 82.2, 48, 1.35, 1.6, .62); q = np.random.default_rng(5); sky(22, 218, .11, dust=1.8, clouds=.45, sun_strength=4.8, ccol='#ffe0b8'); O = [env.bundle((0,0,0), 0, None, float(q.uniform(2.1, 2.4))) for _ in range(1050)]; pour(r, O, F(80.75), F(84.0), th, seed=6, pile=(2.0,1.15), bedz=(.16,.95)); fill((-5,-6,3.5), 190, (0,0,1.5)); man(AK, 'm_cheer_01', .42, -3.7, -.25, 81.6, 0, -.03, .3)
    cam(a, b, (-1.5,-10.2,1.5), (.05,1.0,2.15), (-2.3,-9.3,1.65), (-.20,.8,1.95), 31, 5.6, 9.8)
def s26(a, b):   # it is not about a big truck
    land(clear=10, c=(0,2), seed=22); put(build(dust=.2), .95, 4.7, -PI/2-.42); sky(18, 212, .11, **DAY); fill((-3,-5,2.4), 150, (0,1,1.5)); cam(a, b, (.95,-5.6,.42), (.05,1.5,1.85), (.35,-4.9,.45), (0,1.5,1.92), 29, 5.6, 5.4)
def s27(a, b):   # work through the year
    desk(sun=(20,226)); month(['जाने','फेब्रु','मार्च','एप्रिल','मे','जून','जुलै','ऑगस्ट','सप्टें','ऑक्टो','नोव्हें','डिसें'], 3, 'वर्षभर काम', marks=[(i, 86.36+i*.115) for i in range(12)], size=.050); cam(a, b, (.28,-1.50,.66), (0,.18,.335), (-.05,-1.34,.57), (0,.18,.335), 33, 5.6, 1.6)
def s28(a, b):   # disclaimer
    desk(); ledger([('उत्पन्न','₹३,००,०००',RW,None,None),('एकूण खर्च','− ₹२,७०,०००',RD,None,None),('हातात','₹३०,०००',GR,None,None)], 'अक्षयचा महिना', rot=-.04, rule=(.042,None)); o = label('अंदाजे आकडे', .060, (.05,-.085,.050), (0,0,.12), '#a8281f', None, border='#a8281f', bg='#f7f3e7', rough=.85, pad=(.45,.14)); pop(o, 88.86); o = label('आयकरापूर्वीचा हिशोब', .046, (.05,-.200,.050), (0,0,.05), '#1f4d8c', None, border='#1f4d8c', bg='#f7f3e7', rough=.85, pad=(.45,.14)); pop(o, 90.24); cam(a, b, (.10,-.90,1.06), (.04,.02,0), (-.02,-.80,.94), (.04,.0,0), 34, 5.6, 1.15)
# ------------------------------------------------------------------ question
def s29(a, b):   # evening run
    land(road=True, seed=23, trees=30); highway(-60, 110); r = build(dust=.35, load='gravel', lights=.35); driver(r, who=DRIVER); drive(r, F(a)-6, -17, F(b)+6, 24, 0, 1.75); sky(5, 285, .12, dust=2.0, clouds=.6, sun_strength=3.0, ccol='#ffc08a'); [light('SPOT', (5.2,s*.88,.85), 900, '#fff0d0', .08, (16,s*1.1,-.2), r['body'], 46, .6) for s in (1,-1)]; fill((15,-8,4), 700, (6,1,1.5), '#ffcf9e', 3.0); cam(a, b, (15.5,-6.6,1.15), (0,1.4,1.75), (14.2,-7.4,1.35), (9.5,1.6,1.6), 31, 5.6, 11)
def s30(a, b):   # Akshay asks
    land(clear=10, c=(0,2), seed=24); put(build(dust=.15), 1.55, 5.4, -PI/2-.52); sky(12, 218, .12, dust=2.0, clouds=.5, sun_strength=3.6, ccol='#ffd4ab'); man(AK, 'm_gestic_talk_relaxed_01', -.10, 0, .10, a, 16, -.02, .02); fill((-1.6,-2.9,2.3), 60, (0,0,1.4)); cam(a, b, (.45,-3.75,1.48), (.0,0,1.36), (.12,-3.45,1.50), (-.02,0,1.34), 32, 3.2, 3.4)
# ------------------------------------------------------------------ driver
def make(name):
    global T0
    a, b = CUTS[name]; T0 = a; J.T0 = a; reset(); bpy.app.handlers.frame_change_pre.clear(); setup(); globals()[name](a, b); C.scene.frame_set(int(F(b))); uvbox(); return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True)
    if mode == 'still':
        w, h, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 12); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n
        for i, t in enumerate(float(x) for x in sys.argv[4].split(',')): t1 = time.time(); s.frame_set(int(round(F(t)))); s.render.filepath = out.replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True); print(f'  {t} {time.time()-t1:.1f}s', flush=True)
    else:
        w, h, n = [int(x) for x in sys.argv[4:7]] if len(sys.argv) > 6 else (720, 1280, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True; im = s.render.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'ZIP'; W = sys.argv[7:]
        s.frame_step = int(W[2]) if len(W) > 2 else (1 if name in FAST else 2); s.frame_start = int(W[0]) if W else 1; s.frame_end = int(W[1]) if W else int(math.ceil((b-a)*30))+1
        s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)

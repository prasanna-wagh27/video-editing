"""43 shots of the panipuri-hisab reel, full-size 3D. Cues are word times from shots.json. usage: python3 scenes.py <shot> still <out.png> <frac,..> [w h spp] | python3 scenes.py <shot> render <outdir> [w h spp] [f0 f1 step]"""
from driver import *
def cd(o, v): o.scale = (v,)*3; return o
def face_(p, e=55, col='#fff2e0', s=1.0): return key_((p[0]-.9, p[1]-1.9, 2.1), e, col, s, (p[0], p[1], 1.5))
def stacks(vals, y=.03, s=1.0, x0=0):
    """15 stacks, 1 stack = ₹10,000, coin = ₹1,000"""
    return fifteen(vals, 10, y, s)
def flyout(L, t0, dt, to=(-.5,.2,.25), d=.45, seed=1):
    r = np.random.default_rng(seed)
    for i, o in enumerate(L): throw(o, t0+i*dt, tuple(o.location), (to[0]+r.normal(0,.03),to[1]+r.normal(0,.03),to[2]), d, .10, 5, i); hide(o, [(t0-9, False), (t0+i*dt+d, True)])
def slam(s, size, loc, t, col='#ffd000', dark=NAVY, maxw=None, slab=True):
    """3D number on a solid slab, so it reads on any background. white text = red slab, yellow = navy (or `dark`)"""
    from PIL import ImageFont; f = ImageFont.truetype(kit.FD+'/'+A8, 700); b = f.getbbox(s); W, H = (b[2]-b[0])/700, (b[3]-b[1])/700; maxw = maxw or (.30 if loc[1] > -.3 and size < .2 else 2.15); size = min(size, maxw/(W+.45)); n = empty('slam', loc)
    big(s, size, (0,0,0), n, col, NAVY if col != WHITE else '#7a0014'); X, Z = size*(W+.45), size*(max(H, .75)+.38)
    if slab: box('sl', (X,size*.14,Z), (0,size*.36,0), gl(dark, .4, .4), n, size*.13, seg=4); box('sb', (X+size*.12,size*.10,Z+size*.12), (0,size*.40,0), gl(WHITE if col != WHITE else YEL, .4, .4), n, size*.15, seg=4)
    pop(n, t, .28); return n
def rainy(a, b): rainfx(a, b, 700, ((-2.6,2.6),(-.9,1.8)), 4.5, 1, 9.0, .22); [setattr(o, 'scale', (2.2,2.2,1)) for o in D().objects if o.name.startswith('rn')]
# ------------------------------------------------------------------ hook
def s01(a, b):
    chowk('dusk'); cart((c := empty('cart', (0,.2,0)))); vendor(loc=(.05,.98,0)); ring(5, seed=2); street_clock((-1.25,-2.0,0), .60, [(a-.5, 6.72), (w('सात'), 7.0), (b, 7.0)], z=2.55); face_((0,.9,0), 30)
    cam([(a, (-1.55,-5.2,2.15), (-1.0,0,2.35)), (b, (-.95,-6.0,1.75), (-.50,0,1.95))], 30, 5.6, (-1.25,-2.0,2.5))
def s01b(a, b):
    chowk('dusk'); cart(); vendor(yaw=-.2); ring(6, seed=1); cam([(a, (1.5,-6.0,1.5), (0,0,1.75)), (b, (.55,-4.0,1.62), (.02,0,1.62))], 30, 5.6)
def s02(a, b):
    chowk('dusk'); cart((c := empty('cart', (1.1,1.2,0)))); vendor(loc=(1.15,1.98,0)); L = [P('w01','f_gestic_talk_neutral_01',(-.78,-2.0,0),.28,off=20),P('cust1','m_gestic_talk_excited_01',(.02,-1.5,0),0,off=30),P('w22','f_gestic_talk_neutral_01',(.80,-2.0,0),-.28,off=70)]; key_((-1.6,-4.9,2.4), 150, '#ffe6cc', 1.5, (0,-1.8,1.4)); key_((1.8,-4.5,2.0), 60, '#ff9ad0', 1.2, (0,-1.8,1.4))
    for i, (x, z, c, t) in enumerate(((-.62,1.95,YEL,w('सगळ्यांचा')+.05),(.72,2.02,PINK,w('एकच')),(.02,2.42,WHITE,w('डायलॉग')))): bubble3('डिग्री…', 'dg%d' % i, (x,-2.0,z), t, .86, c, NAVY if c != PINK else WHITE, sz=230)
    cam([(a, (-.35,-5.6,1.65), (0,-1.5,1.62)), (b, (.30,-5.0,1.70), (0,-1.5,1.68))], 31, 5.6)
def s03(a, b):
    chowk('dusk'); cart((c := empty('cart', (.9,1.6,0)))); vendor(loc=(.95,2.38,0)); P('v17','m_gestic_shrug_01',(-.38,-2.0,0),.10,off=22); key_((-1.8,-4.6,2.3), 150, '#ffe6cc', 1.4, (-.3,-2,1.4)); key_((1.8,-4.2,2.0), 60, '#ff9ad0', 1.2, (0,-2,1.0))
    bn = bin_((.62,-2.15,0), None, 4.2, REDC, 'डिग्री'); bn[1].rotation_euler = (-1.85,0,0); g = grad((.62,-2.15,.78), None, 7.5); t = w('डिग्री'); keys(g, 'location', [(a-.1, (.55,-2.15,2.05)), (t, (.60,-2.15,1.75)), (t+.32, (.62,-2.15,.80)), (t+.40, (.62,-2.15,.58))]); keys(g, 'rotation_euler', [(a-.1, (.2,.2,0)), (t+.30, (.55,-.5,1.8))]); bubble3('उगाच डिग्री', 'ug', (-.17,-2.0,1.94), a+.08, 1.08, WHITE, NAVY, 'घेतली यार!', -1, 190)
    cam([(a, (.05,-5.3,1.55), (.06,-2,1.40)), (b, (.20,-4.7,1.50), (.08,-2,1.38))], 31, 5.6)
def s04(a, b):
    chowk('dusk', x0=5.6); cart(); vendor(clip='m_gestic_laugh_loud', pitch=.05); key_((-.6,-3.7,1.9), 90, '#fff0d8', 1.0, (.05,.8,1.55)); r = np.random.default_rng(4)
    for i in range(46):
        t = a-.35+i*.062; n = note(None, 2.6, (GRN,PINK,BLUE)[i % 3]); x1, z1 = r.uniform(-1.5,1.5), r.uniform(1.9,3.6); throw(n, t, (.1+r.uniform(-.1,.1),-.62,1.2), (x1,r.uniform(-1.6,-.75),z1), .9, .45, 6, i); hide(n, [(a-9, True), (t, False)]); L = tuple(n.location); keys(n, 'location', [(t+.92, L), (t+2.4, (L[0]+r.normal(0,.3),L[1]-.2,L[2]-2.2))])
    slam('₹५–६ हजार', .5, (0,-.9,3.05), w('पाच')-.05, '#ffd000', PINK); cam([(a, (-.8,-4.9,1.5), (0,0,1.95)), (b, (.35,-4.9,1.6), (0,0,2.02))], 30, 5.6)
# ------------------------------------------------------------------ the easy sum
def s05(a, b):
    counter('dusk', BLUE); e, scr, K = calc((0,-.05,.03), rot=(.75,0,-.10), s=1.55); hide(scrtext(scr, '३० × २००', 'q1'), [(a-9, False)]); r = np.random.default_rng(5)
    for i, t in enumerate(np.linspace(a+.1, w('सोपाच'), 8)): k = K[[10,12,7,9,12,12,14,14][i]]; L = tuple(k.location); keys(k, 'location', [(t-.05, L), (t, (L[0],L[1],L[2]-.004)), (t+.09, L)])
    plate6((.23,.20,0), None, .9, col=WHITE); matka((-.25,.26,0), None, .85); slam('सोपं!', .085, (0,.10,.30), w('सोपाच'), '#ffd000', PINK); cam([(a, (-.10,-.66,.36), (0,0,.13)), (b, (.05,-.62,.34), (0,0,.150))], 42, 5.6)
def s06(a, b):
    counter('dusk', BLUE); e, L = plate6((0,.02,0), None, 1.0, col=WHITE); matka((.24,.26,0), None, .9); t = signp('₹३०', 'p30', (0,-.02,.165), None, .15, REDC, WHITE, 250, rot=(PI/2-.05,0,0)); drop(t, w('तीस')+.06, .22, .18); [drop(p, a-.12+i*.05, .10, .14) for i, p in enumerate(L)]
    cam([(a, (.14,-.46,.33), (0,.02,.055)), (b, (.02,-.44,.21), (0,.02,.080))], 42, 5.6, (0,-.03,.03))
def s07(a, b):
    chowk('dusk', flags=False, trees=False); cart(lite=True); vendor(); K = frozen([(k, ('f_idle_neutral_01' if k[0] in 'wf' else 'm_idle_neutral_01'), 10+i*9) for i, k in enumerate(CR_+('v10','v20','h08'))]); r = np.random.default_rng(3); n = 0; ti = np.linspace(a-.2, w('लोक')-.1, 200)
    for j in range(60):
        R = 1.75+.62*j; m = int(PI*1.15*R/.62)
        for i in range(m):
            q = -PI*1.07+PI*1.14*(i+.5)/m; x, y = R*1.05*math.cos(q)+r.normal(0,.06), R*math.sin(q)+r.normal(0,.06)
            if n >= 200 or y > 1.7: continue
            o = stand(K[int(r.integers(len(K)))], (x,y,0), face((x,y),(0,0))+r.normal(0,.2), r.uniform(.94,1.04)); pop(o, ti[n], .18); n += 1
    slam('२०० लोक', .95, (0,-.4,4.4), w('दोनशे')-.03, '#ffd000', PINK, 4.4); key_((-5,-9,7), 2600, '#ffe0c0', 4, (0,-3,0)); key_((6,-8,6), 1100, '#ff9ad0', 4, (0,-3,0)); cam([(a, (0,-7.5,3.8), (0,0,1.7)), (b, (.5,-13.5,8.6), (0,-1.6,1.5))], 30, 8)
def s08(a, b):
    counter('dusk', PINK); g, ld = galla((0,.12,0), None, 1.25, BLUE); r = np.random.default_rng(1); L = cstack(6, (0,-.06,0), None, 1.7); [drop(o, a+.05+i*.10, .25, .14) for i, o in enumerate(L)]
    for i in range(16): n = note(None, 1.05, (GRN,ORG,VIO)[i % 3]); n.location = (r.uniform(-.06,.06),.12+r.uniform(-.03,.03),.030+.0040*i); n.rotation_euler = (0,0,r.normal(0,.35)); drop(n, a+.0+i*.05, .3, .18)
    slam('₹६,०००', .10, (0,.10,.275), w('सहा')-.05); cam([(a, (.18,-.66,.35), (0,.03,.12)), (b, (-.05,-.66,.28), (0,.03,.145))], 40, 5.6)
def s09(a, b):
    sky('day'); box('wl', (8,.2,6), (0,.12,1.5), wall_m(TURQ), None, 0); box('ws', (8,.04,1.0), (0,0,.35), wall_m(YEL), None, 0); mesh('fl', [(-8,-9,0),(8,-9,0),(8,.1,0),(-8,.1,0)], [(0,1,2,3)], gl('#5a2fd0',.5,.2), None, False); e, cell = calendar((0,-.02,1.62), 1.15); T = np.linspace(a+.05, w('दिवस')+.05, 25); [tick(e, cell(i+1), 1.35, t) for i, t in enumerate(T)]
    bunting((-1.6,-.05,2.75), (1.6,-.05,2.75), .22, 16); env.tree('bush1', (-1.0,-.35,0), 1.0); env.tree('bush1', (1.05,-.35,0), .9); slam('२५ दिवस', .27, (0,-.35,.72), w('पंचवीस'), '#ffd000', PINK); key_((-1.6,-2.6,2.6), 75, '#ffffff', 1.6, (0,0,1.6)); cam([(a, (-.5,-3.1,1.75), (0,0,1.62)), (b, (.10,-2.7,1.58), (0,0,1.56))], 31, 5.6)
def s10(a, b):
    counter('dusk', BLUE); L = stacks(15); r = np.random.default_rng(2)
    [drop(o, a-.12+(i//10)*.052+(i % 10)*.012, .22, .13) for i, o in enumerate(L)]; slam('₹१,५०,०००', .092, (0,.17,.160), w('दीड')-.03, '#ffd000', PINK); notes_rain(0, ((-.3,.3),(.1,.5),(.1,.5)), a, b) if 0 else None
    for i in range(26): n = note(None, .9, (GRN,PINK,ORG)[i % 3]); x, y = r.uniform(-.42,.42), r.uniform(.22,.55); z = r.uniform(.3,.9); keys(n, 'location', [(a-.1, (x,y,z)), (b+.2, (x+r.normal(0,.05),y,z-.75))], True); keys(n, 'rotation_euler', [(a-.1, tuple(r.uniform(-2,2,3))), (b+.2, tuple(r.uniform(-5,5,3)))], True)
    cam([(a, (-.20,-.56,.24), (0,.05,.075)), (b, (.05,-.46,.18), (0,.05,.088))], 40, 5.6, (0,.02,.05))
# ------------------------------------------------------------------ only five to ten?
def s11(a, b):
    chowk('dusk', x0=1.9); cart((c := empty('cart', (.55,1.0,0)))); vendor(loc=(.6,1.78,0)); ring(3, seed=4, pts=[(-.75,.15),(1.85,.1),(2.4,.7)], tgt=(.5,1)); street_clock((-.05,-2.2,0), .80, [(a, 5.0), (w('पाच'), 5.0), (w('दहाच')+.1, 10.0)], (5,10,'#ffd000'), 2.10); key_((-1.6,-5.0,2.8), 95, '#ffffff', 1.4, (0,-2.2,2.1))
    n = slam('५ ते १०', .30, (0,-2.45,.92), w('पाच'), '#ffd000', PINK); cam([(a, (.75,-6.3,1.75), (.1,-1.6,1.80)), (b, (-.05,-5.4,1.85), (-.02,-1.6,1.70))], 32, 5.6, (0,-2.2,2.0))
def s12(a, b):
    chowk('morn'); [box('mk', s, l, simple('#ffc400', .6, name='ylw'), None, 0) for s, l in (((2.1,.07,.012),(0,-.55,.006)),((2.1,.07,.012),(0,.65,.006)),((.07,1.2,.012),(-1.05,.05,.006)),((.07,1.2,.012),(1.05,.05,.006)))]
    street_clock((.0,-1.6,0), .80, [(a, 17.0), (a+.12, 17.0), (w('आधी')+.1, 7.0)], None, 2.30); slam('८ तास आधी', .30, (0,-1.9,1.10), w('आठ'), WHITE, PINK); key_((-1.6,-4.6,2.8), 90, '#ffffff', 1.4, (0,-1.6,2.1)); cam([(a, (-.7,-5.4,1.6), (0,-1,1.85)), (b, (.25,-4.9,1.7), (0,-1,1.82))], 32, 5.6, (0,-1.6,2.1))
def s13(a, b):
    mandai(); e, ar = walk(VEN, (-.05,-1.0,0), .06, a, pre=12); ring(4, seed=3, pts=[(-1.2,2.2),(1.25,2.0),(.6,4.6),(-.7,5.0)], tgt=(0,6)); key_((-1.4,-5.2,2.2), 90, '#fff2dc', 1.6, (0,-1.5,1.4)); t = signp('मंडई · सकाळी ७', 'mnd', (0,2.6,3.25), None, 2.4, PINK, WHITE, 120, wh=(1100,250)); [cyl('po', (x,2.65,0), (x,2.65,3.5), .05, gl(YEL), None, 16) for x in (-1.15,1.15)]
    cam([(a, (-.7,-6.0,1.35), (0,-1,1.60)), (b, (.15,-5.3,1.5), (.0,-1.6,1.56))], 30, 5.6)
def s13b(a, b):
    mandai(); e = bigstall(0, -1.0, YEL, 'mc', 11); 
    for o in list(e.children_recursive)+[e]: D().objects.remove(o, do_unlink=True)
    box('tb', (3.2,1.1,.08), (0,-1.0,.72), gl(BLUE,.5,.2), None, .02); box('fr', (3.2,.05,.66), (0,-1.52,.36), wall_m(YEL), None, .01); [heapof(k, 34 if k == 'o' else 17, .40, .28, (x,-1.05,.78), i+2) for i, (k, x) in enumerate((('m',-1.0),('c',0),('o',1.0)))]
    P(VEN, 'm_gestic_talk_relaxed_01', (-.35,.15,0), 0, off=60); P('kaka2', 'm_idle_neutral_01', (.95,.10,0), -.1, off=20); key_((-1.6,-3.9,2.4), 90, '#fff2dc', 1.6, (0,-.6,1.1))
    for tx, x, q in (('पुदिना',-1.0,'पुदिना'),('कोथिंबीर',0,'कोथिंबीर'),('कांदे',1.0,'कांद्या')): t = signp(tx, 'v'+tx, (x,-1.58,.50), None, .84, PINK, WHITE, 215 if len(tx) < 8 else 165, rot=(PI/2,0,0)); pop(t, w(q)-.05, .22)
    cam([(a, (-1.25,-3.5,1.95), (-.85,-.9,1.0)), (w('कोथिंबीर'), (-.35,-3.5,1.95), (-.05,-.9,1.0)), (w('कांद्या')+.15, (.62,-3.6,1.95), (.68,-.9,1.0)), (b, (.45,-3.9,1.95), (.5,-.9,1.02))], 32, 5.6, (0,-1.2,1.0))
def s14(a, b):
    yard(); e, g = patela((0,-.15,.63), None, 3.0); box('st', (.95,.80,.06), (0,-.15,.52), iron(), None, .02); [cyl('lg', (x,y,0), (x*.92,y*.9-.01,.50), .03, iron(), None, 12) for x in (-.42,.42) for y in (-.48,.18)]; revolve('br', [(.10,0),(.22,0),(.22,.05),(.10,.05)], iron(), None, 40, (0,-.15,.42), axis='Z')
    try: kit.flame(None, (0,-.15,.47), .20, 26, (a, b))
    except Exception as x: print('flame', x)
    gas((-1.0,.35,0), None, 7.5); vendor(loc=(.10,.62,0), clip='m_idle_neutral_03', pitch=.42, off=10); s_ = empty('spn', (.12,.0,1.0)); cyl('sp', (0,0,0), (.42,.16,.52), .016, steel(.2), s_, 14); key_((-1.2,-1.6,2.6), 45, '#fff2dc', .9, (.1,.6,1.5)); keys(s_, 'location', [(a+i*.12, (.14*math.cos(i*.8),-.15+.14*math.sin(i*.8),.98)) for i in range(int((b-a)/.12)+2)]); steam((0,-.25,1.02), .55, 1.0, (a,b), .35, layers=2)
    cam([(a, (-.75,-3.2,1.95), (-.02,.1,1.12)), (b, (.35,-2.9,1.75), (0,.1,1.16))], 32, 5.6, (0,-.1,1.05))
def s15(a, b):
    counter('day', PINK); matka((0,.02,0), None, 1.25); r = np.random.default_rng(1); [(lambda o, i: (keys(o, 'location', [(a-.15+i*.05, (r.uniform(-.05,.05),.02+r.uniform(-.05,.05),.52)), (a+.20+i*.05, (r.uniform(-.04,.04),.02+r.uniform(-.04,.04),.225))]), hide(o, [(a-9, False), (a+.20+i*.05, True)])))(bunch((0,0,0), None, .55, tuple(r.uniform(-2,2,3)), i, i % 2 == 0), i) for i in range(9)]
    [drops((0,.02,.225), a+.18+k*.16, pani_m(), 16, .75, k, .0034, .5, .0) for k in range(3)]; bunch((-.16,-.08,.05), None, 1.0, (1.2,0,.6), 3, True); bunch((.17,-.05,.05), None, 1.0, (1.2,0,-.8), 4, False); spice((.13,-.15,0), None, 1.0); spice((-.10,-.17,0), None, 1.0, '#ffb300'); cam([(a, (-.10,-.58,.50), (0,.0,.155)), (b, (.05,-.54,.46), (0,0,.165))], 40, 5.6, (0,-.04,.22))
def s16(a, b):
    counter('day', BLUE); heapp(60, .13, .16, None, (0,.27,0), 5); n = 0
    for j in range(4):
        for i in range(6): p = puri((-.135+.054*i,-.12+.058*j,PR*.86), None, 1, (0,0,i), i+j); drop(p, a-.25+n*.036, .16, .12); n += 1
    slam('१, २, ३…', .070, (0,.10,.225), a+.12, '#ffd000', PINK); cam([(a, (-.16,-.52,.40), (0,.03,.05)), (b, (.03,-.52,.33), (0,.03,.07))], 40, 5.6)
def s17(a, b):
    counter('dusk', YEL); g, ld = galla((0,.10,0), None, 1.5, PINK); r = np.random.default_rng(3); T = np.linspace(w('प्रत्येक'), b+.2, 26)
    L = [coin() for _ in range(40)]
    for i, o in enumerate(L): cd(o, 1.35); o.location = (r.uniform(-.11,.11),.10+r.uniform(-.075,.075),.022+.0036*(i % 12)); o.rotation_euler = (r.normal(0,.25),r.normal(0,.25),r.uniform(0,6)); i < 12 and drop(o, a+.05+i*.06, .3, .16)
    for i, o in enumerate(L[::-1][:26]): s = -1 if i % 2 else 1; throw(o, T[i], tuple(o.location), (s*r.uniform(.45,.65),r.uniform(-.25,.2),r.uniform(.05,.25)), .5, .20, 6, i)
    t = w('त्याचा'); n = slam('त्याचा नाही!', .060, (0,-.10,.045), t, WHITE, REDC, .25); cam([(a, (.16,-.58,.42), (0,.04,.08)), (b, (-.06,-.60,.32), (0,.04,.11))], 40, 5.6)
# ------------------------------------------------------------------ where the ₹30 goes
def s18(a, b):
    chowk('dusk'); cart(); 
    for x, who, cl, o in ((-.42,'w23','f_gestic_talk_neutral_01',30),(.36,'h08','m_gestic_talk_relaxed_01',40)): P(who, cl, (x,.98,0), 0, off=o)
    f = [o for o in D().objects if o.name.startswith('food')][0]
    for o in list(f.children_recursive): D().objects.remove(o, do_unlink=True)
    plate6((0,-.12,1.0), None, 2.0, col=WHITE); key_((-.6,-1.4,1.9), 22, '#ffffff', .7, (0,.9,1.45)); t = signp('₹३०', 'p30b', (0,-.10,1.30), None, .42, REDC, WHITE, 250, rot=(PI/2,0,0)); pop(t, w('तीस')-.03, .25); cam([(a, (.35,-1.95,1.72), (0,.35,1.30)), (b, (-.05,-1.55,1.62), (0,.35,1.27))], 30, 5.6, (0,-.1,1.1))
def s19(a, b):
    counter('dusk', BLUE); y0 = -.17; X = [coin() for _ in range(30)]
    for i, o in enumerate(X): cd(o, 1.15); o.location = (-.045+.022*0+((i//10)-1)*.045+.045, y0+.0, .0043*1.15*(i % 10)); o.rotation_euler = (0,0,i)
    S_ = [('पुरी',(-.21,.10),'पुरी'),('रगडा',(-.105,.21),'रगडा'),('मसाले',(.0,.09),'मसाले'),('गॅस',(.11,.21),'गॅस'),('द्रोण',(.215,.10),'द्रोण')]
    heapp(22, .055, .09, None, (-.21,.10,0), 2, .95); patela((-.105,.24,0), None, .62); spice((-.022,.10,0), None, .85); spice((.026,.085,0), None, .85, '#ffb300'); spice((.004,.135,0), None, .85, '#19a83f'); gas((.11,.24,0), None, 1.5); [dron((.215,.10,.0035*k), None, .95, k*.4) for k in range(9)]
    n1 = slam('₹१२', .095, (-.02,-.05,.235), w('बारा')-.03); r = np.random.default_rng(1); go(n1, w('पुरी')-.25, (.02,.20,.10), .3)
    for i, (tx, (x, y), q) in enumerate(S_):
        t = w(q); lb = signp(tx, 'i'+tx, (x,y-.075,.022), None, .092, (PINK,ORG,REDC,VIO,GRN)[i], WHITE, 220 if len(tx) < 5 else 185, rot=(PI/2-.5,0,0)); pop(lb, t-.06, .2)
        for k in range(3 if i in (0, 1) else 2): o = X[29-(i*2+min(i,2)+k)]; throw(o, t-.12+k*.08, tuple(o.location), (x+r.normal(0,.01),y-.01,.10), .34, .12, 6, i*3+k); hide(o, [(a-9, False), (t-.12+k*.08+.36, True)])
    cam([(a, (0,-.62,.30), (0,.0,.100)), (w('थेट'), (-.02,-.76,.42), (0,.04,.10)), (b, (.05,-.80,.46), (0,.06,.10))], 36, 6, (0,.03,.05))
def money(a, b, col, v0, v1, n0, n1, nm, tm, tn, sub, subt, keep10=False, mood='dusk'):
    """coin stacks; n0 -> n1 thousand (1 coin = ₹1,000), number changes at tm"""
    counter(mood, col); L = [];
    for k in range((n0+9)//10): c, r_ = k % 5, k//5; L += cstack(min(10, n0-10*k), ((c-2)*.044, -.01+.044*r_, 0), None, 1.0, k)
    nb = slam(v0, .088, (0,.19,.165), a-.4); hide(nb, [(a-9, False), (tm, True)]); n2 = slam(v1, .088, (0,.19,.165), tm, '#ffd000'); s = slam(sub, .046, (0,-.17,.030), tn, WHITE, REDC); return L[n1:], L[:n1]
def s20(a, b):
    out, keep = money(a, b, PINK, '₹१,५०,०००', '₹९०,०००', 150, 90, 'm', w('कच्च्या'), w('साठ')-.04, '− ₹६०,०००', None); flyout(out, w('साठ')+.1, .022, (-.6,.35,.35), .5); cam([(a, (.14,-.62,.36), (0,.02,.080)), (b, (-.08,-.60,.33), (0,.02,.082))], 40, 6, (0,.0,.05))
def s21(a, b):
    chowk('noon', x0=1.2); cart((c := empty('cart', (.35,.35,0))), lamps=0); vendor(loc=(.40,1.13,0), pitch=.1, yaw=-.35); [box('mk', s, l, simple('#ff1f74', .6, name='pkm'), None, 0) for s, l in (((2.3,.10,.014),(.35,-.45,.007)),((.10,1.5,.014),(-.80,.30,.007)),((.10,1.5,.014),(1.50,.30,.007)))]
    P('dukandar', 'm_gestic_presentation_left_01', (-1.12,-1.3,0), .55, off=16); key_((-1.8,-3.8,2.2), 90, '#ffffff', 1.4, (-.8,-1.0,1.4)); t = tagb('भाडं + लाईट-पाणी', 'rent', (0,-1.0,3.40), 2.1, PINK, WHITE, 105, t=w('भाडं')-.05, wh=(1000,240)); slam('− ₹१८,०००', .42, (.0,-1.0,2.86), w('अठरा')-.05, WHITE, REDC); cam([(a, (1.6,-6.0,1.45), (0,-.4,1.80)), (b, (.3,-5.9,1.5), (0,-.4,1.84))], 31, 5.6)
def s22(a, b):
    chowk('gold', x0=5.6); cart((c := empty('cart', (.75,.6,0))), lamps=.6); vendor(loc=(.80,1.38,0), pitch=.05, yaw=-.4); P(HELP, 'm_gestic_listen_relaxed_01', (-.52,-1.5,0), .15, off=30); key_((-1.8,-4.2,2.2), 110, '#fff0dc', 1.4, (-.5,-1.5,1.4)); L = cstack(15, (.62,-1.5,.0), None, 9.0); bx = box('pd', (.62,.62,.62), (.62,-1.5,.31), gl(BLUE,.35), None, .03); [setattr(o, 'location', (o.location[0],o.location[1],.62+.0043*9*i)) for i, o in enumerate(L)]; [drop(o, w('पंधरा')-.35+i*.035, .8, .16) for i, o in enumerate(L)]
    tagb('पगार', 'pgr', (.62,-1.83,.32), .58, PINK, WHITE, 215, t=w('पगार')-.05); slam('− ₹१५,०००', .40, (.05,-1.3,2.52), w('पंधरा')-.05, WHITE, REDC); cam([(a, (.7,-5.6,1.5), (.05,-1,1.42)), (b, (-.05,-4.9,1.5), (.06,-1,1.44))], 31, 5.6)
def s23(a, b):
    chowk('day'); b_ = bin_((-.55,-1.9,0), None, 5.2, GRN, 'वाया'); b_[1].rotation_euler = (-1.85,0,0); r = np.random.default_rng(2); e, tv = tempo((0,.75,0), 0)[0:2]; keys(e, 'location', [(a-.1, (-4.6,.6,0)), (w('मंडईची'), (-2.9,.6,0)), (w('ने-आण')+.1, (1.0,.6,0)), (b, (1.75,.6,0))])
    for h in tv: 
        for t_, q in ((a, 0), (b, 21)): h.rotation_mode = 'XYZ'; h.rotation_euler[1] = q; h.keyframe_insert('rotation_euler', frame=F(t_))
    for i in range(34): p = puri((0,0,0), None, 2.4, tuple(r.uniform(-1,1,3)), i); t = a+.05+i*.05; keys(p, 'location', [(t-.42, (-.55+r.normal(0,.10),-1.9+r.normal(0,.08),2.1)), (t, (-.55+r.normal(0,.08),-1.9+r.normal(0,.08),.85))]); hide(p, [(a-9, True), (t-.42, False), (t, True)])
    heapp(20, .24, .22, None, (-.55,-1.9,.66), 5, 2.4); key_((-2.2,-4.8,2.4), 90, '#ffffff', 1.6, (-.4,-1.9,1)); cam([(a, (-.9,-4.7,1.55), (-.38,-1.5,1.02)), (w('मंडईची'), (-.3,-5.3,1.55), (-.05,-1,1.18)), (b, (.15,-5.8,1.6), (.15,-.6,1.28))], 31, 5.6)
def s24(a, b):
    out, keep = money(a, b, TURQ, '₹५७,०००', '₹५०,०००', 57, 50, 'm', w('खाऊन')+.1, w('सात')-.04, '− ₹७,०००', None, mood='day'); flyout(out, w('सात')+.1, .08, (.55,.2,.12), .45); cam([(a, (-.14,-.62,.36), (0,.02,.080)), (b, (.08,-.58,.32), (0,.02,.082))], 40, 6, (0,0,.05))
# ------------------------------------------------------------------ fourteen hours, what is left
def s25(a, b):
    chowk('noon'); sn = [o for o in D().objects if o.name.startswith('sun')][0]
    for i in range(15): u = i/14; q = -1.15+2.3*u; sn.rotation_euler = Vector((math.sin(q)*1.4,-.75,.35+1.2*math.cos(q))).to_track_quat('Z','Y').to_euler(); sn.keyframe_insert('rotation_euler', frame=F(a+(b-a)*u))
    cart(lamps=0); e, ar = P(VEN, 'm_idle_stretch_arms_01', (-.35,-1.25,0), .08, off=10); key_((-1.6,-4.2,2.2), 85, '#fff6e6', 1.4, (-.3,-1.2,1.4)); street_clock((.92,-1.15,0), .40, [(a, 7.0), (w('राबून')+.2, 21.0)], None, 2.12, YEL); n = slam('१४ तास', .44, (0,-1.0,2.98), w('चौदा')-.04, '#ffd000', REDC); r = np.random.default_rng(1)
    cam([(a, (-.9,-5.8,1.35), (.05,-1,1.72)), (b, (.45,-5.4,1.4), (.08,-1,1.76))], 31, 5.6)
def s26(a, b):
    chowk('dusk'); cart(); f = [o for o in D().objects if o.name.startswith('food')][0]
    for o in list(f.children_recursive): D().objects.remove(o, do_unlink=True)
    vendor(loc=(0,.92,0), clip='m_gestic_listen_relaxed_01', pitch=.30, off=30); key_((-.7,-1.6,2.1), 16, '#fff0dc', .7, (0,.8,1.45)); g = [];
    for k in range(5): g += cstack(10, ((k-2)*.115,-.13,1.0), None, 2.6, k)
    [drop(o, w('हातात')-.15+(i//10)*.10+(i % 10)*.014, .3, .13) for i, o in enumerate(g)]; slam('₹५०,०००', .24, (0,-.80,1.88), w('पन्नास')-.04, '#ffd000', NAVY, .60); cam([(a, (.45,-2.3,1.75), (0,.3,1.40)), (b, (-.05,-1.95,1.62), (0,.3,1.36))], 31, 5.6, (0,.2,1.3))
def s27(a, b):
    chowk('gold'); cart(lamps=.8); vendor(clip='m_gestic_laugh_low', pitch=.1); ring(8, seed=6); garland(-.85, .85, -.72, 2.05, .10, 26, .04); slam('सिझन जोरात!', .40, (0,-.9,3.12), w('सिझन')-.05, '#ffd000', PINK); confetti(90, ((-2.2,2.2),(-2.4,.6),(.6,3.6)), a, b, 2, .9, .045); cam([(a, (-1.9,-6.0,1.0), (0,0,1.95)), (b, (-.6,-5.8,1.05), (0,0,2.0))], 30, 5.6)
# ------------------------------------------------------------------ rain
def s28(a, b):
    chowk('rain'); cart(lamps=.7); vendor(clip='m_idle_neutral_01', pitch=-.25); street_clock((-1.15,-1.7,0), .50, [(a, 5.75), (w('सहा')+.05, 6.0), (b, 6.0)], None, 2.42, YEL); rainy(w('पाऊस')-.75, b+.2); hide_r(w('पाऊस')-.55); e, _ = walk('w01', (-.35,-1.75,0), 1.45, a, 'f_walk_neutral_01', 5); um = umbrella((0,0,1.35), None, 3.4); c = um.constraints.new('COPY_LOCATION'); c.target = _; c.subtarget = 'Bip01 Head'; c.use_z = False; um.location = (0,0,1.28)
    cam([(a, (-.9,-5.7,1.7), (-.35,-.6,1.95)), (b, (.1,-5.3,1.55), (-.2,-.6,1.78))], 30, 5.6)
def hide_r(t):
    for o in D().objects:
        if o.name.startswith('rn'): hide(o, [(t-9, True), (t, False)])
def s29(a, b):
    chowk('rain'); cart(lamps=.7); f = [o for o in D().objects if o.name.startswith('food')][0]
    for o in list(f.children_recursive): D().objects.remove(o, do_unlink=True)
    patela((-.05,-.02,1.0), None, 2.3); matka((.60,.05,1.0), None, 1.4); heapp(40, .20, .22, None, (-.62,.0,1.0), 4, 2.0); vendor(loc=(.05,.98,0), clip='m_gestic_listen_sad_01', pitch=.45, off=30); key_((-.8,-1.9,2.2), 24, '#fff0dc', .8, (0,.4,1.35)); rainy(a-.1, b+.2); slam('पातेलं भरलेलंच', .19, (0,-.80,2.00), w('भरून')-.05, WHITE, REDC, .64); cam([(a, (.5,-2.3,2.05), (0,.2,1.36)), (b, (-.05,-2.0,1.95), (0,.2,1.34))], 31, 5.6, (0,0,1.25))
def s30(a, b):
    chowk('rain'); cart(lamps=.6); vendor(clip='m_idle_neutral_01', pitch=.2); rainy(a-.1, b+.2); n = slam('₹६,०००', .56, (0,-.9,3.12), a-.4, '#ffd000', NAVY); hide(n, [(a-9, False), (w('अर्ध्यावर')+.02, True)]); slam('₹३,०००', .56, (0,-.9,3.12), w('अर्ध्यावर')+.02, WHITE, REDC); cam([(a, (1.6,-5.4,1.9), (0,0,1.98)), (b, (.9,-5.2,1.9), (0,0,1.98))], 30, 5.6)
def s31(a, b):
    chowk('rain'); cart((c := empty('cart', (0,1.0,0))), lamps=.7); vendor(loc=(.05,1.78,0), pitch=.05); rainy(a-.1, b+.2)
    for x, who, tx, col, q, cl, rt in ((-.66,'dukandar','भाडं',PINK,'भाडं','m_idle_neutral_01',.12),(.66,HELP,'पगार',BLUE,'पगार','m_idle_neutral_01',-.12)): P(who, cl, (x,-1.4,0), rt, off=18); um = umbrella((x,-1.32,1.05), None, 3.9, (YEL,PINK,YEL,TURQ) if x < 0 else (TURQ,YEL,BLUE,YEL)); t = tagb(tx, 'rq'+tx, (x*.95,-1.95,.55), .74, col, WHITE, 215, t=w(q)-.05)
    key_((-1.5,-4.3,2.0), 120, '#fff0e0', 1.4, (0,-1.4,1.3)); cam([(a, (-.5,-5.6,1.5), (0,-1,1.42)), (b, (.2,-5.0,1.5), (0,-1,1.42))], 31, 5.6)
def s32(a, b):
    counter('rain', VIO); L = []; r = np.random.default_rng(3); [L.append(cstack(10, ((k-2)*.050,.0,0), None, 1.12, k)) for k in range(5)]
    for k, j in ((4,0),(3,1)): t = w('अशा')+.35+.45*j; [throw(o, t+i*.012, tuple(o.location), (.10+.05*k+.030*i+r.normal(0,.01),r.normal(-.05,.05),.003), .42, .04, 3, i, (0,0,i)) for i, o in enumerate(L[k][::-1])]
    n = slam('₹५०,०००', .092, (0,.15,.155), a-.4, '#ffd000', NAVY); t = w('तीस')-.04; hide(n, [(a-9, False), (t, True)]); slam('₹३०,०००?', .092, (0,.15,.155), t, WHITE, REDC); rainfx(a-.1, b+.2, 260, ((-.6,.6),(.25,.9)), 1.0, 2, 3.4, .06); cam([(a, (.14,-.56,.24), (0,.03,.080)), (b, (-.08,-.52,.20), (0,.03,.082))], 40, 6, (0,0,.05))
# ------------------------------------------------------------------ the ones who do earn lakhs
def s33(a, b):
    chowk('gold'); cart((c := empty('cart', (.55,1.0,0))), lamps=.6); P(HELP, 'm_idle_neutral_01', (.6,1.78,0), 0, off=9); P('v07', 'm_claphands_01', (-.10,-1.8,0), .04, off=14); key_((-1.8,-4.6,2.2), 120, '#fff0dc', 1.4, (-.1,-1.8,1.4)); r = np.random.default_rng(3)
    for i in range(44): n = note(None, 2.6, (GRN,PINK,ORG)[i % 3]); x, y, z = r.uniform(-1.5,1.5), r.uniform(-1.6,.6), r.uniform(1.0,4.6); keys(n, 'location', [(a-.1, (x,y,z)), (b+.2, (x+r.normal(0,.2),y,z-2.6))], True); keys(n, 'rotation_euler', [(a-.1, tuple(r.uniform(-2,2,3))), (b+.2, tuple(r.uniform(-6,6,3)))], True)
    slam('लाखो!', .56, (0,-1.3,2.42), w('लाखो')-.04, '#ffd000', PINK); cam([(a, (.6,-5.6,1.5), (-.02,-1.5,1.55)), (b, (-.1,-4.8,1.55), (-.02,-1.5,1.60))], 31, 5.6)
def s34(a, b):
    chowk('gold'); cart((c := empty('cart', (.72,1.1,0))), lamps=.6); vendor(loc=(.77,1.88,0), pitch=.3); walk('v07', (-.45,-.2,0), .04, a, 'm_walk_cool_01', 14); ring(2, seed=3, pts=[(1.75,.2),(2.3,.8)], tgt=(.7,1.1)); key_((-1.8,-5.4,2.2), 130, '#fff0dc', 1.6, (-.4,-2,1.4)); t = tagb('एकच गाडी', 'one', (.72,.35,3.15), 1.5, REDC, WHITE, 150, t=w('एका')-.05); x = empty('xx', (.72,.25,1.35)); [box('x', (1.9,.08,.22), (0,0,0), simple(REDC, .3, coat=.8, name='xr', emit=REDC, es=.25), x, .04, (0,s*.75,0)) for s in (-1,1)]; pop(x, w('बसत')-.02, .25)
    cam([(a, (.9,-6.4,1.5), (.1,-.5,1.62)), (b, (-.1,-6.6,1.55), (.08,-.8,1.66))], 31, 5.6)
def s35(a, b):
    chowk('day', shops=False, trees=False, flags=False); kitchen_bld(6.5); CC = ((PINK,YEL,TURQ),(TURQ,YEL,PINK),(BLUE,YEL,ORG),(GRN,YEL,VIO)); t0 = w('चार')
    for i, (c1, c2, c3) in enumerate(CC):
        x, y = -1.55+1.05*i, 3.0-1.45*i; c = empty('cart%d' % i, (x,y,0), None, (0,0,-.42)); g = cart(c, c1=c1, c2=c2, c3=c3, lamps=0, lite=True, price=None); tt = t0-.45+i*.14; keys(c, 'location', [(a-.1, (x+3.4,y+1.5,0)), (a+.1, (x+3.4,y+1.5,0))]); L = [(x+3.4,y+1.5,0),(x+1.2,y+.53,0),(x+.3,y+.13,0),(x,y,0)]; keys(c, 'location', [(tt+k*.16, p) for k, p in enumerate(L)])
        P(('cust1','cust2','h08',VEN)[i], 'm_idle_neutral_01', (x+.35,y+.80,0), -.42, off=9+i*7) if i % 2 else None
    bunting((-6,4.6,5.6), (6,4.6,5.6), .4, 40); slam('४ गाड्या', .85, (0,2.0,5.35), t0-.05, '#ffd000', PINK, 4.2); key_((-3.8,-7.6,3.6), 300, '#ffffff', 2.4, (0,0,1.4)); key_((4,-6,3), 150, '#fff0dc', 2, (0,0,1.4)); cam([(a, (-2.2,-7.4,2.0), (.45,.8,2.25)), (b, (-1.3,-8.3,2.0), (.5,.8,2.25))], 29, 8)
def s36(a, b):
    wedding(); ptable(0, .6, 5, PINK, 3.0); P(HELP, 'm_idle_neutral_01', (-.6,1.45,0), 0, off=12); P(VEN, 'm_gestic_talk_neutral_02', (.55,1.45,0), 0, off=20); ring(6, seed=5, pts=[(-1.55,-.5),(1.6,-.45),(-2.2,.3),(2.25,.3),(-1.1,-1.2),(1.35,-1.35)], tgt=(0,.6)); key_((-1.2,-2.6,2.4), 60, '#fff0dc', 1.0, (0,1.3,1.4)); slam('मोठी ऑर्डर', .62, (0,1.6,4.80), w('मोठ्या')-.05, '#ffd000', NAVY, 3.8); cam([(a, (-1.3,-6.8,1.8), (0,.8,2.25)), (b, (.4,-6.2,1.75), (0,.8,2.3))], 30, 5.6)
# ------------------------------------------------------------------ a job you gave yourself
def s37(a, b):
    chowk('night'); cart(lamps=.9); vendor(clip='m_idle_neutral_01', pitch=.25); n = slam('बिझनेस', .56, (0,-.9,3.12), w('बिझनेस')-.10, '#ffd000', BLUE); x = empty('xx', (0,-1.35,2.93)); box('x', (2.15,.07,.12), (0,0,0), simple('#ff1030', .3, coat=.8, name='xr2', emit='#ff1030', es=.5), x, .04, (0,-.16,0)); pop(x, w('नाही')-.03, .22); shake(n, w('नाही'), w('नाही')+.25, .05); key_((-1.6,-4.4,2.6), 70, '#fff0dc', 1.4, (0,-1.2,2.6)); cam([(a, (-1.7,-5.4,1.1), (0,0,1.95)), (b, (-.9,-5.0,1.15), (0,0,2.02))], 30, 5.6)
def s38(a, b):
    chowk('dusk'); G_ = cart(); vendor(clip='m_idle_yawn_01', pitch=.05, off=30); s_ = G_['sign']; q = empty('flip', (0,-.01,0), s_, (0,0,0)); t = w('चौदा')-.12; k = empty('bk', (0,.12,0), s_, (0,0,PI)); box('b2', (1.80,.10,.62), (0,0,0), gl(REDC,.3), k, .05); decal(paint_png('nokri', (1700,520), lambda d, Fn, im: (d.text((850,165), '१४ तासांची', font=Fn(240, A8), fill='#ffd23a', anchor='mm'), d.text((850,385), 'नोकरी', font=Fn(250, A8), fill=WHITE, anchor='mm'))), 1.7, .52, (0,-.056,0), (PI/2,0,0), k, .4, emit=.5)
    keys(s_, 'rotation_euler', [(a-.1, (0,0,0)), (t, (0,0,0)), (t+.12, (0,0,1.2)), (t+.34, (0,0,PI*1.05)), (t+.44, (0,0,PI))]); key_((-.7,-2.4,2.3), 45, '#fff0dc', .9, (0,.6,1.6)); key_((0,-3.4,3.2), 40, '#ffffff', 1.0, (0,-.1,2.6)); cam([(a, (.6,-4.6,1.55), (0,0,1.80)), (t, (.2,-4.2,1.6), (0,0,1.90)), (b, (-.05,-3.7,1.7), (0,0,2.02))], 30, 5.6)
def s39(a, b):
    chowk('dusk'); cart((c := empty('cart', (.4,.8,0)))); P(VEN, 'm_gestic_talk_relaxed_01', (-.05,-1.7,0), 0, off=60); key_((-1.6,-4.2,2.2), 120, '#ffe8cc', 1.3, (0,-1.7,1.4)); key_((1.8,-3.8,2), 50, '#ff9ad0', 1.2, (0,-1.7,1.4)); cam([(a, (.3,-4.6,1.55), (0,-1.7,1.46)), (b, (.05,-3.9,1.56), (0,-1.7,1.46))], 31, 5.6)
def s40(a, b):
    office_(); e, ar = P(FRND, 'm_gestic_thoughtful_01', (-.18,.72,0), .05, off=30); lp = empty('lp', (.42,.02,.776), None, (0,0,PI+.25)); box('lb', (.36,.25,.018), (0,0,.009), steel(.3), lp, .006); q = empty('ls', (0,.125,.016), lp, (-.25,0,0)); box('l', (.36,.012,.24), (0,0,.12), steel(.3), q, .006); decal(paint_png('lpt', (600,120), lambda d, Fn, im: d.text((300,62), 'Tarun Udyojak', font=Fn(80, A8), fill=NAVY, anchor='mm')), .20, .04, (0,.0066,.12), (PI/2,0,PI), q, .4); cyl('mg', (-.62,-.1,.775), (-.62,-.1,.87), .04, gl(PINK), None, 32)
    slam('₹४०,०००', .36, (0,-.1,2.32), w('चाळीस')-.04); key_((-.5,-1.3,1.9), 14, '#fff0e0', .6, (-.18,.72,1.6)); t = tagb('ऑफिस · पगार', 'ofp', (0,-.45,.46), 1.25, PINK, WHITE, 130, t=a+.05, wh=(1000,260)); cam([(a, (-.7,-3.7,1.6), (0,.2,1.50)), (b, (.2,-3.3,1.55), (0,.2,1.54))], 31, 5.6)
def s41(a, b):
    t = w('स्वतःची'); chowk('gold'); cart(lamps=1.0); vendor(clip='m_gestic_presentation_right_01', loc=(.05,.80,0), pitch=0, off=10); ring(4, seed=1); r0 = w('उभं'); rainy(a-.1, r0+.1); [hide(o, [(a-9, False), (r0-.1, True)]) for o in D().objects if o.name.startswith('rn')]
    slam('₹५०,०००', .50, (0,-.9,3.12), w('पन्नास')-.04); key_((-1.0,-2.6,2.2), 45, '#fff0dc', .9, (0,.7,1.55)); cam([(a, (-1.3,-5.6,1.65), (0,0,1.80)), (w('गाडी'), (.1,-4.9,1.65), (0,0,1.98)), (b, (.4,-5.6,1.9), (0,0,2.05))], 30, 5.6)
if __name__ == '__main__': run(globals())

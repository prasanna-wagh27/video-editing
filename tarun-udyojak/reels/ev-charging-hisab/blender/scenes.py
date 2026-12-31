"""one function per shot, real-life look. scenes.py <shot> still out.png '%.1,%.9' [w h spp] | render outdir w h spp [f0 f1 step]"""
import sys, time, os
from props2 import *
import pe
os.environ['SHOTS'] = os.path.dirname(os.path.abspath(__file__))+'/shots.json'
FAST = {'s02','s03','s04','s10','s13b','s16','s17','s20','s24','s26','s28','s29'}     # every frame rendered: falling or sliding things
# ------------------------------------------------------------------ light
def eve(k=.24): hdri('dusk1', 60, k, (8,250), .0)
def sunny(e=8.5, sun=(30,222), k=1.25, col='#ffcf98'): return hdri('gold', 150, k, sun, e, col, .6)
def storm(k=.24): hdri('storm', 40, k, (50,200), 0)
def street(mood='eve', stock=True, lamps=None, x=0, **kw):
    if mood == 'eve': eve(); bazaar(wet=.55); area((-2.4,-2.4,2.6), 17, '#ffc88a', 1.0, (0,.6,1.2)); area((2.8,-2.0,2.6), 9, '#6f9cff', 1.0, (0,.6,1.2)); area((-3.5,1.6,5.2), 30, '#ffb066', .5, (-1,5,3)); area((3.5,1.6,5.2), 30, '#ffb066', .5, (2,5,3)); L = 2.2
    if mood == 'sun': sunny(); bazaar(lit=False); L = .6
    if mood == 'rain': storm(); bazaar(wet=.86); area((-2.4,-2.4,2.6), 14, '#ffc88a', 1.0, (0,.6,1.2)); L = 2.6
    return thela(empty('t', (x,.9,0)), stock=stock, lamps=L if lamps is None else lamps, **kw)
def top(mood='eve', key=5, **kw):
    """close on the empty steel top of the cart, street out of focus behind"""
    dress = kw.pop('dress', 1); e = street(mood, stock=False, **kw)
    if dress: heap(at((-.56,.25,0)), 130, (.17,.12), 5); pot(at((.50,.24,0))); [katori(at((.02+.15*i-.22,.33,0)), k) for i, k in enumerate(('sev','onion','dhania','vatana'))]
    if dress == 2: [revolve('dr', [(.001,.0),(.035,.0),(.058,.022),(.066,.030),(.064,.031),(.055,.021),(.034,.0015),(.001,.0015)], steel_(.2), None, 40, at((.30,-.20,.004*i)), axis='Z') for i in range(10)]
    area(at((-.35,-.55,.75)), key, '#ffe6c8', .45, at((0,0,.03))); area(at((.5,1.0,.95)), key*.8, '#cfe0ff', .8, at((0,.1,0))); return e
def plate(o=(0,0,0), n=6, par=None, r=.135, seed=0):
    p = empty('pl', at(o) if par is None else o, par); steelplate((0,0,0), r, p); [filled((math.cos(a)*.066,math.sin(a)*.066,.0235), i+seed, p, i*1.3, 1.0, tilt=(.12*math.sin(a),-.12*math.cos(a))) for i, a in enumerate(np.arange(n)*2*PI/n+.3)]; return p
# ------------------------------------------------------------------ hook
def s01(a, b):
    street('eve'); clock((-.18,.36,1.86), .15, [(a, 6.86), (w('सात'), 7.0), (b, 7.004)]); area((-.5,-.6,2.2), 6, '#ffe2bd', .4, (-.18,.36,1.86)); cam([(a, (-.62,-.62,1.80), (-.12,.4,1.80)), (b, (-.95,-1.15,1.72), (-.05,.45,1.74))], 34, 2.8, (-.18,.35,1.86))
def s01b(a, b): street('eve'); cam([(a, (-3.2,-3.6,1.15), (.35,1.2,1.50)), (b, (-2.1,-2.4,1.25), (.15,1.1,1.40))], 28, 2.4, (-.3,.5,1.1))
def s02(a, b): street('eve'); camL([(a, (-.95,-.85,.42), (-.40,.05,.12)), (b, (.15,-.80,.34), (.20,.05,.10))], 36, 3.2)
def s03(a, b):
    top('eve')
    def dr(d, Fn, im): d.rectangle((0,0,1400,1000), fill='#f7efd8'); [d.rectangle((k,k,1399-k,999-k), outline=c, width=q) for k, c, q in ((28,'#a07a2a',14),(56,'#a07a2a',4))]; [d.text((700,y), t, font=Fn(s), fill=c, anchor='mm') for y, t, s, c in ((190,'पदवी प्रमाणपत्र',150,'#7a1a1a'),(350,'विद्यापीठ',70,'#3a3020'),(500,'B.Com. · प्रथम श्रेणी',84,'#1c2f5a'),(860,'Tarun Udyojak',70,'#7a1a1a'))]; d.ellipse((1090,690,1270,870), fill='#b0241f'); d.ellipse((1112,712,1248,848), outline='#f0d080', width=6)
    paper('degree', (1400,1000), dr, .42, .30, at((0,-.06,.0022)), .10, None, .0008); p = plate((.05,-.13,.0045)); drop(p, w('डिग्री')-.02, .30, .20); camL([(a, (-.12,-.62,.50), (0,-.02,.04)), (b, (.0,-.56,.44), (.01,-.03,.03))], 42, 5.6, (0,-.10,.02))
def s04(a, b):
    top('eve', 6); g = galla((0,.05,.90) if 0 else at((0,.06,0)), None, .06); q = R(4)
    for i in range(34): n = env.note_sheet(g, q.uniform(.05,.3)); n.location = (q.uniform(-.09,.04), q.uniform(-.055,.055), .012+.0022*i); n.rotation_euler = (q.normal(0,.10), q.normal(0,.10), q.uniform(-.5,.5)); drop(n, a-.3+i*.055, .26, .20)
    tag(['₹५–६ हजार', ('रोज', .7, AM)], .185, (0,.16,.335), AM, w('पाच')-.05, R0); camL([(a, (-.22,-.70,.46), (0,.05,.175)), (b, (.06,-.66,.42), (0,.07,.185))], 40, 5.6, (0,.0,.1))
def s05(a, b):
    top('eve')
    def dr(d, Fn, im):
        d.rectangle((0,0,1000,1300), fill='#f8f4e6'); [d.line((0,y,1000,y), fill='#a9c2dc', width=3) for y in range(170,1300,92)]; d.line((130,0,130,1300), fill='#d98a8a', width=4)
        for y, t in ((262,'रोजचा हिशोब'),(446,'₹३० × २००'),(630,'= ?')): d.text((180,y-14), t, font=Fn(112 if y > 300 else 92), fill='#1b2f7a', anchor='lm')
    box('nb', (.215,.28,.012), at((0,.0,.006)), clothm('#7a2020', .2), None, .003); paper('nbook', (1000,1300), dr, .205, .267, at((0,0,.0165)), 0, None, .001); pc = empty('pc', at((.13,-.06,.012)), None, (0,0,.5)); cyl('p1', (0,-.09,.004), (0,.075,.004), .0038, simple('#d7a21c', .35, coat=.5), pc, 6, .0004); cyl('p2', (0,.075,.004), (0,.092,.004), .0038, simple('#d9b98a', .7), pc, 12, 0, .0007)
    katori(at((-.24,.10,0)), 'sev'); plate((.28,.20,0), 6); camL([(a, (-.10,-.46,.42), (0,.03,.0)), (b, (.02,-.36,.34), (-.005,.045,.0))], 42, 5.6, (0,.0,.01))
def s06(a, b): top('eve', 6); plate(); tag(['₹३०'], .11, (.0,.17,.16), AM, a+.08, R0); camL([(a, (.24,-.50,.30), (0,.02,.055)), (b, (.05,-.44,.25), (0,.02,.06))], 46, 5.6, (0,-.06,.04))
def pplate(p, r=.085):
    """white melamine plate, for stacks"""
    o = steelplate(p, r); o.data.materials[0] = simple('#ebe5d4', .32, coat=.4, name='mel'); return o
def s07(a, b):
    top('eve', 8); area(at((-.3,-1.3,.30)), 5, '#fff3e2', 1.1, at((0,0,.10))); N_ = 40; T = np.linspace(a-.5, w('लोक'), N_*3)
    for k in range(3):
        for i in range(N_): o = pplate((0,0,0)); o.location = at(((k-1)*.20+.002*math.sin(i*2.1+k),.05+.002*math.cos(i*1.7),i*.0050)); o.rotation_euler = (0,0,i); vis(o, [(a-9, False), (T[i*3+k], True)]) if T[i*3+k] > a else None
    tag(['२०० प्लेट', ('५ तासांत', .7, AM)], .26, (0,.12,.32), AM, w('दोनशे')-.05, R0); camL([(a, (-.40,-.80,.34), (0,.05,.13)), (b, (-.12,-.86,.30), (0,.05,.15))], 40, 5.6, (0,-.02,.1))
def s08(a, b): top('eve', 6); bun(at((0,0,0)), .15, None, .6); tag(['₹६,०००', ('रोजचा सेल', .62, AM)], .165, (0,.10,.125), AM, w('सहा')-.05, R0); camL([(a, (.26,-.52,.30), (0,.03,.05)), (b, (.05,-.46,.25), (0,.03,.065))], 44, 5.6, (0,-.02,.03))
def wall(mood='sun'):
    sunny(6.5, (38,205)) if mood == 'sun' else eve(.6); mesh('wl', [(-6,0,-1),(6,0,-1),(6,0,6),(-6,0,6)], [(0,1,2,3)], plaster('blue_plaster_weathered', 2.4, None, 1, 1.15, .25), None, False)
def s09(a, b):
    wall(); e, cell = calendar((0,0,1.55), .62); T = np.linspace(a+.02, w('दिवस'), 25); [pentick(e, cell(i+1), t) for i, t in enumerate(T)]; model('power_box_01', None, (.72,-.06,1.55), 0, .9); cyl('cn', (.62,-.02,1.9), (.62,-.02,5), .012, simple('#d8d5cc', .5)); cam([(a, (-.42,-1.55,1.62), (0,0,1.42)), (b, (.05,-1.30,1.56), (0,0,1.44))], 38, 5.6, (0,0,1.55))
def s10(a, b):
    top('eve', 6); L = piles(15, at((0,-.02,0)), None, 5, 3, 3); [drop(o, a-.35+i*.055, .22, .15) for i, o in enumerate(L)]; tag(['₹१,५०,०००', ('महिन्याचा गल्ला', .60, AM)], .36, (0,.16,.22), AM, w('दीड')-.05, R0); camL([(a, (-.38,-.86,.44), (0,.02,.07)), (b, (.06,-.88,.36), (0,.02,.09))], 40, 5.6, (0,-.02,.05))
# ------------------------------------------------------------------ what we do not see
def s11(a, b):
    street('eve'); clock((-.18,.36,1.84), .17, [(a, 17.0), (w('पाच'), 17.0), (w('दहाच')+.1, 22.0), (b, 22.02)], (5,10)); area((-.5,-.6,2.2), 6, '#ffe2bd', .4, (-.18,.36,1.84)); cam([(a, (-1.9,-2.1,1.55), (.05,.6,1.55)), (b, (-.58,-.72,1.80), (-.14,.4,1.75))], 32, 2.8, [(a, 2.95), (b, 1.17)])
def s12(a, b):
    sunny(7, (13,120), 1.1, '#ffc07a'); bazaar(lit=False); [box('mk', s, l, line('#e6dfc6'), None, 0) for s, l in (((2.1,.08,.004),(0,.35,.003)),((2.1,.08,.004),(0,1.45,.003)),((.08,1.1,.004),(-1.05,.9,.003)),((.08,1.1,.004),(1.05,.9,.003)))]; tag(['गाडी लागण्याच्या', ('८ तास आधी', 1.15, AM)], 1.35, (0,.9,1.25), AM, w('आठ')-.05); cam([(a, (-3.1,-2.9,1.5), (.5,1.4,1.35)), (b, (-2.4,-2.9,1.4), (.35,1.3,1.35))], 28, 4, (0,.9,1.2))
def market():
    sunny(7.5, (24,128), 1.2, '#ffcb8a'); bazaar(lit=False); wd = pbrm('wood_table_worn', 1.3, None, 1, .5)
    for x, c in ((-1.7,'#1f6fb5'),(1.5,'#d98a1c'),(-4.9,'#b3352c'),(4.7,'#2f7a4a')):
        box('mt', (2.7,1.1,.05), (x,1.0,.72), wd, None, .006); [box('ml', (.06,.06,.70), (x+sx*1.25,1.0+sy*.45,.35), wd, None, .004) for sx in (-1,1) for sy in (-1,1)]; mesh('mc', [(-1.36,-.56,.0),(1.36,-.56,.0),(1.36,-.575,-.42),(-1.36,-.575,-.40)], [(0,1,2,3)], clothm(('#8a6a42','#6d7f4a')[x > 0], .5), None, False, loc=(x,1.0,.74))
        nx, ny = 30, 14; V = [((i/nx-.5)*3.1, (j/ny-.5)*2.4, 2.45-.16*(1-(2*i/nx-1)**2)*(1-(2*j/ny-1)**2)-.16*(1-j/ny)+.015*math.sin(i*.9+j)) for j in range(ny+1) for i in range(nx+1)]; mesh('mtp', V, [(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)], tarpm(c), None, True, loc=(x,1.0,0)); [cyl('mp', (x+sx*1.45,1.0+sy*1.1,0), (x+sx*1.45,1.0+sy*1.1,2.42), .022, pbrm('wood_table_worn', .6, '#c2a070', .6), None, 10) for sx in (-1,1) for sy in (-1,1)]
    q = R(6)
    def greens(x, k, n=30):
        for i in range(n): r, c = (i % 24)//8, i % 8; bunch((x-.42+c*.12+q.uniform(-.02,.02), .66+r*.17, .765+(.075 if i >= 24 else 0)+r*.012), (.35+q.uniform(-.1,.1), q.uniform(-.2,.2), q.uniform(-.25,.25)), k, i)
    greens(-2.3, 'p'); greens(-1.15, 'k'); onions((.95,.95,.75), 130, (.42,.32), 4); onions((2.1,.95,.75), 110, (.36,.30), 5); [model('plastic_crate_02', None, (-3.35+.02*i,1.2,.0+.25*i), .1*i, 1) for i in range(4)]; [model('plastic_crate_03', None, (3.3,1.3,.27*i), .15*i, 1) for i in range(3)]; [box('gs', (.50,.40,.62), (.0+.5*i-.2,1.95,.31), clothm(c, .35), None, .13, seg=4) for i, c in enumerate(('#b79a6a','#cbb88a'))]
def s13(a, b): market(); tag(['मंडई', ('सकाळी ७', .75, AM)], .85, (-.1,.75,1.75), AM, w('सात')-.05); cam([(a, (-3.3,-2.9,1.75), (.2,1.0,1.18)), (b, (-2.2,-2.5,1.60), (.1,1.0,1.15))], 28, 4, (-.4,.8,1.1))
def s13b(a, b): market(); cam([(a, (-2.7,-.55,1.42), (-2.25,.85,.74)), (w('कोथिंबीर')+.1, (-1.5,-.55,1.40), (-1.1,.85,.74)), (w('कांद्यासाठी')+.1, (.55,-.55,1.44), (.98,.9,.72)), (b, (.95,-.45,1.36), (1.12,.9,.74))], 34, 4)
def s14(a, b):
    sunny(9, (52,200), 1.2, '#ffe0b0'); mesh('gr', [(-6,-6,0),(6,-6,0),(6,2,0),(-6,2,0)], [(0,1,2,3)], pbrm('concrete_pavement', 2.0, None, 1, .6, .01, .8, .95), None, False); mesh('wl', [(-6,2,0),(6,2,0),(6,2,4.5),(-6,2,4.5)], [(0,1,2,3)], WALLS['y'](), None, False); window(1.35, 1.98, 1.75, 1.0, 1.1, 0, None, True, 1); model('plastic_jerrycan', None, (-1.1,1.4,0), .6, 1.2); model('small_lpg_tank', None, (-.75,.55,0), .3, 1.0); tube('hose', [(-.75,.5,.55),(-.55,.35,.62),(-.42,.1,.40),(-.18,.0,.40)], .008, simple('#d2691e', .5)); model('plastic_crate_01', None, (1.0,1.2,0), .3, 1.2); model('potted_plant_04', None, (1.75,1.4,0), 0, 2.0)
    for i in range(3): ang = i*2*PI/3+.4; cyl('sl', (.22*math.cos(ang),.22*math.sin(ang),.47), (.32*math.cos(ang),.32*math.sin(ang),0), .013, rustm(), None, 10)
    revolve('sr', [(.20,.46),(.24,.46),(.24,.475),(.20,.475)], rustm(), None, 48, axis='Z'); flame((0,0,.40), .11, None, a, b+.2); patela((0,0,.478), None, .27); s_ = empty('spn', (.02,0,.66)); cyl('sp', (0,-.0,-.07), (.20,-.10,.52), .009, steel_(.25), s_, 14)
    for t in np.arange(a, b+.2, .12): th = (t-a)*3.6; s_.location = (.09*math.cos(th), .09*math.sin(th), .66); s_.keyframe_insert('location', frame=F(t))
    steam((0,.02,.60), .62, .95, (a, b), .55); cam([(a, (-.75,-1.75,1.32), (0,.0,.62)), (b, (-.30,-1.50,1.22), (.02,0,.64))], 36, 4.5, (0,-.1,.6))
def s15(a, b):
    top('sun', 3, dress=0); heap(at((-.42,.30,0)), 90, (.16,.12), 5); [katori(at((.33+.14*(i % 2),.12+.14*(i//2),0)), k) for i, k in enumerate(('sev','onion','vatana'))]; pot(at((0,.04,0))); [bunch(at(p), r, k, i) for i, (p, r, k) in enumerate((((-.21,-.17,.045),(.1,0,.35),'p'),((-.12,-.27,.04),(.05,0,.8),'k'),((.22,-.22,.045),(.1,0,-.5),'k')))]; model('food_lime_01', None, at((.06,-.25,0)), .4, .8); model('food_lime_01', None, at((.19,-.10,0)), 2, .75); camL([(a, (-.16,-.50,.62), (0,.02,.17)), (b, (.05,-.42,.56), (0,.02,.19))], 38, 5.6, (0,-.05,.23))
def s16(a, b):
    top('sun', 2, dress=0); pot(at((.52,.26,0))); P_ = heap_xf(120, (.24,.17), 8); e = empty('hp', at((0,.02,0)))
    for i, p in enumerate(P_): o = puri(p[:3], p[3:], i, e, .97); i >= 70 and drop(o, a-.15+(i-70)*.018, .30, .16)
    for s, l in (((.54,.006,.05),(0,-.19,.025)),((.006,.40,.05),(-.27,.0,.025)),((.006,.40,.05),(.27,0,.025))): box('tr', s, at(l), steel_(.25), None, .002)
    camL([(a, (-.20,-.62,.36), (0,.0,.09)), (b, (.02,-.56,.32), (0,.0,.09))], 40, 5.6, (0,-.12,.06))
def s17(a, b):
    top('eve', 6); g = galla(at((0,.06,0)), None, -.06); q = R(4); N_ = 26; T = np.linspace(w('प्रत्येक')-.2, b-.1, N_)
    for i in range(N_+6): 
        n = env.note_sheet(g, q.uniform(.05,.3)); n.location = p = (q.uniform(-.09,.04), q.uniform(-.055,.055), .012+.0022*i); n.rotation_euler = r0 = (q.normal(0,.10), q.normal(0,.10), q.uniform(-.5,.5)); k = N_+5-i
        if k < N_:
            sx = q.uniform(.35,.6)*(1 if k % 2 else -1)
            for j in range(9): u = j/8; n.location = (p[0]+sx*u**1.4, p[1]-.10*u, p[2]+.26*math.sin(u*PI*.62)); n.rotation_euler = (r0[0]+u*2.2, r0[1]+u*sx*3, r0[2]+u*1.5); n.keyframe_insert('location', frame=F(T[k]+.55*u)); n.keyframe_insert('rotation_euler', frame=F(T[k]+.55*u))
    camL([(a, (.24,-.70,.48), (0,.05,.13)), (b, (-.05,-.62,.40), (0,.06,.14))], 40, 5.6, (0,.0,.1))
def s18(a, b): top('eve', 6); plate(seed=2); tag(['₹३०'], .10, (.0,.17,.15), AM, w('तीस')-.05, R0); camL([(a, (-.30,-.36,.22), (-.01,.01,.05)), (b, (-.02,-.40,.20), (0,.01,.058))], 46, 5.6, (0,-.06,.04))
def s19(a, b):
    top('eve', 6, dress=0); heap(at((-.62,.12,0)), 90, (.16,.13), 5); patela(at((-.20,.12,0)))
    for i, c in enumerate(('#b5301a','#d99a12','#6f7a24')):
        k = at((.12+.11*(i % 2),.02+.10*i,0)); revolve('mk', [(.001,.001),(.030,.001),(.040,.010),(.050,.030),(.052,.030),(.042,.008),(.03,0)], steel_(.2), None, 40, k, axis='Z'); revolve('ms', [(.001,.050),(.018,.040),(.044,.026)], pbrm('concrete_wall_004', .12, c, 1, .6, .002, .6, 1.8), None, 40, k, axis='Z')
    model('small_lpg_tank', None, at((.44,.20,0)), .4, .55)
    for i in range(16): revolve('dr', [(.001,.0),(.035,.0),(.058,.022),(.066,.030),(.064,.031),(.055,.021),(.034,.0015),(.001,.0015)], pbrm('leafy_grass', .10, '#7f9a3c', .9, .3, .001, .6, 1.4), None, 40, at((.70,.08,.004*i)), axis='Z')
    for tx, x, y, z, q in (('पुरी',-.62,-.10,.05,'पुरी'),('रगडा',-.20,-.12,.05,'रगडा'),('मसाले',.17,-.08,.05,'मसाले'),('गॅस',.44,.0,.05,'गॅस'),('द्रोण',.70,-.04,.05,'द्रोणातच')): tag([tx], .13, (x,y,z), AM, w(q)-.05, R0)
    tag(['₹१२', ('एका प्लेटमागे', .5, RD)], .20, (-.40,.20,.36), RD, w('बारा')-.05, R0); camL([(a, (-.72,-.80,.42), (-.42,.08,.14)), (w('पुरी,'), (-.62,-.82,.40), (-.36,.08,.12)), (b, (.42,-.82,.40), (.28,.08,.12))], 38, 5)
def cut(a, b, n0, n1, t, txt, sub, main0, main1, mood='eve', flip=1):
    """bundles on the counter; n0-n1 of them slide away at t"""
    top(mood, 6); L = piles(n0, at((0,-.02,0)), None, 5, 3, 3); [slide(o, t+.05*i, (flip*.9,-.15,.0), .5) for i, o in enumerate(L[::-1][:n0-n1])]; e = tag([main0], .30, (0,.17,.275), AM, None, R0); vis(e, [(a-9, True), (t+.25, False)]); tag([main1], .30, (0,.17,.275), GN, t+.25, R0); tag([(txt, 1, WHITE), (sub, .55, RD)], .26, (0,.12,.135), RD, t-.05, R0)
def s20(a, b): cut(a, b, 15, 9, w('साठ'), '− ₹६०,०००', 'कच्चा माल', '₹१,५०,०००', '₹९०,०००'); camL([(a, (-.36,-.90,.46), (0,.02,.09)), (b, (.10,-.90,.38), (0,.02,.10))], 40, 5.6, (0,-.02,.05))
def s21(a, b): street('eve'); model('power_box_01', None, (1.0,5.0,1.5), 0, 1); tag(['जागेचं भाडं + लाईट-पाणी', ('− ₹१८,०००', 1.35, RD)], 1.25, (0,.30,2.02) if 0 else (.05,.15,1.62), RD, w('भाडं')-.05); cam([(a, (2.9,-2.6,1.35), (-.1,.9,1.42)), (b, (1.9,-2.9,1.45), (0,.9,1.40))], 30, 2.8, (.0,.3,1.4))
def s22(a, b):
    street('eve'); model('metal_stool_01', None, (-1.25,.25,0), .3, .72); cl = clothm('#c9462f', .2); box('cs', (.27,.27,.012), (-1.25,.25,.640), cl, None, .005)
    def dr(d, Fn, im): d.rectangle((0,0,1000,520), fill='#d9b27a'); d.polygon([(0,0),(500,250),(1000,0)], fill='#cda468'); d.text((500,370), 'पगार', font=Fn(190), fill='#4a2a10', anchor='mm')
    paper('envl', (1000,520), dr, .20, .105, (-1.25,.20,.668), .15, None, .002); [bun((-1.25+.02*i,.31,.654+.0222*i), .1*i) for i in range(1)]; area((-1.8,-.7,1.5), 6, '#ffe2bd', .4, (-1.25,.2,.65)); tag(['मदतनीसाचा पगार', ('− ₹१५,०००', 1.35, RD)], .62, (-1.10,.50,1.06), RD, w('पंधरा')-.05); cam([(a, (-1.85,-1.25,1.25), (-1.10,.35,.86)), (b, (-1.55,-1.10,1.18), (-1.12,.35,.88))], 34, 4, (-1.22,.25,.75))
def s23(a, b):
    street('eve'); model('metal_trash_can', 'metal_trash_can', (-1.45,.35,0), .3, .95); c = heap_xf(70, (.10,.10), 6); e = empty('hh', (-1.45,.35,.50)); [puri(p[:3], p[3:], i, e, .97) for i, p in enumerate(c) if math.hypot(p[0],p[1]) < .16]; q = R(8)
    for i in range(14): puri((-1.45+q.uniform(-.55,.5), .35+q.uniform(-.55,-.28), .024), q.uniform(0,6,3), i)
    model('trashbag', None, (-2.0,.65,0), .5, 1.0); model('plastic_crate_02', None, (-.98,1.0,0), .2, .9); area((-2.0,-.8,1.6), 9, '#ffe2bd', .5, (-1.45,.3,.4)); tag(['वाया जाणारा माल', ('+ मंडईची ने-आण', .9, RD)], .66, (-1.42,.60,1.10), RD, w('वाया')-.05); cam([(a, (-2.25,-1.35,1.35), (-1.38,.35,.70)), (b, (-1.75,-1.35,1.20), (-1.40,.35,.74))], 34, 4, (-1.45,.2,.6))
def s24(a, b):
    top('eve', 6); L = piles(5, at((0,-.02,0)), None, 5, 3, 1); x = bun(at((0,-.13,0)), .1, None, .7); slide(x, w('सात')+.05, (.9,-.1,0), .5); e = tag(['₹५७,०००'], .28, (0,.17,.25), AM, None, R0); vis(e, [(a-9, True), (w('सात')+.25, False)]); tag(['₹५०,०००'], .28, (0,.17,.25), GN, w('सात')+.25, R0); tag(['− ₹७,०००'], .24, (0,.10,.115), RD, w('सात')-.05, R0); camL([(a, (.34,-.84,.40), (0,.02,.07)), (b, (-.06,-.84,.33), (0,.02,.085))], 40, 5.6, (0,-.02,.04))
def s25(a, b):
    so = sunny(8.5, (58,170), 1.2, '#ffe2b8'); bazaar(lit=False); thela(empty('t', (0,.9,0)), lamps=0)
    for u in np.linspace(0, 1, 12):   # the day passes over the cart
        se, sa = math.radians(20+48*math.sin(u*PI)), math.radians(112+146*u); so.rotation_euler = Vector((math.sin(sa)*math.cos(se), math.cos(sa)*math.cos(se), math.sin(se))).to_track_quat('Z', 'Y').to_euler(); so.keyframe_insert('rotation_euler', frame=F(a+(b-a)*u))
    clock((-.18,.36,1.86), .15, [(a, 7.0), (b, 21.0)]); tag(['१४ तास उभं'], .80, (.45,.05,1.62), RD, w('चौदा')-.05); cam([(a, (-2.5,-2.3,1.5), (.15,.9,1.42)), (b, (-2.2,-2.3,1.45), (.12,.9,1.42))], 30, 4, (-.1,.4,1.3))
def s26(a, b): top('eve', 6); L = piles(5, at((0,-.02,0)), None, 1, 3, 5); [drop(o, w('हातात')-.1+i*.10, .22, .15) for i, o in enumerate(L)]; tag([('₹५०,०००', 1.2, WHITE), ('हातात उरतात', .6, GN)], .19, (0,.13,.175), GN, w('पन्नास')-.05, R0); camL([(a, (-.30,-.60,.34), (0,.02,.09)), (b, (.04,-.54,.27), (0,.02,.10))], 42, 5.6, (0,-.03,.06))
def s27(a, b): street('eve'); [fairy((x0,y0,3.5), (x0+4.4,y1,3.6), .45, 44, .016, 40) for x0, y0, y1 in ((-4.4,1.6,1.9),(0,1.9,1.6),(-4.4,-.4,-.1),(0,-.1,-.4))]; cam([(a, (-2.2,-3.5,1.15), (.15,.9,1.58)), (b, (-1.5,-3.1,1.20), (.05,.9,1.52))], 28, 2.4, (-.2,.4,1.2))
def s28(a, b): street('rain'); clock((-.18,.36,1.86), .15, [(a, 17.93), (w('सहा'), 18.0), (b, 18.01)]); drips(-1.05, 1.05, -.05 if 0 else .06, 2.12, 2.0, w('पाऊस')-.05, b, 40); cam([(a, (-.95,-1.2,1.80), (-.10,.45,1.76)), (w('पाऊस')-.1, (-1.1,-1.4,1.75), (-.08,.5,1.70)), (b, (-2.7,-3.2,1.35), (.2,1.0,1.50))], 30, 2.8, [(a, 1.75), (w('पाऊस')-.1, 2.0), (b, 4.6)])
def s29(a, b): e = top('rain', 5); patela(at((0,.05,0)), None, .20); drips(-1.0, 1.0, 1.52, 2.05, 1.6, a, b, 30, 2); tag(['पातेलं भरलेलंच'], .30, (0,.20,.27), RD, w('भरून')-.05, R0); camL([(a, (-.36,-.78,.50), (0,.05,.12)), (b, (.02,-.72,.42), (0,.05,.13))], 38, 5, (0,-.05,.13))
def s30(a, b):
    top('rain', 5, dress=0); area(at((-.3,-1.2,.30)), 4, '#fff3e2', 1.1, at((0,0,.10))); pot(at((.52,.28,0))); patela(at((-.50,.26,0))); N_ = 24
    for k, n in ((-1,40),(1,20)): [pplate(at((k*.095+.002*math.sin(i*2.1),.05+.002*math.cos(i*1.7),i*.0050))) for i in range(n)]
    tag(['नेहमी'], .12, (-.085,-.06,.05), AM, None, R0); tag(['अर्ध्यावर'], .125, (.085,-.06,.05), RD, w('अर्ध्यावर')-.05, R0); drips(-1.0, 1.0, 1.52, 2.05, 1.6, a, b, 26, 4); camL([(a, (.20,-.78,.34), (0,.03,.10)), (b, (-.02,-.74,.29), (0,.03,.10))], 40, 5.6, (0,-.03,.09))
def s31(a, b):
    top('rain', 5)
    for i, (tx, c, x) in enumerate((('भाडं','#d9b27a',-.092),('पगार','#c9a26a',.092))):
        def dr(d, Fn, im): d.rectangle((0,0,1000,560), fill=c); d.polygon([(0,0),(500,260),(1000,0)], fill='#b98f58'); d.text((500,400), tx, font=Fn(210), fill='#4a2a10', anchor='mm')
        paper('env%d' % i, (1000,560), dr, .165, .092, at((x,-.04+.03*i,.001)), (-.10,.12)[i], None, .003); tag([tx], .12, (x,.06,.085), RD, w(tx)-.05, R0)
    camL([(a, (-.20,-.60,.40), (0,.02,.04)), (b, (.04,-.58,.35), (0,.02,.05))], 42, 5.6, (0,-.03,.03))
def s32(a, b): top('rain', 5); L = piles(3, at((0,0,0)), None, 3, 4, 1); tag(['₹३०,०००?'], .20, (0,.12,.105), RD, w('तीस')-.05, R0); drips(-1.0, 1.0, 1.52, 2.05, 1.6, a, b, 24, 3); camL([(a, (.30,-.70,.40), (0,.02,.05)), (b, (.05,-.54,.27), (0,.02,.06))], 42, 5.6, (0,-.02,.03))
# ------------------------------------------------------------------ those who earn lakhs
def s33(a, b): top('sun', 4, dress=0); L = piles(100, at((0,-.10,0)), None, 5, 6, 10); tag([('लाखो', 1, WHITE)], .30, (0,.12,.38), GN, w('लाखो')-.05, R0); camL([(a, (-.20,-.62,.20), (0,.0,.12)), (b, (-.38,-1.02,.46), (0,.02,.17))], 38, 5, (0,-.12,.12))
def s34(a, b):
    top('eve', 6)
    for r in range(3):
        for c in range(7): x, y = -.27+.09*c, -.16+.085*r; k = r*7+c; p = filled(at((x,y,0)), k, None, k*1.3) if k < 13 else puri(at((x,y,.024)), (.2,.1,k), k, None, 1); vis(p, [(a-9, False), (a+.1+(k-6)*.33, True)]) if 6 <= k < 13 else None
    tag(['एकच गाडी?'], .20, (0,.14,.15), RD, w('एका')-.05, R0); camL([(a, (-.34,-.62,.40), (-.03,.0,.04)), (b, (.10,-.58,.34), (.0,.0,.05))], 40, 5.6, (0,-.08,.03))
def s35(a, b):
    sunny(); bazaar(lit=False)
    for i, (c, r, t) in enumerate((('#0f5f9e','#1f6fb5','#c9a227'),('#a3261c','#d98a1c','#1f6fb5'),('#1f6b3a','#b3352c','#e0c04a'),('#6a3a86','#2f7a4a','#d98a1c'))): thela(empty('t', (-.6+2.75*i,.9,0)), lamps=0, col=c, roof=r, trim=t, heapn=150)
    tag(['१ किचन', ('४ गाड्या', 1.2, GN)], .95, (-.55,-.25,2.0) if 0 else (1.2,-.15,1.58), GN, w('चार')-.05); cam([(a, (-3.0,-2.0,1.75), (2.0,1.3,1.35)), (b, (-2.6,-3.3,2.05), (2.0,1.1,1.35))], 26, 5.6, (.6,.5,1.2))
def s36(a, b):
    eve(.28); mesh('gr', [(-20,-10,0),(20,-10,0),(20,30,0),(-20,30,0)], [(0,1,2,3)], pbrm('leafy_grass', 1.6, None, 1, .8, .02, .9, .8), None, False); box('wt', (4.6,.95,.04), (0,.3,.80), clothm('#f1ead8', .3), None, .01); nx = 90; V = []; [V.extend([(-2.3+4.6*i/nx,-.18,.82),(-2.3+4.6*i/nx,-.20-.028*math.sin(i*.95)-.012*math.sin(i*2.3),.03)]) for i in range(nx+1)]; mesh('wc', V, [(2*i,2*i+2,2*i+3,2*i+1) for i in range(nx)], clothm('#a3182c', .3), None, True)
    for r in range(3):
        for c in range(9): plate((-1.36+c*.34,-.02+r*.30,.822), 6, empty('x', (0,0,0)), .135, c+r)
    for x in (-2.1,2.1): cyl('wp', (x,.9,0), (x,.9,3.1), .06, clothm('#f1ead8', .3), None, 20)
    for i in range(6): marigold((-2.1+.7*i,.9,3.0), (-1.4+.7*i,.9,3.0), .22, 12)
    [marigold((x,.84,3.0), (x,.84,1.1), 0, 34) for x in (-2.1,2.1)]; [drape((-3.2+.42*i,2.5,.30 if 0 else 4.1), .50, 4.0, ('#a3182c','#e0b45a','#f1e2c0')[i % 3], None, i) for i in range(17)]; [fairy((-3.2+.42*i,2.2,4.0), (-3.2+.42*i,2.2,.6), 0, 30, .013, 26) for i in range(17)]; area((0,1.0,3.6), 60, '#ffb870', 1.5, (0,2.5,1.5)); area((-1.2,-1.6,2.6), 40, '#ffd9a8', .9, (0,.2,.85)); area((1.8,-1.0,2.6), 20, '#ffb77a', .8, (0,.2,.85)); tag(['लग्नाची मोठी ऑर्डर'], .95, (0,.55,1.46), GN, w('मोठ्या')-.05); cam([(a, (-1.45,-1.55,1.55), (.05,.35,1.10)), (b, (-.70,-1.70,1.45), (.05,.35,1.12))], 30, 3.5, (-.1,.2,1.0))
# ------------------------------------------------------------------ the question
def s37(a, b): street('eve'); tag(['एकट्याची गाडी', ('बिझनेस नाही', 1.1, RD)], .86, (.0,.10,1.60), RD, w('बिझनेस')-.05); cam([(a, (-1.2,-3.6,1.15), (0,.9,1.42)), (b, (-.6,-3.1,1.25), (0,.9,1.42))], 30, 2.8, (0,.3,1.4))
def s38(a, b):
    street('eve'); c = empty('id', (-.30,.33,1.62))
    def dr(d, Fn, im): d.rounded_rectangle((0,0,999,1399), 60, fill='#f7f3e8'); d.rounded_rectangle((0,0,999,300), 60, fill='#0f3f7a'); d.rectangle((0,200,999,300), fill='#0f3f7a'); d.text((500,160), 'ओळखपत्र', font=Fn(170), fill='#fff', anchor='mm'); d.ellipse((370,370,630,630), fill='#c9c2ae'); d.ellipse((440,410,560,530), fill='#8a836f'); d.pieslice((400,520,600,720), 180, 360, fill='#8a836f'); [d.text((500,y), t, font=Fn(s), fill=k, anchor='mm') for y, t, s, k in ((740,'कर्मचारी: मी',130,'#1c1c20'),(900,'मालक: मीच',130,'#1c1c20'),(1090,'रोज १४ तास',160,'#b3201c'),(1290,'Tarun Udyojak',90,'#0f3f7a'))]
    pic(paint('idc', (1000,1400), dr), .20, .28, (0,-.004,-.20), (PI/2,0,0), c, 0, .25); box('ib', (.205,.004,.285), (0,0,-.20), simple('#e8e4da', .3), c, .001); [tube('ln', [(s*.03,-.002,-.06),(s*.05,0,.20),(0,0,.52)], .004, simple('#b3201c', .6), c, 1) for s in (-1,1)]
    for t in np.arange(a, b+.2, .2): c.rotation_euler = (0, .07*math.exp(-(t-a)*.5)*math.cos((t-a)*3.2), .10*math.exp(-(t-a)*.4)*math.sin((t-a)*2.4)); c.keyframe_insert('rotation_euler', frame=F(t))
    area((-.7,-.6,1.9), 6, '#ffe6c8', .4, (-.3,.33,1.45)); cam([(a, (-.72,-1.0,1.52), (-.24,.35,1.36)), (b, (-.42,-.62,1.46), (-.28,.35,1.36))], 34, 3.5, (-.30,.32,1.42))
def s39(a, b): top('eve', 6); plate((0,-.02,0), seed=3); camL([(a, (.16,-.34,.20), (0,.0,.05)), (b, (.08,-.31,.18), (0,.0,.05))], 40, 4, (0,-.07,.04))
def laptop(p):
    e = empty('lt', p); al = simple('#9da2a8', .32, .9, name='lal'); box('lb', (.36,.25,.014), (0,0,.008), al, e, .006); box('kb', (.31,.11,.002), (0,.045,.0155), simple('#17181b', .5), e, .001); [box('ky', (.018,.017,.003), (-.142+.0218*c,.004+.0205*r,.0170), simple('#26282d', .55, name='ky'), e, .002) for r in range(5) for c in range(14)]; box('tp', (.12,.07,.001), (0,-.07,.0155), simple('#8d9298', .25, .9), e, .001)
    q = empty('ls', (0,.125,.016), e, (-.30,0,0)); box('lc', (.36,.010,.24), (0,.005,.12), al, q, .005)
    def dr(d, Fn, im):
        d.rectangle((0,0,1500,1000), fill='#f4f6f8'); d.rectangle((0,0,1500,110), fill='#1f6b45'); d.text((40,58), 'पगार पत्रक', font=Fn(62), fill='#fff', anchor='lm'); q_ = R(3)
        for r in range(11): y = 130+r*78; d.line((0,y,1500,y), fill='#ccd3da', width=3); [d.rounded_rectangle((40+c*300,y+22,40+c*300+int(q_.uniform(90,220)),y+52), 8, fill='#8b97a5' if r else '#2b3a4a') for c in range(5)]
        for c in range(5): d.line((20+c*300,110,20+c*300,1000), fill='#ccd3da', width=3)
        d.rectangle((1220,130+78*6,1500,130+78*7), fill='#cfe8d8'); d.text((1360,130+78*6.5), '₹४०,०००', font=Fn(58), fill='#14502f', anchor='mm')
    pic(paint('salscr', (1500,1000), dr), .342, .222, (0,-.0008,.121), (PI/2,0,0), q, .75, .2)
def s40(a, b):
    sunny(5, (40,235), 1.3, '#fff0dc'); mesh('fl', [(-4,-4,0),(4,-4,0),(4,3,0),(-4,3,0)], [(0,1,2,3)], pbrm('large_floor_tiles_02', 2.4, None, 1, .3, .004, .7, 1.1), None, False); wl = plaster('painted_plaster_wall', 2.6, '#dfe3e2', .9, 1.25, .08); box('wl', (3.0,.1,3.2), (-2.6,2.2,1.6), wl, None, 0); box('wl2', (3.0,.1,3.2), (2.6,2.2,1.6), wl, None, 0); box('wl3', (2.2,.1,.9), (0,2.2,.45), wl, None, 0); box('wl4', (2.2,.1,.7), (0,2.2,2.85), wl, None, 0); [box('fr', (.05,.08,1.65), (x,2.2,1.7), simple('#3b3f44', .4, .6), None, .004) for x in (-1.15,0,1.15)]
    for i in range(9): building(-22+i*5, 4.8, 3+i % 3, WALLS['wycgp'[i % 5]](), i, y=16, ground=(('#7a6a55','','#777','#fff',''),), gh=3.3)
    d_ = model('metal_office_desk', None, (0,.4,0), 0, 1.0); C.view_layer.update(); z = max((o.matrix_world@Vector(c)).z for o in d_.children_recursive for c in o.bound_box); laptop((.06,.40,z)); model('potted_plant_04', None, (-.52,.55,z), 0, 1.2); bun((-.36,.18,z), .3); [bun((-.36+.004*i,.18,z+.0222*i), .3+.05*i) for i in range(1,4)]
    revolve('mg', [(.001,.0),(.036,.0),(.040,.006),(.040,.09),(.037,.09),(.036,.01),(.001,.008)], simple('#1f4f8a', .25, coat=.8), None, 40, (.48,.20,z), axis='Z'); area((-1.2,-1.4,2.2), 26, '#ffffff', 1.2, (0,.4,z)); tag(['ऑफिसचा पगार', ('₹४०,०००', 1.35, BL)], .52, (0,.72,z+.62), BL, w('चाळीस')-.05); cam([(a, (-1.05,-1.45,1.45), (.0,.45,z+.30)), (b, (-.55,-1.25,1.40), (0,.45,z+.32))], 34, 4, (-.05,.35,z+.1))
def s41(a, b): street('eve'); [fairy((x0,y0,3.6), (x0+4.4,y1,3.7), .4, 40, .015, 34) for x0, y0, y1 in ((-4.4,1.7,1.9),(0,1.9,1.7))]; tag(['स्वतःची गाडी', ('₹५०,०००', 1.35, GN)], .74, (.05,.10,1.60), GN, w('पन्नास')-.05); cam([(a, (-2.6,-2.9,1.15), (.15,1.0,1.46)), (w('गाडी?',), (-1.2,-3.0,1.25), (0,.95,1.40)), (b, (-.7,-3.4,1.30), (0,.95,1.36))], 29, 2.6, (-.1,.3,1.3))
# ------------------------------------------------------------------ driver
def make(name, fn=None):
    reset(); a, b = CUTS.get(name, (0, 2)); T0[0] = a; pe.T0[0] = a; NOW[0] = name; (fn or globals()[name])(a, b); setup(bounces=4); s = C.scene; s.cycles.denoising_prefilter = 'FAST'; s.cycles.denoising_quality = 'BALANCED'; s.cycles.adaptive_min_samples = 3; s.cycles.diffuse_bounces = 1; s.cycles.glossy_bounces = 1; s.cycles.max_bounces = 3; s.cycles.use_light_tree = False; s.cycles.sample_clamp_indirect = .7; s.cycles.sample_clamp_direct = 6; s.cycles.blur_glossy = 1.0; s.cycles.transparent_max_bounces = 16; s.frame_start = 1; s.camera.data.shift_y = -.05; s.camera.data.clip_start = .02; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 4)); return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True); EX = SJ['expo'].get(name, 0)
    if mode == 'still':
        sys.argv = sys.argv[:1]+sys.argv[1:]; import grade_r as GR; import cv2; w_, h_, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w_, h_, n; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'
        for i, x in enumerate(sys.argv[4].split(',')): t = a+(b-a)*float(x[1:]); t1 = time.time(); s.frame_set(int(round(F(t)))); p = out.replace('.png', f'_{i}'); s.render.filepath = p+'.exr'; bpy.ops.render.render(write_still=True); q = GR.finish(GR.rd(p+'.exr'), name, 10); cv2.imwrite(p+'.png', cv2.resize(q, (w_, h_), interpolation=cv2.INTER_AREA)[..., ::-1]); os.environ.get('KEEP') or os.remove(p+'.exr'); print(f'  {name} {t:.2f} {time.time()-t1:.1f}s', flush=True)
    else:
        w_, h_, n = [int(x) for x in sys.argv[4:7]]; s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w_, h_, n; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True; vl.pass_alpha_threshold = 0; im = s.render.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'DWAA' if name in FAST else 'ZIP'; W = sys.argv[7:]; s.frame_step = int(W[2]) if len(W) > 2 else (1 if name in FAST else 2); s.frame_start = int(W[0]) if W else 1; s.frame_end = int(W[1]) if W else int(math.ceil((b-a)*30))+2; s.render.use_persistent_data = True
        s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True)
        if name not in FAST and not W:      # real in-between frames while a sign pops in
            for f in sorted({q for t in POPS for q in range(int(F(t))-1, int(F(t+.40))+2) if q % 2 == 0 and 1 < q < s.frame_end}):
                p = f'{out}/{name}_{f:04d}.exr'
                if not os.path.exists(p): s.frame_set(f); s.render.filepath = p; bpy.ops.render.render(write_still=True)
        print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)

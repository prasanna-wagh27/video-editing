"""one function per shot. scenes.py <shot> still out.png '%.1,%.9' [w h spp] | render outdir w h spp [f0 f1 step]"""
import sys, time, os
from story import *
from wine import _B
os.environ['SHOTS'] = os.path.dirname(os.path.abspath(__file__))+'/shots.json'
FAST = set('h1 b4 b6 b8 c5 d2 d6 e4 f2 f5 f9 f10 k5 l3 l7'.split())     # every frame rendered: falling, sliding or flickering things
c0 = CT
def c_(x, y, z=0): return at((x,y,z), c0)
def look(a, b, p0, t0, p1, t1, lens=40, f=4, focus=None): return cam([(a, c_(*p0), c_(*t0)), (b, c_(*p1), c_(*t1))], lens, f, c_(*(focus or t1)))
def T(lines, w_, loc, col=AM, t=None, out=None): return tag(lines, w_, loc, col, t, c0, out=out)
def bt(k, x, y, rz=0.0): return bottle(k, c_(x,y), rz, None, True)
def rows_(n, nx=5, h=3, o=(0,0,0), seed=1, dy=.078, ny=2, more=0):
    """n bundles in counting order, piles h high"""
    q = R(seed); L = []; cs = sorted(((i,j) for j in range(ny) for i in range(nx)), key=lambda p: (p[1], abs(p[0]-(nx-1)/2)))
    for i in range(n): cx, cy = cs[i//h] if i//h < len(cs) else ((nx-1)/2, -1.3); L.append(bun(c_(o[0]+(cx-(nx-1)/2)*.166+q.normal(0,.003), o[1]+cy*dy+q.normal(0,.002), o[2]+(i % h)*.0222), q.normal(0,.035)))
    return L
# ------------------------------------------------------------------ hook
def h1(a, b):
    inside(); wrings(c0); L = rows_(30, 3, 5, (0,-.10,0)); [drop(o, a-.55+i*.05, .24, .15) for i, o in enumerate(L)]; bt('deccan', .46, .06, .2); T(['₹१५ लाख'], .27, (0,.05,.245), AM, w('पंधरा')-.05); look(a, b, (-.34,-1.02,.44), (.0,-.03,.12), (.05,-.95,.36), (.0,-.03,.13), 38, 5)
def h2(a, b):
    inside(deep=1); [block(10, 5, 15, c_((i-1)*1.62+.0,-.02,0), None, 3+i, dy=.072) for i in range(3)]; block(10, 5, 15, (0,-.75,0), None, 9); T(['₹१५ कोटी'], .62, (0,.0,.52), AM, w('पंधरा')-.05); look(a, b, (-1.15,-2.5,.95), (.0,0,.10), (-.5,-2.15,.78), (0,0,.15), 30, 8)
def h3(a, b): street2('sun', .0, shut=True); tag(['सरकारी परवाना', ('लागतोच', .8, AM)], 2.7, (0,4.6,1.75), AM, w('सरकारकडून')-.05); cam([(a, (-4.0,-3.6,1.5), (.1,5.2,2.2)), (b, (-2.4,-2.6,1.5), (.05,5.2,2.1))], 26, 6, (0,5,1.8))
def h4(a, b):
    inside(); licence(c_(0,.06,.245), (PI/2-.16,0,-.06)); [bun(c_(-.34+.01*i,-.05,.0222*i), .2+.05*i) for i in range(5)]; [bun(c_(.34,-.03+.004*i,.0222*i), -.25+.04*i) for i in range(5)]; T([('नवीन लायसन्स', .8), ('बंद', 1.25, RD)], .27, (.03,-.13,.21), RD, w('नाही')-.08); look(a, b, (.30,-1.05,.40), (0,0,.24), (.06,-.92,.34), (0,0,.235), 42, 4, (0,-.02,.25))
# ------------------------------------------------------------------ fifty years
def wallpic(key=14):
    wl = plaster('damaged_plaster', 1.9, '#cdbf9e', .8, 1.0, .5); mesh('w', [(-3,.0,-2),(3,.0,-2),(3,.0,3),(-3,.0,3)], [(0,1,2,3)], wl, None, False); w_ = D().worlds.new('w'); C.scene.world = w_; w_.use_nodes = True; bg = next(x for x in w_.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = srgb('#5a4a3c'); bg.inputs[1].default_value = .14
    area((-1.1,-1.0,1.3), key, '#ffdcae', .35, (0,0,0)); area((1.3,-1.2,-.2), key*.25, '#cfe0ff', .8, (0,0,0)); cyl('nl', (0,0,.262), (0,-.03,.268), .0035, rustm(.1), None, 10); [tube('st', [(s*.10,-.012,.21),(0,-.022,.264)], .0011, simple('#8a7a5c', .8), None, 1) for s in (-1,1)]
def b1(a, b): wallpic(); licence((0,-.016,0), (PI/2-.05,.025,0)); clock((.02,-.03,.50), .125, [(a, 1.0), (b, 30.0)]); tag(['५० वर्षं', ('नवीन परवाने बंद', .55, AM)], .27, (0,-.10,.20), AM, w('पन्नास')-.05); cam([(a, (-.42,-1.25,.20), (0,0,.23)), (b, (-.10,-1.10,.17), (0,0,.23))], 40, 4, (0,-.02,.1))
def b2(a, b): lockshut(); tag([('बंदी', 1.0, RD)], .22, (0,-.16,1.265), RD, w('बंदी')-.05); cam([(a, (-.42,-1.15,1.24), (0,-.05,1.13)), (b, (-.10,-.95,1.17), (0,-.05,1.135))], 42, 3.5, (0,-.09,1.02))
def b3(a, b): inside(stock=0, lit=True, key=5); [carton((-.9+.02*i,.85,.33*i), .1*i, None, 'GHAT 99') for i in range(2)]; billbook(c_(.35,-.12), .2); cam([(a, (-1.0,-1.9,1.6), (.15,1.6,1.45)), (b, (-.45,-1.6,1.55), (.2,1.6,1.45))], 27, 5.6, (0,1.8,1.4))
def b4(a, b):
    inside(back=True, deep=1); t = w('मंजुरीने')+.12
    def dr(d, Fn, im): oldpaper(im, (1000,1240), (242,234,214), 12); d.text((500,130), 'हस्तांतरण अर्ज', font=Fn(112), fill='#26221c', anchor='mm'); [d.line((90,y,910-(y % 3)*80,y), fill='#8d816a', width=6) for y in range(240,1120,62)]; d.text((500,1180), 'नमुना', font=Fn(44,'Anek-700.ttf'), fill='#9a8d72', anchor='mm')
    sheet('arj', (1000,1240), dr, .26, .322, c_(0,-.10,.001), .08, .005); inkpad(c_(.24,-.02), .3); pen(c_(-.22,-.14), .5); bun(c_(-.28,.08), .3); s_ = stamp(c_(.02,-.15,.16)); s_.scale = (1.7,)*3
    def mk(d, Fn, im): [d.ellipse((k,k,599-k,599-k), outline=(96,28,120,225), width=q) for k, q in ((12,16),(60,7))]; d.text((300,310), 'मंजूर', font=Fn(170), fill=(96,28,120,230), anchor='mm')
    m = pic(paint('mk_ok', (600,600), mk), .075, .075, c_(.02,-.15,.0065), (0,0,.2), None, 0, .8); vis(m, [(a-9, False), (t, True)])
    for tt, z, x in ((a, .17, .08), (t-.16, .15, .02), (t, .005, .02), (t+.13, .005, .02), (t+.38, .17, .10), (b+.1, .18, .13)): s_.location = c_(x,-.15,z); s_.keyframe_insert('location', frame=F(tt))
    look(a, b, (-.24,-.62,.42), (.0,-.11,.06), (-.06,-.56,.36), (.01,-.12,.05), 42, 4.5, (.02,-.16,.03))
def b5(a, b): wallpic(18); licence((0,-.016,0), (PI/2-.05,.025,0)); cam([(a, (-.30,-.62,.14), (-.02,0,.10)), (b, (.10,-.55,-.02), (.0,0,.03))], 42, 3.5, (0,-.02,.05))
def b6(a, b):
    inside(); t = w('हस्तांतरित'); e = licence(c_(0,-.05,.020), (.0,0,0), None, .24)
    for k in range(13): u = k/12; e.location = c_(-.17+.31*u*u*(3-2*u),-.06,.014); e.rotation_euler = (0,0,-.14+.24*u); e.keyframe_insert('location', frame=F(t-.1+.9*u)); e.keyframe_insert('rotation_euler', frame=F(t-.1+.9*u))
    T(['जुना मालक'], .24, (-.19,.17,.20), WH); T(['नवा मालक'], .24, (.19,.17,.20), AM, t+.35); look(a, b, (-.10,-1.02,.66), (0,.02,.05), (.05,-.97,.60), (0,.02,.05), 34, 5, (0,-.05,.05))
def air(mood='eve', cars_=6, tagz=None, a=0, b=3):
    street2(mood, wet=.5); backrows(); city(.4, 1); fleet(cars_, 5, a=a, b=b)
def b7(a, b): air(a=a, b=b); tag(['चांगलं शहर'], 6.6, (0,4.2,8.0), AM, w('चांगल्या')-.05); cam([(a, (-15,-21,15), (1.5,7,4.6)), (b, (-10,-20,13), (1,7,4.6))], 27, 16, (0,5,4))
def b8(a, b):
    inside(); licence(c_(0,.10,.245), (PI/2-.16,0,-.05)); L = rows_(18, 3, 6, (0,-.13,0)); [drop(o, a-.35+i*.06, .25, .15) for i, o in enumerate(L)]; bt('wine', .36, .08); wrings(c0); look(a, b, (.34,-1.12,.50), (0,0,.20), (.10,-1.08,.44), (0,0,.20), 40, 4.5, (0,-.05,.18))
def b9(a, b):
    inside(); block(5, 5, 20, c_(0,.06,0), None, 2); licence(c_(.0,-.215,.17), (PI/2-.12,0,.04), None, .24); T(['₹२.५ कोटी', ('फक्त लायसन्स', .55, AM)], .46, (0,-.02,.60), AM, w('अडीच')-.05); look(a, b, (-.55,-1.75,.75), (0,0,.31), (-.15,-1.68,.64), (0,0,.315), 36, 6, (0,-.2,.25))
# ------------------------------------------------------------------ before the first bottle
def c1(a, b): street2('sun', .0, stock=0, chill=False); cam([(a, (-2.6,-1.6,1.5), (.1,5.5,1.9)), (b, (-1.9,-.6,1.45), (.1,5.5,1.8))], 27, 6, (0,5.3,1.5))
def c2(a, b): street2('sun', .0, stock=0, chill=False, count=False); tag(['गाळ्याचं डिपॉझिट'], 3.3, (0,4.5,1.8), AM, w('डिपॉझिट')-.05); cam([(a, (3.1,-2.8,1.6), (.1,5.2,2.1)), (b, (2.2,-2.4,1.6), (.1,5.2,2.1))], 26, 6, (0,5,1.8))
def c3(a, b): inside(stock=0); cam([(a, (-1.15,.95,1.62), (-.35,2.4,1.62)), (b, (-.9,.95,1.62), (-.1,2.4,1.62))], 30, 4, (-.3,2.3,1.6))
def c4(a, b): inside(); cam([(a, (.95,.15,1.30), (1.62,1.9,1.22)), (b, (1.15,.35,1.30), (1.62,1.9,1.22))], 30, 4, (1.6,1.88,1.25))
def c5(a, b):
    inside(stock=0, chill=False); q = R(3); ks = [k for g in KR for k in g]; n = 0
    for j, z in enumerate((1.60,2.00)):
        for i in range(26): o = bottle(ks[(i//5+j*3) % 18], (-1.15+i*.092+q.normal(0,.002),2.36+q.normal(0,.004),z), q.normal(0,.12)); drop(o, a-.25+(i+j*9)*.045, .05, .10)
    [carton((-.55+.43*i,1.55,.33*j), .05*i-.03*j, None, ('GHAT 99','OLD DECCAN','SAHYA HILLS')[(i+j) % 3]) for i in range(3) for j in range(3-i % 2)]; cam([(a, (-.55,-.15,1.62), (-.05,2.3,1.38)), (b, (-.2,.0,1.60), (.0,2.3,1.38))], 28, 4, (0,2.2,1.6))
def c6(a, b): inside(); block(5, 2, 10, c_(0,-.12,0), None, 4); wrings(c0); T(['₹५० लाख', ('वेगळे', .6, AM)], .40, (0,.0,.37), AM, w('पन्नास')-.05); look(a, b, (.50,-1.75,.62), (0,0,.17), (.14,-1.55,.50), (0,0,.18), 36, 5, (0,-.15,.12))
def c7(a, b): inside(key=8); bt('deccan', 0, 0, .1); wrings(c0); coins(c_(.14,-.08), 5); area(c_(.35,.45,.35), 6, '#ffd9a0', .25, c_(0,0,.1)); T(['पहिली बाटली'], .17, (0,.05,.325), WH, w('पहिली')-.05); look(a, b, (-.24,-.78,.27), (0,0,.175), (.03,-.72,.23), (0,0,.178), 46, 4, (0,-.04,.12))
def pile3(chained=True):
    """Rs 3 crore: 600 bundles"""
    inside(); block(6, 5, 20, c_(0,.03,0), None, 2)
    if chained:
        for x in (-.315,.315): chain([c_(x,-.172,.0),c_(x,-.172,.22),c_(x,-.172,.455),c_(x,-.06,.458),c_(x,.16,.458)], None, .0055, .038)
        chain([c_(-.50,-.176,.27),c_(-.25,-.182,.25),c_(0,-.186,.24),c_(.25,-.182,.25),c_(.50,-.176,.27)], None, .0055, .038); padlock(c_(0,-.212,.165), 2.0); area(c_(-.25,-.9,.75), 2.2, '#ffe6c4', .35, c_(0,-.2,.2)); area(c_(.1,-1.35,-.30), 2.6, '#ffe2b4', 1.1, c_(0,-.2,.2))
def c8(a, b): pile3(); T(['₹३ कोटी', ('अडकले', .8, RD)], .46, (0,.0,.60), RD, w('तीन')-.05); look(a, b, (-.62,-1.80,.72), (0,-.05,.31), (-.16,-1.72,.58), (0,-.05,.315), 36, 6, (0,-.24,.1))
# ------------------------------------------------------------------ the busy shop
def d1(a, b): street2('eve', .8); fleet(3, 4, ((-.6,0),), a, b, 2.6, -9.5, 7.5); cam([(a, (-3.4,-7.4,3.3), (.1,5.2,2.0)), (b, (-2.6,-6.8,3.1), (.1,5.2,1.9))], 27, 5, (0,5,1.8))
def d2(a, b):
    inside(); g = galla(c_(0,.02,0), None, .04); q = R(4)
    for i in range(3): o = bun((-.085+.0*i,0,.008+.0222*i), .03*i, g); drop(o, a-.2+i*.18, .25, .16)
    for i in range(16): n = env.note_sheet(g, q.uniform(.05,.25)); n.location = (.105+q.normal(0,.004),q.normal(0,.01),.010+.002*i); n.rotation_euler = (q.normal(0,.06),q.normal(0,.06),PI/2+q.normal(0,.12)); n.scale = (1,.9,1); drop(n, a+.15+i*.05, .25, .16)
    T(['₹१.५ लाख', ('रोजचा गल्ला', .6, AM)], .27, (0,.17,.36), AM, w('दीड')-.05); look(a, b, (-.26,-.86,.56), (0,.05,.18), (.04,-.80,.48), (0,.05,.185), 40, 5, (0,0,.1))
def d3(a, b):
    wallpic(); e, cell = calendar((0,-.012,0), .46); [pentick(e, cell(i+1), t, .026) for i, t in enumerate(np.linspace(a+.02, w('दिवसांत')+.2, 30))]; cam([(a, (-.30,-1.28,.06), (0,0,-.05)), (b, (.06,-1.16,.03), (0,0,-.05))], 40, 5, (0,-.01,0))
def d4(a, b): inside(); block(5, 2, 9, c_(0,-.12,0), None, 6); wrings(c0); bt('konkan', .47, .02); T(['₹४५ लाख', ('महिन्याचा धंदा', .55, AM)], .40, (0,.0,.35), AM, w('पंचेचाळीस')-.05); look(a, b, (-.46,-1.65,.60), (0,0,.17), (-.05,-1.5,.48), (0,0,.18), 36, 5, (0,-.15,.1))
def d5(a, b): street2('eve', .8); crate((-1.1,-.35,0), .3, None, 1.0, 2); cam([(a, (1.7,-2.0,1.62), (-.05,5.2,1.75)), (b, (.9,-1.3,1.62), (-.05,5.2,1.7))], 30, 4, (0,5.2,1.6))
def d6(a, b): inside(); counter_machine(c_(0,.02,0), a, b); [bun(c_(.32+.16*(i % 2),-.10,.0222*(i//2)), .1*math.sin(i*2)) for i in range(6)]; [bun(c_(-.34,-.08,.0222*i), .2+.07*i) for i in range(4)]; look(a, b, (-.34,-.88,.48), (0,.0,.155), (.02,-.80,.40), (0,.0,.155), 40, 5, (0,-.05,.15))
# ------------------------------------------------------------------ the margin
def hero5(x=.135, ks=('vodka','deccan','wine','konkan','brandy')): [bt(k, (i-(len(ks)-1)/2)*x, .03+.02*(i % 2), .12*math.sin(i*2.4)) for i, k in enumerate(ks)]; wrings(c0); area(c_(.1,.55,.5), 7, '#ffd9a0', .4, c_(0,0,.1))
def e1(a, b): inside(); hero5(.15, ('black','vodka','deccan','wine')); look(a, b, (-.50,-.42,.17), (-.10,.05,.15), (.16,-.44,.17), (.14,.05,.15), 34, 3.5, (.05,.02,.15))
def e2(a, b): inside(); hero5(.108); look(a, b, (.22,-1.00,.30), (0,0,.15), (-.06,-.94,.26), (0,0,.15), 40, 4.5, (0,.0,.15))
def e3(a, b): inside(); L = rows_(10, 3, 3, (0,-.13,0), ny=1, more=1); bt('deccan', -.13, .12); bt('wine', .0, .14); bt('konkan', .13, .12); T([('सरासरी मार्जिन', .62), ('१०%', 1.3, AM)], .27, (0,.06,.40), AM, w('दहा')-.05); look(a, b, (.38,-1.22,.52), (0,0,.165), (.06,-1.18,.44), (0,0,.165), 38, 5, (0,-.05,.15))
def e4(a, b):
    inside(); L = block(5, 3, 6, c_(0,-.08,0), None, 6, upto=90); t = w('विक्रीमधून')-.15; [slide(o, t+.012*i, (1.5,-.1,0), .55) for i, o in enumerate(L[::-1][:81])]; e = T(['₹४५ लाख', ('विक्री', .6, AM)], .38, (0,.08,.30), AM); look(a, b, (-.44,-1.62,.58), (0,0,.14), (-.10,-1.48,.48), (0,0,.15), 36, 5, (0,-.15,.05))
def e5(a, b): inside(); rows_(9, 3, 3, (0,-.12,0), ny=1); wrings(c0); bt('gin', -.38, .05); T([('ग्रॉस प्रॉफिट', .6, GN), '₹४.५ लाख'], .32, (0,.03,.25), GN, w('साडेचार')-.05); look(a, b, (.34,-1.02,.44), (0,-.02,.13), (.04,-.95,.36), (0,-.02,.135), 38, 5, (0,-.12,.05))
# ------------------------------------------------------------------ costs
def f1(a, b): inside(); rows_(9, 3, 3, (-.02,-.02,0), ny=1); calc(c_(.27,-.15), -.3); billbook(c_(-.24,-.17), .2); pen(c_(-.12,-.18), -.5); coins(c_(.1,-.19), 6); look(a, b, (-.20,-.84,.66), (0,-.06,.05), (.06,-.78,.58), (.01,-.07,.05), 36, 5, (0,-.1,.03))
def cut(a, b, n0, n1, t, lab, amt, m0, m1, fl=1, nx=3, h=3, half=0):
    """profit on the counter; bundles leave it as a cost is named"""
    inside(); L = rows_(n0, nx, h, (0,-.12,0), ny=2); [slide(o, t+.06*i, (fl*.95,-.1,0), .5) for i, o in enumerate(L[::-1][:n0-n1])]
    if half: [(lambda n: (setattr(n, 'location', c_(-.02+.004*math.sin(i*2),-.200,.004+.0004*i)), setattr(n, 'rotation_euler', (0,0,.1*math.sin(i*3))), i >= half[1] and slide(n, t+.006*i, (fl*.95,-.1,0), .5)))(env.note_sheet(None, .05)) for i in range(half[0])]
    wrings(c0); e = T([(m0, 1.0)], .25, (0,.10,.375), AM); vis(e, [(a-9, True), (t+.25, False)]); T([(m1, 1.0)], .25, (0,.10,.375), GN, t+.25); T([(lab, .62), (amt, 1.0, RD)], .29, (0,.0,.20), RD, t-.05); look(a, b, (-.32*fl,-1.12,.50), (0,-.02,.17), (-.04*fl,-1.06,.42), (0,-.02,.175), 38, 5, (0,-.1,.1))
def f2(a, b): cut(a, b, 9, 7, w('एक'), 'गाळ्याचं भाडं', '− ₹१ लाख', '₹४.५ लाख', '₹३.५ लाख')
def f3(a, b): inside(); envelope(c_(-.05,-.13), .10); envelope(c_(.05,.03), -.12, 'पगार '); pen(c_(.20,-.16), .8); coins(c_(-.20,-.18), 5); look(a, b, (.22,-.62,.42), (.02,-.06,.02), (.02,-.56,.36), (.02,-.07,.02), 40, 5, (0,-.1,.01))
def f4(a, b): inside(lit=False, key=.8); clock((1.50,2.50,2.36), .15, [(a, 2.0), (b, 14.0)]); [light('AREA', (1.60+x,1.97,1.72), 14, '#e4f1ff', .5, (1.60+x,2.2,.8)) for x in (-.31,.31)]; area((1.3,1.2,2.5), 5, '#ffe2bd', .3, (1.50,2.5,2.34)); [box('glw', (.012,.012,1.6), (1.60+x,1.96,1.0), quiet(emis('#e9f4ff', 10)), None, .003) for x in (-.59,-.03,.03,.59)]; cam([(a, (.75,-.75,1.60), (1.42,2.0,1.58)), (b, (.92,-.55,1.58), (1.45,2.0,1.58))], 28, 5, (1.5,2.0,1.6))
def f5(a, b): cut(a, b, 7, 5, w('एक'), 'पगार + लाईट बिल', '− ₹१ लाख', '₹३.५ लाख', '₹२.५ लाख', -1)
def f6(a, b): air(a=a, b=b); tag(['लोकसंख्या', ('५ ते १० लाख', .9, AM)], 7.6, (1.5,4.2,8.6), AM, w('पाच')); cam([(a, (17,-24,17), (2,9,5.2)), (b, (11,-23,15), (1.5,9,5.2))], 27, 16, (0,6,4))
def f7(a, b): inside(); challan(c_(0,-.08,.001), .08); inkpad(c_(.25,.04), .2); s_ = stamp(c_(.22,-.13)); s_.scale = (1.6,)*3; pen(c_(-.21,-.14), .3); look(a, b, (-.22,-.66,.56), (.01,-.07,.02), (.0,-.58,.50), (.01,-.08,.02), 40, 5, (0,-.1,.01))
def f8(a, b): inside(); rows_(26, 4, 4, (0,-.14,0)); licence(c_(.0,.16,.23), (PI/2-.14,0,0), None, .22); T(['₹१३ लाख', ('दरवर्षी', .6, RD)], .33, (0,-.03,.235), RD, w('तेरा')-.05); look(a, b, (.44,-1.30,.54), (0,0,.17), (.08,-1.22,.44), (0,0,.175), 38, 5, (0,-.1,.12))
def f9(a, b): cut(a, b, 5, 3, w('एक'), 'रिन्यूअल फी', '− ₹१.०८ लाख', '₹२.५ लाख', '₹१.४२ लाख')
def f10(a, b): cut(a, b, 2, 2, w('पंचवीस'), 'इतर खर्च', '− ₹२५,०००', '₹१.४२ लाख', '₹१.१७ लाख', -1, 3, 3, (84,34))
def g1(a, b): inside(); ledger(c_(0,-.05,0), .05, (('भाडं','१,००,०००'),('पगार + लाईट','१,००,०००'),('रिन्यूअल','१,०८,०००'),('इतर','२५,०००')), '३,३३,०००'); pen(c_(.19,-.14), .4); calc(c_(-.25,-.06), .2); T(['− ₹३.३३ लाख'], .27, (.0,.17,.20), RD, w('तीन')-.05); look(a, b, (-.16,-.74,.68), (0,-.02,.06), (.03,-.68,.62), (0,-.02,.06), 38, 5, (0,-.05,.01))
def g2(a, b): pile3(); look(a, b, (1.05,-1.15,.62), (.06,-.05,.20), (.55,-1.35,.55), (.03,-.05,.20), 36, 5, (0,-.24,.1))
def g3(a, b): inside(); desk(c0); [bun(c_(-.06+.166*(i % 2),-.12,.0222*(i//2)), .05*math.sin(i*2.7)) for i in range(5)]; tag(['₹४५ लाख', ('महिन्याची विक्री', .55, AM)], .62, (.02,.9,1.78), AM, w('पंचेचाळीस')-.05); cam([(a, (-.60,-1.75,1.85), (.1,1.0,1.36)), (b, (-.22,-1.5,1.76), (.1,1.0,1.36))], 28, 5.6, (0,.8,1.3))
def g4(a, b): inside(); galla(c_(0,.02,0), None, -.05); coins(c_(.0,.02,.006), 7); coins(c_(.22,-.16), 4); wrings(c0); look(a, b, (.30,-.78,.54), (0,.03,.08), (.02,-.66,.48), (0,.03,.07), 40, 4.5, (0,-.02,.05))
def left(o=(0,-.12,0)):
    """Rs 1.17 lakh to scale: two bundles and 34 loose notes"""
    bun(c_(o[0]-.085,o[1],0), .05); bun(c_(o[0]-.083,o[1]+.002,.0222), -.03)
    for i in range(34): n = env.note_sheet(None, .05); n.location = c_(o[0]+.095+.003*math.sin(i*2.2),o[1]+.003*math.cos(i*1.7),.004+.0007*i); n.rotation_euler = (0,0,.10*math.sin(i*3.1)-.05)
def g5(a, b): inside(); left(); wrings(c0); coins(c_(.24,-.10), 4); T(['₹१,१७,०००', ('टॅक्सआधी', .6, GN)], .34, (0,.03,.20), GN, w('एक')-.05); look(a, b, (-.32,-.92,.44), (0,-.03,.105), (-.02,-.80,.34), (0,-.03,.11), 40, 5, (0,-.1,.04))
# ------------------------------------------------------------------ the FD instead
def i1(a, b): pile3(False); T(['₹३ कोटी'], .44, (0,.0,.57), BL, w('तीन')-.05); look(a, b, (.72,-1.75,.70), (0,-.05,.30), (.22,-1.86,.62), (.01,-.05,.30), 36, 6, (0,-.2,.15))
def i2(a, b): inside(); fdpaper(c_(0,-.08,.002), .05); pen(c_(.20,-.10), .25); [bun(c_(-.14+.166*i,.10,.0222*j), .04*math.sin(i+j)) for i in range(3) for j in range(3)]; T([('बँक एफडी', .7), ('७%', 1.3, BL)], .22, (0,.06,.24), BL, w('सात')-.05); look(a, b, (-.26,-.84,.58), (0,-.01,.09), (.0,-.76,.52), (0,-.01,.09), 40, 5, (0,-.06,.03))
def home():
    for x_, w_, k_, sd in ((-8.6,7.5,'w',4),(-1.0,7,'y',6),(6.1,7,'g',7)): building(x_, w_, 5, WALLS[k_](), sd, 15, (), (), True).location.z = -9
    sunny(4.2, (32,232), .9, '#ffe2b8'); wl = plaster('painted_plaster_wall', 2.6, '#c9d3c4', .9, 1.1, .15); box('w1', (2.2,.1,3), (-1.85,1.9,1.5), wl, None, 0); box('w2', (2.2,.1,3), (1.95,1.9,1.5), wl, None, 0); box('w3', (1.6,.1,1.0), (.05,1.9,.5), wl, None, 0); box('w4', (1.6,.1,.7), (.05,1.9,2.65), wl, None, 0); window(.05, 1.92, 1.65, 1.5, 1.25, 1) if 0 else None; fr = paintm('#6e4a2c', wear=.5, size=.6); [box('f', s, l, fr, None, .004) for s, l in (((1.6,.09,.06),(.05,1.86,1.03)),((1.6,.09,.06),(.05,1.86,2.27)),((.06,.09,1.3),(-.72,1.86,1.65)),((.06,.09,1.3),(.82,1.86,1.65)),((.04,.06,1.3),(.05,1.87,1.65)))]; drape((-.62,1.80,2.32), .42, 1.35, '#c98a4a', None, 1); drape((.72,1.80,2.32), .42, 1.35, '#c98a4a', None, 3)
    mesh('fl', [(-4,-4,0),(4,-4,0),(4,3,0),(-4,3,0)], [(0,1,2,3)], pbrm('terrazzo_tiles', 1.6, None, 1, .2, .002, .8, 1.0), None, False); tp = veneer('teak_veneer', 1.1, '#b98a60', .3, .95, .9); box('t', (1.3,.75,.035), (0,0,.9625), tp, None, .008, seg=3); [box('l', (.055,.055,.94), (x,y,.47), tp, None, .005) for x in (-.58,.58) for y in (-.31,.31)]; model('potted_plant_04', None, (1.15,1.3,0), .3, 2.2); model('dining_chair_02', None, (-.55,.75,0), .4, 1.0); area((-1.2,-1.5,2.3), 16, '#fff0dc', 1.2, c0); area((.2,1.5,1.9), 18, '#ffe9c8', 1.0, c0)
def i3(a, b): home(); cup(c_(.10,-.10)); cup(c_(-.26,.06)); fdpaper(c_(-.16,-.17,.002), .25, .22); model('binder_notebook', None, c_(.38,.06), -.3, 1.0); look(a, b, (.34,-1.05,.46), (0,.06,.14), (.08,-.98,.42), (0,.06,.14), 32, 4, (.05,-.1,.05))
def i4(a, b): home(); [bun(c_(-.0+.004*math.sin(i),-.10,.0222*i), .06*math.sin(i*2)) for i in range(3)]; [(lambda n: (setattr(n,'location',c_(.17,-.10,.004+.0007*i)), setattr(n,'rotation_euler',(0,0,.1*math.sin(i*3)))))(env.note_sheet(None,.05)) for i in range(50)]; cup(c_(-.22,-.06)); T(['₹१.७५ लाख', ('घरबसल्या व्याज', .58, BL)], .36, (0,.05,.235), BL, w('पावणेदोन')-.05); look(a, b, (-.34,-1.02,.46), (0,0,.12), (-.05,-.92,.38), (0,0,.125), 38, 5, (0,-.1,.05))
def j1(a, b): inside(); [block(10, 5, 9, c_((i-.5)*1.62,-.02,0), None, 3+i, dy=.072) for i in range(2)]; look(a, b, (-.9,-1.15,.55), (-.05,-.02,.14), (.35,-1.25,.50), (.1,-.02,.14), 32, 5, (0,-.2,.12))
def j2(a, b): street2('eve', .8); tag([('का?', 1.0, AM)], 1.15, (0,4.2,1.85), AM, w('का')-.05); cam([(a, (-1.2,-3.4,.55), (.05,5.2,2.15)), (b, (-.5,-2.2,.60), (.05,5.2,2.05))], 25, 5, (0,4.9,1.8))
# ------------------------------------------------------------------ reason one: the licence itself
def k1(a, b): wallpic(20); licence((0,-.016,0), (PI/2-.05,.025,0)); tag([('कारण १', .6, AM), 'लायसन्सची किंमत'], .36, (0,-.14,-.09), AM, w('लायसन्सची')-.05); cam([(a, (.45,-1.12,.10), (0,0,.02)), (b, (.08,-1.0,.05), (0,0,.01))], 40, 4, (0,-.03,.0))
def k2(a, b): lockshut(); cam([(a, (.48,-.72,1.00), (.02,-.06,1.045)), (b, (.18,-.66,1.03), (.0,-.06,1.025))], 46, 3.2, (0,-.1,1.0))
def k3(a, b):
    inside(); licence(c_(0,.10,.245), (PI/2-.16,0,0)); t = np.linspace(a+.05, w('मागणी')+.25, 6)
    for k, (x, y) in enumerate(((-.30,-.08),(.30,-.08),(-.20,-.19),(.20,-.19),(-.42,.03),(.42,.03))): [drop(bun(c_(x+.003*math.sin(i),y,.0222*i), .2*math.sin(k*2)+.03*i), t[k]+.03*i, .2, .14) for i in range(4)]
    T(['मोठी मागणी'], .27, (0,-.06,.16), AM, w('मागणी')-.05); look(a, b, (-.36,-1.28,.58), (0,0,.19), (-.04,-1.2,.50), (0,0,.19), 38, 5, (0,0,.2))
def k4(a, b): inside(); left((0,-.16,0)); bt('deccan', -.13, .04); bt('wine', .0, .06); bt('vodka', .13, .04); look(a, b, (.34,-.98,.44), (0,-.02,.12), (.06,-.92,.37), (0,-.02,.125), 40, 4.5, (0,-.08,.1))
def k5(a, b):
    inside(); licence(c_(-.0,.17,.33), (PI/2-.12,0,0)); H_ = (2,4,7,11); t = np.linspace(a+.1, w('वाढू')+.25, sum(H_)); n = 0
    for k, h in enumerate(H_):
        for i in range(h): drop(bun(c_(-.255+.170*k+.002*math.sin(i*2),-.15,.0222*i), .03*math.sin(i*3+k)), t[n], .18, .13); n += 1
    T([('लायसन्सची किंमत', .62), ('वाढू शकते', 1.0, GN)], .30, (-.11,-.05,.225), GN, w('वाढू')-.1); look(a, b, (-.40,-1.38,.56), (0,0,.20), (-.08,-1.3,.47), (0,0,.205), 38, 5, (0,-.1,.15))
# ------------------------------------------------------------------ reason two: location
def l1(a, b): air(a=a, b=b); tag([('कारण २', .6, AM), 'लोकेशन'], 5.6, (0,4.0,7.7), AM, w('लोकेशन')-.05); cam([(a, (-7,-24,19), (.5,7,4.8)), (b, (-3,-17,9.5), (.2,6,4.2))], 27, 14, (0,5,3))
def l2(a, b): street2('eve', .85); fleet(6, 8, ((.4,0),(-2.4,PI),(-5.0,0)), a, b, 1.6, -13, 5.3); [fairy((x0,y0,4.1), (x0+5.2,y1,4.2), .45, 40, .018, 30) for x0, y0, y1 in ((-5.4,1.9,1.7),(-.2,1.7,1.9))]; cam([(a, (-5.4,-12.2,6.6), (.3,4.0,1.5)), (b, (-3.8,-11.4,6.0), (.2,4.0,1.5))], 28, 7, (0,4,1.8))
def l3(a, b):
    inside(); L = rows_(8, 3, 3, (0,-.12,0), ny=1); t = w('चार'); [drop(o, t-.25+.07*i, .24, .15) for i, o in enumerate(L[3:])]; e = T(['₹१.५ लाख', ('रोज', .6, AM)], .27, (0,.03,.25), AM, w('दीड')-.05); vis(e, [(a-9, True), (t-.06, False)]); T(['₹४ लाख', ('रोज', .6, GN)], .30, (0,.03,.25), GN, t-.05); wrings(c0); bt('konkan', .36, .05); look(a, b, (-.34,-1.06,.46), (0,-.02,.13), (-.04,-.98,.38), (0,-.02,.135), 38, 5, (0,-.12,.05))
def l4(a, b): inside(); block(6, 4, 10, c_(0,-.08,0), None, 7); T(['₹१.२० कोटी', ('महिन्याची विक्री', .55, AM)], .44, (0,.0,.37), AM, w('एक')-.05); look(a, b, (-.62,-1.72,.62), (0,-.03,.185), (-.16,-1.80,.54), (.01,-.03,.19), 36, 6, (0,-.2,.1))
def l5(a, b): inside(); hero5(.15, ('black','gin','brandy')); T([('मार्जिन तेच', .62), ('१०%', 1.3, AM)], .25, (0,.10,.42), AM, w('दहा')-.05); look(a, b, (.30,-1.05,.36), (0,0,.20), (.04,-.98,.30), (0,0,.205), 40, 4.5, (0,0,.15))
def l6(a, b): inside(); rows_(24, 3, 4, (0,-.13,0)); wrings(c0); T([('ग्रॉस प्रॉफिट', .6, GN), '₹१२ लाख'], .34, (0,.07,.25), GN, w('बारा')-.05); look(a, b, (-.40,-1.22,.50), (0,-.02,.13), (-.05,-1.14,.40), (0,-.02,.135), 38, 5, (0,-.12,.05))
def l7(a, b): cut(a, b, 24, 16, w('चार'), 'वाढलेले खर्च', '− ₹४ लाख', '₹१२ लाख', '₹८ लाख', 1, 3, 4)
def l8(a, b): inside(); rows_(16, 3, 4, (0,-.14,0)); wrings(c0); bt('deccan', .36, .05); T(['₹८ लाख', ('महिन्याला उरतात', .58, GN)], .36, (0,.06,.26), GN, w('आठ')-.05); look(a, b, (.36,-1.10,.48), (0,-.02,.135), (.03,-.98,.38), (0,-.02,.14), 38, 5, (0,-.12,.05))
# ------------------------------------------------------------------ same money, two shops
def m1(a, b): pile3(False); T([('दोन्हीकडे तेच', .6), '₹३ कोटी'], .46, (0,.0,.60), WH, w('तीन')-.05); look(a, b, (-.80,-1.62,.66), (0,-.05,.31), (-.35,-1.70,.60), (0,-.05,.31), 36, 6, (0,-.2,.15))
def two(a, b, big):
    """28 bundles against 192, same bundles"""
    inside(); block(2, 2, 7, c_(-.33,-.10,0), None, 3); T([('साधं ठिकाण', .66), '₹१४ लाख'], .28, (-.32,-.02,.28), AM, w('चौदा')-.05 if not big else None)
    if big: block(3, 4, 16, c_(.21,-.06,0), None, 5); T([('गर्दीचा चौक', .66), ('₹९६ लाख', 1.0, GN)], .36, (.20,-.02,.50), GN, w('शहाण्णव')-.05)
def m2(a, b): two(a, b, False); look(a, b, (-.02,-1.18,.50), (-.28,-.03,.15), (-.22,-1.12,.42), (-.30,-.03,.155), 38, 5, (-.46,-.15,.1))
def m3(a, b): two(a, b, True); look(a, b, (-.50,-1.72,.62), (.0,-.02,.27), (-.06,-1.84,.54), (.02,-.02,.275), 36, 6, (0,-.15,.2))
# ------------------------------------------------------------------ question
def n1(a, b): wallpic(18); licence((0,-.016,0), (PI/2-.05,.025,0)); cam([(a, (-.38,-1.02,-.02), (0,0,.02)), (b, (-.08,-.92,.03), (0,0,.02))], 40, 4, (0,-.02,.03))
def n2(a, b): inside(); licence(c_(0,.07,.245), (PI/2-.16,0,0)); T([('आजचा भाव', .6), ('₹ ?', 1.5, AM)], .22, (0,-.08,.19), AM, w('भाव')-.05); [bun(c_(s*.30,-.07,.0222*i), .15*s+.03*i) for s in (-1,1) for i in range(5)]; look(a, b, (.30,-1.10,.46), (0,0,.21), (.04,-1.02,.40), (0,0,.21), 40, 4.5, (0,-.02,.2))
def n3(a, b): street2('eve', .85); cam([(a, (-2.2,-3.0,1.35), (.05,5.2,2.1)), (b, (-.6,-4.6,1.5), (0,5.2,2.2))], 26, 5, (0,5,1.8))
def make(name, fn=None):
    reset(); a, b = CUTS.get(name, (0, 2)); T0[0] = a; pe.T0[0] = a; NOW[0] = name; (fn or globals()[name])(a, b); setup(bounces=4); s = C.scene; cy = s.cycles; cy.denoising_prefilter = 'FAST'; cy.denoising_quality = 'BALANCED'; cy.adaptive_min_samples = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 2; cy.max_bounces = 3; cy.use_light_tree = False; cy.sample_clamp_indirect = .9; cy.sample_clamp_direct = 6; cy.blur_glossy = 1.0; cy.transparent_max_bounces = 16; s.frame_start = 1; s.camera.data.shift_y = -.05; s.camera.data.clip_start = .02; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 4))
    if any(k[0] == 'bm' and k[2] for k in _B if isinstance(k, tuple) and len(k) > 2): cy.transmission_bounces = 10; cy.max_bounces = 10; cy.glossy_bounces = 3      # real glass on screen
    return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True); EX = SJ.get('expo', {}).get(name, 0)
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

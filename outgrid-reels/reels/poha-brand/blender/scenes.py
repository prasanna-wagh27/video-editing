"""35 shots of the poha-brand reel. Cues are word times from shots.json (see ../timing.py), so a new voiceover re-times the animation by itself.
usage: python3 scenes.py <shot> still <out.png> <frac,frac..> [w h spp] | python3 scenes.py <shot> render <outdir> [w h spp] [f0 f1 [step]]"""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
SJ = json.load(open(HERE+'/shots.json')); CUTS = {k: tuple(v) for k, v in SJ['cuts'].items()}; NOW = ['s01']
FULL = {'s01', 's14'}   # flying poha: every frame rendered; elsewhere every 2nd plus the frames where something moves fast (quick()), grade.py rebuilds the rest from motion vectors
def w(txt, end=False):
    """start (or end) second of the first word of this shot that contains txt"""
    for t, a, e, s in SJ['words']:
        if s == NOW[0] and txt in t: return e if end else a
    raise KeyError((NOW[0], txt))
def walls(z=0, c='#5a4a63', c2='#8a7486'): mesh('fl', [(-14,-14,z),(14,-14,z),(14,14,z),(-14,14,z)], [(0,1,2,3)], oxide(c, c2, .34), smooth=False)
def street(mood='dawn', sun=True):
    """dawn street for the full-size kiosk"""
    studio(mood, table=False, back=False, k=1.0); skyg(*{'day': ('#ffe3bd','#a9c4ee','#4f7fd0')}.get(mood, ('#ff9c5c','#8a5a9a','#1f2f7a'))); mesh('fl', [(-14,-14,0),(14,-14,0),(14,14,0),(-14,14,0)], [(0,1,2,3)], textured('paving-color.jpg', 'paving-normal.jpg', .42, .55, '#8f86a0', .8, 'FLAT', .8), smooth=False)
    r = np.random.default_rng(5); x = -9.0
    while x < 9: ww = r.uniform(1.6, 2.8); h = r.uniform(3.2, 6.5); c = ('#2b3a86','#a85a35','#3b3570','#c98a3a','#50406e')[int(r.integers(5))]; box('bl', (ww,1.2,h), (x+ww/2,6.5+r.uniform(0,1.5),h/2), simple(c, .85, name='bl'+c), None, 0); [box('wn', (.42,.02,.55), (x+ww*(i+.5)/3,5.86,zz), emis('#ffc878', 2.2 if r.uniform() < .55 else .15), None, 0) for i in range(3) for zz in np.arange(1.2, h-.4, 1.1)]; x += ww+r.uniform(.05,.3)
    for i in range(16): _orb((r.uniform(-4,4), r.uniform(3.2,5), r.uniform(.8,3.8)), r.uniform(.04,.08), ('#ffb347','#ffd79a','#ff8f3f')[i % 3], 9)
    area((1.8,-4.2,3.4), 330, '#ffe9d0', 2.0, (0,0,1.3)); area((-3.0,-3.6,2.4), 190, '#b9c8ff', 2.2, (0,0,1.2)); area((0,-.2,2.55), 60, '#ffd9a0', 1.2, (0,.5,1.0)); return kiosk
_orb = kit._orb
def book(loc=(0,0,0), rot=0, s=1.0):
    """open sketchbook lying on the table"""
    e = empty('book', loc, None, (0,0,rot)); e.scale = (s,)*3; box('cv', (.62,.42,.008), (0,0,.004), simple(INDIGO, .5, name='bkc'), e, .003); P = pcoat('#fbf4e4', .7)
    for sx in (-1, 1): V = [(sx*(.004+.292*u), y, .010+.018*math.sin(PI*min(1, u*1.25+.0))**.8*(1-u*.55)) for u in np.linspace(0, 1, 12) for y in (-.198, .198)]; mesh('pg', V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(11)], P, e, True)
    decal(note('bkwm', [('Tarun Udyojak', 60, '#8791b8')], (560, 100), font='Kalam-Bold.ttf'), .13, .023, (.20,-.180,.0175), (0,0,0), e); return e
def cart(parent=None):
    """plain street handcart, real size, about 1.5 m wide"""
    e = parent or empty('cart'); wd = walnut('#7a5a3a', 1.6); bl = simple('#5d7f86', .7, name='cartb'); box('b', (1.5,.80,.07), (0,0,.86), wd, e, .006); [box('s', (1.5,.02,.26), (0,y,.70), bl, e, .004) for y in (-.39,.39)]; [box('s', (.02,.78,.26), (x,0,.70), bl, e, .004) for x in (-.74,.74)]
    for x in (-.52,.52):
        for y in (-.43,.43):
            revolve('wh', [(.27,-.02),(.30,-.02),(.30,.02),(.27,.02),(.27,-.02)], iron(), e, 36, (x,y,.30)); [cyl('sp', (x,y,.30), (x+.27*math.cos(a), y, .30+.27*math.sin(a)), .010, iron(), e, 8) for a in np.linspace(0, 2*PI, 8, endpoint=False)]
    for x in (-.70,.70):
        for y in (-.36,.36): box('p', (.035,.035,1.15), (x,y,1.45), wd, e, .003)
    n = 60; V = [(-.95+1.9*i/n, y, 2.04+(.10 if y < 0 else 0)+.018*math.sin(i*1.25)) for i in range(n+1) for y in (-.62,.58)]; mesh('rf', V, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)], simple('#9aa3a8', .45, .7, name='tin'), e, True)
    for x, c in ((-.45,'#a8a8a8'),(-.1,'#c9b28a'),(.35,'#8f8f92')): revolve('pt', [(.001,0),(.12,0),(.15,.12),(.155,.125),(.001,.13)], simple(c, .4, .5, name='pt'+c), e, 28, (x,.05,.895), axis='Z')
    return e
def flash(t, d=.10):
    """white pop of a camera flash"""
    o = _light('AREA', C.scene.camera.location, 0, '#ffffff', .3, (0,0,.05)); o.visible_camera = False
    for tt, v in ((t-.034, 0), (t, 60), (t+d, 0)): o.data.energy = v; o.data.keyframe_insert('energy', frame=F(tt))
_light = lib.light
def wobble(o, a, b, amp=.012, hz=.45):
    for q in range(int((b-a)*8)+2): t = a+q/8; o.rotation_euler = (o.rotation_euler[0], amp*math.sin(t*6.28*hz), o.rotation_euler[2]); o.keyframe_insert('rotation_euler', frame=F(t))
# ------------------------------------------------------------------ hook
def s01(a, b):   # poha rains into the bowl
    studio('dawn'); bowl((0,0,0), sev=True, rot=.35); bowl((-.24,.30,0), rot=1, seed=3); cupp((.22,.34,0), seed=4); flying(520, ((-.045,.045),(-.045,.045),(.06,.34)), a-.55, a+.75, 3, vel=(0,0,-.42)); flying(420, ((-.16,.16),(-.12,.10),(.0,.36)), a-.2, b+.5, 7, vel=(.02,-.05,-.16), sz=(1.0,1.7))
    steam((0,.01,.065), .17, .30, (a, b), .55); cam([(a, (.10,-.31,.13), (0,0,.062)), (b, (-.03,-.40,.185), (0,0,.060))], 50, 3.2, (0,-.03,.075))
def _card(w_=.36, d=.26, rot=0): box('cb', (w_,d,.004), (0,.03,.034), kraft('#d3a878'), None, .001, (0,0,rot))
def _pop3(e, t0, t1, up=True):
    """paper pop-up: the model stands up out of the page / folds flat"""
    s = e.scale[0]
    for q in range(9): u = q/8; v = u*(1+.22*math.sin(u*PI)) if up else 1-u**2; e.scale = (s, s, max(.002, s*v)); e.rotation_euler = (e.rotation_euler[0], e.rotation_euler[1], e.rotation_euler[2]); e.keyframe_insert('scale', frame=F(t0+(t1-t0)*u))
def s02(a, b):   # the plain cart stands on the sketchbook, then folds flat
    studio('warm', surf=walnut()); book((0,.02,0), .10, 1.25); _card(.34,.22,.2); e = empty('mc', (0,.03,.037), None, (0,0,.45)); e.scale = (.155,)*3; cart(e); t = w('अजिबात'); key(e, 'rotation_euler', [(F(a), (0,0,.75)), (F(t), (0,0,.40))]); _pop3(e, t, t+.28, False)
    x = empty('x', (0,-.02,.044), None, (0,0,.10)); [box('xb', (.40,.050,.008), (0,0,.004 if q > 0 else .0085), simple('#e23b2a', .4, coat=.5, name='xred'), x, .004, (0,0,q)) for q in (.65,-.65)]; x.scale = (1,)*3; pop(x, w('नाही'), .24)
    cam([(a, (.40,-1.05,.42), (0,.03,.16)), (t, (.14,-1.02,.50), (0,.03,.13)), (b, (.02,-.86,.66), (0,.02,.04))], 50, 4)
def s03(a, b):   # the kiosk pops up from the same page
    studio('warm', surf=walnut()); book((0,.02,0), .10, 1.25); _card(.42,.32,.1); e = empty('mk', (0,.04,.037), None, (0,0,.22)); e.scale = (.150,)*3; kiosk(e, lamps=.05, t=(a, b)); _pop3(e, a-.08, a+.26, True); key(e, 'rotation_euler', [(F(a), (0,0,.55)), (F(b), (0,0,.12))]); area((.3,-.8,.6), 14, '#ffe3bd', .5, (0,0,.2))
    cam([(a, (-.10,-1.00,.60), (0,.03,.12)), (a+.4, (.02,-1.06,.40), (0,.03,.21)), (b, (.10,-.96,.34), (0,.03,.215))], 50, 4)
def dial(name, big, small, ticks=60, W=1100):
    def f(d, Fn, im):
        c = W/2; d.ellipse([4, 4, W-5, W-5], fill=CREAM)
        for i in range(ticks): a_ = 2*PI*i/ticks; q = i % 5 == 0; r0, r1 = W*.455, W*(.395 if q else .425); d.line([(c+r0*math.sin(a_), c-r0*math.cos(a_)), (c+r1*math.sin(a_), c-r1*math.cos(a_))], fill=NIGHT, width=12 if q else 5)
        d.text((c, W*.40), big, font=Fn(int(W*.30), 'Mukta-ExtraBold.ttf'), fill=INDIGO, anchor='mm'); d.text((c, W*.60), small, font=Fn(int(W*.095), 'Mukta-Bold.ttf'), fill='#c2521a', anchor='mm'); d.text((c, W*.80), 'Tarun Udyojak', font=Fn(int(W*.050), 'Mukta-Bold.ttf'), fill='#6a719c', anchor='mm')
    return paint_png(name, (W, W), f)
def books(loc, rot=0, parent=None, n=4):
    e = empty('bks', loc, parent, (0,0,rot)); z = 0; T = ('Tarun Udyojak','मार्केटिंग','अकाउंट्स','उद्योजकता')
    for i in range(n): h = (.026,.034,.022,.030)[i % 4]; c = ('#c9462b','#2c4aa8','#e39a1d','#2f7a5a')[i % 4]; L = .21-.012*(i % 3); o = empty('bk', (0,0,z), e, (0,0,(.0,.12,-.08,.05)[i % 4])); box('p', (L-.006,.142,h-.007), (0,.002,h/2), pcoat('#f4ead2', .8), o, .001); [box('c', (L,.150,.0035), (0,0,q), simple(c, .5, coat=.2, name='bkc'+c), o, .001) for q in (.002, h-.002)]; box('sp', (L,.004,h), (0,-.075,h/2), simple(c, .5, coat=.2, name='bkc'+c), o, .0015); decal(note('spine%d' % i, [(T[i], 74, CREAM)], (900, 110), font='Mukta-Bold.ttf'), .125, .0153, (0,-.0775,h/2), (PI/2,0,0), o); z += h
    return e
def laptop(loc, rot=0, parent=None):
    e = empty('lap', loc, parent, (0,0,rot)); g = simple('#a9adb5', .35, .9, name='alu'); box('b', (.32,.22,.012), (0,0,.006), g, e, .004); [box('k', (.017,.015,.003), (-.13+i*.0217,-.055+0*j+.022*j+.03,.0135), simple('#202228', .6, name='keys'), e, .001) for i in range(13) for j in range(4)]; s = empty('ls', (0,.108,.012), e, (-.25,0,0)); box('s', (.32,.008,.21), (0,0,.105), g, s, .003); box('sc', (.30,.001,.19), (0,-.0046,.107), emis('#2f4fc0', .7), s, 0); return e
def lanyard(loc, rot=0, parent=None):
    e = empty('ly', loc, parent, (0,0,rot))
    def f(d, Fn, im): d.rounded_rectangle([0,0,419,599], 34, fill='#f7f3ea'); d.rectangle([0,0,420,150], fill=INDIGO); d.text((210,80), 'IT कंपनी', font=Fn(76,'Mukta-ExtraBold.ttf'), fill=CREAM, anchor='mm'); d.ellipse([140,190,280,330], fill='#c9b08a'); d.pieslice([100,320,320,560], 180, 360, fill='#5b77c9'); d.text((210,520), 'EMPLOYEE', font=Fn(50,'Mukta-Bold.ttf'), fill='#444a66', anchor='mm')
    box('c', (.056,.082,.003), (0,0,.0025), simple('#e8e8ee', .3, coat=.6, name='idc'), e, .001); decal(paint_png('idcard', (420,600), f), .054, .077, (0,0,.0045), (0,0,0), e); tube('st', [(0,.045,.004),(.03,.09,.005),(.10,.12,.004),(.13,.06,.004),(.09,.0,.004),(.12,-.06,.004)], .0028, simple('#e8542f', .7, name='lyst'), e, 3); return e
def stopwatch(loc, t0, t1, s=1.0, parent=None, png=None, turns=1.0):
    e = empty('sw', loc, parent, (PI/2-.10,0,0)); e.scale = (s,)*3; revolve('r', [(.001,-.012),(.098,-.012),(.110,-.004),(.112,.010),(.104,.018),(.098,.014),(.098,.006),(.001,.004)], brass(), e, 80, axis='Z', angle=40); decal(png or dial('dial60', '६०', 'सेकंद'), .194, .194, (0,0,.0078), (0,0,0), e, .35)
    cyl('cr', (0,.108,.002), (0,.136,.002), .013, brass(), e, 24); cyl('cr2', (0,.130,.002), (0,.142,.002), .019, brass(), e, 24); [cyl('bt', (x*.078,.080,.002), (x*.096,.099,.002), .008, brass(), e, 18) for x in (-1,1)]
    h = empty('h', (0,0,.013), e); box('hd', (.0055,.100,.002), (0,.034,0), simple('#e23b2a', .4, coat=.4, name='xred'), h, .0008); revolve('hb', [(.001,.004),(.009,.003),(.010,-.002)], brass(), h, 24, axis='Z')
    for q in range(9): u = q/8; h.rotation_euler = (0,0,-2*PI*turns*u); h.keyframe_insert('rotation_euler', frame=F(t0+(t1-t0)*u))
    linear(h); return e
def s04(a, b):   # office + college + 60 seconds
    studio('dawn'); t6 = w('६०'); L = laptop((-.20,.10,0), .35); lanyard((-.16,-.10,0), .3); B = books((.20,.10,0), -.22); slidein(L, a-.1, a+.30, (-.5,0,0)); slidein(B, w('कॉलेजची')-.12, w('कॉलेजची')+.25, (.6,0,0)); s = stopwatch((0,.12,.110), t6, b, 1.0); drop(s, t6-.02, .35, .2)
    bw = bowl((0,-.10,0), rot=.35); slidein(bw, w('गरमागरम')-.05, w('गरमागरम')+.30, (0,-.5,0)); steam((0,0,.07), .14, .24, (a, b), .45, bw, on=w('गरमागरम')+.25)
    k = w('निघतील'); key(bw, 'location', [(F(k), (0,-.10,0)), (F(b), (.30,-.14,0))]); cam([(a, (-.42,-.84,.30), (-.20,.05,.08)), (w('कॉलेजची')-.05, (-.32,-.84,.30), (-.16,.05,.08)), (w('कॉलेजची')+.25, (.22,-.80,.30), (.08,.05,.07)), (t6, (.04,-.86,.26), (0,.05,.10)), (b, (.0,-.78,.24), (0,.03,.095))], 50, 5)
# ------------------------------------------------------------------ name, logo
def s05(a, b):   # three letters land on the board
    studio('dawn', surf=walnut('#59402f')); e, L, bw, R_ = sign((0,0,.030), None, .60, .20, (0,0,0)); [setattr(o, 'scale', (0,0,0)) for o in [bw]]; t = w("'पहाट'"); 
    for i, o in enumerate(L): drop(o, a+.24+i*(t+.06-a-.24)/2, .30, .16)
    book((-.42,.30,0), .5, .7); cam([(a, (.14,-.46,.62), (.07,.0,.03)), (t, (.10,-.42,.60), (.075,0,.03)), (b, (.075,-.34,.54), (.075,0,.03))], 45, 5, bk=1.12); area((-.7,-.2,.5), 10, '#ffd0a0', .4, (0,0,0))
def s06(a, b):   # the sun rises out of the bowl
    studio('dawn', table=False, back=False); box('bd', (1.6,.03,2.4), (0,.10,.2), simple(NIGHT, .42, coat=.25, name='sgb'), None, 0); [box('fr', (1.6,.02,.016), (0,.082,z), brass(), None, .003) for z in (-.34,.62)]; cr = simple(CREAM, .35, coat=.4, name='sgl'); ts, tp = w('उगवणारा'), w('पोह्यांची'); y = .070; m = simple(MARI, .4, coat=.4, name='sunm', emit='#ff8a12', es=.55)
    hz = empty('sun', (0,y,-.16)); revolve('sd', [(.001,-.012),(.118,-.012),(.122,-.004),(.122,.004),(.001,.006)], m, hz, 80, (0,0,0), axis='Y'); keys(hz, 'location', [(a, (0,y,-.105)), (ts-.05, (0,y,-.060)), (w('सूर्य')+.25, (0,y,.045)), (w('सूर्य')+.4, (0,y,.035)), (b, (0,y,.035))])
    box('mask', (.62,.020,.50), (0,.062,-.262), simple(NIGHT, .42, coat=.25, name='sgb'), None, 0); hl = box('hl', (.52,.012,.010), (0,.050,-.008), cr, None, .003); pop(hl, a-.2, .25)
    for i in range(11):
        th = PI*(i+.5)/11; o = box('ry', (.052 if i % 2 == 0 else .036,.012,.013), (.178*math.cos(th),y-.004,.035+.178*math.sin(th)), simple(SUN, .4, coat=.4, name='sgr', emit=SUN, es=.45), None, .005, (0,-th,0)); pop(o, w('सूर्य')+.10+i*.035, .22)
    bw = bowl((0,-.005,-.085), rot=.35, R=.105, h=.080, heapH=.050); pop(bw, tp-.12, .32); steam((0,-.02,.03), .24, .34, (a, b), .55); st = [o for o in D().objects if o.get('steam')]
    for o in st:
        for tt, h in ((a-1, True), (tp, False)): o.hide_render = h; o.keyframe_insert('hide_render', frame=F(tt))
    area((.5,-.8,.6), 12, '#fff0d8', .6, (0,0,.05)); cam([(a, (0,-.95,.06), (0,0,.03)), (tp, (.02,-.86,.10), (0,0,.03)), (b, (.06,-.72,.13), (0,0,.030))], 50, 5)
def s07(a, b):   # the finished counter
    street(); kiosk(t=(a, b)); steam((.42,-.55,1.32), .34, .55, (a, b), .5); cam([(a, (-5.0,-3.6,1.60), (-.35,-.3,1.62)), (w('लोगो'), (-1.6,-5.4,1.62), (0,-.5,1.80)), (b, (.10,-4.7,1.75), (0,-.5,1.95))], 40, 5.6)
# ------------------------------------------------------------------ place
def hotel(parent):
    e = parent; c = simple('#d9c7ae', .7, name='htl'); g = emis('#ffcf86', 1.6); n5 = 5
    box('b', (.26,.18,.36), (0,0,.18), c, e, .004); box('b2', (.40,.20,.09), (0,-.01,.045), simple('#c2ab8d', .7, name='htl2'), e, .004); [box('w', (.030,.004,.036), (-.10+i*.05,-.091,.13+j*.052), g if (i*3+j*5) % 4 else simple('#2a355f', .2, coat=.8, name='hw'), e, .001) for i in range(5) for j in range(4)]; box('en', (.10,.05,.008), (0,-.125,.066), brass(), e, .002); box('dr', (.06,.004,.052), (0,-.111,.028), g, e, .001)
    box('sg', (.20,.012,.050), (0,-.06,.388), simple('#8e2a22', .4, coat=.4, name='hsg'), e, .003); decal(note('hotel', [('मोठं हॉटेल', 150)], (860, 200), font='Mukta-ExtraBold.ttf'), .185, .043, (0,-.0665,.388), (PI/2,0,0), e); return e
def s08(a, b):   # small kiosk shoves the big hotel off the table
    studio('dawn'); h = empty('ht', (0,.05,0)); hotel(h); t = w('नाही')-.14; keys(h, 'location', [(a, (0,.05,0)), (t-.05, (0,.05,0)), (t+.12, (.16,.05,.0)), (t+.34, (.62,.05,-.02))]); keys(h, 'rotation_euler', [(t-.05, (0,0,0)), (t+.12, (0,.16,0)), (t+.34, (0,.95,-.2))]); k = empty('mk', (0,.03,0), None, (0,0,.12)); k.scale = (.125,)*3; kiosk(k, lamps=.05, t=(a, b)); keys(k, 'location', [(a, (-.50,.03,0)), (a+.30, (-.31,.03,0)), (t-.20, (-.33,.03,0)), (t-.12, (-.37,.03,0)), (t+.02, (-.24,.03,0)), (t+.20, (0,.03,0)), (b, (.0,.03,0))])
    area((.3,-.8,.6), 12, '#ffe3bd', .5, (0,0,.2)); cam([(a, (.16,-1.10,.30), (0,.03,.20)), (t, (.04,-1.06,.32), (.02,.03,.19)), (b, (-.02,-.96,.30), (0,.03,.18))], 46, 4)
def chalk(a_, b_, t0, t1, z=.004, wd=.045):
    """chalk stroke on the ground growing from a_ to b_"""
    n = N('chalk'); c = n.coord(); q = n.noise(26, 5, .75, c); n.p(Base_Color=srgb('#f6f2e8'), Roughness=.95, Alpha=n.ramp(q, .34, .50)); A, B = Vector((*a_, z)), Vector((*b_, z)); L = (B-A).length; e = empty('ck', A, None, (0,0,math.atan2(B.y-A.y, B.x-A.x))); mesh('c', [(0,-wd/2,0),(L,-wd/2,0),(L,wd/2,0),(0,wd/2,0)], [(0,1,2,3)], n.m, e, False); keys(e, 'scale', [(t0-.03, (.0001,1,1)), (t0, (.001,1,1)), (t1, (1,1,1))]); return e
def s09(a, b):   # 80 sq ft drawn on the pavement, then the counter lands in it
    studio('dawn', table=False, back=False); skyg(); mesh('fl', [(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)], [(0,1,2,3)], oxide('#3a3f58', '#575d78', .5), smooth=False); [box('jt', (18,.018,.004), (0,y,.001), simple('#1a1c28', .9, name='jt'), None, 0) for y in (-3.6,-1.9,1.75,3.6)]; [box('jt', (.018,18,.004), (x,0,.001), simple('#1a1c28', .9, name='jt'), None, 0) for x in (-1.75,1.75)]
    X, Y = 1.36, 1.30; P_ = [(-X,-Y),(X,-Y),(X,Y),(-X,Y),(-X,-Y)]; tc = w('काउंटर'); T = np.linspace(a+.02, w('८०')+.12, 5); st = cyl('stk', (0,0,0), (0,0,.30), .045, simple('#fbf8ef', .95, name='ckst'), None, 16); st.rotation_euler = (.5,.35,0)
    for i in range(4): chalk(P_[i], P_[i+1], T[i], T[i+1])
    keys(st, 'location', [(T[i], (*P_[i], .03)) for i in range(5)]+[(T[4]+.12, (-2.6,-2.4,.8))], True)
    d_, _ = decal(note('sq80', [('८०', 420), ('स्क्वेअर फूट', 190)], (1000, 820)), 2.1, 1.72, (0,.05,.006), (0,0,0), None, .9, wipe=[(w('८०')-.10, 0), (w('स्क्वेअर')+.30, 1)]); k = empty('kk', (0,.10,0)); kiosk(k, t=(a, b), lamps=.4); drop(k, tc+.02, 4.5, .24); area((1.5,-2.5,4.0), 420, '#ffe9d0', 2.4); area((-3,-2,3), 200, '#b9c8ff', 2.4)
    cam([(a, (.0,-2.0,7.4), (0,0,0)), (tc-.16, (0,-2.6,6.8), (0,0,.05)), (tc+.25, (.5,-7.6,3.4), (0,-.1,1.30)), (b, (.4,-7.0,3.0), (0,-.1,1.35))], 40, 8)
def plate(png_name, txt, loc, parent=None, bg=NIGHT, w_=.17):
    e = empty('pl', loc, parent)
    def f(d, Fn, im): d.rounded_rectangle([4,4,795,215], 60, fill=bg, outline=MARI, width=10); d.text((400,112), txt, font=Fn(118,'Mukta-ExtraBold.ttf'), fill=CREAM, anchor='mm')
    decal(paint_png(png_name, (800,220), f), w_, w_*.275, (0,0,0), (PI/2-.25,0,0), e, .4, emit=.25); return e
def s10(a, b):   # where: IT park, college, bus stop around the counter
    studio('dawn', surf=oxide('#3a3f63', '#565c86', .4)); rd = simple('#23263a', .8, name='road'); box('r1', (2.4,.13,.004), (0,-.17,.002), rd, None, 0); [box('ds', (.05,.008,.001), (-1.0+i*.12,-.17,.0045), simple(CREAM, .8, name='dsh'), None, 0) for i in range(18)]
    k = empty('mk', (0,.0,0), None, (0,0,0)); k.scale = (.078,)*3; kiosk(k, lamps=.02, t=(a, b), hero=False)
    G = simple('#4f7fd6', .10, .35, coat=1, name='itg'); it = empty('it', (-.24,.17,0)); [box('t', (.13-.03*i,.12-.02*i,.36-.10*i), (.0+.11*i,0,(.36-.10*i)/2), G, it, .004) for i in (0,1)]; [box('fl', (.133,.123,.004), (0,0,.03+j*.036), simple('#dfe6f5', .5, name='itf'), it, 0) for j in range(10)]; plate('p_it', 'IT पार्क', (.02,-.075,.415), it)
    cg = empty('cg', (.24,.20,0)); cc = simple('#d98a55', .7, name='clg'); box('m', (.30,.12,.15), (0,0,.075), cc, cg, .003); box('t', (.09,.13,.23), (0,0,.115), cc, cg, .003); prism('rf', [(-.06,.23),(.06,.23),(0,.275)], -.068, .068, simple('#8e2a22', .6, name='clr'), cg, .002); [cyl('c', (x,-.075,0), (x,-.075,.09), .007, pcoat(), cg, 14) for x in (-.03,-.01,.01,.03)]; [box('w', (.022,.004,.034), (sx*(.07+i*.032),-.061,z), emis('#ffd48a', 1.4), cg, 0) for sx in (-1,1) for i in range(3) for z in (.045,.105)]; plate('p_clg', 'कॉलेज', (0,-.075,.325), cg)
    bs = empty('bs', (.24,-.10,0)); [cyl('p', (x,.0,0), (x,.0,.115), .004, steel(), bs, 10) for x in (-.07,.07)]; box('rf', (.18,.07,.008), (0,-.01,.118), simple(CORAL, .4, coat=.4, name='bsr'), bs, .002); box('bn', (.12,.02,.006), (0,.0,.035), walnut(), bs, .001); plate('p_bus', 'बस स्टॉप', (0,-.02,.150), bs, w_=.15)
    bus = empty('bus', (.10,-.185,.004)); box('b', (.21,.066,.072), (0,0,.052), simple('#e8542f', .35, coat=.6, name='busb'), bus, .010); box('w', (.196,.068,.026), (0,0,.066), simple('#18203f', .1, coat=1, name='busw'), bus, .004); [cyl('wh', (x,-.034,.014), (x,.034,.014), .014, iron(), bus, 20) for x in (-.065,.065)]; decal(note('buswm', [('Tarun Udyojak', 120)], (900,150), font='Mukta-ExtraBold.ttf'), .15, .025, (0,-.0345,.036), (PI/2,0,0), bus)
    pop(it, w('आयटी')-.05, .3); pop(cg, w('कॉलेज')-.05, .3); pop(bs, w('बस')-.08, .3); slidein(bus, w('बस')-.05, b-.05, (-1.0,0,0), 1.8); area((.3,-.9,.8), 14, '#ffe3bd', .5, (0,0,.15)); cam([(a, (-.30,-1.12,.56), (-.05,.05,.15)), (b, (.16,-1.04,.50), (.03,.04,.15))], 46, 7, bk=1.42)
def s11(a, b):   # 6:30 to 11
    studio('dawn', table=False, back=False); box('wl', (4,.05,4), (0,.12,0), boards(), None, 0); e = empty('ck', (0,.02,0), None, (PI/2,0,0)); R = .21
    def f(d, Fn, im):
        c = 600; d.ellipse([4,4,1195,1195], fill=CREAM); [d.text((c+465*math.sin(i*PI/6), c-465*math.cos(i*PI/6)), str(i).translate(str.maketrans('0123456789','०१२३४५६७८९')), font=Fn(125,'Mukta-ExtraBold.ttf'), fill=INDIGO if i in (6,7,8,9,10,11) else '#b9b3a6', anchor='mm') for i in range(1,13)]; [d.line([(c+(585)*math.sin(i*PI/30), c-585*math.cos(i*PI/30)), (c+(545 if i % 5 == 0 else 562)*math.sin(i*PI/30), c-(545 if i % 5 == 0 else 562)*math.cos(i*PI/30))], fill=NIGHT, width=10 if i % 5 == 0 else 5) for i in range(60)]; d.text((c, 395), 'पहाट', font=Fn(110,'YatraOne.ttf'), fill='#c2521a', anchor='mm'); d.text((c, 820), 'Tarun Udyojak', font=Fn(56,'Mukta-Bold.ttf'), fill='#6a719c', anchor='mm')
    revolve('r', [(R-.004,.0),(R+.004,.030),(R+.022,.034),(R+.030,.015),(R+.028,-.03),(.001,-.03),(.001,-.002),(R-.004,-.002)], brass(), e, 96, axis='Z', angle=40); decal(paint_png('clock', (1200,1200), f), R*2, R*2, (0,0,.001), (0,0,0), e, .45); t0, t1 = w('साडेसहा'), w('अकरा', True); H0, H1 = 6.5, 11.0; sec = simple('#ffb52e', .5, name='wedge', emit='#ffb52e', es=.35); K = 27; tw = lambda u: t0+(t1-t0-.05)*u
    for i in range(K):
        q0, q1 = [math.radians(90-30*(H0+(H1-H0)*(i+k_)/K)) for k_ in (0,1)]; r0, r1 = .060, .128; o = prism2([(r0*math.cos(q0),r0*math.sin(q0)),(r1*math.cos(q0),r1*math.sin(q0)),(r1*math.cos(q1),r1*math.sin(q1)),(r0*math.cos(q1),r0*math.sin(q1))], .0015, .0045, sec, e, 0)
        for ff, h in ((F(a)-2, True), (F(tw((i+1)/K)), False)): o.hide_render = h; o.keyframe_insert('hide_render', frame=ff)
    hh = empty('hh', (0,0,.008), e); mm = empty('mm', (0,0,.013), e); box('h', (.014,.115,.004), (0,.042,0), simple(NIGHT, .4, coat=.4, name='hand'), hh, .001); box('m', (.009,.170,.004), (0,.065,0), simple(NIGHT, .4, coat=.4, name='hand'), mm, .001); revolve('hb', [(.001,.022),(.014,.021),(.016,.004)], brass(), e, 28, axis='Z')
    for q in range(28): u = max(0, (q-1)/26) if q < 27 else 1; hr = H0+(H1-H0)*min(1, u); t = a if q == 0 else tw(min(1, u)); hh.rotation_euler = (0,0,-hr*PI/6); mm.rotation_euler = (0,0,-hr*2*PI); hh.keyframe_insert('rotation_euler', frame=F(t)); mm.keyframe_insert('rotation_euler', frame=F(t))
    linear(hh); linear(mm); s = [o for o in D().objects if o.name.startswith('sun')][0]
    for t, d_ in ((a, (-1.4,-1.0,.25)), (b, (.6,-1.2,1.3))): s.rotation_euler = Vector(d_).to_track_quat('Z','Y').to_euler(); s.keyframe_insert('rotation_euler', frame=F(t))
    area((.6,-1.2,.6), 16, '#fff0d8', .8, (0,0,0)); cam([(a, (-.22,-.92,-.10), (0,0,-.01)), (b, (.10,-.80,.06), (0,0,.0))], 50, 6, bk=1.5)
def s12(a, b):   # shutter down at eleven
    street('day'); G = kiosk(t=(a, b)); t0, t1 = w('दुपारचा')-.10, w('रिकामा')+.05; sh = empty('sht', (0,-.86,2.68)); n = 46; H = 1.62; V, Fc = [], []
    for i in range(n*2+1): z = -H*i/(n*2); V += [(-1.19, -.012*(i % 2), z), (1.19, -.012*(i % 2), z)]
    Fc = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n*2)]; mesh('sh', V, Fc, simple('#8f9bb8', .38, .6, name='shut'), sh, False); box('bt', (2.40,.05,.05), (0,-.01,-H), brass(), sh, .005)
    keys(sh, 'scale', [(t0-.03, (1,1,.02)), (t0, (1,1,.03)), (t1, (1,1,1.0)), (t1+.06, (1,1,.985)), (t1+.12, (1,1,1))])
    def f(d, Fn, im): d.rounded_rectangle([6,6,1193,493], 60, fill=CREAM, outline=CORAL, width=16); d.text((600,170), 'उद्या भेटू!', font=Fn(190,'YatraOne.ttf'), fill=INDIGO, anchor='mm'); d.text((600,370), 'सकाळी ६:३० वाजता', font=Fn(120,'Mukta-ExtraBold.ttf'), fill='#c2521a', anchor='mm')
    p = decal(paint_png('udya', (1200,500), f), 1.25, .52, (0,-.93,1.80), (PI/2,0,0), None, .5)[0]; pop(p, t1+.10, .28); box('hood', (2.44,.14,.22), (0,-.88,2.64), simple(NIGHT, .5, name='hood'), None, .01)
    cam([(a, (.9,-4.9,1.55), (0,-.5,1.75)), (t1, (.25,-4.6,1.55), (0,-.6,1.70)), (b, (.05,-4.0,1.65), (0,-.7,1.75))], 40, 6)
# ------------------------------------------------------------------ made in front of you
def counter_top(mood='warm'):
    """close set: stove on the kiosk counter, marigold boards and shelf behind, tiles below"""
    studio(mood, table=False, back=False); box('tp', (3,.80,.05), (0,.05,-.025), walnut('#7a4a2b', 1.6), None, .008); box('ed', (3,.012,.018), (0,-.352,-.02), brass(), None, .003); box('ct', (3,.60,1.2), (0,.0,-.65), tiles(), None, 0); box('bk', (4,.05,3), (0,1.05,.6), boards(), None, 0); box('sh', (3.4,.22,.03), (0,.90,.62), walnut(), None, .004); [bowlstack((x,.88,.635), None, 4+(i*5) % 4) for i, x in enumerate(np.arange(-1.2,1.3,.2))]
    area((.9,-1.0,1.3), 26, '#ffe6c4', .8, (0,0,.15)); area((-1.0,-.5,.8), 12, '#a9bdff', .7, (0,0,.15)); wm_plate((-.42,1.015,.34), (PI/2,0,0), None, .42)
def s13(a, b):   # kadhai on fire, ladle turns the poha
    counter_top(); stove((0,.05,0), t=(a, b)); kadhai((0,.05,.105)); l = ladle(None, (0,.05,.215), (0,0,0))
    for q in range(int((b-a)*10)+3): t = a+q/10; p = t*5.6; l.location = (.085*math.cos(p), .03+.060*math.sin(p), .205+.012*math.sin(p*2)); l.rotation_euler = (-.42+.12*math.sin(p), .42+.12*math.cos(p), 0); l.keyframe_insert('location', frame=F(t)); l.keyframe_insert('rotation_euler', frame=F(t))
    flying(260, ((-.12,.12),(-.07,.12),(.24,.40)), a+.10, a+.80, 5, vel=(.05,0,.15), k=1.25, floor=.20); steam((0,.05,.23), .38, .55, (a, b), .55); bowl((-.27,-.18,0), rot=.4); bowl((.28,-.20,0), rot=1.1, seed=4); cam([(a, (-.34,-1.02,.46), (0,.03,.16)), (b, (.14,-.86,.44), (0,.04,.17))], 46, 5.6)
def s14(a, b):   # macro of the toss
    counter_top(); stove((0,.05,0), t=(a, b)); kadhai((0,.05,.105)); flying(620, ((-.13,.13),(-.10,.12),(.22,.46)), a-.35, b-.15, 8, vel=(0,0,.05), k=1.25, sz=(1.0,1.5), floor=.20); steam((0,.08,.23), .36, .5, (a, b), .5); cam([(a, (.06,-.60,.30), (0,.03,.235)), (b, (-.05,-.46,.36), (0,.04,.245))], 50, 3.4, (0,.0,.26))
def s15(a, b):   # they sell in a row
    counter_top(); r = 0
    for i in range(9): e = bowl((-.75+i*.17+.35,-.12,0), rot=.35, seed=20+i); x = e.location.x; keys(e, 'location', [(a, (x-.1,-.12,0)), (b, (x-1.0,-.12,0))], True)
    [steam((-.16+.16*i,-.10,.07), .13, .24, (a, b), .4, seed=i) for i in range(3)]; cam([(a, (.26,-.72,.20), (.05,-.05,.07)), (b, (.10,-.66,.18), (0,-.05,.07))], 46, 3.4, (0,-.13,.06))
# ------------------------------------------------------------------ products
def _dash(e, t, d, lean):
    """runs in, brakes, rocks upright"""
    L = tuple(e.location); keys(e, 'location', [(t-.32, (L[0]+d,L[1],L[2])), (t, L)]); z = e.rotation_euler[2]; keys(e, 'rotation_euler', [(t-.32, (0,lean,z)), (t-.06, (0,lean,z)), (t+.07, (0,-lean*.55,z)), (t+.16, (0,lean*.2,z)), (t+.24, (0,0,z))])
def s16(a, b):   # three packs skid in
    studio('dawn'); t = w('घाईनुसार'); c = cupp((-.135,-.02,0), seed=4, s=1.12); d_ = dabba((0,.10,0)); bw = bowl((.135,-.02,0), rot=.35); _dash(c, a+.32, .9, -.35); _dash(d_, w('मी')+.12, -1.0, .3); _dash(bw, w('लोकांच्या')+.05, .9, -.35)
    steam((0,.10,.10), .18, .26, (a, b), .4, on=w('मी')+.35); cam([(a, (.18,-.86,.30), (0,.02,.07)), (t, (.0,-.76,.24), (0,.02,.07)), (b, (-.05,-.70,.21), (0,.02,.075))], 48, 4.5, bk=1.22)
def s17(a, b):   # cup for the office run
    studio('dawn'); laptop((-.13,.17,0), .25); lanyard((.12,-.03,0), -.4); c = cupp((0,0,0), seed=4, s=1.15); _dash(c, a+.34, .8, -.4); steam((0,.0,.12), .12, .22, (a, b), .5, on=a+.5); s = stopwatch((.16,.18,.075), a, b, .62, png=dial('dial60', '६०', 'सेकंद')); cam([(a, (-.20,-.52,.17), (0,.02,.07)), (b, (.04,-.43,.15), (.0,.0,.066))], 50, 3, (0,-.02,.07))
def s18(a, b):   # heavy tiffin for the hostel
    studio('night', surf=walnut('#6a4028')); books((-.20,.16,0), .2, n=4); e = empty('dl', (.20,.20,0)); revolve('b', [(.001,0),(.05,0),(.05,.008),(.008,.016),(.006,.20),(.001,.20)], brass(), e, 40, axis='Z'); revolve('sh', [(.045,.27),(.090,.17),(.088,.17),(.043,.268)], simple('#ffe0a8', .8, name='shade', emit='#ffc877', es=2.2), e, 48, axis='Z'); _light('POINT', (.20,.20,.19), 5, '#ffb765', .05); area((-.5,-.7,.7), 9, '#ffd9a8', .5, (0,0,.05)); d_ = dabba((0,0,0)); drop(d_, a+.26, .30, .2); steam((0,.0,.11), .18, .26, (a, b), .5, on=a+.4)
    c = cam([(a, (.18,-.62,.26), (0,.03,.07)), (b, (-.05,-.54,.22), (0,.03,.07))], 50, 3.4, (0,-.04,.08), bk=1.1)
def s19(a, b):   # red tarri poured over the Sunday bowl
    studio('warm'); bw = bowl((0,0,0), rot=.35, sev=False, R=.080, h=.056, heapH=.024); t = w('तरी'); t0 = a+.10; red = _tarri(); r = np.random.default_rng(2)
    st = tube('pour', [(.03,.01,.40),(.012,.004,.25),(.004,.0,.15),(0,0,.070)], .0052, red, None, 5); [setattr(st, 'scale', (1,1,1))]; keys(st, 'location', [(t0-.12, (0,0,.36)), (t0+.05, (0,0,0)), (b-.25, (0,0,0)), (b, (0,0,-.36))])
    P_ = empty('pool', (0,0,.056*.92-.004+.0265)); g = 48; q = [1+.16*math.sin(3*x+1)+.11*math.sin(5*x)+.07*math.sin(9*x+2) for x in np.linspace(0, 2*PI, g, endpoint=False)]; V = []; rr = np.linspace(0, 1, 9)
    for k_ in rr:
        for j in range(g): R_ = .046*k_*q[j]; th = 2*PI*j/g; V.append((R_*math.cos(th), R_*math.sin(th), -.024*(R_/.070)**2.2*1.0+.0042*(1-k_**4)))
    mesh('pl', V, [(i*g+j, i*g+(j+1) % g, (i+1)*g+(j+1) % g, (i+1)*g+j) for i in range(8) for j in range(g)], red, P_, True, angle=180); keys(P_, 'scale', [(t0, (.01,.01,.4)), (t0+.12, (.35,.35,.9)), (b, (1.18,1.18,1.0))])
    def f(d, Fn, im): d.rounded_rectangle([0,0,599,699], 30, fill=CREAM); d.rectangle([0,0,600,190], fill=CORAL); d.text((300,100), 'रविवार', font=Fn(150,'Mukta-ExtraBold.ttf'), fill=CREAM, anchor='mm'); d.text((300,440), 'स्पेशल', font=Fn(190,'YatraOne.ttf'), fill=INDIGO, anchor='mm')
    c = empty('cal', (-.13,.17,0), None, (0,0,.25)); box('b', (.17,.02,.20), (0,.012,.10), walnut(), c, .003); decal(paint_png('ravi', (600,700), f), .165, .1925, (0,0,.10), (PI/2-.0,0,0), c); steam((0,.0,.08), .18, .28, (a, b), .5); cam([(a, (.18,-.46,.30), (0,.02,.06)), (b, (-.02,-.36,.23), (0,.0,.062))], 50, 3.2, (0,-.02,.07))
def _tarri():
    def f(): n = N('tarri'); q = n.noise(60, 4, .6, n.coord()); n.p(Base_Color=n.mix(n.ramp(q, .4, .7), srgb('#b3200a'), srgb('#e2480f')), Roughness=.07, Coat_Weight=1.0, Coat_Roughness=.03, Subsurface_Weight=.15); n.b.inputs['Subsurface Scale'].default_value = .004; n.bump(q, .15, .001); return n.m
    return mat(('tarri',), f)
def s20(a, b):   # a clock you eat from: each hour has its pack
    studio('day'); R = .235
    def f(d, Fn, im):
        c = 700; d.ellipse([4,4,1395,1395], fill=CREAM); d.ellipse([40,40,1359,1359], outline=INDIGO, width=12); [d.text((c+590*math.sin(i*PI/6), c-590*math.cos(i*PI/6)), str(i).translate(str.maketrans('0123456789','०१२३४५६७८९')), font=Fn(105,'Mukta-ExtraBold.ttf'), fill=INDIGO, anchor='mm') for i in range(1,13)]; d.text((c, 1010), 'Tarun Udyojak', font=Fn(60,'Mukta-Bold.ttf'), fill='#6a719c', anchor='mm')
    e = empty('tt', (0,.03,0)); revolve('p', [(.001,.012),(R,.012),(R+.012,.010),(R+.016,0)], brass(), e, 96, axis='Z', angle=40); decal(paint_png('plateclock', (1400,1400), f), R*2, R*2, (0,0,.0125), (0,0,0), e, .35); h = empty('h', (0,0,.020), e); box('hd', (.012,.13,.004), (0,.055,0), simple('#e23b2a', .4, coat=.4, name='xred'), h, .001); revolve('hb', [(.001,.012),(.012,.011),(.014,0)], brass(), h, 24, axis='Z'); key(h, 'rotation_euler', [(F(a), (0,0,1.9)), (F(b), (0,0,-2.6))])
    T = [a+.25, w('त्याच्या'), w('वेळेनुसार')+.12]
    for t, o in zip(T, (cupp((-.125,-.02,.013), e, 4, s=1.0), dabba((.0,.135,.013), e, lid=False, s=.80), bowl((.125,-.03,.013), e, rot=.35))): pop(o, t-.05, .3)
    tk = empty('tk', (0,-.085,.05), e, (1.0,0,0)); q = simple('#27a35a', .35, coat=.5, name='tickg'); revolve('d', [(.001,.006),(.038,.006),(.040,0),(.001,-.002)], q, tk, 48, axis='Z'); [box('t', s_, l_, pcoat(), tk, .002, (0,0,r_)) for s_, l_, r_ in (((.022,.008,.004),(-.012,-.005,.008),-.8), ((.040,.008,.004),(.008,.003,.008),.85))]; pop(tk, w('सोय')-.02, .28)
    cam([(a, (-.20,-.80,.50), (0,.03,.05)), (b, (.10,-.70,.46), (0,.03,.045))], 46, 6, bk=1.32)
# ------------------------------------------------------------------ the twist
def s21(a, b):   # dark: an upturned bowl lifts and light spills out
    studio('night', k=.45); bw = bowl((0,0,.0), fill=0, rot=.35); bw.rotation_euler = (PI,0,.35); bw.location = (0,0,.056); t = w('ट्विस्ट'); keys(bw, 'location', [(a, (0,0,.056)), (t-.06, (0,0,.056)), (t+.22, (0,.02,.135)), (b, (0,.02,.155))]); keys(bw, 'rotation_euler', [(a, (PI,0,.35)), (t, (PI,0,.45)), (t+.25, (PI-.55,0,.8)), (b, (PI-.85,0,1.0))])
    g = _light('POINT', (0,.01,.040), 0, '#ffb84a', .02); keys(g.data, 'energy', [(t-.08, 0), (t+.10, 5), (b, 4)]); _light('SPOT', (.0,.10,1.1), 45, '#ffe2b4', .04, (0,0,.05), None, 26, .4); q = empty('q', (0,0,.0)); o = ftext('?', .105, (0,0,.045), (PI/2,0,0), simple(MARI, .3, coat=.5, name='qm', emit='#ffae2a', es=1.6), q, 'Baloo2.ttf', ext=.010, bevel=.002); pop(q, t+.02, .3)
    cam([(a, (.10,-.62,.12), (0,0,.05)), (t+.2, (.02,-.46,.13), (0,0,.075)), (b, (-.04,-.40,.13), (0,0,.080))], 50, 3.2)
QL = [('बॉसचा कॉल', 150), ('येण्याआधी', 150), ('चहा पण', 210, '#c2411a'), ('घेऊन जा!', 170)]
def _qtex(): return note('quote', [(l[0], l[1], l[2] if len(l) > 2 else INDIGO) for l in QL], (900, 900), gap=1.12)
def _printbowl(loc=(0,0,0), wipe=None, R=.080, h=.040, rot=0, tex=None):
    """wide low bowl with the line printed inside"""
    e = bowl(loc, None, R, h, 0, rot=0); e.rotation_euler = (0,0,rot); cyl('plug', (0,0,.0004), (0,0,.0019), .0035, pcoat(), e, 20); rb = R*.70; decal(tex or _qtex(), rb*1.80, rb*1.80, (0,-.004,.0021), (0,0,0), e, .5, wipe=wipe, axis=1, soft=.05); return e
def clumps(R, H, z, n=9, seed=3):
    """the serving, split into spoonfuls; returns [(empty, angle)]"""
    r = np.random.default_rng(seed); out = []
    for i in range(n): th = 2*PI*i/n if i else 0; rad = 0 if i == 0 else R*.60; e = heap(R*(.50 if i else .46), H*(1.0 if i else 1.35), None, (rad*math.cos(th), rad*math.sin(th), z), seed+i, n=int(300*(R/.056)**2), sev=(i % 2 == 0)); out.append((e, th))
    return out
def s22(a, b):   # the line gets written inside, then the poha goes on top
    studio('dawn'); t = w('आतल्या'); _printbowl(wipe=[(t-.05, 0), (w('लिहिलेलं'), 1)]); [_printbowl((x,y,0), rot=q) for x, y, q in ((-.21,.13,.4),(.21,.13,-.35))]
    p = empty('pen'); cyl('b', (0,0,.018), (0,0,.15), .0055, simple(CORAL, .35, coat=.5, name='penb'), p, 24); cyl('n', (0,0,0), (0,0,.018), .0012, brass(), p, 20, r2=.0050); p.rotation_euler = (-.55,.55,0); K = []; t1 = w('लिहिलेलं')
    for i in range(33): u = i/32; row = u*4; x = (row % 1)*2-1; K.append((t-.05+(t1-t+.05)*u, (.036*x, .040-.080*u+.004*math.sin(i*2.3), .003+.004*(i % 2))))
    keys(p, 'location', [(a, (.16,.03,.10)), (t-.15, (.02,.05,.02))]+K+[(t1+.18, (.24,-.02,.16))], True)
    cam([(a, (.10,-.56,.34), (0,.02,.02)), (t, (.02,-.26,.36), (0,0,.008)), (b, (0,-.10,.30), (0,.0,.004))], 48, 4)
def s23(a, b):   # half the bowl gets eaten
    studio('dawn'); _printbowl(); C_ = clumps(.062, .024, .0125); T = np.linspace(a+.15, b-.12, 6); fk = fork((0,0,0), (0,0,0), None, 1.5); K = [(a-.05, (.14,-.12,.16))]
    for t, i in zip(T, (0, 7, 8, 6, 1, 5)):
        e, th = C_[i]; x, y, z = e.location; keys(e, 'location', [(t, (x,y,z)), (t+.10, (x*1.1,y-.02,.09)), (t+.20, (x*1.5+.05,y-.16,.24))]); shrink(e, t+.10, .10); K += [(t-.08, (x*1.2+.02,y-.03,.075)), (t, (x,y,.028)), (t+.09, (x*1.1,y-.02,.095))]
    fk.rotation_euler = (.75,.25,.2); keys(fk, 'location', K+[(b, (.18,-.18,.22))]); cam([(a, (.05,-.24,.36), (0,0,.01)), (b, (0,-.13,.30), (0,.0,.006))], 48, 4.5)
def s24(a, b):   # the last spoonfuls get pushed to the rim: the line is readable
    studio('dawn'); _printbowl(); fk = fork((0,0,0), (.75,.25,.2), None, 1.5); C_ = clumps(.062, .024, .0125)
    for i, (e, th) in enumerate(C_):
        if i not in (2, 3, 4):
            for o in list(e.children): D().objects.remove(o, do_unlink=True)
            continue
        p = tuple(e.location); q = PI*(.30+.20*(i-2)); keys(e, 'location', [(a, p), (a+.05, p), (a+.32, (.0665*math.cos(q), .0665*math.sin(q), .0175))]); keys(e, 'scale', [(a+.05, (1,)*3), (a+.32, (.50,)*3)])
    keys(fk, 'location', [(a, (.03,-.02,.03)), (a+.28, (.02,.045,.034)), (a+.55, (.20,-.10,.18))])
    cupp((-.17,.13,0), seed=4); cam([(a, (.02,-.13,.33), (0,.002,.004)), (b, (-.01,-.07,.285), (0,.002,.002))], 48, 6)
def _scr(name, src, story=True, tint=None):
    """phone screen from a rendered still: camera app or story"""
    def f(d, Fn, im):
        from PIL import Image, ImageEnhance, ImageOps
        s = ImageOps.fit(Image.open(src).convert('RGB'), (900, 1860)); s = ImageEnhance.Color(s).enhance(1.15)
        if tint: s = Image.blend(s, Image.new('RGB', s.size, tint), .16)
        im.paste(s, (0, 0)); d2 = d
        if story:
            for i in range(3): d.rounded_rectangle([30+i*283, 36, 300+i*283, 46], 5, fill=(255,255,255,255 if i < 1 else 130))
            d.ellipse([36,74,126,164], fill=MARI, outline=CREAM, width=6); d.text((150,120), 'पहाट ला मेन्शन केलं', font=Fn(50,'Mukta-Bold.ttf'), fill='#ffffff', anchor='lm'); d.rounded_rectangle([190,1430,710,1560], 65, fill=(20,29,77,235)); d.text((450,1497), '#पहाट  #पोहे', font=Fn(62,'Mukta-ExtraBold.ttf'), fill='#ffffff', anchor='mm'); d.rounded_rectangle([36,1700,640,1800], 50, outline=(255,255,255,220), width=5); d.text((80,1752), 'मेसेज पाठवा', font=Fn(44,'Mukta-Bold.ttf'), fill='#ffffff', anchor='lm'); d.polygon([(720,1790),(860,1720),(790,1830)], outline='#ffffff', width=7)
        else: d.rectangle([0,0,900,150], fill=(0,0,0,255)); d.rectangle([0,1480,900,1860], fill=(0,0,0,255)); d.ellipse([360,1560,540,1740], fill='#ffffff'); d.ellipse([340,1540,560,1760], outline='#ffffff', width=8); d.rounded_rectangle([90,1595,200,1705], 18, fill='#8a6a3a'); d.text((450,1520), 'फोटो', font=Fn(46,'Mukta-Bold.ttf'), fill='#ffcf4a', anchor='mm'); [d.line(q, fill=(255,255,255,90), width=3) for q in ([(300,150),(300,1480)],[(600,150),(600,1480)],[(0,593),(900,593)],[(0,1036),(900,1036)])]
    return paint_png(name, (900, 1860), f)
SRC = HERE+'/tex/quote_still.png'
def s25(a, b):   # photo, flash, story
    studio('warm'); _printbowl((.085,.13,0)); tf, ts = w('काढून')+.02, w('स्टोरी')-.05; e, n = phone(_scr('scr_cam', SRC, False), (0,-.02,.012), (-.12,0,.12), None, .125, stand=True); e2, n2 = phone(_scr('scr_story', SRC, True), (0,-.0215,.012), (-.12,0,.12), None, .125); 
    for o in e2.children:
        for tt, hh in ((a-1, True), (tf+.03, False)): o.hide_render = hh; o.keyframe_insert('hide_render', frame=F(tt))
    q = n2.b.inputs['Emission Strength']
    for tt, v in ((tf, 14), (tf+.05, 10), (tf+.28, 1.05)): q.default_value = v; q.keyframe_insert('default_value', frame=F(tt))
    keys(e, 'location', [(ts-.05, (0,-.02,.012)), (ts+.16, (0,-.06,.030)), (ts+.32, (0,-.055,.012))]); keys(e2, 'location', [(ts-.05, (0,-.0215,.012)), (ts+.16, (0,-.0615,.030)), (ts+.32, (0,-.0565,.012))]); H_ = simple('#ff3b5c', .3, coat=.6, name='heart', emit='#ff3b5c', es=.5)
    for i in range(7):
        h = empty('ht', (0,0,0)); pts = [(.016*(16*math.sin(u)**3)/16, .016*(13*math.cos(u)-5*math.cos(2*u)-2*math.cos(3*u)-math.cos(4*u))/16) for u in np.linspace(0, 2*PI, 26, endpoint=False)]; prism2(pts, -.003, .003, H_, h, .001); h.rotation_euler = (PI/2,0,.2*math.sin(i)); t = ts+.12+i*.09; x = .05*math.sin(i*2.4)+.05; keys(h, 'location', [(t, (x,-.075,.09)), (t+.9, (x+.03*math.sin(i),-.09,.34))]); h.scale = (1.1,)*3; pop(h, t, .2)
    cam([(a, (.10,-.72,.20), (.02,0,.125)), (tf, (.04,-.60,.17), (.01,0,.125)), (b, (-.05,-.50,.16), (0,-.02,.135))], 48, 4, (0,-.03,.13))
def s26(a, b):   # one story becomes a wall of stories
    studio('night', table=False, back=False); T = [_scr('scr_story', SRC, True)]+[_scr('scr_story%d' % i, SRC, True, c) for i, c in enumerate(('#ff8a3c','#5b7cff','#ff5c8a'))]; t = a+.10
    for i in range(7):
        for j in range(5):
            x, z = (i-3)*.155, (j-2)*.315; d_ = math.hypot(i-3, j-2); e, n = phone(T[(i*2+j*3) % 4], (x,.10*math.sin(i+j)*.4+abs(i-3)**2*-.012,z-.14), (0,0,-(i-3)*.07), None, .135, .95)
            if d_ > 0: L = tuple(e.location); tt = t+d_*.10; keys(e, 'location', [(a, (0,.10,-.14)), (tt-.02, (0,.10,-.14)), (tt+.24, L)])
    fr_ = empty('fr', (0,-.50,-.05)); o = ftext('FREE', .26, (0,0,0), (PI/2,0,0), simple(MARI, .3, coat=.6, name='freem', emit='#ffb52e', es=.9), fr_, 'Baloo2.ttf', ext=.024, bevel=.005); pop(fr_, w('फ्रीमध्ये')-.04, .3); area((0,-1.6,.6), 14, '#ffe9d0', 1.0, (0,0,0)); cam([(a, (0,-.62,.0), (0,0,0)), (w('मार्केटिंग', True), (.10,-1.45,.05), (0,0,0)), (b, (-.05,-1.62,.04), (0,0,0))], 42, 8, [(a, .6), (b, 1.35)])
# ------------------------------------------------------------------ pass
def _pass(d, Fn, im):
    from PIL import Image
    W, H = im.size; d.rounded_rectangle([0,0,W-1,H-1], 90, fill=NIGHT); d.rounded_rectangle([22,22,W-23,H-23], 74, outline=MARI, width=8); L = Image.open(HERE+'/../../../../klino-reels/style/brand/klino-logo.png').convert('RGBA').resize((150,150), Image.LANCZOS); im.alpha_composite(L, (80,70)); d.text((255,148), 'klino.in', font=Fn(110,'Mukta-ExtraBold.ttf'), fill='#ffffff', anchor='lm'); d.text((W-85,148), 'पहाट', font=Fn(130,'YatraOne.ttf'), fill=MARI, anchor='rm'); d.text((90,400), '₹५००', font=Fn(260,'Mukta-ExtraBold.ttf'), fill=CREAM, anchor='lm'); d.text((W-90,350), 'मंथली पास', font=Fn(112,'Mukta-ExtraBold.ttf'), fill=CREAM, anchor='rm'); d.text((W-90,480), '२० प्लेट पोहे', font=Fn(88,'Mukta-Bold.ttf'), fill=MARI, anchor='rm')
    for i in range(20): x = 105+(i % 10)*124; y = 650+(i//10)*120; d.ellipse([x,y,x+92,y+92], outline='#7f8ed6', width=5); d.pieslice([x+18,y+24,x+74,y+78], 0, 180, fill=MARI)
def passcard(loc=(0,0,0), rot=(0,0,0), parent=None, w_=.20):
    e = empty('pass', loc, parent, rot); h = w_*.66; o = box('b', (w_,h,.0022), (0,0,0), simple(NIGHT, .25, coat=.8, name='pcard'), e, .001); decal(paint_png('pass', (1400,924), _pass), w_, h, (0,0,.0014), (0,0,0), e, .28); o.scale = (.97,.97,1); return e
def s27(a, b):   # the pass flips down onto the counter
    studio('dawn'); t = a+.42; p = passcard((0,0,.004), (0,0,0), None, .30); keys(p, 'location', [(a, (0,.25,.42)), (t-.08, (0,.10,.26)), (t+.18, (0,0,.004))]); keys(p, 'rotation_euler', [(a, (2.2,.3,-.5)), (t-.08, (1.15,.05,-.12)), (t+.18, (0,0,.05)), (b, (0,0,.05))]); bowl((-.18,.20,0), rot=.4); bowl((.19,.19,0), rot=1, seed=3); steam((-.18,.2,.06), .14, .25, (a, b), .45); cam([(a, (.08,-.62,.40), (0,.07,.11)), (t+.1, (.02,-.46,.50), (0,.02,.01)), (b, (.0,-.36,.48), (0,.005,.0))], 46, 5, bk=1.26)
def s28(a, b):   # twenty plates pop around the pass
    studio('dawn'); t = w('२०'); p = passcard((0,-.20,.05), (.42,0,0), None, .34); keys(p, 'location', [(a, (0,-.20,.05)), (b, (0,-.20,.05))]); T0_ = t-.12; dt = (w('पोहे', True)-T0_)/20
    rs = empty('rs', (0,-.02,0)); ftext('₹५००', .15, (0,0,.175), (PI/2-.25,0,0), simple(MARI, .3, coat=.6, name='rsm', emit='#ffae2a', es=.55), rs, 'Baloo2.ttf', ext=.014, bevel=.003); pop(rs, w('५००')-.02, .3); shrink(rs, T0_-.10, .16)
    for i in range(20): e = bowl(((i % 5-2)*.150,.03+(i//5)*.150,0), rot=.35+.1*(i % 3), seed=1+i % 5); pop(e, T0_+i*dt, .24)
    [steam((x,.18,.07), .3, .30, (t, b), .35, seed=i, on=t+.5) for i, x in enumerate((-.16,.16))]; cam([(a, (.03,-.72,.40), (0,-.18,.05)), (t-.15, (.02,-.76,.44), (0,-.16,.05)), (b, (-.02,-.92,.74), (0,.04,.02))], 44, 7, bk=1.24)
def s29(a, b):   # show the pass, beep, bowl in ten seconds
    studio('dawn'); r = empty('rd', (.0,.05,0)); box('b', (.12,.09,.030), (0,0,.015), simple('#e9edf5', .3, coat=.6, name='rdr'), r, .008); s = box('s', (.10,.004,.09), (0,.02,.078), simple('#10142c', .15, coat=1, name='rds'), r, .002); s.rotation_euler = (-.3,0,0); tp = w('पास'); t10 = w('१०')
    tk, n = decal(note('ok', [('✓', 10), ('OK', 300, '#5cf08c')], (500, 400), font='Mukta-ExtraBold.ttf'), .085, .068, (0,.0165,.079), (PI/2-.3,0,0), r, emit=2.2); pop(tk, tp+.24, .2); g = _light('POINT', (0,-.04,.09), 0, '#5cf08c', .02); keys(g.data, 'energy', [(tp+.18, 0), (tp+.26, 1.6), (tp+.6, .2)])
    def f(d, Fn, im):
        from PIL import Image
        d.rectangle([0,0,900,1860], fill='#eef2fb'); q = Image.open(paint_png('pass', (1400,924), _pass)).resize((820,541), Image.LANCZOS); im.alpha_composite(q, (40,330)); d.text((450,190), 'माझा पास', font=Fn(110,'Mukta-ExtraBold.ttf'), fill=NIGHT, anchor='mm'); d.rounded_rectangle([120,960,780,1160], 60, fill='#1fb551'); d.text((450,1062), 'पास दाखवा', font=Fn(100,'Mukta-ExtraBold.ttf'), fill='#ffffff', anchor='mm'); d.text((450,1330), 'शिल्लक १९ प्लेट', font=Fn(84,'Mukta-Bold.ttf'), fill=INDIGO, anchor='mm'); d.text((450,1720), 'klino.in', font=Fn(80,'Mukta-ExtraBold.ttf'), fill='#1fb551', anchor='mm')
    e, _ = phone(paint_png('scr_pass', (900,1860), f), (-.10,-.10,.03), (-.25,.0,.25), None, .105, 1.0); keys(e, 'location', [(a, (-.34,-.20,.06)), (tp, (-.075,-.055,.035)), (tp+.35, (-.075,-.055,.035)), (t10, (-.13,-.02,.005))]); bw = bowl((.09,-.09,0), rot=.35); slidein(bw, t10+.02, t10+.36, (.7,.1,0)); s_ = stopwatch((.135,.12,.075), t10, b, .66, png=dial('dial10', '१०', 'सेकंद'), turns=.17); pop(s_, t10-.12, .3); steam((.09,-.09,.07), .14, .24, (t10, b), .5, on=t10+.35); cam([(a, (-.12,-.80,.32), (-.05,0,.10)), (tp+.2, (-.06,-.66,.27), (-.03,0,.09)), (b, (.03,-.64,.25), (.01,0,.08))], 46, 5, bk=1.24)
def s30(a, b):   # the QR stand with its spinner gets knocked over
    studio('warm'); r = np.random.default_rng(6)
    def f(d, Fn, im):
        d.rounded_rectangle([0,0,799,1099], 50, fill='#ffffff'); d.text((400,120), 'UPI स्कॅन करा', font=Fn(110,'Mukta-ExtraBold.ttf'), fill='#2a2f45', anchor='mm'); q = 21; m = r.uniform(size=(q,q)) < .5
        for i in range(q):
            for j in range(q):
                if m[i,j]: d.rectangle([120+j*27,220+i*27,146+j*27,246+i*27], fill='#3a3f55')
        for x, y in ((0,0),(14,0),(0,14)): d.rectangle([120+x*27,220+y*27,120+(x+7)*27,220+(y+7)*27], fill='#ffffff'); d.rectangle([124+x*27,224+y*27,116+(x+7)*27,216+(y+7)*27], outline='#3a3f55', width=22); d.rectangle([120+(x+2)*27,220+(y+2)*27,120+(x+5)*27,220+(y+5)*27], fill='#3a3f55')
        d.ellipse([300,400,500,600], fill='#ffffff'); d.text((400,900), 'थांबा…', font=Fn(150,'Mukta-ExtraBold.ttf'), fill='#d8412a', anchor='mm'); d.text((400,1030), 'पेमेंट सुरू आहे', font=Fn(70,'Mukta-Bold.ttf'), fill='#8a8fa5', anchor='mm')
    e = empty('qr', (0,.04,0)); box('b', (.20,.012,.275), (0,.006,.1375+.012), simple('#dfe3ea', .3, coat=.8, name='acr'), e, .003); decal(paint_png('upi', (800,1100), f), .19, .261, (0,-.0012,.150), (PI/2,0,0), e, .3); box('ft', (.20,.09,.012), (0,.0,.006), simple('#dfe3ea', .3, coat=.8, name='acr'), e, .003); sp = empty('sp', (0,-.004,.1585+.012), e, (PI/2,0,0))
    for i in range(10): q = 2*PI*i/10; box('d', (.0045,.011,.002), (.017*math.cos(q+PI/2),.017*math.sin(q+PI/2),0), simple(['#2c47a6','#5b77d6','#9fb1ea','#d5dcf6'][min(3, i//3)], .5, name='spn%d' % min(3, i//3)), sp, .0005, (0,0,q))
    for q in range(int((b-a)*12)+2): sp.rotation_euler = (PI/2,-q*.62,0) if False else (PI/2,0,-q*.62); sp.keyframe_insert('rotation_euler', frame=F(a+q/12)); 
    linear(sp); t = w('नाही'); keys(e, 'rotation_euler', [(t-.06, (0,0,0)), (t+.05, (-.35,0,.1)), (t+.24, (-1.50,0,.25)), (t+.30, (-1.42,0,.25)), (t+.36, (-1.50,0,.25))]); keys(e, 'location', [(t-.06, (0,.04,0)), (t+.24, (.03,.22,.02))]); bw = bowl((0,-.03,0), rot=.35, R=.075); keys(bw, 'location', [(a, (0,-1.0,0)), (t-.24, (0,-.95,0)), (t, (0,-.05,0)), (b, (0,-.03,0))]); steam((0,-.03,.07), .15, .25, (t, b), .5, on=t)
    cam([(a, (.16,-.70,.24), (0,.02,.14)), (t-.1, (.05,-.62,.22), (0,.02,.13)), (b, (-.03,-.56,.24), (0,.0,.06))], 48, 4)
def s31(a, b):   # money first, then Monday to Saturday the same customer
    studio('day'); t = w('कस्टमर'); D_ = ['सोम','मंगळ','बुध','गुरु','शुक्र','शनि']; X = lambda i: (i % 3-1)*.165; Y = lambda i: .12-(i//3)*.185; ce = simple(NIGHT, .4, coat=.3, name='daybl'); G_ = simple('#27a35a', .35, coat=.5, name='tickg'); T = np.linspace(w('भरलेले'), w('येणारच')+.05, 6)
    pc = passcard((0,.0,.10), (.5,0,0), None, .26); keys(pc, 'location', [(a, (0,-.10,.14)), (w('भरलेले')-.1, (0,-.10,.14)), (w('भरलेले')+.2, (0,.34,.12))]); 
    for i, d_ in enumerate(D_):
        e = empty('dy', (X(i),Y(i),0)); box('b', (.150,.165,.016), (0,0,.008), ce, e, .005); decal(note('day%d' % i, [(d_, 170)], (520, 220), font='Mukta-ExtraBold.ttf'), .115, .0487, (0,-.055,.0165), (0,0,0), e); bw = bowl((0,.022,.016), e, rot=.35, seed=1+i, R=.056, h=.043, heapH=.022); drop(bw, T[i], .30, .18); pop(e, a+.05+i*.04, .25)
    cam([(a, (.10,-.80,.52), (0,.0,.06)), (b, (-.05,-.66,.66), (0,.015,.01))], 46, 7, bk=1.26)
# ------------------------------------------------------------------ the sums
RW, RH = .19, .42
def _rcpt(d, Fn, im):
    W, H = im.size; d.rectangle([0,0,W,H], fill='#fdfaf1'); I = '#1c2247'; y = 40
    d.text((W/2,95), 'पहाट', font=Fn(130,'YatraOne.ttf'), fill=I, anchor='mm'); d.text((W/2,195), 'रोजचा हिशोब', font=Fn(62,'Mukta-Bold.ttf'), fill='#6a6f88', anchor='mm'); [d.line([(x,250),(x+22,250)], fill=I, width=5) for x in range(40,W-40,38)]
    def row(y, l, v, s=84, c=I, q=.80): d.text((50,y), l, font=Fn(int(s*q),'Mukta-Bold.ttf'), fill='#4a4f6a', anchor='lm'); d.text((W-50,y), v, font=Fn(s,'Mukta-ExtraBold.ttf'), fill=c, anchor='rm')
    row(345, '१ प्लेट', '₹३०', 120); row(500, 'सकाळचे ४ तास', '× १२० प्लेट', 88, I, .70); [d.line([(x,600),(x+22,600)], fill=I, width=5) for x in range(40,W-40,38)]; row(715, 'रोज', '₹३,६००', 160, '#c2411a'); [d.line([(x,840),(x+22,840)], fill=I, width=5) for x in range(40,W-40,38)]; d.text((W/2,935), 'महिन्याचा सेल (३० दिवस)', font=Fn(68,'Mukta-Bold.ttf'), fill='#4a4f6a', anchor='mm'); d.rounded_rectangle([40,1000,W-40,1230], 40, fill=I); d.text((W/2,1118), '₹१,०८,०००', font=Fn(190,'Mukta-ExtraBold.ttf'), fill='#ffc93a', anchor='mm'); d.text((W/2,1320), 'Tarun Udyojak', font=Fn(56,'Mukta-Bold.ttf'), fill='#6a6f88', anchor='mm')
    [d.polygon([(x,H),(x+16,H-22),(x+32,H)], fill=(0,0,0,0)) for x in range(0,W,32)]
def s32(a, b): _sheet(a, b)
def s33(a, b): _sheet(a, b)
def _sheet(a, b):
    """receipt running out of the printer, rows arrive on their words"""
    from PIL import Image
    studio('dawn'); A = CUTS['s32'][0]; W1 = {(x[3], x[0]): x[1] for x in SJ['words']}; at = lambda s, q: [v for (k, t), v in W1.items() if k == s and q in t][0]
    p = simple('#e9edf5', .35, coat=.5, name='prn'); box('b', (.30,.16,.10), (0,.37,.05), p, None, .014); box('t', (.25,.10,.012), (0,.37,.103), simple(NIGHT, .3, coat=.6, name='prt'), None, .004); wm_plate((0,.2885,.060), (PI/2,0,0), None, .16); png = paint_png('receipt', (900,1400), _rcpt); im = Image.open(png); S_ = .25/900; RL = 1400*S_; Y0 = .285
    box('un', (.25,RL+.02,.0012), (0,Y0-RL/2,.0012), pcoat('#fdfaf1', .8), None, 0); R_ = [(0,270,A-.5),(270,425,at('s32','३०')),(425,620,at('s32','सकाळच्या')),(620,860,at('s33','रोजचे')),(860,985,at('s33','महिन्याचा')),(985,1250,at('s33','१')),(1250,1378,at('s33','सेल'))]
    for i, (y0, y1, t) in enumerate(R_):
        q = f'{TX}/rc{i}.png'
        if not os.path.exists(q) or os.environ.get('RETEX'): im.crop((0,y0,900,y1)).save(q)
        n = N('rc%d' % i); tx = n.tex(q, n.coord('UV')); uv = n.coord('UV'); s = n.add('SeparateXYZ'); n.l.new(uv, s.inputs[0]); v = n.add('Value')
        for tt, x in ((t-.06, 0), (t+.24, 1.06)): v.outputs[0].default_value = x; v.outputs[0].keyframe_insert('default_value', frame=F(tt))
        n.p(Base_Color=tx.outputs[0], Roughness=.75, Alpha=n.math('MULTIPLY', n.math('DIVIDE', n.math('SUBTRACT', v.outputs[0], s.outputs[0]), .05, True), 1.0)); h = (y1-y0)*S_; o = mesh('rc', [(-.125,-h/2,0),(.125,-h/2,0),(.125,h/2,0),(-.125,h/2,0)], [(0,1,2,3)], n.m, None, False, uv=[(0,0),(1,0),(1,1),(0,1)], loc=(0,Y0-(y0+y1)/2*S_,.0021)); fixuv(o); o.visible_shadow = False
    bowl((-.20,.10,0), rot=.3); cupp((.205,-.02,0), seed=4); steam((-.20,.10,.06), .13, .24, (a, b), .45); Yr = lambda y: Y0-y*S_; B_ = CUTS['s33'][1]
    P_ = [(A, 230, .60, .05), (at('s32','३०'), 330, .56, .03), (at('s32','१२०'), 440, .55, .0), (at('s33','रोजचे'), 660, .55, -.03), (at('s33','महिन्याचा'), 880, .58, .0), (at('s33','१')+.3, 1040, .54, .02), (B_, 1080, .49, .0)]
    cam([(t, (x, Yr(y)-h*.62, h), (0, Yr(y)-.012, 0)) for t, y, h, x in P_], 42, 6)
def s34(a, b):   # rent, stock, helper: the pile splits three ways
    import env; studio('warm'); r = np.random.default_rng(4); X = (-.172,0,.172); T = [w('भाडं'), w('सामान'), w('पगार')]
    for x, tx, t, c in zip(X, ('भाडं','सामान','पगार'), T, (CORAL, '#2f7a5a', INDIGO)):
        e = empty('tr', (x,-.02,0)); box('b', (.165,.21,.012), (0,0,.006), walnut('#6a4028', 3), e, .004); box('f', (.165,.012,.052), (0,-.105,.026), simple(c, .4, coat=.4, name='trf'+c), e, .004); decal(note('tr_'+c[1:], [(tx, 170)], (640,220), font='Mukta-ExtraBold.ttf'), .145, .050, (0,-.1116,.027), (PI/2,0,0), e)
    for k in range(9):
        i = k % 3; o = env.bundle((0,0,0), PI/2+r.normal(0,.04), None, .92); lay = k//3; s0 = (r.normal(0,.002),.0+.02,.012+.0215*(k)); t = T[i]-.02+lay*.07; dst = (X[i]+r.normal(0,.002), .0, .0125+lay*.0215); s0 = (s0[0], .23, .002+.0215*(8-k)); keys(o, 'location', [(a, s0), (t-.12, s0), (t, ((s0[0]+dst[0])/2,.11,max(s0[2],.10)+.06)), (t+.12, dst)])
    cam([(a, (.12,-.80,.42), (0,.05,.07)), (b, (-.04,-.74,.36), (0,.0,.045))], 46, 6, bk=1.38)
def s35(a, b):   # sunrise behind the counter; bowls keep coming back
    street('dawn'); kiosk(t=(a, b)); su = empty('bsun', (0,5.0,.4)); revolve('sd', [(.001,0),(2.3,0),(2.32,.01),(.001,.02)], emis('#ff7414', 1.35), su, 96, axis='Y'); te = w('आहे', True); keys(su, 'location', [(a, (0,5.0,.2)), (te+.3, (0,5.0,2.55)), (b, (0,5.0,2.65))]); n = 9
    for i in range(16):
        th = PI*(i+.5)/16; o = box('ry', (.55 if i % 2 == 0 else .36,.02,.10), (2.95*math.cos(th),5.0,2.6+2.95*math.sin(th)), emis('#ff9a2a', 1.3), None, .02, (0,-th,0)); pop(o, te-.1+i*.03, .3)
    for i in range(n):
        e = bowl((0,0,1.05), rot=.35, seed=1+i % 4, R=.085, h=.065, heapH=.034)
        for q in range(int((b-a)*8)+3): t = a+q/8; p = 2*PI*i/n+(t-a)*1.25; e.location = (.95*math.cos(p), -1.35+.42*math.sin(p), .92+.05*math.sin(p*2)); e.keyframe_insert('location', frame=F(t))
        linear(e)
    steam((.42,-.55,1.32), .34, .6, (a, b), .5); cam([(a, (.7,-4.3,1.35), (0,-.8,1.35)), (te, (.05,-6.0,1.55), (0,-.3,1.75)), (b, (0,-7.0,1.62), (0,-.2,2.0))], 38, 6)
# ------------------------------------------------------------------ driver
def make(name):
    a, b = CUTS[name]; kit.T0 = a; NOW[0] = name; reset(); bpy.app.handlers.frame_change_pre.clear(); setup(thr=.05); globals()[name](a, b); aim_steam(); return a, b
def quick(s, lim=.022):
    """even frames whose neighbours differ by a big move of an object, or of the camera: share of frame height over 2 frames"""
    obs = [o for o in s.objects if o.type in ('MESH', 'FONT', 'CURVE') and 'steam' not in o]; bb = {o: np.array([tuple(v)+(1,) for v in o.bound_box]) for o in obs}; P = {}; out = []
    for f in range(1, s.frame_end+2, 2):
        s.frame_set(f); cam_ = np.array(s.camera.matrix_world.inverted()); k = s.camera.data.lens/s.camera.data.sensor_height if s.camera.data.sensor_fit == 'VERTICAL' else s.camera.data.lens/36; Q_ = {}
        for o in obs:
            if not o.hide_render: Q_[o] = bb[o] @ np.array(o.matrix_world).T
        m = 0; cw = np.array(s.camera.matrix_world)
        if 'cam' in P:   # the view's own shift: points on the frame at focus distance and well behind it
            for d in (s.camera.data.dof.focus_distance, 3*s.camera.data.dof.focus_distance):
                g = np.array([(x*d/k, y*d/k, -d, 1) for x in (-.28, 0, .28) for y in (-.5, 0, .5)]); q = g @ cw.T @ P['cam'].T; m = max(m, float(np.linalg.norm(q[:, :2]/np.maximum(-q[:, 2:3], .02)*k-g[:, :2]/d*k, axis=1).max()))
        for o, q in Q_.items():
            if o not in P: continue
            c0, c1 = P[o] @ cam_.T, q @ cam_.T; z = np.maximum(-c1[:, 2], .02); on = ((np.abs(c1[:, 0]/z*k) < .33) & (np.abs(c1[:, 1]/z*k) < .55)) | ((np.abs(c0[:, 0]/z*k) < .33) & (np.abs(c0[:, 1]/z*k) < .55))
            if on.any(): m = max(m, float((np.linalg.norm((c1-c0)[:, :2], axis=1)/z*k)[on].max()))
        if m > lim: out.append(f-1)
        P = Q_; P['cam'] = cam_
    return out
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True); s.cycles.denoising_prefilter = os.environ.get('PF', 'FAST'); s.cycles.denoising_quality = os.environ.get('DQ', 'BALANCED'); s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 4))
    if mode == 'still':
        W, H, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (270, 480, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W, H, n
        for i, u in enumerate(float(x) for x in sys.argv[4].split(',')): t1 = time.time(); s.frame_set(int(round(F(a+(b-a)*u)))); s.render.filepath = out.replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True); print(f'  {u} {time.time()-t1:.1f}s', flush=True)
    else:
        W, H, n = [int(x) for x in sys.argv[4:7]] if len(sys.argv) > 6 else (720, 1280, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W, H, n; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True; im = s.render.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'ZIP'; Q = sys.argv[7:]
        s.frame_step = int(Q[2]) if len(Q) > 2 else (1 if name in FULL else 2); s.cycles.max_bounces = 3; s.cycles.diffuse_bounces = 1; s.cycles.use_light_tree = False; s.frame_start = int(Q[0]) if Q else 1; s.frame_end = int(Q[1]) if Q else int(math.ceil((b-a)*30))+1
        s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); 
        if not Q and name not in FULL:
            fs = quick(s); print(name, 'main', len(range(1, s.frame_end+1, 2)), 'extra', len(fs), flush=True)
            if os.environ.get('PLAN'): sys.exit()
        bpy.ops.render.render(animation=True)
        if not Q and name not in FULL:
            for f in fs: s.frame_start = s.frame_end = f; s.frame_step = 1; bpy.ops.render.render(animation=True)
        print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)

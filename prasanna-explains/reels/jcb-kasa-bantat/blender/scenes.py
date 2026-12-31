"""one function per shot. scenes.py <shot> still out.png t[,t..] [w h spp] | render outdir w h spp [f0 f1 step]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jk import *
import json
from mathutils import Quaternion
ME = os.path.dirname(os.path.abspath(__file__)); S_ = json.load(open(ME+'/shots.json')); CUTS = S_['cuts']; WD = json.load(open(ME+'/../public/words.json'))
def tm(l, p, k=0): return [a for w, a, e, i in WD if i+1 == l and w.strip("'").startswith(p)][k]
FAST = {'s03','s05','s06','s09','s13','s17','s19','s29','s31','s35'}      # every frame rendered
def rk(o, t, loc=None, rot=None, ease=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=F(t))
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=F(t))
def drv(r, who='operator', base='tr'):
    e, a, o = people.person(who, 'm_sit_chair_idle_neutral_01', (0,0,0), 0); e.parent = r['body']; e.location = (-.02,0,.775) if base == 'tr' else (-.10,0,.955); e.rotation_euler = (0,0,PI/2); return e
def dustp(p, t, r=1.0, n=7, op=.45): K.dust(p, t, r, n, '#b98c6c', 1.4, 2, op)
def joints(r):
    C.view_layer.update(); return [r[k].matrix_world.translation.copy() for k in ('boom','dipper','bbucket')]
C0 = ((-6.6,-7.9,2.4), (-.75,0,1.1))      # first camera = last camera
def trcfg(boom=True, **k): return machine(load=False, base='tractor', **k)
# ------------------------------------------------------------------ 1 the crude machine
def s01(a, b):
    ground(); t = tractor(); drv(t); t1, t2 = tm(1,'लोखंडी')-.1, tm(1,'मोठं'); e = spade(t['body']); bl = empty('blE', (0,0,0), e); L = list(e.children)
    for o in L:
        if o.name.startswith(('bld','sock')): o.parent = bl
    E0, R0 = (-1.0,0,.98), (0,-.30,0); rk(e, t1-.05, (-5.2,-1.2,3.2), (0,-1.0,.5)); rk(e, t1+.42, E0, R0); rk(bl, t2-.1, (-3.2,-.8,1.6), (.8,0,0)); rk(bl, t2+.40, (0,0,0), (0,0,0)); vis(e, [(a-1, False), (t1-.05, True)]); vis(bl, [(a-1, False), (t2-.1, True)])
    dustp((-4.2,0,0), t2+.38, .6, 6); cam([(a, *C0), (b, (-6.2,-7.0,1.9), (-1.35,0,.95))], 30, 8)
def crude(ax=-1.0): t = tractor(); drv(t); e = spade(t['body']); e.location = (ax,0,.98); e.rotation_euler = (0,-.30,0); return t, e
def s02(a, b):
    ground(); t, e = crude(); eye = (-5.6,5.6,1.3); sg([('JCB तयार!',1.0,GRN)], 2.7, (-1.6,0,3.15), eye, GRN, t=tm(1,'JCB')-.1); cam([(a, eye, (-1.9,0,1.35)), (b, (-5.3,5.5,1.2), (-1.9,0,1.4))], 27, 8)
def s03(a, b):   # the shovel only scratches the rock
    ground(rocks_=40); boulder((-4.4,.2,-.62), 1.75, 3, squash=.62); boulder((-5.9,1.5,-.3), .9, 5); boulder((-3.2,1.9,-.25), .6, 7); t, e = crude(); hits = [tm(1,'याने'), tm(1,'खडकात')-.05, tm(1,'फूट')+.05, tm(1,'खणून')]; up, dn = -.02, -.13
    rk(e, a, None, (0,up,0))
    for i, h in enumerate(hits): rk(e, h-.10, None, (0,up+.10,0)); rk(e, h, None, (0,dn,0)); rk(e, h+.09, None, (0,dn+.09,.02*(-1)**i)); K.dust((-4.5,-.2,.62), h, .32, 5, '#b9b2aa', .9, i, .5); K.spray((-4.5,-.1,.62), h, h+.05, 12, 12, (-.6,-.8,1.8), .9, 9.8, .6, .014, None, i, K.rockm('#55514d','#2b2826',2))
    for i, s in enumerate((1,-1)): pass
    eye = (-7.6,-4.6,2.0); sg([('१० फूट?',1.0,RED)], 2.3, (-3.9,.6,2.75), eye, RED, t=tm(1,'दहा')-.1); cam([(a, eye, (-3.6,0,1.05)), (b, (-6.9,-4.0,1.7), (-3.8,0,1.15))], 28, 6)
# ------------------------------------------------------------------ 2 chains and gears
def s04(a, b):
    ground(); t = tractor(); drv(t); jcb.drive(t, F(a-.1), -1.6, F(b+.1), 2.2, 0); g = arrow([(1.5,-.62,1.32),(.95,-.95,1.42),(.35,-1.15,1.25),(.05,-1.16,1.02)], AMB, .05, .15, t['body']); grow(g, tm(2,'इंजिन'), tm(2,'फक्त')+.2); [dustp((-2.2+i*1.2,-.8,0), a+.2+i*.45, .7, 6, .4) for i in range(4)]
    cam([(a, (3.4,-6.2,1.35), (-.1,0,.95)), (b, (5.4,-5.4,1.2), (2.5,0,.95))], 30, 7)
CH_PTS = [(-1.28,-.02,1.52), (-2.4,-.02,1.02), (-3.62,-.02,.42)]
def chainrig(a, b, tb=None):
    """gear train on the tractor's back, a chain from it to the shovel lying on rock"""
    ground(rocks_=40); boulder((-4.6,.5,-.55), 1.5, 3, squash=.7); boulder((-6.0,-1.3,-.2), .7, 5); t = tractor(); drv(t); ST = dusty('#6b6a68', .38, .5, metal=.9, coat=0, name='steel'); [box('mst', (.10,.09,1.35), (-1.05,s*.30,1.15), ST, None, .012) for s in (-1,1)]; box('mstb', (.10,.7,.10), (-1.05,0,.55), ST, None, .012)
    G = [((-1.10,-.42,1.62),.30,16),((-1.10,-.42,1.10),.21,11),((-1.43,-.42,.86),.20,10)]; gs = [gear(p, r, n, .11, dusty('#8b8f94', .32, .3, metal=.9, coat=0, name='grm')) for p, r, n in G]; [cyl('shf', (p[0],-.50,p[2]), (p[0],.36,p[2]), .035, ST, None, 16, 0) for p, _, _ in G]
    d = [1, -16/11, 16/11*11/10]; hz = .42; stop = tb or b+.2; [spin(g, a-.1, stop, hz*q) for g, q in zip(gs, d)]; e = spade(None, 1.3); e.location = (-2.35,0,.46); e.rotation_euler = (0,-.03,0); return t, gs, e
def links(pts, pitch=.135):
    P_ = smooth(pts); L = along(P_, 1)[2]; n = int(L/pitch); m = dusty('#77797c', .30, .35, metal=.95, coat=0, name='chn'); O = []
    for i in range(n):
        g = empty('lk', (0,0,0)); g.rotation_mode = 'QUATERNION'; q = [(.082*math.cos(u)+(.030 if math.cos(u) > 0 else -.030),.050*math.sin(u),0) for u in np.linspace(0, 2*PI, 13)[:-1]]; tube('l', q, .019, m, g, 2, True, True); O.append(g)
    return O, P_, L, pitch
def setlink(g, p, d, i, fr): g.location = p; g.rotation_quaternion = d.to_track_quat('X', 'Z') @ Matrix.Rotation(PI/2*(i % 2), 3, 'X').to_quaternion(); g.keyframe_insert('location', frame=fr); g.keyframe_insert('rotation_quaternion', frame=fr)
def chainmove(ch, t0, t1, v=.30):
    O, P_, L, pt = ch
    for f in range(int(F(t0)), int(F(t1))+1):
        for i, g in enumerate(O): u = (i*pt*1.0-(f-F(t0))/30*v) % (len(O)*pt); p, d, _ = along(P_, u/L); setlink(g, p, d, i, f)
    [linear(g) for g in O]
def s05(a, b):
    t, gs, e = chainrig(a, b); ch = links([(-1.12,-.16,1.60),(-2.0,-.10,.98),(-2.95,0,.62)]); chainmove(ch, a-.05, b+.05); keys(e, 'location', [(a, (-2.55,0,.46)), (b, (-2.35,0,.46))]); eye = (-5.2,-4.2,1.9); sg([('साखळी + गिअर',1.0,WHT)], 2.3, (-1.9,0,2.62), eye, WHT, t=tm(2,'साखळ्यांनी')-.1)
    cam([(a, eye, (-1.9,0,1.05)), (b, (-4.3,-3.9,1.7), (-1.8,0,1.12))], 28, 5)
def s06(a, b):   # it all snaps
    tb = tm(2,'लागताच')+.30; t, gs, e = chainrig(a, b, tb); e.location = (-2.35,0,.46); O, P_, L, pt = links([(-1.12,-.16,1.60),(-2.0,-.05,1.10),(-2.95,0,.62)]); R = np.random.default_rng(5); n = len(O)
    for i, g in enumerate(O):
        p, d, _ = along(P_, i/n); setlink(g, p, d, i, F(a)-1); setlink(g, p, d, i, F(tb)); k = i/n; v = Vector(((1.6 if k < .5 else -1.3)*R.uniform(.5,1.3), R.uniform(-1.5,.6), R.uniform(.8,2.8)*(1-abs(k-.5)))); q0 = g.rotation_quaternion.copy(); ax = Vector(R.normal(0, 1, 3)).normalized()
        for f in range(2, 34, 2): tt = f/30; z = max(.05, p.z+v.z*tt-4.9*tt*tt); g.location = (p.x+v.x*tt, p.y+v.y*tt, z); g.rotation_quaternion = Quaternion(ax, 7*tt) @ q0; g.keyframe_insert('location', frame=F(tb)+f); g.keyframe_insert('rotation_quaternion', frame=F(tb)+f)
        linear(g)
    g = gs[1]; [rk(g, tb+x, (-1.10-.9*x,-.42-1.1*x,max(.12, 1.10+1.2*x-4.9*x*x)), (0,0,3*x)) for x in np.arange(0, .72, .066)]; [rk(gs[2], tb+x, (-1.43-1.5*x,-.42-.8*x,max(.12, .86+1.9*x-4.9*x*x)), (2*x,0,-2*x)) for x in np.arange(0, .78, .066)]
    K.spray((-2.0,-.1,1.15), tb, tb+.06, 34, 34, (-.3,-1.2,1.4), 1.8, 9.8, .55, .022, None, 3, K.quiet(simple('#ffcf5a', .3, emit='#ffb02e', es=4, name='spk'))); K.dust((-2.0,-.1,1.0), tb, .45, 6, '#b9b2aa', .8, 2, .45); eye = (-4.6,-3.7,1.6); cam([(a, eye, (-1.8,0,1.10)), (tb, (-4.4,-3.6,1.55), (-1.8,0,1.08)), (tb+.07, (-4.45,-3.55,1.60), (-1.75,0,1.13)), (tb+.15, (-4.38,-3.62,1.52), (-1.83,0,1.05)), (b, (-4.2,-3.6,1.5), (-1.8,0,.9))], 28, 5)
def s07(a, b):   # small space, huge force
    ground(); t = tractor(); drv(t); m = K.quiet(simple(AMB, .3, emit=AMB, es=1.4, name='fra')); x0, x1, y0, y1, z0, z1 = -1.75, -1.10, -.34, .34, .55, 1.35; g = empty('fr', ((x0+x1)/2,0,(z0+z1)/2)); hx, hy, hz = (x1-x0)/2, y1, (z1-z0)/2
    for p, q in [((sx*hx,sy*hy,-hz),(sx*hx,sy*hy,hz)) for sx in (-1,1) for sy in (-1,1)]+[((-hx,sy*hy,sz*hz),(hx,sy*hy,sz*hz)) for sz in (-1,1) for sy in (-1,1)]+[((sx*hx,-hy,sz*hz),(sx*hx,hy,sz*hz)) for sz in (-1,1) for sx in (-1,1)]: cyl('e', p, q, .018, m, g, 10, 0)
    pop(g, tm(2,'लहान')-.1); ar = arrow([(-1.42,0,1.2),(-1.9,0,1.05),(-3.2,0,.42)], RED, .13, .34); grow(ar, tm(2,'प्रचंड')-.1, tm(2,'ताकद')+.1); eye = (-6.4,-4.2,2.3); sg([('लहान जागा',.8,AMB)], 1.9, (-1.4,0,2.45), eye, AMB, t=tm(2,'लहान')-.05); sg([('प्रचंड ताकद',.8,RED)], 1.8, (-3.0,.2,1.72), eye, RED, t=tm(2,'प्रचंड')); cam([(a, eye, (-2.1,0,1.15)), (b, (-6.0,-4.3,2.1), (-2.2,0,1.2))], 27, 6)
# ------------------------------------------------------------------ 3 hydraulics on the bench
def s08(a, b):
    studio(); c = cutcyl((-.95,.30,.42), 1.55, .27); stroke(c, [(a, 0), (tm(3,'घट्ट')-.1, 0), (b-.1, .86)]); O, P_, L, pt = links([(-1.1,-.65,.05),(-.3,-.95,.05),(.5,-.55,.05),(1.2,-.85,.05)]); t = tm(3,'काढा')
    for i, g in enumerate(O): p, d, _ = along(P_, i/len(O)); [setlink(g, p+Vector((x,0,0)), d, i, F(tt)) for tt, x in ((a-.1, 0), (t-.15, 0), (t+.45, 4.2))]; vis(g, [(a-1, True), (t+.45, False)])
    pp = pipe([(-.75,.30,.10),(-.75,.30,-.02)], .05); eye = (-.1,-4.1,1.75); sg([('मजबूत नळी',.7,WHT)], 1.15, (-.45,.4,1.18), eye, WHT, t=tm(3,'मजबूत')-.05, out=tm(3,'तेल')-.2); sg([('तेल',1.0,AMB)], .72, (-.45,.4,1.22), eye, AMB, t=tm(3,'तेल')-.08); cam([(a, eye, (0,.1,.50)), (b, (.05,-3.7,1.45), (.02,.1,.52))], 30, 8)
def pump(loc, parent=None):
    """cut-open gear pump: two meshed gears in an oil-filled housing; returns (root, gears)"""
    e = empty('pmp', loc, parent); Y = YEL(); r = .155; out = [(r*1.42*math.cos(q), r*1.02+r*1.42*math.sin(q)) for q in np.linspace(math.radians(-18), math.radians(198), 24)]+[(r*1.42*math.cos(q), -r*1.02+r*1.42*math.sin(q)) for q in np.linspace(math.radians(162), math.radians(378), 24)]; ins = [(x*.86, z*.89) for x, z in out]; prism('hsg', out, .02, .20, Y, e, .01, seg=2); prism('hso', ins, -.012, .10, OIL(), e, 0)
    n = len(out); V = [(p[0], y, p[1]) for y in (-.10, .05) for p in out]+[(p[0], y, p[1]) for y in (-.10, .05) for p in ins]; f = lambda k, i: k*n+i % n; Fc = [q for i in range(n) for q in ((f(0,i),f(0,i+1),f(1,i+1),f(1,i)),(f(2,i+1),f(2,i),f(3,i),f(3,i+1)),(f(0,i+1),f(0,i),f(2,i),f(2,i+1)))]; mesh('hrg', V, Fc, Y, e, True, angle=40)
    g1 = gear((0,-.05,r), r*.97, 11, .07, None, e, .22); g2 = gear((0,-.05,-r), r*.97, 11, .07, None, e, .22); g2.rotation_euler[1] = PI/11; box('bse', (.42,.26,.05), (0,.08,-.40), BLK(), e, .01); return e, (g1, g2)
def s09(a, b):   # pump, oil, rod
    studio(); t1, t2 = tm(3,'आत')-.1, tm(3,'जोरात')-.1; e, (g1, g2) = pump((-.62,.10,1.45)); spin(g1, a-.05, b+.05, .55); g2.rotation_euler[1] = 0
    for t, v in ((a-.05, PI/11), (b+.05, PI/11-2*PI*.55*(b-a+.1))): g2.rotation_euler[1] = v; g2.keyframe_insert('rotation_euler', index=1, frame=F(t))
    linear(g2); c = cutcyl((-.80,.10,.45), 1.35, .23); stroke(c, [(a, .03), (tm(3,'दाबाने'), .03), (tm(3,'ढकलतो')+.35, .95), (t2, .95), (t2+.45, .10), (t2+.85, .95), (t2+1.30, .10), (b, .85)]); H1 = [(-.42,.10,1.45),(-.05,.05,1.42),(.02,.02,1.10),(-.35,.02,.92),(-.62,.06,.80),(-.70,.10,.70)]; pipe(H1, .045); flow(H1, a, b+.1, 7, .9, .045)
    tank = box('tnk', (.46,.40,.62), (.72,.35,1.40), YEL(), None, .03); H2 = [(.52,.35,1.22),(.10,.42,1.12),(-.60,.42,1.02),(-1.10,.30,1.20),(-.90,.12,1.45),(-.80,.10,1.45)]; pipe(H2, .045); label('तेल', .20, (.72,.146,1.45), (PI/2,0,0), '#1a1206', None)
    eye = (-.05,-4.4,1.75); sg([('पंप',1.0,AMB)], .62, (-.62,0,2.08), eye, AMB, t=tm(3,'पंप')-.08); sg([('रॉड',1.0,WHT)], .58, (.98,-.1,.96), eye, WHT, t=tm(3,'रॉड')-.08); cam([(a, eye, (.02,.1,1.10)), (b, (.10,-4.0,1.55), (.05,.1,1.08))], 29, 9)
def syringe(x, r, h, u0, u1, ks, z=.42, y=.1):
    G = glass('#e4f2f4', .22); e = empty('syr', (x,y,z)); n = 40; ring = [(math.cos(q), math.sin(q)) for q in np.linspace(0, 2*PI, n+1)[:-1]]; V = [(r*c, r*s, zz) for zz in (0, h) for c, s in ring]; mesh('gl', V, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], G, e); cyl('fl', (0,0,h-.02), (0,0,h+.03), r*1.35, simple('#f4f6f7', .3, coat=.4, name='syw'), e, 40, .008); cyl('bt', (0,0,-.05), (0,0,0), r*1.03, simple('#f4f6f7', .3, coat=.4, name='syw'), e, 40, .01); cyl('nz', (0,0,-.16), (0,0,-.04), .045, simple('#f4f6f7', .3, coat=.4, name='syw'), e, 24, .004)
    [box('tk', (r*.5,.004,.008), (0,-r*1.005,h*i/9), simple('#1a2b33', .5, name='tick'), e, 0) for i in range(1, 9)]; oil = cyl('ol', (0,0,0), (0,0,1), r*.96, OIL(), e, 40, 0); p = empty('pl', (0,0,0), e); cyl('st', (0,0,0), (0,0,.07), r*.95, BLK(), p, 40, .01); cyl('rd', (0,0,.05), (0,0,h+.02), r*.30, simple('#f4f6f7', .3, coat=.4, name='syw'), p, 24, .004); cyl('tp', (0,0,h), (0,0,h+.05), r*.95, simple('#f4f6f7', .3, coat=.4, name='syw'), p, 40, .012)
    for t, u in ks: zz = u0+(u1-u0)*u; oil.scale = (1,1,zz); oil.keyframe_insert('scale', frame=F(t)); p.location = (0,0,zz); p.keyframe_insert('location', frame=F(t))
    return e, p
def s10(a, b):   # a small syringe lifts a rock with the big one
    studio(); t0, t1 = tm(3,'सिरींजने')-.2, b-.15; ks = [(a, 0), (t0, 0), (t1, 1)]; e1, p1 = syringe(-.62, .15, 1.0, .88, .12, ks); e2, p2 = syringe(.42, .32, .85, .16, .16+.76*(.15/.32)**2*2.2, ks); T = [(-.62,.1,.30),(-.62,.02,.13),(-.10,-.02,.09),(.42,.02,.13),(.42,.1,.30)]; pipe(T, .04, None, simple('#d98a1a', .15, coat=1, name='tubeo')); flow(T, t0, t1, 5, .7, .036)
    boulder((0,0,1.17), .33, 3, p2); ar = arrow([(0,0,1.55),(0,0,1.42),(0,0,1.28)], RED, .035, .09, p1); pop(ar[0], t0-.2); pop(ar[1], t0-.2); eye = (-.1,-4.7,1.7); sg([('छोटी',1.0,WHT)], .55, (-.98,-.1,.62), eye, WHT, t=a+.1); sg([('मोठी',1.0,AMB)], .60, (1.02,-.1,.62), eye, AMB, t=tm(3,'दुसरी')-.05); cam([(a, eye, (0,.1,1.05)), (b, (.08,-4.3,1.5), (.02,.1,1.08))], 29, 9)
def s11(a, b):
    ground(rocks_=30); r = trcfg(op='operator'); jcb.pose(r, F(a), boom=20, dipper=-60, bb=20); jcb.pose(r, F(b), boom=44, dipper=-95, bb=50); cam([(a, (-2.6,-2.9,1.1), (-1.95,0,1.42)), (b, (-3.1,-2.7,1.25), (-2.05,0,1.60))], 30, 4)
# ------------------------------------------------------------------ 4 a straight bar only pokes
def pole(r, a):
    KM = dusty('#121314', .5, .4, coat=0, name='jcbK'); B = r['body']; box('mt', (.26,.40,.75), (-1.02,0,.85), KM, B, .02); pv = empty('pv', (-1.15,0,.98), B); e = spade(pv, 2.0, .9); [prism('ck', [(-.1,-.1),(.35,-.1),(.35,.25),(-.1,.25)], s*.10, s*.13, KM, pv, .006) for s in (-1,1)]; box('lg', (.1,.12,.14), (-1.1,0,.10), KM, pv, .01); jcb.ram('pr', (-1.08,0,1.32), B, (-1.1,0,.14), pv, .55, .05, dusty('#fcb000', .32, .4, coat=.35, name='jcbY'), CHR()); return pv
def s12(a, b):   # it only pokes
    ground(rocks_=40); t = tractor(); drv(t); pv = pole(t, a); ks = [(a, .22)]; hs = [tm(4,'सरळ')-.1, tm(4,'जमिनीत')+.1, tm(4,'टोचू')+.05]
    for h in hs: ks += [(h-.35, .20), (h, -.26), (h+.18, -.26), (h+.42, .10)]
    for q, v in ks: rk(pv, q, None, (0,v,0))
    [dustp((-4.1,0,0), h, .45, 6) for h in hs]; [ell('hol', (-4.05+.12*i,.06*i,.012), (.22,.14,.015), simple('#2a1610', 1, name='hole'), None) for i in (-1,0,1)]; eye = (-6.6,-4.6,1.5); sg([('सरळ दांडा',.8,WHT)], 2.0, (-2.9,.2,2.35), eye, WHT, t=tm(4,'सरळ')-.1); cam([(a, eye, (-2.3,0,.95)), (b, (-6.0,-4.4,1.3), (-2.5,0,.9))], 28, 6)
def s13(a, b):   # soil slides off
    ground(rocks_=40); t = tractor(); drv(t); pv = pole(t, a); t0 = tm(4,'माती')+.1; ks = [(a, -.26), (t0, -.25), (t0+.75, .22), (b, .26)]; [rk(pv, q, None, (0,v,0)) for q, v in ks]; fall({}, t0+.42, 95, lambda x, y: .04, 3, .40, (-3.95,0,.80)); dustp((-4.0,0,.1), t0+.75, .6, 7); env.clods(None, 26, (.35,.30,.01), (.03,.10), SOIL()); [setattr(o, 'location', o.location+Vector((-4.1,0,.03))) for o in starts('cl')[-26:]]
    eye = (-6.4,-3.4,1.25); sg([('माती येत नाही!',.8,RED)], 2.1, (-3.2,.2,2.30), eye, RED, t=tm(4,'भरू')-.25); cam([(a, eye, (-3.0,0,.85)), (b, (-6.0,-3.3,1.2), (-3.0,0,1.05))], 28, 5)
# ------------------------------------------------------------------ 5 three joints
def s14(a, b):   # the straight arm bends at three points
    ground(rocks_=40); r = trcfg(op='operator'); t = tm(5,'तीन')-.1; q = tm(5,'करा'); jcb.pose(r, F(a), boom=14, dipper=0, bb=0); jcb.pose(r, F(t), boom=16, dipper=0, bb=0); jcb.pose(r, F(b-.05), boom=46, dipper=-98, bb=45); eye = (-6.9,-5.4,2.0)
    for i, k in enumerate(('boom','dipper','bbucket')): o = ball((0,-.27,0), .15, AMB, r[k], 1.6); pop(o, t+i*.2)
    sg([('३ सांधे',1.0,AMB)], 2.0, (-2.6,.4,3.75), eye, AMB, t=q-.35); cam([(a, (-7.3,-7.4,2.2), (-3.0,0,1.5)), (b, (-6.6,-5.8,2.0), (-2.7,0,1.8))], 27, 8)
def s15(a, b):   # shoulder, elbow, wrist
    ground(rocks_=30); r = trcfg(); r['root'].location = (3.0,2.6,0); jcb.pose(r, F(a), boom=44, dipper=-80, bb=30); jcb.pose(r, F(b), boom=50, dipper=-98, bb=50); e, arm, o = people.person('sachin', 'm_idle_neutral_01', (0,-1.2,0), -PI/2, F(a)); C.scene.frame_set(int(F(a))); bones(arm, a, b, r); 
def bones(arm, a, b, r):
    """the man holds his arm like the machine's: up from the shoulder, down from the elbow, hand hooked"""
    C.view_layer.update(); P_ = arm.pose.bones; nm = [n for n in ('Bip01 L UpperArm','Bip01 L Forearm','Bip01 L Hand')]
    for n in nm:
        for c in P_[n].constraints: c.mute = True
    root = arm.matrix_world; fwd = Vector((-1,0,0)); T = [Vector((-math.cos(math.radians(38)),-.10,math.sin(math.radians(38)))), Vector((-math.cos(math.radians(-42)),-.05,math.sin(math.radians(-42)))), Vector((-.10,0,-1))]
    for n, d in zip(nm, T):
        C.view_layer.update(); b_ = P_[n]; mw = root @ b_.matrix; hd = mw.translation; ch = (root @ b_.tail)-hd if not b_.children else (root @ b_.children[0].head)-hd; rot = ch.normalized().rotation_difference(d.normalized()); M_ = Matrix.Translation(hd) @ rot.to_matrix().to_4x4() @ Matrix.Translation(-hd) @ mw; b_.matrix = root.inverted() @ M_; C.view_layer.update()
    pts = [root @ P_[n].head for n in nm]; eye = tuple(Vector((pts[1].x-.15, -5.7, 1.75))); L = (('खांदा','खांद्या'),('कोपर','कोपर'),('मनगट','मनगटासारखे')); J = joints(r)
    for i, (p, (tx, w)) in enumerate(zip(pts, L)):
        t = tm(5,w)-.1; o = ball(tuple(p+Vector((0,-.10,0))), .055, AMB, None, 1.5); pop(o, t); q = ball(tuple(J[i]+Vector((0,-.28,0))), .15, AMB, None, 1.5); pop(q, t); s = [(.42,.10),(-.05,.30),(-.36,-.10)][i]; sg([(tx,1.0,AMB)], .50, tuple(p+Vector((s[0],-.25,s[1]))), eye, AMB, t=t)
    cam([(a, eye, (pts[1].x+.25,0,1.45)), (b, (eye[0]+.2,-5.4,1.7), (pts[1].x+.25,0,1.48))], 30, 7, [(a, 4.5), (b, 4.2)])
def s16(a, b):   # one cylinder each
    ground(rocks_=40); r = trcfg(op='operator'); jcb.pose(r, F(a), boom=38, dipper=-80, bb=30); jcb.pose(r, F(b), boom=46, dipper=-98, bb=52); eye = (-5.9,-4.3,1.7); m = K.quiet(simple(AMB, .25, emit=AMB, es=1.2, name='rng'))
    for i, k in enumerate(('boomRA','dipRA','bktRA')): e = next(o for o in D().objects if o.name == k); L = (.50,.85,.95)[i]; g = empty('hl', (0,0,L*.5), e); cyl('hb', (0,0,-L*.44), (0,0,L*.40), .072, m, g, 24, .01); pop(g, tm(5,'स्वतःचं')-.15+i*.25)
    sg([('३ सिलेंडर',1.0,AMB)], 2.0, (-2.5,.4,3.55), eye, AMB, t=tm(5,'सिलेंडर')-.1); cam([(a, eye, (-2.5,0,1.75)), (b, (-5.4,-4.5,1.7), (-2.5,0,1.8))], 28, 6)
TR = (-5.9,-2.75,-.62,.62,.84)
def s17(a, b):   # reach, bend, scoop
    ground(TR); r = trcfg(op='operator'); P_ = soil_in(r); T = [a, tm(5,'लांब')+.35, tm(5,'वाकतो')+.45, tm(5,'घट्ट')+.1, b+.1]; jcb.pose(r, F(T[0]), boom=48, dipper=-105, bb=30); jcb.pose(r, F(T[1]), **{**jcb.REACH, 'boom': 14, 'dipper': -52}); jcb.pose(r, F(T[2]), **jcb.CROWD); jcb.pose(r, F(T[3])+3, **{**jcb.CROWD, 'boom': 34, 'bb': 5}); jcb.pose(r, F(T[4]), **jcb.LIFT)
    for o in P_: [(setattr(o, 'scale', (s*o['s0'],)*3), o.keyframe_insert('scale', frame=F(t))) for t, s in ((a, .01), (T[1]+.2, .05), (T[2], 1))]
    dustp((-3.9,0,0), T[2]-.3, .6, 7); cam([(a, (-7.0,-4.9,1.9), (-2.8,0,1.2)), (b, (-6.2,-4.7,1.7), (-2.7,0,1.35))], 27, 7)
def s18(a, b):
    ground(rocks_=40); r = trcfg(op='operator'); jcb.pose(r, boom=42, dipper=-98, bb=40); J = joints(r); BK = r['bbucket'].matrix_world @ Vector((.25,0,-.1)); eye = (-6.6,-5.0,1.9)
    for tx, w, p, s, c in (('boom','boom',(J[0]+J[1])/2,(1.0,0,1.25),AMB),('dipper','dipper',(J[1]+J[2])/2,(-.35,-.1,1.25),SKYB),('bucket','bucket',BK,(1.55,-.6,-.25),GRN)): t = tm(5,w)-.1; q = p+Vector(s); l = leader(tuple(p+Vector((0,-.15,0))), tuple(p+Vector(s)*(.55 if tx == 'bucket' else .80)), c, .020); pop(l, t, .2) if False else vis(l, [(a-1, False), (t, True)]); sg([(tx,1.0,c)], 1.25, tuple(q+Vector((0,-.05,0))), eye, c, t=t)
    cam([(a, eye, (-2.7,0,1.65)), (b, (-6.1,-5.2,1.9), (-2.7,0,1.7))], 27, 8)
# ------------------------------------------------------------------ 6 the rock pulls the tractor
def s19(a, b):
    ground(TR); r = trcfg(op='operator'); P_ = soil_in(r); jcb.dig(r, F(a-.95), .75, -62, P_); dustp((-3.8,0,0), a+.1, .7, 7); cam([(a, (-6.2,-3.0,.75), (-3.0,0,1.0)), (b, (-6.0,-3.3,.9), (-2.8,0,1.55))], 27, 5)
def pull(r, ks):
    """root slides and pitches: (t, dx, pitch rad); the front axle is the hinge"""
    for t, dx, p in ks: v = Vector((2.02,0,.40)); q = Matrix.Rotation(p, 3, 'Y') @ v; r['root'].location = (dx+v.x-q.x, 0, v.z-q.z); r['root'].rotation_euler = (0,p,0); [r['root'].keyframe_insert(x, frame=F(t)) for x in ('location','rotation_euler')]
def rockset(): boulder((-4.55,.0,-.15), 1.05, 3, squash=.85); [boulder((-4.6+x,y,-.06), s, k) for x, y, s, k in ((-.9,.8,.35,5),(.7,.95,.25,6),(-.6,-.9,.28,7))]
def s20(a, b):
    ground(rocks_=50); rockset(); r = trcfg(stab=True); drv(r); jcb.pose(r, stab=-.06); jcb.pose(r, F(a), boom=20, dipper=-62, bb=40); jcb.pose(r, F(b), boom=17, dipper=-70, bb=46); t = tm(6,'अख्खा')-.1; pull(r, [(a, 0, 0), (t, 0, 0), (t+.5, -.28, .03), (tm(6,'खेचला')+.3, -.62, .10), (b, -.75, .11)])
    [dustp((x,-.9,0), t+.2+i*.3, .55, 6) for i, x in enumerate((0,2.0,-.3))]; ar = arrow([(.4,-1.6,.35),(-.6,-1.6,.35),(-1.7,-1.6,.35)], RED, .07, .19); grow(ar, tm(6,'मागे')-.15, tm(6,'खेचला')+.1); cam([(a, (-5.6,-7.2,1.8), (-2.0,0,1.0)), (b, (-6.0,-7.0,1.5), (-2.5,0,1.05))], 27, 8)
def s21(a, b):
    ground(rocks_=50); rockset(); r = trcfg(stab=True); drv(r); jcb.pose(r, stab=-.06); jcb.pose(r, boom=17, dipper=-70, bb=46); pull(r, [(a, -.75, .09), (b, -.80, .15)]); w = r['wheels'][1][0]; spin(w, a-.1, b+.1, -.35); eye = (-2.9,-4.6,.42); sg([('टायर हवेत!',.9,RED)], 1.7, (-.75,-.9,2.35), eye, RED, t=tm(6,'हवेत')-.1); cam([(a, eye, (-.55,-.4,1.02)), (b, (-2.5,-4.3,.36), (-.55,-.4,1.08))], 28, 5)
# ------------------------------------------------------------------ 7 legs and the front bucket
def legs(a, b, op=True):
    ground(rocks_=50); r = trcfg(stab=True); drv(r); jcb.pose(r, boom=44, dipper=-112, bb=30); return r
def liftoff(r, ks):   # (t, leg metres, body lift metres)
    for t, s, h in ks: jcb.pose(r, F(t), stab=s); p = math.atan2(h, 2.02); v = Vector((2.02,0,.40)); q = Matrix.Rotation(p, 3, 'Y') @ v; r['root'].location = (v.x-q.x, 0, v.z-q.z); r['root'].rotation_euler = (0,p,0); [r['root'].keyframe_insert(x, frame=F(t)) for x in ('location','rotation_euler')]
def s22(a, b):
    r = legs(a, b); t = tm(7,'दोन')-.1; m = K.quiet(simple(GRN, .3, emit=GRN, es=.8, name='lgl')); liftoff(r, [(a, -.10, 0), (t, -.10, 0), (tm(7,'लावा')+.1, .20, 0), (b, .205, 0)]); [dustp((-1.0,s*1.02,0), tm(7,'लावा')+.05, .4, 6) for s in (-1,1)]; eye = (-5.6,-3.6,1.5); sg([('हायड्रॉलिक पाय',.8,GRN)], 2.1, (-1.2,0,3.45) if False else (-1.0,-.3,2.55), eye, GRN, t=tm(7,'हायड्रॉलिक')-.1); cam([(a, eye, (-1.2,0,1.15)), (b, (-5.0,-3.7,1.3), (-1.2,0,1.2))], 28, 6)
def s23(a, b):   # feet press, the tyre leaves the ground
    r = legs(a, b); t = tm(7,'मागचे')-.15; liftoff(r, [(a, .19, 0), (t, .21, 0), (b-.2, .447, .143), (b, .447, .143)]); ar = arrow([(-.15,-1.45,.15),(-.15,-1.45,.5),(-.15,-1.45,.95)], GRN, .05, .14); grow(ar, tm(7,'टायरच')-.1, tm(7,'उचलतात')+.1); dustp((-1.0,-1.02,0), a+.15, .35, 5); cam([(a, (-2.7,-4.0,.55), (-.50,-.5,.72)), (b, (-2.4,-3.8,.40), (-.50,-.5,.80))], 28, 4)
def s24(a, b):
    ground(TR); r = trcfg(stab=True); drv(r); liftoff(r, [(a, .447, .143)]); P_ = soil_in(r); T0_ = F(a-1.0); jcb.dig(r, T0_, 1.0, -62, P_); cam([(a, (-6.2,-5.8,1.7), (-1.9,0,1.25)), (b, (-6.6,-4.6,1.5), (-1.9,0,1.3))], 27, 7)
def s25(a, b):   # weight in front
    ground(rocks_=50); r = machine(load=False, op='operator'); jcb.pose(r, stab=.23, boom=44, dipper=-100, bb=40); t = tm(7,'जड')+.05; r['root'].rotation_euler = (0,-.05,0); [rk(r['root'], q, (0,0,z), (0,p,0)) for q, p, z in ((a, -.055, .10), (tm(7,'पुढे'), -.075, .10), (t+.22, -.075, .10), (t+.38, .015, .04), (t+.55, -.004, .02), (b, 0, .02))]; I = simple('#3a3d42', .45, .9, bump=.4, name='iron'); g = empty('wt', (3.05,0,.95), r['body']); box('w', (.55,1.15,.70), (0,0,0), I, g, .05, seg=4); label('वजन', .17, (0,-.578,.0), (PI/2,0,0), '#ffd23f', g); label('वजन', .30, (.282,0,0), (PI/2,0,PI/2), '#ffd23f', g)
    keys(g, 'location', [(t-.25, (3.05,0,4.2)), (t+.22, (3.05,0,.95))]); vis(g, [(a-1, False), (t-.25, True)]); dustp((2.6,-.6,0), t+.25, .6, 7); cam([(a, (6.6,-6.8,2.2), (.7,0,1.2)), (b, (6.9,-5.8,1.9), (.9,0,1.15))], 27, 8)
def s26(a, b):   # not dead iron: a working bucket
    ground(rocks_=30); r = machine(back=True, op='operator'); jcb.pose(r, arm=-3, bucket=-2, slew=0, boom=72, dipper=-128, bb=-22, stab=0); x0, x1 = -1.6, .6; t0 = tm(7,'तर')-.4; r['root'].rotation_euler[2] = 0; jcb.drive(r, F(a), x0, F(t0), x0+.15, 0); jcb.drive(r, F(b), x1, F(b+.3), x1+.3, 0); so = SOIL(); p = env.pile((0,0,0), 1.35, .95, 4, so); p.scale = (.95,1.25,1); keys(p, 'location', [(a, (4.05+x0,0,-.02)), (t0, (4.05+x0+.15,0,-.02)), (b, (4.05+x1,0,-.02))], True)
    [dustp((3.2+i*.5,-1.0,0), t0+.3+i*.4, .7, 6) for i in range(4)]; eye = (7.0,-5.6,2.1); cam([(a, eye, (1.0,0,.95)), (b, (7.6,-4.6,1.9), (2.0,0,.95))], 27, 8)
def s27(a, b):
    ground(rocks_=30); r = machine(op='operator'); jcb.pose(r, F(a), arm=6, bucket=22, slew=0, boom=72, dipper=-128, bb=-22, stab=0); jcb.pose(r, F(b), arm=30, bucket=30); so = SOIL(); p = env.pile((.42,0,.05), .62, .55, 4, so, 40); p.parent = r['bucket']; p.scale = (.7,1.6,.9); cam([(a, (7.2,-3.8,1.0), (2.2,0,1.35)), (b, (7.0,-3.1,.9), (2.2,0,1.7))], 28, 6)
# ------------------------------------------------------------------ 8 where to put the soil
def s28(a, b):
    ground(TR); r = machine(op='operator'); soil_in(r); jcb.pose(r, F(a), arm=0, bucket=0, stab=.24, **{**jcb.LIFT, 'boom': 40}); jcb.pose(r, F(b), **jcb.LIFT); eye = (-7.2,-5.4,1.6); sg([('कुठे?',1.0,RED)], 1.6, (-3.2,.1,3.75), eye, RED, t=tm(8,'कुठे')-.15); cam([(a, eye, (-2.4,0,1.5)), (b, (-6.6,-5.4,1.5), (-2.5,0,1.7))], 27, 7)
def pit(x, y): return -.78 if TR[0]+.2 < x < TR[1]-.2 and abs(y) < .45 else .04
def s29(a, b):   # up and down only: back into the same pit
    h = ground(TR); r = machine(op='operator'); P_ = soil_in(r); T = [a, tm(8,'फक्त'), tm(8,'वर-खाली')+.05, tm(8,'हलला'), tm(8,'तर')+.05, b]; jcb.pose(r, arm=0, bucket=0, stab=.24, slew=0); A_ = [dict(boom=56, dipper=-110, bb=0), dict(boom=62, dipper=-108, bb=0), dict(boom=40, dipper=-104, bb=4), dict(boom=60, dipper=-100, bb=5), dict(boom=58, dipper=-96, bb=104), dict(boom=57, dipper=-96, bb=112)]; [jcb.pose(r, F(t), **q) for t, q in zip(T, A_)]; td = T[4]-.12
    for o in P_: [(setattr(o, 'scale', (s*o['s0'],)*3), o.keyframe_insert('scale', frame=F(t))) for t, s in ((a, 1), (td, 1), (td+.35, .01))]
    fall(r, td, 85, pit, 2, .25); eye = (-7.3,-4.6,2.7); sg([('परत त्याच खड्ड्यात!',.8,RED)], 2.5, (-3.0,.2,3.75), eye, RED, t=tm(8,'परत')-.1); cam([(a, eye, (-3.0,0,1.45)), (b, (-6.7,-4.4,2.7), (-3.2,0,1.42))], 26, 7)
# ------------------------------------------------------------------ 9 swing
def s30(a, b):   # hinge and the two side cylinders
    ground(rocks_=30); r = machine(op='operator', swing=True); m = K.quiet(simple(AMB, .25, emit=AMB, es=1.2, name='rng')); jcb.pose(r, arm=0, bucket=0, stab=.24, boom=60, dipper=-120, bb=0); [jcb.pose(r, F(t), slew=v) for t, v in ((a, -42), (tm(9,'लावा')-.1, -42), (tm(9,'लावा')+.40, -8), (b, -46))]
    eye = (-3.0,-3.7,2.5); g = empty('hg', (.10,0,.30), r['slew']); cyl('h', (0,0,-.52), (0,0,.50), .105, K.quiet(simple(GRN, .3, emit=GRN, es=.8, name='hng')), g, 28, .02); pop(g, tm(9,'बिजागरी')-.1); sg([('बिजागरी',.9,GRN)], .95, (-1.35,-.75,1.98), eye, GRN, t=tm(9,'बिजागरी')-.05, out=tm(9,'दोन')-.1)
    for i, k in enumerate(('swg1A','swg-1A')): e = next(o for o in D().objects if o.name == k); q = empty('hl', (0,0,.17), e); cyl('hb', (0,0,-.17), (0,0,.15), .062, m, q, 24, .01); pop(q, tm(9,'दोन')-.1+i*.2)
    sg([('२ सिलेंडर्स',.9,AMB)], 1.05, (-1.35,-.75,1.98), eye, AMB, t=tm(9,'दोन')); cam([(a, eye, (-1.25,0,.95)), (b, (-2.8,-3.3,2.35), (-1.25,0,1.0))], 30, 6)
def swset(truck_=True, op='operator'):
    ground((-5.9,-2.9,-.62,.62,.84), rocks_=20); r = machine(op=op, swing=True); jcb.pose(r, arm=0, bucket=0, stab=.24)
    if truck_: e, bd = env.tipper((-.10,3.55,0), 0, True, .35, '#1f5f97'); e.scale = (.84,)*3
    return r
HI_ = dict(boom=69, dipper=-74, bb=-2); HD_ = dict(boom=67, dipper=-66, bb=112)
def s31(a, b):   # half a circle, into the truck
    r = swset(); P_ = soil_in(r); t0, t1 = tm(9,'हात')-.1, tm(9,'थेट')+.25; td = tm(9,'माती')-.05; jcb.pose(r, F(a), slew=84, **HI_); jcb.pose(r, F(t0), slew=84, **HI_); jcb.pose(r, F(t1), slew=-86, **HI_); jcb.pose(r, F(td-.2), slew=-88, **HI_); jcb.pose(r, F(td+.25), slew=-88, **HD_); jcb.pose(r, F(b), slew=-88, **HD_)
    for o in P_: [(setattr(o, 'scale', (s*o['s0'],)*3), o.keyframe_insert('scale', frame=F(t))) for t, s in ((a, 1), (td+.02, 1), (td+.35, .01))]
    fall(r, td, 80, lambda x, y: 1.75, 2, .25); R_ = 3.3; m = K.quiet(simple(AMB, .3, emit=AMB, es=1.3, name='arcm')); arc = tube('arc', [(-1.12-R_*math.cos(q), -R_*math.sin(q), .12) for q in np.linspace(PI/2, -PI/2, 40)], .045, m, None, 3); arc.data.bevel_factor_mapping_end = 'SPLINE'
    for t, v in ((a, 0), (t0, .02), (t1, 1)): arc.data.bevel_factor_end = v; arc.data.keyframe_insert('bevel_factor_end', frame=F(t))
    eye = (-9.4,-4.2,4.9); sg([('१८०°',1.0,AMB)], 1.7, (-4.7,0,.95), eye, AMB, t=tm(9,'एकशे')-.1, out=tm(9,'माती')-.15); cam([(a, eye, (-1.4,-.4,1.1)), (b, (-8.4,-3.6,4.6), (-1.4,1.3,1.3))], 25, 9)
def s32(a, b):
    r = swset(); jcb.pose(r, F(a), slew=-55, **HI_); jcb.pose(r, F(b), slew=50, **HI_); cam([(a, (-5.6,-2.2,7.2), (-1.3,0,.7)), (b, (-5.0,-1.2,7.0), (-1.3,0,.7))], 26, 9)
# ------------------------------------------------------------------ 10 one seat, one pump, one switchboard
def s33(a, b):
    ground(rocks_=60); r = machine(op=None); jcb.pose(r, F(a), arm=2, bucket=10, slew=0, stab=0, boom=44, dipper=-100, bb=30); jcb.pose(r, F(tm(10,'लोडर')+.3), arm=20, bucket=26); jcb.pose(r, F(tm(10,'मागे')), boom=44, dipper=-100, bb=30); jcb.pose(r, F(tm(10,'हात')+.4), boom=26, dipper=-70, bb=55); t = tm(10,'ड्रायव्हर')-.15
    A_, B_ = [people.person('operator', c, (x,-2.15,0), rt, F(a)) for c, x, rt in (('m_idle_neutral_01',1.5,.35),('m_idle_neutral_03',-1.0,-.3))]; [(rk(q[0], a-.1, (q[0].location.x,0,-3)), rk(q[0], t-.02, (q[0].location.x,0,-3)), rk(q[0], t, (q[0].location.x,-2.15,0)), pop(q[0], t)) for q in ()]
    eye = (.6,-10.4,2.5); sg([('पुढे: लोडर',.8,GRN)], 1.9, (2.5,-.4,2.75), eye, GRN, t=tm(10,'लोडर')-.1, out=t-.1); sg([('मागे: हात',.8,SKYB)], 1.8, (-1.9,-.4,3.25), eye, SKYB, t=tm(10,'खोदणारा')-.1, out=t-.1); sg([('२ ड्रायव्हर?',1.0,RED)], 2.3, (.25,-1.2,3.55), eye, RED, t=t); cam([(a, eye, (.2,0,1.45)), (b, (.4,-9.2,2.2), (.2,0,1.5))], 26, 10)
def s34(a, b):   # one seat that turns
    ground(rocks_=30); r = jcb.build(dust=.3, plate='MH 12 PE 3399', baked=False); B = r['body']; C.view_layer.update(); label('प्रतिक्षा अर्थमूव्हर्स', .115, (.748,0,2.60), (PI/2-.08,0,PI/2), '#fff7e0', B, bg='#a3141d', pad=(1.6,.30), rad=.12); piv = empty('piv', (-.12,0,0), B); jcb.pose(r, arm=4, bucket=12, slew=0, stab=0, boom=52, dipper=-112, bb=10)
    for o in starts('seat'):
        if o.type == 'MESH': o.parent = piv; o.location.x += .12
    e, ar, o = people.person('operator', 'm_sit_chair_idle_neutral_01', (0,0,0), 0); e.parent = piv; e.location = (.02,0,.955); e.rotation_euler = (0,0,PI/2); bake(r['root']); t1, t2 = tm(10,'गोल')-.1, tm(10,'वळून'); [rk(piv, t, None, (0,0,v)) for t, v in ((a, 0), (t1, 0), (tm(10,'बनवा')+.3, 2*PI), (tm(10,'मागे',1)-.05, 2*PI), (t2+.25, 3*PI), (b, 3*PI))]
    eye = (-.5,-5.4,2.4); m = AMB; q = arrow([(-.12+.62*math.cos(x),.62*math.sin(x),1.02) for x in np.linspace(-2.6, 1.6, 26)], AMB, .03, .08); grow(q, t1, tm(10,'बनवा')); sg([('पुढे: चालवा',.85,GRN)], 1.4, (.25,-1.1,3.05), eye, GRN, t=tm(10,'पुढे',1)-.08, out=tm(10,'मागे',1)-.08); sg([('मागे: खोदा',.85,SKYB)], 1.4, (-.45,-1.1,3.05), eye, SKYB, t=tm(10,'मागे',1)-.05); cam([(a, eye, (-.02,0,1.80)), (b, (-.2,-5.0,2.3), (-.02,0,1.85))], 28, 7)
def board(a, b, sel):
    """control valve cut open: one pump below, three spools, three hoses to three small cylinders, levers on top. sel = [(t, which spool is open or -1)]"""
    studio(); BK = dusty('#3f454c', .4, .1, metal=.7, coat=0, name='vlv'); X = (-.62, 0, .62); box('vb', (1.95,.42,.62), (0,.30,1.02), BK, None, .03, seg=3); box('vw', (1.80,.02,.48), (0,.085,1.02), simple('#15181b', .5, name='vlk'), None, .01); box('gal', (1.78,.02,.075), (0,.070,.85), OIL(), None, .004); [cyl('bo', (x,.10,z), (x,.05,z), .035, STEEL(), None, 6, .004) for x in (-.92,.92) for z in (.77,1.27)]
    [box('pst', (.09,.09,.78), (x,.34,.37), BK, None, .012) for x in (-.86,.86)]
    e, (g1, g2) = pump((0,.10,.30)); e.scale = (.62,)*3; spin(g1, a-.05, b+.05, .55); g2.rotation_euler[1] = 0
    for t, v in ((a-.05, PI/11), (b+.05, PI/11-2*PI*.55*(b-a+.1))): g2.rotation_euler[1] = v; g2.keyframe_insert('rotation_euler', index=1, frame=F(t))
    linear(g2); HP = [(.10,.10,.30),(.40,.0,.32),(.44,-.02,.56),(.18,.0,.74),(.10,.06,.85)]; pipe(HP, .032); flow(HP, a, b+.1, 4, .7, .032); CL = (AMB, SKYB, GRN)
    for i, x in enumerate(X):
        sp = empty('spl', (x,.055,1.02)); cyl('s', (0,0,-.20), (0,0,.30), .040, CHR(), sp, 24, .004); [cyl('sl', (0,0,z), (0,0,z+.09), .062, CHR(), sp, 24, .004) for z in (-.14,.02,.17)]; pv = empty('lv', (x,.10,1.44)); cyl('lr', (0,0,-.10), (0,0,.42), .020, STEEL(), pv, 16, .003); ell('lk', (0,0,.46), (.065,.065,.075), simple(('#e8a20c','#2f8fd0','#2fa65a')[i], .25, coat=.6, name='knb%d' % i), pv, 24); cyl('bt', (x,.10,1.32), (x,.10,1.42), .060, BLK(), None, 20, .012, .035)
        yk = (-.06+.0, .30); H = [(x+.13,.06,1.02),(x+.21,-.05,1.10),(x+.19,.18,1.52),(x+.17,.50,1.95),(x+.02,.58,2.18)]; pipe(H, .028); c = cutcyl((x,.55,2.20), .52, .085, None, (0,-PI/2,0)); ks = [(a, .06)]; st = .06
        for j, (t, s) in enumerate(sel):
            te = sel[j+1][0] if j+1 < len(sel) else b; o_ = s == i
            for q, v in ((t-.12, None), (t+.10, .085 if o_ else 0)):
                if v is not None: keys(sp, 'location', [(q, (x,.055,1.02+v))]); keys(pv, 'rotation_euler', [(q, (.42 if o_ else 0,0,0))])
            keys(sp, 'location', [(te-.12, (x,.055,1.02+(.085 if o_ else 0)))]); keys(pv, 'rotation_euler', [(te-.12, (.42 if o_ else 0,0,0))])
            if o_: ks += [(t+.1, st)]; st = .92; ks += [(te-.05, st)]; flow([(0,.05,.85),(x*.5,.05,.85),(x,.05,.86),(x+.02,.02,.95)]+H, t+.05, te, 9, 1.1, .030, CL[i])
        stroke(c, ks)
def s35(a, b):
    t1, t2, t3 = tm(10,'पंपाचं')+.2, tm(10,'हव्या')-.1, tm(10,'नळीत'); board(a, b, [(a-.1, -1), (t1, 0), (t2, 1), (t3, 2)]); eye = (-.1,-5.6,2.1); sg([('एकच पंप',.8,AMB)], .85, (-.72,-.2,.30), eye, AMB, t=tm(10,'पंपाचं')-.1); cam([(a, (0,-4.9,1.2), (0,.2,.85)), (t1, (0,-5.3,1.7), (0,.2,1.30)), (b, (.1,-5.2,1.8), (0,.2,1.42))], 28, 10)
def s36(a, b):
    board(a, b, [(a-.1, 1), (tm(10,'स्विचबोर्ड')-.1, 0)]); eye = (-1.3,-3.8,2.3); sg([('स्विचबोर्ड',.9,AMB)], 1.0, (-.27,-.25,.64), eye, AMB, t=tm(10,'स्विचबोर्ड')-.08); cam([(a, eye, (0,.1,1.42)), (b, (-.9,-3.9,2.1), (0,.1,1.42))], 28, 8)
def s37(a, b): board(a, b, [(a-.1, 0), (a+.75, 2), (a+1.5, 1)]); cam([(a, (1.1,-4.7,1.7), (0,.2,1.36)), (b, (.5,-4.9,1.7), (0,.2,1.36))], 28, 8)
# ------------------------------------------------------------------ 11 the real name
def hero(op='operator'): ground(rocks_=40, tracks=True); r = machine(op=op, swing=True, dust=.22); return r
def s38(a, b):
    r = hero(); jcb.pose(r, arm=6, bucket=18, slew=0, stab=0, boom=66, dipper=-124, bb=-10); eye = (6.9,-6.6,1.6); sg([('नाव: JCB ?',.9,RED)], 2.2, (.2,-.1,3.65), eye, RED, t=tm(11,'JCB')-.1, out=tm(11,'ती')-.05); sg([('JCB = कंपनी',.9,AMB)], 2.4, (.2,-.1,3.65), eye, AMB, t=tm(11,'ती')); cam([(a, (7.4,-7.2,1.7), (1.1,0,1.45)), (b, (8.2,-5.4,1.4), (1.4,0,1.55))], 27, 9)
def s39(a, b):
    r = hero(); jcb.pose(r, F(a), arm=10, bucket=20, slew=0, stab=.24, boom=48, dipper=-100, bb=30); jcb.pose(r, F(b), arm=26, bucket=30, boom=36, dipper=-78, bb=48); cam([(a, (-1.2,-12.2,2.4), (-.3,0,1.2)), (b, (.4,-11.2,2.0), (-.3,0,1.2))], 26, 10)
def s40(a, b):   # everything at work, once more
    r = swset(); P_ = soil_in(r); jcb.pose(r, arm=6, bucket=14); jcb.pose(r, F(a), slew=60, **HI_); jcb.pose(r, F(b), slew=-60, **HI_); eye = (-8.6,-6.6,3.0); sg([('JCB कसा बनवतात?',.9,AMB)], 3.0, (-1.6,-.6,4.35), eye, AMB, t=tm(12,'JCB')-.15); cam([(a, eye, (-1.2,0,1.75)), (b, (-9.0,-5.4,2.8), (-1.2,0,1.8))], 25, 10)
def s41(a, b):   # ends exactly on frame 1 of the reel
    ground(); t = tractor(); drv(t); cam([(a, (-2.5,-8.6,1.5), (.4,0,1.0)), (b, *C0)], 30, 8)
# ------------------------------------------------------------------ driver
def make(name):
    reset(); bpy.app.handlers.frame_change_pre.clear(); a, b = CUTS[name]; K.T0[0] = a; globals()[name](a, b); setup(720, 1280, 5); s = C.scene; s.cycles.use_light_tree = False; s.cycles.transparent_max_bounces = 10; s.frame_start = 1
    if any(o.get('face') for o in D().objects): K.face_cam() if hasattr(K, 'face_cam') else None; s.cycles.transparent_max_bounces = 40
    return a, b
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

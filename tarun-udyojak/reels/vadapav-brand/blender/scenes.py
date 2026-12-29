"""38 shots of the vadapav-brand reel ("Miniature Dukaan" style). Cues are word times from shots.json (see ../timing.py), so a new voiceover re-times the animation by itself.
usage: python3 scenes.py <shot> still <out.png> <frac,frac..> [w h spp] | python3 scenes.py <shot> render <outdir> [w h spp] [f0 f1 [step]]"""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import props; from props import *
SJ = json.load(open(HERE+'/shots.json')); CUTS = {k: tuple(v) for k, v in SJ['cuts'].items()}; NOW = ['s01']
def w(txt, end=False):
    """start (or end) second of the first word of this shot that contains txt"""
    for t, a, e, s in SJ['words']:
        if s == NOW[0] and txt in t: return e if end else a
    raise KeyError((NOW[0], txt))
_light = kit._light
def hide(o, ks):
    """ks = [(sec, hidden)] for o and all its children"""
    for q in [o]+list(o.children_recursive):
        for t, h in ks: q.hide_render = h; q.keyframe_insert('hide_render', frame=F(t))
def burst(p, t0, d=.9, m=None, n=160, v=1.0, seed=1, s=.0010, k=10, up=1.0, sx=1.0):
    """crumbs thrown out from p at t0 on ballistic arcs"""
    r = np.random.default_rng(seed); bv, bf = kit._blob(s, s*.8, s*.6, 6, 4)
    for c in range(k):
        a = 2*PI*c/k+r.uniform(-.3, .3); vx, vy, vz = v*r.uniform(.25, .6)*math.cos(a)*sx, v*r.uniform(.25, .6)*math.sin(a), v*up*r.uniform(.5, 1.1); q = n//k; P = r.normal(size=(q, 3))*.018*(1+v); nr = r.normal(size=(q, 3)); nr /= np.linalg.norm(nr, axis=1, keepdims=True); V, Fc = kit._merge(bv, bf, kit._mats(kit._basis(nr, r.uniform(0, 6.28, q), np.full(q, .4), r), P, r.uniform(.4, 1.5, q))); o = kit._obj('bst', V, Fc, m[c % len(m)] if isinstance(m, list) else m, None); w_ = r.uniform(-4, 4, 3)
        for i in range(9): u = i/8*d; o.location = (p[0]+vx*u, p[1]+vy*u, max(p[2]+vz*u-2.2*u*u, .002)); o.scale = (1+.9*u,)*3; o.rotation_euler = tuple(w_*u); [o.keyframe_insert(x, frame=F(t0+u)) for x in ('location', 'scale', 'rotation_euler')]
        hide(o, [(t0-9, True), (t0, False)])
def shake(o, t0, t1, amp=.003, hz=16):
    L = tuple(o.location)
    for i in range(int((t1-t0)*hz)+1): k = 1-i/((t1-t0)*hz+1); o.location = (L[0]+amp*k*(1 if i % 2 else -1), L[1], L[2]); o.keyframe_insert('location', frame=F(t0+i/hz))
    o.location = L; o.keyframe_insert('location', frame=F(t1+.05))
def dash(e, t, d, lean=-.3):
    """runs in, brakes, rocks upright"""
    L = tuple(e.location); z = e.rotation_euler[2]; keys(e, 'location', [(t-.32, (L[0]+d,L[1],L[2])), (t, L)]); keys(e, 'rotation_euler', [(t-.32, (0,lean,z)), (t-.06, (0,lean,z)), (t+.07, (0,-lean*.55,z)), (t+.16, (0,lean*.2,z)), (t+.24, (0,0,z))])
def flash(t, d=.10, e=60):
    o = _light('AREA', C.scene.camera.location, 0, '#ffffff', .3, (0,0,.05)); o.visible_camera = False
    for tt, v in ((t-.034, 0), (t, e), (t+d, 0)): o.data.energy = v; o.data.keyframe_insert('energy', frame=F(tt))
def plinth(loc, R=.06, h=.03, m=None): e = empty('pln', loc); revolve('p', [(.001,0),(R,0),(R,h-.004),(R-.003,h),(.001,h)], m or pcoat(CREAM, .35), e, 72, axis='Z', angle=40); revolve('pb', [(R,h*.30),(R+.0025,h*.36),(R+.0025,h*.50),(R,h*.56)], brass(), e, 72, axis='Z'); return e
def tick(loc, parent=None, s=1.0, rot=(1.1,0,0)): tk = empty('tk', loc, parent, rot); tk.scale = (s,)*3; revolve('d', [(.001,.006),(.038,.006),(.040,.003),(.038,0),(.001,-.002)], simple('#2f9a3a', .3, coat=.6, name='tickg'), tk, 48, axis='Z'); [box('t', s_, l_, pcoat(), tk, .002, (0,0,r_)) for s_, l_, r_ in (((.022,.008,.004),(-.012,-.005,.008),-.8), ((.040,.008,.004),(.008,.003,.008),.85))]; return tk
def mini(k=.15, loc=(0,0,0), rot=0, a=0, b=3, **kw): e = empty('mini', loc, None, (0,0,rot)); e.scale = (k,)*3; return e, counter(e, t=(a, b), lamps=.04, **kw)
def street(mood='day'):
    """full-size street with office blocks behind"""
    studio('day' if mood == 'day' else 'dawn', table=False, back=False, k=.6); skyg(*{'day': ('#ffeccb','#bcd8d2','#5fa0a8')}.get(mood, ('#ff9c4c','#c2564a','#40264f'))); mesh('fl', [(-16,-16,0),(16,-16,0),(16,16,0),(-16,16,0)], [(0,1,2,3)], textured('paving-color.jpg', 'paving-normal.jpg', .42, .55, '#a39a8c', .8, 'FLAT', .8), smooth=False)
    for i, (x, h, c) in enumerate(((-6.4,.62,'#3f7f86'),(-3.9,.86,'#b0572f'),(-1.5,.70,'#2f6a5a'),(1.2,.98,'#3f7f86'),(3.8,.72,'#c98a2a'),(6.3,.90,'#7a4a5a'))): tower((x,6.6+.5*(i % 2),0), None, .27, .16, h, c, i+2, None, 8.4)
    area((1.8,-4.4,3.6), 170, '#fff0dc', 2.2, (0,0,1.3)); area((-3.2,-3.8,2.6), 120, '#ffe0c0', 2.2, (0,0,1.2)); area((.3,-.35,2.60), 60, '#ffd9a0', 1.2, (0,.5,1.0))
def closeset(mood='warm'):
    """close set inside the counter: red tiles below, cream boards and a shelf behind"""
    studio(mood, table=False, back=False, k=.62); box('tp', (3,.80,.05), (0,.05,-.025), walnut('#7a4a2b', 1.6), None, .008); box('ed', (3,.012,.018), (0,-.352,-.02), brass(), None, .003); box('ct', (3,.60,1.2), (0,.0,-.65), tiles(), None, 0); box('bk', (4,.05,3), (0,1.05,.6), boards(), None, 0); area((.9,-1.0,1.3), 13, '#ffeed8', .8, (0,0,.15)); area((-1.0,-.5,.8), 7, '#ffe2c0', .7, (0,0,.15))
# ------------------------------------------------------------------ hook
def s01(a, b):   # the vada slams into the pav, chutney flies
    studio('dawn'); e, P = vadapav((0,0,0), rot=.12, parts=True, chil=False); tv, tl = w('वडापावचा')-.05, w('वडापावचा')+.30; v, l = P['vada'], P['lid']; L = tuple(v.location); keys(v, 'location', [(a, (.0,0,L[2]+.115)), (tv-.12, (0,0,L[2]+.085)), (tv, L), (tv+.05, (L[0],L[1],L[2]-.003)), (tv+.12, L)]); keys(v, 'rotation_euler', [(a, (.9,.5,0)), (tv, (0,0,1.3))]); M = tuple(l.location); keys(l, 'location', [(a, (M[0]+.02,M[1],M[2]+.20)), (tl-.16, (M[0]+.01,M[1],M[2]+.15)), (tl, (M[0],M[1],M[2]-.004)), (tl+.06, (M[0],M[1],M[2]+.006)), (tl+.14, M)]); keys(l, 'rotation_euler', [(a, (-.5,.35,.2)), (tl-.16, (-.3,.2,.1)), (tl, (-.06,0,0))])
    burst((0,0,.035), tv, 1.1, [LAL(), CHUT(), simple('#f0a92a', .5, name='sevb')], 900, .62, 3, .0014); burst((0,-.01,.06), tl, 1.0, [LAL(), simple('#f0a92a', .5, name='sevb')], 260, .5, 7, up=.8)
    r = np.random.default_rng(4)
    for i in range(9): q = vada((0,0,0), None, i, .9); x, y = r.uniform(-.28, .28), r.uniform(.22, .6); z0 = r.uniform(.2, .75); keys(q, 'location', [(a-.1, (x,y,z0+.30)), (b, (x*1.05,y,z0-.62))], True); keys(q, 'rotation_euler', [(a, tuple(r.uniform(-1, 1, 3))), (b, tuple(r.uniform(-4, 4, 3)))])
    for i in range(6): q = chilli((0,0,0), None, .07, seed=i, col='red' if i % 3 == 0 else None); x, y = r.uniform(-.20, .20), r.uniform(.05, .3)*(1 if i else -.4); z0 = r.uniform(.15, .5); keys(q, 'location', [(a-.1, (x,y,z0+.25)), (b, (x,y,z0-.7))], True); keys(q, 'rotation_euler', [(a, tuple(r.uniform(-2, 2, 3))), (b, tuple(r.uniform(-5, 5, 3)))])
    chilli((.085,-.045,.006), None, .070, (0,1.45,-.7), .16, fried=True); steam((0,.01,.07), .15, .26, (a, b), .5, on=tl+.05); cam([(a, (.13,-.40,.17), (0,0,.085)), (tv, (.08,-.36,.12), (0,0,.066)), (b, (-.05,-.40,.105), (0,0,.050))], 50, 3.4, (0,-.03,.05))
def s02(a, b):   # five identical 15-rupee carts, then the dominoes fall
    studio('day'); t = w('स्पर्धा')+.12; X = [(-.56+.28*i) for i in range(5)]; E = []
    for i, x in enumerate(X): e = empty('ct', (x,.05+.04*(i % 2),0), None, (0,0,.10)); e.scale = (.150,)*3; cart(e, ('#8f8a80','#847a70','#98938a')[i % 3]); E.append(e); pop(e, a-.12+i*.05, .26); tt = t+i*.055; L = tuple(e.location); keys(e, 'rotation_euler', [(tt, (0,0,.10)), (tt+.14, (0,.55,.10)), (tt+.26, (0,1.52,.10)), (tt+.33, (0,1.42,.10)), (tt+.40, (0,1.52,.10))]); keys(e, 'location', [(tt, L), (tt+.14, (L[0]+.03,L[1],.045)), (tt+.26, (L[0]+.07,L[1],.095))])
    [burst((x+.16,-.02,.01), t+.24+i*.055, .8, pcoat('#8a7a64', .9), 60, .3, i, .0022, 6, .5) for i, x in enumerate(X)]; cam([(a, (-.30,-1.16,.27), (-.26,.05,.17)), (w('गाड्यांशी'), (.12,-1.14,.30), (.02,.05,.17)), (t, (.12,-1.16,.36), (.05,.05,.15)), (b, (.06,-1.16,.44), (.10,.05,.07))], 46, 5)
def _three(a): return [plinth((x,y,0), .066, h) for x, y, h in ((-.165,.02,.045),(0,.10,.075),(.165,.02,.045))]
def s03(a, b):   # the vadapav alone on its plinth, then it steps aside
    studio('dawn'); p = plinth((0,0,0), .080, .045); tag(p, (0,-.0806,.0335), w=.088, col='#c4261b'); v = vadapav((0,0,.045), None, .1); t = w('नाही')-.05; keys(v, 'rotation_euler', [(a, (0,0,-.5)), (t, (0,0,.25)), (b, (0,0,1.6))]); keys(v, 'location', [(t-.02, (0,0,.045)), (t+.10, (0,0,.095)), (t+.26, (-.10,.06,.075)), (b, (-.36,.10,.05))]); steam((0,.01,.12), .13, .24, (a, t), .45)
    for i, x in enumerate((-.16,.16)): q = plinth((x,.16,-.12), .066, .10); keys(q, 'location', [(t, (x,.16,-.12)), (t+.28, (x,.16,0))])
    cam([(a, (.12,-.56,.17), (0,0,.085)), (b, (-.02,-.50,.16), (0,0,.085))], 50, 3.6, (0,-.03,.09))
def s04(a, b):   # fresh oil, hygiene, zero acidity
    studio('day'); _three(a); T = [w('ताजं')+.02, w('स्वच्छता')-.05, w('झिरो')-.05]; c = oilcan((-.165,.02,.045), rot=.2, s=.92); pop(c, T[0], .3); st = empty('st', (0,.10,.075)); pl = revolve('pl', [(.001,.002),(.050,.002),(.066,.008),(.074,.012),(.073,.014),(.050,.005),(.001,.005)], steel(.07), st, 96, (0,.0,.076), (PI/2-.12,0,0), 'Z', 40); box('sf', (.05,.03,.008), (0,.004,.004), brass(), st, .002); sp = empty('sbt', (.062,-.035,0), st); revolve('b', [(.001,0),(.017,0),(.019,.003),(.019,.045),(.009,.056),(.007,.062),(.001,.062)], simple('#2f9a7a', .15, coat=1, name='soap'), sp, 40, axis='Z', angle=40); cyl('p', (0,0,.060), (0,0,.074), .0035, steel(), sp); box('pn', (.022,.007,.005), (-.006,0,.076), steel(), sp, .001); pop(st, T[1], .3)
    for i, (x, z, s_) in enumerate(((-.045,.125,1),(.040,.150,.7),(.015,.045,.55))): k = empty('sp%d' % i, (x,-.020,z), st); [box('s', (.030*s_,.002,.0035), (0,0,0), emis('#ffffff', 5), k, .0005, (0,q,0)) for q in (0,PI/2)]; k.rotation_euler = (0,.4,0); pop(k, T[1]+.22+i*.13, .24)
    z_ = empty('zr', (.165,.02,.045)); o = ftext('०', .23, (0,0,.070), (PI/2,0,0), simple('#3f9b2f', .22, coat=.7, name='zero'), z_, A8, ext=.012, bevel=.003); cardbox('acid', (900,240), lambda d, Fn, im: d.text((450,128), 'ॲसिडिटी', font=Fn(170, A8), fill=RED, anchor='mm'), (0,-.072,-.022), (PI/2,0,0), z_, .125, .004); pop(z_, T[2], .3); tag(None, (0,-.0125,.030), (PI/2,0,0), .10, '#c4261b')
    cam([(a, (-.20,-.62,.20), (-.12,.03,.095)), (T[1]-.05, (-.14,-.62,.19), (-.10,.03,.095)), (T[1]+.25, (.02,-.60,.20), (0,.05,.115)), (T[2]-.08, (.04,-.60,.20), (.0,.05,.115)), (T[2]+.22, (.16,-.62,.19), (.10,.03,.10)), (T[2]+.75, (.14,-.64,.19), (.10,.03,.10)), (b, (.05,-1.10,.25), (.0,.04,.095))], 48, 4.5)
# ------------------------------------------------------------------ name, logo
def _mark(H=.088, y=.0):
    e, L, bar, c = logo3d((0,y,H*.5+.012), None, H, (PI/2,0,0), ext=.012); st = box('kana', (H*.17,H*.88,.024), (c.location.x,-H*.06,0), simple(CREAM, .28, coat=.6, name='logom'), e, .003); return e, L, bar, c, st
def s05(a, b):   # letters slam down one by one
    studio('dawn'); e, L, bar, c, st = _mark(); hide(c, [(a-1, True)]); t = w("'चटका'"); T = [a+.16, (a+.16+t)/2, t]; box('bs', (.36,.07,.012), (0,0,.006), walnut('#8a4a22', 3), None, .003); tag(None, (0,-.0358,.006), w=.075)
    for o, tt in zip(L+[bar, st], T+[t+.12, t+.24]):   # local y is up
        p = tuple(o.location); keys(o, 'location', [(tt-.18, (p[0],p[1]+.30,p[2])), (tt, p), (tt+.05, (p[0],p[1]+.010,p[2])), (tt+.10, p)]); hide(o, [(a-1, True), (tt-.18, False)])
    [burst((L[min(i,2)].location.x+e.location.x+(.06 if i == 3 else 0),-.02,.014), tt, .6, pcoat('#e8c98a', .8), 60, .28, i, .0014, 6, .6) for i, tt in enumerate(T+[t+.24])]; chilli((-.20,-.09,.008), None, .075, (0,1.5,.5), seed=3); cam([(a, (-.16,-.90,.21), (0,0,.066)), (t, (-.03,-.84,.15), (.006,0,.058)), (b, (.02,-.80,.13), (.008,0,.056))], 46, 4.5, (0,-.012,.07), bk=1.16)
def s06(a, b):   # the last stroke leaves, a green chilli takes its place
    studio('dawn'); e, L, bar, c, st = _mark(); box('bs', (.36,.07,.012), (0,0,.006), walnut('#8a4a22', 3), None, .003); tag(None, (0,-.0358,.006), w=.075); H_ = .088; tk, tm = w('काना'), w('हिरवी'); x = c.location.x; g = simple(RED, .3, coat=.6, name='kr', emit=RED, es=.5); s2 = box('k2', (H_*.178,H_*.887,.0245), tuple(st.location), g, e, .003); hide(s2, [(a-1, True), (tk, False)]); hide(st, [(a-1, False), (tk, True)])
    p = tuple(s2.location); keys(s2, 'location', [(tk, p), (tm-.16, p), (tm-.04, (p[0]+.02,p[1]+.02,p[2]+.05)), (tm+.22, (p[0]+.30,p[1]+.10,p[2]+.22))]); keys(s2, 'rotation_euler', [(tm-.16, (0,0,0)), (tm+.22, (1.2,.6,-2.4))]); [keys(s2, 'scale', [(tk-.02, (1,1,1)), (tk+.08, (1.25,1.08,1.2)), (tk+.18, (1,1,1))])]
    q = tuple(c.location); keys(c, 'location', [(a, (q[0],q[1]+.32,q[2]+.05)), (tm-.10, (q[0],q[1]+.32,q[2]+.05)), (tm+.10, q)]); hide(c, [(a-1, True), (tm-.10, False)]); R0 = tuple(c.rotation_euler)
    for i in range(9): u = i/8; c.rotation_euler = (R0[0], R0[1], R0[2]+.55*math.exp(-3.2*u)*math.cos(u*13)); c.keyframe_insert('rotation_euler', frame=F(tm+.10+.8*u))
    burst((x,-.02,.090), tm+.10, .8, [simple('#58b033', .4, name='lf'), simple('#2c7d1f', .4, name='lf2')], 110, .42, 5, .0018, 8, .5); area((.4,-.5,.3), 5, '#e8ffd8', .3, (x,0,.07))
    cam([(a, (-.06,-.78,.14), (.006,0,.056)), (tk, (.09,-.44,.10), (.075,0,.056)), (tm, (.11,-.40,.09), (.085,0,.054)), (b, (.02,-.80,.13), (.008,0,.056))], 46, 4.5, (.08,-.012,.07), bk=1.14)
def s07(a, b):   # garlic butter runs down a hot vadapav
    studio('warm'); paper((0,0,0), None, .20, .2, .55); e, P = vadapav((0,0,.003), None, .1, 2, chil=True, parts=True); t = w('वाचताच'); B_ = BUTTER(); st = tube('pr', [(.008,.0,.50),(.004,-.002,.30),(0,-.004,.18),(0,-.004,.092)], .0030, B_, None, 5); keys(st, 'location', [(t-.10, (0,0,.42)), (t+.08, (0,0,0)), (b-.3, (0,0,0)), (b, (0,0,-.02))]); u = P['top']; sm = smear(B_, .0315, .0355, u, 9, 1.35, .0035, .9); keys(sm, 'scale', [(t+.04, (.02,.02,.90)), (t+.30, (.62,.62,1.03)), (b-.1, (1.0,1.0,1.0))])
    lg = cardbox('minilogo', (1000,560), lambda d, Fn, im: (d.rectangle([0,0,1000,560], fill=RED), logo_c(d, Fn, 500, 90, 400), tu(d, Fn, (500,480), 82, '#ffd98a')), (-.13,.17,.075), (PI/2,0,.25), None, .20, .008, RED); box('ls', (.14,.05,.012), (-.13,.18,.010), walnut(), None, .003); steam((0,.03,.09), .16, .28, (a, b), .5); chilli((.10,-.06,.006), None, .075, (0,1.5,-.5), fried=True)
    cam([(a, (-.14,-.52,.16), (-.045,.02,.062)), (t, (.05,-.34,.14), (0,0,.055)), (b, (.07,-.28,.125), (0,0,.054))], 50, 3.6, (0,-.03,.06))
# ------------------------------------------------------------------ place
def hotel(parent):
    e = parent; g = emis('#ffcf86', 1.6); c = simple('#d9c7ae', .7, name='htl'); box('b', (.26,.18,.36), (0,0,.18), c, e, .006); box('b2', (.40,.20,.09), (0,-.01,.045), simple('#c2ab8d', .7, name='htl2'), e, .006); [box('w', (.030,.004,.036), (-.10+i*.05,-.091,.13+j*.052), g if (i*3+j*5) % 4 else simple('#2a355f', .2, coat=.8, name='hw'), e, .001) for i in range(5) for j in range(4)]; box('en', (.10,.05,.008), (0,-.125,.066), brass(), e, .002); box('dr', (.06,.004,.052), (0,-.111,.028), g, e, .001)
    box('sg', (.20,.012,.050), (0,-.06,.388), simple('#5a4a6a', .4, coat=.4, name='hsg'), e, .003); decal(note('hotel', [('मोठं हॉटेल', 150)], (860, 200), font=A8), .185, .043, (0,-.0665,.388), (PI/2,0,0), e); return e
def s08(a, b):   # the small counter lands on the big hotel
    studio('day'); h = empty('ht', (0,.05,0)); hotel(h); t = w('नाही')-.05; keys(h, 'scale', [(a, (1.05,)*3), (t-.03, (1.05,)*3), (t+.05, (1.35,1.25,.03))]); m, G = mini(.13, (0,.03,.0), .10, a, b); keys(m, 'location', [(t-.26, (0,.03,.95)), (t+.03, (0,.03,.012)), (t+.09, (0,.03,.035)), (t+.16, (0,.03,.012))]); hide(m, [(a-1, True), (t-.27, False)]); burst((0,-.08,.02), t+.02, .9, [simple('#d9c7ae', .8, name='dst'), simple('#c2ab8d', .8, name='dst2')], 700, .8, 3, .0020, 14, .55)
    cam([(a, (.16,-1.10,.30), (0,.03,.21)), (t, (.05,-1.06,.34), (0,.03,.22)), (t+.06, (.05,-1.05,.33), (0,.03,.205)), (b, (-.02,-1.0,.32), (0,.03,.22))], 46, 4, bk=1.08)
def chalk(a_, b_, t0, t1, z=.004, wd=.045):
    n = N('chalk'); c = n.coord(); q = n.noise(26, 5, .75, c); n.p(Base_Color=srgb('#f6f2e8'), Roughness=.95, Alpha=n.ramp(q, .34, .50)); A, B = Vector((*a_, z)), Vector((*b_, z)); L = (B-A).length; e = empty('ck', A, None, (0,0,math.atan2(B.y-A.y, B.x-A.x))); mesh('c', [(0,-wd/2,0),(L,-wd/2,0),(L,wd/2,0),(0,wd/2,0)], [(0,1,2,3)], n.m, e, False); keys(e, 'scale', [(t0-.03, (.0001,1,1)), (t0, (.001,1,1)), (t1, (1,1,1))]); return e
def s09(a, b):   # 100 sq ft in chalk, the counter lands, the glass drops into place
    studio('day', table=False, back=False, k=.7); skyg('#ffeccb','#bcd8d2','#5fa0a8'); mesh('fl', [(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)], [(0,1,2,3)], oxide('#1a3a2c', '#2c5a44', .5), smooth=False); [box('jt', (18,.018,.004), (0,y,.001), simple('#0c1a12', .9, name='jt'), None, 0) for y in (-3.6,-1.9,1.75,3.6)]; [box('jt', (.018,18,.004), (x,0,.001), simple('#0c1a12', .9, name='jt'), None, 0) for x in (-2.05,2.05)]
    X, Y = 1.65, 1.35; P_ = [(-X,-Y),(X,-Y),(X,Y),(-X,Y),(-X,-Y)]; tc = w('काचेचा')-.10; T = np.linspace(a+.02, w('१००')+.18, 5); [chalk(P_[i], P_[i+1], T[i], T[i+1]) for i in range(4)]; st = cyl('stk', (0,0,0), (0,0,.30), .045, simple('#fbf8ef', .95, name='ckst'), None, 16); st.rotation_euler = (.5,.35,0); keys(st, 'location', [(T[i], (*P_[i], .03)) for i in range(5)]+[(T[4]+.12, (-2.6,-2.4,.8))], True)
    decal(note('sq100', [('१००', 420), ('स्क्वेअर फूट', 190)], (1100, 820), font=A8), 2.4, 1.79, (0,.05,.006), (0,0,0), None, .9, wipe=[(w('१००')-.10, 0), (w('स्क्वेअर')+.30, 1)]); k = empty('kk', (0,.10,0)); G = counter(k, t=(a, b), lamps=.4); keys(k, 'location', [(tc-.24, (0,.10,5.5)), (tc, (0,.10,0)), (tc+.05, (0,.10,.12)), (tc+.10, (0,.10,0))]); hide(k, [(a-1, True), (tc-.25, False)])
    for i, g in enumerate(G['glass']): t = w('ओपन')-.12+i*.12; L = tuple(g.location); keys(g, 'location', [(t-.22, (L[0],L[1],L[2]+1.5)), (t, L), (t+.05, (L[0],L[1],L[2]+.03)), (t+.10, L)])
    burst((0,-1.2,.05), tc, .9, simple('#e8e0d0', .9, name='dst'), 900, 3.2, 3, .0085, 16, .5); area((1.8,-3.0,4.0), 230, '#fff0dc', 2.4, (0,0,1.2)); area((-3,-2.4,3), 110, '#ffe2c4', 2.4, (0,0,1)); cam([(a, (.0,-2.0,8.6), (0,0,0)), (tc-.16, (0,-2.6,7.8), (0,0,.05)), (tc+.25, (.6,-9.0,3.0), (0,-.1,1.62)), (b, (.4,-7.6,2.3), (0,-.1,1.72))], 40, 8)
# ------------------------------------------------------------------ the oil board
def s10(a, b):   # the big board drops in behind the kadhai
    closeset(); stove((0,.05,0), t=(a, b)); oilkadhai((0,.05,.105), t=(a, b), n=6); t = w('मोठा'); bd = empty('bh', (0,.62,.62)); oilboard((0,0,0), bd, .70); [cyl('ch', (x,-.0,.18), (x,.0,1.2), .004, brass(), bd, 8) for x in (-.25,.25)]; keys(bd, 'location', [(a, (0,.62,1.60)), (t-.20, (0,.62,1.60)), (t+.02, (0,.62,.585)), (t+.09, (0,.62,.640)), (t+.17, (0,.62,.62))]); keys(bd, 'rotation_euler', [(t, (0,.05,0)), (t+.18, (0,-.035,0)), (t+.38, (0,.018,0)), (t+.6, (0,0,0))]); steam((-.02,.08,.24), .34, .40, (a, b), .32)
    j = jhara(None, (.05,-.02,.215), (0,0,-.5)); keys(j, 'location', [(a, (.10,-.04,.30)), (a+.5, (.05,-.02,.215)), (b, (-.02,.02,.215))]); cam([(a, (-.16,-.80,.52), (0,.05,.20)), (t-.1, (-.05,-.98,.46), (0,.15,.32)), (b, (.05,-1.08,.44), (0,.20,.40))], 42, 5.6, [(a, .85), (t, 1.35), (b, 1.55)])
def s11(a, b):   # fresh oil pours in under the board
    closeset(); stove((0,-.02,0), t=(a, b)); oilkadhai((0,-.02,.105), t=(a, b), n=0); oilboard((0,.42,.53), None, .60); c = oilcan((.205,-.05,.335), None, 0, .80); c.rotation_euler = (0,-2.05,0); keys(c, 'rotation_euler', [(a, (0,-1.8,0)), (a+.25, (0,-2.05,0)), (b, (0,-2.12,0))])
    st = tube('pr', [(.092,-.05,.290),(.064,-.05,.276),(.048,-.05,.235),(.044,-.05,.185)], .0050, _pour(), None, 5); steam((-.05,.05,.24), .30, .30, (a, b), .22); cam([(a, (-.05,-.88,.42), (.0,.10,.36)), (b, (.03,-.76,.40), (0,.12,.385))], 42, 6, [(a, 1.24), (b, 1.18)])
def _pour(): return simple('#f0a010', .06, coat=1.0, name='oilp', emit='#ff9a10', es=.25)
def s12(a, b):   # frying right behind the glass
    closeset('day'); stove((0,.10,0), t=(a, b)); e, V = oilkadhai((0,.10,.105), t=(a, b), n=6, seed=2); g = box('gl', (.90,.006,.50), (0,-.26,.27), glass('#f4fbf6', .05), None, .002); g.visible_shadow = False; box('gt', (.94,.014,.012), (0,-.26,.525), brass(), None, .002); [box('gp', (.012,.014,.54), (x,-.26,.26), brass(), None, .002) for x in (-.45,.45)]; lk = decal(paint_png('glogo', (1000,900), lambda d, Fn, im: (logo_c(d, Fn, 500, 120, 420), tu(d, Fn, (500,600), 92, CREAM))), .17, .153, (-.27,-.2645,.42), (PI/2,0,0), None, .4)
    t = w('डोळ्यासमोर'); j = jhara(None, (0,.10,.16), (0,0,-.35)); keys(j, 'location', [(a, (.08,.02,.30)), (t-.35, (.03,.06,.175)), (t-.1, (.0,.08,.175)), (t+.35, (.0,.02,.33)), (b, (.0,.0,.345))]); hv = [vada((.030*math.cos(2.1*i+.5),.030*math.sin(2.1*i+.5),.030+.004*i), j, i+2, .82) for i in range(3)]; [hide(v, [(a-1, True), (t-.08, False)]) for v in hv]
    burst((0,.05,.20), t, .6, _pour(), 60, .35, 4, .0020, 8, .8); steam((0,.12,.24), .34, .42, (a, b), .42); cam([(a, (-.20,-.94,.48), (0,.05,.21)), (t, (-.04,-.84,.44), (0,.05,.22)), (b, (.05,-.76,.42), (0,.04,.27))], 46, 5, (0,.03,.22))
def coin(): 
    e = D().meshes.get('coinm')
    if e is None: o = revolve('coinm', [(.001,.0032),(.0125,.0032),(.0132,.0042),(.0150,.0042),(.0155,.0034),(.0155,.0008),(.0150,0),(.001,0)], brass(), None, 48, axis='Z', angle=40); o.data.name = 'coinm'; e = o.data; D().objects.remove(o)
    return link(D().objects.new('coin', e))
def s13(a, b):   # price flips from 15 to 25 while the coins stack up
    studio('day'); plinth((0,.03,0), .085, .04); vadapav((0,.03,.04), None, .1); steam((0,.04,.12), .13, .22, (a, b), .45); t = w('जास्त'); r = np.random.default_rng(3); T1 = np.linspace(t-.05, b-.35, 22)
    for i in range(22): x = (-.115,.115,.140,-.140)[i % 4]; k = (i//4); o = coin(); o.location = (x+r.normal(0,.0008)+(.0),-.035+(.055 if i % 4 > 1 else 0),.0043*k); o.rotation_euler = (0,0,r.uniform(0, 6)); drop(o, T1[i], .22, .15)
    pt = empty('pt', (0,-.085,.050), None, (0,0,0)); fr = lambda s, c: (lambda d, Fn, im: (d.rectangle([0,0,900,420], fill=c), d.text((450,225), s, font=Fn(330, A8), fill=CREAM, anchor='mm'))); box('b', (.130,.008,.0607), (0,0,0), simple(RED, .4, coat=.4, name='ptg'), pt, .003); decal(paint_png('p15', (900,420), fr('₹१५', '#6a6258')), .127, .0585, (0,-.0045,0), (PI/2,0,0), pt, .5); decal(paint_png('p25', (900,420), fr('₹२५', RED)), .127, .0585, (0,.0045,0), (-PI/2,0,0), pt, .5); box('s', (.006,.006,.03), (0,0,-.040), brass(), pt, .001); q = t+.10
    keys(pt, 'rotation_euler', [(a, (0,0,0)), (q-.16, (0,0,0)), (q, (PI*.55,0,0)), (q+.14, (PI*1.08,0,0)), (q+.22, (PI,0,0))]); [setattr(o, 'visible_shadow', False) for o in pt.children if o.name.startswith('s')]; [D().objects.remove(o, do_unlink=True) for o in list(pt.children) if o.name.startswith('s')]
    cam([(a, (-.12,-.76,.23), (0,0,.080)), (t, (.0,-.67,.20), (0,0,.080)), (b, (.06,-.71,.21), (0,0,.080))], 48, 4, (0,-.07,.06), bk=1.1)
# ------------------------------------------------------------------ products
IT = ['समोसा','डोसा','चायनीज','पिझ्झा','इडली','मिसळ','भजी','सँडविच','नूडल्स','पावभाजी','कचोरी','बर्गर','पास्ता','फ्राईज','ढोकळा','मोमोज','उत्तपा','भेळ','रोल','थाळी']
def s14(a, b):   # a jumble of twenty item boards is swept off the table
    studio('day'); r = np.random.default_rng(8); t = w('नाही')-.16; tw = w('वीस'); cs = ('#7a4a8a','#2f7a86','#c98a2a','#4f6a3a','#b0572f','#5a5a78')
    for i, s_ in enumerate(IT):
        c = cs[i % 6]; o = cardbox('it%d' % i, (620,230), (lambda s_, c: lambda d, Fn, im: (d.rectangle([0,0,620,230], fill=c), d.text((310,122), s_, font=Fn(128, HB), fill=CREAM, anchor='mm')))(s_, c), (0,0,0), (0,0,0), None, .150, .010, c); x, y, z = ((i % 4)-1.5)*.105+r.normal(0,.018), .05+r.uniform(-.03,.03), .045+(i//4)*.056+r.normal(0,.008); R_ = (PI/2+r.normal(0,.12), r.normal(0,.22), r.normal(0,.12)); tt = a+.05+i*(tw+.25-a)/20; o.rotation_euler = R_; keys(o, 'location', [(a-.05, (x+r.uniform(-.5,.5),y-.1,.55+z)), (tt-.02, (x+r.uniform(-.2,.2),y-.05,.40+z)), (tt+.12, (x,y,z)), (t, (x,y,z)), (t+.10+.04*(x+.2), (x+.04,y,z+.01)), (t+.42+.05*(x+.2), (x+1.1,y-.1,z*.5))]); keys(o, 'rotation_euler', [(t, R_), (t+.45, (R_[0]+r.uniform(-2,2), R_[1]+2.4, R_[2]))])
    plinth((-.02,.24,0), .085, .05); vadapav((-.02,.24,.05), None, .1, 2, 1.15); br = empty('arm', (-.6,.02,.16)); box('b', (.024,.05,.34), (0,0,0), simple(RED, .3, coat=.6, name='swp'), br, .008); tag(br, (.0,-.0258,0), (PI/2,PI/2,0), .19); keys(br, 'location', [(t-.12, (-.60,.02,.17)), (t+.05, (-.25,.02,.17)), (t+.36, (.80,.02,.17))]); cam([(a, (.12,-.86,.24), (0,.04,.155)), (t, (-.04,-.78,.22), (0,.04,.150)), (b, (-.03,-.56,.20), (-.02,.20,.105))], 46, 5, bk=1.10)
def s15(a, b):   # only three
    studio('dawn'); t = w('तीनच'); o3 = empty('n3', (0,.12,.0)); ftext('३', .30, (0,0,.165), (PI/2,0,0), simple(MARI, .22, coat=.7, name='n3m', emit='#ff9a10', es=.25), o3, A8, ext=.022, bevel=.004); pop(o3, t-.10, .28); X = (-.115,0,.115); Y = (-.03,-.07,-.03)
    for i, x in enumerate(X): p = plinth((x,Y[i],0), .052, .02); (vadapav((x,Y[i],.02), None, .1, i+1, .95, garlic=i == 1, chil=False) if i < 2 else deskbox((x,Y[i],.02), None, -.15, .34, 1.7)[0]); 
    cam([(a, (.10,-.94,.25), (0,0,.112)), (b, (-.03,-.84,.21), (0,0,.112))], 48, 4.5, (0,-.06,.08), bk=1.08)
def _namecard(k, t1, c, loc, w_=.13): return cardbox('nm_'+k, (900,300), lambda d, Fn, im: (d.rectangle([0,0,900,300], fill=c), d.text((450,130), t1, font=Fn(165 if len(t1) < 9 else 140, A8), fill=CREAM, anchor='mm'), tu(d, Fn, (450,245), 60, '#ffd98a')), loc, (PI/2-.15,0,0), None, w_, .006, c)
def s16(a, b):   # classic
    studio('dawn'); paper((0,.0,0), None, .19, .1, .5, 2); v = vadapav((0,0,.003), None, .1, 1); drop(v, a+.10, .10, .14); chilli((-.09,-.05,.007), None, .075, (0,1.5,-2.4), fried=True, seed=3); _namecard('cl', 'क्लासिक', RED, (.0,.13,.135), .19); box('pst', (.006,.006,.12), (0,.137,.06), brass(), None, .001); steam((0,.02,.085), .13, .20, (a, b), .5); cam([(a, (.12,-.44,.17), (0,.02,.070)), (b, (.02,-.36,.14), (0,.02,.072))], 48, 7.5, (0,-.01,.06), bk=1.12)
def s17(a, b):   # garlic butter
    studio('warm'); paper((0,.0,0), None, .19, -.1, .5, 3); vadapav((0,0,.003), None, -.1, 2, garlic=True, chil=False); burst((0,0,.16), a-.05, .9, [simple('#f7e3a8', .5, name='garl'), simple('#3f8f2a', .5, name='cori')], 160, .16, 5, .0022, 8, -.1); r = np.random.default_rng(2)
    for i in range(5): o = kit._obj('clv', *(lambda bm: (np.asarray(bm[0]), np.asarray(bm[1])))(kit._blob(.010, .0075, .015, 12, 9)), simple('#f3e6cf', .35, coat=.3, name='clove'), None); x, y = (-.10,.10,-.085,.11,.075)[i], (-.03,-.04,.06,.05,-.075)[i]; o.location = (x,y,.008); o.rotation_euler = (1.4,.2,r.uniform(0,6))
    bt = box('btr', (.05,.032,.022), (-.11,-.085,.012), BUTTER(), None, .003); _namecard('gb', 'गार्लिक-बटर', '#1c5a3c', (.0,.13,.135), .20); box('pst', (.006,.006,.12), (0,.137,.06), brass(), None, .001); steam((0,.02,.09), .13, .20, (a, b), .5); cam([(a, (-.14,-.42,.18), (0,.02,.070)), (b, (-.02,-.35,.145), (0,.02,.072))], 48, 7.5, (0,-.01,.06), bk=1.12)
def s18(a, b):   # the three-piece desk box opens at the office
    studio('day'); laptop((-.10,.24,0), .15); mug((.20,.10,0), rot=.1); lanyard((-.20,-.10,0), .4); e, l = deskbox((.0,-.02,0), None, .05, 1.0, 0); t = w('तीन'); dash(e, a+.38, .8, 0); keys(l, 'rotation_euler', [(a, (0,0,0)), (t-.10, (0,0,0)), (t+.16, (-2.05,0,0)), (t+.28, (-1.86,0,0)), (t+.38, (-1.92,0,0))]); steam((0,.0,.09), .30, .24, (a, b), .5, on=t+.12); cam([(a, (.20,-.92,.40), (0,.05,.07)), (t, (.05,-.82,.42), (0,.02,.060)), (b, (-.04,-.74,.38), (0,.02,.060))], 46, 5, (0,-.03,.05), bk=1.16)
def s19(a, b):   # a line of identical vadapavs, one tick each
    studio('dawn'); box('blt', (3,.13,.016), (0,0,.020), simple('#1a1a1c', .55, name='belt'), None, .004); [box('rl', (3,.010,.034), (0,y,.018), brass(), None, .003) for y in (-.070,.070)]; tag(None, (0,-.0758,.018), w=.13, col='#fff1d6'); n = 9; g = empty('ln'); 
    for i in range(n): v = vadapav(((i-3)*.118,0,.028), g, .12, 1, .92, chil=False); tk = tick(((i-3)*.118,-.0,.135), g, .62, (PI/2-.1,0,0)); pop(tk, a+.15+i*.22, .22)
    keys(g, 'location', [(a, (.16,0,0)), (b, (-.34,0,0))], True); cd = cardbox('same', (1200,330), lambda d, Fn, im: (d.rectangle([0,0,1200,330], fill=RED), d.text((600,140), 'रोज तीच चव', font=Fn(190, A8), fill=CREAM, anchor='mm'), tu(d, Fn, (600,272), 64, '#ffd98a')), (0,.20,.235), (PI/2,0,0), None, .34, .010, RED); [cyl('p', (x,.206,0), (x,.206,.20), .004, brass(), None, 10) for x in (-.12,.12)]; steam((-.05,.03,.10), .30, .20, (a, b), .35); cam([(a, (-.24,-.68,.26), (0,.03,.115)), (b, (.10,-.62,.22), (0,.03,.115))], 46, 4, (0,-.02,.07), bk=1.12)
# ------------------------------------------------------------------ the twist
def s20(a, b):   # dark: a rubber stamp waits in a pool of light
    studio('night', k=.5); t = w('ट्विस्ट'); paper((0,0,0), None, .24, .1, 0, 4); s = stamper((0,0,.0), None, RED, 1.5); keys(s, 'location', [(a, (0,0,.15)), (t-.06, (0,0,.17)), (t+.06, (0,0,.004)), (b, (0,0,.004))]); keys(s, 'rotation_euler', [(a, (0,.10,-.5)), (t-.06, (0,.05,.05)), (t+.06, (0,0,.08))]); tag(s, (0,-.0272,.011), (PI/2,0,0), .062); _light('SPOT', (.15,-.25,1.1), 60, '#ffe6c0', .03, (0,0,.04), None, 22, .35); g = _light('POINT', (0,-.10,.02), 0, '#ff5a2a', .03); keys(g.data, 'energy', [(t, 0), (t+.06, 2.5), (t+.5, .5)]); burst((0,0,.012), t+.05, .8, [simple(RED, .6, name='rd'), simple('#ff9a3a', .5, name='rd2')], 200, .5, 5, .0016, 10, .5)
    [chilli((.14*math.cos(q),.14*math.sin(q)+.02,.007), None, .07, (0,1.5,q+.3), col='red' if i % 2 else None, seed=i) for i, q in enumerate(np.linspace(.3, 5.9, 7))]; cam([(a, (.16,-.60,.20), (0,0,.11)), (t, (.05,-.50,.24), (0,0,.075)), (b, (-.04,-.40,.24), (0,0,.060))], 48, 3.4, (0,-.03,.05))
def s21(a, b):   # the chilli level gets stamped on every butter paper
    studio('dawn'); t = w('तिखटाचा')+.02; X = (-.23,0,.23)
    for i, x in enumerate(X): p = paper((x,.02 if i == 1 else .05,0), None, .20, (.1,-.06,.12)[i], 0, 5+i)
    st = decal(stamp_png(1), .115, .069, (0,.02,.0042), (0,0,.06), None, .6)[0]; hide(st, [(a-1, True), (t+.02, False)]); s = stamper((0,0,0), None, '#d9720c', 1.42); keys(s, 'location', [(a, (.26,-.10,.20)), (w('बटर'), (.08,-.02,.20)), (t-.16, (0,.02,.20)), (t, (0,.02,.0042)), (t+.14, (0,.02,.0042)), (t+.40, (.10,.10,.16)), (b, (.22,.16,.14))]); keys(s, 'rotation_euler', [(a, (.1,.5,.3)), (t-.12, (0,0,.06)), (t+.16, (0,0,.06)), (t+.45, (-.2,.5,.2))]); tag(s, (0,-.0272,.011), (PI/2,0,0), .062); burst((0,.0,.01), t, .6, simple('#d9720c', .6, name='rd3'), 90, .36, 5, .0012, 8, .5); inkp = empty('ink', (.24,-.10,0)); box('b', (.12,.08,.012), (0,0,.006), simple('#2a2a2e', .3, .6, name='inkb'), inkp, .003); box('p', (.10,.06,.003), (0,0,.0125), simple('#c4500a', .8, name='inkf'), inkp, .001)
    [vadapav((x,.22,0), None, .1*i, i+1, 1.0, garlic=i == 1, chil=False) for i, x in enumerate((-.13,.0,.13))]; cam([(a, (.18,-.62,.42), (0,.06,.02)), (t, (.02,-.40,.42), (0,.03,.012)), (b, (-.02,-.27,.37), (0,.025,.008))], 46, 4.5, (0,.0,.01), bk=1.1)
def _plated(i, x, t, red=0):
    paper((x,0,0), None, .20, (.08,-.05,.06)[i], .0, 5+i); v = vadapav((x,.035,.004), None, .1, i+1, .95, garlic=False, chil=False); d_ = decal(stamp_png(i), .125, .075, (x,-.062,.0045), (0,0,(.05,-.04,.04)[i]), None, .6)[0]; hide(d_, [(t-9, True), (t+.01, False)]); return v
def s22(a, b):   # mild, spicy, tear-jerker
    studio('dawn'); X = (-.30,0,.30); T = [a+.10, w("'झणझणीत'")+.02, w("'रडवणारा'")+.02]; r = np.random.default_rng(3); C3 = ('#3f8f2a','#d9720c','#c4261b')
    for i, x in enumerate(X):
        v = _plated(i, x, T[i]); s = stamper((x,-.062,.0045), None, C3[i], 1.55); L = (x,-.062,.0045); keys(s, 'location', [(T[i]-.14, (x+.02,-.10,.20)), (T[i], L), (T[i]+.09, L), (T[i]+.24, (x+.10,-.16,.20)), (T[i]+.40, (x+.34,-.36,.30))]); hide(s, [(a-9, True), (T[i]-.15, False), (T[i]+.40, True)]); burst((x,-.05,.012), T[i], .7, simple(C3[i], .6, name='rs%d' % i), 90, .4, i, .0013, 8, .5)
        for k in range(i+1): c = chilli((x+(k-i/2)*.040,.105,.175), None, .072, (0,0,.3), .16, col=(None if i == 0 else 'red'), seed=k); pop(c, T[i]+.05+k*.07, .24)
    g = _light('POINT', (.30,.0,.09), 0, '#ff5a1a', .05); keys(g.data, 'energy', [(T[2]-.03, 0), (T[2]+.08, 1.1), (b, .9)]); steam((.30,.16,.09), .16, .26, (a, b), .55, on=T[2]+.1)
    cam([(a, (-.28,-.50,.33), (-.30,.01,.055)), (T[1]-.16, (-.29,-.44,.31), (-.30,.01,.055)), (T[1]-.01, (.01,-.46,.31), (0,.01,.055)), (T[2]-.16, (.0,-.43,.30), (0,.01,.055)), (T[2]-.01, (.31,-.45,.30), (.30,.01,.055)), (b, (.29,-.38,.27), (.30,.01,.058))], 46, 5, bk=1.12)
def s23(a, b):   # the paper bag stands up, the line gets printed
    studio('dawn'); t = w('एक'); e = bag((0,0,0), None, .10, 1.0, wipe=[(t-.05, 0), (w('लिहिलेली', True)+.1, 1)]); drop(e, a+.22, .35, .2); deskbox((-.17,.17,0), None, .25, .72, 0, False); vadapav((.15,-.03,0), None, -.2, 3, .9); steam((.15,-.02,.08), .12, .2, (a, b), .45); mug((.20,.16,0), rot=-.1); cam([(a, (.26,-.86,.26), (0,0,.15)), (b, (.05,-.68,.20), (.0,0,.155))], 46, 4.5, (0,-.05,.13), bk=1.12)
def s24(a, b):   # close on the line
    studio('dawn'); e = bag((0,0,0), None, .06, 1.0); vadapav((.13,.10,0), None, -.2, 3, .9); t = w('आजचं'); shake(e, t, t+.22, .003); cam([(a, (-.09,-.60,.20), (0,0,.140)), (t, (-.02,-.53,.175), (0,0,.130)), (b, (.02,-.50,.165), (0,0,.128))], 46, 6, (0,-.05,.13), bk=1.05)
def s25(a, b):   # who can take the hottest one? steam from the ears
    studio('day'); laptop((-.16,.26,0), .2); mug((.20,.17,0), rot=.1); lanyard((.22,-.05,0), -.4); books((.02,.34,0), -.1, n=3); t = w('तिखट'); V = []
    for i, x in enumerate((-.155,0,.155)): y = (.05,-.01,.05)[i]; paper((x,y,0), None, .150, (.2,-.05,-.2)[i], .5, 6+i); V.append(vadapav((x,y,.003), None, (.3,.05,-.3)[i], i+1, .92, chil=False)); 
    d_ = decal(stamp_png(2), .098, .059, (0,-.100,.0022), (0,0,.03), None, .6)[0]; hot = V[1]; keys(hot, 'location', [(t-.03, (0,-.01,.003)), (t+.10, (0,-.01,.030)), (t+.20, (0,-.01,.003))])
    for k in range(int((b-t-.2)*20)): q = t+.22+k/20; hot.rotation_euler = (0,.035*(1 if k % 2 else -1),.05); hot.keyframe_insert('rotation_euler', frame=F(q))
    for s_ in (-1, 1): e = empty('jet', (s_*.044,-.01,.048), None, (0,s_*PI/2,0)); steam((0,0,0), .085, .15, (a, b), 1.0, e, 3+s_, on=t+.12, speed=1.3)
    for i, x in enumerate((-.03,0,.03)): c = chilli((x,.045,.205), None, .080, (0,0,.3), col='red', seed=i); pop(c, t+.05+i*.07, .24)
    g = _light('POINT', (0,-.13,.10), 0, '#ff3a10', .05); keys(g.data, 'energy', [(t-.02, 0), (t+.12, .8), (b, .6)]); cam([(a, (.24,-.80,.40), (0,.07,.06)), (t, (.05,-.70,.32), (0,.02,.080)), (b, (-.03,-.60,.28), (0,.01,.085))], 46, 4.5, (0,-.03,.05), bk=1.1)
def still0(a, b):   # the picture the friends post
    studio('day'); paper((0,.0,0), None, .24, .06, .0, 7); vadapav((0,.045,.004), None, .1, 3, 1.05, chil=False); decal(stamp_png(2), .135, .081, (0,-.068,.0045), (0,0,.03), None, .6); [chilli((x,.02,.007), None, .07, (0,1.5,q), col='red', seed=i) for i, (x, q) in enumerate(((-.10,2.2),(.10,.9)))]; bag((.0,.25,0), None, .0, 1.0); steam((0,.05,.09), .15, .24, (a, b), .5); cam([(a, (.0,-.50,.34), (0,.03,.055)), (b, (.0,-.50,.34), (0,.03,.055))], 44, 9)
SRC = HERE+'/tex/still0_0.png'
def _scr(name, story=True, tint=None):
    def f(d, Fn, im):
        from PIL import Image, ImageEnhance, ImageOps
        s = ImageOps.fit(Image.open(SRC).convert('RGB'), (900, 1860)); s = ImageEnhance.Brightness(ImageEnhance.Color(s).enhance(1.15)).enhance(1.05)
        if tint: s = Image.blend(s, Image.new('RGB', s.size, tint), .14)
        im.paste(s, (0, 0))
        if story:
            for i in range(3): d.rounded_rectangle([30+i*283, 36, 300+i*283, 46], 5, fill=(255,255,255,255 if i < 1 else 130))
            d.ellipse([36,74,126,164], fill=RED, outline=CREAM, width=6); d.text((150,122), 'Tarun Udyojak', font=Fn(54, HB), fill='#ffffff', anchor='lm'); d.rounded_rectangle([110,1330,790,1530], 60, fill=(196,38,27,240)); d.text((450,1435), 'मी खाल्ला रडवणारा!', font=Fn(82, A8), fill='#ffffff', anchor='mm'); d.rounded_rectangle([250,1570,650,1672], 50, fill=(58,12,16,235)); d.text((450,1624), '#चटका', font=Fn(64, HB), fill='#ffd23f', anchor='mm'); d.rounded_rectangle([36,1720,640,1810], 45, outline=(255,255,255,220), width=5); d.text((80,1768), 'मेसेज पाठवा', font=Fn(42, HB), fill='#ffffff', anchor='lm')
        else: d.rectangle([0,0,900,150], fill=(0,0,0,255)); d.rectangle([0,1480,900,1860], fill=(0,0,0,255)); d.ellipse([360,1560,540,1740], fill='#ffffff'); d.ellipse([340,1540,560,1760], outline='#ffffff', width=8); d.rounded_rectangle([90,1595,200,1705], 18, fill='#8a6a3a'); d.text((450,1520), 'फोटो', font=Fn(46, HB), fill='#ffcf4a', anchor='mm'); [d.line(q, fill=(255,255,255,90), width=3) for q in ([(300,150),(300,1480)],[(600,150),(600,1480)],[(0,593),(900,593)],[(0,1036),(900,1036)])]
    return paint_png(name, (900, 1860), f)
def heart(parent=None): pts = [(.016*(16*math.sin(u)**3)/16, .016*(13*math.cos(u)-5*math.cos(2*u)-2*math.cos(3*u)-math.cos(4*u))/16) for u in np.linspace(0, 2*PI, 26, endpoint=False)]; h = empty('ht', (0,0,0), parent); prism2(pts, -.003, .003, simple('#ff3b5c', .3, coat=.6, name='heart', emit='#ff3b5c', es=.5), h, .001); return h
def s26(a, b):   # photo, flash, story
    studio('warm'); paper((.09,.13,0), None, .17, .2, .5); vadapav((.09,.13,.003), None, .1, 3); mug((-.13,.15,0)); tf, ts = w('काढून')+.02, w('स्टोरी')-.05; e, n = phone(_scr('scr_cam', False), (0,-.02,.012), (-.12,0,.12), None, .125, es=.62, stand=True); e2, n2 = phone(_scr('scr_story', True), (0,-.0215,.012), (-.12,0,.12), None, .125, es=.62); hide(e2, [(a-1, True), (tf+.03, False)]); q = n2.b.inputs['Emission Strength']
    for tt, v in ((tf, 8), (tf+.05, 5), (tf+.24, .62)): q.default_value = v; q.keyframe_insert('default_value', frame=F(tt))
    keys(e, 'location', [(ts-.05, (0,-.02,.012)), (ts+.16, (0,-.06,.030)), (ts+.32, (0,-.055,.012))]); keys(e2, 'location', [(ts-.05, (0,-.0215,.012)), (ts+.16, (0,-.0615,.030)), (ts+.32, (0,-.0565,.012))])
    for i in range(7): h = heart(); h.rotation_euler = (PI/2,0,.2*math.sin(i)); t = ts+.12+i*.09; x = .03*math.sin(i*2.4)+.085; keys(h, 'location', [(t, (x,-.075,.09)), (t+.9, (x+.03*math.sin(i),-.09,.34))]); h.scale = (1.1,)*3; pop(h, t, .2)
    cam([(a, (.10,-.72,.20), (.02,0,.125)), (tf, (.04,-.60,.17), (.01,0,.125)), (b, (-.05,-.50,.16), (0,-.02,.135))], 48, 4, (0,-.03,.13))
def s27(a, b):   # a megaphone fires stories, free
    studio('dawn'); m = empty('mg', (-.10,.06,.115), None, (0,-.42,-.35)); R = simple(RED, .22, coat=.9, name='mgr'); revolve('c', [(.020,-.075),(.024,-.075),(.030,-.030),(.046,.015),(.078,.062),(.084,.066),(.082,.070),(.074,.064),(.042,.016),(.026,-.030)], R, m, 64, rot=(0,PI/2,0), axis='Z', angle=40); revolve('b', [(.001,-.120),(.026,-.118),(.030,-.112),(.030,-.080),(.024,-.074),(.001,-.074)], pcoat(CREAM, .3), m, 48, rot=(0,PI/2,0), axis='Z', angle=40); revolve('rg', [(.079,.060),(.086,.063),(.086,.069),(.080,.071)], brass(), m, 64, rot=(0,PI/2,0), axis='Z'); box('hd', (.018,.018,.075), (-.085,0,-.060), simple('#1a1a1c', .5, name='rubk'), m, .006); tag(m, (-.096,-.0305,.004), w=.046, col='#c4261b')
    st = empty('stand', (-.12,.08,0)); T = [_scr('scr_story', True)]+[_scr('scr_story%d' % i, True, c) for i, c in enumerate(('#ff8a3c','#3f9b2f','#ffcf4a'))]; r = np.random.default_rng(4); S_ = Vector((-.035,.035,.145)); t0 = w('मार्केटिंग')-.15
    for i in range(16):
        c = card = decal(T[i % 4], .062, .128, (0,0,0), (PI/2,0,0), None, .4, emit=.12)[0]; bk = box('bk', (.066,.132,.003), (0,0,-.0022), simple('#15171c', .3, .6, name='phb'), c, .002); t = t0+i*(b-t0-.25)/16; P1 = Vector((.02+r.uniform(-.10,.16), r.uniform(-.14,.16), .30+r.uniform(-.09,.12)))
        for q in range(8): u = q/7; p = S_.lerp(P1, 1-(1-u)**2.2); c.location = p+Vector((0,0,-.05*u*u)); s_ = .15+.95*min(1, u*1.8); c.scale = (s_,)*3; c.rotation_euler = (PI/2-.15, r.uniform(-.05,.05)+(1-u)*2.2, .3*(1-u)); [c.keyframe_insert(x, frame=F(t+u*.55)) for x in ('location','scale','rotation_euler')]
        keys(c, 'location', [(t+.55, tuple(c.location)), (t+1.8, (c.location.x+.02,c.location.y,c.location.z+.035))]); hide(c, [(a-9, True), (t, False)])
    for i in range(int((b-t0)*7)): m.scale = (1.06 if i % 2 else 1,)*3; m.keyframe_insert('scale', frame=F(t0+i/7))
    fr = empty('fr', (-.02,-.19,.115)); stext('फ्री!', .125, (.02,0,.062), (PI/2-.1,0,0), simple(MARI, .22, coat=.7, name='frm', emit='#ff9a10', es=.35), fr, A8, ext=.014, bevel=.003); pop(fr, w('फ्रीमध्ये')-.04, .3); cam([(a, (.20,-.86,.26), (-.02,.0,.175)), (t0+.3, (.10,-.86,.24), (0,.0,.20)), (b, (-.02,-.82,.23), (0,.0,.195))], 46, 6, (0,-.02,.2), bk=1.06)
# ------------------------------------------------------------------ repeat orders
def s28(a, b):   # the same loop every day: counter, scooter, counter
    studio('dawn'); R = .235; revolve('rd', [(R-.045,0),(R-.045,.004),(R+.045,.004),(R+.045,0)], simple('#1d2320', .8, name='road'), None, 96, (0,.05,.0005), axis='Z'); [box('ds', (.030,.006,.001), (R*math.cos(q),.05+R*math.sin(q),.0052), pcoat(CREAM, .8), None, 0, (0,0,q+PI/2)) for q in np.linspace(0, 2*PI, 18, endpoint=False)]; mini(.088, (0,.08,0), 0, a, b); 
    for k in range(2):
        s, Wh = scooter((0,0,.004), None, 0, .82); n = 15
        for i in range(n+1): u = i/n; q = -.9+PI*k+2.5*u*(b-a); s.location = (R*math.cos(q),.05+R*math.sin(q),.004); s.rotation_euler = (.12,0,q+PI/2) if False else (0,-.0,q+PI/2); s.keyframe_insert('location', frame=F(a+(b-a)*u)); s.keyframe_insert('rotation_euler', frame=F(a+(b-a)*u))
    ar = [(R+.075, q) for q in np.linspace(-2.6, 2.2, 40)]; 
    for sg in (0, PI): P_ = [((R+.072)*math.cos(q+sg),.05+(R+.072)*math.sin(q+sg)) for q in np.linspace(.35, 2.6, 24)]; V = []; [V.extend([((R+x)*math.cos(q+sg),.05+(R+x)*math.sin(q+sg),.004) for x in (.060,.082)]) for q in np.linspace(.35, 2.5, 24)]; g = simple(MARI, .4, coat=.4, name='arr', emit=MARI, es=.3); mesh('ar', V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(23)], g, None, False); q = 2.5+sg; mesh('ah', [((R+x)*math.cos(q+d),.05+(R+x)*math.sin(q+d),.004) for x, d in ((.040,0),(.102,0),(.071,.20))], [(0,1,2)], g, None, False)
    cam([(a, (.16,-1.04,.70), (0,.05,.075)), (b, (-.06,-.92,.62), (0,.05,.075))], 46, 6, (0,-.10,.08), bk=1.1)
def bubble(txt, name, loc, parent=None, w_=.13, col='#dff5cf', fg=INK, tail=True, sz=120):
    e = empty('bub', loc, parent); c = simple(col, .35, coat=.4, name='bb'+col); h = w_*.36; box('b', (w_,.012,h), (0,0,h/2), c, e, .005); tail and mesh('t', [(-w_*.30,-.005,.002),(-w_*.16,-.005,.002),(-w_*.32,-.005,-.020),(-w_*.30,.005,.002),(-w_*.16,.005,.002),(-w_*.32,.005,-.020)], [(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2),(0,3,4,1)], c, e, False); decal(paint_png('bb_'+name, (900,324), lambda d, Fn, im: d.text((450,170), txt, font=Fn(sz, HB), fill=fg, anchor='mm')), w_*.96, w_*.96*.36, (0,-.0066,h/2), (PI/2,0,0), e, .5); return e
def s29(a, b):   # every office group nearby
    studio('day'); r = np.random.default_rng(3); L = [(-.24,.16,.36,'#3f7f86'),(-.04,.26,.46,'#b0572f'),(.17,.18,.38,'#2f6a5a'),(.33,.30,.44,'#c98a2a'),(-.36,.34,.42,'#7a4a5a')]
    for i, (x, y, h, c) in enumerate(L): tw_ = tower((x,y,0), None, .15, .12, h, c, i+1, (('it','IT पार्क') if i == 0 else ('tu','Tarun Udyojak') if i == 1 else ('bn','बँक') if i == 2 else None)); pop(tw_, a-.10+i*.07, .28)
    mini(.055, (0,-.03,0), 0, a, b); T = np.linspace(w('सगळ्या'), w('ग्रुपवर')+.15, 5); tx = [('ऑफिस ग्रुप','og',(-.23,.06,.30)),('टीम लंच','tl',(-.02,.14,.40)),('४ थी मजला','fm',(.19,.08,.27)),('चहा गँग','cg',(-.13,.02,.185)),('अकाउंट्स','ac',(.12,.00,.165))]
    for (s_, k, p), t in zip(tx, T): pop(bubble(s_, k, (p[0]*.80,p[1]-.02,p[2]), None, .165, '#dff5cf' if k != 'cg' else '#ffffff', sz=140), t-.05, .26)
    cam([(a, (.20,-1.22,.38), (0,.10,.21)), (b, (-.06,-1.14,.34), (0,.10,.215))], 44, 6, (0,.05,.2), bk=1.12)
def s30(a, b):   # half past three
    studio('warm', table=False, back=False, k=.7); box('wl', (4,.05,4), (0,.12,0), boards(), None, 0); t = w('साडेतीन'); clock((0,.03,.02), None, .17, (1.0, 3.5), (a, t+.12)); st = [o for o in D().objects if o.name.startswith('sun')][0]
    for q, d_ in ((a, (-.6,-1.2,1.3)), (b, (-1.4,-1.1,.7))): st.rotation_euler = Vector(d_).to_track_quat('Z','Y').to_euler(); st.keyframe_insert('rotation_euler', frame=F(q))
    box('shf', (1.4,.16,.02), (0,.04,-.265), walnut(), None, .004); mug((-.13,.02,-.255), s=1.05); vadapav((.10,.02,-.255), None, .1, 1, 1.05); steam((.10,.03,-.17), .12, .2, (a, b), .4); area((.6,-1.2,.6), 9, '#fff0d8', .8, (0,0,0)); cam([(a, (-.20,-.94,-.04), (0,0,-.045)), (t, (.02,-.86,.02), (0,0,-.035)), (b, (.05,-.80,.03), (0,0,-.035))], 46, 6, bk=1.08)
def _chat(sent=True):
    def f(d, Fn, im):
        from PIL import Image
        d.rectangle([0,0,900,1860], fill='#efe7da'); d.rectangle([0,0,900,250], fill='#1c5a3c'); d.ellipse([50,85,180,215], fill=RED); logo_c(d, Fn, 115, 125, 48); d.text((215,120), 'ऑफिस ग्रुप', font=Fn(76, A8), fill='#ffffff', anchor='lm'); d.text((215,197), 'चटका · Tarun Udyojak', font=Fn(42, HS), fill='#cfe8d4', anchor='lm'); d.rounded_rectangle([60,320,560,430], 40, fill='#ffffff'); d.text((100,378), 'आज नाश्ता काय?', font=Fn(56, HS), fill='#333333', anchor='lm')
        if sent:
            d.rounded_rectangle([110,500,850,1420], 50, fill='#d8f5c4'); s = Image.open(SRC).convert('RGB'); W, H = s.size; s = s.crop((0, int(H*.30), W, int(H*.30)+int(W*.72))).resize((680, 490), Image.LANCZOS); im.paste(s, (140, 530)); d.text((480,1100), 'गरमागरम वडापाव', font=Fn(84, A8), fill=RED, anchor='mm'); d.text((480,1200), 'डेस्क बॉक्स मागवा', font=Fn(68, HB), fill=INK, anchor='mm'); d.text((480,1300), 'सव्वाचारला गेटवर', font=Fn(60, HB), fill='#3f7a2a', anchor='mm'); d.text((810,1378), '३:३०  ✓✓' if False else '३:३०', font=Fn(44, HS), fill='#5a7a5a', anchor='rm')
        d.rounded_rectangle([40,1690,740,1800], 55, fill='#ffffff'); d.text((90,1748), 'मेसेज', font=Fn(50, HS), fill='#9a9a9a', anchor='lm'); d.ellipse([765,1685,885,1805], fill='#2f9a3a'); d.polygon([(800,1712),(862,1745),(800,1778),(812,1745)], fill='#ffffff')
    return paint_png('chat%d' % sent, (900,1860), f)
def s31(a, b):   # one message goes out
    studio('dawn'); t = w('मेसेज')-.12; e, n = phone(_chat(False), (0,0,.012), (-.16,0,.10), None, .135, es=.62, stand=True); e2, n2 = phone(_chat(True), (0,-.0006,.012), (-.16,0,.10), None, .135, es=.62); hide(e2, [(a-1, True), (t, False)]); shake(e2, t, t+.25, .003); shake(e, t, t+.25, .003); P = [(-.20,.02,.20,'ऑर्डर!','o1'),(.20,.03,.24,'२ बॉक्स','o2'),(-.19,.02,.09,'मलाही!','o3')]
    for i, (x, y, z, s_, k) in enumerate(P): pop(bubble(s_, k, (x*.66,y-.05,z+.01), None, .125, '#ffffff', RED, sz=170), t+.16+i*.10, .24)
    mug((.17,.13,0)); vadapav((-.16,.14,0), None, .1, 1); cam([(a, (.12,-.96,.24), (0,0,.150)), (b, (-.02,-.87,.21), (0,0,.152))], 46, 4.5, (0,-.01,.15), bk=1.08)
def s32(a, b):   # order in, quarter past four, the scooter is off
    studio('day'); box('rd', (3,.17,.004), (0,-.03,.002), simple('#1d2320', .8, name='road'), None, 0); ds = [box('ds', (.05,.008,.001), (-1.2+i*.12,-.03,.0045), pcoat(CREAM, .8), None, 0) for i in range(24)]; t = w('सव्वाचार'); c = clock((.02,.20,.285), None, .098, (3.5, 4.25), (a+.2, t+.10)); [cyl('pl', (.02,.225,0), (.02,.225,.20), .008, iron(), None, 16)]; s, Wh = scooter((0,-.03,.004), None, 0, 1.55); keys(s, 'location', [(a, (-.62,-.03,.004)), (w('बरोबर'), (-.03,-.03,.004)), (t+.1, (.0,-.03,.004)), (b-.35, (.03,-.03,.004)), (b, (.42,-.03,.004))]); keys(s, 'rotation_euler', [(a, (0,-.10,0)), (w('बरोबर')-.1, (0,.0,0)), (w('बरोबर')+.05, (0,.07,0)), (w('बरोबर')+.2, (0,0,0)), (b-.35, (0,0,0)), (b-.2, (0,-.16,0)), (b, (0,-.08,0))])
    for h in Wh: keys(h, 'rotation_euler', [(a, (0,0,0)), (w('बरोबर'), (0,17,0)), (b-.35, (0,18.5,0)), (b, (0,30,0))])
    for i in range(3): o = bubble(('ऑर्डर आली','३ बॉक्स','५ बॉक्स')[i], 'or%d' % i, ((-.150,.190,-.158)[i],.10,(.345,.290,.235)[i]), None, .130, '#dff5cf', INK, sz=(140,165,165)[i]); pop(o, a+.05+i*.16, .24); 
    [tower((x,.55,0), None, .20, .12, h, c_, i) for i, (x, h, c_) in enumerate(((-.34,.40,'#3f7f86'),(.34,.46,'#b0572f')))]; mini_ = tag(None, (.02,.1865,.176), (PI/2,0,0), .10, '#c4261b'); cam([(a, (-.16,-1.22,.27), (0,.03,.175)), (b, (.05,-1.14,.23), (.0,.03,.180))], 46, 5, (0,-.05,.12), bk=1.08)
def s33(a, b):   # boom barrier up, box at the gate
    studio('day'); surf = simple('#1d2320', .8, name='road'); box('rd', (.24,2.2,.004), (.0,-.1,.002), surf, None, 0); tb = tower((0,.42,0), None, .46, .16, .50, '#3f7f86', 4, None); [box('pl', (.060,.060,.24), (x,.10,.12), pcoat('#efe2c8', .6), None, .004) for x in (-.18,.18)]; [box('pc', (.074,.074,.012), (x,.10,.246), simple(RED, .4, coat=.4, name='pcp'), None, .003) for x in (-.18,.18)]; g = cardbox('gate', (1400,300), lambda d, Fn, im: (d.rectangle([0,0,1400,300], fill='#1c5a3c'), d.text((700,118), 'ऑफिस गेट', font=Fn(170, A8), fill=CREAM, anchor='mm'), tu(d, Fn, (700,240), 70, '#ffd23f')), (0,.068,.285), (PI/2,0,0), None, .42, .014, '#1c5a3c')
    t = w('थेट'); bm = empty('bm', (-.145,.055,.105)); [box('b', (.030,.012,.014), (.015+.030*i,0,0), simple(RED, .4, coat=.4, name='bma') if i % 2 == 0 else pcoat(), bm, .001) for i in range(9)]; box('bp', (.034,.034,.115), (-.150,.055,.058), simple('#e39a1d', .4, coat=.4, name='bmp'), None, .004); keys(bm, 'rotation_euler', [(a, (0,0,0)), (t-.30, (0,0,0)), (t+.02, (0,-1.35,0)), (t+.12, (0,-1.25,0)), (t+.2, (0,-1.30,0))])
    e, l = deskbox((0,-.10,.004), None, .0, .92, 0); tg = w('गेटवर'); keys(e, 'location', [(a, (0,-1.1,.004)), (t-.05, (0,-.60,.004)), (tg-.05, (0,-.10,.004))]); keys(l, 'rotation_euler', [(tg-.05, (0,0,0)), (tg+.18, (-2.0,0,0)), (tg+.30, (-1.85,0,0))]); steam((0,-.10,.07), .28, .22, (a, b), .5, on=tg+.08); s, Wh = scooter((.27,-.06,.0), None, 2.5, .95); cam([(a, (.18,-1.16,.36), (0,.02,.15)), (t, (.08,-1.02,.33), (0,.02,.15)), (b, (-.03,-.86,.32), (0,-.01,.125))], 46, 5, (0,-.06,.10), bk=1.1)
def s34(a, b):   # Monday to Friday, every evening
    studio('dawn'); t = w('लोक'); D_ = ['सोम','मंगळ','बुध','गुरु','शुक्र']; P = [(-.155,.135),(0,.135),(.155,.135),(-.08,-.065),(.08,-.065)]; T = np.linspace(t, w('तिथूनच')+.10, 5); hv = vadapav((0,-.0,.0), None, .1, 1, 1.25, chil=False); keys(hv, 'location', [(a, (0,-.02,.02)), (t-.30, (0,-.02,.02)), (t-.05, (0,.0,-.16))]); steam((0,.0,.11), .15, .22, (a, t-.2), .5, hv); hide(hv, [(a-1, False), (t-.10, True)])
    for i, d_ in enumerate(D_):
        e = empty('dy', (*P[i],0)); box('b', (.142,.160,.016), (0,0,.008), simple(INK, .4, coat=.3, name='daybl'), e, .005); decal(note('day%d' % i, [(d_, 170)], (520, 220), font=A8), .115, .0487, (0,-.054,.0165), (0,0,0), e); bx, _ = deskbox((0,.022,.017), e, .0, .40, 1.75); drop(bx, T[i], .30, .18); pop(e, t-.28+i*.04, .25)
    su = [o for o in D().objects if o.name.startswith('sun')][0]; ck = clock((0,.285,.115), None, .075, (4.25, 4.26), (a, b)); tag(None, (0,-.170,.003), (0,0,0), .16)
    for q, d1 in ((a, (-.7,-1.0,1.2)), (w('संध्याकाळी'), (-1.5,-.6,.42)), (b, (-1.6,-.4,.32))): su.rotation_euler = Vector(d1).to_track_quat('Z','Y').to_euler(); su.keyframe_insert('rotation_euler', frame=F(q))
    cam([(a, (.10,-.52,.26), (0,0,.075)), (t-.30, (.04,-.52,.28), (0,0,.072)), (t, (.06,-.84,.56), (0,.06,.045)), (b, (-.04,-.76,.56), (0,.06,.040))], 46, 7, bk=1.18)
# ------------------------------------------------------------------ the sums
def _rcpt(d, Fn, im):
    W, H = im.size; d.rectangle([0,0,W,H], fill='#fdfaf1'); I = INK; ds = lambda y: [d.line([(x,y),(x+22,y)], fill=I, width=5) for x in range(40,W-40,38)]
    logo_c(d, Fn, W/2, 40, 175, RED); d.text((W/2,205), 'रोजचा हिशोब', font=Fn(60, HB), fill='#7a5a4a', anchor='mm'); ds(255)
    def row(y, l, v, s=84, c=I, q=.80): d.text((50,y), l, font=Fn(int(s*q), HB), fill='#5a4438', anchor='lm'); d.text((W-50,y), v, font=Fn(s, A8), fill=c, anchor='rm')
    row(350, '१ वडापाव', '₹२५', 120, I, .66); row(505, 'दिवसाला', '× १५० पीस', 100, I, .74); ds(600); row(715, 'रोज', '₹३,७५०', 160, RED); ds(840); d.text((W/2,935), 'महिन्याचा सेल (३० दिवस)', font=Fn(66, HB), fill='#5a4438', anchor='mm'); d.rounded_rectangle([40,1000,W-40,1230], 40, fill='#1c5a3c'); d.text((W/2,1124), '₹१,१२,५००', font=Fn(168, A8), fill='#ffd23f', anchor='mm'); tu(d, Fn, (W/2,1320), 62, RED); [d.polygon([(x,H),(x+16,H-22),(x+32,H)], fill=(0,0,0,0)) for x in range(0,W,32)]
def s35(a, b): _sheet(a, b)
def s36(a, b): _sheet(a, b)
def _sheet(a, b):
    """receipt running out of the printer, rows arrive on their words"""
    from PIL import Image
    studio('dawn'); A = CUTS['s35'][0]; W1 = {(x[3], x[0]): x[1] for x in SJ['words']}; at = lambda s, q: [v for (k, t), v in W1.items() if k == s and q in t][0]
    p = simple(RED, .28, coat=.7, name='prn'); box('b', (.30,.16,.10), (0,.37,.05), p, None, .014); box('t', (.25,.10,.012), (0,.37,.103), simple(INK, .3, coat=.6, name='prt'), None, .004); wm_plate((0,.2885,.060), (PI/2,0,0), None, .17); png = paint_png('receipt', (900,1400), _rcpt); im = Image.open(png); S_ = .25/900; RL = 1400*S_; Y0 = .285
    box('un', (.25,RL+.02,.0012), (0,Y0-RL/2,.0012), pcoat('#fdfaf1', .8), None, 0); R_ = [(0,270,A-.5),(270,425,at('s35','२५')),(425,620,at('s35','दिवसाला')),(620,860,at('s36','रोजचे')),(860,985,at('s36','महिन्याचा')),(985,1250,at('s36','१')),(1250,1378,at('s36','सेल'))]
    for i, (y0, y1, t) in enumerate(R_):
        q = f'{TX}/rc{i}.png'
        if not os.path.exists(q) or os.environ.get('RETEX'): im.crop((0,y0,900,y1)).save(q)
        n = N('rc%d' % i); uv = n.coord('UV'); tx = n.tex(q, uv); s = n.add('SeparateXYZ'); n.l.new(uv, s.inputs[0]); v = n.add('Value')
        for tt, x in ((t-.06, 0), (t+.24, 1.06)): v.outputs[0].default_value = x; v.outputs[0].keyframe_insert('default_value', frame=F(tt))
        n.p(Base_Color=tx.outputs[0], Roughness=.75, Alpha=n.math('MULTIPLY', n.math('DIVIDE', n.math('SUBTRACT', v.outputs[0], s.outputs[0]), .05, True), 1.0)); h = (y1-y0)*S_; o = mesh('rc', [(-.125,-h/2,0),(.125,-h/2,0),(.125,h/2,0),(-.125,h/2,0)], [(0,1,2,3)], n.m, None, False, uv=[(0,0),(1,0),(1,1),(0,1)], loc=(0,Y0-(y0+y1)/2*S_,.0021)); fixuv(o); o.visible_shadow = False
    vadapav((-.195,.10,0), None, .3, 1, 1.1, chil=False); chilli((.175,.10,.006), None, .075, (0,1.5,1.2)); vadapav((.200,-.02,0), None, -.3, 2, 1.0, garlic=True, chil=False); steam((-.195,.11,.09), .12, .22, (a, b), .45); Yr = lambda y: Y0-y*S_; B_ = CUTS['s36'][1]
    P_ = [(A, 230, .60, .05), (at('s35','२५'), 330, .56, .03), (at('s35','१५०'), 440, .55, .0), (at('s36','रोजचे'), 660, .55, -.03), (at('s36','महिन्याचा'), 880, .58, .0), (at('s36','१')+.3, 1040, .54, .02), (B_, 1060, .56, .0)]
    cam([(t, (x, Yr(y)-h*.62, h), (0, Yr(y)-.012, 0)) for t, y, h, x in P_], 42, 6)
def s37(a, b):   # rent, oil and stock, staff: the pile splits three ways
    import env; studio('warm'); r = np.random.default_rng(4); X = (-.156,0,.156); T = [w('भाडं'), w('तेल-सामान'), w('स्टाफचा')]
    for x, tx, c in zip(X, ('भाडं','तेल-सामान','स्टाफ'), (RED, '#1c5a3c', '#c9771a')):
        e = empty('tr', (x,-.02,0)); box('b', (.148,.21,.012), (0,0,.006), walnut('#6a4028', 3), e, .004); box('f', (.148,.012,.052), (0,-.105,.026), simple(c, .4, coat=.4, name='trf'+c), e, .004); decal(note('tr_'+c[1:], [(tx, 170 if len(tx) < 8 else 128)], (640,220), font=A8), .135, .0464, (0,-.1116,.027), (PI/2,0,0), e)
    for k in range(9):
        i = k % 3; o = env.bundle((0,0,0), PI/2+r.normal(0,.04), None, .92); lay = k//3; s0 = (r.normal(0,.002),.23,.002+.0215*(8-k)); t = T[i]-.02+lay*.07; dst = (X[i]+r.normal(0,.002), .0, .0125+lay*.0215); keys(o, 'location', [(a, s0), (t-.12, s0), (t, ((s0[0]+dst[0])/2,.11,max(s0[2],.10)+.06)), (t+.12, dst)])
    oilcan((-.20,.24,0), None, .2, .9); mug((.20,.22,0), rot=-.2); cam([(a, (.12,-1.02,.48), (0,.05,.08)), (b, (-.04,-.97,.42), (0,.0,.065))], 46, 6, bk=1.38)
def s38(a, b):   # evening: scooters keep leaving for the offices
    street('dusk'); counter(t=(a, b), lamps=1.0); te = w('आहे', True); su = empty('bsun', (0,6.0,.6)); revolve('sd', [(.001,0),(2.1,0),(2.12,.01),(.001,.02)], emis('#ff8a24', 1.4), su, 96, axis='Y'); keys(su, 'location', [(a, (-1.2,6.0,5.4)), (te+.3, (-.6,6.0,3.6)), (b, (-.5,6.0,3.4))]); T = [a+.05, w('रोजच्या')-.1, w('ऑर्डर्सचा'), te+.6]
    box('rd', (30,1.5,.012), (0,-2.9,.006), simple('#1d2320', .8, name='road'), None, 0); [box('ds', (.55,.07,.002), (-9+i*1.2,-2.9,.0135), pcoat(CREAM, .8), None, 0) for i in range(16)]
    for i, t in enumerate(T):
        s, Wh = scooter((0,0,.012), None, 0 if i % 2 == 0 else PI, 9.0); d = 1 if i % 2 == 0 else -1; y = -2.60 if d > 0 else -3.20; V_ = 5.2; keys(s, 'location', [(t-.6, (-d*4.6,y,.012)), (t+1.9, (d*(V_*2.5-4.6),y,.012))], True)
        for h in Wh: keys(h, 'rotation_euler', [(t-.6, (0,0,0)), (t+1.9, (0,V_*2.5/(.022*9),0))], True)
    box('ab', (.62,.05,.95), (-2.05,-1.5,.50), simple('#143524', .5, name='abd'), None, .01); decal(paint_png('aboard', (620,950), lambda d, Fn, im: (d.rounded_rectangle([14,14,605,935], 30, outline=MARI, width=10), logo_c(d, Fn, 310, 90, 170), d.text((310,360), 'आजचं तेल', font=Fn(108, A8), fill='#ffd23f', anchor='mm'), d.text((310,500), 'आजचा वडापाव', font=Fn(82, HB), fill=CREAM, anchor='mm'), d.text((310,660), '₹२५', font=Fn(190, A8), fill=CREAM, anchor='mm'), tu(d, Fn, (310,840), 74, '#bfe0c4'))), .60, .92, (-2.05,-1.527,.50), (PI/2,0,0), None, .5, emit=.1)
    steam((.55,-.5,1.35), .4, .7, (a, b), .45); cam([(a, (1.5,-6.6,1.35), (.1,-.8,1.60)), (te, (.2,-8.2,1.75), (0,-.4,1.85)), (b, (0,-9.4,1.80), (0,-.3,1.95))], 40, 6, (0,-1.0,1.6))
# ------------------------------------------------------------------ driver
def make(name):
    a, b = CUTS.get(name, (0, 1)); kit.T0 = a; NOW[0] = name; reset(); props.MESH.clear(); bpy.app.handlers.frame_change_pre.clear(); setup(thr=.05); globals()[name](a, b); aim_steam(); return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True); s.cycles.denoising_prefilter = os.environ.get('PF', 'FAST'); s.cycles.denoising_quality = os.environ.get('DQ', 'BALANCED'); s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 4))
    s.cycles.max_bounces = 3; s.cycles.diffuse_bounces = 1; s.cycles.use_light_tree = False
    if mode == 'still':
        W, H, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (270, 480, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W, H, n; s.view_settings.exposure = .35
        for i, u in enumerate(float(x) for x in sys.argv[4].split(',')): t1 = time.time(); s.frame_set(int(round(F(a+(b-a)*u)))); s.render.filepath = out.replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True); print(f'  {u} {time.time()-t1:.1f}s', flush=True)
    else:
        W, H, n = [int(x) for x in sys.argv[4:7]] if len(sys.argv) > 6 else (720, 1280, 5); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W, H, n; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'; im.exr_codec = 'ZIP'; Q = sys.argv[7:]
        s.frame_step = int(Q[2]) if len(Q) > 2 else 1; s.frame_start = int(Q[0]) if Q else 1; s.frame_end = int(Q[1]) if Q else int(math.ceil((b-a)*30))+1; s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)

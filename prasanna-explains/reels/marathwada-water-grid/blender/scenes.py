"""one function per shot. scenes.py <shot> still out.png t[,t..] [w h spp] | render outdir w h spp [f0 f1 step]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from works import *
import jcb
import json
S_ = json.load(open(ME_+'/shots.json')); CUTS = S_['cuts']; WD = json.load(open(ME_+'/../public/words.json'))
def tm(l, p, k=0): return [a for w, a, e, i in WD if i+1 == l and w.strip("'").startswith(p)][k]
FAST = {'s01','s11','s02','s03','s07','s14','s15','s35','s41','s49'}      # every frame rendered
DAY = dict(rot=200, k=1.15, sun=(38, 128), e=6.0, col='#ffe9cc')
def HZ(L=9000, col='#b4c0c6', s=.95, mx=.86):
    for m in D().materials:
        if m.name.startswith(('sgb','sge','sg','pic','emis')): m['fog'] = 1
    for o in D().objects:
        if o.name.startswith(('sb','se','sign')) and o.type == 'MESH' and max(o.dimensions) > 30: o.visible_shadow = False
    fog(L, col, s, 40, mx)
def day(**k): d = dict(DAY); d.update(k); hdri('day', **d)
def hot(**k): d = dict(DAY); d.update(dict(k=1.25, sun=(52, 140), e=6.6, col='#fff0d6')); d.update(k); hdri('day', **d)
def gold(**k): d = dict(rot=150, k=1.6, sun=(18, 118), e=5.6, col='#ffd3a0'); d.update(k); hdri('gold', **d)
def sunset(th=15, k=1.0, e=5.0, tint=(1,.74,.50,1)):
    hdri('gold', 315-th, k, (15, 90-th), e, '#ffb676', 1.2); nt = C.scene.world.node_tree; bg = next(x for x in nt.nodes if x.type == 'BACKGROUND'); src = bg.inputs[0].links[0].from_socket; m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1; m.inputs[7].default_value = tint; nt.links.new(src, m.inputs[6]); nt.links.new(m.outputs[2], bg.inputs[0])
def far(e=40000): C.scene.camera.data.clip_end = e; C.scene.camera.data.clip_start = .1
def fly(ks, lens=26, f=16): C.scene['fc'] = 1; cam(ks, lens, f); far()

MC = (25, 14)
def region(ks, lens=26): mcam([(t, (MC[0]+x, MC[1]-y, z), (MC[0]+tx, MC[1]+ty, tz)) for t, (x, y, z), (tx, ty, tz) in ks], lens)
def S(tx, w, loc, yaw=0, col=AMBER, t=None, sub=None, out=None, parent=None, pitch=0, tc=WHITE): return sign([(tx,1.0,tc)]+([(sub[0],sub[1],sub[2] if len(sub) > 2 else col)] if sub else []), w, loc, yaw, col, parent, t=t, out=out, pitch=pitch)
def yawto(p, c): return math.atan2(p[0]-c[0], -(p[1]-c[1]))*-1 if False else math.atan2(c[1]-p[1], c[0]-p[0])+PI/2
# ------------------------------------------------------------------ 1 hook
def s01(a, b):
    hot(sun=(40, 205)); H = dryplain(near=(1,-13.5), R=8.5, cell=.72); track(-420, 420); train(a, b, 26, 11, 16)
    deadtrees([(-16,13),(22,30),(-34,46),(9,74)], 2, 7.5); S('लातूर, २०१६', 13.5, (3,3.5,10.6), .10, AMBER, sub=('पाणी ट्रेनने आणलं',.52)); HZ(6500)
    fly([(a, (-3.5,-20.5,2.3), (3.6,2,5.6)), (b, (4.5,-18.0,1.7), (2.0,2,5.8))], 25)
def s02(a, b):
    hot(sun=(36, 215)); dryplain(near=(-2,-6), R=8, cell=.50); track(-420, 420); train(a, b, 60, 13, 16); HZ(6500); fly([(a, (-9.5,-4.6,.55), (6,-.6,2.6)), (b, (-8.2,-4.9,.62), (7,-.4,2.5))], 22)
def s03(a, b): day(); dam((a, b), opened=(4,5,6)); mesas(); HZ(); S('६ महाकाय धरणं', 78, (10,-2,58), -.55, SKY, t=tm(1,'सहा')-.05); fly([(a, (-64,-178,50), (12,0,20)), (b, (-46,-142,41), (12,0,22))], 26)
def s04(a, b):   # the pipe runs on under the land; dams stand behind
    day(sun=(40,150)); prof = lambda x: nz(x, np.asarray(x)*0, 40, 4, 5)*.8; cutface(prof, (-160,420), -150, [], 0, -13, 2.0); H = cutland(prof, farm(.55, .5), 420, 2400, 2.6); mesas(2600, 4, 90)
    for c in (20, 200, 380):
        [(clone(('bay',), bay_build, (c+i*BP,58,0)), clone(('gate', STEEL), gate_build(STEEL), (c+i*BP,50,15.5))) for i in range(-3, 4)]
        for s in (-1, 1): prism('eb', [(-40,-2),(-3,TOP),(3,TOP),(40,-2)], 0, 46, bankmat(), None, 0, (c+s*(3.5*BP) if s > 0 else c-3.5*BP-46,58,0), (0,0,0)) if False else box('ab', (9,16,TOP+3), (c+s*57,55,TOP/2-1.5), concrete('#aaa392', 6, 1.05, 2.4), None, .2)
    R = 3.4; t0 = a+.15; dt = .036; X = np.arange(-60, 330, 9.0)
    for i, x in enumerate(X): o = pipe((x,-.4,-21), 0, 9.02, R); tk = t0+max(0, i-3)*dt*1.7; vis(o, [(a-9, False), (tk, True)]); keys(o, 'location', [(tk, (x+14,-.4,-21)), (tk+.16, (x,-.4,-21))])
    n0 = len(D().objects); chevrons([(-60,-R-1.1,-21),(330,-R-1.1,-21)], a, b, 20, 34, 3.4, SKY); [vis(o, [(a-9, False), (a+1.55, True)]) for o in D().objects if o.name.startswith('chv')]; bushes(H, 700, 220, (120,120), 5, (.4, .8), lambda x, y: (y < 6)|((np.abs(y-52) < 26)))
    S('एकच पाईप', 25, (118,-6,-9.5), 0, SKY, t=tm(1,'एकाच')-.08); HZ(); fly([(a, (18,-66,18), (26,0,-5)), (b, (118,-84,8), (122,0,-9))], 24)
# ------------------------------------------------------------------ 2 uneven rain
def s05(a, b): mapset(dry=[(a, .15), (a+1.6, .75)]); outline(a+.05, AMBER, 1.0); tag((25,40), 'मराठवाडा', 130, 26, a+.55, post=False, pitch=-.72); region([(a, (0,330,560), (0,14,0)), (b, (0,270,480), (0,14,0))])
def s06(a, b):
    mapset(dry=.8, wet=[(a, 0), (a+.8, 1)]); outline(None, '#ffffff', .8); q = np.random.default_rng(4); mist([(70+q.uniform(-20, 150), 60+q.uniform(-110, 110), q.uniform(46, 62)) for _ in range(34)], (a-1, b+1), (46, 90), .46, '#f2f5f8', 3, .6)
    V, Fc = [], []; 
    for i in range(420): x, y = 105+q.uniform(-85, 95), 45+q.uniform(-105, 95); z = q.uniform(8, 34); k = len(V); V += [(x-.18,y,z),(x+.18,y,z),(x+.18,y,z+9),(x-.18,y,z+9)]; Fc.append((k,k+1,k+2,k+3))
    o = mesh('rain', V, Fc, glow('#a9d8f5', .9), None, False); o.visible_shadow = False; keys(o, 'location', [(a, (0,0,10)), (b, (0,0,-12))], True)
    tag((120,20), 'भरपूर पाऊस', 104, 84, a+.35, SKY, -.72, False); tag((-70,-20), 'कोरडं', 78, 30, tm(2,'असमान')-.05, RED, -.72, False); region([(a, (-8,290,480), (0,20,0)), (b, (8,270,455), (2,18,0))])
def s07(a, b): day(); dam((a, b), opened=range(1,10), trees=True); mesas(); HZ(); S('काठोकाठ', 36, (4,-3,47), -.40, SKY, t=tm(2,'काठोकाठ')-.1); fly([(a, (-74,-128,34), (4,-6,20)), (b, (-54,-106,26), (4,-6,21))], 25)
def s08(a, b): hot(sun=(48, 40)); dam((a, b), lvl=None, dry=False, river=None); mesas(); H = dam_h(165); HZ(); S('१०० किमीवर कोरडं', 92, (-2,30,52), PI+.42, RED, t=tm(2,'दुसरं')-.1); fly([(a, (-116,205,30), (-6,14,18)), (b, (-101,184,14), (-4,14,20))], 25)
def s09(a, b): hot(rot=120); canal((a, b)); bushes(lambda x, y: nz(x, y, 150, 4, 3)*2.4*0, 1500, 900, (0,600), 5, (.3, .8), lambda x, y: np.abs(x-cx(y)) < 22); mesas(5200, 6, 140); HZ(); S('उघडा कालवा', 24, (cx(70)+2,72,17), .04, AMBER, t=tm(2,'कालव्यांमधून')-.1); fly([(a, (-24,-26,34), (8,110,0)), (b, (-14,-6,23), (8,120,3))], 25)
def s10(a, b):
    sunset(74, 1.1, 6.0, (1,.86,.66,1)); canal((a, b), wl=-1.9); mesas(5200, 6, 140); q = np.random.default_rng(4); mist([(cx(y)+q.uniform(-5, 5), y, q.uniform(-1.6, .4)) for y in np.geomspace(17, 80, 56)], (a, b), (2.2, 5), .16, '#fff6e6', 5, 2.0, .8); HZ(5200, '#dcc7a6'); S('बाष्पीभवन', 4.6, (1.2,11,4.9), .02, RED, t=tm(2,'बाष्पीभवन')-.25); fly([(a, (-1.5,-6,1.6), (6,60,4.2)), (b, (.5,2,1.2), (6,64,4.6))], 24)
def s11(a, b):
    day(sun=(42,150)); q = lambda x: np.interp(np.abs(np.asarray(x, float)), [0, 3.6, 7.6, 8.4, 12.5, 15], [-3.6,-3.6,.35,.6,.6,0]); prof = lambda x: q(x)+nz(x, np.asarray(x)*0, 30, 4, 3)*.5*np.clip((np.abs(np.asarray(x, float))-15)/9, 0, 1); cutface(prof, (-60,60), -40, [], 0, -14, 1.6, .4); cutland(prof, farm(.4, .5), 60, 700, .8, lambda x, y: nz(x, y, 60, 4, 3)*1.2*np.clip(y/30, 0, 1)*np.clip((np.abs(x)-15)/9, 0, 1))
    L = [(-8.4,.62),(-3.6,-3.6),(3.6,-3.6),(8.4,.62),(8.4,.30),(3.75,-3.95),(-3.75,-3.95),(-8.4,.30)]; prism('lin', L, -.25, 300, concrete('#c9c1b0', 4, 1.3), None, 0); lake((a, b), (-9,9,.0,300), -1.4, .2, '#2c6468', '#5f7a5e', .4); facepoly('cw', [(-6.1,-1.4),(-3.6,-3.58),(3.6,-3.58),(6.1,-1.4)], [], simple('#2f86a6', .08, coat=.5, emit='#2f93bd', es=.25, name='cwf'), -.05)
    n = N('seep'); s = n.add('SeparateXYZ'); o = n.coord('Object'); n.l.new(o, s.inputs[0]); w = n.noise(.55, 5, .65, n.coord('Object', (1,1,.35))); d = n.math('SQRT', n.math('ADD', n.math('POWER', n.math('DIVIDE', s.outputs[0], 1.25), 2.0), n.math('POWER', n.math('DIVIDE', n.math('ADD', s.outputs[2], 5.0), 1.9), 2.0))); r = val(n, [(a-.2, 2.2), (b, 6.6)]); al = n.ramp(n.math('SUBTRACT', n.math('ADD', r, n.math('MULTIPLY', w, 5.0)), n.math('ADD', d, 2.2)), .0, .9); n.p(Base_Color=srgb('#1d2f38'), Roughness=.12, Coat_Weight=.6, Alpha=n.math('MULTIPLY', al, .78)); n.bump(w, .5, .1); facepoly('sp', [(-13,-22),(13,-22),(13,.2),(8.4,.28),(3.7,-3.97),(-3.7,-3.97),(-8.4,.28),(-13,.2)], [], n.m, -.04); vis(empty('z'), [])
    for i, x in enumerate((-5.4,-3.0,-1.2,1.5,3.4,5.6)): z0 = -4.0 if abs(x) < 3.7 else -4.0+(abs(x)-3.7)*.9; mdrops([(x,-.35,z0),(x+.2,-.4,z0-3),(x-.1,-.4,z0-9)], a, b, 4, .085, 4.5, i)
    S('गळती', 6.4, (0,-1.2,-8.6), 0, RED, t=tm(2,'गळतीतच')-.12); HZ(); fly([(a, (-5,-25,2.5), (0,0,-4.6)), (b, (-2,-21,0), (0,0,-5.4))], 25)
def mdrops(path, t0, t1, n=6, s=.12, v=3.0, seed=1):
    P = np.array(path, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.random.default_rng(seed); V, Fc = ico(2); T = d[-1]/v
    for i in range(n):
        o = mesh('dr', (V*np.array([1,1,1.7])).tolist(), Fc, drop_mat()); o.scale = (s*q.uniform(.6, 1.2),)*3; ph = (i+q.random()*.6)/n*T
        for f in range(0, int((t1-t0)*30)+4, 1): u = ((f/30+ph) % T)/T; u = u*u*.6+u*.4; o.location = [np.interp(u*d[-1], d, P[:, k]) for k in range(3)]; o.keyframe_insert('location', frame=1+f)
        linear(o)
# ------------------------------------------------------------------ 3-4 the plan, the logic
PX_ = lambda y: 16*np.sin(np.asarray(y, float)/150)+.0004*np.asarray(y, float)**2*.35
def field(g=.35, near=0, c=(0,140)): H = lambda x, y: nz(x, y, 170, 4, 3)*3.0*np.clip((np.abs(np.asarray(x)-PX_(y))-12)/60, 0, 1); land(H, farm(g, .7), 260, 2.6, 8000, 90, c); bushes(H, 1700, 1100, (0,700), 5, (.35, .9), lambda x, y: np.abs(x-PX_(y)) < 16); mesas(5200, 6, 150); return H
def service(H): Y = np.arange(-60, 900, 4.0); X = PX_(Y)-7.5; m = pbrm('red_laterite_soil_stones', 4, '#cbb79c', .9, .5, .05, .35, 1.35); V = [(X[i]+o, Y[i], .07) for i in range(len(Y)) for o in (-2.4, 2.4)]; mesh('sr', V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(Y)-1)], m, None, True)
def s12(a, b): day(sun=(40, 235)); H = field(); service(H); pipeline(PX_, -24, 1000, 1.5); HZ(); S('₹२५,०००+ कोटी', 13, (2.0,30,9.2), 0, AMBER, t=tm(3,'पंचवीस' if any(w.startswith('पंचवीस') for w, *_ in WD) else '२५')-.1, sub=('आराखड्याचा खर्च',.46)); fly([(a, (-7.5,-13,3.4), (3.2,40,5.2)), (b, (-5.6,-2,2.9), (3.2,46,5.8))], 25)
def netlines(a, d=.8, grow=True, r=1.0, puls=None, skip=(), v=30, col=SKY):
    for i, (p, q) in enumerate(NET):
        if (p, q) in skip: continue
        P3 = mline(route(p, q), r, col, a+.07*i if grow else None, d)
        if puls: pulses(P3, puls[0], puls[1], 2, v, r*2.0, ph=.37*i % 1, show=a+.07*i+d if grow else None)
def nodes(t=None, dams_=True, cities=True, s=1.0):
    V, Fc = ico(2)
    for k, p in (list(DS_.items()) if dams_ else [])+(list((q, CT[q]) for q in ('chh','beed','latur','dhara','nanded','parbhani','jalna','hingoli')) if cities else []): o = mesh('nd', (V*(3.6 if k in DS_ else 2.6)*s).tolist(), Fc, glow(SKY if k in DS_ else '#fff3d0', 3.2)); o.location = (*p, float(mz(*p))+2); o.visible_shadow = False; pop(o, t+.02*len(k), s=1) if t else None
def s13(a, b): mapset(dry=.45); outline(None, '#ffffff', .6); netlines(a+.05, .5, puls=(a, b)); nodes(a+.1); tag((25,205), 'मराठवाडा वॉटर ग्रिड', 230, 40, tm(3,"मराठवाडा" if any(e == 'मराठवाडा' for e, *_ in WD) else 'वॉटर')-.05, SKY, -.72, False); region([(a, (-20,310,510), (0,34,0)), (b, (10,280,480), (0,34,0))])
def pwr(a, b, P, **k): powerline(P, k.pop('yaw', PI/2), (a, b), **k)
def s14(a, b): day(sun=(36, 230)); H = field(.5); pwr(a, b, [(14+2*i, 40+i*230, -.3) for i in range(-1, 9)], nb=6, v=110, r=.07); HZ(); S('वीज', 13, (6,66,16), .05, '#ffd34d', t=tm(4,'वीज')-.1); fly([(a, (-17,-16,3.0), (8,90,23)), (b, (-13,2,8.0), (10,110,24))], 25)
def s15(a, b): sunset(75, .95, 4.6); land(lambda x, y: nz(x, y, 400, 4, 3)*3, farm(.3), 500, 6, 9000, 90, (0,300)); bigcity((110,1250), 260, 620); mesas(6000, 6, 180); pwr(a, b, [(-30+i*22, 30+i*215, 0) for i in range(-1, 6)], yaw=PI/2-.10, nb=7, v=150, r=.10); HZ(5200, '#d9b28c'); fly([(a, (-52,-60,40), (52,420,26)), (b, (-44,-34,46), (62,420,24))], 25)
def s16(a, b):
    day(sun=(42, 215)); prof = lambda x: nz(x, np.asarray(x)*0, 40, 4, 5)*.5; cutface(prof, (-160,160), -140, [], 0, -17, 1.6, .7); H = cutland(prof, farm(.6, .4), 120, 1600, 1.4); mesas(2600, 4, 90); T = (a, b); R = 1.35
    cutpipe(-60, 60, R, T, -.15, -15, 9); [cutpipe(R*.6, 15.2, .8, T, 0, 0, 8, 1.0, empty('ris', (x,-.15,-15), None, (0,-PI/2,0)), step=30) for x in (-9.5, 9.5)]; cutpipe(-60, 60, .9, T, -.15, -7.2, 9); 
    clone(('esr',), esr_build, (-9.5,13,0)); q = np.random.default_rng(4); housefield([(x+q.normal(0, 1), y+q.normal(0, 1), 0) for x in range(2, 60, 13) for y in (9, 23, 38, 54)]+[(x, y, 0) for x in range(-62, -20, 13) for y in (16, 32, 50)], s=(.75, .95)); bushes(H, 260, 110, (0,70), 5, (.4, .8), lambda x, y: y < 5)
    chevrons([(-60,-2.4,-15),(60,-2.4,-15)], a, b, 9, 10, 1.7); S('बंदिस्त पाईप्सचं जाळं', 14.0, (0,-2.6,-11.1), 0, SKY, t=tm(4,'पाईप्सच्या')-.1); HZ(); fly([(a, (-12,-48,14), (-1,0,-4)), (b, (3,-41,8), (0,0,-4.5))], 25)
# ------------------------------------------------------------------ 5 the loan
def meeting(fl=True):
    office()
    if fl: flag((-.23,.34,0), 'in', s=1.15); flag((.04,.34,0), 'jp', s=1.15, ph=1.2)
    report((0,-.02,0), .04, [('मराठवाडा',118),('वॉटर ग्रिड',118)], [('पहिला टप्पा',78)], key='p1'); pen = cyl('pn', (.20,-.12,.006), (.24,.03,.006), .0045, simple('#15181c', .2, .4, coat=.6, name='pen'), None, 16, .001); cyl('pc', (.24,.03,.006), (.2425,.04,.006), .004, simple('#d5b04a', .2, 1, name='gld'), None, 16, .001); [revolve('cup', [(.001,0),(.028,0),(.036,.05),(.037,.075),(.034,.075),(.032,.05),(.025,.006),(.001,.006)], simple('#f0eee8', .2, coat=.5, name='cup'), None, 40, (x,.12,0), axis='Z') for x in (-.42, .42)]
def s17(a, b): meeting(); S('जायका (JICA)', .50, (0,.30,.555), 0, AMBER, t=tm(5,'जायका')-.1, sub=('जपान · नोव्हेंबर २०२६',.48)); cam([(a, (-.16,-1.10,.62), (0,.15,.24)), (b, (.10,-.96,.52), (0,.15,.27))], 32, 5.6, (0,.1,.1))
def s18(a, b):
    day(sun=(42, 225)); yardground(); mesas(4200, 4, 130); pipestack((2.2,8,0), 5, 4, .62); pipestack((-6.5,17,0), 5, 4, .62); pal = pbrm('wood_table_worn', 1, '#b58a5a', .8, .4, .01)
    for i, (x, y, r) in enumerate(((-1.55,2.6,.06),(.35,1.6,-.05),(-.75,.1,.02))): box('pl', (1.72,1.18,.14), (x,y,.10), pal, None, .01, (0,0,r)); money(5, 7, 14, (x,y,.18), 2.1, i, r); 
    S('₹२०,००० कोटी', 4.6, (-.35,3.6,3.25), .02, AMBER, t=tm(5,'वीस' if any(w.startswith('वीस') for w, *_ in WD) else '२०')-.1, sub=('पहिल्या टप्प्यासाठी कर्ज',.40)); HZ(); fly([(a, (-3.4,-5.6,3.6), (-.2,3,1.35)), (b, (-1.6,-4.7,3.3), (-.2,3,1.5))], 28)
def s19(a, b): meeting(False); S('सकारात्मक प्रतिसाद', .40, (.02,.20,.235), 0, GREEN, t=tm(5,'सकारात्मक')-.1); cam([(a, (.24,-.78,.52), (0,.08,.12)), (b, (.12,-.70,.46), (0,.08,.13))], 32, 4, (0,.05,.05))
# ------------------------------------------------------------------ 6 phase one
D4 = (('chh','छ. संभाजीनगर','#ffb21a',4,'छत्रपती',76),('beed','बीड','#ff8a3d',4,'बीड',34),('latur','लातूर','#3dd6b8',4,'लातूर',42),('dhara','धाराशिव','#b79bff',4,'धाराशिवमधल्या',52))
def s20(a, b):
    T = {k: tm(6, w) for k, _, _, _, w, _ in D4}; mapset(dry=.25, dist={k: [(T[k]-.12, 0), (T[k]+.2, 1)] for k in T}); outline(None, '#ffffff', .5)
    for k, n, c, _, w, wd in D4: dline(k, T[k]-.1, c); tag(CT[k], n, wd, 17, T[k]-.08, c, -.72)
    region([(a, (-70,240,400), (-62,18,0)), (T['beed'], (-62,235,390), (-56,8,0)), (b, (-36,215,365), (-26,-22,0))])
def town(a, b, lit=False):
    q = np.random.default_rng(5); G = lambda x, y: nz(x, y, 200, 4, 2)*2.5; land(G, farm(.4, .5, .5), 420, 4, 8000, 90, (0,300)); P = [(i*15.5+q.normal(0, .8), j*14.5+q.normal(0, .8)) for i in range(-24, 25) for j in range(-3, 42) if i % 5 and j % 6 and q.random() < .93]; P = [p for p in P if np.hypot(p[0]-14, p[1]-52) > 15 and np.hypot(p[0]+10, p[1]-250)-300 < nz(p[0], p[1], 90, 3, 2)*80]; housefield([(x, y, float(G(x, y))-.2) for x, y in P], lit=lit); rm = road_mat(1.1); [box('st', (5.5,700,.1), (i*15.5,290,.75), rm, None, 0) for i in range(-25, 26, 5)]; [box('st', (800,5.5,.1), (0,j*14.5,.78), rm, None, 0) for j in range(0, 42, 6)]
    clone(('esr',), esr_build, (14,52,0)); clone(('esr',), esr_build, (-95,230,0)); bushes(G, 2600, 420, (0,300), 6, (.45, .95), lambda x, y: (np.abs((x+2.75) % 77.5-2.75) < 5)|(np.abs((y+3) % 87-3) < 5)); mesas(5200, 6, 150)
def s21(a, b): day(sun=(36, 235)); town(a, b); HZ(6000); S('सुमारे १ कोटी लोक', 40, (4,62,43), .02, AMBER, t=tm(6,'एक')-.12); fly([(a, (-24,-46,46), (8,80,14)), (b, (-12,-32,38), (8,80,17))], 25)
def s22(a, b):
    day(sun=(40, 215)); trench((a, b)); mesas(5200, 6, 150); bushes(lambda x, y: x*0, 1400, 1000, (0,700), 5, (.3, .8), lambda x, y: np.abs(x) < 40); r = jcb.build(dust=.5, plate='', operator=False); r['root'].location = (5.6,30,1.2); r['root'].rotation_euler[2] = PI; jcb.dig(r, F(a)-30, .75, -58); jcb.dig(r, F(a)+60, .75, -58)
    HZ(); S('३,०९५ किमी', 9.6, (-.4,25,8.6), 0, SKY, t=tm(6,'तीन' if any(w.startswith('तीन') and i == 5 for w, _, _, i in WD) else '३')-.1, sub=('बंदिस्त पाईपलाईन',.50)); fly([(a, (-1.4,-15,4.4), (.2,24,3.0)), (b, (-.4,-5,3.6), (.2,34,3.4))], 25)
def s23(a, b): day(sun=(40, 225)); land(lambda x, y: -.35+nz(x, y, 300, 4, 3)*5*np.clip((np.maximum(np.abs(x), np.abs(y-60))-130)/90, 0, 1), farm(.45, .7), 420, 4, 8000, 90, (0,200)); wtp((a, b)); bushes(lambda x, y: x*0-.3, 900, 420, (0,240), 5, (.4, .9), lambda x, y: (np.abs(x) < 97)&(np.abs(y-60) < 130)); mesas(5200, 6, 150); HZ(); S('१५ जलशुद्धीकरण केंद्रं', 46, (0,62,36), 0, SKY, t=tm(6,'पंधरा' if any(w.startswith('पंधरा') for w, *_ in WD) else '१५')-.1); fly([(a, (-46,-66,66), (2,40,8)), (b, (-22,-48,54), (2,44,10))], 25)
# ------------------------------------------------------------------ 7 the six dams
DN_ = dict(jaya=('जायकवाडी','जायकवाडी',50), maja=('माजलगाव','माजलगाव',48), manj=('मांजरा','मांजरा',40), terna=('निम्न तेरणा','निम्न',54), manar=('निम्न मनार','निम्न',54), ujani=('उजनी','उजनी',38))
def pins(ks, T): [tag(DS_[k], DN_[k][0], DN_[k][2], 16, T[k], SKY, -.80) for k in ks]
def s24(a, b):
    mapset(dry=.35); outline(None, '#ffffff', .5); T = dict(jaya=tm(7,'जायकवाडी')-.1, maja=tm(7,'माजलगाव')-.1, manj=tm(7,'मांजरा')-.1); pins(T, T); p = lambda k, d, z, o=0: ((DS_[k][0]+o, DS_[k][1]-d, z), (DS_[k][0]+o, DS_[k][1]+4, 6)); [mline(route(*e), .7, SKY, T[k]+.1, .7) for e, k in ((('d:jaya','d:maja'),'maja'),(('d:maja','d:manj'),'manj'))]
    mcam([(a, (-78,-70,165), (-74,56,6)), (T['maja'], (-56,-90,185), (-54,34,6)), (b, (-46,-125,225), (-44,14,6))], 28)
def s25(a, b):
    mapset(dry=.35); outline(None, '#ffffff', .5); T = dict(terna=tm(7,'निम्न',0)-.1, manar=tm(7,'निम्न',1)-.1, ujani=tm(7,'उजनी')-.1); pins(T, T); [tag(DS_[k], DN_[k][0], DN_[k][2], 16, None, SKY, -.80) for k in ('manj',)]
    mcam([(a, (58,-215,235), (54,-62,4)), (T['manar'], (68,-225,245), (64,-58,4)), (T['manar']+.7, (66,-235,265), (62,-54,4)), (T['ujani']+.25, (-14,-275,430), (-6,-50,4)), (b, (-10,-270,420), (-5,-50,4))], 28)
def s26(a, b): mapset(dry=.3); outline(None, '#ffffff', .5); netlines(a+.02, .5, puls=(a, b)); nodes(None); tag((10,205), '६ धरणं, एक जाळं', 210, 40, tm(7,'सहा')-.08, SKY, -.72, False); region([(a, (-50,290,470), (-18,24,0)), (b, (-10,280,480), (-4,32,0))])
# ------------------------------------------------------------------ 8 two-way flow, sensors, quake
def deep(X=60, zb=-30, rock=-8): prof = lambda x: np.asarray(x, float)*0+6+nz(x, np.asarray(x)*0, 20, 4, 5)*.3; cutface(prof, (-X,X), zb, [], .9, rock, -4.4, .5); cutland(prof, farm(.5, .4), X, 900, 1.2, None, .9)
def s27(a, b): day(sun=(44, 205)); deep(); m = a+(b-a)*.52; cutpipe(-16, 16, 1.6, (a, b), 0, 0, 8, 1.0, None, step=6.2, rev=m); chevrons([(-9,-2.0,0),(9,-2.0,0)], a, b, 5, 7, 1.5, WHITE, rev=m, es=3); S('दुहेरी प्रवाह', 5.6, (0,-1.6,3.9), 0, SKY, t=a+.12); HZ(); fly([(a, (-1.6,-11.4,2.2), (0,0,.9)), (b, (1.0,-10.6,1.8), (0,0,1.0))], 24)
def s28(a, b):
    hdri('day', 120, .55, (50, 210), 2.2); fl = concrete('#aaa598', 3, 1.2); box('f', (14,9,.2), (0,2,-1.5), fl, None, 0); box('w', (14,.3,6), (0,4.6,1.4), concrete('#b7b1a2', 3, 1.25, 1.5), None, 0); [box('w', (.3,9,6), (s*7,2,1.4), concrete('#b7b1a2', 3, 1.2, 1.5), None, 0) for s in (-1, 1)]; e = empty('vc', (0,0,0)); R = .62; cyl('p', (-8,0,0), (8,0,0), R, pipeskin(), e, 64, 0); valve(e, -.75, R, (a-.5, b+.5, 2.4)); [box('sd', (.5,1.3,1.0), (x,0,-1.0), concrete('#b9b3a6', 3, 1.2), None, .03) for x in (-2.6, 2.6)]
    b_ = empty('sn', (.95,0,0)); g = simple('#e7e9e8', .35, .1, coat=.3, name='snb'); cyl('ck', (0,0,.55), (0,0,1.0), .10, simple('#c9ccce', .3, .9, name='bolt'), b_, 20, .01); revolve('cl', [(R*1.0,-.12),(R*1.07,-.12),(R*1.07,.12),(R*1.0,.12)], simple('#c9ccce', .3, .9, name='bolt'), b_, 48, (0,0,0), (0,0,-PI/2)); box('bx', (.62,.36,.44), (0,0,1.22), g, b_, .04); box('sc', (.40,.02,.20), (0,-.185,1.27), glow('#2fe08a', 1.8), b_, 0); cyl('an', (.2,0,1.44), (.2,0,1.95), .014, simple('#17191b', .4, name='ant'), b_, 10, 0); rings((1.15,0,1.95), a+.05, b, .85, 4, GREEN, (PI/2,0,0), .02, .4, 2.6)
    S('SCADA सेन्सर', 2.3, (.35,.6,2.75), 0, GREEN, t=tm(8,'SCADA')-.08); area((-2,-3,4), 260, '#fff1dc', 2, (0,0,0)); cam([(a, (-1.6,-4.6,1.5), (.3,0,1.05)), (b, (-.5,-4.1,1.35), (.35,0,1.15))], 27, 5.6)
def s29(a, b):
    day(sun=(40, 160)); T = (a, b); t1 = tm(8,'तिथून')-.1; tworeservoirs(T, [(a, -1.0), (t1, -1.0), (b, -4.4)], [(a, -11.2), (t1, -11.2), (b, -6.4)]); mesas(2600, 4, 90); chevrons([(-46,-4.0,-29),(46,-4.0,-29)], t1, b, 7, 12, 3.2); 
    S('जास्तीचं पाणी', 27, (-17,-4,15.5), 0, SKY, t=tm(8,'जास्तीचं')-.1); S('टंचाई', 18, (19,-4,8), 0, RED, t=tm(8,'टंचाईच्या')-.1); HZ(); fly([(a, (-32,-80,24), (-20,0,-9)), (t1, (-18,-98,22), (-10,0,-12)), (b, (4,-108,18), (0,0,-14))], 23)
def s30(a, b):
    mapset(dry=.35, dist={'latur': [(tm(8,'लातूर')-.1, 0), (tm(8,'लातूर')+.25, 1)], 'dhara': [(tm(8,'धाराशिव')-.1, 0), (tm(8,'धाराशिव')+.25, 1)]}); outline(None, '#ffffff', .5)
    for k, w, n, wd in (('latur','लातूर','लातूर',34),('dhara','धाराशिव','धाराशिव',42)): t = tm(8, w); dline(k, t-.1, RED); tag(CT[k], n, wd, 14, t-.08, RED, -.78); p = CT[k]; rings((p[0],p[1],float(mz(*p))+5), t+.1, b+.2, 30, 4, RED, (0,0,0), .035, .62, 2.4)
    S('भूकंपप्रवण भाग', 62, (6,-52,50), 0, RED, t=tm(8,'भूकंपप्रवण')-.1, pitch=-.78); mcam([(a, (0,-222,225), (4,-62,8)), (b, (10,-206,205), (4,-62,10))], 28)
def s31(a, b):
    day(sun=(44, 205)); q = empty('shk', (0,0,0)); deep(60, -30, -4); L = 5.0; R = 1.25; E = []
    for i in range(-5, 6): e = empty('sg', (i*L,-1.0,0)); pipe((-L/2,0,0), 0, L*1.02, R, '#2a4f63', e); revolve('gk', [(R*1.02,L/2-.32),(R*1.26,L/2-.32),(R*1.26,L/2-.06),(R*1.02,L/2-.06)], glow(GREEN, .9), e, 48, rot=(0,0,-PI/2)); E.append(e)
    for f in range(0, int((b-a)*30)+5, 2):
        t = f/30; am = .34*min(1, t/.4); w = lambda x: am*math.sin(1.9*x/L-2*PI*1.15*t)
        for i, e in zip(range(-5, 6), E): x = i*L; e.location = (x+.12*am*math.sin(2*PI*1.15*t+i), -1.0, w(x)); e.rotation_euler = (0, -math.atan2(w(x+L/2)-w(x-L/2), L), 0); e.keyframe_insert('location', frame=1+f); e.keyframe_insert('rotation_euler', frame=1+f)
    rings((0,-1.6,-7), a, b, 14, 4, RED, (PI/2,0,0), .018, .5, 2.2); S('लवचिक जोड', 5.6, (0,-2.6,3.7), 0, GREEN, t=tm(8,'भूकंपरोधक')-.05, sub=('भूकंपरोधक',.5)); HZ(); fly([(a, (-3.5,-14.5,2.6), (0,0,.4)), (a+.9, (-1.4,-13.7,2.45), (.1,0,.55)), (b, (1.5,-12.5,2.0), (0,0,.7))], 25)
def s32(a, b): gold(sun=(26, 235), rot=60); yardground(); mesas(4200, 4, 130); [pipestack((x,y,0), 6, 4, .55, 6, 0, '#2a4f63') for x, y in ((0,6),(9.2,6.5),(-9.2,6.3),(0,16),(9.2,17),(-9.2,16.5),(4,28),(-6,28))]; S('डक्टाईल आयर्न', 4.3, (.2,5.2,5.15), 0, AMBER, t=tm(8,'डक्टाईल')-.1, sub=('मजबूत पाईप',.5)); HZ(); fly([(a, (-2.0,-2.2,1.6), (.3,7,2.9)), (b, (-1.2,-4.4,1.9), (.2,7,2.9))], 26)
# ------------------------------------------------------------------ 9-10 the real game
def s33(a, b): hdri('storm', 40, .55, (30, 215), .9, '#cfdcec'); H = dryplain(near=(0,-6.5), R=7, cell=.6, trees=False); [pipe((0,y,1.75), PI/2, 6.03, 1.7, '#234355') for y in (.5, 6.5, 12.5, 18.5)]; box('in', (3.4,.1,3.4), (0,17,1.7), simple('#000000', 1, name='blk'), None, 0); S('२ मोठे प्रश्न', 4.4, (0,-.3,4.75), 0, RED, t=tm(9,'दोन')-.1); HZ(2600, '#8794a0'); fly([(a, (-1.1,-11.5,1.5), (0,2,2.5)), (b, (0,-7.8,1.8), (0,2,2.6))], 26)
def olddesk(): office(.85, True)
def s34(a, b): olddesk(); report((0,.05,0), .10, [('वॉटर ग्रिड',118),('आराखडा',118)], [('२०१९',100)], '#5a4a3a', 'old', h=.045); S('२०१९', .20, (-.02,.30,.42), .03, AMBER, t=tm(10,'दोन' if any(w.startswith('दोन') and i == 9 for w, _, _, i in WD) else '२०१९')-.1); S('₹२२ कोटी', .30, (0,.24,.27), .03, RED, t=tm(10,'बावीस' if any(w.startswith('बावीस') for w, *_ in WD) else '२२')-.1, sub=('आराखड्याचा खर्च',.42)); q = np.random.default_rng(3); V, Fc = ico(1); cam([(a, (.24,-.86,.60), (0,.10,.10)), (b, (-.12,-.74,.48), (0,.10,.12))], 32, 4, (0,.05,.05))
def s35(a, b):
    hdri('day', 200, 1.2, (40, 128), 0); l = D().lights.new('sun', 'SUN'); l.energy = 6; l.angle = .014; l.color = srgb('#ffe9cc')[:3]; so = link(D().objects.new('sun', l)); n = 4
    for f in range(0, int((b-a)*30)+5): u = (f/30/(b-a)*n) % 1; el, az = math.radians(16+44*math.sin(PI*u)), math.radians(95+150*u); so.rotation_mode = 'QUATERNION'; so.rotation_quaternion = Vector((math.sin(az)*math.cos(el), math.cos(az)*math.cos(el), math.sin(el))).to_track_quat('Z', 'Y'); so.keyframe_insert('rotation_quaternion', frame=1+f)
    H = dryplain(near=(0,-3), R=10, cell=.62); pg = simple('#c9a26a', .8, name='peg', bump=.2); rd = simple('#d6382b', .6, name='pegr'); P = [(s*2.3, y) for y in np.arange(-5, 60, 4.5) for s in (-1, 1)]; [(box('pg', (.11,.11,1.0), (x,y,.45), pg, None, .008), box('pt', (.12,.12,.2), (x,y,.88), rd, None, .008)) for x, y in P]; [tube('rp', [(s*2.3,y,.8),(s*2.3,y+2.25,.66),(s*2.3,y+4.5,.8)], .012, simple('#f1efe8', .8, name='rope'), None, 1) for s in (-1, 1) for y in np.arange(-5, 55, 4.5)]; deadtrees([(-9,24),(13,40)], 4, 8)
    Y = '२०१९ २०२० २०२१ २०२२ २०२३ २०२४ २०२५ २०२६'.split(); d = (b-a-.35)/8
    for i, y in enumerate(Y): o = S(y, 4.6, (0,8,4.6), 0, RED if i == 7 else AMBER); vis(o, [(a-9, False), (a+.02+i*d, True)]+([(a+.02+(i+1)*d, False)] if i < 7 else [])) if i else vis(o, [(a-9, True), (a+.02+d, False)])
    HZ(); fly([(a, (-1.2,-11.5,1.6), (0,6,2.6)), (b, (-.4,-9.6,1.5), (0,6,2.8))], 25)
def s36(a, b):
    olddesk(); report((0,.05,0), .10, [('वॉटर ग्रिड',118),('आराखडा',118)], [('२०१९',100)], '#5a4a3a', 'old', h=.045); t0 = a+.45; r = report((0,.05,.0465), -.05, [('प्राथमिक',118),('अहवाल',118)], [('२०२६',100)], '#1f5a86', 'new', h=.024); keys(r, 'location', [(t0-.45, (.10,-.1,.60)), (t0, (0,.05,.0465))]); keys(r, 'rotation_euler', [(t0-.45, (.5,.15,-.4)), (t0, (0,0,-.05))]); vis(r, [(a-9, False), (a, True)]); q = np.random.default_rng(2); [dust((.12*math.cos(k),.05+.16*math.sin(k),.03), t0, .10, 4, '#d8cbb6', 1.3, k+3, .30, .10) for k in range(6)]; C.scene['fc'] = 1
    S('नवा अहवाल', .30, (0,.26,.30), .02, SKY, t=tm(10,'नवा')+.15, sub=('केंद्राकडे',.52)); cam([(a, (-.22,-.78,.54), (0,.10,.09)), (b, (.10,-.68,.44), (0,.10,.11))], 32, 4, (0,.05,.05))
def s37(a, b):
    day(sun=(38, 225)); H = field(.4); service(H); t0 = a+.05; pipeline(PX_, -24, 800, 1.5, t0, .024); HZ(); S('टार्गेट २०२९', 12, (1.5,32,9.4), 0, AMBER, t=tm(10,'दोन',1)-.1 if sum(w.startswith('दोन') and i == 9 for w, _, _, i in WD) > 1 else tm(10,'२०२९')-.1); fly([(a, (9.5,-14,6.4), (2.5,40,4.6)), (b, (8.2,-4,5.2), (2.8,46,5.4))], 25)
# ------------------------------------------------------------------ 11 the bigger question
def s38(a, b):
    t1 = tm(11,'पाऊस')-1.3; m = mapset(dry=[(a, .0), (t1, .15), (t1+1.3, 1.25)], wet=0); outline(None, RED, .9); tag((25,198), 'पाऊसच पडला नाही तर?', 250, 40, tm(11,'पाऊस')-.15, RED, -.74, False); region([(a, (26,320,540), (0,20,0)), (b, (-8,270,470), (0,20,0))])
def s39(a, b):
    hot(sun=(44, 60)); dam((a, b), lvl=None, river=None); mesas(); H = dam_h(165); c = (-70,150); g = lambda x, y: H(np.array(x), np.array(y))+.05; z = float(g(*c)); cracked((c[0],c[1]+4), 14, .66, g); [pipe((c[0]-1.5-6.0*i,c[1]+2.2,z+1.75), PI, 6.03, 1.0) if False else pipe((c[0]-7.0-6*i,c[1]+1.5,z+1.55), 0, 6.03, .95) for i in range(3)]; [box('sd', (.7,2.2,1.0), (x,c[1]+1.5,z+.35), concrete('#b9b3a6', 4, 1.2), None, .04) for x in (c[0]-2.4, c[0]-9)]
    mdrops([(c[0]-1.0,c[1]+1.5,z+.72),(c[0]-.96,c[1]+1.5,z+.02)], a, b, 1, .075, .9, 1); 
    S('पाणी येणार कुठून?', 6.6, (c[0]-1.2,c[1]-2,z+5.4), PI-.30, RED, t=tm(11,'पाणी')-.1); HZ(); fly([(a, (c[0]+1.6,c[1]+13.5,z+2.0), (c[0]-1.6,c[1]-3,z+2.5)), (b, (c[0]+.4,c[1]+11.0,z+1.7), (c[0]-1.6,c[1]-3,z+2.7))], 25)
def s40(a, b): hdri('day', 90, .9, (50, 210), 1.0); pumphall((a, b)); S('३,००० किमी पंपिंग', 8.4, (-1.8,17,7.0), 0, AMBER, t=tm(11,'तीन')-.1); C.scene.camera = None; cam([(a, (-2.6,-12.5,4.4), (-1.2,20,3.2)), (b, (-2.4,-8.0,4.0), (-1.2,24,3.6))], 24, 11)
def s41(a, b): sunset(60, .9, 4.0, (1,.72,.52,1)); field(.3); pwr(a, b, [(8+3*i, 22+i*200, -.3) for i in range(-1, 7)], nb=11, v=220, r=.08, col='#ffb21a'); HZ(5200, '#d9a684'); S('प्रचंड वीज', 15, (2,36,15.5), 0, AMBER, t=a+.12); fly([(a, (-13,-11,2.2), (6,60,22)), (b, (-12,-6,3.4), (6,60,23))], 24)
# ------------------------------------------------------------------ 12 what experts say
def s42(a, b):
    hot(sun=(56, 200)); H = dryplain(near=(0,-4), R=9.5, cell=.68, mix_=True); [pipe((-60+6*i,9,1.5), 0, 6.03, 1.1) for i in range(22)]; [box('sd', (.8,2.4,1.0), (-58+6*i,9,.25), concrete('#b9b3a6', 4, 1.2), None, .04) for i in range(22)]; deadtrees([(-7,15),(9,26),(18,44)], 1, 8)
    S('नवीन पाऊस पाडत नाही', 9.6, (0,7,6.6), 0, RED, t=tm(12,'नवीन')-.1); HZ(); fly([(a, (-2.6,-14,3.0), (0,8,8.8)), (a+1.5, (-1.6,-13,2.6), (0,8,4.6)), (b, (.4,-11,2.1), (0,8,4.3))], 25)
def s43(a, b):
    day(sun=(40, 160)); T = (a, b); t1 = a+.3; tworeservoirs(T, [(a, -1.5), (b, -5.0)], [(a, -11.5), (b, -5.4)], three=True, D=14); mesas(2600, 4, 90); chevrons([(-60,-4.0,-29),(-4,-4.0,-29)], a, b, 4, 12, 3.2); chevrons([(60,-4.0,-29),(4,-4.0,-29)], a, b, 4, 12, 3.2); S('स्मार्ट वाटप', 34, (0,-4,17), 0, GREEN, t=tm(12,'स्मार्ट')-.1, sub=('आहे त्याच पाण्याचं',.5)); HZ(); fly([(a, (-14,-122,40), (0,0,-12)), (b, (6,-112,24), (0,0,-13))], 22)
def s44(a, b): gold(sun=(24, 60), rot=100); H = field(.55); service(H); pipeline(PX_, -30, 1000, 1.5); lake((a, b), (-420,-60,150,900), .9, .25, '#2c6473', '#4f7470', .3); HZ(6500, '#d6c3a4'); fly([(a, (18,-28,17), (0,60,1)), (b, (13,-12,12), (1,70,2.5))], 25)
def s45(a, b):
    mapset(dry=.2); outline(None, '#ffffff', .5); netlines(a, .1, False, .7); nodes(None, True, False); src = k2w((118, 420)); u = [src, src+[4,30], src+[14,58], DS_['ujani']-[4,-2]]; t0 = tm(12,'कृष्णा')-.1; V = [route(src, DS_['ujani'], 40, 10), route(src+np.array([52,-6]), CT['dhara'], 40, 9)]
    for i, P in enumerate(V): P3 = mline(P, 1.9, '#38b6ff', t0+.25*i, .9, 3.2); pulses(P3, t0+1.0+.25*i, b, 3, 60, 3.4, show=t0+1.0+.25*i)
    tag(src+[40,-2], 'कृष्णा-भीमा खोरं', 100, 14, t0, '#38b6ff', -.74, False); [tag(DS_['ujani'], 'उजनी', 36, 14, t0+.8, SKY, -.74)]; mcam([(a, (-50,-400,360), (-56,-88,0)), (b, (-42,-360,340), (-46,-76,0))], 27)
def s46(a, b): day(sun=(38, 235)); H = village((a, b)); mesas(5200, 6, 120); HZ(); c = float(24*math.sin(20/95)+8*math.sin(20/37)); S('गावातच पाणी अडवा', 22, (c+2,30,14.5), 0, GREEN, t=tm(12,'पाणी',1)-.1 if sum(w == 'पाणी' and i == 11 for w, _, _, i in WD) > 1 else a+.9); fly([(a, (-20,-34,19), (c+4,46,1)), (b, (-12,-21,14), (c+4,50,3.5))], 24)
# ------------------------------------------------------------------ 13 concept
def s47(a, b): mapset(dry=.45); outline(None, '#ffffff', .5); nodes(a+.05, True, False, 1.25); t0 = tm(13,'एकाच')-.2; netlines(t0, .9, puls=(t0+.8, b), r=1.1, v=36); nodes(t0+1.0, False, True); region([(a, (-90,300,330), (-36,-10,0)), (b, (20,370,450), (0,8,0))])
def s48(a, b): mapset(dry=.1, out=.75); outline(None, '#ffffff', .6); netlines(a, .1, False, 1.2, (a, b), v=36); nodes(None); region([(a, (0,250,590), (0,-20,0)), (b, (0,200,540), (0,-20,0))])
# ------------------------------------------------------------------ 14 the question
def s49(a, b): sunset(70, 1.25, 1.7); dam((a, b), opened=(3,4,5,6,7), river=.4); mesas(4600, 6, 160); HZ(6000, '#d8b48f'); S('२०२९: दुष्काळ संपेल?', 52, (6,-2,50), -.28, AMBER, t=tm(14,'दोन' if any(w.startswith('दोन') and i == 13 for w, _, _, i in WD) else '२०२९')-.1); fly([(a, (-78,-190,34), (6,0,22)), (b, (-46,-142,44), (6,0,26))], 25)
def s50(a, b): day(sun=(36, 230)); village((a, b)); mesas(5200, 6, 120); HZ(); S('की छोटे पाणलोट?', 38, (6,86,34), 0, GREEN, t=tm(14,'छोटे')-.15); fly([(a, (-40,-52,62), (4,70,2)), (b, (-22,-26,48), (4,84,8))], 24)
def s51(a, b): day(sun=(36, 230)); village((a, b)); mesas(5200, 6, 120); HZ(); fly([(a, (-22,-26,48), (4,84,8)), (b, (-12,-10,42), (4,96,9))], 24)
def clear_lens(a, b, r=17.0):
    """no foliage closer than r metres to the camera path; trees that no frame can see are removed (they only cost sync time)"""
    s = C.scene; P = []; M = []; cd = s.camera.data; ty = cd.sensor_width/2/cd.lens*1.14; tx = ty*9/16*1.10+.03      # portrait: the sensor width is the long side
    for f in np.linspace(F(a), F(b), 14): s.frame_set(int(f)); w = s.camera.matrix_world; P.append(tuple(w.translation)); M.append(np.array(w.inverted()))
    s.frame_set(1); P = np.array(P); m = np.concatenate([P, (P[1:]+P[:-1])/2]); tot = [0, 0]
    for o in list(D().objects):
        if o.type != 'MESH' or 'sc' not in o.data.attributes or not o.modifiers: continue
        me = o.data; n = len(me.vertices); v = np.empty(n*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); A = {}
        for k, t in (('sc', np.float32), ('rz', np.float32), ('ix', np.int32)): q = np.empty(n, t); me.attributes[k].data.foreach_get('value', q); A[k] = q
        if o.name.startswith('hed') or A['sc'].max() < .2: continue
        c = v+np.array([0,0,4.5])*A['sc'][:, None]; d = np.min([np.linalg.norm(c-p, axis=1) for p in m], 0); see = np.zeros(n, bool)
        for w in M: q = c@w[:3, :3].T+w[:3, 3]; z = -q[:, 2]; see |= (z > -12)&(np.abs(q[:, 0]) < np.maximum(z, 0)*tx+22)&(np.abs(q[:, 1]) < np.maximum(z, 0)*ty+22)
        k = np.nonzero((d >= r)&see)[0]; tot[0] += n; tot[1] += len(k); nm = D().meshes.new(me.name+'c'); nm.vertices.add(len(k)); nm.vertices.foreach_set('co', v[k].ravel())
        for q, t in (('sc', 'FLOAT'), ('rz', 'FLOAT'), ('ix', 'INT')): nm.attributes.new(q, t, 'POINT').data.foreach_set('value', A[q][k])
        o.data = nm
    print('trees', tot, flush=True)
TUN = set()
def make(name):
    reset(); a, b = CUTS[name]; T0[0] = a; pe.T0[0] = a; globals()[name](a, b); setup(bounces=4); s = C.scene; s.cycles.denoising_prefilter = 'FAST'; s.cycles.denoising_quality = 'BALANCED'; s.cycles.adaptive_min_samples = 3; s.cycles.diffuse_bounces = 1 if name not in TUN else 2; s.frame_start = 1
    clear_lens(a, b)
    if s.get('fc'): face_cam()
    if s.get('fz'): facez()
    s.cycles.transparent_max_bounces = 200 if s.get('fc') else 16; return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True); s.view_layers[0].use_pass_vector = mode != 'still'
    if mode == 'still':
        s.view_settings.exposure = .12+S_['expo'].get(name, 0)      # what grade.py adds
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

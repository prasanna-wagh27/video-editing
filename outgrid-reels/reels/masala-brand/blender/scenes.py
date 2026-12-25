"""30 shots of the masala-brand reel. usage: python3 scenes.py <shot> still <out.png> <sec,sec..> [w h spp] | python3 scenes.py <shot> render <outdir> [w h spp] [f0 f1 [step]]
Times are absolute voiceover seconds. Every 2nd frame is rendered (grade.py rebuilds the in-betweens) except the windows listed in render_all.sh."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mprops import *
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
DAY = dict(elev=32, az=222, strength=.10, dust=1.6, clouds=.55, sun_strength=4.6); MORN = dict(elev=16, az=128, strength=.10, dust=1.8, clouds=.4, sun_strength=3.6, ccol='#ffe2c4')
EVE = dict(elev=9, az=236, strength=.10, dust=2.2, clouds=.6, sun_strength=2.6, ccol='#ffcfa8'); DULL = dict(elev=36, az=215, strength=.095, dust=4, clouds=.9, sun_strength=1.2, sun_size=20, sat=.5, ccol='#cfd4d8'); IN = dict(elev=38, az=200, strength=.16, dust=1.5, clouds=.4, sun_strength=2.2)
def desk(bg='wall', w=1.7, d=1.05, dy=2.6, warm=22):
    warm *= 2.0 if bg == 'wall' else 1.4;
    """table-top set (top at z=0) in front of a blurred room"""
    if bg == 'shed': behind(lambda: (shed(9, 7, 4.4, None, e_=70), grinder((-1.7,1.6,0), .3), packer((1.6,1.7,0), -.3)), dy=dy)
    elif bg == 'shop': behind(lambda: (plane('fl', -8, 8, -5, 6, 0, STONE('#8b857b', .6, .6)), shelf((0,1.4,0), 4.6, (.05,.5,.95,1.4,1.85,2.3), None, 0, 3, (3,)), light('AREA', (0,-.4,2.9), 90, '#fff0da', 2, (0,1.4,1.2))), dy=dy-1.2)
    else:
        def room_():
            plane('fl', -8, 8, -5, 6, 0, WOOD('#6b4a30', 1.2)); box('bw', (14,.1,5), (0,2.6,2.5), PLAS('#8fa8a0'), None, 0); shelf((1.15,2.35,0), 1.5, (1.0,1.45,1.9), None, 0, 5, (1,)); box('wi', (1.3,.05,1.5), (-1.1,2.54,1.9), emis('#e8f1ff', 2.0), None, 0); [box('wf', (.06,.08,1.6), (-1.1+q,2.50,1.9), simple('#e9e3d4', .5, name='wfr2'), None, .003) for q in (-.68,0,.68)]; plant((-2.3,2.0,0), 1.2)
        behind(room_, dy=dy-1.0)
    table(w, d); key_((-1.2,-1.4,1.5), warm, '#ffe6c4', 1.0, (0,0,.1)); light('AREA', (1.4,.5,1.3), warm*.45, '#dfe8ff', .9, (0,0,.1)); light('AREA', (0,1.2,1.9), warm*1.2, '#fff0de', 1.6, (0,2.6,.6))
def spices(sc=1.0):
    chillies((-.36,-.10,0), 13, .085, 1); [cinnamon((.20+i*.026,-.17-i*.004,0), 1.15+i*.12) for i in range(3)]; [star((.09+i*.045,-.24-(i % 2)*.03,0), .020, i) for i in range(3)]; seeds((-.12,-.21,0), 45, .055); turmeric((.40,-.10,0), .5); turmeric((.43,-.03,0), 1.8)
def walk(who, loc, rot, t, clip='m_walk_neutral', pre=0):
    """continuous walk: the clip carries root motion for one double step, so the holder is moved on by one stride at every repeat. returns (empty, arm, metres per second)"""
    f0 = int(round(F(t)))-pre; e, arm, o = P(who, clip, loc, rot, f0, 0); d = D().objects[arm['drv']]; st = d.animation_data.nla_tracks[0].strips[0]; n = st.action_frame_end-st.action_frame_start; st.repeat = 6; S = C.scene
    S.frame_set(f0); C.view_layer.update(); p0 = d.matrix_world.translation.copy(); S.frame_set(int(f0+n)-1, subframe=.98); C.view_layer.update(); D_ = d.matrix_world.translation-p0; D_ *= n/(n-.02); D_.z = 0; L = Vector(e.location)
    for k in range(6): e.location = L+D_*k; e.keyframe_insert('location', frame=f0+k*n)
    for fc in fcurves(e):
        for q in fc.keyframe_points: q.interpolation = 'CONSTANT'
    return e, arm, D_/(n/30)
def carry(arm, side='R', rot=0, col='#e2c79a', full=True):
    """bag hanging from a hand: follows the hand position but stays upright"""
    h = empty('bagh', (0,0,0)); c = h.constraints.new('COPY_LOCATION'); c.target = arm; c.subtarget = f'Bip01 {side} Finger2' if f'Bip01 {side} Finger2' in arm.pose.bones else f'Bip01 {side} Hand'; t = tote((0,0,-.50), rot, .40, .19, .30, h, col, full, .22); return t
def tag(txt, loc, size=.16, col='#ffffff', bg='#1d7a3c', rot=0, face=None): o = label(txt, size, loc, (PI/2,0,rot), col, None, bg=bg, pad=(.45,.16), rad=.3); return o
# ------------------------------------------------------------------ loan, cheque
def s01(a, b):
    desk('wall'); doc('loan', (-.10,.02,0), .40, .05); B = env.stack((.33,.03,0), 30, (2,2), -.10, None, .95)
    st = stamper(); key(st, 'location', [(F(a), (.30,-.45,.42)), (F(.78), (.18,-.40,.36)), (F(1.10), (-.02,-.135,.15)), (F(1.20), (-.02,-.135,.022)), (F(1.32), (-.02,-.135,.022)), (F(1.62), (.10,-.34,.26)), (F(b), (.42,-.60,.44))])
    m = label('मंजूर', .060, (-.02,-.150,.0125), (0,0,.20), '#1d7a3c', None, border='#1d7a3c', bg='#f7f3e7', rough=.8, pad=(.4,.12)); J.popin(m, F(1.24), 2)
    camera([(F(a), (-.30,-.86,.74), (.0,.05,.0)), (F(1.2), (-.02,-.90,.80), (.05,.0,.0)), (F(b), (.08,-.92,.76), (.06,.01,.01))], 35, 5.6, fo(0,-.02,.02))
def shedpair(ma, mb, a, xa=.62, oa=10, ob=20, hero=True, y=0, ra=.95, rb=-.95):
    if hero: P(HERO, ma, (-xa,y,0), ra, F(a), oa)
    P(SELL, mb, (xa,y,0), rb, F(a), ob)
def s02(a, b):
    shed(9, 7, 4.4, None, e_=60); grinder((-1.25,1.75,0), .25); packer((1.45,1.9,0), -.25); sky(**IN); t = table(.92, .56); t.location = (0,-.34,.80); shedpair('m_gestic_listen_accept_01', 'm_gestic_talk_relaxed_01', a, .60, 6, 26)
    c = cheque((-.24,-.40,.803), -.10); f = F(3.62)
    for q in range(9): u = q/8; e = 1-(1-u)**2.4; c.location = (-.24+.46*e,-.40-.02*e,.803); c.rotation_euler = (0,0,-.10+.18*e); c.keyframe_insert('location', frame=f+q*1.9); c.keyframe_insert('rotation_euler', frame=f+q*1.9)
    linear(c); key_((-1.8,-3.6,2.9), 120); key_((2.4,-2.6,2.6), 50, '#dfe8ff'); camera([(F(a), (.45,-3.9,1.74), (0,0,1.42)), (F(3.4), (.18,-3.45,1.80), (0,-.08,1.30)), (F(b), (.05,-2.95,1.92), (.02,-.12,1.22))], 32, 5, fo(0,-.2,1.2))
def s03(a, b):
    shed(9, 7, 4.4, None, e_=55); grinder((-1.7,2.3,0), .3); mixer_((1.7,2.6,0), -.15); sky(**IN); P(HERO, 'm_idle_neutral_01', (0,0,0), .12, F(a), 20); key_((-1.8,-2.8,2.5), 110); key_((2.2,-1.0,2.4), 60, '#cfe0ff', 1.2, (0,0,1.4)); camera([(F(a), (.55,-3.3,1.50), (0,0,1.38)), (F(b), (.12,-1.85,1.60), (.0,0,1.53))], 34, 3.2, fo(0,-.05,1.55))
def s04(a, b):
    desk('wall'); c = cheque((-.62,-.06,.002), .22); f = F(a)
    for q in range(9): u = q/8; e = 1-(1-u)**2; c.location = (-.62+.62*e,-.06+.05*e,.002); c.rotation_euler = (0,0,.22-.16*e); c.keyframe_insert('location', frame=f+q*1.55); c.keyframe_insert('rotation_euler', frame=f+q*1.55)
    linear(c); st = stamper(); key(st, 'location', [(F(a), (.36,-.42,.44)), (F(7.02), (.22,-.24,.34)), (F(7.24), (.01,-.03,.16)), (F(7.32), (.01,-.03,.006)), (F(7.45), (.01,-.03,.006)), (F(7.70), (.16,-.24,.24)), (F(b), (.36,-.42,.36))])
    m = label('थांबा', .070, (.0,-.015,.0045), (0,0,.22), '#d0261b', None, border='#d0261b', bg='#f3efe4', rough=.8, pad=(.4,.12)); J.popin(m, F(7.36), 2); bundle_ = env.stack((.46,.24,0), 6, (1,1), .3, None, .9)
    camera([(F(a), (-.16,-.72,.56), (-.04,.0,.0)), (F(7.3), (-.03,-.66,.52), (0,.01,.0)), (F(b), (.0,-.60,.50), (0,.0,.0))], 35, 5.6, fo(0,-.02,.0))
def s05(a, b):
    desk('wall', warm=26); bowl_of((-.27,.05,0), .105, RED, 1); bowl_of((0,-.03,0), .105, YEL, 2); bowl_of((.27,.05,0), .105, GRN, 3); spices()
    for i, (k, x, r) in enumerate((('red',0,0),('yel',-.21,.12),('brn',.21,-.12))): o = pouch(k, (x,.24+.02*abs(i > 0),0), r, None, 1.18 if i == 0 else 1.08); drop(o, 9.62+i*.17, .34, .17)
    camera([(F(a), (-.52,-.66,.30), (-.16,-.02,.05)), (F(9.3), (-.05,-.86,.34), (0,.03,.08)), (F(b), (.05,-.92,.36), (0,.10,.115))], 36, 4.5, fo(0,.0,.08))
def s06(a, b):
    works('मसाला शेड', False, True, sx=-1.95, sz=.72); sky(**DAY); env.tree('neem1', (-9.5,9,0), 6.5); env.tree('mango1', (10,8,0), 6); P(HERO, 'm_gestic_presentation_left_01', (-.55,-1.6,0), 2.5, F(a), 20); t = tag('ठरलं', (.55,3.5,4.75), .60, bg='#1d7a3c'); pop(t, 11.28, .2)
    key_((-3.4,-6.5,3.2), 160, tgt=(-.4,-1.6,1.3)); camera([(F(a), (.4,-8.9,1.55), (-.35,1,2.05)), (F(b), (-.1,-8.1,1.70), (-.35,1,2.15))], 30, 6.3, fo(0,0,1.5))
def s07(a, b):
    shed(9, 7, 4.4, None, e_=60); sky(**IN); grinder((-1.02,.55,0), .22); mixer_((.0,2.55,0), 0); packer((1.02,.75,0), -.22)
    for i, (x, y, z) in enumerate(((-1.02,.0,2.10),(-.05,2.05,1.80),(1.0,.2,2.70))): pop(tag('फायनल', (x,y,z), .19), 12.22+i*.20, .17)
    key_((-2.4,-3.6,2.9), 130); key_((2.6,-2.8,2.6), 60, '#dfe8ff'); camera([(F(a), (.8,-6.0,1.5), (0,1,1.45)), (F(b), (.15,-5.3,1.62), (0,1,1.55))], 30, 5.6, fo(0,.8,1.2))
# ------------------------------------------------------------------ the night
def s08(a, b):
    env.ground(tint='#94867a', site=60, flat=.35, tracks=False, green=0); teastall(1.05, 1.15); sky(-4, 250, .10, sun=False, clouds=.12); W = PLAS('#6f7f8f'); box('hs', (5.5,3,4.2), (-3.6,6.2,2.1), W, None, .02); box('hs2', (5,3,3.4), (3.4,7.2,1.7), PLAS('#8a7a68'), None, .02)
    for x, y, z in ((-4.5,4.66,2.7),(-2.6,4.66,2.7),(2.6,5.66,1.9),(4.3,5.66,1.9)): box('lw', (.95,.05,.9), (x,y,z), emis('#ffc873', 3.2), None, 0); [box('lf', (.05,.08,.9), (x+q,y-.02,z), BLK(), None, 0) for q in (-.48,0,.48)]
    cyl('lp', (-1.85,2.6,0), (-1.85,2.6,4.6), .055, STEEL(), None, 16); box('la', (.9,.05,.05), (-1.45,2.6,4.58), STEEL(), None, .005); box('lh', (.42,.18,.07), (-1.05,2.6,4.54), emis('#ffd9a0', 14), None, .01); light('SPOT', (-1.05,2.5,4.4), 900, '#ffc27a', .15, (-.5,.6,0), spot=95); bulbs((.05,.75,2.12), (2.05,.75,2.12), 6, .10, True)
    P(HERO, 'm_gestic_listen_relaxed_01', (-.56,0,0), .78, F(a), 20); P(FR, 'm_gestic_talk_right_01', (.28,.05,0), -.78, F(a), 8)
    light('AREA', (1.05,.55,2.08), 42, '#ffcf96', .8, (0,-.1,1.0)); key_((-1.7,-2.9,2.5), 95, '#ffd2a0', 1.2, (-.2,0,1.3)); key_((2.3,-2.2,2.4), 34, '#8fb4ff', 1.2, (0,0,1.3)); light('AREA', (-2.4,2.2,2.6), 60, '#8fb4ff', 1.0, (-.3,0,1.4))
    camera([(F(a), (.35,-4.1,1.42), (.10,.2,1.42)), (F(15.7), (-.55,-3.2,1.55), (-.02,0,1.45)), (F(b), (-1.20,-2.05,1.62), (.02,0,1.52))], 32, 3.6, fo(.15,0,1.5))
def line_(a, b, film='red', dx=1.05, n=9, x0=-1.9, step=.36, y=-.62):
    """packing line: pouches slide down the chute of the packer and ride away on the belt"""
    conveyor((.35,y-.30,0), 4.2, 0, .42, .50); O = [pouch(film if i % 1 == 0 else 'yel', (x0+i*step,y-.30,.50), .10*math.sin(i*2.1), None, 1.05) for i in range(n)]; ride(O, dx*(b-a), F(a), F(b)); return O
def s09(a, b):
    shed(9, 7, 4.4, None, e_=60); sky(**IN); e = packer((-.55,.35,0), 0, 'red'); grinder((1.75,1.9,0), -.3); mixer_((-2.6,2.2,0), .1); v = .95; step = .34; per = step/v; y = -.57
    conveyor((1.0,y,0), 3.7, 0, .42, .50); n = int((b-a)/per)+2
    for i in range(-8, n):
        t0 = a+i*per+.12; o = pouch('red', (-.55,y,.50), .10*math.sin(i*2.1), None, 1.12); x0 = -.55   # t0 = touches the belt
        if t0 > a-.02:
            for q in range(5): u = q/4; o.location = (x0,.02+(y-.02)*u,.92-.42*u*u); o.rotation_euler = (-.55*(1-u),0,.10*math.sin(i*2.1)); f = F(t0-.20*(1-u)); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
            s0 = tuple(o.scale); [(setattr(o, 'scale', tuple(s*w for s in s0)), o.keyframe_insert('scale', frame=F(t0-.20)+df)) for df, w in ((-1,.0001),(0,1))]
        ts, te = max(a, t0), min(b+.1, t0+3.3/v)
        if te <= ts: D().objects.remove(o); continue
        for t in (ts, te): o.location = (x0+v*(t-t0),y,.50); o.keyframe_insert('location', frame=F(t))
        linear(o)
    P('operator', 'm_idle_neutral_03', (.95,.55,0), .1, F(a), 30); key_((-1.6,-3.4,2.7), 120, tgt=(0,0,.9)); key_((2.6,-2.6,2.4), 60, '#dfe8ff', tgt=(.4,0,.9)); camera([(F(a), (-1.25,-3.1,1.30), (-.25,-.1,1.02)), (F(b), (.55,-3.25,1.36), (.15,-.1,.98))], 32, 4.5, fo(0,-.5,.8))
def pileup(cx, cy, R, H, n, seed=3, t0=None, t1=None, z=0):
    """mountain of pouches: random pouches on a cone surface, layer by layer"""
    r = np.random.default_rng(seed); out = []; heap((cx,cy,z), R*.84, H*.88, '#5a3a28', None, 5)
    for i in range(n):
        u = (i+.5)/n; h = H*(1-math.sqrt(1-u)); rad = R*math.sqrt(1-u); ang = i*2.39996+r.normal(0, .2); o = pouch(KIND[int(r.integers(3))], (cx+rad*math.cos(ang)*r.uniform(.90,1.02),cy+rad*math.sin(ang)*r.uniform(.90,1.02),z+h+.01), 0, None, 1.15); o.rotation_euler = (-math.radians(r.uniform(38,72)),r.normal(0,.35),ang+PI/2+r.normal(0,.5)); out.append((u, o))
    if t0 is not None:
        for u, o in out: drop(o, t0+(t1-t0)*u, .5, .14)
    return out
def s10(a, b):
    shed(9, 7, 4.4, None, e_=45); sky(**IN); packer((-2.3,2.3,0), .3); pileup(.30, 1.05, 1.45, 1.75, 420); r = np.random.default_rng(8)
    for i in range(10): t = a+.05+i*.10; o = pouch(KIND[i % 3], (.30+r.uniform(-.5,.5),.9+r.uniform(-.4,.3),1.55), 0, None, 1.15); o.rotation_euler = (-1.0,.3,r.uniform(0,6)); drop(o, t, 1.3, .30)
    P(HERO, 'm_gestic_shrug_01', (-.82,-.55,0), .15, F(a), 14); key_((-1.8,-3.6,2.8), 130); key_((2.6,-2.6,2.6), 55, '#dfe8ff'); camera([(F(a), (.35,-4.3,1.55), (-.05,.2,1.18)), (F(b), (.15,-4.75,1.62), (-.05,.2,1.22))], 31, 5, fo(-.5,-.4,1.3))
def s11(a, b):
    bedroom(); P(HERO, 'm_sit_chair_idle_nervous_01', (-.22,-.26,.03), .10, F(a), 24); clock((.62,1.93,2.02), .19, (2,47), F(a), F(b)); light('AREA', (-1.15,2.55,2.35), 260, '#86adff', 1.1, (-.1,-.2,.5)); key_((-2.0,-2.6,2.5), 46, '#8fb0ff', 1.4, (-.2,0,1)); light('AREA', (1.95,-1.5,1.6), 60, '#ffb070', .5, (-.2,-.2,1.05)); light('AREA', (1.2,.2,2.9), 12, '#a8bfff', 1.2, (.7,1.9,1.9)); sky(-5, 20, .05, sun=False)
    camera([(F(a), (-.75,-3.75,1.42), (-.02,.3,1.16)), (F(b), (-.30,-2.75,1.40), (.02,.2,1.15))], 32, 4, fo(-.2,-.2,1.1))
def s12(a, b):
    desk('wall', warm=20); light('SUN', (0,0,4), 2.4, '#ffd6a0', .06, None).rotation_euler = (.75,-.75,0); P(HERO, 'm_sit_table_gestic_thoughtful', (.05,1.02,-.78), 0, F(a), 30); chai((-.40,.12,0)); q0 = cheque((0,-.10,.003), .04); vis(q0, None, 25.18); e, L, R = torn((0,-.10,.003), .04); vis(e, 25.18)
    for p, s in ((L,-1),(R,1)):
        for q in range(9): u = q/8; k = 1-(1-u)**2.2; p.location = (s*.075*k,-.012*s*k,.030*math.sin(PI*u)); p.rotation_euler = (.0,s*.22*math.sin(PI*u),-s*.16*k); p.keyframe_insert('location', frame=F(25.18)+q*1.6); p.keyframe_insert('rotation_euler', frame=F(25.18)+q*1.6)
        linear(p)
    m = label('कॅन्सल', .072, (0,-.10,.012), (0,0,.20), '#d0261b', None, border='#d0261b', bg='#f3efe4', rough=.8, pad=(.4,.12)); m.location.z = .034; J.popin(m, F(25.42), 4)
    camera([(F(a), (.42,-1.25,.52), (.02,.35,.16)), (F(24.5), (.10,-.92,.60), (.0,.05,.02)), (F(25.3), (.0,-.86,.68), (.0,-.05,.0)), (F(b), (-.02,-.84,.66), (.0,-.05,.0))], 34, 5, fo(0,-.10,.02))
# ------------------------------------------------------------------ the running factory, own packing
def s13(a, b):
    works('मसाला फॅक्टरी'); machines(); sky(**DAY); env.tree('neem1', (-9.8,10,0), 7); env.tree('mango1', (9.6,3,0), 5.5); cartons(3.9, 3.0, 2, 1, 3, 0, seed=4, rag=.2); P('operator', 'm_idle_neutral_03', (2.6,3.0,0), .3, F(a), 20)
    P(HERO, 'm_gestic_talk_relaxed_01', (-.40,-1.6,0), .95, F(a), 30); P(OWN, 'm_gestic_listen_accept_01', (.62,-1.55,0), -.95, F(a), 6); key_((-3.0,-6.0,3.0), 150, tgt=(0,-1.6,1.3)); camera([(F(a), (1.9,-9.0,1.75), (-.45,1.2,2.25)), (F(27.6), (.8,-7.2,1.62), (-.15,0,1.75)), (F(b), (.15,-5.2,1.55), (.08,-1.5,1.44))], 31, 5.6, fo(.1,-1.5,1.4))
def s14(a, b):
    desk('shed', warm=26); B = env.stack((-.34,-.16,0), 1, (1,1), .22, None, 1.55)[0]; drop(B, 30.10, .45, .22); K = ('red','yel','brn'); T = 31.42
    for i in range(5):
        x, y = ((-.11,.07,.25)[i] if i < 3 else (-.02,.16)[i-3]), (.14 if i < 3 else .24); r = .05*math.sin(i*3); o = pouch('blank', (x,y,0), r, None, 1.05); t = T+i*.15; vis(o, None, t); q = pouch(K[i % 3], (x,y,0), r, None, 1.05); f = F(t)
        for df, s in ((-1,.0001),(0,.96),(3,1.16),(6,1.05)): q.scale = (s if df != -1 else .0001,)*3; q.keyframe_insert('scale', frame=f+df)
        for df, w in ((0,-1.3),(6,0)): q.rotation_euler = (0,0,r+w); q.keyframe_insert('rotation_euler', frame=f+df)
    camera([(F(a), (-.34,-.80,.34), (-.20,-.02,.08)), (F(30.7), (-.20,-.84,.34), (-.10,.04,.09)), (F(31.4), (.02,-.86,.33), (.07,.12,.11)), (F(b), (.13,-.80,.30), (.07,.13,.11))], 35, 5, fo(-.02,.08,.1))
def s15(a, b):
    shed(9, 7, 4.4, None, e_=60); sky(**IN); packer((-1.35,1.5,0), .15, 'red'); grinder((1.55,1.7,0), -.25); mixer_((.05,2.75,0), 0); conveyor((0,-.15,0), 4.4, 0, .42, .72); O = [pouch(KIND[i % 3], (-2.6+i*.33,-.15,.72), .1*math.sin(i*2), None, 1.15) for i in range(14)]; ride(O, .75*(b-a), F(a), F(b))
    P('operator', 'm_gestic_talk_right_01', (-.62,.42,0), .15, F(a), 12); P(HERO, 'm_gestic_listen_accept_01', (.62,.45,0), -.35, F(a), 10); cartons(2.7, .9, 1, 1, 4, 0, seed=3); key_((-1.8,-3.6,2.8), 125); key_((2.6,-2.6,2.5), 60, '#dfe8ff'); camera([(F(a), (-.9,-3.6,1.62), (-.05,.2,1.20)), (F(b), (.45,-3.25,1.60), (.05,.2,1.20))], 32, 4.5, fo(0,.2,1.2))
def s16(a, b):
    desk('shed', warm=26); t = tote((0,.02,0), .06, .50, .26, .30, None, '#e2c79a', False, .19); r = np.random.default_rng(5); pouch_row(-.70, -.40, .20, 0, kinds=('red','yel'), seed=2); pouch_row(.42, .72, .22, 0, kinds=('brn','red'), seed=3)
    for i in range(9): x, y = (-.15+(i % 3)*.15), (-.055+(i//3 % 3)*.055); o = pouch(KIND[i % 3], (x,y+.02,.115+r.uniform(0,.015)+(i//3)*.004), r.normal(0,.15), None, .98); o.rotation_euler = (r.normal(0,.08),r.normal(0,.10),r.normal(0,.2)); drop(o, a+.22+i*.125, .55, .19)
    camera([(F(a), (.42,-.98,.60), (0,.0,.20)), (F(b), (.06,-.88,.62), (0,.02,.22))], 35, 5, fo(0,-.05,.3))
def s17(a, b):
    market(1); sky(**DAY); e, arm, v = walk(HERO, (-2.45,-1.75,0), 1.32, a, pre=6); carry(arm, 'R', 1.32); P(SHOP, 'm_idle_neutral_03', (-.35,.55,0), 0, F(a), 10); P('cust2', 'm_gestic_talk_relaxed_01', (-3.2,-1.0,0), 2.9, F(a), 10); P('w02', 'f_gestic_listen_relaxed_01', (2.9,-.95,0), 2.8, F(a), 20)
    x0 = -2.45; w = v.x; key_((-3.2,-5.6,3), 110, tgt=(-.5,-1.5,1.2)); camera([(F(t), (x0+w*(t-a)+1.25-.5*(t-a)/(b-a),-1.75+v.y*(t-a)-3.55,1.42), (x0+w*(t-a)+.18,-1.75+v.y*(t-a),1.20)) for t in np.linspace(a, b, 5)], 31)
def counter(ours=None, sign='किराणा स्टोअर्स', lit=1.15, **k): kirana(0, 3.7, sign, '#a3190f', '#d9c7a2', '#fff3cf', ours, 1, lit, **k); plane('pv', -40, 40, -14, 3, 0, textured('paving-color.jpg', 'paving-normal.jpg', .42, .75, '#b9a990', .8, 'FLAT', 1.0)); [box('nb', (7,3,6.6), (s*5.5,1.4,3.3), PLAS('#bfae96'), None, .02) for s in (-1, 1)]
def s18(a, b):
    counter(sacks=False); sky(**DAY); P(SHOP, 'm_gestic_shrug_01', (-.18,.50,0), .10, F(a), 0); P(HERO, 'm_gestic_listen_sad_01', (.50,-.86,0), 2.55, F(a), 20); o = pouch('red', (-.10,-.17,.98), .05, None, 1.15); f = F(40.30)
    for q in range(8): u = q/7; e = 1-(1-u)**2; o.location = (-.10+.17*e,-.17-.10*e,.98); o.rotation_euler = (0,0,.05+.30*e); o.keyframe_insert('location', frame=f+q*1.6); o.keyframe_insert('rotation_euler', frame=f+q*1.6)
    linear(o); key_((-1.8,-3.0,2.6), 85, tgt=(0,.2,1.2)); camera([(F(a), (-1.15,-3.05,1.62), (.14,0,1.32)), (F(b), (-1.0,-2.45,1.60), (.15,0,1.28))], 32, 4, fo(-.1,.1,1.3))
def s19(a, b):
    desk('shop', warm=24); ledger((0,0,0), .05); p = pen((.10,-.10,.030), .9); r = np.random.default_rng(1)
    for q in range(14): t = a+.25+q*.09; p.location = (.02+.012*q,-.075+.012*math.sin(q*2.6),.032); p.keyframe_insert('location', frame=F(t))
    pouch('yel', (-.42,.20,0), .3, None, 1.05); m = label('उधारी', .078, (.02,-.02,.060), (0,0,.16), '#c0251b', None, border='#c0251b', bg='#f7f1df', rough=.8, pad=(.4,.12)); J.popin(m, F(41.72), 4)
    camera([(F(a), (-.28,-.78,.66), (-.05,.02,.0)), (F(b), (.02,-.66,.66), (.0,.0,.0))], 35, 5.6, fo(0,-.03,.02))
def s20(a, b):
    counter((1,2)); sky(**DAY)
    for i, (w, c, x, y, r, o, t, tx) in enumerate((('w01','f_gestic_talk_neutral_01',-.92,-1.35,.30,10,42.80,'छोटा पॅक'),('cust1','m_gestic_listen_relaxed_01',.0,-1.15,0,16,43.26,'कमी तिखट'),('w02','f_gestic_listen_accept_01',.92,-1.35,-.30,20,43.62,'ताजा माल'))): P(w, c, (x,y,0), r, F(a), o); bu = bubble(tx); bu.location = (x*.88,y-.10,2.10+(.46 if i == 1 else 0)); pop(bu, t, .2, 1.85)
    key_((-2.4,-4.6,2.8), 120, tgt=(0,-1.2,1.3)); camera([(F(a), (.35,-6.0,1.60), (0,-1.2,1.55)), (F(b), (.0,-5.35,1.62), (0,-1.2,1.58))], 32, 5, fo(0,-1.3,1.5))
def s21(a, b):
    market(1, (1,)); sky(**DAY); e, arm, _ = P(HERO, 'm_gestic_listen_accept_01', (.0,-2.6,0), .12, F(a), 12); tote((.42,-2.52,0), .3); P(SHOP, 'm_idle_neutral_03', (-.35,.55,0), 0, F(a), 40); P('w01', 'f_gestic_listen_relaxed_01', (1.15,-1.0,0), 2.9, F(a), 30); P('cust2', 'm_gestic_talk_relaxed_01', (-2.6,-1.1,0), 2.7, F(a), 30)
    key_((-2.2,-5.4,2.8), 100, tgt=(0,-2.6,1.4)); camera([(F(a), (-.55,-6.0,1.50), (.0,-2.6,1.32)), (F(b), (-.10,-4.75,1.56), (.0,-2.6,1.46))], 33, 3.6, fo(0,-2.6,1.5))
# ------------------------------------------------------------------ six months, orders, own unit
def s22(a, b):
    desk('shop', warm=26); e = empty('cal', (-.02,.16,.0)); W = WOOD('#8f6238', 3); box('bd', (.40,.02,.50), (0,.012,.26), W, e, .006, rot=(-.10,0,0)); [box('ft', (.03,.20,.02), (q,.06,.01), W, e, .003) for q in (-.15,.15)]; T = [46.52,47.02,47.42,47.96,48.46,48.92]
    for i in range(6):   # sheets hang from the top edge and flip up and over
        pv = empty('pv', (0,-.012-.0012*(5-i),.505), e, (-.10,0,0)); card(sets.cal_page(i+1, 6), .36, .44, (0,0,-.225), (PI/2,0,0), pv, rough=.8); box('pb', (.358,.0006,.438), (0,.0007,-.225), simple('#e9e3d2', .85, name='pbk'), pv, 0)
        if i < 5:
            f = F(T[i+1])-3
            for q in range(7): u = q/6; pv.rotation_euler = (-.10-2.75*(u*u*(3-2*u)),0,0); pv.keyframe_insert('rotation_euler', frame=f+q*1.4)
            linear(pv); vis(pv, None, T[i+1]+.32)
    for i in range(3): tube('rg', [(x_,y_,z_) for x_, y_, z_ in [(-.12+i*.12,.02+.022*math.cos(q),.507+.022*math.sin(q)) for q in np.linspace(0, 2*PI, 14)]], .003, STEEL(), e, 1)
    r = np.random.default_rng(4); Q = [(-.34,.10),(.32,.10),(-.40,.02),(.40,.03),(-.31,-.06),(.30,-.05),(-.44,-.10),(.45,-.09),(-.36,-.17),(.35,-.16),(-.50,.12),(.52,.12)]
    for i, (x, y) in enumerate(Q): drop(pouch(KIND[i % 3], (x,y,0), r.normal(0,.12), None, 1.0), T[min(5, i//2)]+.12+.12*(i % 2), .35, .16)
    camera([(F(a), (-.30,-1.08,.40), (-.02,.08,.25)), (F(48.4), (.10,-1.12,.40), (0,.06,.24)), (F(b), (.0,-1.22,.42), (0,.06,.235))], 35, 5, fo(0,.05,.25))
def s23(a, b):
    desk('shop', warm=24); r = np.random.default_rng(5); T = [50.30,50.66,51.02,51.36,51.70,52.06]
    for i, t in enumerate(T):
        s = card(UI+'/order.png', .40, .40, (-.10+r.normal(0,.012),.02+r.normal(0,.010),.003+i*.0014), (0,0,.05+r.normal(0,.05)), rough=.8); L = tuple(s.location); f = F(t)
        for q in range(6): u = q/5; s.location = (L[0]-.66*(1-u)**2, L[1]+.05*(1-u)**2, L[2]+.05*(1-u)**2); s.keyframe_insert('location', frame=f-7*(1-u))
        linear(s)
        for ff, v in ((f-8,.0001),(f-7,1)): s.scale = (v,)*3; s.keyframe_insert('scale', frame=ff)
        m = label('पक्की', .058, (.03,-.115,.0010), (0,0,.18), '#1d7a3c', s, border='#1d7a3c', bg='#f6f2e6', rough=.85, pad=(.4,.10)); J.popin(m, f+3, 2)
    st = stamper(); K = []
    for i, t in enumerate(T): K += [(F(t)-1, (-.06,-.095,.17)), (F(t)+3, (-.06,-.095,.010+i*.0014)), (F(t)+5, (-.06,-.095,.12))]
    key(st, 'location', [(F(a), (.12,-.32,.30))]+K+[(F(b), (.20,-.42,.30))]); [pouch(k, (.36+i*.03,.22-i*.10,0), -.3, None, 1.1) for i, k in enumerate(('red','yel'))]
    camera([(F(a), (-.28,-.90,.72), (-.06,.0,.0)), (F(b), (.06,-.82,.74), (-.04,.0,.02))], 35, 5.6, fo(-.05,-.02,.02))
def s24(a, b):
    shed(9, 7, 4.4, 'माझा मसाला', '#d8cfae', '#a65f3f', e_=75); sky(**IN); M = [grinder((-1.25,1.0,0), .22), mixer_((.05,2.45,0), 0), packer((1.25,1.2,0), -.22)]
    for i, m in enumerate(M): drop(m, 53.18+i*.28, 1.7, .26)
    P(HERO, 'm_cheer_01', (0,-.75,0), .0, F(a), 6); key_((-2.4,-4.0,2.9), 140); key_((2.6,-3.2,2.7), 70, '#fff0dc'); camera([(F(a), (.6,-5.5,1.45), (0,.6,1.55)), (F(b), (.1,-4.75,1.55), (0,.6,1.62))], 30, 5.6, fo(0,-.2,1.4))
# ------------------------------------------------------------------ what would have happened
def s25(a, b):
    shed(9, 7, 4.4, None, '#8f979b', '#5f6f78', e_=30); sky(**{**IN, 'strength': .08, 'sat': .6}); g = grinder((.12,.9,0), .0, '#4a5a66'); r = np.random.default_rng(3); T = [55.62+i*.058 for i in range(30)]
    for i, t in enumerate(T): o = env.bundle((0,0,0), 0, None, 1.7); x, y = r.uniform(-.16,.16), .9+r.uniform(-.14,.14); J.fly(o, [(x*1.6-.2,y-.35,3.5),(x,y-.05,2.9),(x*.35,y,1.42)], F(t)-9, F(t)+3, (r.uniform(-1.2,1.2),r.uniform(-1.2,1.2),r.uniform(-1,1)), True)
    for q in range(int((b-55.6)*15)): g.location = (.12+.006*r.normal(),.9,.004*abs(r.normal())); g.keyframe_insert('location', frame=F(55.6)+q*2)
    linear(g); P(HERO, 'm_gestic_listen_sad_01', (-1.02,.35,0), .75, F(a), 26); key_((-1.6,-3.0,3.0), 105, '#e8ecf0', tgt=(0,.8,1.4)); key_((2.4,-2.0,2.8), 40, '#cfe0ff'); camera([(F(a), (.55,-3.7,1.95), (-.22,.7,1.50)), (F(b), (.15,-3.0,2.25), (-.18,.8,1.55))], 32, 5, fo(-.2,.7,1.7))
def s26(a, b):
    lane('#a39a8f'); sky(**DULL); sh = unit('माझा मसाला', 0, .55, '#7a2a22', '#e8dcc0'); behindp = [pouch_row(-1.2, 1.2, 3.2, .10+.0, .19, 3, seed=2)]; box('sh_', (2.8,.5,.02), (0,3.3,.09), WOOD('#8f6238'), None, 0); f0 = F(59.95)
    for q in range(9): u = q/8; sh.location = (0,.12,3.0*(1-u**1.5)); sh.keyframe_insert('location', frame=f0+q*2.4)
    linear(sh); g = light('SPOT', (0,-1,4.2), 0, '#ffffff')
    for i, (x, z, t) in enumerate(((-1.18,2.45,58.36),(1.18,2.45,58.84),(-1.18,1.80,59.32),(1.18,1.80,59.62))): pop(tag('हप्ता', (x,-.12,z), .24, '#ffffff', '#c0261b'), t, .18)
    m = label('बंद', .46, (0,.02,2.32), (PI/2,0,-.0), '#c0261b', None, border='#c0261b', bg='#d9d6cc', rough=.8, pad=(.4,.12)); m.rotation_euler = (PI/2,-.12,0); J.popin(m, F(60.66), 4)
    P(HERO, 'm_gestic_listen_sad_01', (-.05,-1.75,0), .25, F(a), 10); key_((-2.6,-5.0,3.0), 130, '#e6eaee', tgt=(0,-1.5,1.3)); camera([(F(a), (.75,-5.3,1.52), (0,-.9,1.62)), (F(b), (.15,-6.9,1.62), (0,-.6,1.98))], 31, 5.6, fo(0,-1.6,1.5))
def s27(a, b):
    shed(9, 7, 4.4, None, e_=55); sky(**IN); grinder((.12,.60,0), 0); box('stl', (.62,.50,.04), (0,.10,.24), WOOD('#8f6238', 3), None, .006); [box('sl', (.05,.05,.22), (x,y+.10,.11), WOOD('#8f6238', 3), None, .004) for x in (-.25,.25) for y in (-.18,.18)]; bowl((0,.20,.26), .19, BRASS()); h = heap((0,.20,.30), .175, .17, RED, None, 2)
    for t, s in ((a,.45),(b,1.12)): h.scale = (min(1.0, .62+.38*s),min(1.0, .62+.38*s),s); h.keyframe_insert('scale', frame=F(t))
    linear(h); n = N('fall'); v = n.coord('Object'); n.p(Base_Color=srgb('#b01c0c'), Roughness=.95); st = revolve('st', [(.001,.36),(.020,.36),(.017,.42),(.021,.48),(.022,.54),(.034,.605),(.001,.605)], powder(RED), None, 28, (0,.18,0), axis='Z'); r = np.random.default_rng(3)
    for q in range(int((b-a)*30)+2): st.scale = (1+.06*r.normal(),1+.06*r.normal(),1); st.rotation_euler = (0,0,q*1.7); st.keyframe_insert('scale', frame=1+q); st.keyframe_insert('rotation_euler', frame=1+q)
    seeds((0,.2,.42), 1, .01, '#b01c0c'); g = [link(D().objects.new('gr', MESHC[('seed','#b01c0c',1.0)])) for i in range(170)]
    for i, o in enumerate(g):
        ph = r.uniform(0, 1); an = r.uniform(0, 6.28); w = abs(r.normal(0,.030)); o.scale = (r.uniform(.0014,.0032),)*3
        for q in range(int((b-a)*30)+2): u = (q/11+ph) % 1; o.location = (w*u*math.cos(an)*1.4+.03*math.cos(an),.18+w*u*math.sin(an)*1.4+.03*math.sin(an),.60-.20*u*u-.02*u); o.keyframe_insert('location', frame=1+q)
        linear(o)
    key_((-1.1,-1.6,1.7), 45, tgt=(0,.2,.5), s=1.0); key_((1.4,-1.2,1.3), 22, '#dfe8ff', 1.0, (0,.2,.5)); camera([(F(a), (-.42,-1.28,.92), (0,.2,.50)), (F(b), (.18,-1.12,.86), (0,.2,.47))], 33, 4, fo(0,.12,.42))
def s28(a, b):
    counter((1,2,3), sacks=False); sky(**DAY); P(SHOP, 'm_gestic_listen_accept_01', (-.22,.50,0), .15, F(a), 8); P(HERO, 'm_gestic_talk_excited_01', (.50,-.90,0), 2.35, F(a), 20)
    for i, k in enumerate(('red','yel','brn')): o = pouch(k, (-.42+i*.19,-.16,.98), .05, None, 1.1); drop(o, 63.30+i*.22, .30, .16)
    key_((-1.8,-3.0,2.6), 90, tgt=(0,.2,1.2)); camera([(F(a), (-.90,-2.6,1.55), (.12,.0,1.28)), (F(b), (-1.25,-3.35,1.62), (.14,0,1.32))], 32, 4, fo(-.1,0,1.3))
def s29(a, b):
    desk('shop', warm=26); m = mini_factory((0,.05,0)); m.scale = (1.25,)*3; slide(m, a+.02, (0,0,0), .01); L = Vector((0,.05,0)); f = F(66.80)
    for q in range(8): u = q/7; m.location = L+Vector((1.15*u*u,.02*u,0)); m.keyframe_insert('location', frame=f+q*1.7)
    linear(m); x = label('✕', .20, (0,-.18,.20), (PI/2-.2,0,0), '#d0261b', None) if False else None; cs = ('#c98a4a','#c0392b','#2f6f9f','#d8a020','#3a8a5a')
    for i, c in enumerate(cs): drop(pawn((-.30+i*.15,-.02+.05*(i % 2),0), c, 1.55), 66.98+i*.06, .30, .14)
    camera([(F(a), (-.26,-1.10,.42), (0,.04,.17)), (F(66.8), (.0,-.90,.36), (.02,.03,.16)), (F(b), (.05,-.92,.34), (0,.0,.13))], 35, 5, fo(0,-.02,.14))
def s30(a, b):
    market(1.5, (1,2,3), strings=True); sky(**EVE); P(HERO, 'm_gestic_presentation_right_01', (0,-1.75,0), .0, F(a), 6); P(SHOP, 'm_claphands_01', (-.35,.55,0), 0, F(a), 10); tote((.44,-1.72,0), .2)
    for w, c, x, y, r, o in (('w01','f_gestic_listen_accept_01',-1.05,-1.35,.65,10),('cust1','m_claphands_01',1.05,-1.25,-.60,24),('w02','f_gestic_listen_relaxed_01',1.75,-.85,-.75,20),('cust2','m_gestic_listen_accept_01',-1.75,-.80,.70,14)): P(w, c, (x,y,0), r, F(a), o)
    key_((-2.8,-5.6,3), 230, '#ffd9b0', 2.4, (0,-1.6,1.3)); camera([(F(a), (-.5,-5.6,1.46), (0,-1.4,1.62)), (F(b), (.1,-7.3,1.75), (0,-1.0,2.10))], 31, 5.6, fo(0,-1.6,1.5))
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

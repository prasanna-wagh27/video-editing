"""23 shots of the bhau-kamavar reel. usage: python3 scenes.py <shot> still <out.png> <sec,sec..> [w h spp] | python3 scenes.py <shot> render <outdir> [w h spp] [f0 f1 [step]]
Times are absolute voiceover seconds. Shots in FAST are rendered at every frame, the rest at every 2nd (grade.py rebuilds the in-betweens)."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
CUTS = {k: tuple(v) for k, v in json.load(open(HERE+'/shots.json'))['cuts'].items()}; CUTS['photo'] = (0, 1); FAST = {'s07', 's13', 's14'}
PH = ((.015,-.085,.045), (.60,0,0)); T0 = 0; OWN, BRO, W1, W2, ELD = 'sachin', 'v17', 'w02', 'f09', 'kaka2'
def F(t): return (t-T0)*30+1
def pop(o, t, d=.2, s=1.0): J.popin(o, F(t), d*30, s)
def drop(o, t, h=.5, d=.20):
    """fall from h above the current place, landing at time t"""
    x, y, z = o.location; f = F(t); s0 = tuple(o.scale)
    for q in range(6): u = q/5; o.location = (x, y, z+h*(1-u*u)); o.keyframe_insert('location', frame=f-d*30*(1-u))
    J.linear(o)
    for ff, v in ((f-d*30-1, 0), (f-d*30, 1)): o.scale = tuple(a*v for a in s0); o.keyframe_insert('scale', frame=ff)
def carry(who, clip, loc, rot, start, off, k=0, n=1, z=.98, y=-.31, nf=None, phase=0, speed=1.0):
    """avatar with a carton in front of the belly; walks when nf is given"""
    e, a, o = walk(who, clip, loc, rot, start, nf, phase, speed) if nf else P(who, clip, loc, rot, start, off); X, Y, Z = SZ[k]; cr, B = grip(e, a, rot, start, (0, -.13-Y/2, z), (X, Y, Z))
    for i in range(n): carton((B[0]+.01*i, B[1], B[2]+i*(Z+.001)), .05*i, k, cr)
    return e, a, o
def sitter(loc, rot, start, seat=None, pitch=1.0, phone=True, yaw=-.30):
    """the cousin sitting, busy with the phone"""
    e, a, o = P(BRO, 'm_sit_chair_idle_relaxed_01', loc, rot, start, 30)
    if phone:
        texting(e, a, start); h = in_hand(a, 'R'); p = empty('ph', PH[0], h, (0,0,rot)); q = empty('ph2', (0,0,0), p, PH[1]); box('b', (.078,.011,.160), (0,0,0), simple('#1b1d21', .25, .8, name='phb'), q, .006); box('s', (.070,.002,.148), (0,.0062,0), emis('#bcd6ff', 2.4), q, .001); light('POINT', (0,.05,.02), .55, '#bcd6ff', .03, None, q)
    look(a, rot, pitch, yaw); return e, a, o
DAY = dict(elev=32, az=215, strength=.10, dust=2, clouds=.5)
def homelight(k=1.0, warm='#ffeedd'):
    light('AREA', (0,-1.2,3.1), 210*k, warm, 2.6, (0,.8,.8)); light('AREA', (-1.9,-4.4,2.4), 170*k, warm, 2.0, (0,.6,1.1)); light('AREA', (1.95,2.2,1.7), 40*k, '#cfe4ff', 1.0, (.4,-1,.6))
def photo(a, b):
    home(pics=False); sky(sun=False, **DAY); homelight(1.15); P(ELD, 'm_idle_neutral_01', (0,-.2,0), 0, 1, 10); P(OWN, 'm_idle_neutral_01', (-.62,-.05,0), .15, 1, 30); P(BRO, 'm_idle_neutral_03', (.62,-.05,0), -.15, 1, 20); P('v07', 'm_idle_neutral_01', (-1.18,.12,0), .22, 1, 60); P('v20', 'm_idle_neutral_03', (1.18,.12,0), -.22, 1, 40)
    camera([(1, (0,-4.6,1.35), (0,0,1.18)), (30, (0,-4.6,1.35), (0,0,1.18))], 52, 8, 4.5)
def s01(a, b):
    home(); sky(sun=False, **DAY); homelight(); e, k, _ = P(ELD, 'm_gestic_presentation_left_01', (.12,-.55,0), -.55, F(a), 8); look(k, -.55, .02, -1.15); e, k, _ = P(BRO, 'm_idle_neutral_03', (.82,-.35,0), -.45, F(a), 20); look(k, -.45, .12, -.1); e, k, _ = P(OWN, 'm_gestic_listen_nervous_01', (-.70,-.85,0), .95, F(a), 10); look(k, .95, -.05, .1)
    camera([(F(a), (.55,-5.1,1.42), (.04,-.4,1.30)), (F(b), (.08,-4.35,1.45), (.03,-.45,1.32))], 32, 4.5, 4.1)
def s02(a, b):
    dukan_front(); sky(24, 222, .10, dust=2, clouds=.6, sun_strength=4.5); e, k, _ = P(OWN, 'm_gestic_talk_neutral_02', (0,-1.45,0), 0, F(a), 10); P(W1, 'm_idle_neutral_01', (-.82,-1.05,0), .16, F(a), 20); P(W2, 'f_idle_neutral_01', (.80,-1.05,0), -.16, F(a), 10)
    light('AREA', (-2.4,-5.6,3), 120, '#ffe9cf', 2.4, (0,-1.2,1.2)); env.tree('neem1', (-8.2,1.2,0), 6.5); env.tree('mango1', (8.8,1.6,0), 7); camera([(F(a), (1.0,-8.2,1.35), (.05,-.3,1.85)), (F(b), (.1,-6.6,1.42), (0,-.4,1.68))], 31, 5.6, 5.6)
def s03(a, b):   # from inside: both walk out into the light
    dukan_front(1.0, .55); sky(44, 38, .20, dust=2.5, clouds=.5, sun_strength=6, ccol='#ffe0c0'); n = int((b-a)*30)+4
    e, k, _ = walk(W1, 'm_walk_neutral_01', (-.42,.75,.10), .05, F(a), n, 4); bag(k, 'R', '#8a4b2a'); e, k, _ = walk(W2, 'f_walk_neutral_01', (.45,.40,.10), -.04, F(a), n, 12); bag(k, 'L', '#a8652c')
    for x, h, w, c in ((-7,6.5,5,'#c9a98a'),(-1.2,7.5,6,'#b9b09a'),(5.6,6,6.2,'#c78f6a'),(12,7,5,'#a9b0a4')): box('nb', (w,4,h), (x,-17,h/2-.1), PLAS(c), None, .02); [box('nw', (1.0,.06,1.2), (x-w/4+i*w/2,-14.97,1.7+f*2.5), simple('#22303f', .12, coat=1), None, 0) for i in range(2) for f in range(2)]
    env.tree('neem1', (-4.4,-12.6,-.1), 5.5); env.tree('mango1', (3.6,-12.8,-.1), 5); light('AREA', (0,3.2,3.2), 45, '#ffe6c8', 2.0, (0,0,1)); camera([(F(a), (.35,4.9,1.45), (0,0,1.35)), (F(b), (.05,4.0,1.45), (0,-1.0,1.28))], 30, 5.6, 5.0)
def s04(a, b):
    home(); sky(sun=False, **DAY); homelight(.9); sitter((-.45,1.62,-.02), 0, F(a)); light('AREA', (.4,-.6,1.6), 16, '#ffe4c2', .8, (-.45,1.6,1.0)); camera([(F(a), (.75,-2.9,1.35), (-.25,1.5,1.05)), (F(b), (.15,-1.75,1.28), (-.42,1.6,1.02))], 32, 3.5, 3.4)
def s05(a, b):
    home(); sky(sun=False, **DAY); homelight(); e, k, _ = P(ELD, 'm_gestic_talk_right_01', (.52,-.72,0), -.72, F(a), 24); look(k, -.72, .03, -.25); e, k, _ = P(OWN, 'm_gestic_listen_sad_01', (-.44,-.95,0), .58, F(a), 40); look(k, .58, .14, .1); sitter((.05,1.62,-.02), 0, F(a))
    camera([(F(a), (-.75,-3.6,1.52), (.06,-.7,1.38)), (F(b), (-.35,-2.95,1.52), (.02,-.75,1.40))], 34, 4, 2.6)
def desk_items():
    cup((-.36,.30,0), None, 1.4); cyl('pen', (.19,-.02,.008), (.25,.12,.008), .0055, simple('#143f9c', .25, coat=1, name='penb'), None, 14, .002)
def s06(a, b):
    bokeh_room(); sky(22, 214, .10, dust=2, clouds=.5, sun_strength=3.6); bigtable(); desk_items(); s = card(J.paper('कामावर रुजू', [('नाव','चुलत भाऊ'),('काम','दुकानात मदत'),('पगार','फिक्स'),('शिफारस','घरचे')]), .39, .52, (-.10,.02,.004), (0,0,.07), rough=.8); L = tuple(s.location); f = F(a)+4
    for q in range(6): u = q/5; s.location = (L[0]-.7*(1-u)**2, L[1]-.1*(1-u)**2, L[2]+.05*(1-u)**2); s.keyframe_insert('location', frame=f+9*u)
    J.linear(s); m = label('मंजूर', .070, (.05,-.150,.0012), (0,0,.20), '#1d7a3c', s, border='#1d7a3c', bg='#f6f2e6', rough=.85, pad=(.4,.10)); J.popin(m, F(13.92)+1, 2)
    st = empty('st', (0,0,.4)); revolve('sb', [(.001,0),(.056,0),(.056,.018),(.020,.030),(.013,.07),(.027,.098),(.023,.12),(.001,.125)], WOOD('#b5702f', 6, .35), st, 36, axis='Z'); key(st, 'location', [(F(a), (.42,-.45,.30)), (F(13.62), (.20,-.30,.26)), (F(13.90), (-.04,-.125,.010)), (F(13.99), (-.04,-.125,.010)), (F(14.25), (.18,-.30,.24)), (F(b), (.40,-.42,.28))])
    en = empty('en', (.215,.235,.008), None, (0,0,-.16)); box('e', (.26,.14,.012), (0,0,.006), simple('#e8d9b0', .85, name='envp'), en, .003); label('पगार', .055, (0,-.01,.0128), (0,0,0), '#7a2a12', en); drop(en, 12.95, .30, .18)
    light('AREA', (-1.2,-1.4,1.5), 24, '#ffe6c4', 1.0, (0,0,.1)); camera([(F(a), (-.16,-.78,1.06), (.03,.01,.0)), (F(b), (.10,-.70,.94), (.05,.0,.0))], 34, 5.6, 1.2)
def s07(a, b):
    box('wl', (6,.1,5), (0,.06,0), PLAS('#8fb3a8'), None, 0); sky(26, 205, .12, dust=2, clouds=.4, sun_strength=3.0); e, st, H_ = clock((0,-.02,.10), (0,0,0), .42); K = 40
    for i in range(K+1):
        u = i/K; t = 14.95+1.75*u; h = 9+2.75*(u*u*(3-2*u)); st(F(t), h)
    [J.linear(h) for h in H_]; st_ = label('कामाची वेळ ९:००', .085, (0,-.02,-.51), (PI/2,0,0), '#ffffff', None, bg='#1f4d8c', pad=(.45,.16)); shelf_ = box('sh', (3.2,.42,.04), (0,-.20,-1.02), WOOD('#8a5733', 1.4, .4), None, .005)
    for i in range(9): kd = ('tin','jar','jar','box','tin','jar','pack','box','tin')[i]; o = link(D().objects.new('gd', good_mesh(kd, GOODS[(i*3) % 8]))); o.location = (-1.0+i*.25, -.20, -1.0); o.rotation_euler = (0,0,.1*math.sin(i*3))
    light('AREA', (-1.4,-2.0,1.4), 34, '#ffe6c4', 1.0, (0,0,0)); camera([(F(a), (.50,-2.45,.05), (0,0,-.10)), (F(b), (-.08,-2.05,.02), (0,0,-.10))], 34, 5.6, 2.1)
def s08(a, b):
    box('wl', (6,.1,5), (0,.06,0), PLAS('#8fb3a8'), None, 0); sky(26, 205, .12, dust=2, clouds=.4, sun_strength=2.6); e, cell = hajeri((0,-.01,.08))
    for i in range(2): [tick(cell(i, j), e, 1.05, rot=(0,0,0)) for j in range(5)]
    for j in (0,2): tick(cell(2, j), e, 1.05, '#c98a1f')
    for n, j in enumerate((1,3,4)): m = label('सुट्टी', .052, cell(2, j)[:2]+(.020,), (0,0,.16), '#ffffff', e, bg='#d3322a', pad=(.28,.10), rough=.6); J.popin(m, F(17.50+n*.32), 4)
    light('AREA', (-1.4,-2.0,1.4), 26, '#ffe6c4', 1.0, (0,0,0)); camera([(F(a), (-.35,-2.40,.12), (0,0,.02)), (F(b), (.10,-2.05,-.02), (.01,0,-.02))], 34, 5.6, 2.2)
def s09(a, b):
    dukan((11,45)); sky(sun=False, **DAY); chair((.02,-.62,0), 0, None, '#b8322a', plastic=True); sitter((.02,-.72,-.02), 0, F(a)); n = int((b-a)*30)+4
    carry(W1, 'm_walk_neutral_01', (1.15,.85,0), -PI/2-.02, F(a), 0, 0, 1, .98, nf=n, phase=5, speed=.95); carry(W2, 'f_walk_neutral_01', (2.45,.70,0), -PI/2, F(a), 0, 1, 1, 1.0, nf=n, phase=9, speed=.9)
    light('AREA', (-1.9,-3.9,2.8), 150, '#fff0dc', 2.2, (0,-.4,1.1)); camera([(F(a), (.75,-4.9,1.35), (.02,0,1.30)), (F(b), (.15,-3.75,1.30), (.02,-.3,1.16))], 31, 4, 3.6)
def s10(a, b):
    dukan((11,50)); sky(sun=False, **DAY); chair((.52,1.25,0), .1, None, '#b8322a', plastic=True); sitter((.52,1.15,-.02), .1, F(a)); e, k, _ = P(OWN, 'm_gestic_thoughtful_01', (-.42,-1.25,0), 2.45, F(a), 30); look(k, 2.45, .02, .15)
    fo = empty('fo', (-.42,-1.25,1.5)); key(fo, 'location', [(F(a), (-.42,-1.25,1.5)), (F(21.75), (-.42,-1.25,1.5)), (F(22.35), (.52,1.0,1.0)), (F(b), (.52,1.0,1.0))]); light('AREA', (1.6,-3.6,2.6), 130, '#fff0dc', 2.0, (-.3,-.8,1.3)); camera([(F(a), (.05,-3.55,1.55), (.06,0,1.36)), (F(b), (.22,-3.15,1.52), (.10,0,1.30))], 34, 2.2, fo)
def s11(a, b):
    dukan((11,55)); sky(sun=False, **DAY); chair((1.02,2.0,0), -.1, None, '#b8322a', plastic=True); sitter((1.02,1.9,-.02), -.1, F(a)); e, k, _ = P(OWN, 'm_gestic_listen_sad_01', (-.24,-1.2,0), .06, F(a), 30); look(k, .06, .10, 0)
    B = bubble((.21,-1.32,1.97), .50, .30); J.popin(B, F(23.30), 6); D3 = [revolve('dt', [(max(.001, .030*math.cos(t)), .030*math.sin(t)) for t in np.linspace(-PI/2, PI/2, 9)], simple('#5b6670', .4, name='dot'), B, 20, ((i-1)*.105,-.030,0), axis='Z') for i in range(3)]
    for i, o in enumerate(D3): J.popin(o, F(23.52+i*.12), 4)
    lk = padlock(B, (0,-.055,-.02), 3.4); J.popin(lk, F(24.06), 5, 3.4); light('AREA', (-1.6,-3.6,2.5), 115, '#fff0dc', 1.8, (0,-1.1,1.4)); camera([(F(a), (-.25,-3.25,1.55), (.08,-1.1,1.58)), (F(b), (.05,-2.85,1.58), (.10,-1.1,1.62))], 34, 2.8, 1.9)
def s12(a, b):
    home(night=True); sky(6, 240, .03, sun=False); light('AREA', (0,-1.2,3.1), 120, '#ffd9ba', 2.4, (0,.6,.9)); light('AREA', (2.4,-3.4,2.0), 70, '#ff8a68', 1.4, (0,-.4,1.2)); light('AREA', (-2.2,-4.2,2.4), 85, '#ffe2c8', 2.0, (0,-.4,1.1))
    e, k, _ = P(ELD, 'm_gestic_talk_excited_01', (.52,-.72,0), -1.15, F(a), 30); look(k, -1.15, .0, 0); e, k, _ = P(BRO, 'm_gestic_talk_nervous_01', (1.16,.02,0), -.90, F(a), 30); look(k, -.9, 0, 0); e, k, _ = P(OWN, 'm_gestic_shrug_01', (-.78,-.72,0), 1.05, F(a), 6); look(k, 1.05, .06, 0); e, k, _ = P('v20', 'm_gestic_talk_right_01', (-.24,.02,0), .55, F(a), 30); look(k, .55, 0, 0)
    camera([(F(a), (.4,-4.35,1.42), (.02,-.3,1.30)), (F(b), (-.25,-3.75,1.48), (.04,-.4,1.32))], 32, 4, 3.6)
def s13(a, b):
    bokeh_room('#7d7484', seed=7); sky(20, 212, .10, dust=2, clouds=.5, sun_strength=3.0); table(1.9, 1.0); fr = empty('pf', (0,.0,.255), None, (PI/2-.17,0,0)); W_, H_ = .62, .44; F_ = WOOD('#5b3520', 3, .35)
    L, R = torn_photo(UI+'/family.jpg', W_, H_, fr); box('bk', (W_+.02,H_+.02,.01), (0,0,-.012), simple('#cfc4ae', .9, name='mount'), fr, .001)
    for s, half in ((-1, L), (1, R)):   # frame splits with the photo
        for y in (-1, 1): box('fr', (W_/2+.03,.036,.034), (s*(W_/4+.015),y*(H_/2+.012),.002), F_, half, .006)
        box('fr', (.036,H_+.06,.034), (s*(W_/2+.012),0,.002), F_, half, .006); t = F(28.06)
        for f, r, x, z in ((t-1,0,0,0), (t+3,.030,.012,.002), (t+7,.026,.010,.002), (F(28.70),.034,.014,.002), (F(28.70)+8,.115,.052,.006), (F(28.70)+14,.100,.046,.006), (F(b),.125,.058,.008)): half.rotation_euler = (0,0,-s*r); half.location = (s*x,-r*.05,z); half.keyframe_insert('rotation_euler', frame=f); half.keyframe_insert('location', frame=f)
    whole = [card(UI+'/family.jpg', W_-.001, H_-.001, (0,0,.0045), (0,0,0), fr, rough=.35)]+[box('sm', (.05,.0365,.0345), (0,y*(H_/2+.012),.002), F_, fr, .002) for y in (-1, 1)]   # intact until the first crack
    for o in whole:
        for ff, v in ((1, False), (round(F(28.06)), True)): o.hide_render = v; o.keyframe_insert('hide_render', frame=ff)
        J.linear(o)
    bd = R_ = None; r = np.random.default_rng(6); G = glass('#e8f2f4', .35)
    for i in range(46):   # bits of glass fall from the crack
        x, y = r.normal(0,.016), r.uniform(-.2,.2); q = r.uniform(.006,.017); o = prism('sh', [(-q,-q*.6),(q*.8,-q*.5),(q*.1,q)], -.0008, .0008, G, None, 0); T = F(28.06 if i < 16 else 28.70)+r.uniform(0,2); z0 = .26+y; vx, vy, vz = r.normal(0,.22), r.uniform(-.55,-.12), r.uniform(-.1,.5); w = r.uniform(-9,9,3); tl = (vz+math.sqrt(vz*vz+2*9.8*(z0-.004)))/9.8
        for k in range(9): t = tl*k/8; o.location = (x+vx*t, -.03+y*-.17+vy*t, z0+vz*t-4.9*t*t); o.rotation_euler = [c*t for c in w[:2]]+[w[2]*t] if k < 8 else (PI/2,0,w[2]); o.keyframe_insert('location', frame=T+t*30); o.keyframe_insert('rotation_euler', frame=T+t*30)
        J.linear(o)
        for ff, v in ((T-1, 0), (T, 1)): o.scale = (v,)*3; o.keyframe_insert('scale', frame=ff)
    box('fst', (.30,.10,.02), (0,.05,.010), F_, None, .005); cup((-.52,.12,0), None, 1.4); light('AREA', (-1.2,-1.6,1.4), 24, '#ffe6c4', 1.0, (0,0,.25)); camera([(F(a), (-.28,-1.66,.47), (0,0,.245)), (F(b), (.08,-1.42,.44), (0,0,.235))], 34, 4, 1.45)
def s14(a, b):
    dukan((12,30), sacks=False); sky(sun=False, **DAY); chair((1.02,1.75,0), -.15, None, '#b8322a', plastic=True); sitter((1.02,1.65,-.02), -.15, F(a)); e, k, _ = P(W1, 'm_gestic_listen_nervous_01', (-1.02,-.35,0), .35, F(a), 10); look(k, .35, .05, .15); e, k, _ = P(W2, 'f_gestic_listen_sad_01', (1.12,-.62,0), -.35, F(a), 10); look(k, -.35, .05, -.15)
    r = np.random.default_rng(2); box('pal', (1.0,.62,.10), (-.14,-.35,.05), WOOD('#a9713f', 2), None, .006)
    for i in range(8): o = sack((-.14+r.normal(0,.03), -.35+r.normal(0,.02), .10+i*.262), r.normal(0,.05)+PI*(i % 2), i % 4, None, True); drop(o, 30.35+i*.25, .9, .20)
    light('AREA', (-1.9,-3.9,2.8), 150, '#fff0dc', 2.2, (0,-.4,1.1)); camera([(F(a), (.35,-4.9,1.35), (.04,-.2,1.20)), (F(b), (.0,-4.45,1.38), (.03,-.2,1.32))], 31, 4.5, 4.0)
def s15(a, b):
    dukan((9,0)); sky(sun=False, **DAY); n = int((b-a)*30)+4; e, k, _ = carry(W1, 'm_walk_neutral_01', (-.22,2.0,0), -.02, F(a), 0, 2, 1, .90, nf=n, phase=3, speed=.72); e, k, _ = carry(W2, 'f_walk_neutral_01', (.95,1.25,0), -.16, F(a), 0, 1, 1, 1.0, nf=n, phase=14, speed=.62)
    light('AREA', (-1.9,-3.9,2.8), 160, '#fff0dc', 2.2, (0,0,1.1)); camera([(F(a), (.35,-4.0,1.30), (.05,1,1.75)), (F(b), (-.05,-4.9,1.40), (.02,0,1.42))], 30, 5.6, 4.6)
def s16(a, b):
    dukan((12,40)); sky(sun=False, **DAY); chair((.10,2.25,0), 0, None, '#b8322a', plastic=True); sitter((.10,2.15,-.02), 0, F(a)); e, k, _ = P(W1, 'm_gestic_listen_deny_03', (-.40,-1.1,0), .30, F(a), 6); look(k, .30, .02, .35); e, k, _ = P(W2, 'f_gestic_listen_deny_01', (.42,-1.1,0), -.30, F(a), 6); look(k, -.30, -.02, -.35)
    light('AREA', (-1.7,-3.6,2.6), 120, '#fff0dc', 2.0, (0,-1,1.3)); camera([(F(a), (.22,-3.55,1.50), (.02,-1,1.44)), (F(b), (-.05,-3.0,1.52), (.01,-1,1.46))], 34, 2.8, 2.1)
def s17(a, b):
    bokeh_room(); sky(22, 214, .10, dust=2, clouds=.5, sun_strength=3.6); bigtable(); cup((.27,.42,0), None, 1.4)
    for i, (x, r) in enumerate(((-.19,.10),(.19,-.08))):
        s = card(J.paper('राजीनामा', [('नाव','स्टाफ '+'१२'[i]),('कारण','नियम सारखे नाहीत')]), .34, .455, (x,.05,.004+i*.002), (0,0,r), rough=.8); L = tuple(s.location); f = F(38.02+i*.36)
        for q in range(6): u = q/5; s.location = (L[0], L[1]-.75*(1-u)**2, L[2]+.05*(1-u)**2); s.keyframe_insert('location', frame=f+8*u)
        J.linear(s)
        for ff, v in ((f-1,0),(f,1)): s.scale = (v,)*3; s.keyframe_insert('scale', frame=ff)
        c = idcard((x+.01,-.075,.007+i*.002), r*1.6-.05, 'स्टाफ', 'स्टाफ '+'१२'[i], 'रोज वेळेत', side=1 if i else -1); drop(c, 39.22+i*.26, .35, .18)
    light('AREA', (-1.2,-1.4,1.5), 24, '#ffe6c4', 1.0, (0,0,.1)); camera([(F(a), (.18,-.92,1.20), (.0,.04,.0)), (F(b), (-.04,-.84,1.10), (.0,.04,.0))], 34, 5.6, 1.4)
def s18(a, b):
    dukan((3,30), fill=.42, sacks=False); sky(sun=False, **DAY); chair((-.05,-.35,0), .12, None, '#b8322a', plastic=True); sitter((-.05,-.45,-.02), .12, F(a)); r = np.random.default_rng(8)
    for x, y, q, k in ((-1.15,-.1,.5,0),(-1.55,.75,-.3,1),(1.15,.25,2.2,3)): sack((x,y,0), q, k, None, True)
    for i, (x, y, q) in enumerate(((.85,-.55,.4),(1.35,-.25,-.7),(-.95,-1.0,.9),(1.7,.9,.2),(-2.0,-.4,1.2))): carton((x,y,0), q, i % 3)
    carton((1.36,-.24,.33), -.4, 1); [setattr(link(D().objects.new('gd', good_mesh(k, c))), 'location', p) for k, c, p in (('jar','#e0a030',(.45,-1.05,0)),('tin','#2f7d5b',(-.62,-.95,0)),('pack','#c0392b',(.62,-1.0,0)))]
    light('AREA', (-1.9,-3.9,2.8), 62, '#e8eef6', 2.2, (0,-.4,1.1)); camera([(F(a), (.1,-3.5,1.20), (-.02,-.3,1.05)), (F(b), (-.35,-4.7,1.55), (0,0,1.32))], 31, 4.5, 3.6)
def s19(a, b):
    dukan_front(); sky(13, 236, .13, dust=2.4, clouds=.7, sun_strength=3.6, ccol='#ffc9a0'); n = int((b-a)*30)+4; e, k, _ = P(OWN, 'm_gestic_listen_sad_01', (.05,-.75,0), 0, F(a), 40); look(k, 0, .08, 0)
    e, k, _ = walk(W1, 'm_walk_neutral_01', (-.95,-1.75,0), -.10, F(a), n, 6, .92); look(k, -.1, .16, 0); bag(k, 'R', '#8a4b2a'); e, k, _ = walk(W2, 'f_walk_neutral_01', (.95,-1.65,0), .10, F(a), n, 20, .84); look(k, .1, .16, 0); bag(k, 'L', '#a8652c')
    light('AREA', (-2.6,-8.4,3), 150, '#ffe0bd', 2.6, (0,-3.4,1.2)); env.tree('neem1', (-8.2,1.2,0), 6.5); env.tree('mango1', (8.8,1.6,0), 7); fo = empty('fo', (0,-2,1.4)); key(fo, 'location', [(F(a), (0,-1.8,1.4)), (F(b), (0,-4.4,1.4))]); J.linear(fo); camera([(F(a), (.35,-7.6,1.30), (0,-.5,1.70)), (F(b), (0,-8.9,1.42), (0,-.5,1.82))], 31, 4.5, fo)
def s20(a, b):
    bokeh_room('#84919a', seed=5); sky(22, 214, .10, dust=2, clouds=.5, sun_strength=3.6); table(1.9, 1.0); ghar((-.285,.06,0), .10); dhanda((.285,.06,0), -.10)
    dv_ = empty('dv', (0,.02,0)); w = box('div', (.020,.46,.34), (0,0,.17), glass('#dfeef2', .30), dv_, .004); wt = box('dvt', (.030,.47,.018), (0,0,.345), BRASS(), dv_, .004); wb = box('dvb', (.034,.47,.014), (0,.02,.007), BRASS(), None, .004)
    key(dv_, 'scale', [(F(47.20), (1,1,.015)), (F(47.46), (1,1,1.05)), (F(47.56), (1,1,1))])
    T = label('मदत', .052, (-.285,-.262,.0016), (0,0,0), '#1f6b4a', None, bg='#f6f2e6', border='#1f6b4a', pad=(.45,.12))
    J.popin(T, F(45.98), 5)
    for i in range(6): o = env.bundle((-.358+(i % 2)*.152,-.175,.0+(i//2)*.0212), .06, None, .92); drop(o, 46.02+i*.11, .40, .16)
    light('AREA', (-1.2,-1.4,1.5), 24, '#ffe6c4', 1.0, (0,0,.1)); camera([(F(a), (-.42,-1.22,.50), (-.18,0,.12)), (F(46.8), (-.26,-1.26,.50), (-.10,0,.13)), (F(b), (.0,-1.50,.56), (0,0,.12))], 33, 5.6, 1.35)
def s21(a, b):
    bokeh_room('#84919a', seed=5); sky(22, 214, .10, dust=2, clouds=.5, sun_strength=3.6); table(1.9, 1.0); ghar((-.33,.12,0), .24, .9); dhanda((.30,.06,0), -.22, 1.05); R_ = simple('#d3322a', .4, coat=.3, name='bar1'); Wt = simple('#f7f3ea', .4, coat=.3, name='bar2')
    box('pp', (.05,.06,.17), (.045,-.10,.085), simple('#f2b632', .4, coat=.3, name='bpost'), None, .008); bar = empty('bar', (.045,-.145,.115)); [box('b', (.052,.018,.030), (.0,0,0), R_, bar, .003) for _ in (0,)]
    for i in range(7): box('b', (.040,.016,.0458), (.0,-.0,.023+i*.046), R_ if i % 2 == 0 else Wt, bar, .003)
    ang = lambda v: (0, v, 0)
    for f, v in ((F(a), 0), (F(49.33), 0), (F(49.52), -PI/2-.05), (F(49.60), -PI/2+.04), (F(49.68), -PI/2)): pass
    h = heart((0,0,0), .070, None, (0,0,0)); L = label('नातं', .040, (0,-.030,.002), (PI/2,0,0), '#ffffff', None); L.parent = None; hh = empty('hh', (0,0,.072)); h.parent = hh; h.location = (0,0,0); L.parent = hh; L.location = (0,-.0132,.004)
    key(hh, 'location', [(F(a), (-.30,-.26,.072)), (F(48.45), (-.27,-.26,.072)), (F(49.32), (-.105,-.26,.072)), (F(49.46), (-.085,-.26,.072)), (F(49.62), (-.150,-.26,.072)), (F(49.85), (-.185,-.26,.072)), (F(b), (-.30,-.26,.072))]); key(hh, 'rotation_euler', [(F(48.45), (0,0,0)), (F(49.32), (0,.10,0)), (F(49.50), (0,-.22,0)), (F(49.85), (0,.06,0)), (F(b), (0,0,0))])
    bar.rotation_euler = (0,0,0); [(setattr(bar, 'rotation_euler', (q,0,0)), bar.keyframe_insert('rotation_euler', frame=f)) for f, q in ((F(a),0),(F(49.18),0),(F(49.36),PI/2+.05),(F(49.44),PI/2-.05),(F(49.52),PI/2))]
    bg = label('नातं = नोकरी नाही', .046, (.30,-.34,.0016), (0,0,0), '#ffffff', None, bg='#d3322a', pad=(.4,.14)) if False else None
    x = cross((.045,-.175,.225), None, 1.0); x.rotation_euler = (PI/2,0,0); J.popin(x, F(49.86), 5, 1.0)
    light('AREA', (-1.2,-1.4,1.5), 24, '#ffe6c4', 1.0, (0,0,.1)); camera([(F(a), (-.30,-1.55,.50), (-.03,0,.10)), (F(b), (.06,-1.42,.44), (.0,-.05,.11))], 33, 5.6, 1.25)
def s22(a, b):
    bokeh_room('#93a3a3', seed=6); sky(18, 214, .10, dust=2, clouds=.5, sun_strength=4.2); table(1.6, 1.0); bm, L, R = balance(); I = simple('#3a3d42', .4, .85, name='iron')
    for pan, s, c in ((L, 'भाऊ', '#1f4d8c'), (R, 'स्टाफ', '#1f6b4a')): label(s, .058, (0,-.120,-.392), (PI/2,0,0), '#ffffff', pan, bg=c, pad=(.42,.12))
    phone((0,0,-.205), (-.16,0,.12), BB.UI+'/likes.png', L, .118, es=.95)
    for i in range(3):
        w = empty('wt', (0,.005,-.330+i*.076), R); rr = .070-i*.006; revolve('w', [(.001,0),(rr,0),(rr+.004,.006),(rr+.004,.060),(rr-.004,.070),(.001,.070)], I, w, 40, axis='Z', angle=50); label('नियम', .040, (0,-rr-.0055,.035), (PI/2,0,0), '#ffd76a', w); drop(w, (51.84,52.26,52.90)[i], .42, .18)
    def ang(t):
        w = lambda x, z, k: math.exp(-x*z)*math.sin(x*k); th = .015*math.sin(t*1.6)
        for t1, d in ((51.84,.085),(52.26,.075),(52.90,.080)):
            if t > t1: x = t-t1; th += d*(1-math.exp(-x*7))+.022*w(x, 2.6, 9)
        return th
    for f in range(0, int(F(b))+3):
        th = ang(T0+(f-1)/30); bm.rotation_euler[1] = th; L.rotation_euler[1] = R.rotation_euler[1] = -th
        for o in (bm, L, R): o.keyframe_insert('rotation_euler', index=1, frame=f)
    light('AREA', (-1.2,-1.5,1.5), 24, '#ffe6c4', 1.0, (0,0,.35)); camera([(F(a), (-.46,-1.80,.56), (-.06,0,.40)), (F(b), (.14,-1.86,.52), (.01,0,.375))], 34, 4, 1.85)
def s23(a, b):
    dukan_front(1.0, .8); sky(6, 252, .12, dust=2.4, clouds=.7, sun_strength=2.6, ccol='#ffbf95'); chair((.85,1.05,.10), -.12, None, '#b8322a', plastic=True); sitter((.85,.95,.08), -.12, F(a)); e, k, _ = P(OWN, 'm_gestic_listen_sad_01', (-.42,-.95,0), .06, F(a), 60); look(k, .06, .06, 0)
    light('AREA', (0,1.6,3.0), 90, '#ffe2b5', 2.0, (.4,.4,.8)); light('AREA', (-2.4,-6.2,3.0), 190, '#ffe0bd', 2.4, (0,-1,1.2)); env.tree('neem1', (-7.6,1.6,0), 6); env.tree('mango1', (8.6,3.5,0), 7.5); camera([(F(a), (-.75,-6.2,1.42), (-.05,0,1.95)), (F(54.9), (-.40,-8.4,1.70), (0,0,2.75)), (F(b), (.15,-9.9,2.05), (.05,0,3.05))], 30, 5.6, 6.0)
# ------------------------------------------------------------------ driver
def make(name):
    global T0
    a, b = CUTS[name]; T0 = a; J.T0 = a; reset(); bpy.app.handlers.frame_change_pre.clear(); setup(); globals()[name](a, b); return a, b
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

"""19 shots of the boring-business reel. usage: python3 scenes.py <shot> still <out.png> <sec,sec..> [w h spp] | python3 scenes.py <shot> render <outdir> [w h spp] [f0 f1 [step]]
Times are absolute voiceover seconds. Shots in FAST are rendered at every frame, the rest at every 2nd (grade.py rebuilds the in-betweens)."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
CUTS = {k: tuple(v) for k, v in json.load(open(HERE+'/shots.json'))['cuts'].items()}; FAST = {'s06', 's07', 's12', 's14', 's16'}
T0 = 0
def F(t): return (t-T0)*30+1
P = people.person; SUN = dict(elev=16, az=228, strength=.10, dust=1.8, clouds=.5, sun_strength=5)
def pop(o, t, d=.2, s=1.0): J.popin(o, F(t), d*30, s)
def drop(o, t, h=.5, d=.20):
    """fall from h above the current place, landing at time t"""
    x, y, z = o.location; f = F(t); s0 = tuple(o.scale)
    for q in range(6): u = q/5; o.location = (x, y, z+h*(1-u*u)); o.keyframe_insert('location', frame=f-d*30*(1-u))
    J.linear(o)
    for ff, v in ((f-d*30-1, 0), (f-d*30, 1)): o.scale = tuple(a*v for a in s0); o.keyframe_insert('scale', frame=ff)
def carry(who, clip, loc, rot, start, off, k=0, n=1, z=.98, y=-.31):
    """avatar holding a carton in front of the belly"""
    e, a, o = P(who, clip, loc, rot, start, off); X, Y, Z = SZ[k]; c = carton((0,y,z), 0, k, e)
    for i in range(1, n): carton((.01*i,y,z+i*(Z+.001)), .05*i, k, e)
    hold(a, c, (X/2+.02, .05, .06), (-X/2-.02, .05, .06)); return e, a, o
def s01(a, b):
    env.ground(tint='#c9b48c', site=11, flat=.5, tracks=False, green=.9, center=(0,0)); college(); sky(**SUN); plane('path', -3.2, 3.2, -14, 12.8, .06, textured('paving-color.jpg', 'paving-normal.jpg', .42, .7, '#c7b9a4', .7, 'FLAT', 1.0))
    for x, y, h in ((-6.6,8.0,5.2),(7.0,8.2,5.6),(-10.5,5,6.5),(11,5.5,6.5)): env.tree('mango1' if x < 0 else 'neem1', (x,y,-.1), h)
    for x in (-4.0,4.0): [env.tree('bush1', (x+env.rng.normal(0,.1),1.5+i*1.7,0), .8) for i in range(5)]
    P('v07', 'm_gestic_talk_excited_01', (-1.35,.25,.06), .30, F(a), 20); P('v17', 'm_gestic_laugh_low', (-.70,-.10,.06), .16, F(a), 10); P('v08', 'm_idle_neutral_01', (0,-.38,.06), 0, F(a), 10); P('v10', 'm_cheer_01', (.72,-.08,.06), -.14, F(a), 8); P('v20', 'm_gestic_listen_relaxed_01', (1.38,.28,.06), -.32, F(a), 30)
    light('AREA', (-2.8,-4.2,3.2), 130, '#ffe6c8', 2.4, (0,0,1.2)); camera([(F(a), (-.6,-8.0,1.15), (0,0,1.75)), (F(b), (.25,-6.3,1.35), (0,0,1.60))], 32, 5.6, 6.8)
def s02(a, b):
    street(1.0, neon_es=3.6); sky(5, 236, .15, dust=2.2, clouds=.6, sun_strength=3.0, ccol='#ffc4a8')
    P('v07', 'm_gestic_presentation_left_01', (-1.65,-2.35,0), .22, F(a), 10); P('v20', 'm_gestic_talk_cool', (-.62,-2.65,0), .08, F(a), 30); P('v17', 'm_gestic_talk_cool', (.55,-2.65,0), -.06, F(a), 90); P('v10', 'm_gestic_talk_excited_01', (1.6,-2.35,0), -.2, F(a), 40)
    light('AREA', (-2.4,-6.4,3.0), 260, '#ffd9b0', 2.2, (0,-2.5,1.2)); light('AREA', (3.0,-5.6,2.4), 110, '#ff9ccc', 1.8, (.4,-2.5,1.2)); camera([(F(a), (.9,-12.4,1.35), (.05,0,2.30)), (F(b), (-.2,-11.3,1.45), (0,0,2.20))], 30, 5.6, 8.6)
def s03(a, b):
    lane(); gala(.55, .75, .7); sky(38, 215, .10, dust=4, clouds=.9, sun_strength=1.6, sun_size=20, sat=.55, ccol='#d5d9dc'); carry('v08', 'm_idle_neutral_01', (0,-1.75,0), 0, F(a), 10)
    cartons(1.55, -.55, 1, 1, 2, 2, seed=2); light('AREA', (-2.2,-5.2,3), 90, '#fff1df', 2.2, (0,-1.7,1.2)); camera([(F(a), (.1,-7.4,1.45), (0,0,1.75)), (F(b), (0,-5.3,1.42), (0,-.6,1.42))], 32, 5.6, 4.6)
def s04(a, b):
    cafe(); sky(14, 215, .05, dust=2, clouds=.5, sun=False); s = neon('कूल कॅफे', .52, (.85,2.89,2.86), (PI/2,0,0), '#ffb347', None, 5.0); J.popin(s, F(9.38), 5)
    for i, (x, y) in enumerate(((-1.75,.35),(-.95,-.6),(2.25,.35))):
        l = pendant((x,y,2.35), 3.5, 1, e_=42); l.data.energy = 0; l.data.keyframe_insert('energy', frame=F(8.1+i*.3)); l.data.energy = 42; l.data.keyframe_insert('energy', frame=F(8.1+i*.3)+4)
    light('AREA', (0,-1.2,3.3), 300, '#ffeeda', 2.4, (0,.6,.8)); light('AREA', (2.2,-4.0,2.6), 210, '#ffeeda', 1.8, (0,0,1.1)); round_table((-.15,-1.15,0), None, .42); chair((-1.05,-.6,0), 2.0); chair((.95,-.55,0), -2.2); round_table((1.95,.25,0)); chair((2.35,-.35,0), -.8); round_table((-1.9,.35,0)); chair((-2.2,-.25,0), .7); plant((-2.65,1.9,0), 1.2)
    P('v07', 'm_gestic_presentation_right_01', (.62,.30,0), .0, F(a), 6)
    for i, o in enumerate(env.stack((-.15,-1.15,.75), 12, (2,2), .35, None, 1.35)): drop(o, 7.95+i*.075, .5, .16)
    camera([(F(a), (-1.0,-3.9,1.45), (.05,.2,1.15)), (F(b), (-.25,-4.5,1.62), (.22,.6,1.52))], 28, 5.6, 4.0)
def s05(a, b):
    store(); sky(14, 215, .06, dust=2, clouds=.5, sun=False); light('AREA', (0,-1.6,3.35), 230, '#fff3e4', 2.6, (0,.8,.8)); light('AREA', (-1.8,-3.6,2.4), 45, '#ff8fc4', 1.6, (0,0,1.2))
    for x in (-1.8,0,1.8): light('SPOT', (x,.0,3.35), 90, '#fff0dc', .08, (x,2.1,1.2), spot=60)
    P('v17', 'm_gestic_talk_cool', (.0,-.35,0), .10, F(a), 40); camera([(F(a), (.75,-4.1,1.40), (.02,.4,1.52)), (F(b), (.15,-3.7,1.45), (0,.4,1.55))], 32, 5.6, 3.5)
def s06(a, b):
    plane('fl', -5, 5, -4, 6, -.80, WOOD('#5a3a28', .8, .4)); box('bw', (12,.1,6), (0,5.5,2), simple('#6a4a63', .8), None, 0); sky(10, 215, .03, sun=False)
    r = np.random.default_rng(1); [orb((r.uniform(-3.0,3.0), r.uniform(3.2,5.0), r.uniform(-.6,3.4)), r.uniform(.05,.10), ('#ffb347','#ff5aa0','#7fb4ff','#ffd9a0')[i % 4], 5) for i in range(30)]
    table(1.7, 1.0); e, mp = phone((0,.0,.375), (-.10,0,0), UI+'/feed.png', None, .34, uvh=.26, es=1.05); L = mp.inputs['Location']
    for t, v in ((a,.74),(12.55,.74),(12.95,.50),(13.5,.50),(13.85,.245),(b,.235)): L.default_value = (0,v,0); L.keyframe_insert('default_value', frame=F(t))
    box('stand', (.20,.10,.03), (0,.02,.012), BLK(), None, .008); cup((-.42,.10,0), None, 1.5); r = np.random.default_rng(9)
    for i in range(34):
        t = a+.35+i*.062; x = r.uniform(-.22,.22); o = heart((0,0,0), r.uniform(.018,.040), None, col=('#ff3b5c','#ff3b5c','#ffffff')[i % 3]); q = r.normal(0, 1, 3); f = F(t); s0 = o.scale[0]; T = 34
        for k in range(8): u = k/7; o.location = (x+q[0]*.10*u+.03*math.sin(u*7+i), -.07-.22*u+q[1]*.03*u, .18+.10*q[2]*.3+u*.85); o.rotation_euler = (.2*math.sin(u*5+i), .35*math.sin(u*6+i*2), .5*math.sin(u*4+i)); o.keyframe_insert('location', frame=f+T*u); o.keyframe_insert('rotation_euler', frame=f+T*u)
        J.linear(o)
        for ff, v in ((f-1,0),(f,.001),(f+5,s0),(f+T-6,s0),(f+T,0)): o.scale = (v,)*3; o.keyframe_insert('scale', frame=ff)
    light('AREA', (-1.2,-1.6,1.6), 22, '#ffd9b0', 1.0, (0,0,.3)); light('AREA', (1.4,-.8,1.2), 14, '#ff8fc4', .8, (0,0,.3)); camera([(F(a), (.30,-1.35,.52), (0,0,.40)), (F(b), (-.16,-1.12,.44), (0,0,.40))], 34, 2.8, 1.2)
def s07(a, b):
    street(1.0, neon_es=3.4, furniture=False, strings=True); sky(8, 236, .12, dust=2, clouds=.6, sun_strength=3, ccol='#ffd9bd'); R = simple('#d3202f', .35, coat=.4, name='rib')
    for x in (-3.05,-.95): cyl('po', (x,-2.75,0), (x,-2.75,1.05), .03, BRASS(), None, 16); revolve('pb', [(.001,0),(.05,.05),(.001,.10)], BRASS(), None, 16, (x,-2.75,1.04), axis='Z')
    v = []; pts = J.catenary((-3.05,-2.75,.98), (-.95,-2.75,.98), .10, 20)
    for p in pts: v += [(p.x,p.y,p.z-.05),(p.x,p.y+.004,p.z+.05)]
    mesh('ribbon', v, [(2*i,2*i+2,2*i+3,2*i+1) for i in range(19)], R); heart((-2.0,-2.80,.88), .10, None, col='#d3202f')
    cols = ['#ff5aa0','#ffb347','#5ab0ff','#ffffff','#d3202f']; r = np.random.default_rng(4)
    for sx in (-3.82,-.18):
        for i in range(17): z = .3+i*.20; revolve('bal', [(.001,-.17),(.06,-.145),(.135,-.05),(.15,.03),(.12,.11),(.06,.155),(.001,.165)], simple(cols[i % 5], .18, coat=.8, name='bln%d' % (i % 5)), None, 24, (sx+.17*math.sin(i*2.4),-.62+.17*math.cos(i*2.4),z), axis='Z')
    P('v07', 'm_cheer_01', (-2.0,-2.25,0), .05, F(a), 14); P('v10', 'm_claphands_01', (-3.35,-2.1,0), .35, F(a), 12); P('v17', 'm_claphands_01', (-.72,-2.15,0), -.30, F(a), 30); P('v20', 'm_cheer_03', (-1.35,-1.45,0), -.15, F(a), 6)
    cm = [simple(c, .5, name='cf%d' % i) for i, c in enumerate(cols)]; me = []
    for m in cm: o = box('cf', (.035,.022,.001), (0,0,0), m, None, 0); me.append(o.data); D().objects.remove(o)
    for i in range(260):
        o = link(D().objects.new('cf', me[i % 5])); x0 = -2.0+r.uniform(-2.0,2.0); y0 = -2.0+r.uniform(-1.6,.9); z0 = r.uniform(2.6,5.8); vz = r.uniform(.9,1.5); w = r.uniform(-7,7,3); ph = r.uniform(0,6)
        for q in range(0, 70, 6): t = q/30; o.location = (x0+.12*math.sin(t*4+ph), y0+.08*math.cos(t*3+ph), z0-vz*t); o.rotation_euler = [ph+k*t for k in w]; o.keyframe_insert('location', frame=F(a)+q); o.keyframe_insert('rotation_euler', frame=F(a)+q)
        J.linear(o)
    light('AREA', (-4.6,-6.4,3.0), 230, '#ffe0bd', 2.2, (-2,-2,1.2)); camera([(F(a), (-.9,-8.6,1.30), (-2.05,-1,1.95)), (F(b), (-2.1,-7.6,1.42), (-2.07,-1,1.85))], 31, 5.6, 5.8)
def s08(a, b):
    godown(.88); sky(30, 200, .07, dust=2, clouds=.5, sun=False); carry('v08', 'm_idle_neutral_01', (-.15,-.65,0), .12, F(a), 40); cartons(-1.55, .85, 2, 2, 3, 0, seed=6, rag=.4); cartons(1.15, -.05, 1, 1, 2, 2, seed=7)
    light('AREA', (-1.8,-4.2,2.8), 95, '#fff0dc', 2.2, (0,-.6,1.2)); camera([(F(a), (1.35,-6.0,1.15), (.0,.3,1.60)), (F(18.6), (.4,-4.7,1.35), (-.08,0,1.42)), (F(b), (.05,-3.9,1.45), (-.12,0,1.36))], 31, 5.6, 4.0)
def s09(a, b):
    env.ground(tint='#cdbb9c', site=60, flat=.3, tracks=False, green=0, center=(0,0)); factory(); sky(22, 218, .10, dust=1.6, clouds=.5, sun_strength=5); env.hills(haze='#d9cdbd', base='#66713f'); env.tree('neem1', (-8.5,2.5,0), 6.5); env.tree('mango1', (9.6,2.2,0), 6)
    e, h, c, bd = tempo((-.5,.6,0), 0, 3); drive(e, h, F(a)-20, -3.2, F(a)+22, 0); carry('v08', 'm_idle_neutral_01', (-2.35,-1.35,0), .95, F(a), 10); P('operator', 'm_gestic_listen_accept_01', (-.95,-1.45,0), -.85, F(a), 6); cartons(.65, -1.3, 2, 1, 2, 0, seed=4, rag=.2)
    light('AREA', (-3.6,-6.2,3.2), 130, '#fff0dc', 2.4, (-1.5,-1,1.1)); camera([(F(a), (1.7,-8.6,1.5), (-.6,.4,1.72)), (F(b), (-.6,-6.7,1.45), (-1.05,.3,1.50))], 31, 5.6, 5.8)
def s10(a, b):
    godown(.7, piles=False); sky(30, 200, .07, dust=2, clouds=.5, sun=False); w = WOOD('#8c6a48', 1.5, .5); box('dt', (1.15,.62,.035), (0,-.30,.74), w, None, .006)
    for x in (-.52,.52): [box('dl', (.045,.045,.73), (x,-.30+y,.365), w, None, .004) for y in (-.26,.26)]
    chair((-.15,.42,0), PI+.15-PI, None, '#b8322a', plastic=True); cartons(-1.35, .75, 2, 2, 4, 0, seed=6, rag=.4); cartons(1.35, .8, 2, 2, 3, 2, seed=8, rag=.4); T = .7575
    box('rg', (.30,.215,.022), (-.30,-.36,T+.011), simple('#7a1f1c', .6, name='reg'), None, .004, rot=(0,0,.12)); label('हिशोब वही', .034, (-.30,-.36,T+.0232), (0,0,.12), '#f4e2b8'); cyl('pen', (-.13,-.44,T+.006), (-.03,-.36,T+.006), .0045, simple('#1f4fa3', .3), None, 10)
    box('cal', (.105,.155,.018), (.02,-.24,T+.010), simple('#2b2f34', .5, name='calc'), None, .006, rot=(0,0,-.1)); box('cld', (.085,.032,.003), (.026,-.19,T+.020), simple('#a9b8a0', .2, coat=.6, name='clcd'), None, .001, rot=(0,0,-.1)); [box('ck', (.015,.013,.005), (-.012+i*.021+.0,-.225-j*.021,T+.021), simple('#d9d6cc' if i < 3 else '#e08a2a', .5, name='ckey%d' % (i == 3)), None, .001, rot=(0,0,-.1)) for i in range(4) for j in range(4)]
    revolve('gl', [(.001,.004),(.024,.004),(.031,.085),(.0285,.085),(.022,.010),(.001,.010)], glass('#e6e0d2', .3), None, 28, (-.03,-.50,T), axis='Z'); revolve('ch', [(.001,.008),(.0225,.008),(.0275,.062),(.001,.062)], simple('#a8652c', .25, name='chai'), None, 28, (-.03,-.50,T), axis='Z')
    phone((.29,-.36,T+.165), (-.28,0,-.10), UI+'/profile.png', None, .155, es=.9); box('pst', (.10,.10,.012), (.29,-.30,T+.006), BLK(), None, .003); box('psb', (.03,.02,.10), (.30,-.27,T+.05), BLK(), None, .003, rot=(-.4,0,0))
    light('AREA', (-1.3,-2.4,2.3), 40, '#fff0dc', 1.4, (0,-.2,.8)); camera([(F(a), (-.95,-2.7,1.62), (-.12,.25,.88)), (F(24.75), (-.35,-1.95,1.36), (-.02,.05,.86)), (F(25.35), (.12,-1.22,1.10), (.24,-.36,.90)), (F(b), (.22,-1.08,1.05), (.27,-.36,.905))], 32, 5.6, empty('fo', (.2,-.3,.9)))
def s11(a, b):
    lane(); gala(.9, .8, .8); sky(24, 222, .10, dust=2, clouds=.6, sun_strength=4.5); carry('v08', 'm_gestic_listen_sad_01', (.88,-1.75,0), -.10, F(a), 30, 1, 2, .86)
    P('v17', 'm_gestic_laugh_loud', (-.98,-1.75,0), .85, F(a), 12); P('v07', 'm_gestic_talk_right_01', (-.38,-1.05,0), .70, F(a), 16); P('v10', 'm_gestic_laugh_extreme', (-1.42,-1.15,0), .85, F(a), 20); P('v20', 'm_gestic_laugh_low', (-.88,-.45,0), .55, F(a), 8)
    light('AREA', (-2.6,-5.8,3), 120, '#ffe9cf', 2.4, (0,-1.4,1.2)); camera([(F(a), (.65,-7.6,1.38), (-.18,-1,1.58)), (F(b), (.15,-6.7,1.42), (-.14,-1,1.52))], 31, 5.6, 5.6)
def s12(a, b):
    box('wl', (6,.1,4), (0,.06,0), PLAS('#d9c7a6'), None, 0); sky(26, 205, .12, dust=2, clouds=.4, sun_strength=3.4); k = 18; W, H = .54, .66; box('cb', (W+.03,.012,H+.06), (0,-.004,0), simple('#5b3a24', .7, name='cbk'), None, .004)
    for i in range(1, k+1):   # sheet i lies under sheet i-1; each one flips up and over
        h = empty('h', (0,-.012-.0016*(k-i),H/2)); g = card(cal_page(i), W, H, (0,0,-H/2), (PI/2,0,0), h, rough=.85)
        if i < k:
            u = (i-1)/(k-2); t = 29.36+1.42*(u**.86); f = F(t); d = 7
            for q in range(8): v = q/7; h.rotation_euler = (-3.05*(v*v*(3-2*v)),0,.05*math.sin(i*2.1)*v); h.keyframe_insert('rotation_euler', frame=f+d*v)
            h.hide_render = False; g.hide_render = False; g.keyframe_insert('hide_render', frame=f); g.hide_render = True; g.keyframe_insert('hide_render', frame=f+d+1)
    for x in np.linspace(-.22,.22,12): tube('sp', [(x,-.050,H/2+.004),(x,-.046,H/2+.030),(x,-.004,H/2+.034),(x,.0,H/2+.004)], .0028, STEEL(), None, 2)
    cyl('nl', (0,-.045,H/2+.14), (0,.02,H/2+.14), .008, STEEL(), None, 12); tube('st', [(-.22,-.02,H/2+.03),(0,-.02,H/2+.14),(.22,-.02,H/2+.03)], .002, simple('#8a2f1f', .8), None, 1, False)
    carton((-.52,-.30,-.86), .3, 0); carton((.50,-.28,-.86), -.2, 2); box('shf', (2.4,.5,.04), (0,-.24,-.88), WOOD('#a9713f'), None, .005); light('AREA', (-1.3,-1.8,1.2), 26, '#ffe6c4', .9, (0,0,0)); camera([(F(a), (.42,-1.75,.10), (0,0,.02)), (F(b), (-.10,-1.42,.05), (0,0,-.02))], 34, 5.6, 1.6)
def s13(a, b):
    street(.12, True, neon_es=1.0); sky(48, 215, .09, dust=4, clouds=.9, sun_strength=1.8, sun_size=18, sat=.5, ccol='#cfd4d8')
    P('v07', 'm_gestic_listen_sad_01', (-1.15,-2.15,0), .10, F(a), 24); P('v17', 'm_gestic_thoughtful_01', (1.10,-2.15,0), -.08, F(a), 30)
    light('AREA', (0,-6.6,3.2), 190, '#eef2f6', 2.8, (0,-2,1.2)); camera([(F(a), (-1.1,-11.4,1.40), (-.12,0,2.20)), (F(b), (.8,-10.7,1.40), (.10,0,2.15))], 30, 5.6, 8.0)
def s14(a, b):
    plane('fl', -8, 8, -6, 12, -.80, STONE('#6b6459', .6, .5)); box('bw', (14,.1,7), (0,6,2.2), PLAS('#8b8794'), None, 0); sky(20, 212, .10, dust=2, clouds=.5, sun_strength=3.2); table(1.9, 1.0)
    r = np.random.default_rng(3); [orb((r.uniform(-2.6,2.6), r.uniform(4.2,5.6), r.uniform(-.3,2.8)), r.uniform(.05,.10), ('#ffb347','#ff5aa0','#ffd9a0')[i % 3], 4) for i in range(22)]
    for i, (nm, t, c) in enumerate((('भाडं',33.80,'#c0392b'),('जाहिराती',34.80,'#c0392b'),('पडून माल',35.90,'#c0392b'))):
        x = (i-1)*.310; e = empty('bx', (x,-.02+.03*(i != 1),0), None, (0,0,-.06*(i-1))); w, h = .275, .36; BR = simple('#2a2c30', .35, .8, name='cage'); box('b', (w,.20,.03), (0,0,.015), WOOD('#7a4a2a', 3), e, .004); box('g', (w-.012,.186,h), (0,0,.03+h/2), glass('#e3eeee', .20), e, .002)
        for q in (-1, 1):
            for y in (-1, 1): box('p', (.012,.012,h), (q*(w/2-.006),y*.094,.03+h/2), BR, e, .002)
        for k in range(5): cyl('br', (-w/2+(k+1)*w/6,-.097,.03), (-w/2+(k+1)*w/6,-.097,.03+h), .0036, BR, e, 8, 0)
        lid = empty('lid', (0,.10,.03+h), e); box('l', (w,.20,.018), (0,-.10,.009), BR, lid, .003); label(nm, .068 if i != 1 else .060, (0,-.106,.030+h*.0+.052), (PI/2,0,0), '#ffffff', e, bg=c, pad=(.35,.10), rad=.14)
        for f, v in ((F(t)-14, -1.5), (F(36.70+i*.10), -1.5), (F(36.70+i*.10)+5, 0)): lid.rotation_euler = (v,0,0); lid.keyframe_insert('rotation_euler', frame=f)
        lk = empty('lk', (0,-.112,.03+h-.012), e); box('lb', (.052,.022,.046), (0,0,-.032), BRASS(), lk, .006); tube('ls', [(-.016,0,-.010),(-.016,0,.012),(0,0,.026),(.016,0,.012),(.016,0,-.010)], .0042, STEEL(), lk, 3); cyl('kh', (0,-.0125,-.030), (0,-.0105,-.030), .006, BLK(), lk, 12, 0); J.popin(lk, F(37.03+i*.09), 5)
        if i == 2:
            for k in range(7): o = box('td', (.20,.13,.030), (.0,.01,.046+k*.031), simple(TEES[k][0], .9, name='foldm%d' % k), e, .010); drop(o, t+k*.07, .35, .15)
        r = np.random.default_rng(i)
        for k in range(9 if i < 2 else 3): o = env.bundle((r.normal(0,.018),r.normal(0,.012)+.01,(.031 if i < 2 else .27)+k*.0232), r.normal(0,.10)+(PI/2 if False else 0), e, 1.0); drop(o, t+.05+k*.075+(.45 if i == 2 else 0), .40, .16)
    light('AREA', (-1.2,-1.6,1.5), 24, '#ffe6c4', 1.0, (0,0,.2)); camera([(F(a), (-.42,-1.10,.50), (-.27,0,.21)), (F(34.70), (-.20,-1.16,.48), (-.10,0,.215)), (F(35.90), (.18,-1.20,.47), (.13,0,.215)), (F(36.75), (.04,-1.72,.53), (0,0,.225)), (F(b), (0,-1.66,.52), (0,0,.225))], 33, 5.6, 1.25)
def s15(a, b):
    godown(1.0, piles=True, sign=True); sky(30, 200, .07, dust=2, clouds=.5, sun=False); cartons(-1.25, 1.75, 2, 1, 5, 0, seed=11, rag=.3); cartons(.45, 1.75, 2, 1, 4, 2, seed=12, rag=.3)
    P('v08', 'm_gestic_talk_right_01', (-.30,-.75,0), .30, F(a), 20); P('sachin', 'm_gestic_listen_accept_01', (.52,-.55,0), -.50, F(a), 20); P('kaka', 'm_idle_neutral_01', (1.02,.05,0), -.50, F(a), 30)
    B = J.board((-1.12,.35,1.86), .92, .92, (PI/2,0,.10), [(.20-i*.15, s, '#f1ede2', None, 'LEFT') for i, s in enumerate(('फॅक्टरी','किराणा दुकान','मेडिकल','बेकरी'))], None, .082); label('फिक्स ग्राहक', .092, (0,.365,.0066), (0,0,0), '#ffd27a', B, 'Anek-600.ttf', rough=.95); 
    for q in (-1, 1): cyl('bl', (-1.12+q*.38,.41,0), (-1.12+q*.38,.39,1.4), .018, WOOD('#8c6a48', 2), None, 10)
    for i in range(4):
        e = empty('tk', (.36,.205-i*.15,.008), B); G = simple('#69e08a', .6, emit='#69e08a', es=.7, name='tick'); box('a', (.022,.065,.003), (-.030,-.012,0), G, e, .001, rot=(0,0,.70)); box('b', (.022,.115,.003), (.020,.010,0), G, e, .001, rot=(0,0,-.60)); pop(e, 40.16+i*.20, .16)
    light('AREA', (-1.8,-4.4,2.8), 105, '#fff0dc', 2.2, (0,-.4,1.2)); camera([(F(a), (.9,-5.6,1.40), (.10,0,1.46)), (F(b), (-.35,-5.0,1.50), (-.22,0,1.52))], 31, 5.6, 4.6)
def s16(a, b):
    plane('fl', -8, 8, -6, 12, -.80, STONE('#8b857b', .6, .6)); cartons(-1.1, 2.6, 3, 2, 5, 0, -.8, seed=31, rag=.3); cartons(.6, 2.7, 3, 2, 6, 2, -.8, seed=32, rag=.3); box('bw', (14,.1,7), (0,4.4,2.2), PLAS('#7fa3b8'), None, 0); sky(24, 208, .11, dust=1.6, clouds=.45, sun_strength=4.6); table(1.7, 1.1)
    r = np.random.default_rng(5)
    for i in range(6):   # order slips land and get stamped
        t = 41.75+i*.235; s = card(J.paper('ऑर्डर', [('ग्राहक',('फॅक्टरी','किराणा दुकान','मेडिकल','बेकरी','फॅक्टरी','किराणा दुकान')[i]),('माल','पॅकिंग बॉक्स'),('महिना','महिना '+'१२३४५६'[i])]), .30, .40, (-.20+r.normal(0,.010),.03+r.normal(0,.010),.003+i*.0012), (0,0,.10+r.normal(0,.05)), rough=.8); L = tuple(s.location); f = F(t)
        for q in range(6): u = q/5; s.location = (L[0]-.62*(1-u)**2, L[1]+.05*(1-u)**2, L[2]+.05*(1-u)**2); s.keyframe_insert('location', frame=f-7*(1-u))
        J.linear(s)
        for ff, v in ((f-8,0),(f-7,1)): s.scale = (v,)*3; s.keyframe_insert('scale', frame=ff)
        m = label('रिपीट', .050, (.02,-.095,.0009), (0,0,.18), '#1d7a3c', s, border='#1d7a3c', bg='#f6f2e6', rough=.85, pad=(.4,.10)); J.popin(m, f+3, 2)
    st = empty('st', (0,0,.4)); revolve('sb', [(.001,0),(.052,0),(.052,.018),(.020,.030),(.013,.07),(.026,.094),(.022,.115),(.001,.12)], WOOD('#b5702f', 6, .35), st, 36, axis='Z'); K = []
    for i in range(6): t = 41.75+i*.235; K += [(F(t)-1, (-.17,-.06,.15)), (F(t)+3, (-.17,-.06,.010+i*.0012)), (F(t)+5, (-.17,-.06,.11))]
    key(st, 'location', [(F(a), (.05,-.30,.30))]+K+[(F(43.35), (.05,-.42,.24)), (F(43.7), (.5,-.8,.4))])
    for i, o in enumerate(env.stack((.27,-.02,0), 18, (2,1), -.12, None, 1.15)): drop(o, 43.62+i*.066, .35, .14)
    light('AREA', (-1.2,-1.4,1.5), 22, '#ffe6c4', 1.0, (0,0,.1)); camera([(F(a), (-.30,-.92,.66), (-.17,.02,.02)), (F(43.1), (-.22,-.92,.62), (-.13,.02,.03)), (F(43.8), (.10,-1.02,.50), (.08,0,.08)), (F(b), (.26,-1.08,.42), (.19,0,.10))], 35, 5.6, empty('fo', (.0,-.02,.06)))
def s17(a, b):
    plane('fl', -8, 8, -6, 12, -.80, STONE('#6b6459', .6, .5)); box('bw', (14,.1,7), (0,5.5,2.2), PLAS('#93a3a3'), None, 0); cartons(1.35, 3.6, 3, 1, 7, 2, -.8, seed=41, rag=.3); r = np.random.default_rng(6); [orb((r.uniform(-2.7,-.3), r.uniform(3.6,5), r.uniform(-.2,2.6)), r.uniform(.05,.10), ('#ff5aa0','#ffb347')[i % 2], 5) for i in range(18)]; sky(18, 214, .10, dust=2, clouds=.5, sun_strength=4.2); table(1.6, 1.0); bm, L, R = balance()
    phone((0,-.0,-.205), (-.16,0,.12), UI+'/likes.png', L, .118, es=.95); r = np.random.default_rng(3)
    for i in range(9): t = 45.75+i*.16; a_ = i*2.4; o = heart((.085*math.cos(a_),.085*math.sin(a_)-.01,-.305+.022*(i % 3)), .027, L, (r.normal(0,.3), r.normal(0,.3), r.uniform(0,3))); drop(o, t, .35, .18)
    B = []
    for i in range(12): c = i % 2; o = env.bundle((r.normal(0,.004),(c-.5)*.068+r.normal(0,.003),-.330+.0+(i//2)*.0212), r.normal(0,.05), R, .92); drop(o, 48.18+i*.055, .40, .16)
    def swing(s, *_):
        t = T0+(s.frame_current-1)/30; w = lambda x, z, k: math.exp(-x*z)*math.sin(x*k)
        if t < 48.1: x = max(0, t-45.75); th = -.17*(1-math.exp(-x*2.2)) + .02*w(x, 1.2, 6)
        else: x = t-48.1; u = min(1, x/.55); u = u*u*(3-2*u); th = -.17+(.17+.23)*u + (.05*w(x-.55, 2.2, 8) if x > .55 else 0)
        bm.rotation_euler[1] = th; L.rotation_euler[1] = R.rotation_euler[1] = -th
    for f in range(0, int(F(b))+3):   # keyed (not a handler) so the vector pass sees it
        C.scene.frame_current if False else None
        class S: frame_current = f
        swing(S)
        for o in (bm, L, R): o.keyframe_insert('rotation_euler', index=1, frame=f)
    light('AREA', (-1.2,-1.5,1.5), 24, '#ffe6c4', 1.0, (0,0,.35)); light('AREA', (1.3,-.4,1.0), 10, '#ffd9a0', .6, (0,0,.35)); camera([(F(a), (-.50,-1.78,.56), (-.12,0,.42)), (F(47.6), (-.12,-1.95,.54), (0,0,.40)), (F(48.4), (.05,-1.95,.54), (0,0,.40)), (F(b), (.16,-1.95,.52), (.01,0,.385))], 34, 4, 1.9)
def s18(a, b):
    A, B_ = street(1.0, neon_es=1.0, strings=False); sky(4, 268, .055, dust=1.2, clouds=0, sun=False, tint='#4a68b8'); ms = []
    for e in (A, B_):
        o = D().objects[e['sign']]; m = o.data.materials[0].copy(); o.data.materials[0] = m; ms.append(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'])
        for c in e.children:
            if c.type == 'LIGHT': ms.append(c.data)
    pat = [(0,1),(.95,1),(1.0,.1),(1.08,.9),(1.16,.05),(1.26,.7),(1.32,.0),(3,0)]
    for i, m in enumerate(ms):
        v0 = 4.5 if hasattr(m, 'default_value') else 110
        for t, v in pat:
            f = F(a+t+(.16 if i > 1 else 0))
            if hasattr(m, 'default_value'): m.default_value = max(.02, v0*v); m.keyframe_insert('default_value', frame=f)
            else: m.energy = v0*max(.02, v); m.keyframe_insert('energy', frame=f)
    P('v07', 'm_gestic_listen_sad_01', (-1.15,-2.2,0), .1, F(a), 60); P('v17', 'm_gestic_listen_sad_01', (1.0,-2.2,0), -.12, F(a), 120)
    light('AREA', (-3.4,-7.4,4.0), 260, '#9db8ff', 2.6, (0,-1.8,1.2)); light('AREA', (3.0,-6.4,2.4), 90, '#ffd9b0', 1.6, (0,-2,1.3)); camera([(F(a), (.35,-10.9,1.40), (0,0,2.15)), (F(b), (-.1,-11.9,1.50), (0,0,2.2))], 30, 5.6, 8.4)
def s19(a, b):
    lane('#b89c7c'); gala(1.0, 1.0, 1.25, 3); sky(6, 252, .12, dust=2.4, clouds=.7, sun_strength=2.6, ccol='#ffbf95'); e, h, c, bd = tempo((2.55,-2.75,0), .0, 4); drive(e, h, F(a)-10, 2.6, F(a)+38, 0)
    P('v08', 'm_gestic_presentation_right_01', (-.55,-1.55,0), .10, F(a), 10); P('operator', 'm_idle_neutral_03', (.55,-1.05,0), -.2, F(a), 20); light('AREA', (0,1.0,3.0), 130, '#ffe2b5', 2.2, (0,-1.5,.8)); light('AREA', (-2.4,-6.4,3.0), 220, '#ffe0bd', 2.4, (0,-1.6,1.2))
    env.tree('neem1', (-7.5,-1.2,0), 6); env.tree('mango1', (9.2,6.5,0), 8); camera([(F(a), (-1.1,-6.2,1.40), (-.15,0,1.62)), (F(b), (.2,-9.6,2.15), (.35,0,2.55))], 30, 5.6, 6.5)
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

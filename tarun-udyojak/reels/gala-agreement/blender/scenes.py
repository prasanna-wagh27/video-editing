"""24 shots of the gala-agreement reel. usage: python3 scenes.py <shot> still <out.png> <sec,sec..> [w h spp] | python3 scenes.py <shot> render <outdir> [w h spp] [f0 f1 [step]]
Times are absolute voiceover seconds. Shots in FAST are rendered at every frame, the rest at every 2nd (grade.py rebuilds the in-betweens)."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
CUTS = {k: tuple(v) for k, v in json.load(open(HERE+'/shots.json'))['cuts'].items()}; FAST = {'s03', 's06'}
T0 = 0; OWN, LORD, SON = 'v08', 'v14', 'v17'      # cafe owner, landlord, landlord's son
def F(t): return (t-T0)*30+1
def pop(o, t, d=.2, s=1.0): J.popin(o, F(t), d*30, s)
def drop(o, t, h=.5, d=.20):
    """fall from h above the current place, landing at time t"""
    x, y, z = o.location; f = F(t); s0 = tuple(o.scale)
    for q in range(6): u = q/5; o.location = (x, y, z+h*(1-u*u)); o.keyframe_insert('location', frame=f-d*30*(1-u))
    J.linear(o)
    for ff, v in ((f-d*30-1, 0), (f-d*30, 1)): o.scale = tuple(a*v for a in s0); o.keyframe_insert('scale', frame=ff)
def slide(o, t0, t1, d, z=.04):
    """ease in from offset d, arriving at t1"""
    L = tuple(o.location)
    for q in range(8): u = q/7; k = (1-u)**2.4; o.location = (L[0]+d[0]*k, L[1]+d[1]*k, L[2]+z*k); o.keyframe_insert('location', frame=F(t0)+(F(t1)-F(t0))*u)
    J.linear(o)
def man(who, clip, x, y, rot, t, off=0, pitch=None, yaw=0, z=0):
    e, k, o = P(who, clip, (x,y,z), rot, F(t), off)
    if pitch is not None: look(k, rot, pitch, yaw)
    return e, k, o
def slam(st, x, y, z, t, away=(.26,-.34,.28)):
    """rubber stamp hits (x, y, z) at t and leaves again"""
    key(st, 'location', [(F(t)-13, (x+away[0]*1.2,y+away[1]*1.2,z+away[2]*1.1)), (F(t)-4, (x+away[0]*.35,y+away[1]*.35,z+away[2]*.8)), (F(t), (x,y,z)), (F(t)+3, (x,y,z)), (F(t)+12, (x+away[0],y+away[1],z+away[2])), (F(t)+22, (x+away[0]*2,y+away[1]*2,z+away[2]*1.2))])
INSIDE = dict(sun=False, dust=2, clouds=.5)
def indoor(): sky(14, 215, .06, **INSIDE)
def deskroom(wall='#7d8a86', seed=3, sun=3.4): bokeh_room(wall, seed=seed); sky(22, 214, .10, dust=2, clouds=.5, sun_strength=sun)
def lamp(k=24): light('AREA', (-1.2,-1.4,1.5), k, '#ffe6c4', 1.0, (0,0,.1))
# ------------------------------------------------------------------ hook
def s01(a, b):   # landlord tells him to vacate
    shell(); interior(); indoor(); man(LORD, 'm_gestic_talk_right_01', .50, -1.25, -.95, a, 26, .02, -.25, .012); man(OWN, 'm_gestic_listen_nervous_01', -.46, -1.35, .85, a, 10, -.02, .10, .012)
    camera([(F(a), (.42,-4.75,1.50), (.02,-.9,1.42)), (F(b), (.10,-4.05,1.50), (.01,-1.0,1.44))], 32, 4.0, 3.2)
def s02(a, b):   # it lands on him
    shell(); interior(); indoor(); man(OWN, 'm_gestic_listen_sad_01', -.10, -1.35, .18, a, 40, .10, .05, .012); man(LORD, 'm_idle_neutral_01', 1.05, .10, -.55, a, 20, .02, .0, .012); light('AREA', (-1.5,-3.7,2.3), 60, '#fff0de', 1.2, (-.1,-1.3,1.5))
    camera([(F(a), (.42,-3.75,1.56), (.02,-1.3,1.44)), (F(b), (.16,-2.95,1.58), (-.02,-1.3,1.50))], 34, 2.6, 2.1)
def s03(a, b):   # 12 lakh go into the water
    deskroom('#56707a', 8, 3.0); BB.table(1.9, 1.1); e, s = tank(); m = minicafe((0,.40,0), 0, .01); m.scale = (0,)*3; r = np.random.default_rng(4); B = []
    hits = [5.00, 5.16, 5.44, 5.60, 5.80, 5.98, 6.24, 6.42, 6.64, 6.80, 7.07, 7.18]; zf = .36
    for i, t in enumerate(hits):
        o = env.bundle((0,0,0), 0, None, 1.22); x0, y0 = ((i*7) % 5-2)*.105+r.normal(0,.01), r.uniform(-.075,.075); lay = i//4; xe, ye, ze = ((i % 4)-1.5)*.155+r.normal(0,.012), r.uniform(-.07,.07), .014+lay*.029; ph = r.uniform(0,6); f = F(t); rz = r.uniform(-.5,.5); tl = r.uniform(-.45,.45)
        for q in range(6): u = q/5; h = zf+.50*(1-u*u); o.location = (x0,y0,h); o.rotation_euler = (tl*.4*u, tl*u, rz); [o.keyframe_insert(p, frame=f-6*(1-u)) for p in ('location','rotation_euler')]
        n = 14; T = 44 if i < 8 else 52
        for q in range(1, n+1): u = q/n; k = 1-(1-u)**1.7; o.location = (x0+(xe-x0)*k+.022*math.sin(ph+u*7)*(1-u), y0+(ye-y0)*k, zf+(ze-zf)*k); o.rotation_euler = (tl*.4*(1-u)+.18*math.sin(ph+u*6)*(1-u), tl*(1-u)*math.cos(u*5), rz*(1-u*.6)); [o.keyframe_insert(p, frame=f+T*u) for p in ('location','rotation_euler')]
        J.linear(o); s0 = tuple(o.scale)
        for ff, v in ((f-7,0),(f-6,1)): o.scale = tuple(c*v for c in s0); o.keyframe_insert('scale', frame=ff)
        if i % 2 == 0: ripple(s, f, x0, y0, .010)
        for j in range(9):   # splash
            d = BB._orb((0,0,0), r.uniform(.004,.010), '#cfeef2', .35); an = r.uniform(0,6.28); v = r.uniform(.12,.45); vz = r.uniform(1.0,2.1); tt = 2*vz/9.8; s0 = tuple(d.scale)
            for q in range(6): u = tt*q/5; d.location = (max(-.33,min(.33,x0+v*math.cos(an)*u)), max(-.15,min(.15,y0+v*.5*math.sin(an)*u)), zf+vz*u-4.9*u*u); d.keyframe_insert('location', frame=f+u*30)
            J.linear(d)
            for ff, vv in ((f-1,0),(f,1),(f+tt*30,1),(f+tt*30+1,0)): d.scale = tuple(c*vv for c in s0); d.keyframe_insert('scale', frame=ff)
        for j in range(6):   # bubbles
            d = BB._orb((0,0,0), r.uniform(.003,.007), '#cfeef2', .35); f2 = f+6+j*3; x, y, z = xe+r.normal(0,.03), ye+r.normal(0,.03), r.uniform(.05,.2); s0 = tuple(d.scale)
            for q in range(5): u = q/4; d.location = (x+.008*math.sin(u*9+j), y, z+(zf-.01-z)*u); d.keyframe_insert('location', frame=f2+26*u)
            J.linear(d)
            for ff, vv in ((f2-1,0),(f2,1),(f2+26,1),(f2+27,0)): d.scale = tuple(c*vv for c in s0); d.keyframe_insert('scale', frame=ff)
    lamp(30); light('AREA', (.9,.7,.9), 14, '#bfe9f2', .7, (0,0,.2)); camera([(F(a), (-.34,-1.72,.66), (0,0,.29)), (F(b), (.10,-1.42,.50), (0,0,.23))], 34, 5.6, 1.5)
# ------------------------------------------------------------------ two years ago
SUN_ = dict(elev=30, az=214, strength=.10, dust=2, clouds=.6, sun_strength=4.4)
def s04(a, b):   # the unit on the main road is to let
    road(); shell(ceil=True, y0=YF); g = facade('raw', open_=.72); sky(**SUN_); man(LORD, 'm_gestic_presentation_left_01', .75, -3.35, -.45, a, 10, 0, -.2, -.10); man(OWN, 'm_gestic_listen_accept_01', -.55, -3.45, .45, a, 10, -.02, .1, -.10)
    t, h, c, bd = tempo((0,-7.1,-.21), 0, 2, flag='मालवाहतूक'); t0, t1, x0, x1 = 8.55, 10.45, -8.5, 10.5; key(t, 'location', [(F(t0), (x0,-7.1,-.21)), (F(t1), (x1,-7.1,-.21))]); J.linear(t)
    for w in h: key(w, 'rotation_euler', [(F(t0), (0,x0/.29,0)), (F(t1), (0,x1/.29,0))]); J.linear(w)
    light('AREA', (-2.6,-7.2,3), 130, '#ffe9cf', 2.4, (0,-3.2,1.2)); light('AREA', (0,.6,3.0), 26, '#ffe9cf', 1.6, (0,.6,0)); env.tree('neem1', (-9.2,-4.9,-.1), 6.0); camera([(F(a), (1.1,-12.2,1.55), (.05,YF,2.30)), (F(b), (.1,-10.3,1.55), (0,YF,2.12))], 31, 5.6, 7.6)
def s05(a, b):   # same frontage, now a cafe
    road(lit=.9); shell(y0=YF); interior(y0=YF, key_lights=False, lamps=1.0); light('AREA', (0,.2,3.0), 120, '#ffe0b8', 2.4, (0,.4,0)); g = facade('cafe'); sky(9, 232, .11, dust=2.2, clouds=.7, sun_strength=3.0, ccol='#ffd0ae'); n = g['neon'].data.materials[0]; inp = n.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for t, v in ((a,.05),(11.88,.05),(11.93,3.2),(11.99,.3),(12.05,4.4),(b,4.2)): inp.default_value = v; inp.keyframe_insert('default_value', frame=F(t))
    man(OWN, 'm_cheer_01', 0, -3.55, 0, 11.35, 0, z=-.10); BB.bulbs((-2.6,YF-1.05,3.2), (2.6,YF-1.05,3.2), 13, .22); light('AREA', (-2.6,-7.6,3), 190, '#ffe0c0', 2.4, (0,-3.4,1.3)); env.tree('neem1', (-9.2,-4.9,-.1), 6.0); camera([(F(a), (-.6,-10.6,1.55), (0,YF,2.16)), (F(b), (.15,-9.2,1.55), (0,YF,2.00))], 31, 5.6, 6.6)
def s06(a, b):   # 12 lakh turn the bare unit into a cafe
    shell(); G = interior(lamps=1.0); indoor(); r = np.random.default_rng(1)
    for i, e in enumerate(G['floor']):   # floor rolls out towards the camera
        for f, v in ((F(13.30+i*.055), 0), (F(13.42+i*.055), 1)): e.scale = (1,max(.001,v),max(.001,v)); e.keyframe_insert('scale', frame=f)
    for e, t in [(G['tile'],13.62)]+list(zip(G['sides'], (13.78,13.88))):
        for q in range(6): u = q/5; e.scale = (1,1,max(.001, 1-(1-u)**2)); e.keyframe_insert('scale', frame=F(t)+9*u)
        J.linear(e)
    for q, v in ((0,.9),(5,.25),(9,0)): G['ceil'].location = (0,(YB-6.2)/2,HT+v); G['ceil'].keyframe_insert('location', frame=F(13.95)+q)
    drop(G['counter'], 14.28, 1.2, .24); drop(G['shelves'][0], 14.50, .8); drop(G['shelves'][1], 14.62, .8); drop(G['case'], 14.76, .8); drop(G['machine'], 14.90, .9); drop(G['menu'], 15.05, .9)
    for i, e in enumerate(G['tables']): drop(e, 15.16+i*.10, 1.0)
    for i, e in enumerate(G['chairs']): drop(e, 15.30+i*.07, 1.0)
    for o in D().objects:   # plants, lamps and prints follow
        n = o.name.split('.')[0]
        if n in ('pot','pr') or (n.startswith('bush') and o.type == 'MESH' and o.parent is None): pop(o, 15.42+r.uniform(0,.2), .18, tuple(o.scale)[0])
        if n in ('cd','sh','bl') and o.parent is None:
            x = o.location.z
            for q, v in ((0,1.3),(5,.12),(8,0)): o.location.z = x+v; o.keyframe_insert('location', frame=F(15.12)+q)
    pop(G['sign'], 15.62, .2)
    for i, l in enumerate(G['lamps']):
        for ff, v in ((F(15.55)-1,0),(F(15.55+i*.05),0),(F(15.60+i*.05),30)): l.data.energy = v; l.data.keyframe_insert('energy', frame=ff)
    for o in D().objects:
        if o.type == 'LIGHT' and o.data.type == 'AREA':
            e0 = o.data.energy
            for ff, v in ((1,.62),(F(14.6),.62),(F(15.75),1.0)): o.data.energy = e0*v; o.data.keyframe_insert('energy', frame=ff)
    camera([(F(a), (.95,-5.75,1.75), (.05,.8,1.55)), (F(b), (-.10,-5.35,1.62), (.08,.8,1.58))], 28, 8, 5.6)
def cafepath(a, b): camera([(F(a), (-1.30,-3.95,1.38), (.25,1.0,1.55)), (F(b), (.10,-4.60,1.55), (.25,1.0,1.62))], 28, 5.6, 4.3)
def s07(a, b):
    shell(); interior(); indoor(); man(OWN, 'm_gestic_presentation_right_01', .35, -.05, .02, a, 8, z=.012); cafepath(a, b)
def s08(a, b):   # signs an 11-month sheet in a hurry
    deskroom(); bigtable(); s = sheet('short', (-.02,.04,.002), .05); slide(s, a-.05, 18.62, (-.75,-.15,0)); cup((-.42,.30,0), None, 1.4); rowkeys((.36,.22,0), -.6); Q = []
    for sx, sd, t0, t1 in ((-.140,2,19.10,19.62), (.128,5,20.92,21.36)): o, p = signature(s, sx, -.222, sd, s=1.0); draw(o, F(t0), F(t1)); Q.append((t0, t1, p))
    pn = pen(); R = Matrix.Rotation(.05, 4, 'Z'); W = lambda p: tuple(R@Vector(p)+Vector((-.02,.04,.004))); K = [(F(a), (.42,-.50,.26))]
    for t0, t1, p in Q:
        K += [(F(t0)-4, tuple(Vector(W(p[0]))+Vector((.02,-.02,.05))))]
        K += [(F(t0+(t1-t0)*i/(len(p)-1)), W(q)) for i, q in enumerate(p)]+[(F(t1)+5, tuple(Vector(W(p[-1]))+Vector((.04,-.03,.07))))]
    K += [(F(b), (.40,-.48,.20))]; key(pn, 'location', K); J.linear(pn)
    lamp(); camera([(F(a), (.16,-.98,1.22), (-.01,.05,.0)), (F(19.5), (.05,-.86,1.02), (-.01,.05,.0)), (F(b), (-.05,-.74,.86), (.0,-.01,.0))], 34, 5.6, 1.15)
def qmark(loc, s, t, col='#d3322a', parent=None):
    """white ? on a red disc lying on the sheet"""
    e = empty('q', loc, parent, (0,0,0)); cyl('qd', (0,0,0), (0,0,.006), s*.62, simple(col, .35, coat=.5, name='qm'), e, 40); label('?', s, (0,0,.0068), (0,0,0), '#ffffff', e); pop(e, t, .2); return e
def s09(a, b):   # the questions nobody wrote down
    deskroom(); bigtable(); s = sheet('short', (0,0,.002), .0); [signature(s, sx, -.222, sd) for sx, sd in ((-.140,2),(.128,5))]; cup((-.44,.32,0), None, 1.4); pn = pen(); pn.location = (.33,-.20,.007); pn.rotation_euler = (-PI/2+.045,0,.5)
    y = lambda px: PH/2-px/1650*PH
    for (py, x_, t) in ((572,.150,22.24),(744,.150,23.60)):   # question marks stand on the blank lines
        qmark((x_,y(py),.004), .049, t)
    x = label('काहीच लिहिलं नाही', .062, (0,-.055,.012), (0,0,.10), '#c8281e', s, border='#c8281e', bg='#f7f3e7', rough=.85, pad=(.45,.14)); J.popin(x, F(24.72), 3); st = stamper(); slam(st, .0, -.055, .016, 24.68)
    lamp(); camera([(F(a), (-.10,-.74,.76), (.03,.06,.0)), (F(23.3), (.06,-.56,.62), (.05,.055,.0)), (F(24.3), (.05,-.62,.68), (.03,.03,.0)), (F(b), (-.03,-.86,.88), (0,.0,.0))], 34, 5.6, 1.0)
# ------------------------------------------------------------------ two years of work
def crowd_in(a):
    seated('v10', -2.02, -.25, 1.45, F(a), 30); seated('f09', 1.02, -.25, 1.75, F(a), 60); seated('sachin', 2.08, -.45, -1.45, F(a), 10, 'm_sit_chair_idle_relaxed_01'); seated('w02', -.92, -.42, -1.75, F(a), 90, 'm_sit_chair_idle_relaxed_01')
def s10(a, b):
    shell(); interior(); indoor(); crowd_in(a); n = int((b-a)*30)+4; e, k, _ = walk(OWN, 'm_walk_neutral_01', (.30,.45,.012), -.06, F(a), n, 6, .52); tray(e, k, -.06, F(a)); look(k, -.06, .02, .12)
    man('v20', 'm_gestic_listen_relaxed_01', .95, .62, PI-.15, a, 20, z=.012); camera([(F(a), (.75,-4.6,1.42), (.10,.2,1.30)), (F(b), (-.30,-5.35,1.50), (.0,-.6,1.32))], 30, 5.0, 4.6)
def s11(a, b):   # evening crowd outside
    road(lit=1.0); shell(y0=YF); interior(y0=YF, key_lights=False); light('AREA', (0,.2,3.0), 130, '#ffe0b8', 2.4, (0,.4,0)); facade('cafe', doors=False); sky(4, 240, .11, dust=2.2, clouds=.7, sun_strength=1.6, ccol='#ffb890'); BB.bulbs((-2.6,YF-1.05,3.2), (2.6,YF-1.05,3.2), 13, .22); man(OWN, 'm_wave_01', .05, -2.95, 0, a, 6, z=-.10)
    n = int((b-a)*30)+4
    for w, c, x, y, q, o in (('v10','m_gestic_talk_excited_01',-1.55,-3.5,1.0,20),('f09','f_gestic_talk_neutral_01',-.80,-3.75,-1.0,30),('v20','m_gestic_talk_relaxed_01',1.05,-3.55,.9,40),('w02','m_gestic_laugh_low',1.80,-3.4,-1.0,20)): man(w, c, x, y, q, a, o, z=-.10)
    walk('sachin', 'm_walk_neutral_02', (-3.3,-4.6,-.10), 2.10, F(a), n, 4, .9); walk('v07', 'm_walk_stroll_01', (3.2,-4.5,-.10), -2.15, F(a), n, 10, .9); light('AREA', (-2.4,-8.2,3), 170, '#ffe0c0', 2.6, (0,-3.4,1.2)); camera([(F(a), (.6,-10.4,1.55), (0,YF,1.98)), (F(b), (-.1,-9.4,1.55), (0,YF,1.90))], 31, 5.6, 6.6)
# ------------------------------------------------------------------ the agreement ends
def s12(a, b):
    deskroom('#7a6f78', 7, 2.6); bigtable(); s = sheet('short', (0,0,.002), -.05); [signature(s, sx, -.222, sd) for sx, sd in ((-.140,2),(.128,5))]; m = label('मुदत संपली', .082, (0,.0,.006), (0,0,.18), '#c8281e', s, border='#c8281e', bg='#f7f3e7', rough=.85, pad=(.4,.12)); J.popin(m, F(32.26), 2); st = stamper(); slam(st, .0, .0, .010, 32.24, (.30,-.36,.34)); cup((-.42,.30,0), None, 1.4)
    lamp(); camera([(F(a), (.18,-.90,1.02), (0,.02,0)), (F(b), (.02,-.74,.82), (0,.01,0))], 34, 5.6, 1.05)
def s13(a, b):   # the rent doubles
    deskroom('#7a6f78', 7, 2.8); BB.table(1.9, 1.0); plate('आधीचं भाडं', (-.21,-.20,0), '#1f6b4a'); p2 = plate('नवं भाडं', (.21,-.20,0), '#c0392b'); r = np.random.default_rng(3)
    def st_(x, i): return env.bundle((x+r.normal(0,.002), .02+r.normal(0,.002), i*.0262), r.normal(0,.03), None, 1.18)
    for i in range(5): st_(-.21, i); drop(st_(.21, i), 33.40+i*.07, .40, .16)
    for i in range(5): drop(st_(.21, 5+i), 34.24+i*.075, .45, .16)
    x = label('×२', .13, (.21,-.03,.335), (PI/2,0,0), '#ff6a55', None, emit=.9); x.location = (.21,.02,.345); J.popin(x, F(34.62), 5)
    lamp(); camera([(F(a), (-.36,-1.62,.50), (-.03,0,.13)), (F(34.1), (-.05,-1.66,.47), (.0,0,.145)), (F(b), (.14,-1.66,.46), (.01,0,.185))], 33, 5.6, 1.68)
def s14(a, b):   # he says no
    shell(); interior(); indoor(); man(OWN, 'm_gestic_listen_deny_01', -.34, -1.30, .42, 36.42, 0, .02, .05, .012); man(LORD, 'm_idle_angry_01', .62, -.95, -.80, a, 20, .0, -.1, .012); camera([(F(a), (.35,-3.9,1.52), (.05,-1.1,1.42)), (F(b), (-.05,-3.35,1.54), (.02,-1.1,1.45))], 33, 3.2, 2.5)
def s15(a, b):   # out on the street with his boxes
    road(lit=.8); shell(y0=YF); interior(y0=YF, key_lights=False, lamps=0, es=.0); light('AREA', (0,.2,3.0), 18, '#dfe6f0', 2.4, (0,.4,0)); facade('cafe', lit=.0); sky(7, 236, .12, dust=2.4, clouds=.8, sun_strength=1.8, ccol='#d9c0b8'); n = int((b-a)*30)+4
    e, k, _ = carry_(OWN, 'm_walk_slow_01', (-.25,-3.35,-.10), -.06, F(a), n, 8); look(k, -.06, .20, 0); man(LORD, 'm_gestic_presentation_left_01', 1.25, -2.95, -.35, 38.1, 0, .02, -.3, -.10)
    carton((-1.75,-3.15,-.10), .2, 0); carton((-1.72,-3.14,.221), -.1, 1); chair((-2.35,-3.55,-.10), .7, None, '#23262a'); chair((2.35,-3.35,-.10), -.5, None, '#23262a'); light('AREA', (-2.4,-8.6,3), 190, '#eadfd8', 2.6, (0,-3.8,1.2)); env.tree('neem1', (-9.2,-4.9,-.1), 6.0)
    camera([(F(a), (.45,-8.9,1.45), (.05,YF,1.86)), (F(b), (-.05,-9.8,1.50), (.02,YF,1.95))], 31, 5.0, 5.6)
def carry_(who, clip, loc, rot, start, nf, phase, k=0, z=.98):
    e, a, o = walk(who, clip, loc, rot, start, nf, phase, .8); X, Y, Z = SZ[k]; cr, B = grip(e, a, rot, start, (0,-.13-Y/2,z), (X,Y,Z)); carton(tuple(B), 0, k, cr); return e, a, o
# ------------------------------------------------------------------ the real blow
NIGHT = dict(elev=3, az=262, strength=.055, dust=1.4, clouds=0, sun=False, tint='#6478b8')
def s16(a, b):   # two months later he walks past and stops
    road(lit=.9); sky(**NIGHT); man(OWN, 'm_gestic_listen_sad_01', 0, -8.2, PI-.0, a, 60, -.02, 0, -.21)
    glow = light('AREA', (.5,-4.9,2.0), 0, '#ffb870', 2.0, (0,-8.2,1.45))
    for t, v in ((a,16),(40.50,16),(40.60,230),(40.68,60),(40.78,300),(b,300)): glow.data.energy = v; glow.data.keyframe_insert('energy', frame=F(t))
    light('AREA', (-1.9,-7.2,2.6), 34, '#8fa8ff', 1.4, (0,-8.2,1.4)); r = np.random.default_rng(3)
    for i in range(34): BB._orb((r.uniform(-7,7), r.uniform(-24,-17), r.uniform(.2,5.5)), r.uniform(.07,.16), ('#ffb347','#ffd9a0','#ff7a5a','#9fc4ff')[i % 4], 5)
    camera([(F(a), (.55,-5.35,1.42), (.02,-8.2,1.22)), (F(b), (.14,-6.30,1.40), (0,-8.2,1.34))], 36, 2.4, 2.4)
def s17(a, b):   # over his shoulder: same unit, new name
    road(lit=.9); shell(y0=YF); interior('नवा कॅफे', '#ff6a8a', y0=YF, key_lights=False); light('AREA', (0,.2,3.0), 150, '#ffe0b8', 2.4, (0,.4,0)); facade('cafe', 'नवा कॅफे', '#ff6a8a', es=4.0, doors=False); sky(**NIGHT); BB.bulbs((-2.6,YF-1.05,3.2), (2.6,YF-1.05,3.2), 13, .22); man(OWN, 'm_idle_neutral_01', -.42, -7.3, PI-.06, a, 30, z=-.21)
    man('v10', 'm_gestic_talk_excited_01', 1.35, -3.45, .9, a, 20, z=-.10); man('v20', 'm_gestic_talk_relaxed_01', 2.05, -3.4, -1.0, a, 40, z=-.10); light('AREA', (1.6,-8.8,2.8), 26, '#9fb4ff', 1.4, (-.4,-7.3,1.2)); camera([(F(a), (.42,-10.4,1.62), (.05,YF,1.92)), (F(b), (.30,-10.1,1.62), (.05,YF,1.92))], 31, 4.0, 7.2)
def s18(a, b):   # the very same camera move as s07
    shell(); G = interior('नवा कॅफे', '#ff6a8a'); indoor(); crowd_in(a); cafepath(a, b)
def s19(a, b):   # the landlord's own son
    shell(); interior('नवा कॅफे', '#ff6a8a'); indoor(); J.garland(J.catenary((-1.45,1.02,1.02), (.35,1.02,1.02), .22, 14), None, .034); J.garland(J.catenary((.35,1.02,1.02), (2.15,1.02,1.02), .22, 14), None, .034)
    man(SON, 'm_cheer_01', -.30, -.55, .10, 46.75, 0, z=.012); man(LORD, 'm_claphands_01', .62, -.45, -.35, a, 20, z=.012); r = np.random.default_rng(4); cm = [simple(c, .5, name='cf%d' % i) for i, c in enumerate(('#ff5aa0','#ffb347','#5ab0ff','#ffffff','#d3202f'))]; me = []
    for m in cm: o = box('cf', (.030,.020,.001), (0,0,0), m, None, 0); me.append(o.data); D().objects.remove(o)
    for i in range(150):
        o = link(D().objects.new('cf', me[i % 5])); x0, y0, z0 = r.uniform(-1.8,2.0), r.uniform(-2.0,.4), r.uniform(2.3,4.9); vz = r.uniform(.8,1.3); w = r.uniform(-5,5,3); ph = r.uniform(0,6); t0 = 46.95
        for q in range(0, 60, 6): t = q/30; o.location = (x0+.10*math.sin(t*3+ph), y0+.06*math.cos(t*3+ph), max(.02, z0-vz*t)); o.rotation_euler = [ph+k*t for k in w]; o.keyframe_insert('location', frame=F(t0)+q); o.keyframe_insert('rotation_euler', frame=F(t0)+q)
        J.linear(o); s0 = 1
        for ff, v in ((F(t0)-1,0),(F(t0),1)): o.scale = (v,)*3; o.keyframe_insert('scale', frame=ff)
    camera([(F(a), (.70,-4.7,1.42), (.14,0,1.48)), (F(b), (.10,-4.0,1.46), (.14,0,1.50))], 31, 4.0, 3.8)
# ------------------------------------------------------------------ the lesson
def s20(a, b):   # money about to go into a rented place
    deskroom('#84919a', 5, 3.6); BB.table(1.9, 1.0); box('base', (.60,.40,.035), (.10,.06,.0175), WOOD('#8a5733', 4), None, .005); label('भाड्याची जागा', .050, (.10,-.1415,.0175), (PI/2,0,0), '#ffe2a8', None, 'Anek-700.ttf'); minicafe((.10,.08,.035), 0, 1.12); r = np.random.default_rng(6)
    for i in range(9): o = env.bundle((-.42+(i % 1)*.16+r.normal(0,.003), -.02+r.normal(0,.003), (i)*.0225), .12+r.normal(0,.05), None, 1.0); drop(o, 49.44+i*.075, .40, .16)
    e = empty('stp', (-.16,-.27,0)); cyl('pp', (0,0,0), (0,0,.20), .007, STEEL(), e, 14); o8 = [(.085*math.cos(PI/8+i*PI/4), .085*math.sin(PI/8+i*PI/4)) for i in range(8)]; h = empty('oh', (0,-.010,.245), e); prism('oc', [(x*1.07,z*1.07) for x, z in o8], -.004, .004, simple('#ffffff', .4, coat=.4, name='octw'), h, .002); prism('oc2', o8, -.0065, .0, simple('#c8281e', .35, coat=.5, name='octr'), h, .001); label('थांबा', .052, (0,-.0085,0), (PI/2,0,0), '#ffffff', h); cyl('ft', (0,0,0), (0,0,.012), .045, STEEL(), e, 28); drop(e, 50.36, .45, .18)
    lamp(); camera([(F(a), (.36,-1.95,.60), (-.06,0,.15)), (F(b), (-.08,-1.80,.54), (-.08,0,.155))], 33, 5.6, 1.85)
def s21(a, b):   # the proper agreement
    deskroom('#7f9488', 4, 3.8); bigtable(); s = sheet('full', (0,.02,.002), .03); slide(s, a-.05, 51.42, (.75,-.15,0)); cup((-.43,.32,0), None, 1.4)
    for sx, sd, t0, t1 in ((-.140,2,52.24,52.62), (.128,5,53.40,53.80)): o, p = signature(s, sx, -.222, sd); draw(o, F(t0), F(t1))
    m = label('पक्का करार', .078, (.03,-.075,.006), (0,0,.14), '#1d7a3c', s, border='#1d7a3c', bg='#f7f3e7', rough=.85, pad=(.45,.14)); J.popin(m, F(52.98), 2); st = stamper(); slam(st, .03, -.055, .010, 52.96); rowkeys((.37,.18,0), -.5)
    lamp(); camera([(F(a), (-.16,-.94,1.16), (.0,.05,0)), (F(52.2), (-.05,-.78,.86), (.02,.10,0)), (F(b), (.05,-.84,.96), (.0,.02,0))], 34, 5.6, 1.1)
def s22(a, b):   # an 11-month sheet cannot carry a business
    deskroom('#8a7f7a', 6, 3.2); BB.table(1.9, 1.0); o, k = paper_bridge(); W_ = WOOD('#8a5733', 4)
    for s in (-1, 1): box('blk', (.19,.36,.196), (s*.245,0,.098), W_, None, .008)
    m = minicafe((0,-.0,.2015), 0, .74); K = [(F(a),0,0),(F(54.95),.03,.0),(F(55.12),.10,.04),(F(55.38),.16,-.03),(F(55.50),.55,.16),(F(55.64),.98,.24),(F(55.74),.90,.20),(F(b),1.0,.24)]
    for f, v, th in K: k.value = v; k.keyframe_insert('value', frame=f); m.location = (.035*v,0,.2015-.112*v); m.rotation_euler = (0,th,0); m.keyframe_insert('location', frame=f); m.keyframe_insert('rotation_euler', frame=f)
    lamp(); camera([(F(a), (-.34,-1.32,.58), (0,0,.215)), (F(b), (.06,-1.14,.50), (.01,0,.185))], 34, 5.6, 1.25)
def s23(a, b):   # work stays with you, the ready business moves over
    deskroom('#8a7f7a', 6, 3.4); BB.table(1.9, 1.0); L_ = box('pdl', (.40,.44,.022), (-.265,.04,.011), WOOD('#a9713f', 4), None, .004); R_ = box('pdr', (.40,.44,.022), (.265,.04,.011), WOOD('#5b3520', 4), None, .004); plate('तुम्ही', (-.265,-.33,0), '#1f4d8c', size=.046); plate('मालक', (.265,-.33,0), '#a8281f', size=.046)
    m = minicafe((-.265,.07,.022), 0, .86); key(m, 'location', [(F(a), (-.265,.07,.022)), (F(57.74), (-.265,.07,.022)), (F(57.90), (-.235,.07,.075)), (F(58.36), (.20,.07,.085)), (F(58.54), (.265,.07,.022)), (F(b), (.265,.07,.022))]); key(m, 'rotation_euler', [(F(57.74), (0,0,0)), (F(58.05), (0,-.09,0)), (F(58.40), (0,.06,0)), (F(58.56), (0,0,0))])
    w = empty('mh', (-.265,-.125,.022)); box('w', (.27,.060,.070), (0,0,.035), simple('#e0a030', .35, coat=.4, name='mhb'), w, .010); label('मेहनत', .052, (0,-.0308,.036), (PI/2,0,0), '#3a2208', w); drop(w, 56.32, .40, .18); ky = rowkeys((.34,-.115,.024), -.3, 'गाळा')
    lamp(); camera([(F(a), (-.36,-1.66,.74), (-.12,0,.10)), (F(57.6), (-.16,-1.98,.78), (-.02,0,.10)), (F(58.6), (.08,-2.04,.76), (.0,0,.10)), (F(b), (.12,-2.02,.75), (.0,0,.10))], 34, 5.6, 2.0)
def s24(a, b):   # he watches from across the road
    road(lit=.9); shell(y0=YF); interior('नवा कॅफे', '#ff6a8a', y0=YF, key_lights=False); light('AREA', (0,.2,3.0), 150, '#ffe0b8', 2.4, (0,.4,0)); facade('cafe', 'नवा कॅफे', '#ff6a8a', es=4.0, doors=False, win=False); sky(**NIGHT); BB.bulbs((-2.6,YF-1.05,3.2), (2.6,YF-1.05,3.2), 13, .22); n = int((b-a)*30)+4
    man(SON, 'm_gestic_talk_cool', .60, -2.95, -.1, a, 30, z=-.10); man(LORD, 'm_gestic_laugh_low', -.35, -2.95, .2, a, 10, z=-.10); man('v10', 'm_gestic_talk_excited_01', 1.75, -3.45, .9, a, 20, z=-.10); man('v20', 'm_gestic_talk_relaxed_01', 2.35, -3.4, -1.0, a, 40, z=-.10); e, k, _ = walk(OWN, 'm_walk_slow_01', (-.75,-6.2,-.21), -.10, F(a), n, 6, .62); look(k, -.10, .24, 0)
    light('AREA', (-2.0,-10.6,2.6), 60, '#a9baff', 1.6, (-.6,-7.0,1.2)); camera([(F(a), (.25,-10.8,1.55), (.02,YF,2.30)), (F(b), (.05,-13.2,1.85), (.02,YF,2.85))], 30, 5.6, 8.0)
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

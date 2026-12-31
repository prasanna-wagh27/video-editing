"""one function per shot. scenes.py <shot> still out.png t[,t..] [w h spp] | render outdir w h spp [f0 f1 step]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from under import *
import json, inspect
ME = os.path.dirname(os.path.abspath(__file__)); S_ = json.load(open(ME+'/shots.json')); CUTS = S_['cuts']; WD = json.load(open(ME+'/../public/words.json'))
def tm(l, p, k=0): return [a for w, a, e, i in WD if i+1 == l and w.strip("'").startswith(p)][k]
FAST = {'s01','s03','s08','s20','s26','s27','s31','s33','s38'}      # every frame rendered
DAY = dict(rot=200, k=1.25, sun=(34, 128), e=6.2, col='#ffe9cc')
def HZ(L=11000, col='#a9bccb', s=.95, mx=.88):
    for m in D().materials:
        if m.name.startswith(('sgb','sge','sg','pic','cone')): m['fog'] = 1      # signs stay readable
    for o in D().objects:
        if o.name.startswith(('sb','se','sign')) and o.type == 'MESH' and max(o.dimensions) > 60: o.visible_shadow = False
    fog(L, col, s, 60, mx)
def day(**k): d = dict(DAY); d.update(k); hdri('day', **d)
def gold(**k): d = dict(rot=float(os.environ.get('ROT', 150)), k=1.6, sun=(18, 118), e=5.6, col='#ffd3a0'); d.update(k); hdri('gold', **d)
def sunset(th=15, k=1.0, e=5.0, tint=(1,.74,.50,1)):
    """towards the low sun; th = its direction in degrees from +x"""
    hdri('gold', 315-th, k, (15, 90-th), e, '#ffb676', 1.2); nt = C.scene.world.node_tree; bg = next(x for x in nt.nodes if x.type == 'BACKGROUND'); src = bg.inputs[0].links[0].from_socket; m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1; m.inputs[7].default_value = tint; nt.links.new(src, m.inputs[6]); nt.links.new(m.outputs[2], bg.inputs[0])
def face_cam_later(): C.scene['fc'] = 1
def far(e=60000): C.scene.camera.data.clip_end = e; C.scene.camera.data.clip_start = .3
# ------------------------------------------------------------------ 1: the bridge builds itself across the sea
C0 = ((-338,-84,72), (330,18,-46)); NSEG = 128
def drop_in(o, t, dz, d=.42):
    p = tuple(o.location); keys(o, 'location', [(t, (p[0],p[1],p[2]+dz)), (t+d, p)])
    if dz > 0: keys(o, 'location', [(t+d+.07, (p[0],p[1],p[2]+.9)), (t+d+.15, p)])
def world(t, trees=1.0, city=True, hills=True, chop=1.0, land=True, **k):
    sea(t, chop=chop, z=.32 if land else 0.0, **k)
    if land: coast(trees, city)
    if hills: far_hills()
def ramp_road(x0=-1500): clone(('rampd',), lambda: ramp_build(x0))
def ramp_build(x0):
    e = empty('ramp', (0,0,0)); L = 50.0
    for i in range(int(-x0/L)): pass
    return e
def built(ts, t0, t1, p=.42):
    """segment i lands at ts(i)"""
    for i in range(-12, NSEG):
        x = i*50.0; far_ = i > 40; d = clone(('seg', 0.0, not far_), seg_build(50, not far_, 0.0), (x,0,DZ)); q = clone(('pier', DZ), pier_build(DZ), (x,0,0)); t = ts(i)
        if t is None: continue
        vis(d, [(t0-9, False), (t, True)]); drop_in(d, t, 70 if i < 30 else 120); vis(q, [(t0-9, False), (t-.38, True)]); drop_in(q, t-.38, -17, .32)
        if i < 16: [dust((x+ox,oy,1.5), t-.36, 11, 4, '#e6ecec', .9, i*3+int(ox)+9, .65, .55) for ox, oy in ((0,-BY-4),(0,BY+4))]
def s01(a, b):   # hook: from the air, the road shoots out over open sea
    day(); world((a, b)); n0 = 6; T0_, T1 = a+.10, tm(1,'सरळ')+.25; built(lambda i: None if i < n0 else T0_+(T1-T0_)*((i-n0)/(NSEG-n0))**.62, a, b); boats01(a, b)
    sign([('शिवडी',1.0,WHITE)], 92, (210,70,70), -1.2, AMBER, t=tm(1,'शिवडीपासून')-.1, out=tm(1,'न्हावा')-.25); sign([('न्हावा-शेवा',1.0,WHITE)], 760, (5200,-300,430), -PI/2, AMBER, t=tm(1,'न्हावा')-.1)
    face_cam_later(); HZ(); cam([(a, *C0), (a+(b-a)*.45, (-120,-105,80), (620,8,-10)), (b, (640,-96,70), (1750,8,0))], 26, 16); far()
def br(x0, x1, near=(-300, 1500), on=0.0, z=DZ, piers=True):
    for x in np.arange(x0, x1-.1, 50):
        n = near[0] <= x < near[1]; clone(('seg', on, n), seg_build(50, n, on), (x,0,z))
        if piers: clone(('pier', z), pier_build(z), (x,0,0))
def fly(ks, lens=26, f=16): face_cam_later(); cam(ks, lens, f); far()
def ride(p, v, a, b): return tuple(p[i]+v[i]*(b-a) for i in range(3))
CB = YF
def chase(a, b, v, K, lens=25):
    """camera that keeps pace with a car: K = [(u, pos, target)] relative to a point moving at v along +x; dense keys, so easing never runs it into the car"""
    g = lambda i, u: tuple(np.array(K[i][1])*(1-u)+np.array(K[i+1][1])*u)+tuple(np.array(K[i][2])*(1-u)+np.array(K[i+1][2])*u); Q = []
    for t in np.arange(a, b+.15, .1):
        u = min(1, (t-a)/(b-a)); i = max(j for j in range(len(K)-1) if K[j][0] <= u); w = float(ss(u, K[i][0], K[i+1][0])); q = g(i, w); d = v*(t-a); Q.append((t, (q[0]+d,q[1],q[2]), (q[3]+d,q[4],q[5])))
    fly(Q, lens)
def s02(a, b):   # 22 km
    day(sun=(34,215)); world((a, b), land=False); br(-700, 7600, (-200, 1500)); flow_cars(26, a, b, (0, 900), 28, seed=2); boat((420,150,0), .3, a, b, 4, 1, 1); boat((900,420,0), 2.6, a, b, 4, 1, 2)
    sign([('२२ किमी',1.0,AMBER)], 330, (1150,-60,175), -PI/2-.42, AMBER, t=tm(1,'बावीस')-.05); HZ(); fly([(a, (120,120,46), (760,-30,38)), (b, (330,190,84), (1000,-40,38))], 28)
def s03(a, b):   # cars at 100
    day(); sea((a, b)); far_hills(3800); br(-300, 3400, (-100, 700)); v = 30; c = drive('#c8281c', 'suv', a, b, 0, 1, v); flow_cars(26, a, b, (60, 520), 28, seed=5, clear=(-40, 45, 1)); drive('#e9ebec', 'sedan', a, b, 24, 2, 27); drive('#2f4d74', 'hatch', a, b, 40, 0, 33)
    sign([('१००',1.0,WHITE),('किमी/तास',.40,AMBER)], 2.5, (0,0,3.3), -PI/2, AMBER, c[0], t=tm(1,'शंभरच्या')-.1); HZ(); y = LN[1][1]; chase(a, b, v, [(0, (-13,y+3.0,DZ+1.3), (14,y,DZ+2.1)), (1, (-11,y-1.6,DZ+1.9), (20,y+.6,DZ+2.3))], 24)
def s04(a, b):   # below the sea there is only mud
    day(); strata((a, b)); boat((-16,14,0), .15, a, b, 2.5, 1.2, 1); t0 = tm(2,'खोलवर'); o = boulders([(0,0,0)], [3.4], rockm('#8d857a', '#4d463e'), 5)[0]; keys(o, 'location', [(t0-.55, (9,YF-1.2,13)), (t0-.3, (9,YF-1.2,8)), (t0, (9,YF-1.2,-1)), (t0+.45, (9,YF-1.2,-9)), (t0+1.0, (9,YF-1.2,-17)), (b+.1, (9,YF-1.2,-24))]); keys(o, 'rotation_euler', [(t0-.6, (0,0,0)), (b, (.5,1.6,.3))])
    dust((9,YF,.3), t0, 4, 6, '#e9efee', .8, 3, .8, 1.3); dust((9,YF-1.5,-9), t0+.45, 4.0, 5, '#7d7365', 1.1, 4, .5, .5); sign([('मऊ चिखल',1.0,WHITE)], 12.5, (-5,YF-3,-22.5), 0, AMBER, t=tm(2,'मऊ')-.05); sign([('समुद्र',1.0,WHITE)], 8.5, (-9,YF-2,-4.6), 0, '#4fb4e6', t=a+.5); HZ()
    fly([(a, (-6,-74,34), (0,0,5)), (a+1.2, (-2,-62,2), (0,0,-9)), (b, (0,-56,-13), (0,0,-17))], 26)
def s05(a, b):   # short piers sink
    day(); strata((a, b)); S, P_ = bay(-100, 4); t0 = tm(2,'वजनाने')-.1; t1 = tm(2,'खचेल')+.25; D_ = (2.5, 7, 10.5, 6, 2); G = [pile_group(-19, .3) for _ in range(5)]
    for i in range(5):
        x = -100+i*50; G[i].location = (x,0,0)
        for e in (P_[i], G[i]): keys(e, 'location', [(t0, tuple(e.location)), (t0+(t1-t0)*.5, (x,e.location[1],-D_[i]*.35)), (t1, (x,e.location[1],-D_[i]))]); keys(e, 'rotation_euler', [(t0, (0,0,0)), (t1, (.0,(.03,.07,-.04,-.09,0)[i],0))])
        dust((x,YF-1.2,-8.6), t0+.5, 5, 5, '#7d7365', 1.6, i+3, .6, .9)
    for i, e in enumerate(S):
        q = lambda k: [(t0+(t1-t0)*u, math.atan2((D_[i+1]-D_[i])*w, 50), -D_[i]*w) for u, w in ((0,0),(.5,.35),(1,1))]; [(keys(e, 'rotation_euler', [(t, (0,r,0))]), keys(e, 'location', [(t, (-100+i*50,BY,DZ+z))])) for t, r, z in q(0)]
    HZ(); fly([(a, (-30,-104,6), (-4,0,-3)), (b, (0,-92,1), (0,0,-6))], 24)
def s06(a, b):   # long piles down to the black rock
    day(); strata((a, b), md=36); t1 = tm(2,'लागतात')+.1; G = []
    for i, x in enumerate((-15, 0, 15)):
        e = pile_group(-42.5, 3, 1.15); G.append(e); e.location = (x,0,43); n = 9; t0 = a+.25+i*.12; k = [(t0, (x,0,43))]
        for j in range(n): t = t0+(t1-t0)*(j+1)/n; z = 43*(1-((j+1)/n)**.8); k += [(t-.16, (x,0,k[-1][1][2])), (t, (x,0,z))]
        keys(e, 'location', k); [dust((x+dx,YF-1.2,-9), a+1.2+i*.15, 3.0, 4, '#7d7365', 1.6, i+5, .6, .7) for dx in (-2.4,2.4)]; [dust((x+dx,YF-1.2,-36), t0+(t1-t0)*q, 2.0, 4, '#8b8580', 1.1, i+7, .75, .4) for dx in (-2.4,2.4) for q in (.80,.92,1.0)]
    sign([('काळा बेसाल्ट दगड',1.0,WHITE)], 16, (0,YF-3,-46.6), 0, AMBER, t=tm(2,'काळ्या')-.05); HZ(); fly([(a, (-10,-62,10), (0,0,2)), (tm(2,'घट्ट'), (-4,-50,-34), (0,0,-39)), (b, (6,-40,-41), (0,0,-45.5))], 26)
MF = (150, -110)
def shore(t, birds=True, k=1.0, seed=3, near=(8, 60)):
    """tidal flat at Sewri seen towards Mumbai, bridge on the right"""
    sea(t, chop=.12); coast(1.0, True); z = mudflat(90, c=MF); r = np.random.default_rng(seed); br(-1200, 700, (-300, 400)); return z, r
def flat_birds(z, r, n=1500, c=(172,-122), R=(8,70), away=(203,-142), gap=5):
    x, y = [], []; q = r.normal(0, 1, (n*3, 2)); X = c[0]+q[:, 0]*30; Y = c[1]+q[:, 1]*20; k = (np.hypot(X-away[0], Y-away[1]) > gap)&(Y < -24)&(nz(X, Y, 18, 3, 4) > -.35)&(np.abs(X-MF[0]) < 88)&(np.abs(Y-MF[1]) < 86); return np.stack([X[k], Y[k], z(X[k], Y[k])-.03], 1)[:n]
def s07(a, b):   # flamingos
    gold(rot=20, k=1.15, sun=(26,205), e=6.0); z, r = shore((a, b)); P = flat_birds(z, r); flock(P); [flying((60+i*7+r.uniform(-4, 4),-70-(i%5)*9,20+r.uniform(-3, 5)), (120+i*8+r.uniform(-4, 4),-96-(i%5)*8,11+r.uniform(-2, 5)), a-.4, b+.3, 2.2, i*1.3) for i in range(16)]
    HZ(5200, '#cbb9a6', .95, .85); face_cam_later(); fly([(a, (218,-158,9.5), (140,-94,-2.5)), (b, (207,-148,4.2), (138,-96,1.0))], 32, 8)
def s08(a, b):   # hammering scares them away
    gold(rot=20, k=1.15, sun=(26,205), e=6.0); z, r = shore((a, b)); P = flat_birds(z, r, 130, (182,-128), away=(207,-151), gap=6); t0 = tm(2,'ते')-.55; p = platform(); p.location = (96,-46,-2.0); p.scale = (.8,)*3; h = box('hm', (2.0,2.0,4.5), (0,0,0), pbrm('rusty_metal_02', 4, '#d9a441', 1, .2, .02, .9, 1.1)); cyl('hp', (97,-52,-3), (97,-52,17), .9, steel_mat('#6d7a80', .35)); hz = 5
    for j in range(5): t = a-.1+j*.5; keys(h, 'location', [(t, (97,-52,24.5)), (t+.12, (97,-52,19.6)), (t+.45, (97,-52,24.5))]); rings((97,-53.5,17), t+.12, t+.13, 62, 1, RED, (PI/2,0,.75), .014)
    for i, q in enumerate(P): t = t0+r.uniform(0, .55)+np.hypot(q[0]-97, q[1]+52)*.004; e = clone(('bird','up'), bird_build('up'), tuple(q), r.uniform(0, 6.28)); vis(e, [(a-9, True), (t, False)]); f = flying(tuple(q+np.array([0,0,1.0])), (q[0]+r.uniform(26, 60),q[1]-r.uniform(6, 40),q[2]+r.uniform(14, 34)), t, t+2.4, 3.2, i, 1.0); vis(f, [(a-9, False), (t, True)])
    HZ(5200, '#cbb9a6', .95, .85); fly([(a, (206,-150,2.6), (112,-66,9)), (b, (208,-152,3.4), (118,-70,13))], 27, 8)
def rig(a, b, z0, z1, spin_=1.1, X=0):
    """casing, bit, open drill pipe with cuttings rising, water in the hole"""
    e = empty('rg', (X,YF,z0)); bit = drillbit(e); keys(e, 'location', [(a, (X,YF,z0)), (b, (X,YF,z1))], True); keys(bit, 'rotation_euler', [(a, (0,0,0)), (b, (0,0,-2*PI*spin_*(b-a)))], True)
    S = steel_mat('#a3a9aa', .2); half_tube(.36, 1.6, 62, S, e, .1, PI-.1, 20, .06); K = simple('#2b2d30', .45, .8, name='bitk'); [half_tube(.42, z, z+.25, K, e, .1, PI-.1, 20, .12) for z in np.arange(5, 60, 6)]; c = half_tube(1.62, -MD-1.5, 4.6, steel_mat('#8a6f4c', .8), th=.09); c.location = (X,YF,0)
    slurry(z1+.4, 6, a-3, b, 130, .20, X, YF-.02, 2, 8.0, .13); slurry(z1+.1, z1+1.0, a-1, b, 40, 1.2, X, YF, 5, 2.2, .10)
def s09(a, b):   # reverse circulation drilling under water
    day(); strata((a, b), bore=(0, 1.75, -43.4)); platform(); rig(a, b, -42.2, -43.2); HZ(); fly([(a, (-26,-58,18), (0,0,6)), (a+1.9, (-13,-36,-6), (0,0,-8)), (a+3.5, (-5,-17,-36), (0,YF,-38.5)), (b, (-2.5,-13.5,-39), (0,YF,-40))], 27)
def s10(a, b):   # RCD close up
    day(k=1.7); strata((a, b), bore=(0, 1.75, -43.4)); rig(a, b, -43.0, -43.25); light('AREA', (-5,-14,-36), 2600, '#fff0d8', 3, (0,YF,-41)); HZ(); fly([(a, (3.0,-12.6,-40.2), (-.9,YF,-43.2)), (b, (-2.4,-12.0,-41.0), (-.9,YF,-43.4))], 27, 5.6)
def lone(x0, x1, step=50, skip=95):
    for x in np.arange(x0, x1+1, step):
        if abs(x) > skip: clone(('pier', DZ), pier_build(DZ), (x,0,0))
def s11(a, b):   # the ship lane to the port
    day(); sea((a, b)); far_hills(4200, y_=9000); lone(-700, 2600); [clone(('seg', 0.0, False), seg_build(50, False, 0.0), (x,0,DZ)) for x in np.arange(-700, -350, 50)]; ship(a, b, (0,-190,0), PI/2, 17); ship(a, b, (30,700,0), PI/2, 8, hull='#5a2a24', seed=5); boat((-160,-120,0), .9, a, b, 4, 1, 1)
    sign([('JNPT बंदर',1.0,WHITE)], 330, (150,1020,140), -.2, AMBER, t=tm(3,'JNPT')-.1); HZ(); fly([(a, (-190,-400,62), (30,40,12)), (b, (-135,-440,100), (10,60,10))], 26)
def s12(a, b):   # piers every 50 m: collision
    day(); sea((a, b)); far_hills(4200); th = tm(3,'आदळतील')-.12; v = 13; br(-700, 2600, (-300, 500), piers=True); hit = [clone(('seg', 0.0, True), seg_build(50, True, 0.0), (x,0,DZ+.05)) for x in (0,)]
    [setattr(o, 'hide_render', True) for e in list(D().objects) if e.name.startswith('cl') and e not in hit and abs(e.location[0]) < .1 and abs(e.location[2]-DZ) < .02 for o in e.children_recursive]; keys(hit[0], 'location', [(th, (0,0,DZ+.05)), (th+.3, (0,1.8,DZ-1.0)), (b+.2, (0,2.6,DZ-3.4))]); keys(hit[0], 'rotation_euler', [(th, (0,0,0)), (b+.2, (.10,.05,.03))])
    e = ship(a, th, (25,-105-v*(th-a),0), PI/2, v); keys(e, 'location', [(b+.3, (25,-101,0))]); [dust((x,-15,z), th, 6, 7, '#d8d6cf', 1.3, x+4, .8, .9) for x, z in ((18,11),(30,12),(25,8))]
    dim((0,-17.5,16), (50,-17.5,16), '५० मीटर', tm(3,'पन्नास')-.1, w=26, th=.4, dz=9, tick=3); HZ(); fly([(a, (-66,-128,46), (34,-30,8)), (b, (-52,-104,30), (30,-14,9))], 26)
def s13(a, b):   # 180 m clear
    day(); sea((a, b)); far_hills(4200); nav(girder=False); ship(a, b, (0,-20,0), PI/2, 15); t = tm(3,'१८०'); dim((-88,-22,33), (88,-22,33), '१८० मीटर', t-.25, w=92, th=.9, dz=20, tick=7); HZ(); fly([(a, (-70,-330,70), (0,0,18)), (b, (-20,-300,52), (0,0,20))], 26)
def s14(a, b):   # two football pitches
    day(); sea((a, b), chop=.7); far_hills(4200); nav(girder=False); t = tm(3,'दोन',2)-.15 if len([1 for w in WD if w[3] == 2 and w[0].startswith('दोन')]) > 2 else tm(3,'दोन',1)-.15
    for i, x in enumerate((-45, 45)): e = clone(('pitch',), pitch(), (x,0,3)); keys(e, 'location', [(t+i*.3, (x,0,75)), (t+i*.3+.42, (x,0,3)), (t+i*.3+.5, (x,0,4.2)), (t+i*.3+.6, (x,0,3))]); vis(e, [(a-9, False), (t+i*.3, True)])
    HZ(); fly([(a, (-30,-235,130), (0,0,8)), (b, (6,-215,150), (0,0,4))], 26)
def s15(a, b):   # a concrete span that long bends under its own weight
    day(); sea((a, b)); far_hills(4200); nav(girder=False); sag_span(tm(3,'तर',2)-.1, tm(3,'पडेल')+.25, 15); HZ(); fly([(a, (-110,-262,66), (0,0,22)), (b, (-50,-248,30), (0,0,19))], 26)
def barge(L=120, W=34):
    e = empty('bg', (0,0,0)); box('b', (L,W,4.4), (0,0,1.2), pbrm('rusty_metal_02', 6, '#5b6a72', 1, .3, .02, .8, 1.0), e, .3); box('d', (L-1,W-1,.1), (0,0,3.45), pbrm('rusty_metal_02', 9, '#8d8a80', 1, .3, .02, .5, .9), e, 0); [box('s', (3,W-6,2.6), (x,0,4.7), steel_mat('#c98d2b', .3), e, .1) for x in (-44,-15,15,44)]; foam_ring(0, 0, L/2, W/2, 2, e, .6); return e
def s16(a, b):   # steel span is lifted in
    day(); sea((a, b)); far_hills(4200); nav(girder=False); g = clone(('navg0',), lambda: nav_girder(178, top=True), (0,0,14)); t0, t1 = a+.5, tm(3,'पट्ट्या')+.2; keys(g, 'location', [(t0, (0,0,13.6)), (t0+(t1-t0)*.8, (0,0,NZ-2.0)), (t1, (0,0,NZ))]); clone(('barge',), barge)
    Y = pbrm('rusty_metal_02', 4, '#d9a441', 1, .2, .02, .9, 1.1); M = simple('#1c1e20', .5, .6, name='cbl')
    for s in (-1,1):
        for q in (-1,1): box('gt', (17,2.2,2.6), (s*88,q*BY,NZ+3.0), Y, None, .1); [box('gl', (1.0,2.0,2.0), (s*x,q*BY,NZ+1), Y, None, .05) for x in (93.5,96)]; box('jk', (1.8,2.0,2.4), (s*82,q*BY,NZ+5.2), Y, None, .1); c = cyl('cb', (s*82,q*BY,0), (s*82,q*BY,1), .22, M, None, 8, 0); c.location = (0,0,0); c.parent = None; c.matrix_world = c.matrix_world; o = empty('cbh', (s*82,q*BY,NZ+4)); D().objects.remove(c); c = cyl('cb', (0,0,-1), (0,0,0), .22, M, o, 8, 0); keys(o, 'scale', [(t0, (1,1,NZ+4-13.6)), (t0+(t1-t0)*.8, (1,1,6)), (t1, (1,1,4))])
    sign([('स्टील',1.0,WHITE)], 46, (0,-26,NZ+24), 0, '#8fc7e8', t=tm(3,'स्टीलच्या')-.1); HZ(); fly([(a, (-150,-190,26), (-5,0,17)), (b, (-70,-235,58), (0,0,26))], 26)
def s17(a, b):   # orthotropic steel deck
    day(k=1.9, sun=(30,205), e=5.0); sea((a, b), z=-31); far_hills(4200); light('AREA', (-7,-9,-7), 1500, '#fff0d8', 5, (0,3,-.5)); osd((a-.6, a+.15, a+.65, a+1.2)); HZ(); fly([(a, (-7.4,-7.8,-4.6), (0,3.5,-.6)), (b, (-5.2,-8.8,-3.6), (0,3.0,-.7))], 27, 8)
def s18(a, b):   # the research centre next to the bridge
    day(sun=(36,200)); sea((a, b)); br(-1500, 2600, (-300, 500)); barc(620, 120); flow_cars(20, a, b, (-100, 300), 27, seed=6); sign([('BARC',1.0,WHITE)], 130, (120,740,120), -.14, AMBER, t=tm(4,'BARC')-.12); HZ(); fly([(a, (-120,-150,60), (90,380,8)), (tm(4,'पण'), (-70,-110,55), (105,420,14)), (b, (30,215,44), (120,770,30))], 27)
def phone(cam_, t):
    """phone held up to the window: thin frame, viewfinder marks, shutter"""
    e = empty('ph', (0,0,0), cam_); K = simple('#111417', .25, .3, coat=.6, name='phb'); w, h, y = .150, .262, -.62; P_ = lambda x, z, sx, sz, m, n='pp': box(n, (sx,sz,.008), (x,z,y), m, e, .001)
    [P_(s*(w/2+.006), 0, .012, h+.024, K) for s in (-1,1)]; [P_(0, s*(h/2+.006), w+.024, .012, K) for s in (-1,1)]; W_ = glow('#ffffff', 1.6); A_ = glow(AMBER, 2.2)
    for sx in (-1,1):
        for sz in (-1,1): P_(sx*.046-sx*.008, sz*.055+.02, .016, .0014, A_); P_(sx*.046, sz*.055-sz*.008+.02, .0014, .016, A_)
    P_(0, -h/2+.020, w, .040, simple('#0b0d0f', .4, name='phk')); o = cyl('sh', (0,-h/2+.020,y+.004), (0,-h/2+.020,y+.007), .013, W_, e, 28, 0); keys(o, 'scale', [(t-.08, (1,1,1)), (t, (.8,.8,.8)), (t+.12, (1,1,1))]); f = P_(0, .012, w, h-.03, pmat(('flash',), lambda: quiet((lambda n: (n.p(Base_Color=(0,0,0,1), Emission_Color=(1,1,1,1), Emission_Strength=1.2, Alpha=.75), n.m)[1])(N('phonefl'))))); vis(f, [(t-9, False), (t, True), (t+.07, False)]); return e
def s19(a, b):   # a photo from a moving car
    day(sun=(36,200)); sea((a, b)); br(-600, 1200, (-300, 700)); v = 15; barc(420, 40); HZ(); o = 40-v*(b-a)/2; face_cam_later(); cam([(a, (o,12.0,DZ+2.1), (o+22,440,DZ+22)), (b, (o+v*(b-a),12.0,DZ+2.05), (o+v*(b-a)+18,440,DZ+22))], 30, 16); far(); C.scene.camera.data.clip_start = .05; phone(C.scene.camera, tm(4,'फोटो')+.05); s = simple('#15171a', .5, name='cdoor', bump=.05); c = C.scene.camera
    for p, q in (((0,-.60,-.75),(.9,.24,.05)),((-.40,0,-.75),(.10,1.5,.05)),((0,.66,-.75),(.9,.16,.05))): box('wf', q, p, s, c, .01)
def s20(a, b):   # traffic noise
    gold(rot=20, k=1.15, sun=(26,205), e=6.0); z, r = shore((a, b)); P = flat_birds(z, r, 110, (164,-84), gap=6, away=(186,-105)); t0 = tm(4,'फ्लेमिंगो')-.35; flow_cars(22, a, b, (40, 160), 24, seed=4, trucks=0)
    for x in (70, 105, 135): rings((x,-17,DZ+1), a+.1+x*.002, t0+1.2, 40, 4, RED, (PI/2,0,.35), .016, .55)
    for i, q in enumerate(P): t = t0+r.uniform(0, .5); e = clone(('bird','up'), bird_build('up'), tuple(q), r.uniform(0, 6.28)); vis(e, [(a-9, True), (t, False)]); f = flying(tuple(q+np.array([0,0,1.0])), (q[0]+r.uniform(10, 50),q[1]-r.uniform(10, 40),q[2]+r.uniform(10, 24)), t, t+2.2, 3.2, i, 1.0); vis(f, [(a-9, False), (t, True)])
    HZ(5200, '#cbb9a6', .95, .85); fly([(a, (186,-106,2.4), (112,-24,10)), (b, (184,-105,3.0), (112,-24,12))], 25, 8)
def lampset(X, wide, e=1.0, ys=(-1,1), cone=True):
    for x in X:
        for s in ys:
            y = s*(BY+BW/2-.3); p = (x, y-s*2.4, DZ+10.2)
            if wide: lamp_spot(p, (x, y+s*7, 0), 52000*e, 110, '#ffe2b0', .6); cone and s < 0 and beam(p, (x, y-6, .2), 15, a=.034)
            else: lamp_spot(p, (x, y-s*6.0, DZ), 15000*e, 78, '#ffe2b0', .5); cone and beam(p, (x, y-s*5.4, DZ+.1), 6.4, a=.03)
def s21(a, b):   # bright lamps spill into the water
    night(.12); strata((a, b), night=True, chop=.5); bay(-100, 4, on=1.0); lampset((-37.5,-12.5,12.5,37.5), True); fishes(a, b, 60, (-22,22), (-6.2,-1.6)); [setattr(light('AREA', (x,-16,2), 1500, '#ffe2b0', 9, (x,YF,-8)), 'visible_glossy', False) for x in (-14,14)]; HZ(9000, '#101a2c', .6, .8); fly([(a, (-14,-50,14), (0,0,7)), (a+1.4, (-6,-36,1), (0,0,0)), (b, (0,-29,-3), (0,0,-3.5))], 26)
def s22(a, b):   # six kilometres of barriers
    day(sun=(36,200)); sea((a, b)); br(-600, 6400, (-200, 700)); barc(620, 700); t0, t1 = tm(4,'दोन्ही')-.3, tm(4,'लावल्या')+.1; barriers(-400, 5600, lambda i: t0+(t1-t0)*(i/120)**.6); flow_cars(24, a, b, (0, 420), 27, seed=8); sign([('६ किमी',1.0,AMBER)], 150, (640,20,105), -PI/2+.42, AMBER, t=tm(4,'सहा')-.05); HZ(); fly([(a, (-60,-62,54), (260,10,15)), (b, (80,-46,38), (330,10,16))], 26)
def s23(a, b):   # they stop sound and hide the view
    day(sun=(36,200)); sea((a, b)); br(-600, 1500, (-200, 700)); barc(300, 420); barriers(-400, 1400); v = 9; [drive(c, k, a, b, x, l, v) for c, k, x, l in (('#c8281c','suv',12,2),('#e9ebec','hatch',26,1),('#2f4d74','sedan',44,2),('#d8b13a','suv',62,0))]
    for x in (16, 48): rings((x+4,14.9,DZ+1.6), a+.1, tm(4,'थांबवतात')+.6, 3.4, 3, RED, (PI/2,0,0), .06, .5)
    HZ(); fly([(a, (-9,-1,DZ+11.5), (74,56,DZ-1)), (tm(4,'आणि',1), (-4,0,DZ+9.0), (76,58,DZ+1)), (b, (5,3,DZ+1.8), (68,44,DZ+4.6))], 25)
def s24(a, b):   # noise and vision barriers
    day(sun=(30,150)); sea((a, b)); far_hills(4200); br(-600, 2600, (-200, 700)); barriers(-400, 2500); flow_cars(10, a, b, (0, 200), 26, seed=9); HZ(); fly([(a, (-6,-34,DZ+3.4), (32,-15,DZ+1.6)), (b, (6,-31,DZ+5.4), (44,-15,DZ+1.4))], 26)
def s25(a, b):   # light on the road only
    night(.34); sea((a, b), c='#16303c', c2='#1c3a40', chop=.6); br(-400, 3000, (-400, 1200), on=1.0); barriers(-400, 2900); flow_cars(26, a, b, (0, 420), 25, seed=11, lamp=1.0); 
    for s in (-1,1):
        for x0, L in ((-250,500),(250,500),(750,500),(1250,500),(1750,500)): o = light('AREA', (x0+L/2,s*BY,DZ+8.5), 90000, '#ffdca4', 1); o.data.shape = 'RECTANGLE'; o.data.size = L; o.data.size_y = 3.0; o.data.spread = math.radians(70); o.rotation_euler = (0,0,0)
    [beam((x, s*(BY+BW/2-2.7), DZ+10.2), (x, s*(BY+1), DZ+.1), 6, a=.016) for x in np.arange(-87.5, 420, 25) for s in (-1,1)]; HZ(3600, '#121c2e', .7, .9); fly([(a, (-40,-52,40), (120,4,12)), (b, (70,-74,58), (230,4,8))], 26)
def s26(a, b):   # salt water eats steel
    day(k=1.0, sun=(28,215), e=4.6); sea((a, b), z=-3.4, chop=.9); far_hills(4200); m = rusting(tm(5,'लोखंड')-.5, tm(5,'गंजून')+.35); ibeam(m, 26); r = np.random.default_rng(4)
    for i in range(6): dust((r.uniform(-4, 4),-1.6,-2.9), a+.2+i*.55, 1.7, 5, '#e8eeee', 1.0, i+3, .55, 2.0); spray((r.uniform(-3, 3),-1.4,-3), a+.15+i*.55, a+.5+i*.55, 60, 24, (0,.3,5.2), 1.5, life=1.0, s=.011, seed=i+2, m=simple('#e4ecec', .2, name='wdrop'))
    HZ(); fly([(a, (-5.2,-9.4,.8), (0,0,-.3)), (b, (-2.0,-6.3,.5), (.6,0,-.1))], 28, 5.6)
def s27(a, b):   # earthquake
    day(); strata((a, b), md=16); S, P_ = bay(-100, 4); r = np.random.default_rng(3); G = [pile_group(-26, .3) for _ in range(5)]; [setattr(e, 'location', (-100+i*50,0,0)) for i, e in enumerate(G)]
    for e in S+P_+G:
        p = tuple(e.location)
        for t in np.arange(a, b+.1, 1/15): k = min(1, (t-a)/.2); e.location = (p[0]+k*r.uniform(-1, 1)*.7, p[1], p[2]+k*r.uniform(-.3, .3)); e.keyframe_insert('location', frame=F(t))
    rings((0,YF-1.5,-34), a-.5, b, 60, 4, RED, (PI/2,0,0), .02, .3); HZ(); q = r.uniform(-1, 1, (40, 2)); fly([(a+i/15, (-14+q[i, 0]*.7,-66,-1+q[i, 1]*.7), (q[i, 1]*.8,0,-5+q[i, 0]*.8)) for i in range(int((b-a)*15)+3)], 25)
def s28(a, b):   # protective coats
    day(k=1.5, sun=(40,215), e=4.6); sea((a, b), z=-9); far_hills(4200); e = coats((tm(5,'खास')-.25, tm(5,'गंजरोधक')-.05, tm(5,'थर')-.05)); sign([('गंजरोधक थर',1.0,WHITE)], 5.6, (.3,3.4,4.4), 0, AMBER, t=tm(5,'गंजरोधक')+.25); HZ(); fly([(a, (-7.0,-10.0,6.4), (.6,.2,.3)), (b, (-3.2,-12.2,6.6), (-.4,.6,1.0))], 27, 8)
def s29(a, b):   # the deck floats on bearings
    day(sun=(34,215)); sea((a, b)); far_hills(4200); S = [clone(('seg', 0.0, True), seg_build(50, True, 0.0), (x,0,DZ+.25)) for x in np.arange(-150, 400, 50)]; P_ = [clone(('pier', DZ), pier_build(DZ), (x,0,0)) for x in np.arange(-150, 400, 50)]; B = [box('sb', (1.4,1.5,.5), (x+dx*1.0,s*BY+q*2.3,DZ-3.0), simple('#d9572b', .5, name='sbr', emit='#d9572b', es=.25)) for x in (-50,0,50) for s in (-1,1) for q in (-1,1) for dx in (-.0,)]; t0, t1 = tm(5,'भूकंप',1)-.7, b+.2
    for L_, A_, ph in ((P_, .62, 0), (B, .36, .4), (S, .10, 1.2)):
        for e in L_:
            p = tuple(e.location)
            for t in np.arange(t0, t1, 1/15): k = min(1, (t-t0)/.3); e.location = (p[0]+A_*k*math.sin(2*PI*2.1*t-ph), p[1], p[2]); e.keyframe_insert('location', frame=F(t))
    sign([('६.५ रिश्टर',1.0,WHITE)], 8.5, (-5.5,-19,DZ+5.2), -.35, RED, t=tm(5,'६')-.05); HZ(); fly([(a, (-24,-42,13), (0,-6,DZ-.5)), (b, (-14,-34,9.5), (0,-7,DZ-.2))], 27, 11)
def s30(a, b):   # a hundred years
    sunset(34); sea((a, b), chop=.8); far_hills(4200); nav(n=14); flow_cars(16, a, b, (-60, 200), 26, NZ, 6); sign([('१०० वर्षं',1.0,AMBER)], 86, (30,0,92), -.55, AMBER, t=tm(5,'शंभर')-.05); HZ(6500, '#e6b184', .95, .86); fly([(a, (-250,-215,18), (20,0,34)), (b, (-215,-240,30), (20,0,42))], 26)
def s31(a, b):   # drive across at 100
    day(); sea((a, b)); far_hills(3600); v = 34; nav(n=20); c = drive('#c8281c', 'suv', a, b, -90, 1, v, NZ); flow_cars(22, a, b, (-60, 240), 30, NZ, 12, clear=(-120, -62, 1)); HZ(); d = v*(b-a); y = LN[1][1]; ship(a, b, (10,-150,0), PI/2, 9); chase(a, b, v, [(0, (-128,-30,NZ+26), (-70,y-2,NZ-2)), (.55, (-116,y-12,NZ+11), (-86,y,NZ+1)), (1, (-105,y-2.0,NZ+3.0), (-84,y-.3,NZ+1.8))])
def queue(a, b, n=7, seed=4):
    r = np.random.default_rng(seed); K = ('suv','hatch','sedan')
    for l, y in enumerate(TL):
        for i in range(n): c = car(COL[r.integers(0, 8)], K[r.integers(0, 3)]); x = 0-i*5.9-r.uniform(0, .7); j = max(0, .8-.09*i); roll(c, [(a-1, (x-j,y,.02), 0), (a+.8+i*.1, (x-j,y,.02), 0), (a+1.5+i*.1, (x,y,.02), 0), (b+9, (x,y,.02), 0)])
def s32(a, b):   # stuck at the toll plaza
    day(sun=(32,215)); landroad((a, b)); plaza(); queue(a, b, 9); [box('st', (.12,1.5,.42), (-5.7,y,7.0), glow('#ff2a1c', 5), None, .02) for y in TL]; HZ(6000); fly([(a, (-60,4,6.5), (0,12,3.0)), (b, (-31,24,9.5), (0,11,2.4))], 25)
def s33(a, b):   # take the barriers away
    day(sun=(32,215)); landroad((a, b)); cn, B, bm = plaza(); queue(a, b+20, 9); t = tm(6,'काढून')-.35
    for i, p in enumerate(bm): q = tuple(p.location); u = a+.25+i*.10; keys(p, 'location', [(u, q), (u+.5, (q[0]+3,q[1],q[2]+26))]); keys(p, 'rotation_euler', [(u, (0,0,0)), (u+.5, (1.9,.4,1.0))])
    for e, dz, u in ((B, 40, t), (cn, 46, t+.1)): keys(e, 'location', [(u, (0,0,0)), (u+.16, (0,0,2.2)), (u+.62, (0,0,dz))])
    HZ(6000); fly([(a, (-31,24,9.5), (0,11,2.4)), (b, (-28,23,10.5), (0,11,3.4))], 25)
def tolled(a, b, n=20, v=24, seed=5, x=(-60, 60)):
    r = np.random.default_rng(seed); used = {}; K = ('suv','hatch','sedan'); m = quiet(emis('#39d67a', 2.6)); m.name = 'sgtoll'
    for i in range(n):
        l = i % 4; xm = r.uniform(*x); vv = v*(1.1,1.0,.95,.85)[l]
        if any(abs(xm-q) < 12 for q in used.get(l, [])): continue
        used.setdefault(l, []).append(xm); y = TL[l]; c = car(COL[r.integers(0, 8)], K[r.integers(0, 3)]); xa = xm-vv*(b-a)/2; roll(c, [(a-.2, (xa-vv*.2,y,.02), 0), (b+.2, (xa+vv*(b-a+.2),y,.02), 0)]); t = a+(-1.5-xa)/vv
        if a-.5 < t < b: e = empty('tk', (0,0,2.9), c[0]); box('t1', (.16,.62,.18), (0,.20,.12), m, e, .01, rot=(.75,0,0)); box('t2', (.16,.30,.18), (0,-.22,.0), m, e, .01, rot=(-.8,0,0)); pop(e, t, s=1); o = mesh('scn', [(-1.5,y-1.6,.05),(-1.5,y+1.6,.05),(-1.5,y+.4,6.0),(-1.5,y-.4,6.0)], [(0,1,2,3)], pmat(('scanb',), lambda: quiet((lambda n_: (n_.p(Base_Color=(0,0,0,1), Emission_Color=srgb('#39d67a'), Emission_Strength=1.6, Alpha=.30), n_.m)[1])(N('conescan')))), None, False); o.visible_shadow = False; vis(o, [(a-9, False), (t-.10, True), (t+.12, False)])
def s34(a, b):   # sensors and cameras on a gantry
    day(sun=(32,215)); landroad((a, b)); g = gantry(0); keys(g, 'location', [(a, (0,0,34)), (a+.42, (0,0,0)), (a+.5, (0,0,.5)), (a+.6, (0,0,0))]); tolled(a, b, 26, 22, 5, (-55, 75)); sign([('सेन्सर + कॅमेरे',1.0,WHITE)], 12.5, (-1,11.6,11.0), -PI/2+.12, AMBER, t=tm(6,'सेन्सर')-.05); HZ(6000); fly([(a, (-34,24,8.5), (0,11.6,5.2)), (b, (-21,8,4.6), (0,11.8,5.0))], 24)
def s35(a, b):   # open road tolling
    day(sun=(32,215)); landroad((a, b)); gantry(0); tolled(a, b, 26, 24, 9, (-40, 40)); HZ(6000); fly([(a, (-15,1.5,2.2), (0,11.0,5.4)), (b, (-12.5,3.5,2.6), (0,11.0,5.2))], 23)
def s36(a, b):   # two hours become twenty minutes
    sunset(14, 1.1); world((a, b), land=False); br(-600, 7600, (-200, 1200)); flow_cars(24, a, b, (0, 700), 28, seed=14); t = tm(7,'थेट')+.1; sign([('२ तास',1.0,WHITE)], 150, (520,0,95), -PI/2+.12, '#9aa3ab', pitch=.25, t=a+.05, out=t-.05); sign([('२० मिनिटं',1.0,AMBER)], 205, (560,0,95), -PI/2+.12, AMBER, pitch=.25, t=t+.1); HZ(8000, '#e6b184'); fly([(a, (-60,-60,62), (400,0,36)), (b, (120,-48,56), (560,0,40))], 27)
def s37(a, b):   # hero
    sunset(17, 1.1); sea((a, b)); far_hills(4200); nav(n=24); ship(a, b, (0,-190,0), PI/2, 12); flow_cars(30, a, b, (-200, 420), 27, NZ, 15); boat((-190,-190,0), .5, a, b, 4, 1.0, 1); boat((160,-240,0), 2.4, a, b, 4, 1.0, 2); r = np.random.default_rng(4); [flying((-120+i*6+r.uniform(-3, 3),-215+abs(i-6)*7,42+r.uniform(-3, 3)), (40+i*6,-120+abs(i-6)*7,66), a, b+.4, 1.9, i, 1.5) for i in range(13)]; HZ(7000, '#e6b184', .95, .86); fly([(a, (-330,-330,34), (0,0,30)), (a+(b-a)*.5, (-235,-255,62), (20,0,32)), (b, (-170,-150,84), (110,-20,20))], 26)
def boats01(a, b, e=0.0): [boat((x-4*math.cos(w)*e,y-4*math.sin(w)*e,0), w, a, b, 4, 1, i) for i, (x, y, w) in enumerate(((180,-150,.5),(420,190,2.6),(700,-330,.2),(90,260,1.0)))]
def s38(a, b):   # ends on frame 1
    day(); world((b, b+.1)); n0 = 6; boats01(a, b, b-a)
    for i in range(-12, NSEG):
        x = i*50.0; far_ = i > 40; d = clone(('seg', 0.0, not far_), seg_build(50, not far_, 0.0), (x,0,DZ)); q = clone(('pier', DZ), pier_build(DZ), (x,0,0))
        if i < n0: continue
        t = a+(b-a-.55)*(1-((i-n0)/(NSEG-n0))**.62)+.1; p = (x,0,DZ); keys(d, 'location', [(t, p), (t+.32, (x,0,DZ+90))]); keys(q, 'location', [(t+.05, (x,0,0)), (t+.35, (x,0,-19))]); vis(d, [(a-9, True), (t+.33, False)]); vis(q, [(a-9, True), (t+.36, False)])
    HZ(); fly([(a, (-120,-150,150), (500,8,-20)), (b-1/30, *C0), (b+.2, *C0)])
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

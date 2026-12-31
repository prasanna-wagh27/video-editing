"""Full-size sets of the panipuri-hisab reel: the chowk with painted shops, market (mandai), courtyard, wedding lawn, office, counter close-ups. Camera looks towards +y, the cart stands at the origin with its front to -y."""
from pprops import *
import lib, people, env
import numpy as np
SKY = dict(day=(('#c8f1ff','#5cc6ff','#0b74e8'), 1.0, 4.4, '#fff1d8', (-.7,-1.0,1.25)), morn=(('#ffe9a0','#ffb870','#3aa0ff'), 1.0, 3.8, '#ffd9a0', (-1.3,-1.0,.75)), noon=(('#d6f6ff','#4cc4ff','#0a62e0'), 1.05, 5.2, '#fff6e0', (-.35,-.6,1.6)),
    dusk=(('#ff9a3c','#ff3f86','#4320b8'), .80, 1.5, '#ff8a4a', (-1.5,-.9,.42)), night=(('#7a2ad0','#33189a','#120a4a'), .55, .35, '#8f9cff', (-1.0,-1.0,1.0)), rain=(('#8fb2ff','#4c6fe0','#1b2a8c'), .75, .0, '#ffffff', (0,0,1)), gold=(('#ffd35a','#ff9a3a','#2f7fe8'), .95, 3.6, '#ffb45a', (-1.3,-1.0,.62)))
def sky(mood='day'):
    MATS[('s', '#f0b02c', .20, .95, 'gcoin', 0, 0, None, 1.0)] = simple('#ffc42e', .24, .80, name='gcoinp', coat=.5, emit='#ffb000', es=.09); S = SKY[mood]; world('#ffffff', .5); skyg(*S[0], S[1]); return S[2] and sunl(S[2], S[3], S[4], 1.2)
def wall_m(c): return textured('plaster-color.jpg', 'plaster-normal.jpg', .5, .75, c, 1.0, vary=.04, name='wl'+c) if 0 else mat(('wallm', c), lambda: (lambda n, v: (n.p(Base_Color=n.mix(n.math('MULTIPLY', n.ramp(n.noise(1.2, 6, .65, v), .45, .75), .16), srgb(c), srgb('#ffffff')), Roughness=.7), n.bump(n.noise(60, 3, .6, v), .10, .004), n.m)[2])(n := N('wl'+c), n.coord()))
def ground_m(wet=0.0):
    def f():
        n = N('road'); v = n.coord(); g = n.noise(70, 4, .7, v); b = n.noise(.55, 5, .6, v); c = n.mix(g, srgb('#2c3042'), srgb('#4a5068')); c = n.mix(n.math('MULTIPLY', b, .35), c, srgb('#5a5674'))
        if wet: c = n.mix(.55, c, srgb('#20264a'))
        n.p(Base_Color=c, Roughness=n.math('SUBTRACT', .80, n.math('MULTIPLY', n.ramp(b, .30, .55), .74*wet)) if wet else .82); n.bump(g, .22 if not wet else .06, .005); return n.m
    return mat(('roadm', wet), f)
def pave_m(): return textured('paving-color.jpg', 'paving-normal.jpg', .42, .6, '#f2dcc0', .7, 'FLAT', .7)
SHOPS = [('किराणा','#ff2f7d','#ffd21a'), ('मोबाईल','#ffb700','#1545ff'), ('चहा नाश्ता','#00b7c9','#ff5a0a'), ('मेडिकल','#7a35f0','#19c257'), ('कापड दुकान','#ff6a13','#00a89c'), ('स्टेशनरी','#19b957','#ff1f74')]
def shopf(x, i, y=4.2, w=3.6, lit=0.0, floors=2):
    """painted shop-house: shutter or lit opening, sign, awning, windows with coloured shutters"""
    nm, c, c2 = SHOPS[i % 6]; e = empty('shp', (x,y,0)); H = 3.3+2.7*(floors-1); box('b', (w,3,H), (0,1.5,H/2), wall_m(c), e, .03); box('tr', (w+.12,3.1,.16), (0,1.5,H+.06), gl(WHITE,.5,.2), e, .03); box('bs', (w+.02,.06,.7), (0,-.01,.35), wall_m(c2), e, .01); [box('fl', (w+.1,.22,.12), (0,-.05,3.25+2.7*k), gl(WHITE,.5,.2), e, .02) for k in range(floors-1)]
    if i % 3 == 1: box('sh', (w*.74,.06,2.15), (0,-.03,1.12), simple(c2, .45, .1, name='shu'+c2), e, .01); [box('sl', (w*.74,.03,.03), (0,-.07,.25+.17*k), simple(c2, .35, .1, name='shu2'+c2), e, .006) for k in range(12)]
    else:
        box('in', (w*.74,.05,2.15), (0,-.02,1.12), emis('#ffae2a', .50+.55*lit), e, 0); r = np.random.default_rng(i); [box('sf', (w*.70,.10,.04), (0,-.06,z), gl(WHITE,.5), e, .004) for z in (.75,1.25,1.75)]
        for z in (.77,1.27,1.77): [box('gd', (.17,.10,r.uniform(.16,.32)), (-w*.31+.21*k,-.09,z+.12), gl(PC[int(r.integers(8))], .4), e, .015) for k in range(int(w*.62/.21)+1)]
    box('sg', (w*.86,.14,.62), (0,-.12,2.72), gl(c2, .35), e, .05, seg=3); decal(paint_png('shp%d' % (i % 6), (1500,300), lambda d, Fn, im: d.text((750,160), nm, font=Fn(225, A8), fill=WHITE, anchor='mm')), w*.78, w*.156, (0,-.193,2.72), (PI/2,0,0), e, .4, emit=.15+.8*lit)
    n = 9
    for k in range(n): x0 = -w*.42+w*.84*k/n; x1 = x0+w*.84/n; mesh('aw', [(x0,-.05,2.40),(x1,-.05,2.40),(x1,-.85,2.12),(x0,-.85,2.12),(x1,-.85,1.98),(x0,-.85,1.98)], [(0,1,2,3),(3,2,4,5)], gl(WHITE if k % 2 else c2, .55, .1), e, False)
    for f in range(floors-1):
        for q in (-w*.26, w*.26): z = 4.45+2.7*f; box('wf', (1.0,.10,1.3), (q,-.02,z), gl(WHITE,.5), e, .01); box('wg', (.82,.05,1.12), (q,-.06,z), emis('#ffc84a', 1.6) if lit and (i+f+int(q > 0)) % 3 else simple('#1f6fc0', .08, coat=1, name='win'), e, 0); box('wm', (.05,.09,1.12), (q,-.07,z), gl(WHITE,.5), e, 0); [box('ws', (.40,.05,1.25), (q+s*.73,-.06,z), wall_m(c2), e, .01) for s in (-1,1)]
    return e
def bunting(a, b, sag=.5, n=26, parent=None):
    a, b = Vector(a), Vector(b); P = [a.lerp(b, i/n)-Vector((0,0,sag*4*(i/n)*(1-i/n))) for i in range(n+1)]; tube('bs', [tuple(p) for p in P], .006, gl(WHITE), parent, 1, False)
    for i in range(n): p, q = P[i], P[i+1]; m = p.lerp(q, .5); mesh('fl', [tuple(p.lerp(q,.08)),tuple(p.lerp(q,.92)),(m.x,m.y,m.z-.24)], [(0,1,2)], gl(PC[i % 7], .5, .1), parent, False)
def fairy(a, b, sag=.4, n=22, es=9, r=.035):
    a, b = Vector(a), Vector(b); [kit._orb(tuple(a.lerp(b, i/n)-Vector((0,0,sag*4*(i/n)*(1-i/n)))), r, ('#ffe08a','#ff8ac0','#8af0ff')[i % 3], es) for i in range(n+1)]; tube('fs', [tuple(a.lerp(b, i/12)-Vector((0,0,sag*4*(i/12)*(1-i/12)))) for i in range(13)], .005, iron(), None, 1)
def key_(loc, e, col='#ffffff', s=2.0, tgt=(0,0,1.3)):
    o = area(loc, e, col, s, tgt)
    if any(q.name.startswith('gl') for q in D().objects): o.visible_glossy = False   # no lamp reflection (noisy white patch) on the cart's glass case
    return o
def chowk(mood='day', shops=True, wet=None, k=1.0, x0=0, trees=True, flags=True, zeb=True):
    """the square: road, painted kerb, a row of bright shops"""
    lit = dict(dusk=1.0, night=1.0, rain=.8).get(mood, 0); sky(mood); wet = (1.0 if mood == 'rain' else 0) if wet is None else wet
    mesh('rd', [(-40,-30,0),(40,-30,0),(40,2.4,0),(-40,2.4,0)], [(0,1,2,3)], ground_m(wet), smooth=False); mesh('pv', [(-40,2.4,.14),(40,2.4,.14),(40,14,.14),(-40,14,.14)], [(0,1,2,3)], pave_m(), smooth=False)
    for i in range(-16, 17): box('kb', (.78,.22,.18), (i*.8,2.4,.08), gl(YEL if i % 2 else '#16161c', .5, .2), None, .02)
    if zeb: [box('zb', (.46,3.0,.006), (-6.3+.90*i,-3.3,.003), simple('#f4f4f8', .7 if not wet else .25, name='zbr%d' % bool(wet)), None, 0) for i in range(15)]; box('ln', (80,.10,.006), (0,1.9,.003), simple('#ffc400', .7, name='ylw'), None, 0)
    if shops: [shopf(x0+(i-2.5)*3.75, i % 6, 4.2, 3.7, lit, 2+(i % 2)) for i in range(-3, 9) if abs(x0+(i-2.5)*3.75) < 10]
    if trees: [env.tree(t, (x,3.2,.1), h) for t, x, h in (('neem1',-5.9,4.6),('mango1',6.6,4.4))]
    if flags and mood in ('day','morn','noon','gold'): bunting((-7,3.0,4.9), (0,-.6,5.3), .5); bunting((0,-.6,5.3), (7,3.0,4.9), .5); bunting((-7,3.4,3.9), (7,3.4,4.0), .4, 40)
    if lit and flags: fairy((-6.5,2.9,4.5), (0,1.2,4.9)); fairy((0,1.2,4.9), (6.5,2.9,4.5)); fairy((-6,3.4,3.55), (6,3.4,3.6), .25, 34)
    if mood in ('dusk','night'): key_((-3.2,-4.4,3.2), 230*k, '#fff0e0', 2.2); key_((3.4,-3.4,2.8), 90*k, '#ffc0e0', 2.0); key_((0,2.0,3.6), 60, '#7a8aff', 2.0, (0,-1,1))
    elif mood == 'rain': key_((-3.0,-4.6,3.4), 240*k, '#dfeaff', 2.4); key_((3.4,2.0,3.0), 150, '#ff9a5a', 1.4); key_((-3.6,1.6,2.8), 90, '#5ad0ff', 1.4)
    else: key_((-2.8,-4.8,2.8), 150*k, '#ffffff', 2.4); key_((3.4,-3.8,2.4), 90*k, '#fff2dc', 2.4)
def counter(mood='day', col=TURQ, wet=None, shops=True, k=1.0, top=None):
    """cart counter seen up close: table top at z=0 (1.0 m above the road), the chowk softly behind"""
    lit = dict(dusk=1.0, night=1.0, rain=.8).get(mood, 0); sky(mood); root = empty('bg', (0,0,-1.05)); before = set(D().objects)
    mesh('rd', [(-40,-30,0),(40,-30,0),(40,3.2,0),(-40,3.2,0)], [(0,1,2,3)], ground_m(1.0 if mood == 'rain' else 0), smooth=False)
    if shops: [shopf((i-2.5)*2.9+.3, i, 3.6, 2.85, lit, 2) for i in range(6)]
    if lit: fairy((-3,2.8,1.75), (3,2.8,1.75), .22, 26, 10, .045)
    for o in [o for o in D().objects if o not in before and o.parent is None]: o.parent = root
    box('tp', (2.6,.95,.05), (0,.02,-.025), top or gl(col, .50, .22), None, .012, seg=3); [box('ed', (2.6,.030,.030), (0,y,.008), gl(YEL,.3), None, .008) for y in (-.46,.50)]
    j = .30 if lit else 1; key_((-.75,-.95,.95), 6*k, '#ffffff', .8, (0,0,.08)); key_((.95,-.50,.80), 4*k, '#fff2dc', .7, (0,0,.08)); key_((.2,.85,.9), 9*k, '#ffe0a8' if not lit else '#ff9ac8', .6, (0,0,.05))
    if lit: key_((-.1,-.3,1.3), 6*k, '#ffe2b0', .5, (0,0,0))
# ------------------------------------------------------------------ people
def P(who, clip, loc, rot=0, t=None, off=10, s=1.0, speed=1.0):
    e, a, o = people.person(who, clip, loc, rot, int(round(F(G.T_[0] if t is None else t)))-2, off, s, speed); return e, a
VEN, HELP, OFF, FRND = 'staff1', 'cust2', 'seller', 'v08'
CR_ = ('w01','w22','cust1','w23','v17','w24','h08','w21','v14','sachin','f09','kaka2')
def rm(who): return 'f_idle_neutral_01' if who[0] in 'wf' else 'm_idle_neutral_01'
def vendor(t=None, clip='m_gestic_talk_neutral_02', off=20, loc=(.05,.78,0), pitch=.32, yaw=0, rot=0):
    e, a = P(VEN, clip, loc, rot, t, off); look(a, rot, pitch, yaw); return e, a
def look(a, rot, pitch=0, yaw=0, neck=.45):
    """turn head and neck on top of the clip; every face bone gets the same turn"""
    for bn, k in (('Bip01 Head', 1-neck), ('Bip01 Neck', neck)):
        if bn not in a.pose.bones: continue
        m = Matrix.Rotation(rot, 3, 'Z')@Euler((pitch*k, 0, yaw*k)).to_matrix()@Matrix.Rotation(-rot, 3, 'Z'); t = empty('lk'); t.rotation_euler = m.to_euler()
        for b in [a.pose.bones[bn]]+(list(a.pose.bones[bn].children_recursive) if bn.endswith('Head') else []): c = b.constraints.new('COPY_ROTATION'); c.target = t; c.mix_mode = 'BEFORE'
def face(p, q): return math.atan2(q[0]-p[0], -(q[1]-p[1]))
def ring(n, t=None, seed=1, pts=None, tgt=(0,0), clips=None):
    """customers standing round the front of the cart, looking at it"""
    r = np.random.default_rng(seed); pts = pts or [(-1.55,-.75),(1.5,-.85),(-.85,-1.45),(1.0,-1.65),(-2.2,-.1),(2.25,-.15),(-1.75,-1.9),(1.95,-2.1),(-2.75,-1.2),(2.8,-1.3)]; out = []
    for i, p in enumerate(pts[:n]):
        w_ = CR_[(i+seed-1) % len(CR_)]; f = w_[0] in 'wf'; cl = (clips or (('f_gestic_listen_relaxed_01','f_gestic_talk_neutral_01','f_idle_neutral_01') if f else ('m_gestic_listen_relaxed_01','m_gestic_talk_relaxed_01','m_idle_neutral_03')))[i % 3]; out.append(P(w_, cl, (*p,0), face(p, tgt)+r.normal(0,.12), t, int(r.integers(5,60))))
    return out
def walk(who, loc, rot, t, clip='m_walk_neutral', pre=0):
    f0 = int(round(F(t)))-pre; e, arm, o = people.person(who, clip, loc, rot, f0, 0); d = D().objects[arm['drv']]; st = d.animation_data.nla_tracks[0].strips[0]; n = st.action_frame_end-st.action_frame_start; st.repeat = 6; S = C.scene
    S.frame_set(f0); C.view_layer.update(); p0 = d.matrix_world.translation.copy(); S.frame_set(int(f0+n)-1, subframe=.98); C.view_layer.update(); D_ = d.matrix_world.translation-p0; D_ *= n/(n-.02); D_.z = 0; L = Vector(e.location)
    for k in range(6): e.location = L+D_*k; e.keyframe_insert('location', frame=f0+k*n)
    for fc in fcurves(e):
        for q in fc.keyframe_points: q.interpolation = 'CONSTANT'
    return e, arm
def bubble3(txt, name, loc, t, w=1.2, col=WHITE, fg=NAVY, two=None, side=-1, sz=170): o = bubble(txt, name, loc, None, w, col, fg, sz, two, side); pop(o, t, .28); return o
def tagb(txt, name, loc, w=1.2, col=REDC, fg=WHITE, sz=190, sub=None, t=None, rot=(PI/2,0,0), wh=(900,300)): e = empty('tb', loc); plank(txt, name, (0,0,0), e, w, col, fg, sz, sub, rot, wh, w*.05, '#ffe25a'); t is not None and pop(e, t, .28); return e
# ------------------------------------------------------------------ other places
def heapof(kind, n, R, H, loc, seed=1, s=1.0):
    r = np.random.default_rng(seed); e = empty('hv', loc)
    for i in range(n): q = R*math.sqrt((i+.5)/n); a = i*2.4; z = H*(1-(q/R)**1.5); (onion((q*math.cos(a),q*math.sin(a),z+.02), e, 1.7*s, tuple(r.uniform(-.6,.6,3)), i) if kind == 'o' else bunch((q*math.cos(a),q*math.sin(a),z+.05), e, 2.0*s, (r.uniform(-.5,.5)-math.sin(a)*.5*q/R, .6*q/R*math.cos(a)+r.uniform(-.3,.3), a), i, kind == 'm'))
    return e
def bigstall(x, y, c, kinds, seed=1, rot=0):
    e = empty('bst', (x,y,0), None, (0,0,rot)); st = stall((0,0,0), e, 7.4, c); box('tb', (2.1,1.0,.08), (0,-.05,.72), gl(c, .5, .2), e, .02); box('fr', (2.1,.05,.66), (0,-.52,.36), wall_m(WHITE), e, .01); L = []
    for i, kd in enumerate(kinds): h = heapof(kd, 26 if kd == 'o' else 13, .30, .22, ((i-(len(kinds)-1)/2)*.68,-.08,.78), seed+i); h.parent = e; L.append(h)
    return e
def mandai():
    sky('morn'); mesh('gr', [(-30,-20,0),(30,-20,0),(30,30,0),(-30,30,0)], [(0,1,2,3)], pave_m(), smooth=False); [shopf((i-2.5)*3.75, i+1, 9.5, 3.7, 0, 2) for i in range(6)]
    bigstall(-2.0, .9, PINK, 'mco', 1, .25); bigstall(2.0, .9, BLUE, 'cmo', 4, -.25); bigstall(-2.3, 4.2, YEL, 'omc', 7, .2); bigstall(2.3, 4.2, GRN, 'mom', 9, -.2); bunting((-5,2.5,4.4), (5,2.5,4.4), .5); key_((-2.8,-4.6,2.8), 170, '#fff0d0', 2.4); key_((3,-3.4,2.4), 90, '#ffffff', 2.0)
def yard(c='#ffbf00', c2='#ff1f74', mood='noon'):
    """back courtyard where he cooks: bright wall, blue door, blue sky"""
    sky(mood); mesh('gr', [(-20,-20,0),(20,-20,0),(20,2.0,0),(-20,2.0,0)], [(0,1,2,3)], simple('#e8743a', .7, name='mud', bump=.3), smooth=False); box('wl', (14,.3,2.6), (0,2.0,1.3), wall_m(c), None, .02); box('wt', (14.1,.42,.14), (0,2.0,2.66), gl(WHITE,.5), None, .03); box('ws', (14.02,.04,.7), (0,1.84,.35), wall_m(c2), None, 0)
    box('df', (1.25,.12,2.25), (1.75,1.84,1.12), gl(WHITE,.5), None, .02); box('dr', (1.02,.10,2.10), (1.75,1.80,1.05), gl(BLUE,.4), None, .02); [box('dp', (.38,.03,.80), (1.75+x,1.74,z), gl('#3f6bff',.4), None, .01) for x in (-.24,.24) for z in (.58,1.52)]
    [ (revolve('pt', [(.0001,0),(.14,0),(.19,.30),(.21,.30),(.21,.34),(.0001,.32)], gl(ORG,.5), None, 32, (x,1.45,0), axis='Z'), env.tree('bush1', (x,1.45,.30), .9)) for x in (-1.9,.75)]; env.tree('mango2', (-3.6,4.2,0), 5.2); key_((-2.4,-3.4,2.8), 110, '#ffffff', 2.0, (0,.3,1)); key_((2.4,-2.6,2.2), 60, '#fff2dc', 1.8, (0,.3,1))
def office_():
    sky('day'); mesh('gr', [(-8,-9,0),(8,-9,0),(8,4,0),(-8,4,0)], [(0,1,2,3)], gl('#e8ecff', .35, .4), smooth=False); [box('ck', (.98,.98,.004), (x,y,.002), gl('#ffbf00', .4, .3), None, 0) for x in range(-5, 6) for y in range(-6, 3) if (x+y) % 2]; box('wl', (12,.2,4), (0,3.0,2), wall_m('#1f5bff'), None, 0); box('ws', (12,.05,1.0), (0,2.88,.5), wall_m('#ffffff'), None, 0)
    for x in (-2.6,2.6): box('wf', (1.9,.10,1.7), (x,2.88,2.1), gl(WHITE,.4), None, .02); box('wg', (1.7,.06,1.5), (x,2.84,2.1), emis('#9fe4ff', 1.3), None, 0); [box('wb', (.05,.08,1.5), (x,2.82,2.1), gl(WHITE,.4), None, 0)]
    box('dt', (1.9,.80,.05), (0,0,.75), gl(WHITE,.25), None, .015); [box('dl', (.06,.70,.74), (x,0,.37), gl(YEL,.3), None, .01) for x in (-.88,.88)]; box('df', (1.8,.03,.50), (0,.34,.48), gl(YEL,.3), None, .005)
    for x, c in ((-3.0,PINK),(3.1,GRN)): box('cb', (1.0,.45,1.25), (x,2.5,.62), gl(c,.35), None, .02); env.tree('bush1', (x,2.5,1.25), .7)
    key_((-2.2,-3.0,3.0), 85, '#ffffff', 2.4, (0,0,1)); key_((2.4,-2.0,2.8), 40, '#fff4e4', 2.0, (0,0,1)); key_((0,2.0,3.4), 60, '#cfe4ff', 2.0, (0,0,1))
def wedding():
    sky('dusk'); mesh('gr', [(-30,-20,0),(30,-20,0),(30,30,0),(-30,30,0)], [(0,1,2,3)], simple('#28b04a', .8, name='lawn', bump=.6), smooth=False); [box('rc', (2.4,24,.02), (0,-4,.012), mt('#ff1f4a',.8), None, 0)]
    for s in (-1,1):   # gate with cloth and marigolds
        cyl('gp', (s*2.0,3.2,0), (s*2.0,3.2,3.5), .12, gl(YEL), None, 24); [garland_v(s*(2.0+dx), 3.05, 3.4, 1.2+.3*(j % 2)) for j, dx in enumerate((-.32,.0,.32))]
        for j in range(5): fairy((s*(2.4+j*.9),4.6,3.6), (s*(2.4+j*.9),4.6,.3), 0, 16, 9, .032)
    box('gb', (4.7,.32,.86), (0,3.2,3.72), gl(REDC,.35), None, .06, seg=3); decal(paint_png('vivah', (1800,320), lambda d, Fn, im: d.text((900,172), 'शुभ विवाह', font=Fn(265, A8), fill='#ffdc3a', anchor='mm')), 4.4, .782, (0,3.03,3.72), (PI/2,0,0), None, .4, emit=.6); G.garland(-2.3, 2.3, 3.0, 3.25, .42, 46, .055)
    fairy((-6,2.6,4.7), (0,1.0,4.9)); fairy((0,1.0,4.9), (6,2.6,4.7)); key_((-3.0,-4.6,3.2), 260, '#ffe6c4', 2.4); key_((3.4,-3.4,2.8), 150, '#ff8ac8', 2.0)
def garland_v(x, y, z0, z1):
    for i in range(int((z0-z1)/.095)): revolve('mg', [(max(.0002, .055*math.sin(q)), .044*math.cos(q)) for q in np.linspace(0, PI, 7)], simple(('#ff8a00','#ffc400')[i % 2], .8, name='mgv%d' % (i % 2)), None, 9, (x,y,z0-i*.095), axis='Z', angle=10)
def ptable(x, y, n=4, c=PINK, w=2.4, rot=0):
    """long table with cloth, trays of puri and a matka"""
    e = empty('ptb', (x,y,0), None, (0,0,rot)); box('t', (w,.80,.05), (0,0,.93), gl(WHITE,.4), e, .01); box('c', (w-.02,.76,.90), (0,0,.46), wall_m(c), e, .02); [box('cf', (w/8*.5,.80,.62), (-w/2+w*(i+.5)/8,0,.58), wall_m(YEL), e, .01) for i in range(8)]
    for i in range(n): xx = -w/2+.35+i*(w-.9)/max(1, n-1)*.86; plate6((xx,-.12,.955), e, 1.9, 6, 'all', True)
    matka((w/2-.24,.10,.955), e, 1.35); return e
# the dearest prop: a street clock on a pole
def street_clock(loc=(0,0,0), R=.62, h=None, wedge=None, z=3.0, rim=PINK):
    e = empty('sck', loc); cyl('p', (0,.06,0), (0,.06,z-R*1.1), .07, gl(TURQ), e, 28); revolve('pb', [(.0001,.4),(.12,.4),(.16,.1),(.22,0),(.0001,0)], gl(TURQ), e, 40, (0,.06,0), axis='Z'); [tube('sc', [(s*.05,.06,z-R*1.25),(s*.30,.06,z-R*1.35),(s*.42,.06,z-R*1.05)], .025, gl(YEL), e, 4) for s in (-1,1)]; c = clock5((0,-.02,z), e, R, (PI/2,0,0), h, None, wedge, WHITE, rim); revolve('fin', [(.0001,.20),(.03,.16),(.05,.08),(.09,.04),(.12,0),(.0001,0)], gl(YEL), e, 32, (0,.06,z+R*1.14), axis='Z'); return e, c
# ------------------------------------------------------------------ frozen crowd, calculator, calendar, tempo
def frozen(kinds, frame=1):
    """standing people baked to plain meshes, so hundreds can be shown. returns [[mesh, ...], ...]"""
    out = []; S = C.scene
    for i, (who, clip, off) in enumerate(kinds):
        b0 = set(D().objects); e, arm, objs = people.person(who, clip, (0,0,0), 0, frame, off); S.frame_set(frame+1); C.view_layer.update(); dg = C.evaluated_depsgraph_get(); L = []
        for o in objs:
            if o.type != 'MESH' or o.hide_render: continue
            ev = o.evaluated_get(dg); me = D().meshes.new_from_object(ev, depsgraph=dg); me.transform(ev.matrix_world); L.append(me)
        for o in [o for o in D().objects if o not in b0]: D().objects.remove(o, do_unlink=True)
        out.append(L)
    return out
def stand(L, loc, rot, s=1.0):
    e = empty('fz', loc, None, (0,0,rot)); e.scale = (s,)*3
    for me in L: link(D().objects.new('fzm', me), e)
    return e
def calc(loc, txt='३० × २००', rot=(.42,0,0), s=1.0, body=NAVY):
    e = empty('calc', loc, None, rot); e.scale = (s,)*3; box('b', (.092,.150,.016), (0,0,.008), gl(body,.3,.6), e, .007, seg=3); box('sc', (.080,.032,.002), (0,.050,.0165), simple('#d6f25a', .2, coat=.8, name='cals', emit='#d6f25a', es=.35), e, .0008); scr = empty('scr', (0,.050,.0178), e); B_ = []
    for i, c in enumerate(['७','८','९','÷','४','५','६','×','१','२','३','−','०','.','=','+']): x, y = -.0285+.019*(i % 4), .020-.0205*(i//4); k = empty('k', (x,y,.016), e); m = YEL if i % 4 == 3 else PINK if c == '=' else WHITE; box('kb', (.0160,.0170,.006), (0,0,.002), gl(m,.35,.4), k, .0022); decal(paint_png('ckp%d' % i, (120,120), (lambda c: lambda d, Fn, im: d.text((60,64), c, font=Fn(90, A8), fill=NAVY if c != '=' else WHITE, anchor='mm'))(c)), .013, .013, (0,0,.0054), (0,0,0), k, .4); B_.append(k)
    decal(paint_png('calc_tu', (700,90), lambda d, Fn, im: d.text((350,46), 'Tarun Udyojak', font=Fn(80, A8), fill='#ffd23a', anchor='mm')), .044, .0057, (0,-.0665,.0165), (0,0,0), e); return e, scr, B_
def scrtext(scr, txt, name): return decal(paint_png('cs_'+name, (780,300), lambda d, Fn, im: d.text((750,165), txt, font=Fn(min(190, int(700/d.textlength(txt, font=Fn(100, A8))*100)), A8), fill='#12330a', anchor='rm')), .076, .0292, (0,0,0), (0,0,0), scr, .4, emit=.1)[0]
def calendar(loc, w=1.0, head='महिना'):
    """wall calendar; returns empty and a function cell(i) -> position of day i (1..30)"""
    e = empty('cal', loc); h = w*1.18; box('bk', (w,.03,h), (0,.016,0), gl(WHITE,.5,.2), e, .012); box('hd', (w,.045,h*.20), (0,.004,h*.40), gl(PINK,.35), e, .012); decal(paint_png('calh', (1000,240), lambda d, Fn, im: d.text((500,130), head, font=Fn(190, A8), fill=WHITE, anchor='mm')), w*.9, w*.216, (0,-.020,h*.40), (PI/2,0,0), e, .5)
    cell = lambda i: ((((i-1) % 6)-2.5)*w*.158, -.004, h*.22-((i-1)//6)*h*.152)
    for i in range(1, 31): x, y, z = cell(i); box('c', (w*.145,.006,h*.138), (x,-.001,z), gl('#fff0b8' if i % 7 else '#ffd0e2', .5, .1), e, .004); decal(paint_png('cd%d' % i, (240,240), (lambda i: lambda d, Fn, im: d.text((120,132), str(i).translate(DG), font=Fn(170, A8), fill=NAVY, anchor='mm'))(i)), w*.13, w*.13, (x,-.0052,z), (PI/2,0,0), e, .5)
    [cyl('rg', (x,-.03,h*.5), (x,.05,h*.5), .012*w, steel(.2), e, 12) for x in np.linspace(-w*.4, w*.4, 9)]; return e, cell
def tick(parent, p, s, t, col=GRN):
    e = empty('tk', (p[0],p[1]-.010,p[2]), parent); m = simple(col, .3, coat=.8, name='tk'+col, emit=col, es=.15); tube('t', [(-.045*s,0,0),(-.012*s,0,-.036*s),(.052*s,0,.044*s)], .012*s, m, e, 3, False); pop(e, t, .16); return e
def tempo(loc, rot=0, col=YEL, flag='मंडई ने-आण'):
    import importlib.util; p = os.path.abspath(ME+'/../../boring-business/blender/sets.py'); sp = importlib.util.spec_from_file_location('bsets', p); B = sys.modules.get('bsets')
    if B is None: B = importlib.util.module_from_spec(sp); sp.loader.exec_module(B); sys.modules['bsets'] = B
    B.T0 = kit.T0; B.J.T0 = kit.T0; return B.tempo(loc, rot, 3, col, flag)
def kitchen_bld(y=5.0, col=PINK, c2=YEL):
    """central kitchen: wide bright building with an open front"""
    box('kb', (13,3,4.6), (0,y+1.5,2.3), wall_m(col), None, .04); box('kt', (13.2,3.2,.2), (0,y+1.5,4.66), gl(WHITE,.5), None, .04); box('op', (9.5,.06,2.5), (0,y-.01,1.25), emis('#fff0c0', 1.3), None, 0); box('fr', (9.9,.10,.16), (0,y-.03,2.56), gl(WHITE,.4), None, .02); [box('fv', (.16,.10,2.6), (x,y-.03,1.3), gl(WHITE,.4), None, .02) for x in (-4.85,-1.6,1.6,4.85)]
    for x in (-3.2,0,3.2): box('ct', (2.6,.5,.9), (x,y-.05,.45), steel(.25), None, .02); [patela((x-.75+.75*i,y-.05,.90), None, 1.9) for i in range(3)]
    box('sg', (7.4,.16,1.0), (0,y-.10,3.45), gl(NAVY,.3), None, .06, seg=3); decal(paint_png('ckit', (2200,300), lambda d, Fn, im: d.text((1100,165), 'सेंट्रल किचन', font=Fn(250, A8), fill='#ffd23a', anchor='mm')), 7.0, .955, (0,y-.19,3.45), (PI/2,0,0), None, .4, emit=.3)
    [box('aw', (.62,.9,.05), (-4.65+.62*i,y-.45,2.72), gl(WHITE if i % 2 else c2, .5), None, .005, (.22,0,0)) for i in range(16)]

"""Sets and props of the petrol-pump reel: filling station (canopy, dispensers, totem, office), road, cars, motorcycles, rickshaw, tanker,
fuel tanks, coins, cash blocks, generator, iron weight, wallet, bank / tax / oil company miniatures. Shares the library of the earlier Cycles reels."""
import sys, os
_PB = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(_PB+'/../../masala-brand/blender'))
import mprops; from mprops import *
HERE = _PB; UI = os.path.abspath(_PB+'/../ui'); props.UI = UI
RD, WH, CH_, YL, AM = '#c8321c', '#f1efe9', '#25282c', '#f0b51e', '#ff9a2a'; NAME = 'रोहित पेट्रोल पंप'
paint = lambda c, r=.28, coat=.6: simple(c, r, coat=coat, name='pt'+c)
CHROME = lambda: simple('#c9ccd0', .16, 1.0, name='chr'); BLACK = lambda r=.5: simple('#101214', r, name='blk%s' % r); DGL = lambda: simple('#0c1216', .04, coat=1, spec=.8, name='dgl')
def nobake(o): o['nobake'] = 1; return o
# ------------------------------------------------------------------ ground
def asphalt(wet=0.0):
    def f():
        n = N('asph'); v = n.coord('Object'); g = n.noise(55, 4, .7, v); b = n.noise(.5, 5, .6, v); c = n.mix(g, srgb('#2a2b2d'), srgb('#55565a')); c = n.mix(n.math('MULTIPLY', n.ramp(b, .45, .7), .45), c, srgb('#6d675e')); n.p(Base_Color=c, Roughness=n.math('SUBTRACT', n.math('ADD', .62, n.math('MULTIPLY', b, .25)), n.math('MULTIPLY', n.ramp(b, .30, .55), .66*wet))); n.bump(g, .25*(1-.75*wet), .006); return n.m
    return mat(('asph', wet), f)
def slab(wet=0.0):
    """cast concrete forecourt: joints, tyre stains, optional damp sheen"""
    def f():
        n = N('slab'); v = n.coord('Object'); g = n.noise(30, 5, .65, v); b = n.noise(.33, 5, .62, v); o = n.noise(1.3, 4, .6, n.coord('Object', (.35,1.4,1)))
        c = n.mix(b, srgb('#8f8c85'), srgb('#b4b0a7')); c = n.mix(n.math('MULTIPLY', g, .22), c, srgb('#6f6c66')); c = n.mix(n.math('MULTIPLY', n.ramp(o, .52, .72), .40), c, srgb('#4c4a47'))
        s = n.add('SeparateXYZ'); n.set(s.inputs[0], v); j = None
        for ax in (0, 1): q = n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', n.math('DIVIDE', s.outputs[ax], 3.2)), .5)); q = n.math('GREATER_THAN', q, .4965); j = q if j is None else n.math('MAXIMUM', j, q)
        c = n.mix(n.math('MULTIPLY', j, .8), c, srgb('#33322f')); r = n.math('SUBTRACT', .72, n.math('MULTIPLY', n.ramp(b, .42, .62), .10+.52*wet)); n.p(Base_Color=c, Roughness=r); n.bump(g, .10, .003); return n.m
    return mat(('slab', wet), f)
def stripe(x, y, L, w, rot=0, col='#e9e6dc', z=.006): m = simple(col, .7, name='ln'+col); o = mesh('ln', [(-L/2,-w/2,0),(L/2,-w/2,0),(L/2,w/2,0),(-L/2,w/2,0)], [(0,1,2,3)], m, smooth=False, loc=(x,y,z), rot=(0,0,rot)); return o
def arrow(x, y, rot=0, s=1.0, col='#e9e6dc'): return mesh('arw', [(p*s,q*s,0) for p, q in ((-1.1,-.11),(.35,-.11),(.35,-.36),(1.1,0),(.35,.36),(.35,.11),(-1.1,.11))], [tuple(range(7))], simple(col, .7, name='ln'+col), smooth=False, loc=(x,y,.006), rot=(0,0,rot))
def road(y=-15.5, w=8.5, wet=0.0, X=90):
    plane('rd', -X, X, y-w/2, y+w/2, .0, asphalt(wet)).location.z = .004
    for i in range(-22, 23): stripe(i*4.0, y, 1.9, .14, z=.012)
    for s in (-1, 1): stripe(0, y+s*(w/2-.25), 2*X, .12, z=.012, col='#e9e6dc' if s < 0 else '#e8c24a')
# ------------------------------------------------------------------ dispenser
def digits(s, size, loc, parent, col='#ff6a22', es=6, align='RIGHT'): t = text(s, size, loc, (PI/2,0,0), emis(col, es), parent, fn=env.SEG7, align=align); return nobake(t)
def hose(pts, col='#141414', parent=None, r=.017): return tube('hose', pts, r, simple(col, .45, name='hs'+col), parent, 4)
def gun(loc=(0,0,0), rot=(0,0,0), parent=None, col='#1f8a3c'):
    """nozzle: spout along -z, handle along +x at the top"""
    e = empty('gun', loc, parent, rot); S = CHROME(); K = BLACK(.45); G = paint(col, .35)
    cyl('sp', (0,0,-.015), (.0,0,-.12), .013, S, e, 18); cyl('sp2', (0,0,-.12), (-.035,0,-.20), .012, S, e, 18); cyl('col', (0,0,-.03), (0,0,.01), .024, S, e, 20); prism('bd', [(-.030,.0),(.030,.0),(.048,.05),(.215,.115),(.225,.150),(.20,.162),(.03,.115),(-.03,.075)], -.021, .021, G, e, .010, seg=3); tube('gd', [(.045,0,.035),(.10,0,.012),(.17,0,.045),(.195,0,.108)], .006, K, e, 3); tube('lv', [(.06,0,.055),(.11,0,.040),(.165,0,.075)], .006, S, e, 3); cyl('sw', (.205,0,.135), (.262,0,.158), .021, K, e, 16); return e
FACE = {}
def disp(loc=(0,0,0), rot=0, vals=('0.00','0.00','104.50'), nm='पेट्रोल', name=True, lit=1.0, out=None, both=False):
    """modern dispenser 1.15 x .62 x 2.25, face to -y. returns (empty, [amount, litre, rate] text objects of the front face, {side: hose end})"""
    e = empty('disp', loc, None, (0,0,rot)); W = paint(WH, .25); R = paint(RD, .25); K = paint(CH_, .3); S = CHROME()
    box('bs', (1.20,.66,.10), (0,0,.05), paint('#5a5d60', .5, .1), e, .012); box('cb', (.98,.54,.98), (0,0,.59), W, e, .022, seg=3); box('md', (1.02,.57,.05), (0,0,1.095), S, e, .008)
    for s in (-1, 1): box('cl', (.105,.60,2.05), (s*.54,0,1.10), R, e, .035, seg=3); box('cs', (.012,.02,1.72), (s*.54,-.303,1.18), emis('#ffffff', 2.0*lit), e, .004)
    box('hd', (.98,.50,.66), (0,0,1.47), K, e, .02); box('tp', (1.20,.64,.27), (0,0,2.23), R, e, .05, seg=3); box('tw', (1.12,.60,.035), (0,0,2.075), W, e, .008)
    faces = []
    for sy, r in ((-1, 0), (1, PI)) if both else ((-1, 0),):
        f = empty('fc', (0,0,0), e, (0,0,r)); label('पेट्रोल पंप' if not name else 'रोहित', .165, (0,-.326,2.235), (PI/2,0,0), '#ffffff', f, emit=.9*lit)
        box('sc', (.86,.02,.60), (0,-.252,1.47), DGL(), f, .012); box('sf', (.90,.012,.64), (0,-.249,1.47), S, f, .010); tx = []
        for i, (lb, u) in enumerate((('रक्कम','₹'),('लिटर','L'),('दर','₹/L'))):
            z = 1.655-i*.185; label(lb, .052, (-.395,-.268,z+.02), (PI/2,0,0), '#cfd6da', f, align='LEFT', emit=.8*lit); tx.append(digits(vals[i], .118 if i < 2 else .088, (.29,-.268,z-.045), f)); label(u, .050, (.31,-.268,z-.02), (PI/2,0,0), '#cfd6da', f, align='LEFT', emit=.8*lit); box('dv', (.80,.004,.004), (0,-.264,z-.085), simple('#39424a', .5, name='dv'), f, 0)
        faces.append(tx); box('kp', (.20,.012,.24), (.0,-.274,.90), K, f, .008); [box('ky', (.040,.012,.034), (-.055+q*.055,-.282,.98-p*.050), simple('#dfe2e4', .4, name='kyw'), f, .005) for q in range(3) for p in range(4)]
        for s, c, t, bg in ((-1,'#1f8a3c','पेट्रोल','#1f8a3c'),(1,'#1f4fa8','डिझेल','#1f4fa8')):
            box('hl', (.17,.05,.36), (s*.32,-.262,.87), BLACK(.6), f, .015); label(t, .062, (s*.32,-.276,.55), (PI/2,0,0), '#ffffff', f, bg=bg, rough=.4, pad=(.35,.12))
            if not (out == s and sy == -1): gun((s*.32,-.315,.93), (0,0,-PI/2), f, c); hose([(s*.32,-.58,1.075),(s*.36,-.66,.90),(s*.50,-.60,.42),(s*.64,-.44,.38),(s*.70,-.20,.80),(s*.66,-.05,1.70),(s*.60,0,1.98)], parent=f)
    box('ar', (1.40,.09,.05), (0,0,1.99), K, e, .015); return e, faces[0], e
def bollard(x, y, h=.75): cyl('bol', (x,y,0), (x,y,h), .055, paint(YL, .4, .2), None, 18, .01); [cyl('bs', (x,y,h*q), (x,y,h*q+.10), .0565, BLACK(.6), None, 18, 0) for q in (.30,.65)]
def island(x0, x1, y, w=1.25):
    box('is', (x1-x0,w,.17), ((x0+x1)/2,y,.085), PLAS('#b9b6ae', .8), None, .03); n = int((x1-x0)/.30)
    for i in range(n):
        for s in (-1, 1): box('ks', (.30,.012,.13), (x0+.15+i*.30,y+s*w/2,.085), simple('#151515' if i % 2 else YL, .55, name='ks%d' % (i % 2)), None, 0)
# ------------------------------------------------------------------ station
def person_(): pass
def canopy(x=8.8, y=6.2, h=5.3, lit=1.0, night=False, parent=None, cols=((-5.9,2.4),(5.9,2.4),(-5.9,-2.4),(5.9,-2.4)), sign=NAME, lamps=True):
    e = empty('cnp', (0,0,0), parent); W = paint(WH, .3, .3); R = paint(RD, .3, .4); H = .95
    box('dk', (2*x-.1,2*y-.1,.30), (0,0,h+.45), W, e, .02); box('sf', (2*x-.3,2*y-.3,.04), (0,0,h+.02), simple('#eceae4', .55, name='sof'), e, 0)
    for i in range(1, 9): box('sj', (.02,2*y-.3,.045), (-x+i*2*x/9,0,h+.017), simple('#a9a7a0', .6, name='sj'), e, 0)
    for s in (-1, 1):
        box('fr', (2*x+.10,.16,H), (0,s*y,h+.45), R, e, .03); box('fw', (2*x+.13,.17,.17), (0,s*y,h+.45-H/2+.10), W, e, .01); box('fl', (2*x+.02,.03,.05), (0,s*(y+.09),h+.45-H/2+.245), emis('#fff1d6', 5*lit), e, .004)
        box('sr', (.16,2*y+.10,H), (s*x,0,h+.45), R, e, .03); box('sw', (.17,2*y+.13,.17), (s*x,0,h+.45-H/2+.10), W, e, .01); box('sl', (.03,2*y+.02,.05), (s*(x+.09),0,h+.45-H/2+.245), emis('#fff1d6', 5*lit), e, .004)
        label(sign, .62, (0,s*(y+.088),h+.535), (PI/2,0,0 if s < 0 else PI), '#ffffff', e, emit=.55+1.3*lit*(1 if night else .1)); label('रोहित', .60, (s*(x+.088),0,h+.535), (PI/2,0,s*PI/2), '#ffffff', e, emit=.55+1.3*lit*(1 if night else .1))
    for cx, cy in cols: box('co', (.46,.46,h), (cx,cy,h/2), W, e, .03); box('cr', (.50,.50,.95), (cx,cy,.95), R, e, .03); box('cb', (.50,.50,.06), (cx,cy,1.48), CHROME(), e, .01)
    for i in range(5):
        for j in range(3):
            lx, ly = (-x*.8+i*x*.4), (-y*.66+j*y*.66); box('lp', (.95,.62,.03), (lx,ly,h-.015), emis('#fff4e0', (9 if night else 3.2)*lit), e, .006); box('lf', (1.05,.72,.03), (lx,ly,h-.006), CHROME(), e, .006)
    if lamps and lit: [light('AREA', (lx,0,h-.12), (700 if night else 150)*lit, '#fff0da', 3.4, (lx,0,0)) for lx in (-x*.55,0,x*.55)]
    return e
def totem(x=-11.6, y=-9.6, h=6.4, rot=.0, lit=1.0, prices=('104.50','91.00'), sign='रोहित'):
    e = empty('tot', (x,y,0), None, (0,0,rot)); R = paint(RD, .3, .4); W = paint(WH, .3, .3); K = paint(CH_, .35)
    [box('lg', (.16,.20,h), (s*.86,0,h/2), K, e, .02) for s in (-1, 1)]; box('ba', (2.3,.8,.35), (0,0,.17), PLAS('#a9a69d', .8), e, .02); box('tb', (1.9,.34,1.5), (0,0,h-.75), R, e, .05, seg=3)
    for r in (0, PI):
        f = empty('tf', (0,0,0), e, (0,0,r)); label(sign, .62, (0,-.178,h-.60), (PI/2,0,0), '#ffffff', f, emit=.7+.8*lit); label('पेट्रोल पंप', .27, (0,-.178,h-1.16), (PI/2,0,0), '#ffd98a', f, emit=.7+.8*lit)
        for i, (n_, p, c) in enumerate((('पेट्रोल',prices[0],'#1f8a3c'),('डिझेल',prices[1],'#1f4fa8'))):
            z = h-2.05-i*1.02; box('pb', (1.62,.24,.90), (0,0,z), W if r == 0 else W, f, .03); box('pc', (1.62,.012,.30), (0,-.124,z+.27), paint(c, .4), f, .0); label(n_, .235, (0,-.133,z+.275), (PI/2,0,0), '#ffffff', f, emit=.5+.4*lit); box('pd', (1.36,.012,.46), (0,-.124,z-.135), DGL(), f, .01); text(p, .33, (0,-.134,z-.25), (PI/2,0,0), emis('#ff5a1a', 4+3*lit), f, fn=env.SEG7)
        label('२४ तास सुरू', .22, (0,-.128,h-4.02), (PI/2,0,0), '#ffffff', f, bg=RD, emit=.4+.5*lit, pad=(.5,.25))
    return e
def office(x=0, y=11.6, w=11, lit=1.0, sign='कार्यालय'):
    e = empty('off', (x,y,0)); W = paint(WH, .5, .1); R = paint(RD, .35, .3); G = glass('#b9cfd2', .22); FR = paint('#3b4146', .4)
    box('bk', (w,.2,3.5), (0,4.2,1.75), PLAS('#e6e0d2', .8), e, 0); [box('sd', (.2,4.4,3.5), (s*w/2,2.1,1.75), PLAS('#e6e0d2', .8), e, 0) for s in (-1, 1)]; box('rf', (w+.9,5.4,.24), (0,1.9,3.62), W, e, .02); box('fs', (w+1.0,.14,.75), (0,-.86,3.62), R, e, .03); label(sign, .44, (0,-.94,3.64), (PI/2,0,0), '#ffffff', e, emit=.5+.8*lit); box('pl', (w+.8,5.4,.16), (0,1.8,.08), PLAS('#bdb8ac', .8), e, .02); plane_ = box('flr', (w-.2,4.1,.02), (0,2.1,.17), simple('#cfc9bc', .3, name='oflr'), e, 0); box('dd', (w,.16,.55), (0,0,.42), PLAS('#d9d2c2', .8), e, .01)
    for i in range(7): box('mu', (.09,.12,2.75), (-w/2+.05+i*(w-.1)/6,0,1.80), FR, e, .008)
    box('mt', (w,.12,.10), (0,0,3.15), FR, e, .008); box('mb', (w,.12,.08), (0,0,2.45), FR, e, .008); box('gl', (w-.1,.02,2.5), (0,.0,1.95), G, e, 0)
    box('ct', (3.4,.7,1.0), (-1.6,1.9,.68), paint('#8a5a34', .4, .3), e, .02); box('cm', (.52,.05,.34), (-1.2,1.75,1.42), BLACK(.3), e, .01); [box('sh', (2.2,.35,.04), (3.4,3.9,.7+q*.55), paint('#cfcac0', .5), e, .005) for q in range(4)]
    r = np.random.default_rng(3)
    for q in range(4):
        for i in range(9): box('cn', (.13,.12,.26), (2.45+i*.235,3.85,.86+q*.55), paint(['#c8321c','#1f4fa8','#e0a01c','#2b7a4b'][int(r.integers(4))], .35), e, .015)
    if lit: [tubelight((x+q,y+2.0,3.2), 1.5, 0, 8*lit, 70*lit) for q in (-3,0,3)]
    return e
def airpost(x, y): box('ap', (.42,.36,1.35), (x,y,.68), paint('#1f4fa8', .35), None, .04); label('हवा', .17, (x,y-.186,1.10), (PI/2,0,0), '#ffffff'); revolve('dl', [(.001,0),(.10,0),(.11,.015),(.10,.03),(.001,.03)], CHROME(), None, 24, (x,y-.21,.80)); hose([(x+.22,y,.9),(x+.45,y-.1,.5),(x+.40,y-.2,.10),(x+.75,y-.3,.03),(x+1.2,y-.2,.03)])
def surround(hw=False, dry=False, seed=0, far=True):
    """verge, trees, fields, hills behind the station"""
    G = env.soil_mat(0, .2 if dry else .9, '#d9b48e', road=False); plane('gd', -150, 150, -150, 150, -.02, textured('ground-color.jpg', 'ground-normal.jpg', .22, .95, '#a8a070' if not dry else '#c9a878', .85, 'FLAT', .7, vary=.3)); env.rng = np.random.default_rng(11+seed)
    if far: env.treeline(24, 46, 22 if not dry else 9, (-48, 48), (5, 9.5)); env.hills()
    env.poles([(x, -21.5) for x in (-60,-38,-16,6,28,50)])
def fuse(new, name='stat'):
    """join loose static meshes into one"""
    e = empty(name)
    for o in new:
        if o.parent is None and o.type in ('MESH','CURVE') and not o.get('nobake'): m = o.matrix_world.copy(); o.parent = e
    C.view_layer.update(); bake(e); return e
def station(night=False, lit=None, wet=.35, hw=False, dry=False, far=True, off=True, tot=True, rd=True, vals=None, lamps=True, bare=False, sign=NAME, out=None):
    """whole filling station. returns dict(disp=[4 x (empty, texts)], canopy, office, totem, isl)"""
    lit = (1.0 if night else .55) if lit is None else lit; S = dict(disp=[])
    if night: wet = max(wet, .85)
    if rd: road(wet=1.0 if night else 0)
    if hw: road(-26.5); box('med', (180,1.6,.25), (0,-21,.10), PLAS('#b5b1a6', .8), None, .03); [box('mb', (1.5,.5,.55), (x,-21,.45), simple('#4d7a38' if q % 2 else '#5c8a42', .9, name='hdg%d' % (q % 2)), None, .18) for q, x in enumerate(range(-60, 60, 3))]
    if not bare:
        S['fc'] = plane('fc', -15, 15, -11.2, 16.5, 0, slab(wet)); b0 = set(D().objects)
        for x0, x1 in ((-15,-9.5),(9.5,15),(-3.4,3.4)): box('kb', (x1-x0,.8,.16), ((x0+x1)/2,-10.9,.06), PLAS('#b5b1a6', .8), None, .03)
        for y in (-2.4, 2.4):
            island(-7.0, 7.0, y); [bollard(s*6.75, y) for s in (-1, 1)]; box('tb', (.34,.34,.60), (-.35,y,.47), paint('#2b7a4b', .5), None, .04); box('fx', (.16,.16,.46), (.35,y,.42), paint('#d01f14', .3), None, .06); cyl('fxn', (.35,y,.64), (.35,y,.74), .03, BLACK(), None)
        airpost(11.8, 3.0); [arrow(s*5.2, y, 0) for s in (-1, 1) for y in (-5.4, 0)]; S['isl'] = fuse([o for o in D().objects if o not in b0])
        S['canopy'] = canopy(lit=lit, night=night, lamps=False, sign=sign); bake(S['canopy'])
        if lamps and (night or lit > .6): S['lamps'] = [light('AREA', (lx,0,5.15), 700*lit, '#fff0da', 3.4, (lx,0,0)) for lx in (-4.8,0,4.8)]
        for y in (-2.4, 2.4):
            for x in (-3.2, 3.2): e, t, _ = disp((x,y,.17), 0, vals or ('0.00','0.00','104.50' if x < 0 else '91.00'), both=True, lit=lit, out=out if (y < 0 and x < 0) else None); bake(e); S['disp'].append((e, t))
        if off: S['office'] = office(lit=lit); bake(S['office'])
        if tot: S['totem'] = totem(lit=lit); bake(S['totem'])
    plane('gd', -150, 150, -150, 150, -.02, textured('ground-color.jpg', 'ground-normal.jpg', .22, .95, '#a8a070' if not dry else '#c9a878', .85, 'FLAT', .7, vary=.3)); env.rng = np.random.default_rng(11)
    if far: env.treeline(24, 46, 22 if not dry else 9, (-48, 48), (5, 9.5)); env.hills()
    if not hw: env.poles([(x, 20.5) for x in (-60,-38,-16,6,28,50)])
    return S
def drum(loc=(0,0,0), col='#1f4fa8', r=.29, h=.88):
    e = empty('drm', loc); M = paint(col, .35, .3); revolve('d', [(.001,0),(r,0),(r+.008,.01),(r,.02),(r,h*.32),(r+.012,h*.335),(r,h*.35),(r,h*.65),(r+.012,h*.665),(r,h*.68),(r,h-.02),(r+.010,h-.008),(r+.004,h),(r-.012,h),(r-.016,h-.012),(.001,h-.012)], M, e, 56, axis='Z', angle=40); cyl('cp', (.12,.12,h-.012), (.12,.12,h+.006), .03, CHROME(), e, 18); return e
def cone(x, y, z=0): cyl('cn', (x,y,z+.03), (x,y,z+.50), .14, simple('#f0641c', .45, name='conem'), None, 28, .004, .025); box('cb', (.36,.36,.03), (x,y,z+.015), BLACK(.7), None, .01); cyl('cw', (x,y,z+.24), (x,y,z+.33), .094, simple('#f1efe9', .5, name='conew'), None, 28, 0, .070)
def part(frac, loc, parent=None, rot=0, s=1.0):
    """thinner bundle for the odd remainder"""
    o = link(D().objects.new('bundle', env.bundle_mesh(round(.022*frac, 4))), parent); o.location = loc; o.rotation_euler = (0,0,rot); o.scale = (s,)*3; return o
def chair(loc, rot=0, col='#b01c1c'):
    e = empty('chr', loc, None, (0,0,rot)); M = simple(col, .4, coat=.2, name='chair'+col); box('st', (.44,.44,.03), (0,0,.44), M, e, .014); box('bk', (.42,.03,.40), (0,.23,.72), M, e, .014, rot=(-.14,0,0)); [cyl('lg', (sx*.18,sy*.18,.44), (sx*.22,sy*.22,0), .022, M, e, 12, .002, .016) for sx in (-1,1) for sy in (-1,1)]; [tube('ar', [(sx*.21,.20,.62),(sx*.24,.0,.66),(sx*.21,-.18,.62),(sx*.20,-.19,.44)], .015, M, e) for sx in (-1,1)]; return e
def jar(loc, col, r=.075, h=.17):
    """1 litre glass measure; returns liquid object"""
    e = empty('jar', loc); G = glass('#e6f0ee', .35); revolve('g', [(.001,.004),(r,.004),(r+.004,.012),(r+.004,h),(r+.009,h+.003),(r+.001,h+.003),(r,.012),(.001,.010)], G, e, 56, axis='Z'); lq = revolve('l', [(.001,0),(r-.002,0),(r-.002,h*.82),(.001,h*.82)], fuel(col), e, 56, (0,0,.012), axis='Z', angle=30)
    for i in range(1, 5): box('t', (.022,.002,.0022), (0,-(r+.006),.012+h*.82*i/4), simple('#ffffff', .5, emit='#ffffff', es=.5, name='tkw'), e, 0)
    label('१ L', .030, (.0,-(r+.0065),.012+h*.82+.010), (PI/2,0,0), '#ffffff', e, emit=.4); return lq
# ------------------------------------------------------------------ vehicles
def loft(name, secs, fn, mats, parent=None, sub=2):
    """secs: [(x, [(y,z) half ring bottom centre -> top centre])]; mirrored. fn(ix, ir, x, y, z) -> material index of a quad"""
    V, F, M = [], [], []; n = len(secs[0][1]); full = 2*n-2
    for x, p in secs: V += [(x, y, z) for y, z in p]+[(x, -y, z) for y, z in reversed(p[1:-1])]
    k = len(secs)
    for i in range(k-1):
        for j in range(full):
            a, b = i*full+j, i*full+(j+1) % full; q = (a, b, b+full, a+full); F.append(q); c = sum((Vector(V[t]) for t in q), Vector())/4; r = j if j < n-1 else full-1-j; M.append(fn(i, r, c.x, c.y, c.z))
    F += [tuple(range(full)), tuple(range(k*full-1, (k-1)*full-1, -1))]; M += [fn(0, -1, secs[0][0], 0, 0), fn(k-2, -1, secs[-1][0], 0, 0)]
    me = D().meshes.new(name); me.from_pydata(V, [], F); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', M); me.polygons.foreach_set('use_smooth', [True]*len(F)); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = link(D().objects.new(name, me), parent)
    if sub: m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = sub
    return o
def itp(x, tab): xs = [t[0] for t in tab]; return float(np.interp(x, xs, [t[1] for t in tab]))
def ell(name, loc, r, m, parent, seg=24, rot=(0,0,0)):
    o = revolve(name, [(.001,-1)]+[(math.cos(t), math.sin(t)) for t in np.linspace(-1.35, 1.35, 11)]+[(.001,1)], m, parent, seg, loc, rot, axis='Z', angle=80); o.scale = r; return o
def wheel(parent, x, y, R, w, side, rim='#b9bdc1'):
    h = empty('wh', (x,y,R), parent); TY = simple('#151515', .85, name='ty'); RM = simple(rim, .28, .85, name='rm'+rim); hw = w/2; rr = R*.68
    revolve('t', [(rr,-hw*.8),(rr+.02,-hw*.95),(R*.90,-hw),(R*.985,-hw*.72),(R,0),(R*.985,hw*.72),(R*.90,hw),(rr+.02,hw*.95),(rr,hw*.8)], TY, h, 48); revolve('r', [(rr,-hw*.8),(rr-.012,-hw*.70),(rr-.02,0),(rr-.012,hw*.70),(rr,hw*.8)], RM, h, 48); revolve('bk', [(.001,-side*hw*.05),(rr,-side*hw*.05)], simple('#1b1c1e', .7, name='rbk'), h, 32)
    for i in range(5):
        a = i*2*PI/5; c, s = math.cos(a), math.sin(a); box('sp', (rr*.98,.022,.052), (c*rr*.5,side*hw*.55,s*rr*.5), RM, h, .008, rot=(0,-a,0))
    revolve('hb', [(.001,0),(.055,0),(.05,side*.03),(.001,side*.035)], RM, h, 20, (0,side*hw*.55,0)); return h
def car(loc=(0,0,0), rot=0, col='#e9ebec', kind='hatch', plate='MH 12 KR 4071', lamp=0.0, baked=True):
    """nose along +x. returns (empty, wheel hubs)"""
    e = empty('car', loc, None, (0,0,rot)); b = empty('cb', (0,0,0), e); P_ = simple(col, .22, coat=1, name='cp'+col); GL = DGL(); K = BLACK(.55); suv = kind == 'suv'; sed = kind == 'sedan'
    L = {'hatch':1.86,'suv':2.12,'sedan':2.16}[kind]; up = .16 if suv else 0; W = .90 if suv else .845; Rw = .345 if suv else .295; ax = (L-.66, -(L-.68)); hb = {'hatch':.0,'suv':.06,'sedan':.0}[kind]
    zt = [(-L,.80),(-L+.05,.93),(-L+.22,.985 if not sed else .96),(-.4,.955),(.62,.93),(.95,.90),(L-.55,.835),(L-.25,.755),(L-.08,.665),(L,.56)]
    wt = [(-L,.70),(-L+.08,.80),(-L+.35,.95),(-.9,1.0),(.8,1.0),(L-.5,.965),(L-.22,.88),(L-.07,.76),(L,.62)]; zb = [(-L,.36),(-L+.10,.27),(-L+.4,.20),(L-.45,.20),(L-.12,.235),(L,.33)]
    xs = [-L,-L+.04,-L+.14,-L+.32,-L+.6,-1.0,-.6,-.2,.2,.62,.95,L-.66,L-.42,L-.24,L-.11,L-.035,L]; S = []
    for x in xs: w = W*itp(x, wt); t = itp(x, zt)+up+hb*(x > .7); z0 = itp(x, zb)+up*.75; m = (t-z0); S.append((x, [(0,z0),(w*.60,z0),(w*.93,z0+.015),(w*.985,z0+m*.16),(w,z0+m*.40),(w*.998,z0+m*.62),(w*.965,t-.085),(w*.915,t-.018),(w*.80,t+.008),(w*.42,t+.024),(0,t+.028)]))
    bd = loft('body', S, lambda i, r, x, y, z: 1 if 0 <= r <= 2 else 0, (P_, K), b, 2)
    for x in ax:   # wheel arches
        c = cyl('cut', (x,-1.4,Rw+.015), (x,1.4,Rw+.015), Rw+.065, K, None, 40, 0); c.hide_render = True; c.hide_viewport = False; m = bd.modifiers.new('w', 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; c['cut'] = 1; c['nobake'] = 1; c.parent = b
        for s in (-1, 1): shell('al', [(x+(Rw+.066)*math.cos(t), Rw+.015+(Rw+.066)*math.sin(t)) for t in np.linspace(-.25, PI+.25, 20)], s*(W-.32), s*(W*.985), .012, K, b, 0)
    r1 = {'hatch':-L+.10,'suv':-L+.08,'sedan':-1.42}[kind]; H = 1.50+(.26 if suv else 0)-(.03 if sed else 0); b0 = .90+up
    top = [(r1,b0+.03),(r1+.10,b0+.19),(r1+(.30 if not sed else .55),H-.07),(r1+(.62 if not sed else .95),H),(-.25,H+.012),(.10,H-.015),(.34,H-.10),(1.02,b0+.02)] if not suv else [(r1,b0+.05),(r1+.06,b0+.30),(r1+.17,H-.06),(r1+.45,H),(-.1,H+.01),(.22,H-.02),(.44,H-.12),(1.02,b0+.05)]
    S = []; xs = sorted({r1, r1+.05, r1+.12, r1+.22, r1+.36, r1+.55, r1+.85, -.62, -.36, -.30, 0, .16, .34, .55, .76, .92, 1.02})
    for x in xs: t = max(itp(x, top), b0+.02); f = (t-b0)/(H-b0); wb = W*.925*(1-.05*max(0,-x-.9)); wr = wb-.175*f; S.append((x, [(0,b0-.06),(wb*.9,b0-.06),(wb,b0-.02),(wb-.01,b0+.03*f),(wb-.095*f,b0+(t-b0)*.52),(wr+.012,t-.085*f),(wr-.030*f,t-.022*f),(wr-.10*f,t),(wr*.45,t+.022*f),(0,t+.028*f)]))
    def gm(i, r, x, y, z):
        if r < 0 or r <= 2: return 0
        if 3 <= r <= 4:
            if x < r1+.16 or x > .80: return 0
            return 2 if abs(x+.33) < .05 or (abs(x-(r1+.72)) < .07 and not suv and not sed) or (suv and abs(x+1.12) < .06) else 1
        if r >= 7 and (x > .25 or x < r1+(.45 if not sed else .72)): return 1
        return 0
    loft('gh', S, gm, (P_, GL, K), b, 2)
    LH = simple('#eef3f6', .06, coat=1, emit='#fff3d8', es=.35+9*lamp, name='hl%.1f' % lamp); LT = simple('#a50f0c', .12, coat=1, emit='#ff1a0a', es=.5+4*lamp, name='tl%.1f' % lamp); nx = L-.17
    for s in (-1, 1):
        ell('hl', (nx+.022,s*W*.715,.668+up*1.15), (.20,.150,.078), LH, b, rot=(0,.28,s*-.42)); ell('hlb', (nx-.012,s*W*.70,.660+up*1.15), (.205,.152,.088), K, b, rot=(0,.28,s*-.42)); ell('fg', (L-.10,s*W*.62,.40+up), (.05,.06,.04), LH, b)
        ell('tl', (-L+.10,s*W*.80,.86+up*(1.2)), (.11,.10,.16 if not suv else .22), LT, b, rot=(0,0,s*.35)); ell('mr', (.80,s*(W+.085),1.01+up), (.075,.105,.070), P_, b); box('ms', (.05,.12,.03), (.80,s*(W-.02),.975+up), K, b, .01)
        for x in (.80,-.30,-1.12 if not sed else -1.2): tube('dl', [(x+.02,s*W*1.0,.36+up),(x+.0,s*W*1.004,.60+up),(x-.01,s*W*.985,.86+up*1.0)], .0045, K, b, 2)
        for x in (-.10,-.92): box('dh', (.17,.022,.026), (x,s*(W*.992),.80+up), CHROME() if sed or suv else P_, b, .010)
        box('sk', (2*(L-1.05),.03,.07), (0,s*W*.985,.285+up*.8), K, b, .012)
        if suv: tube('rr', [(-1.35,s*.60,H+.045),(-1.2,s*.60,H+.075),(.0,s*.60,H+.075),(.15,s*.60,H+.03)], .014, CHROME(), b)
    ell('gr', (L-.045,0,.56+up), (.045,W*.48,.055), K, b); ell('gl', (L-.03,0,.365+up), (.055,W*.55,.085), K, b); tube('gc', [(L-.02,-W*.42,.60+up),(L+.006,0,.605+up),(L-.02,W*.42,.60+up)], .008, CHROME(), b)
    for x, r in ((L+.018,PI/2),(-L-.018,-PI/2)): box('np', (.012,.46,.105), (x,0,.445+up if x > 0 else .60+up), simple('#f2f1ec', .5, name='npw'), b, .004); label(plate, .075, (x+math.copysign(.008, x),0,.445+up if x > 0 else .60+up), (PI/2,0,r), '#111111', b, fn='Anek-700.ttf')
    hubs = [wheel(e, x, s*(W-.10), Rw, .20, s) for x in ax for s in (-1, 1)]
    if baked: bake(e); [D().objects.remove(o) for o in list(D().objects) if o.get('cut')]
    return e, hubs
def bike(loc=(0,0,0), rot=0, col='#b01818', lamp=0.0, rider=None, off=0, start=1, clip='m_sit_chair_idle_neutral_01'):
    """commuter motorcycle, nose along +x"""
    e = empty('bike', loc, None, (0,0,rot)); b = empty('bb', (0,0,0), e); P_ = simple(col, .22, coat=1, name='cp'+col); K = BLACK(.5); S = CHROME(); EN = simple('#84888b', .4, .8, name='eng'); SE = simple('#17181a', .75, name='seat'); hubs = []
    for x in (.64,-.62):
        h = empty('bw', (x,0,.30), e); hubs.append(h); revolve('t', [(.235,-.03),(.28,-.040),(.30,-.02),(.302,0),(.30,.02),(.28,.040),(.235,.03)], simple('#151515', .85, name='ty'), h, 48); revolve('r', [(.238,-.026),(.222,-.020),(.222,.020),(.238,.026)], S, h, 48); cyl('hb', (0,-.05,0), (0,.05,0), .055, EN, h, 20)
        for i in range(12): a = i*PI/6; cyl('sp', (0,(.02 if i % 2 else -.02),0), (.232*math.cos(a),0,.232*math.sin(a)), .0035, S, h, 6, 0)
        shell('mg', [(x+.335*math.cos(t),.30+.335*math.sin(t)) for t in (np.linspace(.35, 2.3, 14) if x > 0 else np.linspace(.75, 2.95, 16))], -.055, .055, .010, P_, b, .003)
    for s in (-1, 1): tube('fk', [(.64,s*.075,.30),(.52,s*.075,.66),(.43,s*.075,.93)], .018, S, b); cyl('shk', (-.60,s*.10,.32), (-.40,s*.10,.70), .020, S, b, 14); cyl('spr', (-.55,s*.10,.42), (-.44,s*.10,.63), .031, K, b, 14); tube('hb', [(.42,0,.97),(.40,s*.12,1.02),(.36,s*.26,1.06),(.27,s*.35,1.03)], .012, S, b); cyl('gp', (.305,s*.31,1.045), (.235,s*.385,1.015), .018, K, b, 14); tube('ms', [(.37,s*.24,1.055),(.38,s*.29,1.17),(.36,s*.31,1.22)], .006, S, b); ell('mi', (.36,s*.32,1.25), (.02,.062,.045), K, b); cyl('fp', (.06,s*.10,.27), (.06,s*.24,.27), .014, K, b, 12); ell('ind', (.50,s*.17,.86), (.045,.03,.03), simple(AM, .2, emit=AM, es=.5, name='ind'), b); prism('sp', [(-.36,.52),(-.08,.46),(-.03,.66),(-.40,.72)], s*.085, s*.125, P_, b, .015)
    tube('fr', [(.45,0,.90),(.25,0,.72),(.18,0,.42),(.0,0,.26),(-.25,0,.30),(-.62,0,.30)], .022, K, b); tube('fr2', [(.42,0,.86),(-.05,0,.70),(-.45,0,.70),(-.80,0,.74)], .020, K, b)
    S_ = [(x, [(0,z0),(w*.8,z0+.01),(w,z0+.06),(w*.95,z1-.07),(w*.6,z1-.01),(0,z1)]) for x, w, z0, z1 in ((-.10,.075,.74,.83),(-.02,.105,.72,.90),(.14,.140,.72,.975),(.28,.135,.74,.985),(.37,.085,.79,.95),(.41,.045,.82,.91))]; loft('tk', S_, lambda *a: 0, (P_,), b, 2); cyl('cap', (.13,0,.965), (.13,0,.985), .032, S, b, 20)
    S_ = [(x, [(0,z0),(w*.8,z0),(w,z0+.03),(w*.92,z1-.02),(0,z1)]) for x, w, z0, z1 in ((-.80,.07,.80,.85),(-.72,.115,.765,.865),(-.45,.13,.75,.84),(-.18,.115,.74,.815),(-.06,.08,.76,.82))]; loft('st', S_, lambda *a: 0, (SE,), b, 2)
    box('en', (.26,.20,.20), (.06,0,.36), EN, b, .03); [box('fn', (.17,.19,.012), (.14,0,.48+q*.026), EN, b, .003) for q in range(6)]; tube('ex', [(.24,-.07,.50),(.28,-.11,.32),(.10,-.13,.22),(-.2,-.14,.24)], .017, S, b); cyl('exm', (-.18,-.15,.245), (-.80,-.17,.36), .042, S, b, 22); cyl('cc', (.02,-.13,.34), (.02,-.10,.34), .09, EN, b, 26)
    LH = simple('#eef3f6', .06, coat=1, emit='#fff3d8', es=.35+9*lamp, name='hl%.1f' % lamp); ell('hlh', (.50,0,.90), (.085,.11,.10), P_, b); ell('hl', (.545,0,.90), (.055,.088,.078), LH, b); ell('tl', (-.86,0,.80), (.035,.07,.04), simple('#a50f0c', .12, coat=1, emit='#ff1a0a', es=.5+4*lamp, name='tl%.1f' % lamp), b); box('np', (.01,.20,.13), (-.93,0,.62), simple('#f2f1ec', .5, name='npw'), b, .004)
    bake(e)
    if rider: r, arm, _ = people.person(rider, clip, (-.32,0,.37), PI/2, start, off); r.parent = e; r['rider'] = 1
    return e, hubs
def rick(loc=(0,0,0), rot=0, lamp=0.0):
    """black and yellow auto rickshaw, nose along +x"""
    e = empty('rick', loc, None, (0,0,rot)); b = empty('rb', (0,0,0), e); Y = simple('#f2b90f', .35, coat=.6, name='ry'); K = simple('#15171a', .35, coat=.6, name='rk'); GL = glass('#cfdcdc', .25); hubs = [wheel(e, .98, 0, .22, .10, 1, '#d8d8d8')]+[wheel(e, -.78, s*.56, .22, .11, s, '#d8d8d8') for s in (-1, 1)]
    S_ = [(x, [(0,.24),(w*.85,.24),(w,.32),(w,z-.10),(w*.88,z-.02),(0,z)]) for x, w, z in ((-1.33,.54,.93),(-1.30,.62,1.03),(-1.0,.65,1.04),(-.60,.65,1.02),(-.50,.65,.90),(-.44,.65,.46),(-.30,.64,.42),(.40,.60,.42),(.66,.50,.44))]; loft('tb', S_, lambda i, r, x, y, z: 0, (K,), b, 1)
    S_ = [(x, [(0,z0),(w*.7,z0),(w,z0+.10),(w*.98,z1-.10),(w*.80,z1-.01),(0,z1)]) for x, w, z0, z1 in ((.58,.52,.40,1.00),(.72,.50,.36,1.04),(.95,.40,.36,1.00),(1.12,.24,.42,.90),(1.18,.10,.50,.80))]; loft('fc', S_, lambda i, r, x, y, z: 0, (Y,), b, 2); shell('mg', [(.98+.27*math.cos(t),.22+.27*math.sin(t)) for t in np.linspace(.2, 2.9, 14)], -.09, .09, .012, K, b, .003)
    S_ = [(x, [(0,z-.05),(w*.9,z-.05),(w,z-.04),(w*.96,z+.03),(w*.7,z+.09),(0,z+.12)]) for x, w, z in ((-1.34,.55,1.58),(-1.20,.63,1.66),(-.4,.65,1.70),(.40,.62,1.68),(.70,.52,1.62))]; loft('rf', S_, lambda i, r, x, y, z: 0, (Y,), b, 2)
    prism('bk', [(-1.32,.95),(-1.18,.95),(-1.18,1.62),(-1.30,1.60)], -.60, .60, Y, b, .02); prism('ws', [(.74,1.02),(.60,1.62),(.612,1.625),(.752,1.02)], -.47, .47, GL, b, 0); box('se', (.42,1.14,.16), (-.80,0,.66), simple('#5a2a22', .6, name='rse'), b, .05); box('sb', (.10,1.14,.45), (-1.06,0,.95), simple('#5a2a22', .6, name='rse'), b, .04); box('ds', (.30,.46,.12), (.12,0,.66), simple('#17181a', .7, name='seat'), b, .04)
    for s in (-1, 1): tube('pl', [(.72,s*.49,1.0),(.62,s*.50,1.62)], .018, K, b); tube('pr', [(-.42,s*.63,.60),(-.44,s*.63,1.68)], .018, K, b); prism('sd', [(-1.28,.95),(-.72,1.0),(-.86,1.64),(-1.28,1.62)], s*.60, s*.645, Y, b, .01); ell('hl', (1.10,s*.17,.78), (.05,.07,.07), simple('#eef3f6', .06, coat=1, emit='#fff3d8', es=.35+9*lamp, name='hl%.1f' % lamp), b); box('tl', (.02,.10,.14), (-1.345,s*.48,.80), simple('#a50f0c', .12, coat=1, emit='#ff1a0a', es=.5+4*lamp, name='tl%.1f' % lamp), b, .006)
    tube('hd', [(.66,-.24,1.08),(.72,0,1.02),(.66,.24,1.08)], .014, K, b); bake(e); return e, hubs
def tanker(loc=(0,0,0), rot=0, cab='#e8e6df', tank='#f1efe9'):
    """fuel tanker lorry from the tipper chassis, nose +x"""
    e, bd = env.tipper(loc, rot, False, .25, cab)
    for o in list(bd.children_recursive): D().objects.remove(o, do_unlink=True)
    g = empty('tg', (0,0,0), e); T = simple(tank, .22, coat=.8, name='tkp'); R = paint(RD, .3); K = BLACK(.5); S = CHROME(); ry, rz, cz = 1.17, .86, 2.02
    ring = lambda k: [(0,cz-rz*k)]+[(ry*k*math.sin(t), cz-rz*k*math.cos(t)) for t in np.linspace(.35, PI-.35, 11)]+[(0,cz+rz*k)]
    loft('tk', [(x, ring(k)) for x, k in ((-3.52,.35),(-3.50,.72),(-3.42,.92),(-3.25,1.0),(-1.6,1.0),(-1.55,1.0),(0,1.0),(1.55,1.0),(1.72,.92),(1.80,.72),(1.82,.35))], lambda *a: 0, (T,), g, 1)
    for x in (-3.0,-1.55,.0,1.45): revolve('bn', [(1.0,-.03),(1.012,-.03),(1.012,.03),(1.0,.03)], S, g, 48, (x,0,cz), (0,0,PI/2)).scale = (ry,1,rz)
    for s in (-1, 1): box('st', (4.6,.02,.26), (-.8,s*(ry+.002),cz-.42), R, g, .004).rotation_euler.x = s*-.0; label('रोहित पेट्रोल पंप' , .50, (-.75,s*(ry+.020),cz+.10), (PI/2,0,0 if s < 0 else PI), '#b3261a', g); label('ज्वलनशील', .24, (-.75,s*(ry+.022),cz-.42), (PI/2,0,0 if s < 0 else PI), '#ffffff', g); box('sg', (4.6,.04,.34), (-.8,s*1.10,.80), K, g, .01)
    box('wk', (4.6,.5,.05), (-.8,0,cz+rz+.05), K, g, .01); [cyl('mh', (x,0,cz+rz+.05), (x,0,cz+rz+.17), .24, S, g, 28, .01) for x in (-2.4,-.8,.8)]; [tube('rl', [(-3.1,s*.32,cz+rz),(-3.1,s*.32,cz+rz+.35),(1.5,s*.32,cz+rz+.35),(1.5,s*.32,cz+rz)], .018, S, g, 2, False) for s in (-1, 1)]; [box('ld', (.03,.44,.03), (-3.62,.55,.95+i*.26), S, g, .005) for i in range(8)]; [box('lr', (.03,.03,2.2), (-3.62,.55+s*.22,1.95), S, g, .005) for s in (-1, 1)]
    box('cr', (4.8,1.5,.16), (-.85,0,1.17), K, g, .01); bake(g)
    TY = simple('#17181a', .8, name='ty'); RM = simple('#b9bdc1', .35, .8, name='rm#b9bdc1')
    for o in [e]+list(e.children_recursive):
        if o.type == 'MESH':
            for i, m in enumerate(o.data.materials):
                if m and m.name.startswith('rub'): o.data.materials[i] = TY
                elif m and m.name.startswith('trim'): o.data.materials[i] = RM
    return e, []
def run(v, f0, x0, f1, x1, ease=False, R=.30):
    """drive along the heading: linear, or easing to a stop"""
    e, hubs = v
    if ease: return sets.drive(e, hubs, f0, x0, f1, x1, R)
    d = Vector((math.cos(e.rotation_euler[2]), math.sin(e.rotation_euler[2]), 0)); p = Vector(e.location)
    for f, s in ((f0,x0),(f1,x1)):
        e.location = p+d*s; e.keyframe_insert('location', frame=f)
        for h in hubs: h.rotation_euler = (0,s/R,0); h.keyframe_insert('rotation_euler', frame=f)
    linear(e); [linear(h) for h in hubs]
CARS = ('#e9ebec','#8f1a16','#5d666d','#1d3c66','#d8d3c6','#2a2c2f')
# ------------------------------------------------------------------ money: one bundle = 100 x ₹500 = ₹50,000
def cash(n, loc=(0,0,0), cols=2, rows=1, rot=0, s=1.0): return env.stack(loc, n, (cols, rows), rot, None, s)
def pallet(nx=10, ny=10, nz=3, loc=(0,0,0), s=1.0, seed=0):
    r = np.random.default_rng(seed); e = empty('plt', loc); return e, [env.bundle(((i-(nx-1)/2)*.156*s+r.normal(0,.0015),(j-(ny-1)/2)*.071*s+r.normal(0,.0012),k*.0229*s), r.normal(0,.02), e, s) for k in range(nz) for j in range(ny) for i in range(nx)]
def coin(loc=(0,0,0), rot=(0,0,0), v='1', r=.055, parent=None):
    e = empty('cn', loc, parent, rot); m = simple('#c4a35a' if v == '1' else '#b9bdc1', .28, 1.0, name='coin'+v); revolve('c', [(.001,-.004),(r*.86,-.004),(r*.90,-.006),(r,-.005),(r,.005),(r*.90,.006),(r*.86,.004),(.001,.004)], m, e, 56, axis='Z', angle=30); [label('₹'+{'1':'१','40p':'०.४०'}.get(v, v), r*(1.0 if v == '1' else .74), (0,0,s*.0046), (0 if s > 0 else PI,0,0), '#4a3714' if v == '1' else '#2c3033', e) for s in (1, -1)]; return e
def fuel(col, op=.0):
    def f(): n = N('fuel'); n.p(Base_Color=srgb(col), Roughness=.03, Coat_Weight=1.0, Emission_Color=srgb(col), Emission_Strength=.22, Specular_IOR_Level=.7); return n.m
    return mat(('fuel', col), f)
def vat(loc, r=.62, h=2.0, col='#e8a21c', ticks=5, name='पेट्रोल', bg='#1f8a3c'):
    """glass measuring drum; returns liquid object (scale z 0..1)"""
    e = empty('vat', loc); G = glass('#e6f0ee', .30); revolve('gl', [(r,.05),(r,h),(r+.018,h),(r+.018,.05)], G, e, 72, axis='Z'); revolve('bs', [(.001,0),(r+.05,0),(r+.05,.07),(.001,.07)], paint(CH_, .3), e, 72, axis='Z'); revolve('rm', [(r-.01,h),(r+.035,h),(r+.035,h+.04),(r-.01,h+.04)], CHROME(), e, 72, axis='Z')
    lq = revolve('lq', [(.001,0),(r-.012,0),(r-.012,h-.09),(.001,h-.09)], fuel(col), e, 72, (0,0,.072), axis='Z', angle=30)
    for i in range(1, ticks+1): z = .072+(h-.09)*i/ticks; a = -.62; box('tk', (.10,.006,.012), ((r+.022)*math.sin(a),-(r+.022)*math.cos(a),z), simple('#ffffff', .5, emit='#ffffff', es=.6, name='tkw'), e, 0, rot=(0,0,a)); label('०१२३४५'[i]+',०००', .125, ((r+.035)*math.sin(-.22),-(r+.035)*math.cos(-.22),z), (PI/2,0,-.22), '#ffffff', e, emit=.6)
    label(name, .15, (.10,-(r+.09),.16), (PI/2,0,0), '#ffffff', e, bg=bg, emit=.35, pad=(.4,.16)); return e, lq
def genset(loc=(0,0,0), rot=0):
    e = empty('gen', loc, None, (0,0,rot)); G = dusty('#2f7d4f', .4, .3, coat=.3, name='gen', top=1.2); K = BLACK(.55)
    box('sk', (2.5,1.0,.16), (0,0,.10), K, e, .02); box('bd', (2.4,.95,1.25), (0,0,.82), G, e, .035, seg=3); box('tp', (2.46,1.0,.08), (0,0,1.48), G, e, .02)
    for i in range(12): box('lv', (.55,.03,.022), (.72,-.485,.45+i*.068), K, e, .004, rot=(.5,0,0))
    for x in (-.80,-.12): box('dr', (.62,.012,1.0), (x,-.480,.80), G, e, .01); box('hd', (.03,.03,.14), (x+.24,-.50,.82), CHROME(), e, .006)
    box('pn', (.34,.02,.26), (-.80,-.492,1.10), K, e, .008); box('ps', (.20,.006,.09), (-.80,-.505,1.15), emis('#7dffb0', 2.5), e, .002); [box('pl', (.03,.008,.03), (-.88+q*.05,-.505,1.04), emis(c, 3), e, .004) for q, c in enumerate(('#ff3b20','#ffc020','#30ff60'))]; label('जनरेटर', .19, (-.12,-.492,1.18), (PI/2,0,0), '#ffffff', e); cyl('ex', (.95,.1,1.5), (.95,.1,1.95), .055, K, e, 18); tube('ex2', [(.95,.1,1.93),(.95,.1,2.05),(1.05,.1,2.12)], .052, K, e); return e
def puffs(loc, f0, f1, n=9, col='#8d8f92', s=.16, rise=1.1):
    im = os.path.join(AS, 'tex', 'puff.png'); r = np.random.default_rng(3)
    for i in range(n):
        c = card(im, 1, 1, loc, (PI/2,0,0), None, 0, .9, True, 'puff'); ph = i/n
        for q in range(0, int(f1-f0)+3, 2): u = (q/40+ph) % 1; c.location = (loc[0]+.35*u+.10*math.sin(i+u*4),loc[1]+.02*i/n,loc[2]+rise*u); k = s*(.5+2.6*u)*min(1, (1-u)*4); c.scale = (k,k,k); c.rotation_euler = (PI/2,u*1.2+i,0); [c.keyframe_insert(p, frame=f0+q) for p in ('location','scale','rotation_euler')]
        linear(c)
def weight(txt='₹८० लाख\nकर्ज', s=1.0, col='#2b2e33'):
    e = empty('wt'); M = simple(col, .42, .75, name='iron', bump=0); prism('w', [(-.17*s,0),(.17*s,0),(.125*s,.215*s),(-.125*s,.215*s)], -.12*s, .12*s, M, e, .014*s, seg=3); tube('r', [(-.055*s,0,.205*s),(-.05*s,0,.275*s),(0,0,.30*s),(.05*s,0,.275*s),(.055*s,0,.205*s)], .013*s, M, e, 5); label(txt, .058*s, (0,-.1215*s,.105*s), (PI/2,0,0), '#ffffff', e); return e
def bankmini(loc=(0,0,0), s=1.0, sign='बँक', col='#e8dfc8', rf='#8c2f22'):
    e = empty('bk', loc); e.scale = (s,)*3; C_ = PLAS(col, .7); box('b', (.62,.36,.05), (0,0,.025), C_, e, .006); box('b2', (.56,.31,.04), (0,0,.07), C_, e, .005); box('bd', (.46,.22,.27), (0,.03,.22), PLAS('#d3c6a6', .7), e, .004); [cyl('c', (-.21+q*.105,-.115,.09), (-.21+q*.105,-.115,.355), .021, C_, e, 22, .004) for q in range(5)]; box('ar', (.54,.31,.05), (0,0,.38), C_, e, .005); prism('pd', [(-.29,.405),(.29,.405),(0,.535)], -.155, .155, simple(rf, .5, name='prf'), e, .006); box('dr', (.09,.01,.16), (0,-.083,.17), simple('#3b2415', .5, name='bdr'), e, .003); label(sign, .062, (0,-.158,.381), (PI/2,0,0), '#5a1d12', e); return e
def oilco(loc=(0,0,0), s=1.0):
    e = empty('oc', loc); e.scale = (s,)*3; W = paint('#e9e6dc', .35); S = CHROME(); R = paint('#1f4fa8', .35); box('b', (.66,.40,.04), (0,0,.02), PLAS('#a7a59d', .8), e, .006)
    for x, y, r, h in ((-.20,.05,.105,.26),(.03,.08,.105,.26)): cyl('t', (x,y,.04), (x,y,.04+h), r, W, e, 40, .006); revolve('tp', [(.001,.03),(r*.6,.022),(r,.0)], W, e, 40, (x,y,.04+h), axis='Z'); revolve('bn', [(r+.001,0),(r+.004,0),(r+.004,.03),(r+.001,.03)], R, e, 40, (x,y,.04+h*.72), axis='Z')
    for x, h in ((.20,.46),(.265,.36)): cyl('st', (x,.08,.04), (x,.08,.04+h), .022, S, e, 20, .003); [box('rg', (.075,.075,.006), (x,.08,.04+h*q), R, e, .002) for q in (.35,.65,.95)]
    tube('p1', [(-.20,-.06,.09),(-.05,-.09,.09),(.10,-.06,.09),(.20,.05,.12)], .010, S, e); tube('p2', [(-.20,-.06,.13),(-.02,-.10,.13),(.15,-.05,.15),(.265,.06,.18)], .008, R, e); box('sg', (.60,.012,.10), (0,-.17,.10), R, e, .006); label('ऑइल कंपनी', .072, (0,-.177,.101), (PI/2,0,0), '#ffffff', e); return e
def wallet(loc=(0,0,0), rot=0, notes=3):
    """open leather wallet lying on the table; returns (empty, notes)"""
    e = empty('wal', loc, None, (0,0,rot)); L_ = textured('fabric-color.jpg', 'fabric-normal.jpg', 6, .5, '#4a2614', .95, name='lth'); N_ = []
    box('a', (.25,.095,.010), (0,-.052,.005), L_, e, .004, seg=3); box('b', (.25,.095,.010), (0,.056,.026), L_, e, .004, rot=(.38,0,0), seg=3); box('c', (.25,.012,.010), (0,.0,.007), L_, e, .004); [box('k', (.10,.052,.002), (-.055,-.042-q*.010,.0115+q*.001), simple(c, .35, coat=.5, name='crd'+c), e, .001) for q, c in enumerate(('#1f4fa8','#d9a520','#9aa0a5'))]
    for i in range(notes): o = env.note_sheet(e, .10); o.location = (.01*i,.050+.004*i,.050+.003*i); o.rotation_euler = (.38,0,.02*i); N_.append(o)
    return e, N_
def sheet_(name, w, loc=(0,0,0), rot=0, ar=None, parent=None):
    from PIL import Image
    im = Image.open(f'{UI}/{name}.png'); ar = ar or im.size[1]/im.size[0]; return card(f'{UI}/{name}.png', w, w*ar, loc, (0,0,rot), parent, rough=.8)
def onp(o, z, loc, rot=0): pass

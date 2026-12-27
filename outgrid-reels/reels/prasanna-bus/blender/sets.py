"""Sets and props of the prasanna-bus reel: AC sleeper coach (outside + cabin), highway, toll, depot, berth trays, money props.
Builds on reels/bhau-kamavar/blender/sets.py (-> boring-business -> jcb-hisab library)."""
import sys, os, importlib.util
_h = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('bksets', _h+'/../../bhau-kamavar/blender/sets.py'); BK = importlib.util.module_from_spec(_s); sys.modules['bksets'] = BK; _s.loader.exec_module(BK)
from bksets import *
HERE = _h; UI = os.path.join(HERE, '../ui'); os.makedirs(UI, exist_ok=True); POP = lambda w='ExtraBold': os.path.join(FONTS, f'Poppins-{w}.ttf')
NAME = 'Prasanna Travels'; NAVY, ORG, SKY_, PEARL = '#142f6e', '#f07a1c', '#4fa3dc', '#f4f2ec'
# ------------------------------------------------------------------ bus
X0, X1, ZB = -6.12, 6.20, .36; AX = (3.55, -2.75); WR = .52
def livery():
    """side artwork, u = length (rear -> front), v = height"""
    p = os.path.join(UI, 'livery.png')
    if os.path.exists(p): return p
    W, H = 4096, 1160; S = 2; im = Image.new('RGB', (W, H), PEARL); d = ImageDraw.Draw(im); q = lambda x, z: ((x-X0)/(X1-X0)*W, H-(z-.2)/3.6*H)
    def top(x): # upper edge of the navy field: high at the tail, level along the skirt, sweeping down to the front bumper
        t = np.clip((x+6.2)/2.6, 0, 1); a = 3.75*(1-t)**1.7+1.47*(1-(1-t)**1.7); f = np.clip((x-3.9)/2.3, 0, 1); return a*(1-f)+(.62)*f if x > 3.9 else a
    xs = np.linspace(X0-.1, X1+.1, 500)
    for off, col in ((.30, SKY_), (.20, PEARL), (.16, ORG), (.03, PEARL), (0, NAVY)): d.polygon([q(x, top(x)+off*(.35+.65*np.clip((-x+1)/5, 0, 1)+.5*np.clip((x-3.6)/2, 0, 1))) for x in xs]+[q(X1+.1, 0), q(X0-.1, 0)], fill=col)
    for i in range(7): d.line([q(x, .52+.05*i+.10*math.sin(x*.7)) for x in xs], fill='#1b3f8c', width=3)
    im.save(p); return p
def winpng(k=0):
    """six lit sleeper windows: warm berth light, curtains, pillows"""
    p = os.path.join(UI, f'win{k}.png')
    if os.path.exists(p): return p
    W, H = 3072, 300; r = np.random.default_rng(5+k); im = Image.new('RGB', (W, H), '#0a0c10'); d = ImageDraw.Draw(im); w = W//6
    for i in range(6):
        on = r.uniform(.55, 1.0) if r.random() > .12 else .12; y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, w-26)[None]; g = (1.0-.55*y)*(.65+.35*np.exp(-((x-r.uniform(.3,.7))/.35)**2))*on
        a = np.stack([255*g, 196*g, 118*g], -1); cu = r.uniform(.16, .34); side = x < cu if r.random() < .5 else x > 1-cu; f = .55+.45*np.sin(x*92+r.uniform(0, 6)); cc = np.stack([(58+30*f)*g*1.1, (92+45*f)*g*1.1, (176+60*f)*g*1.1], -1)*np.ones_like(a); a = np.where((side*np.ones_like(g, bool))[..., None], cc, a)
        im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (i*w+13, 0)); 
        if r.random() < .7: X = i*w+int(w*r.uniform(.42, .6)); d.rounded_rectangle([X, H-62, X+130, H-14], 22, fill=tuple(int(c*on) for c in (214, 196, 170)))
    im.save(p); return p
def decal(png, x0, x1, z0, z1, y, side, es, rough=.08, parent=None):
    """picture plane on a bus side (side +1 = left / +y); u always runs rear -> front"""
    m = mat(('dec', png, es), lambda: (lambda n: (lambda t: (n.p(Base_Color=(.012,.014,.018,1), Roughness=rough, Coat_Weight=1.0, Coat_Roughness=.03, Emission_Color=t.outputs[0], Emission_Strength=es), n.m)[1])(n.tex(png, n.coord('UV'))))(N('dec')))
    return mesh('dec', [(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)], [(0,1,2,3)], m, parent, False, uv=[(0,0),(1,0),(1,1),(0,1)])
def bus(loc=(0,0,0), rot=0, lit=1.0, heads=1.0, beams=False, tail=1.0, bake_=True, door=0, spin=None):
    """13 m AC sleeper coach, nose along +x. returns (empty, wheel hubs)"""
    e = empty('bus'); b = empty('body', (0,0,0), e); hubs = []
    K = simple('#0d0e10', .5, name='bk'); GL = simple('#07090c', .04, coat=1, name='bgl'); CH = simple('#c9ccd0', .18, .95, name='bch'); RB = simple('#141414', .85, name='brb'); RM = simple('#b9bdc2', .30, .85, name='brm'); W_ = simple(PEARL, .28, coat=.8, name='bwh'); NV = simple(NAVY, .25, coat=.8, name='bnv'); OR = simple(ORG, .25, coat=.8, name='bor')
    def paint():
        n = N('livery'); v = n.coord('Object'); m = n.add('Mapping'); n.set(m.inputs[0], v); s = n.add('SeparateXYZ'); n.set(s.inputs[0], v); c = n.add('CombineXYZ'); n.set(c.inputs[0], n.math('DIVIDE', n.math('SUBTRACT', s.outputs[0], X0), X1-X0)); n.set(c.inputs[1], n.math('DIVIDE', n.math('SUBTRACT', s.outputs[2], .2), 3.6))
        t = n.tex(livery(), c.outputs[0]); t.extension = 'EXTEND'; d = n.math('MULTIPLY', n.math('SUBTRACT', 1.0, n.math('DIVIDE', s.outputs[2], 1.1), True), n.math('MULTIPLY', n.noise(3, 6, .65, v), .5), True)
        n.p(Base_Color=n.mix(d, t.outputs[0], srgb('#6d5d4c')), Roughness=.30, Coat_Weight=.9, Coat_Roughness=.05); return n.m
    P_ = mat(('livery',), paint)
    prof = [(5.98,.36),(6.14,.48),(6.20,.95),(6.17,1.35),(6.06,1.80),(5.80,2.75),(5.60,3.35),(5.42,3.60),(5.10,3.72),(4.6,3.76),(-5.6,3.76),(-5.92,3.70),(-6.05,3.50),(-6.10,2.4),(-6.12,1.1),(-6.06,.48),(-5.95,.36)]
    o = prism('shell', prof, -1.29, 1.29, P_, b, 0)
    cut = [cyl('cut', (x,-2,WR+.02), (x,2,WR+.02), .66, K, None, 40, 0) for x in AX]
    for i, c in enumerate(cut): m = o.modifiers.new('c%d' % i, 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c; m.solver = 'EXACT'
    m = o.modifiers.new('b', 'BEVEL'); m.width = .13; m.segments = 5; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(60); C.view_layer.update(); me = D().meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; me.materials.clear(); me.materials.append(P_); me.polygons.foreach_set('material_index', [0]*len(me.polygons)); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(28))
    for c in cut: D().objects.remove(c)
    for x in AX:
        box('well', (1.30,1.9,.66), (x,0,.85), K, b, 0)
        for s in (1, -1):
            jcb.tyre('bw', WR, .28, .30, 46, e, (x,s*1.10,WR), RB, RM, CH, False, s); hubs.append(e.children[-1]); tube('arch', [(x+.675*math.cos(t), s*1.292, WR+.02+.675*math.sin(t)) for t in np.linspace(-.2, PI+.2, 22)], .018, K, b, 2)
            if x < 0: jcb.tyre('bw2', WR, .28, .30, 46, e, (x,s*.78,WR), RB, RM, CH, False, s); hubs.append(e.children[-1])
    # side glass: two continuous dark bands, berth windows behind them
    for s in (1, -1):
        y = s*1.292; xa, xb = -4.55, 5.42
        for k, (z0, z1) in enumerate(((1.62,2.30),(2.62,3.30))):
            x_end = xb if k else (4.15 if s > 0 else 5.55); prism('band', [(xa,z0),(x_end-.05,z0),(x_end-(.0 if k == 0 else .16),z1),(xa+.30,z1)], y-.006*s, y+.012*s, GL, b, .004)
            decal(winpng(k+(0 if s > 0 else 2)), xa+.42, 4.05, z0+.05, z1-.05, y+.0145*s, s, 1.15*lit+.02, parent=b)
            for i in range(1, 6): box('seam', (.028,.006,z1-z0), (xa+.42+i*(4.05-xa-.42)/6, y+.015*s, (z0+z1)/2), K, b, 0)
        for x in (-5.0,-1.95,-.70,.55,1.80,2.82,4.28): box('pan', (.012,.008,.86), (x,y,.92), K, b, 0)
        for x in (-1.95,-.70,.55,1.80): box('lch', (.16,.014,.035), (x+.62,y,.60), CH, b, .004)
        box('rail', (8.2,.012,.018), (-.35,y+.004*s,1.44), CH, b, 0); [box('skirt', (x1-x0,.02,.05), ((x0+x1)/2,s*1.285,.40), K, b, 0) for x0, x1 in ((-6.0,AX[1]-.66),(AX[1]+.66,AX[0]-.66),(AX[0]+.66,6.0))]
        for x in (-5.6,-4.0,-1.4,.1,1.6,4.6): box('mk', (.09,.02,.035), (x,y,.56), simple('#ff9a1f', .3, emit='#ff8a10', es=2.5*tail+.05, name='mk%.1f' % tail), b, .006)
        label(NAME, .47, (.40,y+.012*s,.955), (PI/2,0,0 if s < 0 else PI), '#ffffff', b, fn=POP('ExtraBold'), rough=.3, emit=.10*lit); label('AC SLEEPER', .27, (-5.28,y+.012*s,2.05), (PI/2,0,0 if s < 0 else PI), '#ffffff', b, fn=POP('Bold'), rough=.3, emit=.08*lit) if False else None
        label('AC SLEEPER', .20, (-.2,y+.010*s,2.46), (PI/2,0,0 if s < 0 else PI), NAVY, b, fn=POP('Bold'), rough=.3)
        # mirrors on front arms
        tube('arm', [(5.55,s*1.15,3.40),(6.05,s*1.38,3.36),(6.30,s*1.46,3.10),(6.30,s*1.46,2.92)], .035, K, b, 4); box('mir', (.13,.24,.62), (6.30,s*1.46,2.62), K, b, .05, seg=3); box('mirg', (.01,.19,.52), (6.232,s*1.46,2.62), simple('#8fa6b4', .05, .9, name='mirg'), b, .004)
    # driver door / passenger door
    prism('drv', [(4.55,1.62),(5.62,1.62),(5.42,2.30),(4.55,2.30)], -1.300, -1.290, GL, b, 0)
    prism('door', [(4.42,.52),(5.32,.52),(5.32,2.50),(4.42,2.50)], 1.286, 1.302, GL, b, .01); [box('df', (.03,.02,2.0), (x,1.305,1.51), CH, b, .004) for x in (4.42,4.87,5.32)]; [box('df', (.92,.02,.03), (4.87,1.305,z), CH, b, .004) for z in (.52,2.50)]
    # front
    fr = lambda z: np.interp(z, [.95,1.35,1.80,2.75,3.35,3.60], [6.20,6.17,6.06,5.80,5.60,5.42])
    def panel(z0, z1, w, m, off=.012, th=.02, n=6, bev=.008, wt=None):
        zs = np.linspace(z0, z1, n); pts = [(fr(z)+off, z) for z in zs]+[(fr(z)+off-th, z) for z in zs[::-1]]; return prism('fp', pts, -w/2, w/2, m, b, bev)
    panel(1.62, 3.02, 2.34, GL, .010, .05); panel(3.07, 3.44, 2.10, K, .012, .05)
    ws = mat(('wsin', lit), lambda: (lambda n: (n.p(Base_Color=(.01,.012,.015,1), Roughness=.05, Coat_Weight=1, Emission_Color=srgb('#ffcf95'), Emission_Strength=n.math('MULTIPLY', n.ramp(n.noise(1.6, 3, .5, n.coord('Object')), .45, .75), .22*lit)), n.m)[1])(N('wsin'))); panel(1.80, 2.92, 2.14, ws, .016, .01)
    label(NAME, .245, (fr(3.25)+.030,0,3.255), (PI/2-.30,0,PI/2), '#ffb43a', b, fn=POP('Bold'), emit=.5+2.6*lit)
    label(NAME, .20, (fr(1.46)+.020,0,1.455), (PI/2-.20,0,PI/2), NAVY, b, fn=POP('ExtraBold'), rough=.3)
    for s in (1, -1): tube('wip', [(fr(1.66)+.03,s*.10,1.66),(fr(2.0)+.045,s*.45,2.02),(fr(2.42)+.045,s*.82,2.40)], .012, K, b, 2)
    hl = emis('#fff2d8', 26*heads) if heads else simple('#dfe6ea', .1, coat=1, name='hloff'); dr = emis('#eaf4ff', 9*heads) if heads else simple('#dfe6ea', .1, coat=1, name='hloff')
    for s in (1, -1):
        prism('hc', [(.42,.80),(1.17,.86),(1.20,1.24),(.62,1.10)], 0, .05, GL, b, .02, loc=(6.165,0,0), rot=(0,0,PI/2) if s > 0 else (0,0,PI/2)) if False else None
        v = [(6.215,s*.46,.84),(6.215,s*1.13,.84),(6.19,s*1.16,1.22),(6.195,s*.66,1.12)]; mesh('hc', v+[(x-.05,y,z) for x,y,z in v], [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], GL, b, True, .012)
        for y, r in ((.74,.095),(.98,.110)): cyl('hl', (6.20,s*y,.975), (6.226,s*y,.975), r, CH, b, 24, .004); cyl('hl2', (6.21,s*y,.975), (6.231,s*y,.975), r*.80, hl, b, 24, .004)
        tube('drl', [(6.226,s*.52,.865),(6.226,s*1.10,.865),(6.212,s*1.13,1.16)], .012, dr, b, 2); cyl('fog', (6.16,s*.98,.60), (6.20,s*.98,.60), .065, hl if heads else CH, b, 20, .004)
        box('ind', (.02,.13,.05), (6.205,s*1.03,1.165), simple('#ff9a1f', .3, emit='#ff8a10', es=1.2*heads, name='ind%.1f' % heads), b, .008)
        if beams: light('SPOT', (6.35,s*.86,.98), 1900*heads, '#fff0d2', .15, (34,s*1.6,-.2), b, 46, 1.0)
    box('grl', (.03,.80,.34), (6.200,0,.98), K, b, .02); [box('gb', (.02,.76,.016), (6.222,0,.86+i*.058), CH, b, .003) for i in range(5)]; box('nb', (.012,.56,.13), (6.185,0,.62), simple('#f4f4ef', .5, name='plate'), b, .006); label('MH 00 PT 0036', .085, (6.194,0,.62), (PI/2,0,PI/2), '#101214', b, fn=POP('Bold')); box('chin', (.10,2.2,.05), (6.10,0,.42), OR, b, .015)
    # rear
    box('rg', (.03,2.05,.72), (-6.085,0,2.95), GL, b, .02); label(NAME, .215, (-6.125,0,2.20), (PI/2,0,-PI/2), '#ffffff', b, fn=POP('ExtraBold'), rough=.3, emit=.12*lit); label('AC SLEEPER', .15, (-6.105,0,2.95), (PI/2,0,-PI/2), '#ffb43a', b, fn=POP('Bold'), emit=.3+1.2*lit)
    [box('lv', (.02,1.5,.030), (-6.125,0,1.02+i*.075), K, b, .004) for i in range(9)]; tl = simple('#a00808', .2, coat=1, emit='#ff1206', es=5.5*tail+.12, name='tl%.1f' % tail); am = simple('#c06a10', .2, coat=1, emit='#ff8a10', es=1.6*tail+.05, name='ta%.1f' % tail)
    for s in (1, -1): box('tl', (.03,.15,.62), (-6.118,s*1.06,1.42), tl, b, .03, seg=3); box('tl2', (.03,.15,.18), (-6.122,s*1.06,.92), am, b, .02); box('tl3', (.03,.30,.05), (-6.10,s*.80,3.50), tl, b, .01)
    box('nb', (.012,.50,.12), (-6.13,0,.74), simple('#f4f4ef', .5, name='plate'), b, .006); label('MH 00 PT 0036', .075, (-6.138,0,.74), (PI/2,0,-PI/2), '#101214', b, fn=POP('Bold')); box('rb', (.14,2.46,.18), (-6.07,0,.50), NV, b, .04)
    # roof AC
    box('ac', (2.7,1.75,.20), (-.2,0,3.84), W_, b, .07, seg=3); [cyl('fan', (x,0,3.90), (x,0,3.955), .30, K, b, 28) for x in (-1.1,-.2,.7)]; box('hat', (.7,.7,.06), (3.2,0,3.78), W_, b, .02)
    if bake_: bake(e)
    e.location = loc; e.rotation_euler = (0,0,rot); C.view_layer.update(); return e, hubs   # moved only now: the wheel-arch cutters work in world space
def roll(e, hubs, f0, f1, v, y=None, lin=True):
    """constant speed v (m per frame) along the nose, wheels turning"""
    d = Vector((math.cos(e.rotation_euler[2]), math.sin(e.rotation_euler[2]), 0)); p = Vector(e.location)
    for f in (f0, f1):
        e.location = p+d*v*(f-f0); e.keyframe_insert('location', frame=f)
        for h in hubs: h.rotation_euler = (0, v*(f-f0)/WR, 0); h.keyframe_insert('rotation_euler', frame=f)
    linear(e); [linear(h) for h in hubs]
def toy(loc, rot=0, s=.045, lit=.8, heads=.35, parent=None):
    """table-top model of the same bus"""
    e, h = bus((0,0,0), 0, lit, heads); e.parent = parent; e.location = loc; e.rotation_euler = (0,0,rot); e.scale = (s,)*3; return e, h
# ------------------------------------------------------------------ highway
def asphalt(wet=.0, col='#3a3c40'):
    def f():
        n = N('asph'); v = n.coord('Object'); a = n.noise(60, 3, .7, v); b_ = n.noise(.35, 6, .65, n.coord('Object', (.12,1,1))); c = n.mix(n.math('MULTIPLY', b_, .5), srgb(col), srgb('#2c2d31')); c = n.mix(n.math('MULTIPLY', n.ramp(a, .55, .75), .16), c, srgb('#8a8a86')); n.p(Base_Color=c, Roughness=n.math('SUBTRACT', .72, n.math('MULTIPLY', n.ramp(b_, .45, .62), .45*wet), True), Specular_IOR_Level=.5); n.bump(a, .22, .006); return n.m
    return mat(('asph', wet, col), f)
def highway(x0=-160, x1=260, wet=.6, trees=True, seed=2, signs=True):
    """dual carriageway along x; our side 0 < y < 8, median at y<0"""
    r = np.random.default_rng(seed); plane('rd', x0, x1, .3, 8.6, 0, asphalt(wet)); plane('rd2', x0, x1, -12, -3.3, 0, asphalt(wet)); plane('gr', x0-200, x1+300, -260, 260, -.10, textured('ground-color.jpg', 'ground-normal.jpg', .25, .95, '#8f8256', .7)); W = simple('#e9e7de', .6, name='mark'); Y = simple('#e6b422', .6, name='marky')
    plane('l1', x0, x1, .62, .76, .004, Y); plane('l2', x0, x1, 8.02, 8.16, .004, W); plane('l3', x0, x1, -3.75, -3.61, .004, Y); plane('l4', x0, x1, -11.6, -11.46, .004, W)
    v, f = [], []
    for yy in (4.33, -7.6):
        for x in np.arange(x0, x1, 9.0): k = len(v); v += [(x,yy-.075,.004),(x+3.2,yy-.075,.004),(x+3.2,yy+.075,.004),(x,yy+.075,.004)]; f.append((k,k+1,k+2,k+3))
    mesh('dash', v, f, W, None, False); KB = simple('#d9d4c6', .8, name='kerb'); KK = simple('#1c1d1f', .8, name='kerbk')
    for yy in (.20, -3.2): box('kb', (x1-x0,.20,.26), ((x0+x1)/2,yy,.05), KB, None, 0)
    for x in np.arange(x0, x1, 3.0):
        env.tree(('bush1','bush2')[int(r.integers(2))], (x+r.uniform(-.4,.4), -1.5+r.uniform(-.3,.3), .05), r.uniform(1.0,1.5))
    G = simple('#aeb3b6', .35, .85, name='rail'); prism('gr1', [(-.03,-.15),(.03,-.10),(-.03,0),(.03,.10),(-.03,.15)], x0, x1, G, None, 0, loc=(0,9.2,.62), rot=(0,0,-PI/2)) if False else box('gr1', (x1-x0,.05,.30), ((x0+x1)/2,9.2,.62), corr('#b4b9bc', 40, axis='Z', rust=.1), None, .01)
    v, f = [], []
    for x in np.arange(x0, x1, 3.0): box('gp', (.12,.14,.75), (x,9.28,.32), G, None, 0)
    ref = simple('#ffb020', .2, emit='#ffa010', es=1.6, name='refl')
    for x in np.arange(x0, x1, 6.0): box('rf', (.05,.02,.09), (x,9.165,.62), ref, None, 0); box('ce', (.10,.10,.03), (x,8.25,.015), ref, None, 0)
    if trees:
        for x in np.arange(x0, x1, 11.0):
            for s in (1, -1): env.tree(['neem1','mango1','neem2','mango2'][int(r.integers(4))], (x+r.uniform(-3,3), (14.5 if s > 0 else -17.5)+s*r.uniform(0,7), -.2), r.uniform(6,10))
    for x in np.arange(x0+7, x1, 34.0):   # street lamps on the median
        cyl('lp', (x,-1.5,0), (x,-1.5,8.6), .09, G, None, 12, 0, .055)
        for s in (1, -1): tube('la', [(x,-1.5,8.5),(x,-1.5+s*1.0,8.95),(x,-1.5+s*2.1,9.0)], .04, G, None, 3); box('lh', (.24,.62,.09), (x,-1.5+s*2.35,8.98), simple('#33363a', .5, name='lh'), None, .02); box('le', (.18,.5,.012), (x,-1.5+s*2.35,8.93), emis('#ffd9a0', 22), None, 0)
def lamps(xs, energy=900):
    for x in xs: light('AREA', (x,1.0,8.8), energy, '#ffcf92', 1.0, (x,3.0,0))
DUSK = dict(elev=3.0, az=300, strength=.15, dust=2.2, clouds=.72, ccol='#ff9f7a', sun_strength=.9)

# ------------------------------------------------------------------ yard, toll, workshop
DAY = dict(elev=32, az=215, strength=.10, dust=2, clouds=.5); SUNNY = dict(elev=26, az=222, strength=.11, dust=2, clouds=.55, sun_strength=4.6); GOLD = dict(elev=9, az=235, strength=.12, dust=2.4, clouds=.6, sun_strength=3.4, ccol='#ffd0a0')
def CONC(col='#9c978c'):
    def f():
        n = N('conc'); v = n.coord('Object'); a = n.noise(.5, 7, .68, v); b_ = n.noise(45, 3, .7, v); c = n.mix(n.ramp(a, .35, .75), srgb(col), srgb('#7d786e')); c = n.mix(n.math('MULTIPLY', n.ramp(n.noise(.9, 5, .7, v), .62, .74), .45), c, srgb('#4a4742')); c = n.mix(n.math('MULTIPLY', b_, .18), c, srgb('#d8d3c6'))
        s = n.add('SeparateXYZ'); n.set(s.inputs[0], v); j = None
        for k in (0, 1): q = n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', n.math('DIVIDE', s.outputs[k], 4.0)), .5)); l = n.math('GREATER_THAN', q, .4965); j = l if j is None else n.math('MAXIMUM', j, l)
        n.p(Base_Color=n.mix(n.math('MULTIPLY', j, .7), c, srgb('#3a3833')), Roughness=.82); n.bump(b_, .2, .006); return n.m
    return mat(('conc', col), f)
def yard(office=True, wall='#e9dcc2'):
    """bus depot: concrete apron, office behind at y=9"""
    plane('ap', -30, 30, -16, 9, 0, CONC()); plane('gr', -160, 160, -120, 200, -.03, textured('ground-color.jpg', 'ground-normal.jpg', .25, .95, '#a08c62', .7)); W = PLAS(wall); T = PLAS('#c9783f')
    if office:
        box('of', (26,5,4.4), (0,11.6,2.2), W, None, .03); box('pp', (26.4,5.4,.35), (0,11.6,4.5), T, None, .02); box('pl', (26.1,.12,.7), (0,9.06,.35), T, None, .01); box('sb', (9.2,.14,1.05), (0,9.0,3.62), simple(NAVY, .4, coat=.4, name='ofs'), None, .02); label(NAME, .72, (0,8.915,3.62), (PI/2,0,0), '#ffffff', None, fn=POP('ExtraBold'), emit=.35)
        for x in (-10.5,-7,7,10.5): box('wf', (1.9,.10,1.5), (x,9.06,1.95), simple('#f2f4f4', .4, name='wfr'), None, .01); box('wg', (1.7,.10,1.3), (x,9.03,1.95), simple('#22303f', .08, coat=1, name='wgl'), None, 0); box('wm', (.05,.12,1.3), (x,9.02,1.95), simple('#f2f4f4', .4, name='wfr'), None, 0)
        for x in (-2.6,2.6): box('sh', (2.4,.12,2.6), (x,9.05,1.3), corr('#6f8c9c', 26, axis='Z', rust=.15), None, 0)
    for p, k, h in (((-17,14,0),'neem1',8),((-13.5,19,0),'mango1',10),((-4,20,0),'neem2',9),((5,21,0),'mango2',10),((15,17,0),'neem1',9),((19,12,0),'mango1',8)): env.tree(k, p, h)
    for x in (-16,16): cyl('yp', (x,8.4,0), (x,8.4,7.5), .08, simple('#aeb3b6', .35, .85, name='rail'), None, 12, 0)
def toll():
    """toll plaza across the road (our lane runs along +x through y=2.4); returns the boom empty"""
    Y = simple('#f2c21a', .5, name='ty'); K = simple('#1a1b1d', .6, name='tk'); W = simple('#f1efe8', .5, name='tw'); ST = simple('#aeb3b6', .35, .85, name='rail'); box('can', (7.5,30,.55), (0,0,5.7), W, None, .04); box('fa', (.10,30.1,.95), (3.82,0,5.75), simple(NAVY, .4, coat=.4, name='ofs'), None, .02); label('टोल नाका', .80, (3.89,2.4,5.75), (PI/2,0,PI/2), '#ffffff', None, emit=.8)
    for y in (-9.6,-4.6,.0,4.9,9.8):
        box('isl', (9,1.15,.26), (0,y,.13), simple('#d9d4c6', .8, name='kerb'), None, .04); cyl('c', (-2.6,y,.2), (-2.6,y,5.5), .16, ST, None, 16, 0)
        for i in range(5): box('nz', (.30,1.16,.27), (4.36-i*.6,y,.131), Y if i % 2 else K, None, .02)
        box('bt', (1.9,.95,1.15), (0,y,.83), simple('#d8dde0', .5, name='bth'), None, .02); box('bg', (1.86,.91,.95), (0,y,1.88), glass('#a9c4d6', .30), None, 0); box('br', (2.2,1.2,.14), (0,y,2.42), Y, None, .03); light('POINT', (0,y,2.2), 14, '#ffe9c4', .2)
    for y in (-7.1,-2.3,2.4,7.3): box('ld', (.10,1.1,.40), (3.9,y,5.02), K, None, .02); label('↓' if False else 'FASTag', .26, (3.965,y,5.02), (PI/2,0,PI/2), '#59ff86', None, fn=POP('Bold'), emit=4)
    [box('le', (5,.35,.03), (0,y,5.41), emis('#fff2d8', 9), None, 0) for y in (-7,-2.3,2.4,7.3)]
    e = empty('boom', (2.6,4.15,1.05)); box('bp', (.32,.32,1.1), (2.6,4.3,.72), Y, None, .03); R = simple('#d3281e', .4, name='bmr'); Wt = simple('#f6f4ee', .4, name='bmw'); [box('b', (.07,.40,.11), (0,-.20-i*.40,0), R if i % 2 == 0 else Wt, e, .006) for i in range(8)]; return e
def big_tyre(loc, rot=(0,0,0), parent=None):
    e = empty('bt', loc, parent, rot); jcb.tyre('bw', WR, .28, .30, 46, e, (0,0,0), simple('#141414', .85, name='brb'), simple('#b9bdc2', .30, .85, name='brm'), simple('#c9ccd0', .18, .95, name='bch'), False, -1); return e
def toolbox(loc, rot=0):
    e = empty('tb', loc, None, (0,0,rot)); R = simple('#c4281c', .3, coat=.6, name='tbr'); ST = STEEL(); box('b', (.55,.26,.24), (0,0,.12), R, e, .015); box('l', (.57,.28,.05), (0,0,.262), R, e, .012); tube('h', [(-.12,0,.29),(-.11,0,.35),(.11,0,.35),(.12,0,.29)], .012, ST, e, 3)
    for i, (x, r_) in enumerate(((.55,.3),(.70,.1),(.86,-.15))): box('sp', (.045,.34+.04*i,.014), (x,-.05,.012), ST, e, .005, rot=(0,0,r_)); cyl('sr', (x+.17*math.sin(-r_),-.05+.19*math.cos(r_),.0), (x+.17*math.sin(-r_),-.05+.19*math.cos(r_),.02), .042, ST, e, 6, .003)
    return e
# ------------------------------------------------------------------ cabin
def cabin(empties=(), rows=6, seed=3, cold=1.0):
    """2+1 sleeper cabin, aisle along +y at x=0, berth id = (row, side 'L'|'R', level). closed glowing curtain = passenger, open = empty"""
    r = np.random.default_rng(seed); L = 1.95; XA = .33; XW = (1.42, 1.02); H = 2.28; CR = simple('#d9d2c2', .5, coat=.2, name='cbw'); WD = WOOD('#7a5236', 2.2, .35); CH = simple('#c9ccd0', .18, .95, name='bch'); SH = textured('fabric-color.jpg', 'fabric-normal.jpg', 3.0, .9, '#f2f1ea', .9, nstr=.4); BL = textured('fabric-color.jpg', 'fabric-normal.jpg', 3.0, .92, '#7d1f2c', .92, nstr=.6); BED = simple('#26375f', .8, name='bdb')
    plane('fl', -.6, .6, -1, rows*L+1.2, 0, WOOD('#8a6a4c', 1.0, .30)); box('cl', (3.0,rows*L+3,.06), (-.2,rows*L/2,H+.03), CR, None, 0); box('duct', (.50,rows*L+1,.10), (0,rows*L/2,H-.05), simple('#eceae2', .4, name='dct'), None, .03)
    for s in (1, -1): box('led', (.022,rows*L+1,.02), (s*.262,rows*L/2,H-.085), emis('#6fb4ff', 7), None, 0); box('fl2', (.015,rows*L+1,.02), (s*(XA+.005),rows*L/2,.06), emis('#ffb45a', 3.5), None, 0)
    for i in range(rows*2): cyl('v', (0,.5+i*L/2,H-.112), (0,.5+i*L/2,H-.098), .055, simple('#33363a', .5, name='lh'), None, 20, 0)
    box('bw', (3.0,.06,H), (-.2,rows*L+.55,H/2), WD, None, 0); box('dg', (.5,.03,1.2), (0,rows*L+.51,1.35), simple('#0a0d12', .05, coat=1, name='dgl'), None, .02); label(NAME, .062, (0,rows*L+.49,2.05), (PI/2,0,0), '#ffb43a', None, fn=POP('Bold'), emit=2.4)
    for side, s, w in (('L', -1, XW[0]), ('R', 1, XW[1])):
        xw = s*w; box('wl', (.05,rows*L+2,H), (xw+s*.03,rows*L/2,H/2), CR, None, 0)
        for i in range(rows+1): box('dv', (w-XA,.035,H), (s*(XA+w)/2,i*L,H/2), WD, None, .006); cyl('pl', (s*XA,i*L,0), (s*XA,i*L,H), .019, CH, None, 12, 0)
        for i in range(rows):
            for lv, z in ((0,.42),(1,1.36)):
                yc = (i+.5)*L; xc = s*(XA+w)/2; box('bd', (w-XA,L-.04,.13), (xc,yc,z-.065), BED, None, .02); box('mt', (w-XA-.06,L-.12,.09), (xc,yc,z+.045), SH, None, .035, seg=3); box('rl', (.03,L*.55,.035), (s*XA,yc-.3,z+.16), CH, None, .012)
                e_ = (i, side, lv) in empties; box('wn', (.02,1.35,.46), (xw-s*.005,yc,z+.46), simple('#05070b', .05, coat=1, name='wng'), None, 0)
                nk = 2 if side == 'L' else 1
                for k in range(nk): box('pw', ((w-XA-.16)/nk-.04,.30,.11), (xc+(k-(nk-1)/2)*(w-XA-.12)/nk,yc+L/2-.26,z+.14), SH, None, .05, seg=4)
                tube('rod', [(s*(XA-.01),yc-L/2,z+.80),(s*(XA-.01),yc+L/2,z+.80)], .009, CH, None, 2)
                y0, y1 = (yc-L/2+.04, yc+L/2-.04) if not e_ else (yc+L/2-.30, yc+L/2-.04)
                col = '#2c5aa8'; m = mat(('cur', e_), lambda: (lambda n: (n.p(Base_Color=srgb(col), Roughness=.95, Emission_Color=srgb('#ff9a4a'), Emission_Strength=n.math('MULTIPLY', n.ramp(n.noise(1.4, 2, .5, n.coord('Object')), .30, .75), 0.0 if e_ else .10)), n.m)[1])(N('cur')))
                q = 40 if not e_ else 16; pts = [(s*(XA-.012)+.020*math.sin(k*(.95 if not e_ else 1.6)+i), y0+(y1-y0)*k/(q*3)) for k in range(q*3+1)]; v = [(x,y,z+.79) for x, y in pts]+[(x*1.0,y,z-.03) for x, y in pts]; n_ = len(pts); mesh('cu', v, [(k,k+1,n_+k+1,n_+k) for k in range(n_-1)], m)
                if e_: box('bk', (w-XA-.2,.34,.07), (xc,yc-L/2+.30,z+.125), BL, None, .03, seg=3); light('AREA', (xc,yc,z+.74), 5.5*cold, '#cfe0ff', .5, (xc,yc,z)); 
                elif r.random() < .6: light('POINT', (s*(XA+.25),yc+.4,z+.62), 1.4, '#ffbe7a', .06)
    for i in range(rows): light('AREA', (0,(i+.5)*L,H-.12), 7, '#dbe8ff', .45, (0,(i+.5)*L,0))
# ------------------------------------------------------------------ berth tray
def berths(tz=.03):
    """opened-up model of both decks. returns list of 36 (bed empty, pawn empty, red overlay object), row by row from the front"""
    out = []; NV = simple(NAVY, .3, coat=.8, name='bnv'); W = simple('#f4f2ec', .35, coat=.5, name='bwh'); FL = simple('#cfc7b6', .7, name='trf'); O = simple('#f28a1e', .35, coat=.5, name='pwn'); SH = simple('#fbfaf5', .8, name='bsh'); BLU = simple('#4d82cf', .7, name='bbl'); KG = simple('#0a0d12', .05, coat=1, name='dgl')
    for d, cx in ((0,-.262),(1,.262)):
        e = empty('deck', (cx,0,0)); w, h = .46, 1.10; box('b', (w,h,tz), (0,0,tz/2), NV, e, .02, seg=3); box('f', (w-.03,h-.03,.004), (0,0,tz+.001), FL, e, .001)
        for a in ((.014,h,.062,-w/2,0),(.014,h,.062,w/2,0),(w,.014,.062,0,-h/2),(w,.014,.062,0,h/2)): box('wl', a[:3], (a[3],a[4],.031+.012), W, e, .005)
        for s in (-1,1): [box('wn', (.004,.10,.026), (s*(w/2+.0072),-.40+i*.158,.056), KG, e, 0) for i in range(6)]
        label(('खालचे बर्थ','वरचे बर्थ')[d], .036, (0,h/2-.045,tz+.0045), (0,0,0), NAVY, e)
        for i in range(6):
            for j, x in enumerate((-.155,-.062,.150)):
                y = .385-i*.158; b = empty('bed', (x,y,tz+.003), e); box('m', (.080,.142,.014), (0,0,.007), BLU, b, .006); box('s', (.074,.095,.004), (0,-.018,.0155), SH, b, .002); box('p', (.056,.026,.010), (0,.050,.019), SH, b, .005, seg=3)
                p = empty('pawn', (0,-.014,.0175), b); revolve('pw', [(.001,0),(.022,0),(.023,.006),(.013,.020),(.010,.036),(.013,.040),(.001,.041)], O, p, 24, axis='Z'); revolve('ph', [(.001,.036),(.010,.039),(.0145,.050),(.010,.061),(.001,.0645)], O, p, 24, axis='Z')
                rd = box('rd', (.084,.146,.0165), (0,0,.0085), simple('#d8281c', .5, emit='#ff2a18', es=.5, name='bred'), b, .006); rd.scale = (.001,)*3; out.append((b, p, rd))
    k = [i*3+j for i in range(6) for j in range(3)]; return [out[d*18+q] for q in k for d in (0,1)]
# ------------------------------------------------------------------ table props
def routemap(w=1.25, h=1.60):
    """relief map with a road winding from A to B; returns path function u -> (x, y, heading)"""
    p = os.path.join(UI, 'map.png'); f = lambda u: (.42*math.sin(u*PI*2.1-.5)*(1-.15*u)*(1 if u < 2 else 1), -.62+1.24*u)
    if not os.path.exists(p):
        W, H = 1500, 1920; r = np.random.default_rng(4); a = np.zeros((H, W)); 
        for k in range(1, 7): g = r.normal(0, 1, (3*2**k//2+2, 2*2**k//2+2)); a += np.array(Image.fromarray(g.astype(np.float32)).resize((W, H), Image.BICUBIC))/1.75**k
        a = (a-a.min())/(a.max()-a.min()); im = np.zeros((H, W, 3)); C_ = [(.0,(168,205,190)),(.30,(206,220,176)),(.5,(226,222,180)),(.7,(222,198,150)),(1,(196,160,118))]
        for c in range(3): im[..., c] = np.interp(a, [q[0] for q in C_], [q[1][c] for q in C_])
        im[(np.abs((a*14) % 1-.5) < .035)] *= .90; im = Image.fromarray(im.astype(np.uint8)); d = ImageDraw.Draw(im); X = lambda q: ((q[0]/w+.5)*W, (.5-q[1]/h)*H); P_ = [X(f(u)) for u in np.linspace(0, 1, 240)]; d.line(P_, fill='#ffffff', width=64, joint='curve'); d.line(P_, fill='#45484f', width=50, joint='curve'); [d.line(P_[i:i+3], fill='#ffe08a', width=6) for i in range(0, 236, 7)]
        for i in range(1, 6): d.line([(0,H*i/6),(W,H*i/6)], fill='#d5cfb4', width=2)
        im.save(p)
    card(p, w, h, (0,0,.006), (0,0,0), rough=.8); box('mb', (w+.03,h+.03,.005), (0,0,.0025), simple('#efe9d8', .8, name='mapb'), None, .002)
    return lambda u: (*f(u), math.atan2(f(min(1.001,u+.004))[1]-f(max(-.001,u-.004))[1], f(min(1.001,u+.004))[0]-f(max(-.001,u-.004))[0]))
def pin(loc, s, col='#d3281e', parent=None):
    e = empty('pin', loc, parent); m = simple(col, .25, coat=.8, name='pin'+col); revolve('p', [(.001,0),(.004,.004),(.030,.070),(.036,.095),(.030,.122),(.014,.134),(.001,.136)], m, e, 32, axis='Z'); label(s, .050, (0,-.005,.185), (PI/2-.5,0,0), '#ffffff', e, bg=col, pad=(.45,.14)); return e
def month(n=30):
    """month sheet .62 x .74 lying flat; returns (empty, day -> local xyz)"""
    p = os.path.join(UI, 'month.png'); W, H = 1240, 1480
    if not os.path.exists(p):
        im = Image.new('RGB', (W, H), '#f8f5ea'); d = ImageDraw.Draw(im); d.rectangle([0,0,W,230], fill=NAVY); d.text((W/2,125), 'महिन्याच्या ट्रिप', font=Ft(130,700), fill='#ffffff', anchor='mm')
        for i in range(30): x, y = 130+(i%6)*196, 350+(i//6)*222; d.rounded_rectangle([x-88,y-98,x+88,y+98], 18, outline='#cfc8b4', width=4); d.text((x-62,y-58), dv(i+1), font=Ft(62,600), fill='#6b675d', anchor='mm')
        im.save(p)
    e = empty('month', (0,0,0)); box('b', (.63,.75,.010), (0,0,.005), simple('#e9e2d0', .8, name='mapb2'), e, .003); card(p, .62, .74, (0,0,.0112), (0,0,0), e, rough=.8); return e, lambda i: ((130+(i%6)*196+14-W/2)/2000, (H/2-(350+(i//6)*222+22))/2000, .0135)
def galla():
    """shop cash drawer full of notes and coins, front towards -y"""
    e = empty('galla'); W = WOOD('#8a5a34', 2.6, .35); D_ = WOOD('#5c3820', 2.6, .45); box('b', (.74,.46,.02), (0,0,.01), D_, e, .004)
    for a in ((.76,.022,.13,0,-.235),(.76,.022,.13,0,.235),(.022,.47,.13,-.37,0),(.022,.47,.13,.37,0),(.014,.27,.10,-.185,.09),(.014,.27,.10,0,.09),(.014,.27,.10,.185,.09),(.72,.014,.10,0,-.052)): box('w', a[:3], (a[3],a[4],a[2]/2), W, e, .004)
    revolve('kn', [(.001,0),(.022,0),(.026,.012),(.020,.026),(.001,.030)], BRASS(), e, 28, (0,-.246,.066), (PI/2,0,0), axis='Z'); return e
def wallet(loc, rot=0, s=1.0):
    """open leather wallet standing in a V, mouth up, along local x"""
    e = empty('wal', loc, None, (0,0,rot)); e.scale = (s,)*3; L = textured('fabric-color.jpg', 'fabric-normal.jpg', 9.0, .45, '#5a2f1a', .95, nstr=.5); S = simple('#c79a63', .8, name='wst')
    for q, y in ((1,-.020),(-1,.020)): g = empty('g', (0,y,0), e, (q*.12,0,0)); box('f', (.235,.010,.115), (0,0,.058), L, g, .005, seg=3); [box('st', (.007,.0022,.0016), (-.108+i*.012,-q*.0058,.106), S, g, 0) for i in range(19)]
    box('bt', (.235,.048,.010), (0,0,.005), L, e, .004); return e
def calc(loc, rot=0, val='70000'):
    e = empty('calc', loc, None, (0,0,rot)); K = simple('#26292e', .4, name='clk'); box('b', (.17,.25,.022), (0,0,.011), K, e, .010, seg=3); box('s', (.145,.055,.004), (0,.080,.023), simple('#b9c8a6', .3, name='cls'), e, .003); label(val, .036, (.062,.080,.0262), (0,0,0), '#1b221a', e, 'Anek-700.ttf', 'RIGHT')
    for i in range(4):
        for j in range(4): box('k', (.028,.022,.010), (-.052+j*.035,.030-i*.036,.025), simple('#f07a1c' if j == 3 else '#e9e7e0', .5, name='clb%d' % (j == 3)), e, .004, seg=2)
    return e

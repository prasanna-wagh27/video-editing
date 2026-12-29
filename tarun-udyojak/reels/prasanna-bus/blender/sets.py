"""Sets and props of the prasanna-bus reel: AC sleeper coach (outside + cabin), highway, toll, depot, berth trays, money props.
Builds on reels/bhau-kamavar/blender/sets.py (-> boring-business -> jcb-hisab library)."""
import sys, os, importlib.util
_h = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('bksets', _h+'/../../bhau-kamavar/blender/sets.py'); BK = importlib.util.module_from_spec(_s); sys.modules['bksets'] = BK; _s.loader.exec_module(BK)
from bksets import *
HERE = _h; UI = os.path.join(HERE, '../ui'); os.makedirs(UI, exist_ok=True); POP = lambda w='ExtraBold': os.path.join(FONTS, f'Poppins-{w}.ttf')
from coach import *
from coach import UI, POP, HERE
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
        n = N('asph'); v = n.coord('Object'); a = n.noise(60, 3, .7, v); b_ = n.noise(.35, 6, .65, n.coord('Object', (.12,1,1))); c = n.mix(n.math('MULTIPLY', b_, .5), srgb(col), srgb('#585a5e')); c = n.mix(n.math('MULTIPLY', n.ramp(a, .55, .75), .16), c, srgb('#b5b4ae')); n.p(Base_Color=c, Roughness=n.math('SUBTRACT', .72, n.math('MULTIPLY', n.ramp(b_, .45, .62), .45*wet), True), Specular_IOR_Level=.5); n.bump(a, .22, .006); return n.m
    return mat(('asph', wet, col), f)
def highway(x0=-160, x1=260, wet=.6, trees=True, seed=2, signs=True):
    """dual carriageway along x; our side 0 < y < 8, median at y<0"""
    r = np.random.default_rng(seed); plane('rd', x0, x1, .3, 8.6, 0, asphalt(0, '#6d6f73')); plane('rd2', x0, x1, -12, -3.3, 0, asphalt(0, '#6d6f73')); plane('gr', x0-200, x1+300, -260, 260, -.10, textured('grass-color.jpg', 'grass-normal.jpg', .35, .9, '#86ad4a', .75)); W = simple('#f4f3ee', .6, name='mark'); Y = simple('#e6b422', .6, name='marky')
    plane('l1', x0, x1, .62, .76, .004, Y); plane('l2', x0, x1, 8.02, 8.16, .004, W); plane('l3', x0, x1, -3.75, -3.61, .004, Y); plane('l4', x0, x1, -11.6, -11.46, .004, W)
    v, f = [], []
    for yy in (4.33, -7.6):
        for x in np.arange(x0, x1, 9.0): k = len(v); v += [(x,yy-.075,.004),(x+3.2,yy-.075,.004),(x+3.2,yy+.075,.004),(x,yy+.075,.004)]; f.append((k,k+1,k+2,k+3))
    mesh('dash', v, f, W, None, False); KB = simple('#d9d4c6', .8, name='kerb'); KK = simple('#1c1d1f', .8, name='kerbk')
    kerb(x0, x1, .20); kerb(x0, x1, -3.2); flowers(x0, x1, -2.9, -.1, int((x1-x0)*3))
    for x in np.arange(x0, x1, 3.0):
        env.tree(('bush1','bush2')[int(r.integers(2))], (x+r.uniform(-.4,.4), -1.5+r.uniform(-.3,.3), .05), r.uniform(1.0,1.5))
    G = simple('#aeb3b6', .35, .85, name='rail'); prism('gr1', [(-.03,-.15),(.03,-.10),(-.03,0),(.03,.10),(-.03,.15)], x0, x1, G, None, 0, loc=(0,9.2,.62), rot=(0,0,-PI/2)) if False else box('gr1', (x1-x0,.05,.30), ((x0+x1)/2,9.2,.62), corr('#b4b9bc', 40, axis='Z', rust=.1), None, .01)
    v, f = [], []
    for x in np.arange(x0, x1, 3.0): box('gp', (.12,.14,.75), (x,9.28,.32), G, None, 0)
    ref = simple('#ffb020', .2, emit='#ffa010', es=.15, name='refl')
    for x in np.arange(x0, x1, 6.0): box('rf', (.05,.02,.09), (x,9.165,.62), ref, None, 0); box('ce', (.10,.10,.03), (x,8.25,.015), ref, None, 0)
    if trees:
        env.hills(haze='#bcd0dd', base='#5f7f45')
        for x in np.arange(x0, x1, 6.0):
            for s in (1, -1): env.tree(['neem1','mango1','neem2','mango2'][int(r.integers(4))], (x+r.uniform(-3,3), (14.5 if s > 0 else -17.5)+s*r.uniform(0,7), -.2), r.uniform(6,10))
    for x in np.arange(x0+7, x1, 34.0):   # street lamps on the median
        cyl('lp', (x,-1.5,0), (x,-1.5,8.6), .09, G, None, 12, 0, .055)
        for s in (1, -1): tube('la', [(x,-1.5,8.5),(x,-1.5+s*1.0,8.95),(x,-1.5+s*2.1,9.0)], .04, G, None, 3); box('lh', (.24,.62,.09), (x,-1.5+s*2.35,8.98), simple('#33363a', .5, name='lh'), None, .02); box('le', (.18,.5,.012), (x,-1.5+s*2.35,8.93), emis('#ffd9a0', .3), None, 0)
def lamps(*_): pass   # daytime

# ------------------------------------------------------------------ yard, toll, workshop
DAY = dict(elev=32, az=215, strength=.10, dust=2, clouds=.5); SUNNY = dict(elev=42, az=228, strength=.15, dust=.35, clouds=.40, ccol='#ffffff', sun_strength=7.6, sat=1.25); ROAD = {**SUNNY, 'az': 48}; GOLD = dict(elev=9, az=235, strength=.12, dust=2.4, clouds=.6, sun_strength=3.4, ccol='#ffd0a0')
def CONC(col='#9c978c'):
    def f():
        n = N('conc'); v = n.coord('Object'); a = n.noise(.5, 7, .68, v); b_ = n.noise(45, 3, .7, v); c = n.mix(n.ramp(a, .35, .75), srgb(col), srgb('#7d786e')); c = n.mix(n.math('MULTIPLY', n.ramp(n.noise(.9, 5, .7, v), .62, .74), .45), c, srgb('#4a4742')); c = n.mix(n.math('MULTIPLY', b_, .18), c, srgb('#d8d3c6'))
        s = n.add('SeparateXYZ'); n.set(s.inputs[0], v); j = None
        for k in (0, 1): q = n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', n.math('DIVIDE', s.outputs[k], 4.0)), .5)); l = n.math('GREATER_THAN', q, .4965); j = l if j is None else n.math('MAXIMUM', j, l)
        n.p(Base_Color=n.mix(n.math('MULTIPLY', j, .7), c, srgb('#3a3833')), Roughness=.82); n.bump(b_, .2, .006); return n.m
    return mat(('conc', col), f)
def GRASS(): return textured('grass-color.jpg', 'grass-normal.jpg', .35, .9, '#86ad4a', .75)
def kerb(x0, x1, y):
    for i, x in enumerate(np.arange(x0, x1, .9)): box('kb', (.88,.20,.30), (x+.45,y,.08), simple('#f2f1ec' if i % 2 else '#1d1e20', .7, name='kbw%d' % (i % 2)), None, .02)
def flowers(x0, x1, y0, y1, n=160, seed=5):
    r = np.random.default_rng(seed); cs = [simple(c, .6, name='fl'+c) for c in ('#f2c21a','#e8563a','#f4f2ee','#d9459a')]; [_blob((r.uniform(x0,x1), r.uniform(y0,y1), r.uniform(.12,.28)), r.uniform(.03,.055), cs[int(r.integers(4))]) for _ in range(n)]
def _blob(p, r_, m):
    k = ('blob', m.name)
    if k not in MESHC or MESHC[k].name not in D().meshes: o = revolve('fl', [(max(.001, math.cos(t)), math.sin(t)*.6) for t in np.linspace(-PI/2, PI/2, 6)], m, None, 8, axis='Z', angle=180); MESHC[k] = o.data; D().objects.remove(o)
    o = link(D().objects.new('fl', MESHC[k])); o.location = p; o.scale = (r_,)*3
def yard(office=False, wall='#e9dcc2'):
    """bus depot: concrete apron, office behind at y=9"""
    plane('ap', -30, 30, -16, 9, 0, CONC()); plane('gr', -160, 160, -120, 200, -.03, GRASS()); kerb(-30, 30, 9.1); kerb(-30, 30, -16.1) if False else None; flowers(-16, 16, 9.6, 11.5); W = PLAS(wall); T = PLAS('#c9783f')
    if office:
        box('of', (26,5,4.4), (0,11.6,2.2), W, None, .03); box('pp', (26.4,5.4,.35), (0,11.6,4.5), T, None, .02); box('pl', (26.1,.12,.7), (0,9.06,.35), T, None, .01); box('sb', (9.2,.14,1.05), (0,9.0,3.62), simple(NAVY, .4, coat=.4, name='ofs'), None, .02); label(NAME, .72, (0,8.915,3.62), (PI/2,0,0), '#ffffff', None, fn=POP('ExtraBold'), emit=.35)
        for x in (-10.5,-7,7,10.5): box('wf', (1.9,.10,1.5), (x,9.06,1.95), simple('#f2f4f4', .4, name='wfr'), None, .01); box('wg', (1.7,.10,1.3), (x,9.03,1.95), simple('#22303f', .08, coat=1, name='wgl'), None, 0); box('wm', (.05,.12,1.3), (x,9.02,1.95), simple('#f2f4f4', .4, name='wfr'), None, 0)
        for x in (-2.6,2.6): box('sh', (2.4,.12,2.6), (x,9.05,1.3), corr('#6f8c9c', 26, axis='Z', rust=.15), None, 0)
    r = np.random.default_rng(8)
    for i in range(30): env.tree(('neem1','mango1','neem2','mango2')[i % 4], (-34+i*2.35+r.uniform(-.8,.8), 13.5+(i % 3)*3.2+r.uniform(-.8,.8), -.05), r.uniform(6.5,10.5))
    for i in range(34): env.tree(('bush1','bush2')[i % 2], (-25+i*1.5+r.uniform(-.3,.3), 12.0+r.uniform(-.2,.4), 0), r.uniform(1.1,1.7))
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
    e = empty('bt', loc, parent, rot); wheel(e, 0, 0, -1).location = (0,0,0); return e
def toolbox(loc, rot=0):
    e = empty('tb', loc, None, (0,0,rot)); R = simple('#c4281c', .3, coat=.6, name='tbr'); ST = STEEL(); box('b', (.55,.26,.24), (0,0,.12), R, e, .015); box('l', (.57,.28,.05), (0,0,.262), R, e, .012); tube('h', [(-.12,0,.29),(-.11,0,.35),(.11,0,.35),(.12,0,.29)], .012, ST, e, 3)
    for i, (x, r_) in enumerate(((.55,.3),(.70,.1),(.86,-.15))): box('sp', (.045,.34+.04*i,.014), (x,-.05,.012), ST, e, .005, rot=(0,0,r_)); cyl('sr', (x+.17*math.sin(-r_),-.05+.19*math.cos(r_),.0), (x+.17*math.sin(-r_),-.05+.19*math.cos(r_),.02), .042, ST, e, 6, .003)
    return e
# ------------------------------------------------------------------ cabin
def cabin(empties=(), rows=6, seed=3, cold=1.0):
    """2+1 sleeper cabin, aisle along +y at x=0, berth id = (row, side 'L'|'R', level). closed glowing curtain = passenger, open = empty"""
    r = np.random.default_rng(seed); L = 1.95; XA = .33; XW = (1.42, 1.02); H = 2.28; CR = simple('#d9d2c2', .5, coat=.2, name='cbw'); WD = WOOD('#7a5236', 2.2, .35); CH = simple('#c9ccd0', .18, .95, name='bch'); SH = textured('fabric-color.jpg', 'fabric-normal.jpg', 3.0, .9, '#f2f1ea', .9, nstr=.4); BL = textured('fabric-color.jpg', 'fabric-normal.jpg', 3.0, .92, '#7d1f2c', .92, nstr=.6); BED = simple('#2a4a86', .8, name='bdb')
    plane('fl', -.6, .6, -1, rows*L+1.2, 0, WOOD('#8a6a4c', 1.0, .30)); box('cl', (3.0,rows*L+3,.06), (-.2,rows*L/2,H+.03), CR, None, 0); box('duct', (.50,rows*L+1,.10), (0,rows*L/2,H-.05), simple('#eceae2', .4, name='dct'), None, .03)
    for s in (1, -1): box('led', (.022,rows*L+1,.02), (s*.262,rows*L/2,H-.085), emis('#8cc4ff', 5), None, 0); box('fl2', (.015,rows*L+1,.02), (s*(XA+.005),rows*L/2,.06), emis('#ffb45a', 3.5), None, 0)
    for i in range(rows*2): cyl('v', (0,.5+i*L/2,H-.112), (0,.5+i*L/2,H-.098), .055, simple('#33363a', .5, name='lh'), None, 20, 0)
    box('bw', (3.0,.06,H), (-.2,rows*L+.55,H/2), WD, None, 0); box('dg', (.5,.03,1.2), (0,rows*L+.51,1.35), simple('#0a0d12', .05, coat=1, name='dgl'), None, .02); label(NAME, .062, (0,rows*L+.49,2.05), (PI/2,0,0), '#ffb43a', None, fn=POP('Bold'), emit=2.4)
    for side, s, w in (('L', -1, XW[0]), ('R', 1, XW[1])):
        xw = s*w; box('wl', (.05,rows*L+2,H), (xw+s*.03,rows*L/2,H/2), CR, None, 0)
        for i in range(rows+1): box('dv', (w-XA,.035,H), (s*(XA+w)/2,i*L,H/2), WD, None, .006); cyl('pl', (s*XA,i*L,0), (s*XA,i*L,H), .019, CH, None, 12, 0)
        for i in range(rows):
            for lv, z in ((0,.42),(1,1.36)):
                yc = (i+.5)*L; xc = s*(XA+w)/2; box('bd', (w-XA,L-.04,.13), (xc,yc,z-.065), BED, None, .02); box('mt', (w-XA-.06,L-.12,.09), (xc,yc,z+.045), SH, None, .035, seg=3); box('rl', (.03,L*.55,.035), (s*XA,yc-.3,z+.16), CH, None, .012)
                e_ = (i, side, lv) in empties; box('wn', (.02,1.35,.46), (xw-s*.005,yc,z+.46), mat(('wday',), lambda: (lambda n: (n.p(Base_Color=(0,0,0,1), Roughness=.05, Emission_Color=n.mix(n.ramp(n.noise(2.2, 4, .6, n.coord('Object')), .42, .62), srgb('#8fbf6a'), srgb('#e6f3ff')), Emission_Strength=3.0), n.m)[1])(N('wday'))), None, 0)
                nk = 2 if side == 'L' else 1
                for k in range(nk): box('pw', ((w-XA-.16)/nk-.04,.30,.11), (xc+(k-(nk-1)/2)*(w-XA-.12)/nk,yc+L/2-.26,z+.14), SH, None, .05, seg=4)
                tube('rod', [(s*(XA-.048),yc-L/2,z+.80),(s*(XA-.048),yc+L/2,z+.80)], .009, CH, None, 2)
                y0, y1 = (yc-L/2+.04, yc+L/2-.04) if not e_ else (yc+L/2-.30, yc+L/2-.04)
                col = '#d8c08a'; m = mat(('cur', e_), lambda: (lambda n: (n.p(Base_Color=srgb(col), Roughness=.95, Emission_Color=srgb('#ffc67a'), Emission_Strength=n.math('MULTIPLY', n.ramp(n.noise(1.4, 2, .5, n.coord('Object')), .30, .75), 0.0 if e_ else .26)), n.m)[1])(N('cur')))
                q = 40 if not e_ else 16; pts = [(s*(XA-.048)+.020*math.sin(k*(.95 if not e_ else 1.6)+i), y0+(y1-y0)*k/(q*3)) for k in range(q*3+1)]; v = [(x,y,z+.79) for x, y in pts]+[(x*1.0,y,z-.03) for x, y in pts]; n_ = len(pts); mesh('cu', v, [(k,k+1,n_+k+1,n_+k) for k in range(n_-1)], m)
                if e_: box('bk', (w-XA-.2,.34,.07), (xc,yc-L/2+.30,z+.125), BL, None, .03, seg=3); light('AREA', (xc,yc,z+.74), 5.5*cold, '#f4f8ff', .5, (xc,yc,z)); 
                elif r.random() < .6: light('POINT', (s*(XA+.25),yc+.4,z+.62), 1.4, '#ffbe7a', .06)
    for i in range(rows): light('AREA', (0,(i+.5)*L,H-.12), 20, '#f3f7ff', .45, (0,(i+.5)*L,0))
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

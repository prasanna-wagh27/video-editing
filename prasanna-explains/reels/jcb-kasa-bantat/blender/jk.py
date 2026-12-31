"""Kit for jcb-kasa-bantat: a field tractor, a crude shovel, the Pratiksha Earthmovers backhoe loader with removable assemblies, cutaway hydraulics, the rock site.
Metres, ground z=0, machines point to +x with the rear axle at x=0 (same as jcb.py). Photo materials, sky and trees come from tarun-udyojak/reels/villa-hisab (Poly Haven, CC0)."""
import sys, os
_JB = os.path.dirname(os.path.abspath(__file__)); RLS = os.path.abspath(_JB+'/../../../../tarun-udyojak/reels'); sys.path[:0] = [_JB+'/../../../kit', RLS+'/villa-hisab/blender', RLS+'/jcb-hisab/blender']
import villa; from villa import *
import pe as K, jcb, people, env
F, keys, pop, gone, vis = K.F, K.keys, K.pop, K.gone, K.vis; AMB, SKYB, RED, GRN, WHT = K.AMBER, K.SKY, K.RED, K.GREEN, K.WHITE
def linear(o): lib.linear(o)
import lib
# ------------------------------------------------------------------ name on the machine
_text = lib.text; NAME = 'PRATIKSHA'
def _brand(s, size, loc, rot, m, parent=None, **k):
    """the owner's name where the maker's badge would be"""
    if s in ('JCB', '3DX'):
        k['shear'] = 0; k['fn'] = 'Poppins-Black.ttf'
        if size == .25: return _text('PRATIKSHA EARTHMOVERS', .118, loc, rot, m, parent, **k)      # boom
        if size == .15 and s == 'JCB': return _text(NAME, .098, loc, rot, m, parent, **k)          # loader arm
        if size == .15: return _text(NAME, .092, loc, rot, m, parent, **k)                          # cab side
        if size == .10 and s == 'JCB': return _text('EARTHMOVERS', .070, loc, rot, m, parent, **k)
        if size == .11: return _text(NAME, .078, loc, rot, m, parent, **{**k, 'ext': .004})         # nose
        if size == .20: return _text('PE', .13, loc, rot, m, parent, **k)                           # hood side
        return _text(NAME, .062, loc, rot, m, parent, **k)                                          # dipper
    return _text(s, size, loc, rot, m, parent, **k)
jcb.text = _brand
_du, _si = lib.dusty, K.simple
def dusty(c, *a, **k): return _du({'#fcb000': '#f2b800', '#b3231c': '#b81a12'}.get(c, c), *a, **k)      # deeper paint: full sun bleaches it
jcb.dusty = dusty
K.simple = lambda c, *a, **k: _si('#06070a', .75, name='sgbk') if str(k.get('name', '')).startswith('sgb') else _si(c, *a, **k)      # sign boards stay black in the sun
SOIL = lambda: pbr('soil', .9, .95, .9, mul='#b79684')
# ------------------------------------------------------------------ field tractor
def tractor(parent=None, dust=.45, red='#b3231c', drv=None):
    """open Indian field tractor; returns dict(root, wheels, body)"""
    root = parent or empty('TR'); R_ = dusty(red, .30, dust, coat=.4, name='trR'); KK = dusty('#17181a', .55, dust*.9, coat=0, name='trK'); GY = dusty('#5b5f63', .5, dust, metal=.5, coat=0, name='trG'); RB = dusty('#141414', .85, min(1, dust*1.5), coat=0, top=1.6, name='rub'); RIM = dusty('#d9d6cc', .42, dust, coat=.1, name='rim'); CH = simple('#e8e8ea', .10, 1.0, name='chrome'); ST = dusty('#6b6a68', .38, dust, metal=.9, coat=0, name='steel'); B = empty('body', (0,0,0), root)
    box('gbx', (1.15,.46,.50), (.42,0,.72), GY, B, .05); box('eng', (.95,.42,.52), (1.42,0,.80), GY, B, .04); box('sump', (.7,.34,.2), (1.42,0,.52), KK, B, .04); cyl('raxle', (0,-.62,.72), (0,.62,.72), .17, KK, B, 24, .02); box('faxle', (.13,1.20,.12), (2.02,0,.46), KK, B, .02); box('fbr', (.5,.34,.24), (2.02,0,.62), KK, B, .03)
    prism('hood', [(.98,.98),(2.28,.98),(2.36,1.06),(2.33,1.36),(2.20,1.47),(.98,1.52)], -.27, .27, R_, B, .06, seg=4)
    for s in (1,-1):
        prism('hv', [(1.35,1.06),(2.1,1.06),(2.08,1.22),(1.35,1.24)], s*.268, s*.280, KK, B, .006); [box('hs', (.70,.010,.012), (1.72,s*.284,1.09+i*.032), GY, B, .003) for i in range(4)]; box('stp', (1.30,.02,.05), (1.63,s*.272,1.36), simple('#f2efe6', .4, name='trw'), B, .004)
        cyl('hl', (2.33,s*.15,1.24), (2.375,s*.15,1.235), .085, CH, B, 24, .01); cyl('hlg', (2.37,s*.15,1.235), (2.382,s*.15,1.233), .072, simple('#eef2f4', .06, coat=1, name='lensw'), B, 24, .004)
        pts = [(.84*math.cos(a), .72+.84*math.sin(a)) for a in np.linspace(math.radians(25), math.radians(150), 20)]; shell('fend', pts, s*.50, s*1.02, .028, R_, B, .008); prism('fendi', [(p[0],p[1]) for p in pts]+[(-.70,1.05),(.72,1.05)], s*.49, s*.515, R_, B, .004); box('tl', (.03,.12,.07), (-.80,s*.84,1.17), simple('#b50d0d', .2, coat=1, name='tlr'), B, .01); box('fb', (.42,.26,.03), (.55,s*.40,.60), KK, B, .008)
    box('gr', (.03,.44,.30), (2.352,0,1.20), KK, B, .015); [box('gs', (.012,.40,.010), (2.372,0,1.08+i*.034), GY, B, .003) for i in range(8)]
    cyl('ex0', (1.55,.16,1.46), (1.55,.16,1.80), .05, KK, B, 20, .01); cyl('ex', (1.55,.16,1.80), (1.55,.16,2.20), .028, CH, B, 16, .004); box('dash', (.12,.34,.26), (.94,0,1.52), KK, B, .03)
    box('seatp', (.16,.16,.30), (-.02,0,1.04), KK, B, .02); box('seat', (.42,.46,.09), (-.02,0,1.22), KK, B, .04, seg=4); box('seatb', (.08,.44,.30), (-.24,0,1.38), KK, B, .035, rot=(0,-.2,0), seg=4); cyl('stc', (.90,0,1.45), (.60,0,1.66), .022, KK, B); sw = empty('sw', (.58,0,1.68), B, (0,-.55,0)); tube('stw', [(.20*math.cos(a), .20*math.sin(a), 0) for a in np.linspace(0, 2*PI, 17)[:-1]], .015, simple('#0d0d0d', .5, name='stw'), sw, 3, True, True); [cyl('sp', (0,0,0), (.19*math.cos(a),.19*math.sin(a),0), .009, simple('#0d0d0d', .5, name='stw'), sw, 8, 0) for a in (0,2.1,4.2)]
    for s in (1,-1): tube('lnk', [(-.12,s*.24,.60),(-.60,s*.34,.62),(-.98,s*.38,.66)], .028, ST, B); tube('rop', [(-.50,s*.33,.62),(-.42,s*.30,1.18),(-.12,s*.24,1.22)], .018, ST, B)
    box('tow', (.42,.16,.07), (-.50,0,.55), ST, B, .012); tube('top', [(-.20,0,1.02),(-.62,0,.98),(-.98,0,.98)], .024, ST, B)
    W = [(jcb.tyre('RW%d' % s, .72, .40, .37, 20, root, (0,s*.80,.72), RB, RIM, ST, True, s), .72) for s in (1,-1)]+[(jcb.tyre('FW%d' % s, .40, .20, .20, 18, root, (2.02,s*.70,.40), RB, RIM, ST, False, s), .40) for s in (1,-1)]
    return dict(root=root, body=B, wheels=W, seat=(-.02,0,.80))
def spade(parent, L=2.3, k=1.0):
    """iron rod with a giant hand shovel: the grip end is the origin, the blade is at -x"""
    e = empty('spd', (0,0,0), parent); RD = dusty('#7a5a48', .55, .5, metal=.6, coat=0, name='rod'); ST = dusty('#8b8f94', .34, .35, metal=.85, coat=0, name='spst'); cyl('rd', (.15,0,0), (-L,0,0), .055, RD, e, 20, .01); [cyl('cl', (-x,0,0), (-x-.06,0,0), .085, ST, e, 20, .008) for x in (.05,.45)]; cyl('sock', (-L+.35,0,0), (-L-.12,0,0), .085, ST, e, 20, .012, .06)
    n, m = 18, 22; V = []; 
    for j in range(m):
        t = j/(m-1); w = .50*k*min(1, (1-t)*2.6+.02)**.6 if t > .6 else .50*k*(.86+.14*min(1, t*6)); w = .50*k*(1 if t < .55 else math.sqrt(max(0, 1-((t-.55)/.46)**2)))
        for i in range(n): u = i/(n-1)*2-1; V.append((-L-.02-t*1.15*k, u*w, -.11*k*(1-u*u)-.16*t*t*k+(.10*k*math.exp(-t*7)*(abs(u) > .28))))
    Fc = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(m-1) for i in range(n-1)]; o = mesh('bld', V, Fc, ST, e, True, angle=60); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .022*k; return e
# ------------------------------------------------------------------ the machine
def drop_tree(objs):
    L = {q for o in objs for q in [o]+list(o.children_recursive)}
    for q in L: D().objects.remove(q, do_unlink=True)
def starts(*p): return [o for o in D().objects if o.name.startswith(p)]
def machine(load=True, back=True, stab=True, base='jcb', dust=.26, swing=False, op=None, lights=0.0, plate='MH 12 PE 3399', cabk=True):
    """the backhoe loader; base='tractor' puts the same rear assembly on the red tractor"""
    r = jcb.build(dust=dust, plate=plate, operator=True, lights=lights, baked=False); B = r['body']; C.view_layer.update()
    if base == 'jcb': label('प्रतीक्षा अर्थमूव्हर्स', .115, (.748,0,2.60), (PI/2-.08,0,PI/2), '#fff7e0', B, bg='#a3141d', pad=(1.6,.30), rad=.12); label('प्रतीक्षा अर्थमूव्हर्स', .095, (-.700,0,2.61), (PI/2+.03,0,-PI/2), '#fff7e0', B, bg='#a3141d', pad=(1.6,.30), rad=.12)
    HD = lambda *k: [r.__setitem__(q, empty('gone')) for q in k]
    if not load or base != 'jcb': drop_tree([r['loader']]+starts('tower','lift','tilt')); HD('loader','bucket')
    if not back: drop_tree([r['slew']]); HD('slew','boom','dipper','bbucket')
    if not stab: drop_tree(starts('stab','stt','ststripe')); r['stab'] = []
    if not stab and not back: drop_tree(starts('rf','plateR'))
    if base != 'jcb':
        KEEP = set()
        for o in [r['slew']]+r['stab']+starts('stt','ststripe','rf'): KEEP |= {o, *o.children_recursive} if o else set()
        for o in [q for q in r['root'].children_recursive if q not in KEEP and q != B]: D().objects.remove(o, do_unlink=True)
        T = tractor(r['root'], dust); r['wheels'] = T['wheels']; r['body2'] = T['body']; KM = dusty('#121314', .5, .4, coat=0, name='jcbK'); [box('brk', (.95,.10,.12), (-.55,s*.36,.66), KM, B, .012) for s in (-1,1)]
        r['seatpos'] = empty('seatpos', (-.02,0,.80), B)
    if swing: swingrams(r)
    if back: jcb.pose(r, **jcb.DIG)
    if load and base == 'jcb': jcb.pose(r, arm=4, bucket=12)
    if op:
        e, a, o = people.person(op, 'm_sit_chair_idle_neutral_01', (0,0,0), 0); e.parent = B; e.location = (-.10,0,.955) if base == 'jcb' else (-.06,0,.775); e.rotation_euler = (0,0,PI/2); r['op'] = e
    bake(r['root']); return r
def swingrams(r, mark=False):
    """the two cylinders that swing the king post"""
    KM = dusty('#121314', .5, .4, coat=0, name='jcbK'); CH = simple('#e8e8ea', .08, 1.0, name='chrome'); B, SL = r['body'], r['slew']
    for s in (1,-1): box('swl', (.12,.10,.10), (-.98,s*.62,.80), KM, B, .012); box('swk', (.10,.34,.05), (.06,-s*.16,.24), KM, SL, .01); jcb.ram('swg%d' % s, (-1.03,s*.62,.80), B, (.06,-s*.30,.24), SL, .34, .045, KM, CH)
def soil_in(r, s=1.0):
    m = SOIL(); v, f = env._rock(3, 3, .5); o = mesh('bs', np.array(v)*[.30,.27,.30]+[.12,0,-.12], f, m, r['bbucket']); o['s0'] = 1.0; out = [o]; q = np.random.default_rng(4)
    for i, c in enumerate(env.clods(r['bbucket'], 12, (.08,.12,.1), (.04,.09), m)): c.location = (-.12-.05*(i % 3), q.uniform(-.2,.2), -.12+q.uniform(-.22,.22)); c['s0'] = c.scale[0]; out.append(c)
    return out
def fall(r, t, n=60, ground=lambda x, y: .05, seed=0, spread=.35, at=None):
    """clods leave the bucket after second t and land on ground(x, y)"""
    s = C.scene; f = F(t); s.frame_set(int(f)); C.view_layer.update(); p0 = at or r['bbucket'].matrix_world @ Vector((.05,0,-.2)); p0 = Vector(p0); R = np.random.default_rng(seed); L = env.clods(None, n, (0,0,0), (.025,.10), SOIL())
    for o in L:
        d = R.uniform(0, 12); p = p0+Vector(R.normal(0, [.16,.20,.06])); v = Vector(R.normal(0, [spread,spread,.1])); sc = o.scale[0]; rx = R.uniform(-6, 6, 3)
        for ff, k in ((f+d-1, 0), (f+d, sc)): o.scale = (k,)*3; o.keyframe_insert('scale', frame=ff)
        for q in range(0, 40, 2):
            tt = q/30; x, y = p.x+v.x*tt, p.y+v.y*tt; g = ground(x, y); z = max(g, p.z+v.z*tt-4.9*tt*tt); o.location = (x, y, z); o.rotation_euler = [a*tt for a in rx]; o.keyframe_insert('location', frame=f+d+q); o.keyframe_insert('rotation_euler', frame=f+d+q)
            if z <= g: break
        linear(o)
# ------------------------------------------------------------------ site
def sitemat():
    def f():
        n = N('sitem'); A_ = lambda fn, s: n.tex(villa.AP+fn+'.jpg', n.coord('Object', s), True, 'BOX').outputs[0]; at = n.add('Attribute', attribute_name='grass').outputs[2]; big = n.add('RGBToBW'); n.set(big.inputs[0], n.tex(villa.AP+'soil.jpg', n.coord('Object', .045, (0,0,.7)), True, 'BOX').outputs[0]); c = n.mix(.55, A_('soil', .36), n.ramp(big.outputs[0], .05, .35, srgb('#8f8f8f'), srgb('#ffffff')), 'MULTIPLY'); c = n.mix(at, c, A_('field_green', .13)); n.p(Base_Color=c, Roughness=.95, Specular_IOR_Level=.2, Normal=n.nmap(n.tex(villa.AP+'soil_n.jpg', n.coord('Object', .36), False, 'BOX').outputs[0], .9)); return n.m
    return mat(('sitem',), f)
def ground(trench=None, seed=0, rocks_=90, tuf=True, tracks=True, site=13, back=True, sk=None, trees=True):
    """worked red laterite plot inside green fields, trees and Sahyadri ridges behind"""
    sky(**{**villa.SUN, 'az': 215, 'elev': 34, 'power': 5.6, **(sk or {})}); h = env.ground(trench=trench, tint='#d9b48e', seed=seed, tracks=tracks, site=site); m = sitemat()
    for o in starts('gf','gc'): o.data.materials.clear(); o.data.materials.append(m)
    for o in starts('gx'): o.data.materials.clear(); o.data.materials.append(pbr('field_green', .05, .95, 0, 'FLAT', var=.9))
    if back: sahyadri(lake=False)
    r = np.random.default_rng(seed+2)
    if trees:
        for i in range(26): a = r.uniform(-.25, PI+.25); d = r.uniform(24, 62); tree(('mango1','bush1')[i % 3 == 0], (d*math.cos(a), d*math.sin(a), -.2), r.uniform(5, 10) if i % 3 else r.uniform(1.5, 3))
        [tree('bush1', (x+r.uniform(-1,1), 19+r.uniform(-2,2), -.1), r.uniform(1.0,2.2)) for x in np.arange(-24, 25, 3.2)]
    if rocks_: env.rocks(rocks_, (-11,11,-9,12), h, avoid=lambda p: (abs(p[1]) < 1.6 and -7 < p[0] < 4) or (trench and trench[0]-.3 < p[0] < trench[1]+.3 and abs(p[1]) < 1.2))
    return h
def rockcut(y=-.9, x0=-9, x1=9, depth=7, soil=.7):
    """ground cut open like a cake: soil on top, basalt below; the cut face is at y"""
    sm = pbr('soil', .36, .95, .9); rk = pbr('stack', .16, .92, 1.0, mul='#8d8a88'); box('sl', (x1-x0,30,soil), ((x0+x1)/2,y+15,-soil/2), sm, None, .02); box('rk', (x1-x0,30.02,depth), ((x0+x1)/2,y+14.99+.02,-soil-depth/2), rk, None, .02); r = np.random.default_rng(3); v = [env._rock(i, 2, .45) for i in range(4)]
    for i in range(46): q = v[i % 4]; s = r.uniform(.05,.16); mesh('ck', np.array(q[0])*s, q[1], rk, None, True, loc=(r.uniform(x0,x1), y+r.uniform(-.02,.05), -soil+r.uniform(-.10,.06)))
    box('gt', (x1-x0,28,.02), ((x0+x1)/2,y+15.2,.0), sitemat(), None, 0)
def boulder(loc, s=1.0, seed=2, parent=None, squash=.8): v, f = env._rock(seed, 3, .55); o = mesh('bou', np.array(v)*[s,s*.9,s*squash], f, K.rockm('#55514d', '#2b2826', 1.6/s**.5), parent, True, loc=loc, angle=24); return o
# ------------------------------------------------------------------ signs, marks
def sg(lines, wd, loc, eye, edge=WHT, t=None, out=None, parent=None):
    """floating sign turned to the camera position"""
    d = Vector(eye)-Vector(loc); return K.sign(lines, wd, loc, math.atan2(d.x, -d.y), edge, parent, t=t, out=out, pitch=-math.atan2(d.z, math.hypot(d.x, d.y))*.6)
def ball(loc, r, col, parent=None, es=1.2): return ell('mk', loc, (r,)*3, K.quiet(simple(col, .3, emit=col, es=es, name='mk'+col+str(es))), parent, 24)
def leader(a, b, col=WHT, r=.014): return tube('ld', [a, b], r, K.quiet(simple(col, .4, emit=col, es=.9, name='ldr'+col)), None, 2)
def arrow(pts, col=AMB, r=.05, head=.17, parent=None):
    """bent arrow through points, drawn on by growing (use grow)"""
    P_ = [Vector(p) for p in pts]; m = K.quiet(simple(col, .3, emit=col, es=1.1, name='arw'+col)); t = tube('ar', P_, r, m, parent, 5); d = (P_[-1]-P_[-2]).normalized(); h = cyl('ah', tuple(P_[-1]), tuple(P_[-1]+d*head*1.7), head, m, parent, 28, .004, .002); t.data.bevel_factor_end = 1; return t, h
def grow(ar, t0, t1):
    c, h = ar; c.data.bevel_factor_mapping_end = 'SPLINE'
    for t, v in ((t0, 0), (t1, 1)): c.data.bevel_factor_end = v; c.data.keyframe_insert('bevel_factor_end', frame=F(t))
    pop(h, t1-.05, .2); return ar
# ------------------------------------------------------------------ cutaway hydraulics (axis +x)
OIL = lambda: simple('#c9500a', .10, coat=1, emit='#d8600c', es=.30, name='oil'); STEEL = lambda: dusty('#a9adb2', .30, .10, metal=.9, coat=0, name='ctst'); CHR = lambda: simple('#e8e8ea', .08, 1.0, name='chrome'); YEL = lambda: dusty('#fcb000', .30, .12, coat=.4, name='ctY'); BLK = lambda: simple('#0c0c0d', .5, name='ctk')
def halftube(x0, x1, ri, ro, m, parent, a0=20, a1=160):
    """tube with the side facing -y cut out"""
    V, Fc = [], []; A = np.radians(np.linspace(-100, 100, 44)); n = len(A)      # angles from +y; the opening is centred on -y
    for x in (x0, x1):
        for q in (ri, ro): V += [(x, q*math.cos(a)*1.0, q*math.sin(a)) for a in A]
    ix = lambda e, q, i: (e*2+q)*n+i
    for i in range(n-1): Fc += [(ix(0,0,i),ix(1,0,i),ix(1,0,i+1),ix(0,0,i+1)), (ix(0,1,i),ix(0,1,i+1),ix(1,1,i+1),ix(1,1,i)), (ix(0,0,i),ix(0,0,i+1),ix(0,1,i+1),ix(0,1,i)), (ix(1,0,i),ix(1,1,i),ix(1,1,i+1),ix(1,0,i+1))]
    Fc += [(ix(0,0,i),ix(0,1,i),ix(1,1,i),ix(1,0,i)) for i in (0, n-1)]; return mesh('ht', V, Fc, m, parent, angle=40)
def cutcyl(loc=(0,0,0), L=2.0, r=.26, parent=None, rot=(0,0,0), col=None):
    """cut-open cylinder. returns dict(root, set(stroke 0..1, t))"""
    e = empty('cc', loc, parent, rot); Y = col or YEL(); th = r*.20; halftube(0, L, r, r+th, Y, e); [cyl('cap', (x-.05*s,0,0), (x+.10*s,0,0), r+th*1.35, Y, e, 48, .012) for x, s in ((0,-1),(L,1))]; [cyl('bt', (-.16,.8*(r+th)*math.cos(q),.8*(r+th)*math.sin(q)), (-.11,.8*(r+th)*math.cos(q),.8*(r+th)*math.sin(q)), r*.10, STEEL(), e, 6, .003) for q in np.arange(0, 6.2, PI/3)]
    oil = empty('oil', (0,0,0), e); o = cyl('ol', (0,0,0), (1,0,0), r*.985, OIL(), oil, 48, 0); p = empty('pis', (0,0,0), e); cyl('ps', (0,0,0), (r*.55,0,0), r*.985, STEEL(), p, 48, .01); [cyl('rg', (x,0,0), (x+r*.07,0,0), r*1.0, BLK(), p, 48, 0) for x in (r*.12,r*.34)]; cyl('rd', (r*.5,0,0), (L*1.12,0,0), r*.42, CHR(), p, 36, .004); ee = empty('eye', (L*1.12,0,0), p); cyl('ey', (r*.35,-r*.36,0), (r*.35,r*.36,0), r*.62, Y, ee, 32, .012); cyl('eyh', (r*.35,-r*.37,0), (r*.35,r*.37,0), r*.27, BLK(), ee, 24, 0); return dict(root=e, oil=oil, pis=p, L=L, r=r, eye=ee)
def stroke(c, ks):
    """ks = [(t, 0..1)]"""
    for t, u in ks: x = c['L']*(.06+.74*u); c['oil'].scale = (x,1,1); c['oil'].keyframe_insert('scale', frame=F(t)); c['pis'].location = (x,0,0); c['pis'].keyframe_insert('location', frame=F(t))
def pipe(pts, r=.05, parent=None, m=None): return tube('pp', pts, r, m or simple('#17181b', .45, name='hose', coat=.2), parent, 4)
def along(pts, u):
    P_ = [Vector(p) for p in pts]; L = [0]; [L.append(L[-1]+(b-a).length) for a, b in zip(P_, P_[1:])]; s = u*L[-1]; j = max(1, next((q for q in range(len(L)) if L[q] >= s-1e-6), len(L)-1)); return P_[j-1].lerp(P_[j], (s-L[j-1])/max(1e-6, L[j]-L[j-1])), (P_[j]-P_[j-1]).normalized(), L[-1]
def flow(pts, t0, t1, n=7, v=1.2, r=.06, col=AMB, parent=None):
    """glowing collars running along a hose: the moving oil"""
    m = K.quiet(simple(col, .3, emit=col, es=1.5, name='fl'+col)); P_ = smooth(pts)
    for i in range(n):
        g = empty('fl', (0,0,0), parent); g.rotation_mode = 'QUATERNION'; cyl('fr', (0,0,-r*.7), (0,0,r*.7), r*1.30, m, g, 20, r*.25); f0, f1 = int(F(t0)), int(math.ceil(F(t1))); L = along(P_, 1)[2]
        for f in range(f0, f1+1): u = (i/n+(f-f0)/30*v/L) % 1; p, d, _ = along(P_, u); g.location = p; g.rotation_quaternion = d.to_track_quat('Z', 'Y'); k = min(1, u*12, (1-u)*12); g.scale = (max(k, 1e-3),)*3; [g.keyframe_insert(q, frame=f) for q in ('location','rotation_quaternion','scale')]
        for f, k in ((f0-1, 1e-3), (f1+1, 1e-3)): g.scale = (k,)*3; g.keyframe_insert('scale', frame=f)
        linear(g)
def smooth(pts, n=10):
    P_ = [Vector(p) for p in pts]; P_ = [P_[0]*2-P_[1]]+P_+[P_[-1]*2-P_[-2]]; O = []
    for i in range(1, len(P_)-2):
        for u in np.linspace(0, 1, n, endpoint=False): a, b, c, d = P_[i-1:i+3]; O.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return O+[P_[-2]]
def gear(loc, r=.3, n=14, w=.12, m=None, parent=None, tooth=.16):
    """spur gear, axis y"""
    e = empty('gr', loc, parent); m = m or STEEL(); P_ = []
    for i in range(n):
        for u, q in ((0,1-tooth/2),(.18,1+tooth/2),(.42,1+tooth/2),(.60,1-tooth/2)): a = 2*PI*(i+u)/n; P_.append((r*q*math.cos(a), r*q*math.sin(a)))
    prism('g', P_, -w/2, w/2, m, e, .006, angle=25); cyl('hb', (0,-w*.75,0), (0,w*.75,0), r*.28, BLK(), e, 24, .006); [cyl('hl', (r*.62*math.cos(a),-w*.52,r*.62*math.sin(a)), (r*.62*math.cos(a),w*.52,r*.62*math.sin(a)), r*.13, BLK(), e, 18, 0) for a in np.arange(0, 6.2, PI/3)]; return e
def spin(o, t0, t1, hz, ax=1):
    for t, v in ((t0, 0), (t1, 2*PI*hz*(t1-t0))): o.rotation_euler[ax] = v; o.keyframe_insert('rotation_euler', index=ax, frame=F(t))
    linear(o)
# ------------------------------------------------------------------ studio floor for the cutaways: workshop bench outdoors
def bench(top=.0, sk=None):
    sky(**{**villa.SUN, 'az': 215, 'elev': 38, 'power': 5.2, **(sk or {})}); W = pbr('walnut', .55, .5, 0); [box('bp', (.62,9.0,.07), (-3.4+i*.63,-2.6,top-.035), W, None, .012) for i in range(12)]; plane('far', -80, 80, 2, 160, -1.0, pbr('field_green', .10, .95, 0, 'FLAT', var=.9)); sahyadri(lake=False); r = np.random.default_rng(1); [tree(('mango1','bush1')[i % 2], (r.uniform(-20,20), r.uniform(14,34), -1.1), r.uniform(3,8)) for i in range(16)]
def studio(sk=None): bench(0, sk); area((-1.6,-3.4,2.6), 90, '#fff0dc', 1.6, (0,0,.5))
def area(*a, **k): return K.area(*a, **k)
def cam(ks, lens=30, f=6, focus=None): return K.cam(ks, lens, f, focus)
def person(who, clip, loc, rot=0, t=None, off=0): return people.person(who, clip, loc, rot, 1, off)

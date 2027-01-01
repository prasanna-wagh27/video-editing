"""the tower (50 floors, raw frame -> finished), its roof, the site and the city around it. Real metres, tower axis at the origin, street level z = 0."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../../../kit')
from crane import *
import cv2
from mathutils.geometry import tessellate_polygon
FH, NF, Z0 = 3.5, 50, 9.0; ROOF = Z0+NF*FH      # 184 m
HP = rounded(rect(40, 31), 6.5, 7)
SH = 3.7       # clear shaft
def holed(g, P, H, z0, z1, m, mt=None):
    """floor slab with holes"""
    P = np.asarray(P, float); L = [P]+[np.asarray(h, float) for h in H]; A_ = np.concatenate(L); t = np.array(tessellate_polygon([[Vector((*p, 0)) for p in q] for q in L])); u_, v_ = A_[t[:, 1]]-A_[t[:, 0]], A_[t[:, 2]]-A_[t[:, 0]]; a = u_[:, 0]*v_[:, 1]-u_[:, 1]*v_[:, 0]; t = np.where((a < 0)[:, None], t[:, ::-1], t)
    for zz, fl in ((z0, 1), (z1, 0)): q = np.concatenate([A_[t], np.full((len(t), 3, 1), zz)], -1)[:, [0,1,2,2]]; g.quads(q[:, ::-1] if fl else q, m if fl else (mt or m), q[..., :2][:, ::-1] if fl else q[..., :2])
    for k, p in enumerate(L):
        q = np.roll(p, -1, 0); V = np.stack([np.c_[p, np.full(len(p), z0)], np.c_[q, np.full(len(p), z0)], np.c_[q, np.full(len(p), z1)], np.c_[p, np.full(len(p), z1)]], 1); cw = area2(p) < 0; g.quads(V[:, ::-1] if (k > 0) != cw else V, m)
shaft = lambda s=SH, x=0, y=0: rect(s, s, x, y)
COLS = [(x, y) for x in (-17.2, -10.3, 10.3, 17.2) for y in (-12.6, -4.6, 4.6, 12.6) if not (abs(x) > 17 and abs(y) > 12)]+[(x, y) for x in (-3.5, 3.5) for y in (-13.6, 13.6)]+[(s*14.6, t*10.8) for s in (-1, 1) for t in (-1, 1)]
LIFTS = [(-5.4, 2.2), (-5.4, -2.2), (5.4, 2.2), (5.4, -2.2)]
def rawc(c='#89837a', size=3.2, lift=0.0):
    """fresh structural concrete: formwork panels, pour lines, leak stains"""
    def f():
        n = N('rawc'); M = n.math; a, r, h = scn(n, 'concrete_wall_008', size, c, 1.0); b, _, h2 = scn(n, 'brushed_concrete', size*.8, c, 1.0); cc = n.mix(n.ramp(n.noise(.3, 5, .65), .4, .62), a, b); st = rgm(n, n.noise(1.0, 5, .7, n.coord('Object', (.9,.9,.07))), .52, .78); cc = n.mix(M('MULTIPLY', st, .38), cc, srgb('#5a544a')); n.p(Base_Color=cc, Roughness=M('ADD', M('MULTIPLY', r, .5), .45)); n.bump(h, .5, .02); return n.m
    return pmat(('rawc', c, size), f)
cgrey = lambda: rawc(); cgrey2 = lambda: rawc('#7d786e', 2.6)
def core(g, z0, z1, m, door=True):
    """lift core: shaft walls round the crane, four lift shafts, lobby doors"""
    a, b, t = 7.6, 4.6, .32; s = SH/2; W_ = lambda x0, x1, y0, y1, za=z0, zb=z1: g.obox((0,0), X_, Y_, x0, x1, y0, y1, za, zb, m); dz = z0+2.3
    for y in (-1, 1): W_(-a, -2.9, *sorted((y*b, y*(b-t)))); W_(2.9, a, *sorted((y*b, y*(b-t)))); W_(-2.9, 2.9, *sorted((y*b, y*(b-t))), dz)
    for x in (-1, 1): W_(*sorted((x*a, x*(a-t))), -b+t, b-t); W_(*sorted((x*(s+t), x*s)), -s-t, s+t); W_(*sorted((x*(a-t), x*(s+t))), -.12, .12)
    for y in (-1, 1): W_(-s, s, *sorted((y*(s+t), y*s)))
def frame_floor():
    """raw structural floor, slab top at z = 0, one storey high"""
    g = Geo(); c = cgrey(); holed(g, offset(HP, .55), [shaft()]+[rect(2.7, 3.2, x, y) for x, y in LIFTS], -.24, 0, c); [g.obox((x,y), X_, Y_, -.42, .42, -.42, .42, 0, FH-.24, cgrey2()) for x, y in COLS]; core(g, 0, FH-.24, c)
    Q = offset(HP, -.6); R_ = np.roll(Q, -1, 0); g.bars(np.c_[Q, np.full(len(Q), FH-.45)], np.c_[R_, np.full(len(Q), FH-.45)], .35, .42, c); return obj(g, 'frame', None, (0,0,-900))
def edge_rail(g, P, z, net=True):
    """orange safety barrier and green net along the slab edge"""
    o_ = simple('#d8571c', .5, name='orail'); P = np.asarray(P); R_ = np.roll(P, -1, 0)
    for h in (.5, 1.05): g.cyls(np.c_[P, np.full(len(P), z+h)], np.c_[R_, np.full(len(P), z+h)], .024, o_, 6)
    for a, b in zip(P, R_): k = max(1, int(round(np.linalg.norm(b-a)/2.0))); q = a+(b-a)*np.arange(k)[:, None]/k; g.cyls(np.c_[q, np.full(k, z)], np.c_[q, np.full(k, z+1.15)], .028, o_, 6)
def netm(c='#2f6b46', op=.55):
    def f():
        n = N('net'); o = n.coord('UV', 14); w = n.add('TexBrick'); w.offset = 0; w.inputs['Brick Width'].default_value = 1; w.inputs['Row Height'].default_value = 1; w.inputs['Mortar Size'].default_value = .18; w.inputs['Scale'].default_value = 1; n.l.new(o, w.inputs['Vector']); n.p(Base_Color=n.mix(n.noise(.6, 4), srgb(c), srgb('#4f8a63')), Roughness=.9, Alpha=n.math('ADD', op, n.math('MULTIPLY', n.noise(.5, 5, .7), .35), True)); return n.m
    return pmat(('net', c, op), f)
def netting(z0, z1, off=1.5):
    """green debris net round the top floors, sagging between poles"""
    P = offset(HP, off); R_ = np.roll(P, -1, 0); L = np.r_[0, np.cumsum(np.linalg.norm(R_-P, axis=1))]; V, U = [], []; q = np.random.default_rng(1); n = int((z1-z0)/1.75)
    S_ = np.linspace(0, L[-1], int(L[-1]/1.0)+1); pt = np.stack([np.interp(S_, L, np.r_[P[:, i], P[0, i]]) for i in (0, 1)], 1); nr = pt/np.linalg.norm(pt, axis=1, keepdims=True); Z = np.linspace(z0, z1, n*2+1); G_ = np.stack([np.concatenate([pt+nr*(.10*np.sin(S_*2.1+i)+.28*(i % 2)*np.abs(np.sin(S_*PI/4)))[:, None], np.full((len(S_), 1), z)], 1) for i, z in enumerate(Z)])
    a = np.stack([G_[:-1, :-1], G_[:-1, 1:], G_[1:, 1:], G_[1:, :-1]], 2).reshape(-1, 4, 3); uu = np.stack(np.meshgrid(S_, Z), -1); u = np.stack([uu[:-1, :-1], uu[:-1, 1:], uu[1:, 1:], uu[1:, :-1]], 2).reshape(-1, 4, 2); g = Geo(); g.quads(a, netm(), u); k = np.linspace(0, len(pt)-1, 34).astype(int); g.cyls(np.c_[pt[k], np.full(34, z0-.5)], np.c_[pt[k], np.full(34, z1+.9)], .035, galv(), 6); o = obj(g, 'netting'); return o
HK = dict(wall='#ece7dc', acc='#5d4a3f', trim='#f4f1ea', glass=dict(bay=1.72, fh=FH, refl=.8, tint='#8fb0b6', lit=.16, blind=.5), stain=.12)
def clad_floor():
    """one finished storey: curved white ledges with glass rails, full-height glazing, bronze blades"""
    g = Geo(); K = kit(**HK); P = HP; br = alum('#a98866', .42, .55); section(g, P, 0, 1, FH, K, lambda i, L, d: ('curtain', dict(bay=1.72, span=.5, fine=False)), body=lambda Q, a, b: holed(g, Q, [shaft(SH+.7)]+[rect(3.0, 3.5, x, y) for x, y in LIFTS], a, b, K['glass'], K['roof'])); E_ = offset(P, 1.35); HL = [shaft()]+[rect(2.7, 3.2, x, y) for x, y in LIFTS]; holed(g, E_, HL, -.30, .04, K['trim']); holed(g, offset(P, 1.30), HL, -.34, -.305, simple('#b9b2a4', .8, name='soffit'))
    R_ = offset(P, 1.24); n = len(R_)
    for i in range(n): w = Wall(g, R_[i], R_[(i+1) % n], [0.0], FH); w.b(0, w.L, -.012, .012, .10, 1.06, K['rglass']); w.b(0, w.L, -.03, .03, 1.06, 1.12, K['alu']); L = w.L; L > 5 and w.b(np.arange(1, L, 1.72)-.02, np.arange(1, L, 1.72)+.02, -.03, .03, .04, 1.06, K['alu'])
    for i in range(len(P)):
        w = Wall(g, P[i], P[(i+1) % len(P)], [0.0], FH)
        if w.L > 12: k = np.arange(w.L/2-4.4, w.L/2+4.5, 2.2); w.b(k-.09, k+.09, .1, 1.55, -.34, FH-.34, br)
    return obj(g, 'clad', None, (0,0,-900))
def lobby(g, K):
    P = rounded(rect(56, 46), 7, 5); z = section(g, P, 0, 1, Z0-.3, K, lambda i, L, d: ('curtain', dict(bay=2.4, span=.6, fine=False))); g.slab(offset(P, 2.2), [5.0], [5.35], K['trim']); g.slab(offset(P, .6), [Z0-.3], [Z0], K['trim'], K['roof']); m = simple('#6d635a', .35, name='gran', bump=.05)
    for i in range(len(P)):
        w = Wall(g, P[i], P[(i+1) % len(P)], [0.0], Z0)
        if w.L > 6: k = np.linspace(0, w.L, int(w.L/7)+1); w.b(k-.45, k+.45, 0, .8, 0, Z0-.3, K['trim'])
def tower(nframe=NF, nclad=NF, roof=True, base=True):
    """returns (frame objects, clad objects) per floor, so they can be switched on over time"""
    g = Geo(); K = kit(**HK); base and (lobby(g, K), obj(g, 'lobby')); f0, c0 = frame_floor(), clad_floor(); Fr, Cl = [], []
    for i in range(nframe): o = link(f0.copy()); o.location = (0,0,Z0+i*FH); Fr.append(o)
    for i in range(nclad): o = link(c0.copy()); o.location = (0,0,Z0+i*FH); Cl.append(o)
    for o in (f0, c0): D().objects.remove(o, do_unlink=True)
    if roof: roof_()
    return Fr, Cl
def deckm():
    """finished roof: screed in bays, white heat-reflecting coat worn through, damp marks, boot and dust traces"""
    def f():
        n = N('hdeck'); M = n.math; t, r, h = scn(n, 'concrete_pavement', 3.4, '#857e73', 1.0); t2, _, h2 = scn(n, 'rough_concrete', 4.2, '#736c61', 1.0); w = rgm(n, n.noise(.28, 7, .7), .42, .60); c = n.mix(w, t, t2); dm = rgm(n, n.noise(.17, 6, .68, n.coord('Object', 1.0, (0,0,.7))), .56, .70); c = n.mix(M('MULTIPLY', dm, .55), c, srgb('#4f4a42')); ck = n.add('TexBrick'); ck.offset = 0; ck.inputs['Scale'].default_value = 1; ck.inputs['Brick Width'].default_value = 3.0; ck.inputs['Row Height'].default_value = 3.0; ck.inputs['Mortar Size'].default_value = .014; n.l.new(n.coord('Object'), ck.inputs['Vector']); c = n.mix(M('MULTIPLY', ck.outputs['Fac'], .7), c, srgb('#3b3833')); n.p(Base_Color=c, Roughness=M('SUBTRACT', .92, M('MULTIPLY', dm, .42)), Specular_IOR_Level=.4); n.bump(M('SUBTRACT', n.mix(w, h, h2), M('MULTIPLY', ck.outputs['Fac'], .5)), .5, .02); return n.m
    return pmat(('hdeck',), f)
def roof_(hole=True):
    """finished roof deck at ROOF: shaft opening with kerb, parapet, machine rooms, plant along the edges; the middle stays free for the cranes"""
    g = Geo(); K = kit(**HK); z = ROOF; holed(g, offset(HP, 1.35), [shaft()] if hole else [], z-.30, z+.03, K['trim'], deckm()); P = offset(HP, 1.2); parapet(g, P, z, 1.15, K, .25, 'trim', rail=True)
    if hole:
        s = SH/2; c = cgrey2()
        for x0, x1, y0, y1 in ((-s-.25, s+.25, -s-.25, -s), (-s-.25, s+.25, s, s+.25), (-s-.25, -s, -s, s), (s, s+.25, -s, s)): g.obox((0,0), X_, Y_, x0, x1, y0, y1, z-.02, z+.40, c)
    b = lambda x, y, a, d, z0, z1, m: g.obox((x,y), X_, Y_, -a/2, a/2, -d/2, d/2, z+z0, z+z1, m if not isinstance(m, str) else K[m])
    for x, y, a, d, h in ((-14.5, 9.2, 7.5, 6.5, 3.6), (14.8, -9.0, 6.5, 6.0, 3.2)): b(x, y, a, d, 0, h, 'wall'); b(x, y, a+.5, d+.5, h, h+.2, 'trim'); sg = -1 if y > 0 else 1; b(x+1.2, y+sg*d/2, 1.0, .1, 0, 2.15, K['dark']); [b(x-1.5, y+sg*d/2, 1.6, .1, q, q+.05, 'alu') for q in np.arange(1.6, 2.7, .12)]; b(x-a*.2, y, a*.35, d*.5, h+.2, h+1.9, K['trim']); g.cyls([A(x+a*.3,y,z+h+.2)], [A(x+a*.3,y,z+h+4.5)], .04, K['alu'], 8)
    for i in range(4): x, y = -2.5+i*3.1+4, 13.0; b(x, y, 2.7, 1.7, .25, 1.95, 'ac'); [g.cyls([A(x+q,y,z+1.95)], [A(x+q,y,z+2.12)], .56, K['dark'], 20) for q in (-.68, .68)]; [b(x+q, y-.86, .8, .03, .5, 1.7, K['dark']) for q in (-.85, 0, .85)]; [b(x+q, y, .12, 1.7, 0, .25, K['dark']) for q in (-1.1, 1.1)]
    b(6, 11.55, 13.5, .55, .55, 1.05, 'pipe'); [b(x, 11.55, .08, .6, 0, .55, K['dark']) for x in np.arange(0, 13, 2)]; [g.cyls([A(-17.5,y_,z+.2)], [A(-9,y_,z+.2)], .08, K['pipe'], 12) for y_ in (4.6, 4.9, 5.2)]
    for x, y in ((-16.2,-2), (-16.2,-4.6)): g.cyls([A(x,y,z+.5)], [A(x,y,z+2.5)], 1.05, K['tank2'], 28); g.cyls([A(x,y,z+2.5)], [A(x,y,z+2.75)], .5, K['tank2'], 20); b(x, y, 2.1, 2.1, .3, .5, K['trim']); [b(x+p, y+q, .2, .2, 0, .3, K['trim']) for p in (-.8, .8) for q in (-.8, .8)]
    return obj(g, 'hroof')
# ------------------------------------------------------------------ city
def traffic():
    O = []
    for c, kd in (('#f1f2f2','suv'),('#23262b','hatch'),('#c9ced3','sedan'),('#8d1a15','hatch'),('#f1f2f2','hatch'),('#2a4468','suv'),('#6d747b','sedan'),('#d9c9a4','suv')):
        e, _ = car(col=c, kind=kd); o = join([w for w in e.children_recursive if w.type == 'MESH'], 'tcar%d' % len(O)); O.append(flat(o))
    e = empty('bus'); R_ = simple('#b8201a', .3, coat=.5, name='busr'); G_ = simple('#0e1519', .06, coat=1, name='busg'); W_ = simple('#eceae4', .5, name='busw', bump=.1); K = simple('#141414', .8, name='busk'); box('b', (11.2,2.55,1.35), (0,0,1.05), R_, e, .12); box('g', (11.1,2.5,.95), (0,0,2.15), G_, e, .1); box('r', (11.2,2.55,.45), (0,0,2.8), W_, e, .15); [box('p', (.12,2.57,1.0), (x,0,2.15), R_, e, .01) for x in np.arange(-4.6, 5.2, 1.4)]; [cyl('wh', (x,s*.95,.5), (x,s*1.29,.5), .5, K, e, 20, .04) for x in (-3.4, 3.5) for s in (-1, 1)]; [box('ac', (1.4,1.5,.3), (x,0,3.1), W_, e, .05) for x in (-2.5, 2)]; O.append(flat(join([w for w in e.children if w.type == 'MESH'], 'tbus')))
    e = empty('rk'); Y = simple('#d9a514', .35, coat=.4, name='rky'); K2 = simple('#171a17', .6, name='rkk'); box('b', (2.3,1.25,.75), (-.1,0,.62), simple('#1d4f31', .4, coat=.3, name='rkg'), e, .1); box('t', (1.9,1.28,.5), (-.25,0,1.5), Y, e, .2); box('w', (.05,1.0,.5), (.85,0,1.25), simple('#0e1519', .06, coat=1, name='busg'), e, 0); [cyl('wh', (x,y-.05,.22), (x,y+.05,.22), .22, K2, e, 16, .02) for x, y in ((1.0,0),(-.8,.5),(-.8,-.5))]; O.append(flat(join([w for w in e.children if w.type == 'MESH'], 'trick'))); return O
def flat(o): bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.parent = None; o.matrix_parent_inverse.identity(); o.location = (0,0,-900); o.rotation_euler = (0,0,0); o.scale = (1,1,1); return o
PX, PY = 104.0, 92.0       # block pitch; the site is block (0, 0)
def rw(i): return 13.0 if i % 3 == 0 else 7.0      # half width of the road on grid line i (line i runs between block i-1 and i)
def block(i, j): return (i-.5)*PX+rw(i), (i+.5)*PX-rw(i+1), (j-.5)*PY+rw(j), (j+.5)*PY-rw(j+1)
def movers(name, protos, P0, P1, H, idx, a, b):
    o = scatter(name, protos, P0, np.ones(len(P0)), R=H, idx=idx); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='m'); k.data.foreach_set('co', np.asarray(P1, np.float32).ravel())
    for t, v in ((a, 0), (b, 1)): k.value = v; k.keyframe_insert('value', frame=F(t))
    linear(o.data.shape_keys); return o
def city(ab, R=3600, near=900, seed=4, cars=True, skip=(), leaves=1500, tall=.30, site=True, low=(), park=()):
    """grid of blocks with footpaths, compound paving, lawns, trees, traffic (keeps left) and the building set; taller near the centre"""
    a, b = ab; q = np.random.default_rng(seed); T, M, L = models(); AL = T+M+L; W_ = np.array([max(o.dimensions.x, 1) for o in AL]); P, Rz, I, S_ = [], [], [], []; TR, G_ = [], Geo(); pv, pv2, soil, lawn, foot = pbrm('square_concrete_pavers', 3.2, '#c4bbad', .8), pbrm('interlocking_concrete_pavers', 2.6, '#bfae9c', .8), pbrm('dirt_aerial_02', 16, '#b3a592', .9, sat=.45), pbrm('leafy_grass', 6, '#7f9a55', .8, sat=.9), pbrm('concrete_pavement', 4, '#cfc9bd', .8); kerb = concrete('#bdb7aa', 2)
    rc = lambda x0, x1, y0, y1, z, m: G_.quads([[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]], m); ni, nj = int(R/PX)+1, int(R/PY)+1
    for i in range(-ni, ni+1):
        for j in range(-nj, nj+1):
            cx, cy = i*PX, j*PY; d = math.hypot(cx, cy)
            if d > R: continue
            x0, x1, y0, y1 = block(i, j); r_ = q.random(3)
            if d < 1500: G_.obox((0,0), X_, Y_, x0, x1, y0, y1, -.1, .15, foot)
            else: rc(x0, x1, y0, y1, .1, foot)
            if i == 0 and j == 0 or (i, j) in skip: continue
            f = 3.0; kind = 'park' if r_[0] < .05 and d > 150 else 'tall' if r_[0] < .05+tall*math.exp(-(d/1700)**2)+.05 else 'mid' if r_[0] < .55 else 'low'; kind = 'low' if (i, j) in low else 'park' if (i, j) in park else kind; gm = lawn if kind in ('park', 'tall') else (pv, pv2, soil)[int(r_[1]*3)]; rc(x0+f, x1-f, y0+f, y1-f, .17, gm); X0, X1, Y0, Y1 = x0+f, x1-f, y0+f, y1-f; w, h = X1-X0, Y1-Y0; mx, my = (X0+X1)/2, (Y0+Y1)/2
            if kind == 'tall':
                k = int(q.integers(len(T))); P.append((mx+q.uniform(-6, 6), my+q.uniform(-5, 5), .15)); Rz.append(q.integers(4)*PI/2 if max(T[k].dimensions.x, T[k].dimensions.y) < h-4 else q.integers(2)*PI); I.append(k); S_.append(q.uniform(.92, 1.08)); rc(mx-26, mx+26, my-22, my+22, .18, pv)
                for _ in range(16 if d < near*1.8 else 7): s_ = q.integers(4); u = q.uniform(0, 1); TR.append((X0+3+(w-6)*u if s_ < 2 else (X0+3.5 if s_ == 2 else X1-3.5), (Y0+3.5 if s_ == 0 else Y1-3.5) if s_ < 2 else Y0+3+(h-6)*u))
            elif kind == 'mid':
                n = 2 if w > 62 else 1
                for c in range(n): k = len(T)+int(q.integers(len(M))); o = AL[k]; rot = 1 if o.dimensions.x > w/n-3 else int(q.integers(2)); P.append((X0+w*(c+.5)/n, my+q.uniform(-4, 4), .15)); Rz.append(rot*PI/2+PI*q.integers(2)); I.append(k); S_.append(q.uniform(.95, 1.05)); [TR.append((X0+w*(c+.5)/n+q.uniform(-18, 18), (Y0+3 if q.random() < .5 else Y1-3))) for _ in range(5)]
            elif kind == 'low':
                nx, ny = max(2, int(w//25)), max(2, int(h//20))
                for c in range(nx):
                    for e in range(ny):
                        if q.random() < .10: TR += [(X0+w*(c+.5)/nx+q.uniform(-6, 6), Y0+h*(e+.5)/ny+q.uniform(-5, 5)) for _ in range(4)]; continue
                        k = len(T)+len(M)+int(q.integers(len(L))); P.append((X0+w*(c+.5)/nx, Y0+h*(e+.5)/ny, .15)); Rz.append(PI*(q.random() < .5)); I.append(k); S_.append(min(1.0, (w/nx-1.0)/AL[k].dimensions.x, (h/ny-1.0)/AL[k].dimensions.y)*q.uniform(.94, 1))
            else: TR += [(q.uniform(X0+3, X1-3), q.uniform(Y0+3, Y1-3)) for _ in range(46)]
            if d < 2200:       # street trees
                st = 11.0 if d < near else 19.0
                for y_ in (y0+1.3, y1-1.3): u = np.arange(x0+5, x1-4, st)+q.uniform(-2, 2, len(np.arange(x0+5, x1-4, st))); TR += [(v, y_) for v in u if q.random() < .75]
                for x_ in (x0+1.3, x1-1.3): u = np.arange(y0+7, y1-6, st); TR += [(x_, v) for v in u+q.uniform(-2, 2, len(u)) if q.random() < .75]
    scatter('bldgs', AL, np.array(P), np.array(S_), R=np.array(Rz, float), idx=np.array(I)); mesh('road', [(-9000,-9000,0),(9000,-9000,0),(9000,9000,0),(-9000,9000,0)], [(0,1,2,3)], asph(), None, False); TR = np.array(TR); dd = np.hypot(*TR.T); protos = [tree_proto(40+i, 8.5, leaves, .42 if leaves < 3000 else .26, True, leafmat('#1b3d14', '#4f7a2a', 6)) for i in range(6)]; scatter('trees', protos, np.c_[TR, np.full(len(TR), .15)], q.uniform(.55, 1.15, len(TR)), idx=q.integers(0, 6, len(TR)))
    # lane marks
    wm = line(); nr = int(near*1.3/PX)+1
    for i in range(-nr, nr+1):
        x = (i-.5)*PX; y = np.arange(-nr*PY, nr*PY, 9.0); big = i % 3 == 0; k = (np.abs((y+1.5-PY/2+PY*50) % PY-0) > 14)
        if big: G_.obox((0,0), X_, Y_, x-.9, x+.9, y[k], y[k]+9.0, 0, .22, kerb); G_.obox((0,0), X_, Y_, x-.7, x+.7, y[k], y[k]+9.0, .2, .25, lawn)
        for o_ in ((-7.0, 7.0) if big else (0,)): G_.quads(np.stack([np.c_[np.full(k.sum(), x+o_+sx*.08), y[k]+sy*3.0, np.full(k.sum(), .012)] for sx, sy in ((-1,0),(1,0),(1,1),(-1,1))], 1), wm)
        for s in (-1, 1): G_.quads(np.stack([np.c_[np.full(k.sum(), x+s*(rw(i)-.5)+sx*.06), y[k]+sy*9.0, np.full(k.sum(), .012)] for sx, sy in ((-1,0),(1,0),(1,1),(-1,1))], 1), wm)
    for j in range(-nr, nr+1):
        y = (j-.5)*PY; x = np.arange(-nr*PX, nr*PX, 9.0); big = j % 3 == 0; k = (np.abs((x+1.5-PX/2+PX*50) % PX-0) > 14)
        if big: G_.obox((0,0), X_, Y_, x[k], x[k]+9.0, y-.9, y+.9, 0, .22, kerb); G_.obox((0,0), X_, Y_, x[k], x[k]+9.0, y-.7, y+.7, .2, .25, lawn)
        for o_ in ((-7.0, 7.0) if big else (0,)): G_.quads(np.stack([np.c_[x[k]+sx*3.0, np.full(k.sum(), y+o_+sy*.08), np.full(k.sum(), .012)] for sx, sy in ((0,-1),(1,-1),(1,1),(0,1))], 1), wm)
    for i in range(-4, 5):      # zebra crossings near the site
        for j in range(-4, 5):
            X, Y = (i-.5)*PX, (j-.5)*PY
            for s in (-1, 1): u = np.arange(-rw(i)+1, rw(i)-1, 1.1); G_.quads(np.stack([np.c_[X+u+sx*.5, np.full(len(u), Y+s*(rw(j)+2.2)+sy*3.0-1.5), np.full(len(u), .014)] for sx, sy in ((0,0),(1,0),(1,1),(0,1))], 1), wm)
    obj(G_, 'ground')
    if cars:
        PR = traffic(); c0, c1, H, Ix = [], [], [], []
        for ax in (0, 1):
            pit, oth = (PX, PY) if ax == 0 else (PY, PX)
            for i in range(-nr, nr+1):
                big = i % 3 == 0; c = (i-.5)*pit
                for s in (-1, 1):
                    for l in ((3.6, 9.8) if big else (3.3,)):
                        u = -near*1.25+q.uniform(0, 20)
                        while u < near*1.25:
                            k = int(q.choice(10, p=[.14,.12,.13,.09,.13,.09,.11,.06,.05,.08])); v = q.uniform(7.5, 10.5)*(b-a)*s; p = lambda w_: (c-s*l, w_, .01) if ax == 0 else (w_, c+s*l, .01)     # heading +y drives on the left = -x side
                            if q.random() < .8: c0.append(p(u)); c1.append(p(u+v)); H.append(PI/2*s if ax == 0 else (0 if s > 0 else PI)); Ix.append(k)
                            u += 7+5*(k == 8)+q.exponential(13 if big else 24)
        c0, c1, H, Ix = map(np.array, (c0, c1, H, Ix)); k = np.hypot(c0[:, 0], c0[:, 1]) < near*1.25; movers('cars', PR, c0[k], c1[k], H[k].astype(float), Ix[k], a, b)
    # low hills far away
    X, Y = np.meshgrid(np.linspace(-16000, 16000, 260), np.linspace(-16000, 16000, 260)); r = np.hypot(X, Y); Z = np.clip((nz(X, Y, 5200, 6, 3)+.35)*520, 0, None)*np.clip((r-6200)/3500, 0, 1)-2; gridm('hills', X, Y, Z, pbrm('aerial_grass_rock', 900, '#7f8f62', .8), (r > 5600)[:-1, :-1]); print('city', len(P), 'buildings', len(TR), 'trees', flush=True); return dict(P=np.array(P), I=np.array(I), S=np.array(S_), R=np.array(Rz), M=AL, nt=len(T))
def asph():
    def f():
        n = N('asph'); M = n.math; c, r, h = scan(n, 'asphalt_04', 5, '#b4b4b6', 1, None, .3, .72); c2 = n.mix(M('MULTIPLY', rgm(n, n.noise(.05, 6, .66), .45, .68), .5), c, srgb('#6d675f')); far_ = rgm(n, n.add('CameraData').outputs['View Distance'], 500, 2500); c2 = n.mix(M('MULTIPLY', far_, .6), c2, srgb('#77736b')); n.p(Base_Color=c2, Roughness=.9); n.bump(h, .3, .02); return n.m
    return pmat(('asph',), f)
def garden():
    """the finished tower's plot: paving, lawns, hedges, drive"""
    g = Geo(); x0, x1, y0, y1 = block(0, 0); rc = lambda a, b, c, d, z, m: g.quads([[(a,c,z),(b,c,z),(b,d,z),(a,d,z)]], m); rc(x0+2.6, x1-2.6, y0+2.6, y1-2.6, .18, pbrm('square_concrete_pavers', 2.4, '#c9bfae', .8)); lawn = pbrm('leafy_grass', 3, '#7f9a55', .8)
    obj(g, 'plot')
def soilm():
    """trodden earth of a building plot: two scans at true average colour, damp and dusty areas, gravel"""
    def f():
        n = N('soilm'); M = n.math; a, r, h = scn(n, 'dirt_aerial_02', 11, '#84705a', .9); b, _, h2 = scn(n, 'gravelly_sand', 2.4, '#9a8a74', 1.0); w = rgm(n, n.noise(.09, 7, .7), .42, .60); c = n.mix(w, a, b); d = rgm(n, n.noise(.05, 6, .66, n.coord('Object', 1, (9,4,0))), .54, .68); c = n.mix(M('MULTIPLY', d, .45), c, srgb('#4f4336')); n.p(Base_Color=c, Roughness=.95); n.bump(n.mix(w, h, h2), .6, .04); return n.m
    return pmat(('soilm',), f)
def sitehoard():
    """construction plot: hoarding, soil, cabins, rebar, sand, mixer bay"""
    g = Geo(); x0, x1, y0, y1 = block(0, 0); x0 += 2.6; x1 -= 2.6; y0 += 2.6; y1 -= 2.6; g.quads([[(x0,y0,.19),(x1,y0,.19),(x1,y1,.19),(x0,y1,.19)]], soilm()); hm = pbrm('box_profile_metal_sheet', 2.2, '#3f74a8', .9)
    for A_, B_ in (((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))): w = Wall(g, A_, B_, [0.19], 2.6); k = np.arange(0, w.L-.1, 2.4); w.b(k+.01, np.minimum(k+2.39, w.L), -.03, .02, 0, 2.5, hm); w.b(k-.04, k+.04, -.12, -.03, 0, 2.6, galv())
    return obj(g, 'hoard')

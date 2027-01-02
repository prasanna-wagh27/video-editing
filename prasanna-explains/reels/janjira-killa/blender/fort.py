"""Murud-Janjira sea fort, real metres, sea level z = 0. The main gate faces -y, s = metres along the wall from the gate (counter-clockwise).
Ring wall, 19 round bastions, gate hidden between two of them, back door, two fresh-water tanks, ruins, palms, bare rock, sea with foam, sailing ships, boats, cannon, smoke.
Simplified: the fort is a little smaller than the real one, so that it fits a tall frame."""
import sys, os, json
HR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HR+'/../../../kit')
import real
from real import *
from trees import tree_real
real.HD.update(clear='kloofendal_43d_clear_puresky', noon='qwantani_noon_puresky', puff='kloppenheim_02_puresky')
SJ = json.load(open(HR+'/shots.json')); CUTS = {k: tuple(v) for k, v in SJ['cuts'].items()}; NOW = ['s01']; POPS = []
def w(txt, end=False):
    for t, a, e, s in SJ['words']:
        if s == NOW[0] and txt in t: return e if end else a
    raise KeyError((NOW[0], txt))
def tag(lines, wd, loc, col=AMBER, t=None, yaw=0.0, pitch=0.0, out=None):
    """dark sign standing in the scene"""
    if t is not None: POPS.append(t)
    e = sign([(x, 1.0, WHITE) if isinstance(x, str) else x for x in lines], wd, loc, yaw, col, t=t, out=out, pitch=pitch)
    for q in e.children_recursive: q.visible_shadow = False
    return e
def tg(lines, wd, loc, c, col=AMBER, t=None, out=None):
    """sign turned to the camera position c"""
    d = Vector(c)-Vector(loc); return tag(lines, wd, loc, col, t, math.atan2(d.x, -d.y), -math.atan2(d.z, math.hypot(d.x, d.y))*.9, out)
# ------------------------------------------------------------------ outline
A_, B_ = 115.0, 80.0; WALK, TOPZ = 10.0, 11.0; NB = 19
def _line():
    th = -PI/2+np.linspace(0, 2*PI, 9000); k = 1+.035*np.sin(2*th+.6)+.022*np.sin(3*th+2.1); q = lambda v: np.sign(v)*np.abs(v)**.90; x, y = A_*q(np.cos(th))*k, B_*q(np.sin(th))*k
    for _ in range(400): x[:-1] = (np.roll(x[:-1], 1)+x[:-1]+np.roll(x[:-1], -1))/3; y[:-1] = (np.roll(y[:-1], 1)+y[:-1]+np.roll(y[:-1], -1))/3
    x[-1], y[-1] = x[0], y[0]; d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; return x, y, d
LX, LY, LD = _line(); LEN = LD[-1]
def P(s):
    s = np.mod(s, LEN); return np.stack([np.interp(s, LD, LX), np.interp(s, LD, LY)], -1)
def nrm(s): t = P(np.asarray(s)+.8)-P(np.asarray(s)-.8); t = t/np.linalg.norm(t, axis=-1, keepdims=True); return np.stack([t[..., 1], -t[..., 0]], -1)
GB = 12.5; SP = (LEN-2*GB)/18
BS = [(-GB, 8.5, 4.0), (GB, 8.5, 4.0)]+[(GB+SP*k, 7.3, 2.6) for k in range(1, 18)]          # (s, radius, centre outside the wall line)
def bcen(i): s, r, p = BS[i]; return P(s)+nrm(s)*p
def bang(i): n = nrm(BS[i][0]); return math.atan2(n[1], n[0])
Y0 = float(P(0)[1]); SB = GB+SP*9.5                                                          # front wall line, back door
def inside(X, Y):
    from matplotlib.path import Path as MP
    return MP(np.stack([LX[::20], LY[::20]], 1)).contains_points(np.stack([X.ravel(), Y.ravel()], 1)).reshape(X.shape)
def inside(X, Y):
    import cv2; c = np.stack([LX[::10], LY[::10]], 1).astype(np.float32); return np.array([cv2.pointPolygonTest(c, (float(a), float(b)), True) for a, b in zip(X.ravel(), Y.ravel())]).reshape(X.shape)
# ------------------------------------------------------------------ materials
def texset(n, name, size, tint, val, sat, uv, vec=None):
    if uv: v = vec or n.coord('UV', 1/size); pr = 'FLAT'
    else: v = vec or n.coord('Object', 1/size); pr = 'BOX'
    c = n.tex(PH+name+'_diff.jpg', v, True, pr).outputs[0]; h = n.tex(PH+name+'_disp.jpg', v, False, pr).outputs[0]; q = n.add('HueSaturation'); q.inputs['Saturation'].default_value = sat; q.inputs['Value'].default_value = val; n.set(q.inputs['Color'], c); c = q.outputs[0]
    if tint: c = n.mix(1.0, c, srgb(tint), 'MULTIPLY')
    return c, h
def stone(uv=False, size=3.4, sea_=True, val=1.95, tint='#ead9c0'):
    """old coursed masonry: warm stone, black monsoon streaks, green and wet near the water"""
    def f():
        n = N('stone'); c, h = texset(n, 'old_stone_wall', size, tint, val, .80, uv); c1, h1 = texset(n, 'medieval_blocks_05', size*.86, '#dccdb4', val*.60, .62, uv); k = n.ramp(n.noise(.11, 4, .6, n.coord('Object')), .47, .57); c = n.mix(k, c, c1); h = n.mix(k, h, h1)
        c2, _ = texset(n, 'defense_wall_02', 23, None, 1.0, .9, uv); c = n.mix(.55, c, n.mix(1.0, c, n.mix(.35, c2, (1,1,1,1)), 'MULTIPLY')); q = n.add('HueSaturation'); q.inputs['Value'].default_value = 1.35; n.set(q.inputs['Color'], c); c = q.outputs[0]
        g = n.add('NewGeometry'); s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); z = s.outputs[2]; st = n.noise(1.0, 6, .68, n.coord('Object', (.55,.55,.045))); c = n.mix(n.math('MULTIPLY', n.ramp(st, .50, .70), .62), c, srgb('#3b3226'))
        big = n.noise(.045, 5, .6, n.coord('Object')); c = n.mix(n.math('MULTIPLY', n.ramp(big, .42, .66), .32), c, srgb('#b08a63')); r = .88
        if sea_:
            w_ = n.noise(.5, 5, .65, n.coord('Object', (1,1,.5))); zz = n.math('ADD', z, n.math('MULTIPLY', n.math('SUBTRACT', w_, .5), 2.6)); gr = n.math('SUBTRACT', 1.0, n.ramp(n.math('DIVIDE', zz, 5.0), .20, .62)); c = n.mix(n.math('MULTIPLY', gr, .55), c, srgb('#59602f')); we = n.math('SUBTRACT', 1.0, n.ramp(n.math('DIVIDE', zz, 5.0), .10, .30)); c = n.mix(n.math('MULTIPLY', we, .80), c, srgb('#1c1a12')); r = n.math('SUBTRACT', .88, n.math('MULTIPLY', we, .55))
        n.p(Base_Color=c, Roughness=r, Specular_IOR_Level=.35); n.bump(h, .85, .16); return n.m
    return pmat(('stone', uv, size, sea_, val, tint), f)
def paving(): return pbrm('cobblestone_floor_001', 3.0, '#e9d3b0', 1.0, .5, .05, .6, 1.5)
def ironm():
    def f(): n = N('iron'); a = n.noise(3, 8, .7); c = n.mix(n.ramp(a, .46, .66), srgb('#23262a'), srgb('#5d3a22')); n.p(Base_Color=c, Metallic=.55, Roughness=n.math('ADD', .34, n.math('MULTIPLY', a, .3))); n.bump(n.noise(38, 5, .7), .35, .012); return n.m
    return pmat(('ironc',), f)
def wood(val=1.0, tint='#c98d55'): return pbrm('medieval_wood', 1.5, tint, .8, .6, .03, 1.1, val*1.25)
def black(): return simple('#050403', .95, name='blk', spec=0)
def rockmat():
    def f():
        n = N('rockb'); c, r, h = scan(n, 'rock_face_03', 5, '#b7a48f', .95, None, .42, .95); c2, _, h2 = scan(n, 'cliff_side', 11, '#b9aa9a', .9, None, .38, 1.15, False); k = n.ramp(n.noise(.07, 6, .65, n.coord('Object')), .40, .62); c = n.mix(k, c, c2); h = n.mix(k, h, h2); s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); z = n.math('ADD', s.outputs[2], n.math('MULTIPLY', n.math('SUBTRACT', n.noise(.3, 5, .6, n.coord('Object')), .5), 2.2)); we = n.math('SUBTRACT', 1.0, n.ramp(n.math('DIVIDE', z, 4.0), .12, .48))
        nn = n.add('NewGeometry'); sn = n.add('SeparateXYZ'); n.l.new(nn.outputs['Normal'], sn.inputs[0]); gr = n.math('MULTIPLY', n.ramp(sn.outputs[2], .80, .95), n.math('MULTIPLY', n.ramp(n.math('DIVIDE', z, 10.0), .42, .62), n.ramp(n.noise(.16, 9, .78, n.coord('Object')), .46, .53))); gs, _, _ = scan(n, 'leafy_grass', 2.6, '#b4d468', .95, None, 1.15, 1.25); c = n.mix(gr, c, gs); c = n.mix(n.math('MULTIPLY', we, .8), c, srgb('#15130f')); n.p(Base_Color=c, Roughness=n.math('SUBTRACT', .9, n.math('MULTIPLY', we, .6))); n.bump(h, 1.0, .5); return n.m
    return pmat(('rockb',), f)
def groundm():
    def f():
        n = N('gr'); c, r, h = scan(n, 'leafy_grass', 7, '#d8e394', .9, None, 1.05, 1.35); c2, _, h2 = scan(n, 'red_laterite_soil_stones', 6, '#e9b98d', .8, None, .9, 1.3, False); k = n.ramp(n.noise(.055, 6, .65, n.coord('Object')), .52, .62); n.p(Base_Color=n.mix(k, c, c2), Roughness=.95); n.bump(n.mix(k, h, h2), .8, .2); return n.m
    return pmat(('grd',), f)
def clothm(c='#efe3c8'):
    def f():
        n = N('sail'); n.n.remove(n.b); d = n.add('BsdfDiffuse'); t = n.add('BsdfTranslucent'); s = n.add('SeparateXYZ'); n.l.new(n.coord('UV'), s.inputs[0]); seam = n.math('LESS_THAN', n.math('FRACT', n.math('MULTIPLY', s.outputs[0], 7.0)), .045); col = n.mix(n.math('ADD', n.math('MULTIPLY', seam, .35), n.math('MULTIPLY', n.noise(1.2, 5, .6), .35)), srgb(c), srgb('#a98d62')); n.set(d.inputs[0], col); n.set(t.inputs[0], col); m = n.add('MixShader'); m.inputs[0].default_value = .38; n.l.new(d.outputs[0], m.inputs[1]); n.l.new(t.outputs[0], m.inputs[2]); n.l.new(m.outputs[0], n.out.inputs[0]); return n.m
    return pmat(('sail', c), f)
# ------------------------------------------------------------------ builders
def sweep(name, pts, nor, prof, m, parent=None, closed=True, us=None, angle=40):
    """profile [(offset outwards, z)] swept along a line; UV in metres"""
    pts, nor = np.asarray(pts, float), np.asarray(nor, float); n, k = len(pts), prof.shape[-2]; pr = np.broadcast_to(prof, (n, k, 2)); V = np.zeros((n, k, 3)); V[..., :2] = pts[:, None]+nor[:, None]*pr[..., :1]; V[..., 2] = pr[..., 1]; u = us if us is not None else np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; p0 = pr[0]; v = np.r_[0, np.cumsum(np.hypot(*np.diff(p0, axis=0).T))]
    i, j = np.meshgrid(np.arange(n-1), np.arange(k-1), indexing='ij'); i, j = i.ravel(), j.ravel(); q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; F_ = np.stack([a*k+b for a, b in q], 1); U = np.stack([np.stack([u[a], v[b]], 1) for a, b in q], 1).reshape(-1, 2)
    me = D().meshes.new(name); me.vertices.add(n*k); me.vertices.foreach_set('co', V.reshape(-1, 3).astype(np.float32).ravel()); me.loops.add(F_.size); me.loops.foreach_set('vertex_index', F_.astype(np.int32).ravel()); me.polygons.add(len(F_)); me.polygons.foreach_set('loop_start', np.arange(len(F_), dtype=np.int32)*4); me.polygons.foreach_set('use_smooth', np.ones(len(F_), bool)); me.materials.append(m); me.update(); me.uv_layers.new().data.foreach_set('uv', U.astype(np.float32).ravel()); me.set_sharp_from_angle(angle=math.radians(angle)); o = link(D().objects.new(name, me), parent); o['uvok'] = 1; return o
def lathe(name, prof, m, parent=None, a0=-PI, a1=PI, seg=72):
    a = np.linspace(a1, a0, seg+1) if False else np.linspace(a0, a1, seg+1); d = np.stack([np.cos(a), np.sin(a)], 1); r = max(p[0] for p in prof); return sweep(name, d*0, d, np.array(prof, float), m, parent, us=(a-a0)*r)
def arch(wd, h, z0=0.0, n=9):
    """pointed arch outline from the lower right, over the top, to the lower left"""
    s = h-wd*.80; R_ = wd*.86; o = []
    for i in range(n+1): t = i/n; a = t*math.acos((R_-wd/2)/R_); o.append((R_*math.cos(a)-(R_-wd/2), z0+s+R_*math.sin(a)*(wd*.80)/(R_*math.sin(math.acos((R_-wd/2)/R_)))))
    return [(wd/2, z0)]+o+[(-x, z) for x, z in o[::-1]][1:]+[(-wd/2, z0)]
def merlon(name='ml', parent=None, loc=(0,0,0), rot=0.0, s=1.0):
    """leaf-shaped battlement, 1.35 wide, 1.25 high, thickness along x"""
    e = prism(name, [(x*s, z*s) for x, z in [(-.68,-.1),(-.68,.55),(-.60,.80),(-.40,1.02),(-.18,1.14),(0,1.28),(.18,1.14),(.40,1.02),(.60,.80),(.68,.55),(.68,-.1)]], -.36*s, .36*s, stone(False, 2.2, False), parent, .07, loc, (0,0,rot+PI/2)); return e
_PR = {}
def clone(key, build, loc=(0,0,0), rot=0, parent=None, scale=1.0):
    if key not in _PR: e = build(); bake(e); e.location = (0,0,-900); C.view_layer.update(); _PR[key] = e
    e = empty('cl', loc, parent, (0,0,rot)); e.scale = (scale,)*3
    for c in _PR[key].children_recursive:
        if c.type == 'MESH': q = c.copy(); link(q, e); q.matrix_parent_inverse.identity(); q.matrix_basis = _PR[key].matrix_world.inverted()@c.matrix_world
    return e
def bastion_build(r, ports=True):
    def f():
        e = empty('bs', (0,0,0)); zs = np.linspace(-4, 9.5, 12); body = [(r+1.15*((9.5-z)/13.5)**1.3, z) for z in zs]+[(r+.28,9.62),(r+.28,10.02),(r,10.14),(r,11.0),(r-.8,11.0),(r-.8,10.0),(.02,10.0)]
        lathe('bd', body[:-2]+[(r-.8,9.9)], stone(True), e, -2.05, 2.05, 64); lathe('bk', [(r+1.1,-4),(r,9.5),(r,9.99)], stone(True), e, 2.05, 2*PI-2.05, 24); lathe('fl', [(r-.7,10.17),(.02,10.17)], paving(), e, seg=48); n = int(4.1*(r-.4)/2.0)
        for a in np.linspace(-2.0, 2.0, n): merlon('ml', e, ((r-.4)*math.cos(a),(r-.4)*math.sin(a),11.0), a)
        if ports:
            for a in (-.95, 0, .95):
                q = empty('pt', ((r+.44)*math.cos(a),(r+.44)*math.sin(a),0), e, (0,0,a+PI/2)); o = arch(1.5, 2.0, 5.2); i = arch(1.05, 1.62, 5.2); prism('pf', o+i[::-1], -.12, .8, stone(False, 2.2, False), q, .03); prism('pb', i, .12, .9, black(), q, 0); cyl('pc', (0,.5,5.85), (0,-.75,5.95), .21, ironm(), q, 16, .02, .17); cyl('pm', (0,-.72,5.948), (0,-.77,5.952), .11, black(), q, 12, 0)
        return e
    return f
def bastion(i, parent=None, ports=True):
    s, r, p = BS[i]; c = bcen(i); return clone(('bast', r, ports), bastion_build(r, ports), (c[0], c[1], 0), bang(i), parent)
def ring(parent=None, gaps=True, gate=True, back=True):
    """the wall itself: battered outer face, string course, walkway, parapet"""
    s = np.linspace(0, LEN, int(LEN/.7)); k = np.zeros(len(s), bool); hs = []
    for b, r, p in BS: q = math.sqrt(r*r-p*p)-.5; hs.append((b % LEN, q)); k |= np.abs((s-b+LEN/2) % LEN-LEN/2) < q
    if not gaps: k[:] = False
    zs = np.linspace(-4, 9.5, 12); pr = [(1.15*((9.5-z)/13.5)**1.3, z) for z in zs]+[(.28,9.62),(.28,10.02),(0,10.14),(0,11.0),(-.8,11.0),(-.8,10.0),(-5.0,10.0),(-5.15,3.0)]; pr = np.array(pr); R_ = np.repeat(pr[None], len(s), 0); j = np.nonzero(k)[0]; R_[np.ix_(j, [15, 16], [1])] = 10.0
    q = P(s); q[-1] = q[0]; e = empty('ring', (0,0,0), parent); sweep('wl', q, nrm(s), R_, stone(True), e, us=s); wk = np.repeat(np.array([[(-.75,10.16),(-4.95,10.16)]]), len(s), 0); wk[j, 0, 0] = .32; sweep('wk', q, nrm(s), wk, paving(), e, us=s)
    m = np.arange(0, LEN-.9, 1.98); ok = np.ones(len(m), bool)
    if gaps:
        for b, h in hs: ok &= np.abs((m-b+LEN/2) % LEN-LEN/2) > h+.55
    if gate: ok &= np.abs((m+LEN/2) % LEN-LEN/2) > 5.6
    m = m[ok]; n = nrm(m); c = P(m)-n*.4; pz = np.full(len(m), 11.0); o = merlon('mlp'); o.location = (0,0,-900); bake_one(o); g = scatter('mer', [o], np.stack([c[:, 0], c[:, 1], pz], 1), 1.0, R=np.arctan2(n[:, 1], n[:, 0])); g.parent = e; return e
def bake_one(o):
    """apply the modifiers and rotation of one object"""
    C.view_layer.update(); dg = C.evaluated_depsgraph_get(); me = D().meshes.new_from_object(o.evaluated_get(dg)); me.transform(Matrix.Rotation(o.rotation_euler[2], 4, 'Z')); o.modifiers.clear(); o.data = me; o.rotation_euler = (0,0,0); return o
# ------------------------------------------------------------------ gate
GW, GH, GZ = 3.5, 4.7, 1.7
def door_leaf(w_, h_, m, parent, x=0, studs=True):
    """half of a pointed double door, hinge on the outer edge; spikes of iron"""
    return None
def gate(parent=None, relief_=True, door=True, steps=True):
    """gatehouse between the two big bastions; returns the empty and the door group"""
    y = Y0; e = empty('gate', (0,0,0), parent); st = stone(False, 3.0); a = arch(GW, GH, GZ); pts = [(5.6,-4),(5.6,12.0),(-5.6,12.0),(-5.6,-4),(-GW/2,-4)]+a[::-1]+[(GW/2,-4)]
    prism('gh', pts, y-2.3, y+.3, st, e, .06); [merlon('gm', e, (x,y-1.9,12.0), -PI/2) for x in (-4.6,-2.3,0,2.3,4.6)]; box('gs', (11.4,.35,.4), (0,y-2.42,10.35), stone(False, 2.2, False), e, .05)
    o = arch(GW+1.1, GH+.65, GZ); prism('gf', o+a[::-1], y-2.52, y-2.2, stone(False, 1.7, False, 1.6), e, .05); o2 = arch(GW+2.3, GH+1.35, GZ); o1 = arch(GW+1.7, GH+1.05, GZ); prism('gf2', o2+o1[::-1], y-2.46, y-2.2, stone(False, 1.7, False, 1.6), e, .04)
    for s_ in (-1, 1):                                                                         # rosettes above the arch
        revolve('rs', [(.001,0),(.10,-.10),(.20,-.03),(.30,-.09),(.42,-.03),(.50,0)], stone(False, 1.7, False, 1.6), e, 28, (s_*3.1,y-2.4,GZ+GH+.2))
    prism('gb', arch(GW+.1, GH+.1, GZ), y-.55, y-.2, black(), e, 0); d = empty('door', (0,y-1.0,0), e)
    if door:
        W_ = wood(1.0)
        for s_ in (-1, 1):
            h = empty('leaf', (s_*GW/2,0,0), d); q = [(x-s_*GW/2, z) for x, z in a if x*s_ >= -1e-6]; q = q+[(-s_*GW/2+s_*.02, GZ)]; q = sorted(q, key=lambda p: 0) if False else q
            if s_ > 0: poly = [(0, GZ)]+[(x-GW/2, z) for x, z in a[1:len(a)//2+1]]+[(-GW/2+.02, GZ)]
            else: poly = [(GW/2-.02, GZ)]+[(x+GW/2, z) for x, z in a[len(a)//2:-1]]+[(0, GZ)]
            prism('lf', poly, -.07, .07, W_, h, .015); I = ironm()
            for z in (GZ+.5, GZ+1.7, GZ+2.9): box('ib', (GW/2-.12,.05,.13), (-s_*GW/4,-.09,z), I, h, .01); [cyl('sp', (-s_*(.25+k*.36),-.08,z), (-s_*(.25+k*.36),-.34,z), .055, I, h, 10, 0, .006) for k in range(4)]
    if steps:
        for i in range(12): box('st', (GW+2.0+i*.16,.52+.5,.34), (0,y-2.1-i*.46,GZ-.17-i*.27), stone(False, 2.4, True, 1.9), e, .045)
        box('stf', (GW+1.6,2.6,1.0), (0,y-1.0,GZ-.5), stone(False, 2.4, True, 1.9), e, .04)
    if relief_: r = relief(e); r.location = (0,y-2.36,8.72); r.scale = (.80,)*3
    return e, d
def relief(parent=None):
    """carved panel: a tiger holding elephants in its paws and mouth, one body of stone. x along the wall, z up, faces -y; about 2.6 x 2.0 m"""
    def build():
        import bmesh as bm_; L = []
        def E(p, r, rot=(0,0,0)): V, Fc = ico(3); M = Euler(rot).to_matrix(); L.append((np.array([M@Vector(v*np.array(r)) for v in V])+np.array([p[0], 0, p[1]]), np.array(Fc)))
        def limb(ps, rs):
            for (a, b), (r0, r1) in zip(zip(ps, ps[1:]), zip(rs, rs[1:])):
                for t in np.linspace(0, 1, 9): q = np.array(a)*(1-t)+np.array(b)*t; r = r0*(1-t)+r1*t; E(q, (r, r*1.15, r))
        E((-.05,.12), (.62,.25,.30), (0,-.06,0)); E((.42,.20), (.36,.29,.36)); E((-.55,.16), (.34,.27,.33)); E((.10,.02), (.55,.22,.22))                      # body
        E((.80,.55), (.33,.33,.31)); E((1.03,.45), (.19,.30,.15)); E((1.02,.34), (.15,.24,.07)); E((.62,.86), (.09,.16,.13), (0,-.3,0)); E((.90,.88), (.09,.16,.12), (0,.3,0)); E((1.15,.50), (.05,.27,.05)); E((.93,.66), (.07,.37,.06)); E((.60,.42), (.27,.30,.36))     # head and mane
        limb([(.50,.05),(.72,-.22),(1.02,-.34)], [.19,.13,.12]); limb([(.28,.0),(.30,-.34),(.46,-.56)], [.18,.13,.12]); limb([(-.58,.05),(-.50,-.32),(-.28,-.56)], [.23,.14,.12]); limb([(-.70,.10),(-.90,-.24),(-.82,-.56)], [.21,.13,.12])
        for x, z in ((1.02,-.34),(.46,-.56),(-.28,-.56),(-.82,-.56)): [E((x+.10+.05*abs(k), z+k*.07-.02), (.07,.17,.035)) for k in (-1,0,1)]
        limb([(-.80,.28),(-1.10,.55),(-1.02,.92),(-.72,1.05),(-.56,.92)], [.09,.08,.07,.07,.09])                                                            # tail
        def eleph(x, z, s, f=1, a=0.0):
            q = lambda u, v: (x+f*s*(u*math.cos(a)-v*math.sin(a)), z+s*(u*math.sin(a)+v*math.cos(a))); E(q(0,0), (.30*s,.21,.20*s), (0,-a*f,0)); E(q(.32,.07), (.16*s,.22,.16*s)); E(q(.25,.05), (.09*s,.26,.14*s)); tr = [q(.44,.02), q(.53,-.12), q(.52,-.26), q(.60,-.32)]
            limb(tr, [.07*s,.055*s,.045*s,.035*s]); [limb([q(u,-.10), q(u,-.33)], [.085*s,.075*s]) for u in (-.18,-.06,.10,.20)]; limb([q(-.30,.04), q(-.37,-.14)], [.025*s,.02*s])
        eleph(1.12,-.62,.74); eleph(.34,-.86,.74); eleph(-.38,-.86,.74,-1); eleph(-1.05,-.80,.70,-1); eleph(1.34,.24,.50,1,-.5); eleph(-.48,1.08,.50,-1,.2)
        V, F_ = [], []; k = 0
        for v, f in L: V.append(v); F_.append(f+k); k += len(v)
        V = np.concatenate(V); F_ = np.concatenate(F_); return V.astype(np.float32), F_.astype(np.int32)
    V, F_ = cached(('relief', 7), build); e = empty('relief', (0,0,0), parent); me = D().meshes.new('tiger'); me.from_pydata(V.tolist(), [], F_.tolist()); o = link(D().objects.new('tiger', me), e); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .016; m.use_smooth_shade = True; s = o.modifiers.new('s', 'SMOOTH'); s.factor = .6; s.iterations = 3; me.materials.append(carve())
    box('pn', (3.2,.14,2.75), (.05,.06,.08), carve(), e, .03); [box('pb', (3.44,.24,.13), (.05,.02,z), carve(), e, .03) for z in (-1.33,1.49)]; [box('pb', (.13,.24,2.95), (x,.02,.08), carve(), e, .03) for x in (-1.62,1.72)]; return e
def carve():
    def f():
        n = N('carve'); c, r, h = scan(n, 'rock_wall_02', 1.9, '#f3dfc0', .9, None, .4, 2.0); a = n.add('AmbientOcclusion'); a.inputs['Distance'].default_value = .22; a.samples = 4; c = n.mix(n.ramp(a.outputs['AO'], .25, .85), srgb('#2c2016'), c); c = n.mix(n.math('MULTIPLY', n.ramp(n.noise(2.1, 6, .7), .50, .66), .45), c, srgb('#6f5a3d')); n.p(Base_Color=c, Roughness=.85); n.bump(n.math('ADD', h, n.math('MULTIPLY', n.noise(26, 5, .7), .5)), .55, .02); return n.m
    return pmat(('carve',), f)
def backdoor(parent=None):
    """small door in the sea wall at the back: s = SB. returns (empty in wall space: -y = outwards, leaf hinge)"""
    p, n = P(SB), nrm(SB); e = empty('bdoor', (p[0], p[1], 0), parent, (0,0,math.atan2(n[1], n[0])+PI/2)); a = arch(1.9, 2.9, 1.3); st = stone(False, 2.6)
    prism('bh', [(2.6,-4),(2.6,7.2),(-2.6,7.2),(-2.6,-4),(-.95,-4)]+a[::-1]+[(.95,-4)], -1.7, .2, st, e, .06); prism('bf', arch(2.7, 3.4, 1.3)+a[::-1], -1.85, -1.6, stone(False, 1.7, False, 1.6), e, .04); prism('bb', arch(1.95, 2.95, 1.3), -.45, -.2, black(), e, 0); [box('bs', (2.9+i*.2,1.0,.32), (0,-1.5-i*.48,1.14-i*.3), stone(False, 2.4, True, 1.9), e, .04) for i in range(8)]
    h = empty('hinge', (-.95,-1.15,0), e); prism('lf', [(x+.95, z) for x, z in a], -.06, .06, wood(.9), h, .012); [box('ib', (1.7,.05,.12), (.95,-.08,z), ironm(), h, .01) for z in (1.9,3.0)]; revolve('rg', [(.10,-.02),(.13,0),(.10,.02),(.07,0),(.10,-.02)], ironm(), h, 24, (1.62,-.13,2.45)); return e, h
# ------------------------------------------------------------------ inside
TK = [(-42.0,-14.0,17.0), (36.0,6.0,13.0)]; ZT = 8.6; HILL = (2.0, 34.0)
def igh(X, Y, d):
    h = 5.6+2.6*ss(d, 6, 22)+np.exp(-(((X-HILL[0])/34)**2+((Y-HILL[1])/22)**2))*11+nz(X, Y, 26, 5, 3)*1.1
    for x, y, r in TK: q = np.hypot(X-x, Y-y); k = 1-ss(q, r+2, r+14); h = h*(1-k)+ZT*k; h = np.where(q < r+.6, 2.0, h)
    return h
def interior(parent=None, veg=True, ruins=True, palms=True, seed=4):
    e = empty('int', (0,0,0), parent); X, Y = np.meshgrid(np.arange(-122, 123, 1.25), np.arange(-88, 89, 1.25)); d, = cached(('ins', 2), lambda: [inside(X, Y)]); Z = igh(X, Y, d); k = (d > 3.6); kf = k[:-1,:-1]&k[1:,:-1]&k[:-1,1:]&k[1:,1:]; gridm('gnd', X, Y, Z, groundm(), kf).parent = e
    for i, (x, y, r) in enumerate(TK):
        st = stone(True, 3.0, False); t = lathe('tk', [(r+1.3,ZT-2),(r+1.3,ZT+.75),(r+.25,ZT+.75),(r+.25,ZT-.1),(r-.9,ZT-.1),(r-.9,ZT-.75),(r-2.0,ZT-.75),(r-2.0,ZT-1.5),(r-3.0,ZT-1.5),(r-3.0,ZT-6)], st, e, seg=96); t.location = (x,y,0); lathe('tw', [(r-1.9,ZT-1.95),(.01,ZT-1.95)], freshwater(), e, seg=64).location = (x,y,0)
    if ruins:
        palace(e, HILL[0]-4, HILL[1]-3, .25, igh_at(HILL[0]-4, HILL[1]-3)-1.2); r = np.random.default_rng(seed)
        for x, y, a, wd, dp, h in ((-70,18,.5,13,8,5),(-18,-40,.1,15,8,4.6),(70,-22,-.5,13,8,5),(8,-46,-.05,12,7,4.4),(74,16,1.1,12,8,5),(-74,-20,1.3,11,7,4.6),(-28,22,.2,12,8,5.5),(18,-22,.6,10,7,4.5)): shellhouse(e, x, y, a, wd, dp, h, igh_at(x, y)-.5, r)
        for x, y, q in ((-16,-6,3.6),(58,32,3.0),(-58,38,3.2)): tomb(e, x, y, q, igh_at(x, y)-.3)
    if veg:
        r = np.random.default_rng(seed); n = 1500; x, y = r.uniform(-115, 115, n), r.uniform(-80, 80, n); q = inside(x, y); ok = q > 9.5
        for a, b, c in TK: ok &= np.hypot(x-a, y-b) > c+5.5
        for a, b, c in ((HILL[0]-4,HILL[1]-3,17),(-70,18,8),(-18,-40,9),(70,-22,8),(8,-46,7),(74,16,7),(-74,-20,7),(-28,22,7),(18,-22,6),(-16,-6,6),(58,32,5),(-58,38,5)): ok &= np.hypot(x-a, y-b) > c
        x, y, q = x[ok], y[ok], q[ok]; z = igh(x, y, q); keep = []
        for i in range(len(x)):
            if all((x[i]-x[j])**2+(y[i]-y[j])**2 > 20 for j in keep): keep.append(i)
        kp = np.array(keep); pal = r.random(len(kp)) < (.38 if palms else 0); a = kp[~pal]; b = kp[pal]
        scatter('tr', [tree_real(i, 5200, '#3d6420', '#86ad3c') for i in range(4)], np.stack([x[a], y[a], z[a]-.2], 1), r.uniform(.45, .85, len(a)), seed=3).parent = e; scatter('pl', palmset(), np.stack([x[b], y[b], z[b]-.2], 1), r.uniform(.8, 1.2, len(b)), seed=5).parent = e
        n = 2600; x, y = r.uniform(-115, 115, n), r.uniform(-80, 80, n); q = inside(x, y); ok = (q > 6)&(nz(x, y, 18, 3, 9) > -.05)
        for a, b, c in TK: ok &= np.hypot(x-a, y-b) > c+3
        x, y, q = x[ok], y[ok], q[ok]; scatter('bu', [bush(i) for i in range(3)], np.stack([x, y, igh(x, y, q)-.1], 1), r.uniform(.5, 1.3, len(x)), seed=6).parent = e
    return e
def igh_at(x, y): x, y = np.array([float(x)]), np.array([float(y)]); return float(igh(x, y, inside(x, y))[0])
def freshwater():
    def f():
        n = N('fresh'); a = n.noise(1.6, 4, .6); b = n.noise(.10, 4, .6); n.p(Base_Color=n.mix(n.ramp(b, .35, .65), srgb('#0f8f86'), srgb('#37b59a')), Roughness=.045, Specular_IOR_Level=.6); n.bump(a, .10, .05); return n.m
    return pmat(('fresh',), f)
def shellhouse(e, x, y, rot, wd, dp, h, z, r):
    """roofless stone house: four walls with window gaps and a broken top"""
    q = empty('sh', (x,y,z), e, (0,0,rot)); st = stone(False, 2.6, False)
    for L_, yy, a in ((wd, -dp/2, 0), (wd, dp/2, 0), (dp, -wd/2, PI/2), (dp, wd/2, PI/2)):
        g = empty('sw', (0,yy,0) if a == 0 else (yy,0,0), q, (0,0,a)); n = int(L_//2.6); s = L_/n
        for i in range(n):
            x0 = -L_/2+i*s; t = h*r.uniform(.72, 1.05); box('p', (s*.58,.7,t), (x0+s*.29,0,t/2), st, g, .07)
            box('b', (s*.46,.62,1.0), (x0+s*.79,0,.5), st, g, .05) if r.random() < .8 else None
            if r.random() < .75: box('l', (s*.46,.66,t-2.7), (x0+s*.79,0,2.7+(t-2.7)/2), st, g, .05)
def palace(e, x, y, rot, z):
    """tall ruin on the hill: three storeys with arched openings"""
    q = empty('pa', (x,y,z), e, (0,0,rot)); st = stone(False, 2.8, False, 2.1, '#f7dfba'); r = np.random.default_rng(8)
    for L_, off, a in ((22, -6.5, 0), (22, 6.5, 0), (13, -11, PI/2), (13, 11, PI/2)):
        g = empty('pw', (0,off,0) if a == 0 else (off,0,0), q, (0,0,a)); n = int(L_//3.6); s = L_/n
        for i in range(n):
            x0 = -L_/2+i*s; k = 3 if 0 < i < n-1 or r.random() < .5 else 2
            for j in range(k): z0 = j*4.4; aa = arch(s*.46, 2.9, z0+.7, 6); prism('pw', [(s/2,z0),(s/2,z0+4.4+(r.uniform(-1.2,.4) if j == k-1 else 0)),(-s/2,z0+4.4+(r.uniform(-1.2,.4) if j == k-1 else 0)),(-s/2,z0),(-s*.23,z0)]+aa[::-1]+[(s*.23,z0)], -.45, .45, st, g, .05, (x0+s/2,0,0)); box('ps', (s*.5,.8,.7), (x0+s/2,0,z0+.35), st, g, .04)
            if i < n-1: box('pc', (s*1.0,1.1,.35), (x0+s,0,4.4), st, g, .05); box('pc', (s*1.0,1.1,.35), (x0+s,0,8.8), st, g, .05)
def tomb(e, x, y, r, z):
    w_ = pbrm('coral_fort_wall_01', 4, '#fff4dd', 1, .4, .04, .35, 1.9); q = empty('tm', (x,y,z), e, (0,0,.3)); box('b', (r*2,r*2,r*1.3), (0,0,r*.65), w_, q, .1); box('c', (r*2.25,r*2.25,.3), (0,0,r*1.35), w_, q, .08); revolve('d', [(r*.92,r*1.4),(r*.95,r*1.75),(r*.80,r*2.15),(r*.48,r*2.45),(r*.12,r*2.62),(.05,r*2.95),(.001,r*3.0)], w_, q, 40, axis='Z'); [prism('a', arch(r*.9, r*1.0, 0), -.03, .03, black(), q, 0, (0,s*r*1.005,0) if k == 0 else (s*r*1.005,0,0), (0,0,k*PI/2)) for s in (-1,1) for k in (0,1)]
def palmset(n=4):
    O = []
    for k in range(n):
        r = np.random.default_rng(60+k); H = 9.5+k*1.1; lean = r.uniform(.6, 1.9); az = r.uniform(0, 6.28); V, F_, M_ = [], [], []; m = 9
        def c(t): return np.array([math.cos(az)*lean*t*t, math.sin(az)*lean*t*t, H*t])
        for i in range(m+1):
            t = i/m; rr = .22*(1-t)+.13*t+(.14 if i == 0 else 0)
            for j in range(7): V.append(c(t)+np.array([rr*math.cos(j*PI*2/7), rr*math.sin(j*PI*2/7), 0]))
        for i in range(m):
            for j in range(7): F_.append((i*7+j, i*7+(j+1) % 7, (i+1)*7+(j+1) % 7, (i+1)*7+j)); M_.append(1)
        top = c(1.0)
        for q in range(19):
            a = q*2.399+r.uniform(-.2, .2); el = r.uniform(-.25, 1.15); L_ = r.uniform(3.4, 4.4); d = np.array([math.cos(a), math.sin(a), 0]); sd = np.array([-math.sin(a), math.cos(a), 0]); pt = []
            for i in range(9): u = i/8; an = el-u*u*(1.3+.5*(el > .3)); pt.append((pt[-1] if pt else top)+(d*math.cos(an)+np.array([0,0,math.sin(an)]))*L_/8)
            for i in range(1, 9):
                for h_ in range(3):
                    p = pt[i-1]+(pt[i]-pt[i-1])*h_/3; u = (i+h_/3)/9; wl = 1.0*math.sin(PI*min(1, u*.86+.12))**.7
                    for s_ in (-1, 1): b = len(V); tp = p+(sd*s_*.80+d*.42)*wl-np.array([0,0,.38*wl]); V += [p-d*.07, p+d*.07, tp]; F_.append((b, b+1, b+2)); M_.append(0)
        for q in range(6):                                                                         # nuts
            vv, ff = ico(1); b = len(V); a = q*1.05; V += [top+np.array([math.cos(a)*.3, math.sin(a)*.3, -.28])+v*.17 for v in vv]; F_ += [tuple(int(x_)+b for x_ in f) for f in ff]; M_ += [2]*len(ff)
        me = D().meshes.new('palm%d' % k); me.from_pydata([tuple(map(float, v)) for v in V], [], F_); me.materials.append(leafmat('#4c7a1f', '#9cbf3e', 5)); me.materials.append(simple('#8a7a62', .95, name='ptrunk', bump=.4)); me.materials.append(simple('#8a9a34', .6, name='nut')); me.polygons.foreach_set('material_index', np.array(M_, np.int32)); me.update(); O.append(D().objects.new('palm%d' % k, me))
    return O
def bush(k): o = tree_proto(200+k, 2.4, 700, .16, False, leafmat('#3f6d20', '#8db53f', 6)); return o
def fort(parts=('ring','bast','gate','back','int'), parent=None, **kw):
    e = empty('fort', (0,0,0), parent); o = dict(root=e)
    if 'ring' in parts: o['ring'] = ring(e, 'bast' in parts)
    if 'bast' in parts: o['bast'] = [bastion(i, e) for i in range(NB)]
    if 'gate' in parts: o['gate'], o['door'] = gate(e, kw.get('relief', True))
    if 'back' in parts: o['back'], o['hinge'] = backdoor(e)
    if 'int' in parts: o['int'] = interior(e, kw.get('veg', True), kw.get('ruins', True))
    return o
# ------------------------------------------------------------------ bare rock
def rock_h(X, Y):
    a = np.arctan2(Y/62, X/92); d = np.hypot(X/92, Y/62)*(1+.13*np.sin(3*a+.7)+.08*np.sin(5*a+2)+.05*np.sin(9*a)); q = np.abs(nz(X, Y, 34, 6, 4)); h = 11.5*np.clip(1-d, -1, 1)+6.0*(1-q*2.4)*np.clip(1.15-d, 0, 1)+nz(X, Y, 9, 5, 5)*1.5+nz(X, Y, 3, 4, 6)*.4; s = 1.6; return np.where(h > 0, (np.floor(h/s)+ss(h/s-np.floor(h/s), .35, .9))*s*.55+h*.45, h)
def rock(boul=True, parent=None):
    X, Y = np.meshgrid(np.arange(-112, 113, .8), np.arange(-80, 81, .8)); Z, = cached(('rock', 4), lambda: [rock_h(X, Y)-1.0]); k = Z > -3.5; o = gridm('rock', X, Y, Z, rockmat(), k[:-1,:-1]|k[1:,1:]); o.parent = parent
    if boul:
        r = np.random.default_rng(3); n = 420; a = r.uniform(0, 6.28, n); q = r.uniform(.75, 1.08, n); x, y = 92*q*np.cos(a), 62*q*np.sin(a); z = rock_h(x, y)-1.0; k = (z > -1.2)&(z < 3.5); S = [scanmesh(m, 9000) for m in ('namaqualand_boulder_02', 'namaqualand_boulder_05')]; scatter('bo', S, np.stack([x, y, z-.3], 1)[k], r.uniform(.8, 2.6, k.sum()), seed=2).parent = parent
    return o
def scanmesh(k, faces=None):
    """one decimated scanned object"""
    bpy.ops.import_scene.gltf(filepath=f'{PH}{k}/{k}.gltf'); L = [o for o in C.selected_objects]; M_ = [o for o in L if o.type == 'MESH']; o = M_[0]; C.view_layer.update()
    if faces: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, faces/len(o.data.polygons))
    dg = C.evaluated_depsgraph_get(); me = D().meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); [D().objects.remove(q, do_unlink=True) for q in L]; return D().objects.new('sc_'+k, me)
# ------------------------------------------------------------------ sea
EX, EY = 300.0, 260.0
def distmap(kind):
    """metres to the nearest stone at the water line, as a picture over +-EX, +-EY"""
    p = f'{real.CACHE}/dist_{kind}_6.exr'
    if not os.path.exists(p):
        import cv2, OpenImageIO as oiio; W_, H_ = 1200, 1040; im = np.full((H_, W_), 255, np.uint8); px = lambda q: np.stack([(q[:, 0]/EX+1)/2*W_, (q[:, 1]/EY+1)/2*H_], 1)
        if kind in ('full', 'ring'):
            s = np.linspace(0, LEN, 900); q = [(px(P(s)+nrm(s)*.9)*16).astype(np.int32)]
            if kind == 'full': cv2.fillPoly(im, q, 0, shift=4)
            else: cv2.polylines(im, q, True, 0, 6, shift=4)
            if kind == 'full': [cv2.circle(im, tuple(int(v*16) for v in px(bcen(i)[None])[0]), int((BS[i][1]+.95)*2*16), 0, -1, shift=4) for i in range(NB)]
        if kind in ('rock', 'ring'): Y, X = np.mgrid[0:H_, 0:W_]; im[rock_h((X+.5)/W_*2*EX-EX, (Y+.5)/H_*2*EY-EY)-1.0 > 0] = 0
        d = np.full((H_, W_), 400, np.float32) if kind == 'none' else cv2.distanceTransform(im, cv2.DIST_L2, 5)/2; d = np.minimum(cv2.GaussianBlur(d, (0, 0), 1.0), 60)/60; t = f'{p}.{os.getpid()}.exr'; o = oiio.ImageOutput.create(t); o.open(t, oiio.ImageSpec(W_, H_, 3, oiio.HALF)); o.write_image(np.repeat(d[::-1, :, None], 3, 2).copy()); o.close(); os.replace(t, p)
    return p
from importlib import util as _u
def wave_png(seed=1, k0=9.0, wind=.5, N_=1024):
    """tileable height field of wind waves (same as atal-setu/blender/sea.py)"""
    p = f'{real.CACHE}/wave_{seed}_{k0}_{wind}.exr'
    if not os.path.exists(p):
        import OpenImageIO as oiio
        q = np.random.default_rng(seed); f = np.fft.fftfreq(N_, 1/N_); kx, ky = np.meshgrid(f, f); k = np.hypot(kx, ky)+1e-6; c = (kx*math.cos(wind)+ky*math.sin(wind))/k
        Q = np.exp(-(k0/k)**2)/k**3.3*(.12+.88*np.abs(c)**2.5)*np.exp(-(k/(N_*.33))**2); Q[0, 0] = 0; h = np.fft.ifft2(np.sqrt(Q)*(q.normal(size=(N_, N_))+1j*q.normal(size=(N_, N_)))).real; h = h/h.std(); h = h+.16*(h**2-1); h = np.clip(.5+h*.13, 0, 1).astype(np.float32); t = f'{p}.{os.getpid()}.exr'; o = oiio.ImageOutput.create(t); o.open(t, oiio.ImageSpec(N_, N_, 3, oiio.HALF)); o.write_image(np.repeat(h[..., None], 3, 2)); o.close(); os.replace(t, p)
    return p
def lin(t_):
    for fc in fcurves(t_):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
DEEP, MID, NEAR = '#075c86', '#0f8fb0', '#4cc9bd'
def seam(t, kind='full', chop=1.0, geo=False, foam=1.0, cols=(DEEP, MID, NEAR)):
    n = N('sea'); o = n.add('TexCoord').outputs['Object']
    def mov(scale, v, rot=0.0):
        m = n.add('Mapping'); n.l.new(o, m.inputs[0]); m.inputs['Scale'].default_value = (scale,)*3; m.inputs['Rotation'].default_value = (0,0,rot)
        for tt in (t[0]-8, t[1]+1): m.inputs['Location'].default_value = (v[0]*(tt-t[0])*scale+.13*rot, v[1]*(tt-t[0])*scale, 0); m.inputs['Location'].keyframe_insert('default_value', frame=F(tt))
        return m.outputs[0]
    lay = lambda png, tile, v, rot: n.tex(png, mov(1/tile, v, rot), False).outputs[0]
    a = lay(wave_png(1, 9), 110, (3.0,1.0), .2); b = lay(wave_png(2, 14), 43, (-1.5,1.9), 1.1); d = lay(wave_png(3, 7), 13, (1.1,.6), 2.3); cd = n.add('CameraData').outputs['View Distance']; near = lambda L: n.math('EXPONENT', n.math('DIVIDE', cd, -L))
    h = n.math('ADD', n.math('MULTIPLY', a, 1.7 if not geo else .3), n.math('ADD', n.math('MULTIPLY', b, .85 if not geo else .3), n.math('MULTIPLY', n.math('MULTIPLY', d, .15), near(300)))); h = n.math('MULTIPLY', h, chop)
    mp = n.add('Mapping'); n.l.new(o, mp.inputs[0]); mp.inputs['Scale'].default_value = (.5/EX,.5/EY,0); mp.inputs['Location'].default_value = (.5,.5,0); dt = n.tex(distmap(kind), mp.outputs[0], False); dt.extension = 'EXTEND'; ds = n.math('MULTIPLY', dt.outputs[0], 60.0)
    gust = n.noise(.006, 5, .6, n.coord('Object', (1,1.9,1), (0,0,.4))); wob = n.noise(.035, 5, .6, o); dd = n.math('ADD', ds, n.math('MULTIPLY', n.math('SUBTRACT', wob, .5), 34.0))
    col = n.mix(n.ramp(n.math('DIVIDE', dd, 60.0), .30, .95), n.mix(n.ramp(n.math('DIVIDE', dd, 60.0), .0, .42), srgb(cols[2]), srgb(cols[1])), n.mix(n.ramp(gust, .32, .68), srgb(cols[0]), srgb(cols[1]))); col = n.mix(n.math('MULTIPLY', n.ramp(a, .40, .70), .35), col, srgb(cols[2] if geo else cols[1]))
    # foam: a lacy band that breathes along the stone, and a few whitecaps
    f1 = n.noise(.55, 7, .72, mov(1.0, (.35,.2))); f2 = n.noise(.16, 4, .6, mov(1.0, (-.5,.4))); br = n.add('Value'); v = br.outputs[0]
    for i, tt in enumerate(np.arange(t[0]-.5, t[1]+.8, .25)): v.default_value = .5+.5*math.sin(2*PI*(tt*.38)); v.keyframe_insert('default_value', frame=F(tt))
    e = n.math('SUBTRACT', n.math('ADD', 1.15, n.math('MULTIPLY', v, .25)), n.math('DIVIDE', ds, n.math('ADD', 2.0, n.math('MULTIPLY', f2, 9.0)))); band = n.ramp(n.math('ADD', n.math('SUBTRACT', f1, .5), n.math('MULTIPLY', e, .36)), .19, .46); streak = n.math('MULTIPLY', n.math('SUBTRACT', 1.0, n.ramp(n.math('ABSOLUTE', n.math('SUBTRACT', f1, .5)), .0, .04)), n.math('SUBTRACT', 1.0, n.ramp(n.math('DIVIDE', ds, 60.0), .04, .38))); band = n.math('MAXIMUM', band, n.math('MULTIPLY', streak, .75))
    cap = n.math('MULTIPLY', n.math('GREATER_THAN', n.math('ADD', n.math('MULTIPLY', a, .5), n.math('MULTIPLY', b, .5)), .765), n.math('GREATER_THAN', d, .50)); cap = n.math('MULTIPLY', cap, .8*min(1, chop)); fo = n.math('MULTIPLY', n.math('MAXIMUM', band, cap), foam, True)
    n.p(Base_Color=n.mix(fo, col, srgb('#f4f8f6')), Roughness=n.math('ADD', n.math('ADD', .09, n.math('MULTIPLY', n.math('SUBTRACT', 1.0, near(900)), .16)), n.math('MULTIPLY', fo, .6)), Specular_IOR_Level=.5, Emission_Color=n.mix(fo, col, (0,0,0,1)), Emission_Strength=.05); lin(n.t)
    bp = n.add('Bump'); bp.inputs['Distance'].default_value = 1.0; n.set(bp.inputs['Height'], n.math('ADD', h, n.math('MULTIPLY', fo, .10))); n.set(bp.inputs['Strength'], n.math('ADD', .30, n.math('MULTIPLY', near(1200), .32))); n.set(n.b.inputs['Normal'], bp.outputs[0]); m = quiet(n.m); return m
def sea(t, kind='full', chop=1.0, waves=None, foam=1.0, **kw):
    """waves = (x, y, size, height): a patch of real moving waves for cameras close to the water"""
    z = -.45*waves[3] if waves else 0.0; R_ = 9000; m = seam(t, kind, chop, False, foam, **kw); o = mesh('sea', [(-R_,-R_,z),(R_,-R_,z),(R_,R_,z),(-R_,R_,z)], [(0,1,2,3)], m, None, False)
    if waves:
        x, y, L, hh = waves; me = D().meshes.new('oc'); me.from_pydata([(0,0,0),(1,0,0),(1,1,0),(0,1,0)], [], [(0,1,2,3)]); q = link(D().objects.new('oc', me)); md = q.modifiers.new('o', 'OCEAN'); md.geometry_mode = 'GENERATE'; rep = max(1, int(round(L/60))); md.repeat_x = md.repeat_y = rep; md.spatial_size = 60; md.size = 1.0; md.resolution = md.viewport_resolution = 15; md.wave_scale = hh; md.choppiness = 1.25; md.wind_velocity = 9; md.wave_alignment = .25; md.wave_direction = 1.2; md.wave_scale_min = .05; md.random_seed = 4; q.location = (x-60*(rep-1)/2, y-60*(rep-1)/2, 0)
        for tt in (t[0], t[1]+.2): md.time = 3+(tt-t[0])*1.15; md.keyframe_insert('time', frame=F(tt))
        lin(q); m2 = seam(t, kind, chop, True, foam, **kw); q.data.materials.append(m2)
        # the patch has its own origin: shift the shader back to world space
        for nd in list(m2.node_tree.nodes):
            if nd.type == 'TEX_COORD':
                g = m2.node_tree.nodes.new('ShaderNodeNewGeometry')
                for l in list(nd.outputs['Object'].links): m2.node_tree.links.new(g.outputs['Position'], l.to_socket)
    return o
def coast(y0=1500, side=1, H_=230, col='#9cc05a'):
    """green Konkan hills with a pale beach behind the fort"""
    a, b = np.arange(0, 2600, 26.0), np.arange(-3800, 3801, 40.0); A, B = np.meshgrid(a, b); Z = np.interp(A, [0, 40, 260, 1500, 2600], [-4, 2, 9, 70, 130])+np.clip((A-240)/900, 0, 1)*(np.maximum(0, nz(A, B, 1150, 5, 5)+.28)*H_*1.3+nz(A, B, 240, 5, 6)*26)
    def f():
        n = N('cst'); c, _, _ = scan(n, 'forrest_ground_01', 90, col, .9, None, 1.0, 1.35); c2 = n.mix(n.ramp(n.noise(.012, 6, .7, n.coord('Object')), .40, .62), srgb('#2f5c1f'), srgb('#5f8c34')); c = n.mix(.6, c, c2); s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); c = n.mix(n.ramp(n.math('DIVIDE', s.outputs[2], 10.0), .25, .55), srgb('#e6cf9c'), c); n.p(Base_Color=c, Roughness=.95); n.bump(n.noise(.05, 6, .7, n.coord('Object')), 1.0, 9.0); return n.m
    return gridm('cst', B, A*side+y0*side, Z, pmat(('cst', col), f))
# ------------------------------------------------------------------ light
def day(sun=(46,214), k=1.05, e=5.6, rot=150, kind='day', col='#fff0d8'): return hdri(kind, rot, k, sun, e, col, .55)
def air(L=5200, col='#a9cbe6', s=1.0, mx=.85): fog(L, col, s, 60, mx)
# ------------------------------------------------------------------ ships and boats, bow +x
_SH = {}
def ship(kind, loc, yaw, a=None, b=None, v=0.0, s=1.0, seed=0, bob_=1.0, path=None):
    k = dict(big='ship_pinnace', large='dutch_ship_large_01', mid='dutch_ship_medium')[kind]
    if k not in _SH or not _SH[k]:
        bpy.ops.import_scene.gltf(filepath=f'{PH}{k}/{k}.gltf'); L = list(C.selected_objects); C.view_layer.update(); R_ = Matrix.Rotation(PI/2, 4, 'Z') if kind == 'big' else Matrix.Identity(4); _SH[k] = []
        for o in L:
            if o.type == 'MESH' and 'interior' not in o.name: me = o.data.copy(); me.transform(R_@o.matrix_world); _SH[k].append(me)
        [D().objects.remove(o, do_unlink=True) for o in L]
        for m in D().materials:
            if m.use_nodes and any(x in m.name for x in ('sail', 'ship')):
                for nd in m.node_tree.nodes:
                    if nd.type == 'TEX_IMAGE' and nd.image and 'diff' in nd.image.name:
                        for l in list(nd.outputs[0].links): h = m.node_tree.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value = 1.75 if 'sail' in m.name else 1.5; h.inputs['Saturation'].default_value = 1.1; m.node_tree.links.new(nd.outputs[0], h.inputs['Color']); m.node_tree.links.new(h.outputs[0], l.to_socket)
    e = empty('ship', loc, None, (0,0,yaw)); e.scale = (s,)*3; q = empty('shb', (0,0,0), e)
    for me in _SH[k]: o = D().objects.new('sh', me); link(o, q)
    if a is not None:
        d = Vector((math.cos(yaw), math.sin(yaw), 0)); p = Vector(loc)
        if path: keys(e, 'location', [(t_, path(t_)[0]) for t_ in np.arange(a-.25, b+.5, .25)], True); [keys(e, 'rotation_euler', [(t_, (0,0,path(t_)[1]))]) for t_ in np.arange(a-.25, b+.5, .25)]
        else: keys(e, 'location', [(a-.2, tuple(p-d*v*.2)), (b+.2, tuple(p+d*v*(b-a+.2)))], True)
        for t in np.arange(a-.25, b+.5, .25): q.rotation_euler = (bob_*.035*math.sin(t*1.5+seed), bob_*.018*math.sin(t*1.9+seed*2), 0); q.location = (0,0,bob_*.22*math.sin(t*1.7+seed)); q.keyframe_insert('rotation_euler', frame=F(t)); q.keyframe_insert('location', frame=F(t))
    if v: wake(40*s if kind == 'big' else 30*s, 3.2*s, 9*s, e, .8).location = (8,0,0)
    return e
def foam_mat(k=1.0):
    def f(): n = N('foam'); s = n.add('SeparateXYZ'); n.l.new(n.coord('UV'), s.inputs[0]); q = n.noise(.55, 6, .72, n.coord('Object')); e = n.math('MULTIPLY', n.math('SUBTRACT', 1.0, s.outputs[1]), k); a = n.ramp(n.math('ADD', q, n.math('SUBTRACT', n.math('MULTIPLY', e, .55), .55)), .30, .52); n.p(Base_Color=srgb('#f2f6f5'), Roughness=.85, Alpha=n.math('MULTIPLY', a, .9)); return n.m
    return pmat(('foam', k), f)
def wake(L, w0, w1, parent, k=1.0):
    n = 24; V, Fc, U = [], [], []
    for s in (-1, 1):
        b = len(V)
        for i in range(n+1): u = i/n; y = s*(w0+(w1-w0)*u); V += [(-L*u, y-s*(.5+1.5*u)*w0*.35, .10), (-L*u, y+s*(.5+2*u)*w0*.35, .10)]
        for i in range(n): q = [b+2*i,b+2*i+2,b+2*i+3,b+2*i+1]; w_ = [(0,.15+.8*i/n),(0,.15+.8*(i+1)/n),(0,.35+.65*(i+1)/n),(0,.35+.65*i/n)]; Fc.append(tuple(q if s < 0 else q[::-1])); U += w_ if s < 0 else w_[::-1]
    o = mesh('wk', V, Fc, foam_mat(k), parent, False, uv=U); o['uvok'] = 1; o.visible_shadow = False; return o
def boat_build(sail=True, c='#a5623a', sc_='#f3e6ca', lamp=False):
    def f():
        e = empty('bt', (0,0,0)); V, Fc = [], []; S = [(-5.2,.5,1.9,.5),(-4.4,1.05,1.55,-.25),(-2.2,1.45,1.25,-.6),(.5,1.5,1.2,-.65),(3.0,1.15,1.4,-.5),(4.9,.5,1.9,.0),(6.1,.05,2.6,.9)]; n = 11
        for x, w_, zt, zb in S: V += [(x,-w_,zt),(x,-w_*.93,zt*.55+zb*.2),(x,-w_*.6,zb*.75),(x,0,zb),(x,w_*.6,zb*.75),(x,w_*.93,zt*.55+zb*.2),(x,w_,zt),(x,w_*.88,zt),(x,w_*.55,zb*.5+.12),(x,-w_*.55,zb*.5+.12),(x,-w_*.88,zt)]
        for i in range(len(S)-1): Fc += [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for j in range(n)]
        o = mesh('h', V, Fc+[tuple(range(n)), tuple(range((len(S)-1)*n, len(S)*n))], pbrm('wood_table_worn', 2.2, c, .8, .5, .03, 1.1, 1.3), e, True, angle=50); m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 1
        wd = pbrm('wood_table_worn', 1.2, '#c9955f', .8, .5, .02, 1.0, 1.4); [box('th', (.32,2.3,.07), (x,0,.85), wd, e, .01) for x in (-2.8,-.9,2.2)]; [tube('gu', [(x_, s_*(w_+.03), z_-.02) for x_, w_, z_, _ in S], .06, wd, e, 1) for s_ in (-1,1)]
        for s_ in (-1, 1): cyl('oar', (-1.4,s_*.9,1.45), (-2.4,s_*4.1,-.15), .045, wd, e, 8, 0); box('bl', (.24,.95,.05), (-2.52,s_*4.35,-.25), wd, e, .01, rot=(s_*-.45,0,.3*s_))
        if sail:
            cyl('ms', (.9,0,-.2), (1.3,0,6.6), .09, wd, e, 10, 0, .06); y0, y1 = np.array([4.9,0,1.9]), np.array([-2.9,0,9.6]); cyl('yd', tuple(y0), tuple(y1), .07, wd, e, 8, 0, .045); cl = np.array([-4.0,.6,1.9]); W_, F_, U = [], [], []; m_ = 14
            for i in range(m_+1):
                for j in range(m_+1): u, v = i/m_, j/m_; p = (y0*(1-u)+y1*u)*(1-v)+(cl*.999+(y0-cl)*(1-u)*(1-1))*v if False else (y0*(1-u)+y1*u)*(1-v)+cl*v; W_.append(p+np.array([0,1.25*math.sin(PI*u)**.8*math.sin(PI*min(1, v*1.02))**.8*(1-v*.25),0]))
            for i in range(m_):
                for j in range(m_): F_.append((i*(m_+1)+j,(i+1)*(m_+1)+j,(i+1)*(m_+1)+j+1,i*(m_+1)+j+1)); U += [(i/m_,j/m_),((i+1)/m_,j/m_),((i+1)/m_,(j+1)/m_),(i/m_,(j+1)/m_)]
            q = mesh('sl', W_, F_, clothm(sc_), e, True, angle=80, uv=U); q['uvok'] = 1; tube('sh', [tuple(cl),(-4.6,.3,1.7)], .02, wd, e, 1)
        if lamp: box('lm', (.16,.16,.26), (-4.3,0,2.3), glow('#ffb04a', 30), e, .02)
        return e
    return f
def boat(loc, yaw, a, b, v=3.0, sail=True, c='#a5623a', sc_='#f3e6ca', seed=0, s=1.0, lamp=False, wk=True, path=None):
    e = clone(('boat', sail, c, sc_, lamp), boat_build(sail, c, sc_, lamp), loc, yaw, None, s); q = empty('bb', (0,0,0), e)
    for o in list(e.children):
        if o is not q: o.parent = q; o.matrix_parent_inverse.identity()
    if path: keys(e, 'location', [(t, p) for t, p, *_ in path]); [keys(e, 'rotation_euler', [(x[0], (0,0,x[2])) for x in path])]
    else: d = Vector((math.cos(yaw), math.sin(yaw), 0)); p = Vector(loc); keys(e, 'location', [(a-.2, tuple(p-d*v*.2)), (b+.2, tuple(p+d*v*(b-a+.2)))], True)
    for t in np.arange(a-.25, b+.5, .2): q.rotation_euler = (.07*math.sin(t*2.3+seed), .05*math.sin(t*2.9+seed*2), 0); q.location = (0,0,.12*math.sin(t*2.6+seed)); q.keyframe_insert('rotation_euler', frame=F(t)); q.keyframe_insert('location', frame=F(t))
    if wk and v: wake(13*s, 1.4*s, 3.6*s, e, .75).location = (2,0,0)
    return e
# ------------------------------------------------------------------ cannon, fire, spray
def bigcannon(loc=(0,0,0), rot=0.0, L=5.8, parent=None):
    """long forged gun on two stone blocks, muzzle +x"""
    e = empty('kb', loc, parent, (0,0,rot)); g = empty('kg', (0,0,1.12), e, (0,-.05,0)); k = L/5.8; P_ = [(.001,-.62),(.12,-.60),(.17,-.50),(.12,-.40),(.10,-.34),(.30,-.28),(.47,-.16),(.50,0),(.50,.16),(.46,.22),(.455,1.1),(.50,1.14),(.50,1.30),(.445,1.36),(.42,2.3),(.47,2.34),(.47,2.48),(.41,2.54),(.375,3.7),(.42,3.74),(.42,3.86),(.36,3.92),(.325,4.9),(.37,4.94),(.44,5.10),(.47,5.22),(.42,5.30),(.24,5.30),(.19,5.24),(.18,4.0),(.001,4.0)]
    revolve('br', [(r*k, x*k) for r, x in P_], ironm(), g, 72, rot=(0,0,-PI/2), angle=30); [cyl('tr', (2.0*k,s_*.35*k,-.05), (2.0*k,s_*.78*k,-.05), .15*k, ironm(), g, 24, .02) for s_ in (-1,1)]; [tube('rg', [(x+.16*math.cos(t)*k, 0, (.50+.14*math.sin(t))*k) for t in np.linspace(-.3, PI+.3, 12)], .035*k, ironm(), g, 3) for x in (1.22*k,2.42*k)]
    st = stone(False, 1.5, False, 1.8); box('s1', (.9,1.7,.72), (.5*k,0,.36), st, e, .05); box('s2', (.9,1.5,.78), (3.1*k,0,.39), st, e, .05); return e
def gun(loc, rot, parent=None, s=1.0):
    """scanned cannon on its wooden carriage, muzzle +x"""
    def f():
        bpy.ops.import_scene.gltf(filepath=f'{PH}cannon_01/cannon_01.gltf'); L = list(C.selected_objects); C.view_layer.update(); e = empty('gn', (0,0,0)); R_ = Matrix.Rotation(-PI/2, 4, 'Z')
        for o in L:
            if o.type == 'MESH' and 'cosphere' not in o.name: me = o.data.copy(); me.transform(Matrix.Translation((0,0,0))@R_@o.matrix_world); link(D().objects.new('gnm', me), e)
        [D().objects.remove(o, do_unlink=True) for o in L]; lo = min(v.co.z for o in e.children for v in o.data.vertices); [o.data.transform(Matrix.Translation((0,0,-lo))) for o in e.children]; return e
    return clone(('gun',), f, loc, rot, parent, s)
def muzzle(p, d, t, s=1.0, n=10):
    """flash and smoke at p, direction d"""
    d = Vector(d).normalized(); V, Fc = ico(2, .25, 3); o = mesh('fl', V*np.array([1.9,.8,.8]), Fc, glow('#ffb347', 26), None, True); o.rotation_euler = d.to_track_quat('X', 'Z').to_euler(); o.location = Vector(p)+d*1.2*s; o.visible_shadow = False
    for tt, v in ((t-.04, 0), (t, 1.0), (t+.07, .8), (t+.14, 0)): o.scale = (v*s+1e-4,)*3; o.keyframe_insert('scale', frame=F(tt))
    puffs(Vector(p)+d*1.5*s, t, 1.5*s, n, '#f1efe8', 2.6, seed=int(abs(p[0])*7) % 50, d=d*5.5*s); POPS.append(t)
def puffs(p, t, r=1.0, n=7, col='#efece4', life=2.0, seed=2, op=.75, d=(0,0,0), rise=.7, grav=0.0):
    """soft smoke: cards that always look at the camera"""
    q = np.random.default_rng(seed); png = os.path.join(TEX, 'puff.png')
    for i in range(n):
        N_ = N('puff'); T = N_.tex(png, N_.coord('UV')); v = N_.add('Value'); N_.p(Base_Color=srgb(col), Roughness=1, Specular_IOR_Level=0, Emission_Color=srgb(col), Emission_Strength=.22, Alpha=N_.math('MULTIPLY', T.outputs[1], N_.math('MULTIPLY', v.outputs[0], op))); quiet(N_.m); a = q.uniform(0, 6.28); e1 = q.uniform(.1, 1.0); sz = r*q.uniform(1.0, 1.9); u3 = q.normal(0, .5, 3)*r
        me = D().meshes.new('pf'); me.from_pydata([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)], [], [(0,1,2,3)]); me.uv_layers.new().data.foreach_set('uv', [0,0,1,0,1,1,0,1]); me.materials.append(N_.m); o = link(D().objects.new('pf', me)); o['uvok'] = 1; o['face'] = 1; o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; t_ = t+q.uniform(0, .10)
        for u in (0, .08, .22, .45, .7, 1.0): e = 1-(1-u)**2.6; L_ = Vector(p)+Vector(d)*e*e1+Vector(u3)*(.4+1.6*e)+Vector((0,0,rise*r*e-grav*u*u)); o.location = L_; o.scale = (sz*(.35+1.9*e),)*3; [o.keyframe_insert(x, frame=F(t_+u*life)) for x in ('location', 'scale')]; v.outputs[0].default_value = {0: 0, .08: 1, .22: .95, .45: .6, .7: .3, 1.0: 0}[u]; v.outputs[0].keyframe_insert('default_value', frame=F(t_+u*life))
        vis(o, [(t-20, False), (t_, True), (t_+life, False)])
    C.scene['fc'] = 1
def splash(c, t, r=3.0, h=5.0, n=1600, seed=1, ax=(1,0), lean=(0,0), size=.03, life=1.5):
    """sheet of drops thrown up by a wave: one mesh per shot, moved every frame by a handler"""
    q = np.random.default_rng(seed); u = q.uniform(-1, 1, n); p0 = np.array(c)+np.stack([u*r*ax[0], u*r*ax[1], np.zeros(n)], 1)+q.normal(0, .25, (n, 3)); vz = np.sqrt(2*9.8*h*np.clip(q.beta(1.6, 2.2, n)*(1-.55*u*u), .02, 1)); v0 = np.stack([q.normal(lean[0], .9, n), q.normal(lean[1], .9, n), vz], 1); t0 = t+q.uniform(0, .28, n)+np.abs(u)*.12; SPL.append((p0, v0, t0, size*q.uniform(.5, 1.7, n), life)); puffs((c[0]+lean[0]*.3, c[1]+lean[1]*.3, c[2]+h*.25), t+.04, r*.55, 7, '#f6fafa', 1.25, seed, .62, (lean[0]*.8, lean[1]*.8, h*.42), .2, h*.75)
SPL = []
def splash_go(t1):
    """build the instanced drops for every splash() of this shot and animate them"""
    if not SPL: return
    S = list(SPL); SPL.clear(); n = sum(len(s[0]) for s in S); V, Fc = ico(1); k = len(V); m = pmat(('spd',), lambda: (lambda n_: (n_.p(Base_Color=srgb('#f3fafb'), Roughness=.25, Specular_IOR_Level=.6, Emission_Color=srgb('#dff2f6'), Emission_Strength=.25), quiet(n_.m))[1])(N('spd'))); me = D().meshes.new('spl'); VV = np.tile(np.asarray(V, np.float32), (n, 1)); FF = (np.asarray(Fc)[None]+np.arange(n)[:, None, None]*k).reshape(-1, 3); me.from_pydata(VV.tolist(), [], FF.tolist()); me.materials.append(m); me.polygons.foreach_set('use_smooth', np.ones(len(FF), bool)); o = link(D().objects.new('spl', me)); o.visible_shadow = False; base = np.asarray(V, np.float32)
    def upd(sc, *_):
        t = pe.T0[0]+(sc.frame_current-1)/30; O = []
        for p0, v0, t0, sz, life in S: u = np.clip(t-t0, 0, None); p = p0+v0*u[:, None]*np.array([1,1,1.0])+np.array([0,0,-4.9])*(u*u)[:, None]; on = (t > t0)&(u < life)&(p[:, 2] > -.6); s_ = np.where(on, sz, 0); st = np.stack([np.ones_like(s_), np.ones_like(s_), 1+np.abs(v0[:, 2]-9.8*u)*.10], 1); O.append((base[None]*(s_[:, None]*st)[:, None]+p[:, None]).reshape(-1, 3))
        me.vertices.foreach_set('co', np.concatenate(O).astype(np.float32).ravel()); me.update()
    bpy.app.handlers.frame_change_pre.append(upd); upd(C.scene)

def circle(R1, R2, ph, v, a, sgn=1):
    """path for ships that go round the fort"""
    def f(t): q = ph+sgn*v*(t-a); x, y = R1*math.cos(q), R2*math.sin(q); return (x, y, 0), math.atan2(sgn*R2*math.cos(q), -sgn*R1*math.sin(q))
    return f
def flag(loc, H=8.0, parent=None, c='#ffb21a', L=4.2):
    e = empty('flag', loc, parent); cyl('fp', (0,0,-1), (0,0,H), .09, simple('#d9d2c2', .5, name='fpole'), e, 12, 0, .06); V, Fc, U = [], [], []; n, m = 24, 8
    for i in range(n+1):
        for j in range(m+1): V.append((i/n*L, .0, H-.1-2.5*j/m*(1-.0*i/n)))
    for i in range(n):
        for j in range(m): Fc.append((i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1)); U += [(i/n,j/m),((i+1)/n,j/m),((i+1)/n,(j+1)/m),(i/n,(j+1)/m)]
    o = mesh('fc', V, Fc, clothm(c), e, True, angle=180, uv=U); o['uvok'] = 1; B = np.array(V, np.float32); me = o.data
    def upd(sc, *_):
        t = (sc.frame_current-1)/30; u = B[:, 0]/L; q = B.copy(); q[:, 1] = u**.7*.42*np.sin(B[:, 0]*2.1-t*8.5+B[:, 2]*.35); q[:, 2] += -.25*u*u+.06*u*np.sin(t*7+B[:, 0]*3); me.vertices.foreach_set('co', q.ravel()); me.update()
    bpy.app.handlers.frame_change_pre.append(upd); upd(C.scene); return e
def ball(p0, p1, t0, t1, h=6.0, r=.45):
    """cannon ball on a flat arc with a thin smoke trail"""
    V, Fc = ico(3); o = mesh('ball', V*r, Fc, ironm(), None, True); p0, p1 = Vector(p0), Vector(p1); f = lambda u: p0.lerp(p1, u)+Vector((0,0,4*h*u*(1-u))); keys(o, 'location', [(t, tuple(f((t-t0)/(t1-t0)))) for t in np.linspace(t0, t1, 14)], True); vis(o, [(t0-20, False), (t0, True), (t1, False)])
    for i, u in enumerate(np.linspace(.06, .92, 9)): puffs(f(u), t0+(t1-t0)*u, r*1.6, 1, '#f4f2ec', .9, i, .5, (0,0,0), .2)
    return f
def planks(c, t, n=34, seed=3, d=(0,-1), fl=-1.0):
    q = np.random.default_rng(seed); W_ = wood(1.1)
    for i in range(n):
        p = np.array(c)+np.array([q.uniform(-1.5, 1.5), 0, q.uniform(-2, 2)]); v = np.array([q.normal(0, 4.5)+d[0]*q.uniform(3, 11), q.normal(0, 2)+d[1]*q.uniform(4, 13), q.uniform(1, 9)]); o = box('plk', (q.uniform(.18, .42), .08, q.uniform(.5, 2.1)), tuple(p), W_, None, .01); rv = q.normal(0, 7, 3)
        for u in np.linspace(0, 1.3, 9): o.location = p+v*u+np.array([0,0,-4.9])*u*u; o.rotation_euler = rv*u; o.keyframe_insert('location', frame=F(t+u)); o.keyframe_insert('rotation_euler', frame=F(t+u))
        linear(o); vis(o, [(t-20, False), (t, True)])
def sight(p0, p1, t, col=RED, r=.35, d=.35):
    """glowing aiming line that shoots out from p0"""
    p0, p1 = Vector(p0), Vector(p1); L = (p1-p0).length; o = cyl('sl', (0,0,0), (0,0,1), r, glow(col, 3.0), None, 10, 0); o.location = p0; o.rotation_euler = (p1-p0).to_track_quat('Z', 'Y').to_euler(); o.visible_shadow = False
    for tt, v in ((t-.034, 1e-4), (t, 1e-4), (t+d, 1.0)): o.scale = (1,1,v*L); o.keyframe_insert('scale', frame=F(tt))
    POPS.append(t); return o
def matka(loc, t0, t1, parent=None, s=1.0):
    """clay water pot whose water sinks between t0 and t1"""
    e = empty('mk', loc, parent); e.scale = (s,)*3; prof = [(.001,0),(.14,.0),(.25,.07),(.31,.19),(.315,.27),(.27,.37),(.19,.435),(.175,.47),(.215,.505),(.222,.522),(.205,.527),(.160,.475),(.170,.435),(.25,.365),(.295,.27),(.29,.19),(.23,.085),(.001,.02)]
    def f(): n = N('clay'); a = n.noise(6, 6, .7); n.p(Base_Color=n.mix(a, srgb('#a9512a'), srgb('#d98a55')), Roughness=.85); n.bump(n.noise(30, 5, .7), .3, .006); return n.m
    revolve('mk', prof, pmat(('clay',), f), e, 64, axis='Z', angle=60); q = empty('mw', (0,0,.45), e); revolve('wt', [(.001,0),(.172,0)], freshwater(), q, 48, axis='Z')
    for t, z in ((t0, .455), (t1, .10)): q.location = (0,0,z); q.keyframe_insert('location', frame=F(t))
    return e

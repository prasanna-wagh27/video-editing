"""sets for the Navi Mumbai airport reel. SITE model: 1 unit = 7.5 m, runway along +y, camera normally in the south (sea side)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../kit'))
from pe import *
K = 1/7.5; HILL = (5, 30); RWX = 4.0; RW0, RW1 = -50, 74
OLD = [(110,16),(60,9),(34,4),(14,-3),(0,-7),(-18,-5),(-40,-12),(-75,-10),(-120,-20)]; NEW = [(110,16),(60,9),(34,5),(27,2),(25,-4),(25,-30),(25,-62),(27,-90),(30,-130)]
def dist(X, Y, L):
    d = np.full(X.shape, 1e9)
    for (x0, y0), (x1, y1) in zip(L, L[1:]): dx, dy = x1-x0, y1-y0; t = np.clip(((X-x0)*dx+(Y-y0)*dy)/(dx*dx+dy*dy), 0, 1); d = np.minimum(d, np.hypot(X-x0-t*dx, Y-y0-t*dy))
    return d
def smooth(L, n=3):
    L = np.array(L, float)
    for _ in range(n): q = np.empty((2*len(L)-2, 2)); q[0::2] = L[:-1]*.75+L[1:]*.25; q[1::2] = L[:-1]*.25+L[1:]*.75; L = np.vstack([L[:1], q, L[-1:]])
    return [tuple(p) for p in L]
OLD, NEW = smooth(OLD), smooth(NEW, 2)
def plat(X, Y): d = np.maximum(np.abs(X+1)-19, np.abs(Y-11)-68); return 1-ss(d, -1.2, 1.2)
HH = 17.0
def height(X, Y, hill=HH, river='old', p=0.0, ph=1.15, sea=0.0):
    f = lambda s, o, k: env.fbm(X, Y, s, o, k)-.5
    h = .04+f(15, 4, 1)*1.4+f(4, 4, 2)*.75+f(1.6, 3, 12)*.22+ss(Y, 60, 150)*2.2+ss(np.abs(X), 40, 110)*1.6-ss(-Y, 55, 95)*1.3+sea
    dx, dy = (X-HILL[0]), (Y-HILL[1]); r = np.sqrt((dx/27)**2+(dy/17)**2)+f(13, 4, 5)*.32; m = 1-ss(r, 0, 1.05); H = m**1.2*(1+f(9, 5, 6)*.95)+np.clip(m, 0, .5)*(f(3.2, 5, 7)*.45-np.abs(f(5, 4, 17))*.55)+m*.06
    h = h+H*hill if hill > 2 else np.where(m > 0, np.maximum(h, np.minimum(h+H*HH, hill+f(3, 4, 9)*.35)), h)
    w = {'old': dist(X, Y, OLD), 'new': dist(X, Y, NEW), 'none': np.full(X.shape, 99.)}[river]+f(6, 3, 8)*1.2; c = 1-ss(w, 1.9, 4.6); h = h*(1-c)+(-1.5)*c
    q = plat(X, Y)*p; return h*(1-q)+ph*q
def gmat(name='gm'):
    """natural hillside/mud (by height and slope) blended to graded earth by the vertex mask 'pl' times the value node 'fin'"""
    n = N(name); g = n.add('NewGeometry'); s = n.add('SeparateXYZ'); n.l.new(g.outputs['Position'], s.inputs[0]); z = n.add('SeparateXYZ'); n.l.new(g.outputs['Normal'], z.inputs[0]); o = n.coord('Object'); a = n.noise(.22, 5, .6, o); b = n.noise(1.6, 6, .68, o); c = n.noise(7, 5, .7, o); zz = n.math('ADD', s.outputs[2], n.math('MULTIPLY', n.math('SUBTRACT', b, .5), 1.2))
    mud = n.mix(n.ramp(b, .35, .65), srgb('#3d3329'), srgb('#6b5a45')); grass = n.mix(n.ramp(n.math('ADD', n.math('MULTIPLY', a, .5), n.math('MULTIPLY', c, .5)), .35, .65), srgb('#2f4a1c'), srgb('#7f9a3c')); rock = n.mix(n.ramp(c, .3, .7), srgb('#463a31'), srgb('#927558'))
    v = n.mix(n.ramp(zz, .15, .75), mud, grass); steep = n.ramp(n.math('ADD', z.outputs[2], n.math('MULTIPLY', n.math('SUBTRACT', c, .5), .25)), .70, .88); v = n.mix(n.math('MULTIPLY', n.math('SUBTRACT', 1.0, steep), n.ramp(zz, .5, 1.6)), v, rock)
    cut = n.add('Value'); cut.label = 'cut'; cut.outputs[0].default_value = 0; at2 = n.add('Attribute'); at2.attribute_name = 'hl'; v = n.mix(n.math('MULTIPLY', at2.outputs['Fac'], cut.outputs[0]), v, n.mix(n.ramp(c, .3, .7), srgb('#8a6a4c'), srgb('#c19c74')))
    fin = n.add('Value'); fin.label = 'fin'; fin.outputs[0].default_value = 0; at = n.add('Attribute'); at.attribute_name = 'pl'; gr = n.mix(n.ramp(a, .35, .62), srgb('#a5824e'), srgb('#7f8a45')); v = n.mix(n.math('MULTIPLY', at.outputs['Fac'], fin.outputs[0]), v, gr); wet = n.ramp(zz, .0, .45)
    n.p(Base_Color=v, Roughness=n.math('ADD', .28, n.math('MULTIPLY', wet, .62)), Specular_IOR_Level=.35); n.bump(n.math('ADD', c, n.math('MULTIPLY', b, .8)), .75, .22); return n.m, fin, cut
class Site:
    """terrain with named states; .to([(t, state), ...]) morphs between them"""
    def __init__(s, states, veg=True, water_=True, box_=(-120,120,-110,190), step=.75, t=(0,6), wc=('#1c3b3d','#47685c'), fin=0.0, cut=0.0, drift=.5):
        s.states = states; s.names = list(states); xs = np.arange(box_[0], box_[1]+.01, step); ys = np.arange(box_[2], box_[3]+.01, step); X, Y = np.meshgrid(xs, ys); n, m = len(xs), len(ys); Z = {k: height(X, Y, **v) for k, v in states.items()}; i = np.arange(n*m).reshape(m, n); Fc = np.stack([i[:-1,:-1], i[:-1,1:], i[1:,1:], i[1:,:-1]], -1).reshape(-1, 4); me = D().meshes.new('site'); me.vertices.add(n*m); s.base = np.stack([X, Y, Z[s.names[0]]], -1).reshape(-1, 3); me.vertices.foreach_set('co', s.base.astype(np.float32).ravel()); me.loops.add(Fc.size); me.loops.foreach_set('vertex_index', Fc.astype(np.int32).ravel()); me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(len(Fc), dtype=np.int32)*4); me.polygons.foreach_set('use_smooth', np.ones(len(Fc), bool)); me.update()
        for nm, v in (('pl', plat(X, Y)), ('hl', 1-ss(np.sqrt(((X-HILL[0])/27)**2+((Y-HILL[1])/17)**2), .7, 1.0))): me.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', v.astype(np.float32).ravel())
        m_, s.fin, s.cut = gmat(); me.materials.append(m_); s.fin.outputs[0].default_value = fin; s.cut.outputs[0].default_value = cut; s.o = link(D().objects.new('site', me)); s.objs = [(s.o, {k: np.stack([X, Y, z], -1).reshape(-1, 3) for k, z in Z.items()})]
        if water_: s.w = mesh('wat', [(-900,-300,0),(900,-300,0),(900,900,0),(-900,900,0)], [(0,1,2,3)], water(*wc, sc=.55, drift=t, bump=.28, rough=.09))
        if veg:
            r = np.random.default_rng(5); n_ = 6500; px, py = r.uniform(-100, 100, n_), r.uniform(-60, 175, n_); m_h = 2600; px[:m_h] = HILL[0]+r.normal(0, 11.5, m_h); py[:m_h] = HILL[1]-3+r.normal(0, 8.5, m_h); h0 = height(px, py, **states[s.names[0]]); keep = (h0 > .35+r.uniform(0, .5, n_))&(r.uniform(size=n_) < np.where(h0 > 2, np.clip(1.15-h0/22, .35, 1), .55)); px, py = px[keep], py[keep]; sz = r.uniform(.28, .75, len(px)); V0, F0 = ico(2, .16, 3, (1,1,.85)); of = [(0,0,0,.75),(.62,.2,-.12,.55),(-.5,.42,-.1,.58),(.05,-.6,-.15,.52)]; V = np.concatenate([V0*k+np.array([a,b,c]) for a,b,c,k in of]); Fcc = [tuple(v+i*len(V0) for v in f) for i in range(4) for f in F0]; Vt = {}
            for k, v in states.items():
                h = height(px, py, **v); g = plat(px, py)*v.get('p', 0); hl = 1-ss(np.sqrt(((px-HILL[0])/27)**2+((py-HILL[1])/17)**2), .75, .95); g = np.maximum(g, hl if v.get('hill', HH) < 6 else 0); q = np.where((g > .3)|(h < .2), 0.001, 1.0)*sz; Vt[k] = (np.stack([px, py, h+q*.45], 1), q)
            f0 = Vt[s.names[0]]; o = merged('veg', V, Fcc, TRS(f0[0], np.repeat(f0[1][:, None], 3, 1)), leafm()); s.objs.append((o, {k: (np.asarray(V)[None]*q[:, None, None]+p[:, None]).reshape(-1, 3) for k, (p, q) in Vt.items()}))
        for o, vs in s.objs:
            if len(s.names) > 1:
                o.shape_key_add(name=s.names[0])
                for k in s.names[1:]: o.shape_key_add(name=k).data.foreach_set('co', vs[k].astype(np.float32).ravel())
    def to(s, ks):
        for o, _ in s.objs:
            for k in s.names[1:]:
                b = o.data.shape_keys.key_blocks[k]
                for t, st in ks: b.value = 1.0 if st == k else 0.0; b.keyframe_insert('value', frame=F(t))
        return s
    def mix(s, node, ks):
        for t, v in ks: node.outputs[0].default_value = v; node.outputs[0].keyframe_insert('default_value', frame=F(t))
def far(base='#4c5a4a', haze='#c99a90', k0=.45): env.hills(haze=haze, base=base, d0=230, layers=3, k0=k0)
# ------------------------------------------------------------------ runway art
def rw_art(d, Fn, im):
    W, H = im.size; r = np.random.default_rng(4); d.rectangle([0,0,W,H], fill='#3b3d42'); u = W/60     # 60 m x 480 m, start at the bottom
    for i in range(900): x, y, l = r.uniform(0, W), r.uniform(0, H), r.uniform(20, 160); c = int(r.uniform(50, 72)); d.line([(x,y),(x,y+l)], fill=(c,c,c+4), width=int(r.uniform(2, 9)))
    for i in range(160): x = W/2+r.normal(0, W*.10); y = H-r.uniform(80, 200)*u; d.line([(x,y),(x+r.normal(0,4),y-r.uniform(15, 60)*u)], fill=(34,34,37), width=int(r.uniform(3, 8)))
    w = '#e9ebee'
    for s in (0, 1): x = u*3 if s == 0 else W-u*3; d.rectangle([x-u*.45,0,x+u*.45,H], fill=w)
    for i in range(12): x = W/2+(i-5.5)*u*3.9+(1.6*u if i > 5 else -1.6*u); d.rectangle([x-u*.9, H-u*36, x+u*.9, H-u*6], fill=w)
    d.rectangle([u*3, H-u*3.2, W-u*3, H-u*1.4], fill=w)
    for y in np.arange(75, 480, 24): d.rectangle([W/2-u*.45, H-u*(y+15), W/2+u*.45, H-u*y], fill=w)
    for s in (1, -1): d.rectangle([W/2+s*u*13-u*4, H-u*175, W/2+s*u*13+u*4, H-u*130], fill=w)
    d.text((W/2, H-u*52), '08', font=Fn(u*17), fill=w, anchor='mm')
def rw_mat(repeat=1, uvlen=480.0):
    png = paint('runway', (900, 7200), rw_art)
    def f(): n = N('rwm'); t = n.tex(png, n.coord('UV')); o = n.coord('Object'); g = n.noise(9, 5, .7, o); b = n.noise(.12, 4, .6, o); c = n.mix(n.math('MULTIPLY', n.ramp(b, .4, .65), .30), t.outputs[0], srgb('#6b6660')); n.p(Base_Color=c, Roughness=n.math('ADD', .42, n.math('MULTIPLY', g, .4)), Specular_IOR_Level=.45); n.bump(g, .35, .01); return n.m
    return mat(('rwm',), f)
def slab(w, y0, y1, z, th, m, parent=None, v0=0.0, v1=1.0, bev=.05, name='slab', segs=1):
    """bevelled slab whose top carries the runway picture; body of concrete"""
    b = box(name+'b', (w*1.02, y1-y0, th), (0,(y0+y1)/2,z-th/2-th*.02), conc('#8f8a82'), parent, bev); me = D().meshes.new(name); me.from_pydata([(-w/2,y0+bev,0),(w/2,y0+bev,0),(w/2,y1-bev,0),(-w/2,y1-bev,0)], [], [(0,1,2,3)]); me.uv_layers.new().data.foreach_set('uv', [0,v0,1,v0,1,v1,0,v1]); me.materials.append(m); t = link(D().objects.new(name, me), parent); t.location = (0,0,z); t['uvok'] = 1; return b, t
# ------------------------------------------------------------------ the finished airport on the platform (site units)
_PLANE = {}
def mini(loc, rot, parent=None, s=K, gear=True, lights=.6): r = aircraft(gear, lights); r['root'].scale = (s,)*3; r['root'].location = loc; r['root'].rotation_euler[2] = rot; r['root'].parent = parent; return r
def champ(): return pmat(('champ',), lambda: (lambda n: (n.p(Base_Color=n.mix(n.noise(1.2, 5, .6, n.coord()), srgb('#c9bd9e'), srgb('#e6dcc2')), Roughness=n.math('ADD', .22, n.math('MULTIPLY', n.noise(5, 5, .6, n.coord()), .22)), Metallic=.35, Coat_Weight=.3), (lambda wv: (n.l.new(n.coord('Object'), wv.inputs[0]), wv.inputs['Scale'].__setattr__('default_value', 1.1), n.bump(wv.outputs[1], .30, .03)))(n.add('TexWave')), n.m)[2])(N('champ')))
def warmglass(lit=1.0, c='#ffbf73'): return pmat(('hall', lit, c), lambda: quiet((lambda n: (n.p(Base_Color=srgb('#22303f'), Roughness=.10, Emission_Color=srgb(c), Emission_Strength=1.0*lit), n.m)[1])(N('hall'))))
def lotus_terminal(parent, loc=(-10.5, 6, 1.15), s=1.0, lit=1.0):
    """airport terminal: one big rounded champagne roof with sunken skylights, flared petals on the road side (-x), two long glass piers with jet bridges on the apron side (+x). Proportions follow photos, no signage copied"""
    e = empty('term', loc, parent); e.scale = (s,)*3; R_ = champ(); GL = warmglass(lit); DK = simple('#4a4438', .5, .3, name='tdk'); n = 88; A_ = np.linspace(0, 2*PI, n, endpoint=False); sup = lambda a, x, y, p=3.0: (np.sign(np.cos(a))*abs(np.cos(a))**(2/p)*x, np.sign(np.sin(a))*abs(np.sin(a))**(2/p)*y)
    prof = [(.90,.95),(.965,.98),(1.0,1.12),(1.0,1.34),(.985,1.50),(.94,1.62),(.80,1.72),(.55,1.80),(.25,1.84)]; V = [(*(k*np.array(sup(a, 4.0, 6.6))), z+.10*math.sin(2*a)*k) for k, z in prof for a in A_]+[(0,0,1.86)]; m = len(prof); Fc = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m-1) for i in range(n)]+[((m-1)*n+i, (m-1)*n+(i+1) % n, m*n) for i in range(n)]+[tuple(range(n))[::-1]]; mesh('roof', V, Fc, R_, e, True, angle=60)
    prism('hall', [sup(a, 3.5, 6.0) for a in A_], 0, 1.0, GL, e, .03, rot=(-PI/2,0,0)) if False else mesh('hall', [(*sup(a, 3.5, 6.0), z) for z in (0, 1.05) for a in A_], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], GL, e, True)
    q = np.random.default_rng(6); pts = [(x+q.uniform(-.2,.2), y+q.uniform(-.2,.2)) for x in (-2.2,-.8,.7,2.1) for y in np.arange(-4.6, 4.7, 1.5)]
    for x, y in pts: r_ = math.hypot(x/4, y/6.6); z = float(np.interp(r_, [.25,.55,.80,.94], [1.84,1.80,1.72,1.62])); o = revolve('sk', [(.001,.012),(.25,.012),(.31,.05),(.36,.02),(.36,-.03)], R_, e, 20, (x,y,z), (PI/2,0,.4)); o.scale = (1,1,.65); mesh('skg', [(x+.24*math.cos(a), y+.16*math.sin(a), z+.03) for a in np.linspace(0, 2*PI, 16, endpoint=False)], [tuple(range(16))], GL, e, False)
    for sy in (1, -1):     # piers + jet bridges
        y0, y1 = sy*5.6, sy*17.0; c, L = (y0+y1)/2, abs(y1-y0); box('pg', (1.5, L, .72), (1.6,c,.50), GL, e, .04); box('pr', (1.95, L+.25, .16), (1.6,c,.95), R_, e, .06, seg=3); box('pb', (1.6, L+.1, .14), (1.6,c,.12), DK, e, .03); [box('pm', (1.56,.06,.74), (1.6,y0+sy*(.4+i*.62),.50), R_, e, .01) for i in range(int(L/.62))]; [box('prs', (.5, .9, .10), (1.6,y0+sy*(1.4+i*2.2),1.07), R_, e, .03) for i in range(5)]
        for i in range(5): y = y0+sy*(1.2+i*2.3); box('jb', (1.5,.28,.30), (3.05,y,.52), R_, e, .04); box('jc', (.34,.42,.38), (3.85,y,.52), DK, e, .04); cyl('jl', (3.5,y,0), (3.5,y,.4), .05, DK, e, 10)
    for i, y in enumerate((-4.2, 0, 4.2)):     # flared petals over the drop-off
        nu, nv = 17, 9; V = []
        for v in np.linspace(0, 1, nv):
            for u in np.linspace(-1, 1, nu): V.append((-3.4-2.6*v-.9*v*(1-u*u), y+u*2.1*(1-.12*v), 1.45+.55*v*(1-abs(u)**2.2)-1.35*v**2.2*abs(u)**5))
        o = mesh('pet', V, [(j*nu+k, j*nu+k+1, (j+1)*nu+k+1, (j+1)*nu+k) for j in range(nv-1) for k in range(nu-1)], R_, e, True, angle=180); w = o.modifiers.new('s', 'SOLIDIFY'); w.thickness = .12; w.offset = 0; w = o.modifiers.new('b', 'BEVEL'); w.width = .03; w.segments = 2
    t = empty('atc', (4.0, 21.5, 0), e); WH = simple('#e9e6df', .4, coat=.3, name='atw'); revolve('atcs', [(.42,0),(.30,.6),(.24,3.6),(.34,4.3),(.62,4.75),(.62,4.85)], WH, t, 32, rot=(PI/2,0,0)); revolve('atcg', [(.60,4.85),(.74,5.35),(.72,5.4)], GL, t, 32, rot=(PI/2,0,0)); revolve('atcr', [(.80,5.38),(.80,5.5),(.3,5.7),(.05,5.75),(.04,6.4),(.001,6.4)], WH, t, 32, rot=(PI/2,0,0)); return e
def glasswall(H):
    """lit hall seen through a glass front: warm gradient, soft uneven glow, clear-coat reflection"""
    def f():
        n = N('gwall'); o = n.coord('Object'); z = n.add('SeparateXYZ'); n.set(z.inputs[0], o); k = n.math('DIVIDE', z.outputs[2], H, True); g = n.noise(.16, 4, .55, o)
        n.p(Base_Color=srgb('#2a2018'), Roughness=n.math('ADD', .06, n.math('MULTIPLY', g, .10)), Coat_Weight=.6, Emission_Color=n.mix(k, srgb('#ffc98a'), srgb('#a8561f')), Emission_Strength=n.math('ADD', .55, n.math('MULTIPLY', n.ramp(g, .30, .72), .45))); return quiet(n.m)
    return pmat(('gwall',), f)
def arches(y=60, H=17.0, w=19.0):
    """road-side front at full size: ribbed roof that swoops down to the ground between giant arches, golden ceiling inside"""
    R_ = pmat(('rib',), lambda: (lambda n: (n.set(n.add('Value').outputs[0], 0) if False else None, n.p(Base_Color=srgb('#ddd3bb'), Roughness=.36, Metallic=.25, Coat_Weight=.25, Normal=(lambda b, wv: (n.l.new(wv.outputs[1], b.inputs['Height']), b.inputs['Strength'].__setattr__('default_value', .55), b.inputs['Distance'].__setattr__('default_value', .25), b.outputs[0])[-1])(n.add('Bump'), (lambda wv: (n.l.new(n.coord('Object'), wv.inputs[0]), wv.inputs['Scale'].__setattr__('default_value', .75), wv)[-1])(n.add('TexWave')))), n.m)[2])(N('rib'))); GO = quiet(emis('#ffb45c', 1.6)); xs = np.arange(-3*w, 3*w+.01, .5); ed = lambda x: H*(1-abs(((x+w) % (2*w))/w-1)**2.7)-.4; vs = np.linspace(0, 1, 26); V = []
    for v in vs:
        k = float(ss(v, .0, .62)); 
        for x in xs: top = H+3.2+1.6*math.cos(x/w*PI*.5+.6); V.append((x, y+34*v-5.0*(1-v)**2*(ed(x)/H), ed(x)*(1-k)+top*k))
    nx = len(xs); Fc = [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(len(vs)-1) for i in range(nx-1)]; mesh('shell', V, Fc, R_, None, True, angle=180); tr = []
    for x in xs: z = ed(x); yy = y-5.0*z/H; tr += [(x, yy-.05, z), (x, yy-1.0, z-.35), (x, yy-.9, z-1.6*(.6+.4*z/H)), (x, yy+.6, z-1.5)]
    mesh('trim', tr, [(i*4+j, (i+1)*4+j, (i+1)*4+(j+1) % 4, i*4+(j+1) % 4) for i in range(nx-1) for j in range(4)], simple('#efe8d8', .35, .1, coat=.4, name='trim'), None, True, angle=40)
    CE = pmat(('ceil',), lambda: quiet((lambda n: (n.p(Base_Color=srgb('#a87a45'), Roughness=.28, Metallic=.5, Emission_Color=n.mix(n.ramp(n.noise(.05, 3, .5, n.coord()), .35, .65), srgb('#8a4a1c'), srgb('#ffbf6a')), Emission_Strength=.75), n.m)[1])(N('ceil')))); V = [(x, y+yy, max(ed(x)-1.4, .2)*(1-k)+(H-1.0)*k-.5) for yy, k in ((1,0),(8,.35),(18,.8),(34,1),(60,1)) for x in xs]; mesh('ceil', V, [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(4) for i in range(nx-1)], CE, None, True, angle=180); mesh('back', [(-60,y+60,0),(60,y+60,0),(60,y+60,H),(-60,y+60,H)], [(0,1,2,3)], glasswall(H)); MU = simple('#2b2119', .35, .6, name='mull'); [box('mu', (.16,.5,H), (x,y+59.6,H/2), MU, None, .04) for x in np.arange(-57, 58, 3.0)]; [box('mt', (120,.4,.14), (0,y+59.6,z), MU, None, .04) for z in (3.2, 7.4, 11.6)]; q = np.random.default_rng(2); Vv, Ff = ico(1); P_ = [(q.uniform(-50,50), y+q.uniform(6,40), H-2.6-q.uniform(0,1)) for _ in range(130)]; merged('dl', Vv, Ff, TRS([p for p in P_ if ed(p[0]) > H*.55], np.full((sum(ed(p[0]) > H*.55 for p in P_), 3), .13)), glow('#fff1d2', 14))
    for x in (-w, w): area((x, y+14, 9), 0.1, '#ffb45c', 8, (x, y+20, 0))
    for x in (0,): light('AREA', (x, y+12, H-3), 5200, '#ffb566', 14, (x, y+6, 0))
def road(w=11.0, y1=130):
    """approach road: lane marks, black-and-white kerbs, planters"""
    mesh('gr', [(-400,-60,-.3),(400,-60,-.3),(400,500,-.3),(-400,500,-.3)], [(0,1,2,3)], textured('grass-color.jpg', 'grass-normal.jpg', .3, .95, '#8a9a4a', .8)); box('rd', (2*w, y1+40, .3), (0,(y1-40)/2,-.15), pmat(('wetasph',), lambda: (lambda n: (n.p(Base_Color=srgb('#2c2e33'), Roughness=n.ramp(n.noise(.35, 5, .6, n.coord()), .3, .75, .16, .60) if False else .34, Specular_IOR_Level=.5), n.bump(n.noise(14, 5, .7, n.coord()), .25, .02), n.m)[2])(N('wetasph'))), None, .02); WM = simple('#e6e8ea', .5, name='wm'); [box('ln', (.18,3.2,.012), (x,yy,.006), WM, None, 0) for x in (-3.6,3.6) for yy in np.arange(-18, 70, 8)]
    for s in (1,-1):
        box('pw', (1.7, y1+40, .95), (s*(w+.9),(y1-40)/2,.30), conc('#cdbfa8'), None, .06)
        [box('kb', (.30,1.1,.46), (s*(w-.05),yy,.18), simple('#101114' if i % 2 else '#eceef0', .5, name='kb%d' % (i % 2)), None, .03) for i, yy in enumerate(np.arange(-20, 60, 1.12))]
        q = np.random.default_rng(3+s); V0, F0 = ico(2, .18, 3); merged('hed', V0, F0, TRS([(s*(w+.9)+q.uniform(-.5,.5), yy+q.uniform(-.3,.3), .95+q.uniform(0,.25)) for yy in np.arange(-22, 70, .42)], q.uniform(.42,.75,219+1)[:len(np.arange(-22, 70, .42)), None]*np.ones(3)), leafm('#2f5a22', '#6f9a3a')); merged('fl', *ico(1), TRS([(s*(w+.9)+q.uniform(-.7,.7), yy, 1.45+q.uniform(-.1,.3)) for yy in np.arange(-22, 60, .6)], np.full((len(np.arange(-22, 60, .6)), 3), .07)), simple('#e0486a', .6, name='flw'))
        for yy in np.arange(4, 60, 16): tube('lp', [(s*(w+1.6),yy,0),(s*(w+1.5),yy,5),(s*(w+1.0),yy,8),(s*(w-.4),yy,9.6)], .09, simple('#8d9298', .35, .8, name='lp')); box('lh', (1.1,.3,.10), (s*(w-.8),yy,9.62), simple('#2a2c30', .4, .5, name='lh'), None, .03); box('lg', (.8,.22,.02), (s*(w-.8),yy,9.55), glow('#ffe9c4', 9), None, 0)
def airport(z=1.15, planes=5, segs=None, lights=True, term=True):
    """runway (one slab or many loose segments), taxiway, apron, terminal, parked planes, lamps"""
    e = empty('AP', (0,0,z)); L = RW1-RW0; r = dict(root=e, segs=[]); n = segs or 1; m = rw_mat()
    for i in range(n): a, b = RW0+L*i/n, RW0+L*(i+1)/n; q = empty('seg%d' % i, (RWX,(a+b)/2,.0), e); slab(5.6, a-(a+b)/2, b-(a+b)/2, .13, .22, m, q, i/n, (i+1)/n, .03); r['segs'].append(q)
    AS_ = P('asphalt', scale=.5); box('tx', (2.2, 92, .16), (-2.6,14,.02), AS_, e, .03); box('txl', (.09, 90, .01), (-2.6,14,.108), simple('#e2b325', .5, name='txl'), e, 0); box('apr', (9.4, 44, .16), (-6.0,8,.03), conc('#9a968e', .5), e, .04)
    for y in (-26, 0, 28, 52): box('cn', (5, 1.8, .15), (.6,y,.015), AS_, e, .03)
    if lights:
        V, Fc = ico(1); ys = np.arange(RW0+1, RW1, 2.0); pts = [(RWX+s*2.95, y, .20) for y in ys for s in (1, -1)]; merged('rl', V, Fc, TRS(pts, np.full((len(pts), 3), .085)), glow('#fff0cf', 9), e); pts = [(-2.6+s*1.25, y, .15) for y in np.arange(-31, 60, 2.4) for s in (1, -1)]; merged('tl', V, Fc, TRS(pts, np.full((len(pts), 3), .06)), glow('#3f8bff', 9), e); pts = [(RWX+x, RW0-1.5-i*1.6, .10) for i in range(8) for x in (-1.2,-.6,0,.6,1.2)]; merged('al', V, Fc, TRS(pts, np.full((len(pts), 3), .08)), glow('#ffd9a0', 9), e)
    if term: lotus_terminal(e, (-12.8, 8, .05))
    r['pl'] = [mini((-7.6, y, .11), PI, e, K*.62) for y in ((-7.5,-3.0,17.6,22.2,26.6)[:planes])]; return r
# ------------------------------------------------------------------ city (site units)
def buildings(pts, hmin=.6, hmax=2.4, seed=1, parent=None, w=(.7, 1.5), lit=.42):
    r = np.random.default_rng(seed); pts = np.asarray(pts, float); n = len(pts); h = r.uniform(hmin, hmax, n)*np.where(r.uniform(size=n) < .06, 1.9, 1); S = np.stack([r.uniform(*w, n), r.uniform(*w, n), h], 1); rz = np.zeros(n); k = np.arange(n) % 4
    for i, c in enumerate(('#c9b79c','#9f8d78','#aeb2b8','#b98668')):
        j = k == i; o = merged('ct', *CUBE, TRS(pts[j], S[j], rz[j]), wall(c, lit*.55, (.30, .30), '#4a5360'), parent); o.data.set_sharp_from_angle(angle=.5); b = o.modifiers.new('b', 'BEVEL'); b.width = .035; b.segments = 1; b.limit_method = 'ANGLE'
    roof = merged('rf', *CUBE, TRS(pts+np.stack([S[:, 0]*.15, S[:, 1]*.1, h-.01], 1), S*np.array([.3,.3,0])+np.array([0,0,.16]), rz), conc('#9b948a'), parent); return S
def slum(pts, seed=2, parent=None):
    r = np.random.default_rng(seed); n = len(pts); k = np.arange(n) % 4
    for i, c in enumerate(('#3f6f9c','#a8a49b','#8a5a42','#5f7f6b')):
        j = k == i; merged('sl', *CUBE, TRS(np.asarray(pts)[j], np.stack([r.uniform(.35,.65,j.sum()), r.uniform(.35,.65,j.sum()), r.uniform(.22,.42,j.sum())], 1), r.uniform(-.2,.2,j.sum())), simple(c, .6, .2, name='sl%d' % i, bump=.2), parent)
def old_airport(gap=1.0, tight=True):
    """crossing runways squeezed in from every side"""
    mesh('gr', [(-160,-120,-.03),(160,-120,-.03),(160,260,-.03),(-160,260,-.03)], [(0,1,2,3)], P('soil', '#8b7f70', '#5f564b', scale=3)); e = empty('OA'); m = rw_mat(); q = empty('r1', (0,14,0), e, (0,0,.10)); slab(5.0, -40, 40, .10, .16, m, q); q2 = empty('r2', (1,20,-.012), e, (0,0,.98)); slab(4.2, -30, 30, .10, .16, m, q2, .2, .8)
    r = np.random.default_rng(8); P_ = []; Q = []
    A = [((0,14),.10,40),((1,20),.98,30)]
    def free(x, y, d):
        for (cx, cy), a, l in A:
            u = -(x-cx)*math.sin(a)+(y-cy)*math.cos(a); v = (x-cx)*math.cos(a)+(y-cy)*math.sin(a)
            if abs(u) < l+d and abs(v) < 2.6+d: return False
        return not (-14 < x < -5 and -2 < y < 12)
    for x in np.arange(-75, 75, 1.9):
        for y in np.arange(-48, 175, 1.9):
            a, b = x+r.uniform(-.55,.55), y+r.uniform(-.55,.55)
            if not free(a, b, 1.7) or int(round(x/1.9)) % 6 == 0 or int(round(y/1.9)) % 7 == 0: continue
            P_.append((a, b, 0))
    for _ in range(5200):
        a, b = r.uniform(-32, 32), r.uniform(-45, 75)
        if free(a, b, .55) and not free(a, b, 1.9): Q.append((a, b, 0))
    buildings(P_, .7, 2.6, 3); slum(Q); box('ot', (4.5, 10, .9), (-9.6,5,.45), wall('#cfd3d6', .7, (.24,.3)), e, .1); [mini((-5.6+.35*i, -1+i*5.0, .05), PI+.1, e) for i in range(3)]
    V, Fc = ico(1); pts = [(x, y, .16) for x, y in ((v*math.cos(.1)-u*math.sin(.1), 14+v*math.sin(.1)+u*math.cos(.1)) for u in np.arange(-39, 40, 2) for v in (-2.65, 2.65))]; merged('rl', V, Fc, TRS(pts, np.full((len(pts), 3), .08)), glow('#fff0cf', 9), e); return e
# ------------------------------------------------------------------ full-size airfield (metres), runway along +y
def field(term=True, sh=0):
    g = mesh('gr', [(-900,-300,-.06),(900,-300,-.06),(900,2600,-.06),(-900,2600,-.06)], [(0,1,2,3)], textured('grass-color.jpg', 'grass-normal.jpg', .22, .95, '#c9a465', .8)); m = rw_mat()
    for i in range(4): slab(60, -70+sh+i*480, 410+sh+i*480, 0, .3, m, None, 0 if i == 0 else .32, 1, .02)
    V, Fc = ico(2, 0, 0, (1,1,.8)); pts = [(s*31.5, y, .32) for y in np.arange(-60+sh, 1500, 30) for s in (1,-1)]; merged('rl', V, Fc, TRS(pts, np.full((len(pts), 3), .30)), glow('#ffeac2', 22)); [cyl('rp', (x,y,0), (x,y,.2), .12, simple('#c9ccd0', .4, .8, name='rp')) for x, y, _ in pts[:20]]
    pts = [(-33+-4*i, 250, .7) for i in range(4)]; merged('papi', V, Fc, TRS(pts, np.full((4, 3), .5)), glow('#ff3a2a', 25))
    if term: lotus_terminal(None, (-175, 520, 0), 9.0)
    r = np.random.default_rng(3); q = [(r.uniform(-900, 900), r.uniform(1500, 2300), 0) for _ in range(260)]; o = buildings([(a/12, b/12, 0) for a, b, _ in q], .8, 3.4, 6, e_ := empty('sk')); e_.scale = (12,)*3; env.hills(haze='#c49a96', base='#56605a', d0=2300, layers=3, k0=.55) if False else None
    w = [ (a, 2400+180*math.sin(a*.004), 60+90*(env.fbm(np.array([a*1.0]), np.array([3.0]), 260, 4, 3)[0])) for a in np.arange(-1500, 1501, 20)]; mesh('mt', [(a,b,-5) for a,b,c in w]+[(a,b,c*1.25) for a,b,c in w], [(i,i+1,len(w)+i+1,len(w)+i) for i in range(len(w)-1)], simple('#7a6a80', 1.0, name='mt', spec=.0) if False else pmat(('mt',), lambda: (lambda n: (n.p(Base_Color=srgb('#8a7286'), Roughness=1, Specular_IOR_Level=0), n.m)[1])(N('mt'))))
def skyline(z=0, y=150, seed=6, city=True):
    """far shore: low hills and a lit city, soft in the background"""
    r = np.random.default_rng(seed); e = empty('sk', (0,y,z)); e.scale = (6,)*3; city and buildings([(r.uniform(-28,28), r.uniform(0,3), 0) for _ in range(230)], .25, 1.7, seed, e, (.3,.8), .9); box('sh', (90,14,.3), (0,4,-.05), leafm(), e, .05); a = np.arange(-60, 61, 1.5); w = 2.4+3.6*(env.fbm(a, a*0+3, 14, 4, 3)); mesh('mt', [(x,10,-.5) for x in a]+[(x,10,b) for x, b in zip(a, w)], [(i,i+1,len(a)+i+1,len(a)+i) for i in range(len(a)-1)], pmat(('mt2',), lambda: (lambda n: (n.p(Base_Color=srgb('#8d7f99'), Roughness=1, Specular_IOR_Level=0), n.m)[1])(N('mt2'))), e)
# ------------------------------------------------------------------ cutaway block: 6 wide (x), 3 deep (y 0..3), mud z -4..0
BW, BD, MUD = 6.0, 3.2, 4.0
def mudmat(name='mudc'):
    """wet grey-brown mud that can dry (value node 'dry')"""
    n = N(name); o = n.coord('Object'); wa = n.add('VectorMath', operation='ADD'); n.set(wa.inputs[0], o); wv = n.add('VectorMath', operation='SCALE'); n.set(wv.inputs[0], n.noise(1.6, 5, .6, o, 'Color')); wv.inputs['Scale'].default_value = .9; n.set(wa.inputs[1], wv.outputs[0])
    st = n.add('Mapping'); n.set(st.inputs['Vector'], wa.outputs[0]); st.inputs['Scale'].default_value = (.8,.8,1.25); b = n.noise(.9, 7, .66, st.outputs[0]); g = n.noise(9, 7, .7, o); dry = n.add('Value'); dry.outputs[0].default_value = 0
    vo = n.add('TexVoronoi', feature='DISTANCE_TO_EDGE'); n.set(vo.inputs['Vector'], wa.outputs[0]); vo.inputs['Scale'].default_value = 1.25; vc = n.add('TexVoronoi'); n.set(vc.inputs['Vector'], wa.outputs[0]); vc.inputs['Scale'].default_value = 1.25; tone = n.add('SeparateColor'); n.set(tone.inputs[0], vc.outputs['Color'])
    crk = n.math('SUBTRACT', 1.0, n.ramp(vo.outputs[0], .008, .045)); dc = n.math('MULTIPLY', crk, dry.outputs[0])   # joints open as it hardens
    w = n.mix(n.ramp(b, .36, .66), srgb('#2b2725'), srgb('#5a4c42')); d = n.mix(n.ramp(b, .34, .68), srgb('#75614f'), srgb('#a8927a')); d = n.mix(n.math('MULTIPLY', tone.outputs[0], .45), d, srgb('#5f5146')); d = n.mix(n.math('MULTIPLY', crk, .85), d, srgb('#2c231d'))
    c = n.mix(dry.outputs[0], w, d); c = n.mix(n.math('MULTIPLY', n.ramp(g, .52, .74), .25), c, srgb('#1c1816')); wet = n.math('SUBTRACT', 1.0, dry.outputs[0])
    n.p(Base_Color=c, Roughness=n.math('ADD', .20, n.math('ADD', n.math('MULTIPLY', dry.outputs[0], .62), n.math('MULTIPLY', g, .18))), Coat_Weight=n.math('MULTIPLY', wet, .5), Coat_Roughness=.15)
    n.bump(n.math('SUBTRACT', n.math('ADD', n.math('MULTIPLY', g, .55), b), n.math('MULTIPLY', dc, .9)), .6, .07); return n.m, dry
def block(t, base=True):
    """mud body with its top at z=0 (empty 'top' carries whatever sits on it), hard layer, wet floor. returns dict"""
    m, dry = mudmat(); r = dict(dry=dry); nx, nz_ = 48, 28; X = np.linspace(-BW/2, BW/2, nx); o = box('mud', (BW, BD, MUD), (0, BD/2, -MUD/2), m, None, .10, seg=4); r['mud'] = o
    box('hard', (BW+.16, BD+.16, 1.0), (0, BD/2, -MUD-.49), rockm('#8a7a6a', '#4d423a'), None, .10, seg=3)
    if base: skyline(-5.05); mesh('fl', [(-900,-60,-5.05),(900,-60,-5.05),(900,1800,-5.05),(-900,1800,-5.05)], [(0,1,2,3)], water('#173a44', '#2f6468', .10, .6, t, .22))
    r['top'] = empty('top'); return r
def settle(r, ks):
    """ks = [(t, k)]: mud height factor; everything on 'top' comes down with it"""
    o = r['mud']; bpy.context.view_layer.update()
    for t, k in ks: o.scale[2] = k; o.location[2] = -MUD+MUD*k/2; r['top'].location[2] = -MUD*(1-k); [o.keyframe_insert(p, index=2, frame=F(t)) for p in ('scale', 'location')]; r['top'].keyframe_insert('location', index=2, frame=F(t))
def drains(r, n=7, L=3.75, t=None, dt=.12, proud=.16):
    """white perforated pipes cut open at the front face"""
    PV = pmat(('pvc',), lambda: (lambda n_: (n_.p(Base_Color=srgb('#eef3f6'), Roughness=.28, Coat_Weight=.5), n_.m)[1])(N('pvc'))); DK = simple('#22303a', .5, name='pvd'); O = []
    for i in range(n):
        x = -BW/2+BW*(i+.5)/n; e = empty('dr%d' % i, (x, -.02, 0)); cyl('pp', (0,0,-L), (0,0,proud), .115, PV, e, 28, .02); cyl('pi', (0,0,proud-.05), (0,0,proud+.004), .085, DK, e, 24, 0); revolve('tp', [(.115,0),(.001,-.22)], simple('#8f979e', .3, .9, name='pvt'), e, 24, (0,0,-L), (PI/2,0,0))
        for k in range(int((L-.3)/.21)): [cyl('ho', (.108*math.sin(a),-.108*math.cos(a),-.30-k*.21), (.120*math.sin(a),-.120*math.cos(a),-.30-k*.21), .020, DK, e, 10, 0) for a in ((-.55,.55) if k % 2 else (0,))]
        for y in (1.0, 2.2): cyl('pp', (0,y,-.5), (0,y,proud), .115, PV, e, 20, .02); cyl('pi', (0,y,proud-.05), (0,y,proud+.004), .085, DK, e, 20, 0)
        bake(e); O.append((x, e))
        if t is not None: q = t+i*dt; keys(e, 'location', [(q, L+1.6), (q+.42, .05), (q+.50, 0)], idx=2)
    r['dr'] = O; return O
def rockpile(r, h=1.25, seed=3, n=900, parent=None, w=BW-.3, d=BD-.3, s=(.10, .24)):
    q = np.random.default_rng(seed); u, v = q.uniform(-1, 1, n), q.uniform(-1, 1, n); top = h*np.clip(1-np.abs(u)**3.2, 0, 1)**.7*np.clip(1-np.abs(v)**3.2, 0, 1)**.7+.05; z = top*q.uniform(.0, 1, n)**.45; e = empty('pile', (0,0,0), parent or r['top']); box('core', (w*.80, d*.80, h*.62), (0,BD/2,h*.31), rockm(), e, .25, seg=3); boulders(np.stack([u*w/2, BD/2+v*d/2, z], 1), q.uniform(*s, n), seed=seed, parent=e); return e
def wetdrops(n=150, seed=4, s=(.03,.075)):
    """water held in the mud, showing in the cut face"""
    q = np.random.default_rng(seed); return [(q.uniform(-BW/2+.1, BW/2-.1), -MUD*q.uniform(.06, .93), q.uniform(*s)) for _ in range(n)]
# ------------------------------------------------------------------ tabletop
def table(col='#243447'):
    q = np.random.default_rng(8); Vv, Ff = ico(1); skyline(-1.2, 42, city=False)
    for c in ('#ffc27a','#ff8a4a','#8fc4ff'): merged('bk', Vv, Ff, TRS([(q.uniform(-9,9), q.uniform(13,26), q.uniform(-.2,2.2)) for _ in range(22)], np.full((22,3), .045)), glow(c, 30))
    mesh('tb', [(-60,-20,0),(60,-20,0),(60,5.5,0),(-60,5.5,0)], [(0,1,2,3)], P('wood', '#7a5236', '#3f2616', scale=.8)); area((-3,-2.5,4.5), 210, '#ffd9b0', 2.2, (0,0,.6)); area((3.6,2.2,3.0), 170, '#7fb4ff', 1.6, (0,0,.6)); area((0,-5,2.0), 60, '#fff4e6', 2.5, (0,0,.6))

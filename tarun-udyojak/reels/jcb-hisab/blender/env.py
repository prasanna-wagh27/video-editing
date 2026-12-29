"""Maharashtra village site: ground, hills, trees, sugarcane, houses, poles, tipper, soil, money, pump, bank, desk props."""
from lib import *
import jcb
rng = np.random.default_rng(5)
def fbm(x, y, s=1.0, o=5, seed=0):
    r = np.zeros_like(x, dtype=np.float64); a = 1; t = 0
    flat = np.stack([x.ravel()/s, y.ravel()/s], 1)
    out = np.zeros(len(flat))
    for k in range(o):
        out += a*_vn(flat[:, 0]*2**k+seed*17.3, flat[:, 1]*2**k-seed*9.1); t += a; a *= .5
    return (out/t).reshape(x.shape)
def _vn(x, y):
    xi, yi = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); xf, yf = x-xi, y-yi
    h = lambda a, b: ((np.sin(a*127.1+b*311.7)*43758.5453) % 1.0)
    u, v = xf*xf*(3-2*xf), yf*yf*(3-2*yf)
    return (h(xi, yi)*(1-u)+h(xi+1, yi)*u)*(1-v)+(h(xi, yi+1)*(1-u)+h(xi+1, yi+1)*u)*v
def grid(name, x0, x1, y0, y1, step, hf, m, smooth=True, uvs=None):
    xs = np.arange(x0, x1+step*.5, step); ys = np.arange(y0, y1+step*.5, step); X, Y = np.meshgrid(xs, ys); Z = hf(X, Y)
    v = np.stack([X, Y, Z], -1).reshape(-1, 3); nx, ny = len(xs), len(ys); i = (np.arange(ny-1)[:, None]*nx+np.arange(nx-1)[None]).ravel()
    f = np.stack([i, i+1, i+nx+1, i+nx], 1)
    me = D().meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(len(f)*4); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, len(f)*4, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.full(len(f), smooth)); me.update(); me.materials.append(m)
    return link(D().objects.new(name, me))
def soil_mat(wet=0.0, green=.5, tint='#d9b48e', name='soil', road=False):
    def f():
        n = N(name); v = n.coord('Object', .85); v2 = n.coord('Object', .23, (0,0,.7)); o = n.coord('Object')
        c = n.mix(.5, n.tex('dirt_color.jpg', v).outputs[0], n.tex('dirt_color.jpg', v2).outputs[0])
        c = n.mix(1.0, c, srgb(tint), 'MULTIPLY'); hs = n.add('HueSaturation'); hs.inputs['Value'].default_value = 5.0*(1-.5*wet); hs.inputs['Saturation'].default_value = .80; n.set(hs.inputs['Color'], c); c = hs.outputs[0]
        big = n.noise(.09, 5, .6, o)
        c = n.mix(n.math('MULTIPLY', n.ramp(big, .35, .7), .35), c, srgb('#8a5a3a'))
        rough = .93
        if green:
            g = n.tex('ground-color.jpg', n.coord('Object', .30)).outputs[0]; g = n.mix(.55, g, srgb('#7d8a4a'), 'MULTIPLY')
            at = n.add('Attribute', attribute_name='grass'); c = n.mix(n.math('MULTIPLY', at.outputs[2], green), c, g)
        nm = n.nmap(n.tex('dirt_normal.jpg', v, False).outputs[0], 1.1)
        if wet:
            p = n.ramp(n.noise(.35, 3, .5, o), .50, .56); at2 = n.add('Attribute', attribute_name='puddle'); p = n.math('MULTIPLY', n.math('MAXIMUM', p, at2.outputs[2]), wet, True)
            c = n.mix(p, c, srgb('#4a3527')); n.p(Roughness=n.math('SUBTRACT', .55, n.math('MULTIPLY', p, .52)))
            mx = n.add('Mix', data_type='VECTOR'); g = n.add('NewGeometry'); n.set(mx.inputs[0], p); n.set(mx.inputs[4], nm); n.set(mx.inputs[5], g.outputs['Normal']); n.p(Normal=mx.outputs[1])
        else: n.p(Roughness=rough, Normal=nm)
        n.p(Base_Color=c, Specular_IOR_Level=.25); return n.m
    return mat(('soil', wet, green, tint), f)
def ground(trench=None, wet=0.0, tint='#d9b48e', site=16, flat=None, tracks=True, green=.85, seed=0, center=(0,0)):
    """fine patch near the action + coarse surroundings; grass outside the worked site"""
    m = soil_mat(wet, green, tint)
    def h(X, Y):
        d = np.hypot(X-center[0], Y-center[1]); z = (fbm(X, Y, 7, 4, seed)-.5)*.30*np.clip((d-5)/14, .12, 1) + (fbm(X, Y, .8, 4, seed+3)-.5)*.07 + (fbm(X, Y, .22, 3, seed+5)-.5)*.022
        if tracks:
            for y0 in (-.83, .83):
                w = np.exp(-((Y-y0-.15*np.sin(X*.25))/.20)**2)*np.clip((X+30)/20, 0, 1); z -= .05*w*(1+.25*np.sin(X*2*math.pi/.22+np.abs(Y-y0)*18))
        z += .10*np.clip((d-site)/4, 0, 1)*(fbm(X, Y, 1.5, 3, seed+8))
        if trench:
            tx0, tx1, ty0, ty1, dep = trench; e = .22; k = np.clip((X-tx0)/e, 0, 1)*np.clip((tx1-X)/e, 0, 1)*np.clip((Y-ty0)/e, 0, 1)*np.clip((ty1-Y)/e, 0, 1); k = k*k*(3-2*k); z -= k*dep*(.85+.3*fbm(X, Y, .5, 3, 9))
        if flat: z *= flat
        return z
    fine = grid('gf', center[0]-11, center[0]+11, center[1]-11, center[1]+11, .085, h, m)
    def h2(X, Y):
        z = h(X, Y); ins = (np.abs(X-center[0]) < 10.6) & (np.abs(Y-center[1]) < 10.6); return np.where(ins, z-1.2 - (trench[4] if trench else 0), z)
    far = grid('gc', center[0]-70, center[0]+70, center[1]-70, center[1]+70, .5, h2, m)
    for o in (fine, far):
        n = len(o.data.vertices); co = np.empty(n*3, np.float32); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); d = np.hypot(co[:, 0]-center[0], co[:, 1]-center[1])
        g = np.clip((d+(fbm(co[:, 0], co[:, 1], 3, 4, 2)-.5)*14-site)/3, 0, 1); a = o.data.attributes.new('grass', 'FLOAT', 'POINT'); a.data.foreach_set('value', g.astype(np.float32))
        a = o.data.attributes.new('puddle', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.clip((-.035-co[:, 2])/.02, 0, 1).astype(np.float32)*(wet > 0))
    mesh('gx', [(-1500,-1500,-1.0),(1500,-1500,-1.0),(1500,1500,-1.0),(-1500,1500,-1.0)], [(0,1,2,3)], textured('ground-color.jpg', None, .06, .95, '#8f9a5c', .8, 'FLAT'), smooth=False)
    return h
def hills(haze='#c9b6a8', base='#5d6b45', d0=260, layers=3, az=None, k0=.35, seed=0):
    """layered flat-topped Sahyadri ridges fading into haze"""
    for L in range(layers):
        R = d0*(1+L*.9); n = 220; k = k0+(.92-k0)*L/max(1, layers-1)
        def f(k=k, L=L):
            m = N('hill%d' % L); e = m.add('Emission'); e.inputs[0].default_value = srgb(haze); mx = m.add('MixShader'); mx.inputs[0].default_value = k
            c = m.ramp(m.noise(.05, 8, .65, m.coord('Object')), .35, .65, srgb(base), srgb('#7d6a48')); m.p(Base_Color=c, Roughness=1.0, Specular_IOR_Level=0.0); m.l.new(m.b.outputs[0], mx.inputs[1]); m.l.new(e.outputs[0], mx.inputs[2]); m.l.new(mx.outputs[0], m.out.inputs[0]); return m.m
        ma = mat(('hill', L, haze, base, k0), f); v, fa = [], []
        A = np.linspace(0, 2*math.pi, n, endpoint=False); p = fbm(np.cos(A)*4+L*7+seed, np.sin(A)*4+seed*3, 1.0, 5, L); p2 = fbm(np.cos(A)*11, np.sin(A)*11, 1.0, 4, L+4)
        H = R*(.035+.16*np.clip((p-.40)*4.2, 0, 1)*.62+.018*p2)
        rows = 7
        for j in range(rows):
            t = j/(rows-1)
            for i in range(n):
                rr = R*(1+.30*t**.8)+R*.05*fbm(np.array([A[i]*14.]), np.array([t*3.+L]), 1, 3, 2)[0]*(t < 1); v.append((rr*math.cos(A[i]), rr*math.sin(A[i]), -4+H[i]*(t**1.25)))
        for j in range(rows-1):
            for i in range(n): a = j*n+i; b = j*n+(i+1) % n; fa.append((a, b, b+n, a+n))
        mesh('hill', v, fa, ma, smooth=True)
def _load_tree(name):
    p = os.path.join(AS, 'trees', name); M = json.load(open(p+'.json')); raw = open(p+'.bin', 'rb').read(); T = {'Float32Array': np.float32, 'Uint16Array': np.uint16, 'Uint32Array': np.uint32}
    g = lambda k: np.frombuffer(raw, T[M[k][2]], M[k][1], M[k][0])
    out = []
    for part in 'bl':
        v = g(part+'position').reshape(-1, 3); v = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1); i = g(part+'index').astype(np.int32); uv = g(part+'uv').reshape(-1, 2)
        me = D().meshes.new(name+part); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(len(i)); me.loops.foreach_set('vertex_index', i); me.polygons.add(len(i)//3); me.polygons.foreach_set('loop_start', np.arange(0, len(i), 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(i)//3, bool)); me.uv_layers.new().data.foreach_set('uv', uv[i].ravel().astype(np.float32)); me.update(); me.validate(); out.append(me)
    return out
TREES = {}
def leaf_mat(fn, tint):
    def f():
        n = N('leaf'+fn); t = n.tex(fn, n.coord('UV')); c = n.mix(1.0, t.outputs[0], srgb(tint), 'MULTIPLY'); hs = n.add('HueSaturation'); hs.inputs['Value'].default_value = 1.35; n.set(hs.inputs['Color'], c)
        oi = n.add('ObjectInfo'); hs.inputs['Hue'].default_value = .5; n.set(hs.inputs['Hue'], n.math('ADD', .485, n.math('MULTIPLY', oi.outputs['Random'], .03)))
        n.p(Base_Color=hs.outputs[0], Roughness=.55, Specular_IOR_Level=.2); tr = n.add('BsdfTranslucent'); n.set(tr.inputs[0], hs.outputs[0]); mx = n.add('MixShader'); mx.inputs[0].default_value = .35; n.l.new(n.b.outputs[0], mx.inputs[1]); n.l.new(tr.outputs[0], mx.inputs[2])
        tp = n.add('BsdfTransparent'); m2 = n.add('MixShader'); n.set(m2.inputs[0], n.math('GREATER_THAN', t.outputs[1], .5)); n.l.new(tp.outputs[0], m2.inputs[1]); n.l.new(mx.outputs[0], m2.inputs[2]); n.l.new(m2.outputs[0], n.out.inputs[0]); return n.m
    return mat(('leaf', fn, tint), f)
def tree(kind, loc, h=7, rot=None):
    if kind not in TREES or TREES[kind][0].name not in D().meshes:
        b, l = _load_tree(kind); mango = kind[0] == 'm'
        bm = textured('willow_color_1k.jpg' if mango else 'oak_color_1k.jpg', 'willow_normal_1k.jpg' if mango else 'oak_normal_1k.jpg', 1.0, .9, None, .5, 'FLAT', 1.0, 'UV')
        b.materials.append(bm); l.materials.append(leaf_mat('oak_color.png' if mango or kind[0] == 'b' else 'ash_color.png', '#7fa050' if mango else '#9dbb5a')); co = np.empty(len(l.vertices)*3, np.float32); l.vertices.foreach_get('co', co); TREES[kind] = (b, l, co.reshape(-1, 3)[:, 2].max())
    b, l, H = TREES[kind]; s = h/H; r = rot if rot is not None else rng.uniform(0, 6.28)
    for me in (b, l):
        o = link(D().objects.new(me.name, me)); o.location = loc; o.scale = (s*rng.uniform(.9, 1.1), s*rng.uniform(.9, 1.1), s); o.rotation_euler = (0, 0, r)
def treeline(y0=28, y1=60, n=26, x=(-60, 60), hh=(6, 11), avoid=None):
    for i in range(n):
        p = (rng.uniform(*x), rng.uniform(y0, y1), -.25)
        if avoid and avoid(p): continue
        tree(['neem1', 'mango1', 'neem2', 'mango2'][i % 4], p, rng.uniform(*hh))
def scatter_glb(fn, pts, smin, smax, tint=None, key=None):
    """fn: rockN / grass -> procedural mesh, instanced"""
    if fn not in MESHC or MESHC[fn].name not in D().meshes:
        if 'rock' in fn:
            v, f = _rock(int(fn[4])+10, 3, .8); o = mesh(fn, np.array(v)*[.5, .42, .34], f, textured('stone-color.jpg', 'stone-normal.jpg', 1.5, .9, '#b08c6c', .95), angle=40)
        else:
            v, f = [], []; r = np.random.default_rng(4)
            for _ in range(46):
                a = r.uniform(0, 6.28); L = r.uniform(.5, 1.0); lean = r.uniform(.15, .75); bx, by = r.normal(0, .13, 2); w = .014; d = np.array([math.cos(a), math.sin(a)]); p = np.array([-d[1], d[0]])*w; b = len(v)
                for i in range(4): t = i/3; c = np.array([bx, by])+d*lean*L*t**1.8; v += [(*(c+p*(1-t*.95)), L*t*(1-.25*lean*t)), (*(c-p*(1-t*.95)), L*t*(1-.25*lean*t))]
                for i in range(3): f.append((b+2*i, b+2*i+1, b+2*i+3, b+2*i+2))
            g = mat('tuft', lambda: (lambda n: (n.p(Base_Color=n.mix(n.add('ObjectInfo').outputs['Random'], srgb('#6f8234'), srgb('#b3a45c')), Roughness=.7, Specular_IOR_Level=.15), n.m)[1])(N('tuft'))); o = mesh(fn, v, f, g)
        MESHC[fn] = o.data; D().objects.remove(o)
    me = MESHC[fn]
    for p in pts:
        o = link(D().objects.new(fn, me)); o.location = p; o.rotation_euler = (rng.uniform(-.1, .1), rng.uniform(-.1, .1), rng.uniform(0, 6.28)); o.scale = (rng.uniform(smin, smax),)*3
def rocks(n, area, h=None, s=(.05, .22), avoid=None):
    for k in range(3):
        pts = []
        for _ in range(n//3):
            x, y = rng.uniform(area[0], area[1]), rng.uniform(area[2], area[3])
            if avoid and avoid((x, y)): continue
            pts.append((x, y, (float(h(np.array([x]), np.array([y]))[0]) if h else 0)-.02))
        scatter_glb(f'rock{k+1}.glb', pts, *s)
def tufts(n, area, h=None, s=(.25, .6), avoid=None, tint='#c8c07a'):
    pts = []
    for _ in range(n):
        x, y = rng.uniform(area[0], area[1]), rng.uniform(area[2], area[3])
        if avoid and avoid((x, y)): continue
        pts.append((x, y, (float(h(np.array([x]), np.array([y]))[0]) if h else 0)-.02))
    scatter_glb('grass.glb', pts, *s, tint=tint)
def cane_field(x0, x1, y0, y1, step=.9, hh=2.7):
    """sugarcane: few clump meshes instanced in rows"""
    st = simple('#7d8a3c', .6, name='canest'); lf = mat('canel', lambda: (lambda n: (n.p(Base_Color=n.ramp(n.noise(.8, 2, .5, n.coord('Object')), .3, .7, srgb('#5f8a2c'), srgb('#a3b04c')), Roughness=.6, Specular_IOR_Level=.2), n.m)[1])(N('cane')))
    cl = []
    for k in range(4):
        v, f = [], []
        for s in range(6):
            bx, by = rng.normal(0, .14, 2); H = hh*rng.uniform(.75, 1.05)
            for q in range(9):
                z = H*(.25+.75*q/8); a = rng.uniform(0, 6.28); L = rng.uniform(.8, 1.3); w = .035; d = np.array([math.cos(a), math.sin(a)]); nrm = np.array([-d[1], d[0]])*w; b = len(v); seg = 5
                for i in range(seg+1):
                    t = i/seg; r = L*t; zz = z+L*(.75*t-.95*t*t)*1.0; ww = (1-t**2)*1.0; px = np.array([bx, by])+d*r*.8; v.append((*(px+nrm*ww), zz)); v.append((*(px-nrm*ww), zz))
                for i in range(seg): f.append((b+2*i, b+2*i+1, b+2*i+3, b+2*i+2))
        o = mesh('cane', v, f, lf); o.hide_render = True; cl.append(o)
    for x in np.arange(x0, x1, step):
        for y in np.arange(y0, y1, step):
            c = cl[rng.integers(4)]; o = link(D().objects.new('c', c.data)); o.location = (x+rng.normal(0, .12), y+rng.normal(0, .12), -.1); o.rotation_euler = (0, 0, rng.uniform(0, 6.28)); o.scale = (1.2, 1.2, rng.uniform(.8, 1.1))
def poles(pts, h=7.5):
    m = textured('plaster-color.jpg', None, 1, .9, '#b9b2a4', .9); w = simple('#18181a', .5); k = simple('#d8d4c8', .3); prev = None
    for (x, y) in pts:
        box('pole', (.20,.24,h), (x, y, h/2), m, None, .02, taper=(.6,.6)); box('arm', (.08,1.6,.10), (x, y, h-.5), w, None, .01); tops = []
        for d in (-.7, 0, .7): cyl('ins', (x, y+d, h-.45), (x, y+d, h-.25), .045, k, None, 10); tops.append((x, y+d, h-.22))
        if prev:
            for a, b in zip(prev, tops): tube('wire', [Vector(a).lerp(Vector(b), t)-Vector((0, 0, math.sin(t*math.pi)*.55)) for t in np.linspace(0, 1, 9)], .010, w, None, 1)
        prev = tops
def house(loc, rot=0, wall='#d98f5a', w=7, d=5, h=3.0, trim='#2f6f8f', roof='tin', lit=False, plinth=True):
    e = empty('house', loc, None, (0,0,rot)); W = textured('plaster-color.jpg', 'plaster-normal.jpg', .5, .9, wall, 1.0, vary=.35); T = textured('metal-normal.jpg', None, 1, .6, '#777', .5) if False else simple('#8f8a84', .45, .6, name='tin', bump=.2); TR = simple(trim, .5); DK = emis('#ffcf87', 2.5) if lit else simple('#15181c', .25)
    box('w', (w,d,h), (0,0,h/2), W, e, .02); 
    if plinth: box('pl', (w+.5,d+.5,.35), (0,0,.12), textured('stone-color.jpg', 'stone-normal.jpg', .8, .9, '#8f8578', .9), e, .02); box('ota', (w*.7,1.5,.30), (0,-d/2-.75,.15), textured('stone-color.jpg', 'stone-normal.jpg', .8, .9, '#8f8578', .9), e, .02)
    box('band', (w+.02,d+.02,.5), (0,0,.55), simple(trim, .8, name='band'), e, .004)
    if roof == 'tin':
        n = 60
        for s in (1, -1):
            v, f = [], []
            for i in range(n+1):
                x = -w/2-.4+(w+.8)*i/n; z = .03*math.cos(i*math.pi); v += [(x, s*(d/2+.7), h-.18+z), (x, 0, h+1.15+z)]
            for i in range(n): f.append((2*i, 2*i+2, 2*i+3, 2*i+1))
            mesh('roof', v, f, mat('rust', lambda: (lambda n: (n.p(Base_Color=n.ramp(n.noise(.9, 6, .7, n.coord('Object')), .42, .68, srgb('#9a9c9c'), srgb('#7a4a30')), Roughness=.55, Metallic=.35), n.m)[1])(N('rust'))), e, True)
        prism('gab', [(-d/2,h),(d/2,h),(0,h+1.1)], -w/2, w/2, W, e, 0, rot=(0,0,math.pi/2))
    else: box('slab', (w+.6,d+.8,.16), (0,-.2,h+.08), textured('plaster-color.jpg', None, .5, .9, '#c9c2b4', .9), e, .01); box('par', (w+.4,.12,.6), (0,-d/2-.4,h+.4), W, e, .01)
    y = -d/2-.01
    box('door', (1.0,.06,2.05), (0,y,1.35), textured('wood-color.jpg', 'wood-normal.jpg', 1.2, .5, '#8a5a34', .8), e, .01)
    for x in (-.56,.56): box('df', (.10,.10,2.2), (x,y,1.40), TR, e, .01)
    box('dt', (1.24,.10,.10), (0,y,2.48), TR, e, .01)
    for x in (-w*.31, w*.31):
        box('win', (1.0,.05,1.0), (x,y,1.65), DK, e, .005)
        for q in np.linspace(-.42, .42, 6): cyl('bar', (x+q,y-.03,1.15), (x+q,y-.03,2.15), .010, TR, e, 6, 0)
        for a in ((1.16,.09,.08,0,.54),(1.16,.09,.08,0,-.54),(.08,.09,1.16,.54,0),(.08,.09,1.16,-.54,0)): box('wf', a[:3], (x+a[3],y,1.65+a[4]), TR, e, .008)
        box('chj', (1.5,.5,.07), (x,y-.22,2.38), W, e, .01)
    return e
def pile(loc, r=2.6, h=1.7, seed=1, m=None, n=70):
    v, f = [], []; m = m or soil_mat(0, 0)
    X, Y = np.meshgrid(np.linspace(-1.15, 1.15, n), np.linspace(-1.15, 1.15, n)); d = np.hypot(X, Y)*(1+.28*(fbm(X*3+9, Y*3, 1, 3, seed)-.5)); Z = h*np.clip(1-d, 0, 1)**.92*1.05 + (fbm(X*r, Y*r, .35, 4, seed)-.5)*.17*np.clip(1.25-d, 0, 1) - .06
    v = np.stack([X*r, Y*r, Z], -1).reshape(-1, 3); 
    for j in range(n-1):
        for i in range(n-1): a = j*n+i; f.append((a, a+1, a+n+1, a+n))
    return mesh('pile', v, f, m, None, True, loc=loc, angle=80)
def clods(parent, n, spread, s=(.02, .08), m=None, z=0):
    m = m or soil_mat(0, 0); base = [mesh('clod', *_rock(k), m) for k in range(3)]
    for b in base: b.hide_render = True
    out = []
    for i in range(n):
        o = link(D().objects.new('cl', base[i % 3].data), parent); o.location = (rng.normal(0, spread[0]), rng.normal(0, spread[1]), z+abs(rng.normal(0, spread[2]))); o.rotation_euler = rng.uniform(0, 6, 3); o.scale = (rng.uniform(*s),)*3; out.append(o)
    return out
def _rock(seed, sub=2, amp=.45):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); r = np.random.default_rng(seed)
    for v in bm.verts: v.co *= 1+amp*(noise.noise(v.co*1.3+Vector((seed*5, 0, 0))))+r.uniform(-.07, .07)*(3-sub)
    v = [tuple(x.co) for x in bm.verts]; f = [tuple(y.index for y in x.verts) for x in bm.faces]; bm.free(); return v, f
def tipper(loc, rot=0, load=True, dust=.6, cab='#e2641c'):
    e = empty('tipper', loc, None, (0,0,rot)); O = dusty(cab, .4, dust, coat=.3, name='tcab', top=2); K = dusty('#161719', .6, dust, coat=0, name='jcbK2'); BD = dusty('#d9a520', .5, dust, coat=.1, name='tbody', top=2.4); G = glass('#9fb5b5', .18); RB = dusty('#141414', .85, 1, coat=0, top=1.6, name='rub'); RIM = dusty('#c9482a', .5, dust, name='trim'); ST = simple('#777777', .4, .9); W = simple('#f4f1e6', .5); R = simple('#b51f17', .4)
    box('fr', (7.4,.9,.28), (0,0,.95), K, e, .02)
    for x in (2.75, -1.25, -2.55):
        for s in (1, -1): jcb.tyre('tw', .52, .30 if x > 0 else .52, .29, 26, e, (x, s*(1.02 if x > 0 else .92), .52), RB, RIM, ST, False, s)
        cyl('ax', (x,-.9,.52), (x,.9,.52), .09, K, e)
    prism('cab', [(2.05,.95),(3.72,.95),(3.80,1.25),(3.78,1.85),(3.55,2.85),(3.45,2.95),(2.05,2.95)], -1.15, 1.15, O, e, .07, seg=3); prism('ws', [(3.80,1.92),(3.565,2.80),(3.585,2.80),(3.82,1.92)], -1.0, 1.0, simple('#1b2529', .05, coat=1), e, .02)
    for s in (1, -1): prism('sw', [(2.45,1.95),(3.55,1.95),(3.40,2.70),(2.45,2.70)], s*1.145, s*1.16, simple('#1b2529', .05, coat=1), e, .01); box('hl', (.06,.36,.20), (3.80,s*.85,1.22), simple('#eef2f4', .08, coat=1), e, .02); box('mir', (.06,.2,.42), (3.75,s*1.38,2.2), K, e, .02); tube('mt', [(3.6,s*1.1,2.5),(3.72,s*1.38,2.42)], .015, K, e); box('fend', (1.25,.42,.10), (2.75,s*1.02,1.12), K, e, .03)
    box('gr', (.05,1.5,.42), (3.81,0,1.52), K, e, .02); box('bp', (.24,2.35,.34), (3.80,0,.82), K, e, .04); box('visor', (.35,2.1,.05), (3.66,0,2.93), W, e, .02, rot=(0,.2,0)); label('ॐ साई', .24, (3.845,0,1.76), (math.pi/2,0,math.pi/2), '#f4f1e6', e)
    for i in range(9): box('strp', (.012,.13,.13), (3.925,-1.05+i*.262,.82), R if i % 2 else W, e, .004)
    b = empty('bed', (-3.35,0,1.12), e); 
    box('bf', (5.2,2.4,.10), (2.6,0,.06), BD, b, .02)
    for s in (1, -1):
        box('bs', (5.2,.07,1.15), (2.6,s*1.2,.65), BD, b, .012)
        for i in range(8): box('br', (.09,.07,1.15), (.12+i*.71,s*1.255,.65), BD, b, .012)
        box('bt', (5.25,.13,.10), (2.6,s*1.22,1.24), BD, b, .02)
    box('bh', (.07,2.4,1.45), (5.2,0,.80), BD, b, .012); box('btg', (.07,2.4,1.10), (0,0,.62), BD, b, .012); text('HORN OK PLEASE', .20, (-.04,0,.80), (math.pi/2,0,-math.pi/2), R, b, fn='Poppins-Bold.ttf'); label('जय महाराष्ट्र', .24, (-.045,0,.40), (math.pi/2,0,-math.pi/2), '#1c3f8f', b)
    for s in (1,-1): box('tl', (.03,.22,.10), (-3.42+.02,s*.95,.86), simple('#b50d0d', .2, emit='#ff1500', es=.4), e, .01)
    if load:
        p = pile((2.6,0,.55), 1.0, .85, 4, n=60); p.parent = b; p.scale = (2.45,1.12,1)
    bake(e); return e, b
# ------------------------------------------------------------------ money + props
def note_tex():
    """generic ₹500 look (no portrait or emblem: not a facsimile of real currency)"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    p = os.path.join(AS, 'tex', 'note.png')
    if not os.path.exists(p):
        W, H = 1024, 460; r = np.random.default_rng(3); y, x = np.mgrid[0:H, 0:W]; base = np.stack([206+10*np.sin(x/90), 214+8*np.sin(y/50+x/200), 192+8*np.sin(x/60-y/70)], -1); g = (np.sin((x+40*np.sin(y/23))/5.0)*4)[..., None]; im = Image.fromarray(np.clip(base+g+r.normal(0, 3, (H, W, 1)), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        F = lambda s, w='Poppins-Black.ttf': ImageFont.truetype(os.path.join(AS, 'fonts', w) if w.startswith('Anek') else os.path.join(FONTS, w), s)
        d.rectangle([14, 14, W-15, H-15], outline=(96, 104, 92), width=5); d.rectangle([26, 26, W-27, H-27], outline=(130, 136, 124), width=2)
        for k in range(26): d.ellipse([420-k*7, 230-k*7, 420+k*7, 230+k*7], outline=(140, 148, 134), width=1)
        d.ellipse([330, 140, 510, 320], fill=(150, 156, 142), outline=(90, 98, 86), width=4); d.text((420, 232), '₹', font=F(120, 'Anek-700.ttf'), fill=(74, 84, 72), anchor='mm')
        d.text((760, 330), '₹500', font=F(120, 'Poppins-Bold.ttf'), fill=(58, 92, 70), anchor='mm'); d.text((130, 90), '500', font=F(64), fill=(70, 80, 70), anchor='mm'); d.text((880, 80), '५००', font=F(70, 'Anek-700.ttf'), fill=(70, 80, 70), anchor='mm')
        d.rectangle([600, 26, 616, H-27], fill=(60, 120, 88)); d.rectangle([200, 60, 206, H-60], fill=(120, 126, 114)); im.save(p)
    return p
def bundle_mesh(th=.022):
    k = ('bundle', th)
    if k in MESHC and MESHC[k].name in D().meshes: return MESHC[k]
    n = N('noteside'); v = n.coord('Object'); s = n.add('SeparateXYZ'); n.set(s.inputs[0], v); w = n.add('TexWave', wave_type='BANDS', bands_direction='Z'); w.inputs['Scale'].default_value = 420; w.inputs['Distortion'].default_value = 1.5; n.p(Base_Color=n.mix(w.outputs[1], srgb('#c9c8b8'), srgb('#7f8274')), Roughness=.9)
    nt = N('note'); t = nt.tex(note_tex(), nt.coord('UV')); nt.p(Base_Color=t.outputs[0], Roughness=.75)
    bd = simple('#e8e2d0', .7, name='band'); L, W = .150, .066; r = np.random.default_rng(8); vs, fs, uv, mi = [], [], [], []
    lay = 7
    for i in range(lay):
        z0, z1 = th*i/lay, th*(i+1)/lay; j = r.uniform(-.0012, .0012, 2); b = len(vs); a = [(-L/2,-W/2),(L/2,-W/2),(L/2,W/2),(-L/2,W/2)]
        vs += [(x+j[0], y+j[1], z0) for x, y in a]+[(x+j[0], y+j[1], z1) for x, y in a]
        for q in range(4): fs.append((b+q, b+(q+1) % 4, b+4+(q+1) % 4, b+4+q)); uv += [(0,0)]*4; mi.append(1)
        fs.append((b+4, b+5, b+6, b+7)); uv += [(0,0),(1,0),(1,1),(0,1)]; mi.append(0)
    b = len(vs); g = .0006; a = [(-.016,-W/2-g),(.016,-W/2-g),(.016,W/2+g),(-.016,W/2+g)]; vs += [(x,y,-g) for x, y in a]+[(x,y,th+g) for x, y in a]
    for q in [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]: fs.append(tuple(b+i for i in q)); uv += [(0,0)]*4; mi.append(2)
    me = D().meshes.new('bundle'); me.from_pydata(vs, [], fs); me.uv_layers.new().data.foreach_set('uv', np.array(uv, np.float32).ravel())
    for m in (nt.m, n.m, bd): me.materials.append(m)
    me.polygons.foreach_set('material_index', mi); me.update(); MESHC[k] = me; return me
def bundle(loc, rot=0, parent=None, s=1.0, tilt=(0,0)):
    o = link(D().objects.new('bundle', bundle_mesh()), parent); o.location = loc; o.rotation_euler = (*tilt, rot); o.scale = (s,)*3; return o
def note_sheet(parent=None, curl=.25):
    """single curved note"""
    n = 12; L, W = .150, .066; v, f, uv = [], [], []
    for i in range(n+1):
        t = i/n; x = (t-.5)*L; z = curl*L*(t-.5)**2*2+.004*math.sin(t*9)
        v += [(x, -W/2, z), (x, W/2, z)]
    for i in range(n): f.append((2*i, 2*i+2, 2*i+3, 2*i+1)); uv += [(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)]
    bundle_mesh(); m = bundle_mesh().materials[0]; return mesh('note', v, f, m, parent, True, uv=uv)
def stack(loc, n, cols=(1, 1), rot=0, parent=None, s=1.0):
    """n bundles piled in columns; returns list bottom->top"""
    out = []; e = empty('stack', loc, parent, (0,0,rot)); r = np.random.default_rng(int(abs(loc[0]*100)+n)); k = cols[0]*cols[1]
    for i in range(n):
        c = i % k; lv = i//k; x = (c % cols[0]-(cols[0]-1)/2)*.158*s; y = (c//cols[0]-(cols[1]-1)/2)*.073*s
        out.append(bundle((x+r.normal(0, .0016), y+r.normal(0, .0016), lv*.0228*s), r.normal(0, .025), e, s))
    return out
def table(w=1.6, d=.9, h=.0, parent=None, tint='#a9713f'):
    """old wooden table, top surface at z=h"""
    m = textured('wood-color.jpg', 'wood-normal.jpg', 1.3, .42, tint, .45, vary=.18); e = empty('table', (0,0,h), parent)
    for i in range(5): box('pl', (w,d/5-.004,.035), (0,-d/2+d/10+i*d/5,-.0175), m, e, .004)
    for x in (-w/2+.06, w/2-.06):
        for y in (-d/2+.06, d/2-.06): box('leg', (.06,.06,.75), (x,y,-.41), m, e, .006)
    box('ap', (w-.1,.02,.10), (0,-d/2+.05,-.085), m, e, .003); return e
def fuel_can(loc, rot=0, parent=None):
    e = empty('can', loc, parent, (0,0,rot)); m = mat('canm', lambda: (lambda n: (n.p(Base_Color=srgb('#e8e4d4'), Roughness=.35, Transmission_Weight=.0, Subsurface_Weight=.0), n.m)[1])(N('canm')))
    box('b', (.20,.13,.26), (0,0,.13), m, e, .028, seg=4); box('n', (.10,.10,.03), (-.03,0,.27), m, e, .012); cyl('cap', (.055,0,.265), (.055,0,.312), .024, simple('#c4281c', .4), e, 20, .004); tube('h', [(-.085,0,.262),(-.075,0,.318),(-.01,0,.322),(.01,0,.266)], .012, m, e, 4)
    fu = mat('dies', lambda: (lambda n: (n.p(Base_Color=srgb('#d9962a'), Roughness=.2), n.m)[1])(N('dies'))); return e
def pump(loc, rot=0, lines=('0.00', '0.00'), price='98.00'):
    """fuel dispenser; returns (empty, list of display text objects)"""
    e = empty('pump', loc, None, (0,0,rot)); W = simple('#f3f1ea', .3, coat=.5, name='pw'); R = simple('#d2271e', .3, coat=.5, name='pr'); B = simple('#123a7a', .3, coat=.5, name='pb'); K = simple('#0a0b0c', .25, name='pk'); LED = emis('#ff5a1a', 5)
    box('base', (.95,.62,.12), (0,0,.06), simple('#55585a', .7), e, .01); box('body', (.86,.52,1.10), (0,0,.67), W, e, .03, seg=3); box('mid', (.88,.54,.10), (0,0,1.25), B, e, .01); box('head', (.92,.50,.62), (0,0,1.60), W, e, .03, seg=3); box('top', (.98,.56,.16), (0,0,1.98), R, e, .03, seg=3)
    label('डिझेल', .092, (0,-.284,1.972), (math.pi/2,0,0), '#ffffff', e, emit=.6)
    box('disp', (.76,.02,.46), (0,-.252,1.60), K, e, .008); tx = []
    lab = simple('#d9dde0', .5, emit='#d9dde0', es=.5)
    for i, (nm, val, un) in enumerate((('रक्कम', lines[0], '₹'), ('लिटर', lines[1], 'L'), ('दर', price, '₹/L'))):
        z = 1.755-i*.15; label(nm, .05, (-.35,-.265,z), (math.pi/2,0,0), '#d9dde0', e, align='LEFT', emit=.6); t = text(val, .112 if i < 2 else .075, (.25,-.265,z), (math.pi/2,0,0), LED, e, fn=SEG7, align='RIGHT'); tx.append(t); label(un, .046, (.27,-.265,z-.02), (math.pi/2,0,0), '#d9dde0', e, align='LEFT', emit=.6)
    for s in (1,-1): box('hol', (.05,.16,.24), (s*.45,-.05,1.12), K, e, .01)
    return e, tx
SEG7 = 'JetBrainsMono-ExtraBold.ttf'
def nozzle(parent, loc=(0,0,0), rot=(0,0,0)):
    e = empty('noz', loc, parent, rot); K = simple('#111315', .4); G = simple('#1f7a3a', .4); S = simple('#c9ccd0', .2, 1.0)
    cyl('sp', (0,0,0), (0,0,-.17), .011, S, e, 16); box('gun', (.05,.045,.12), (0,0,.05), G, e, .012); tube('grip', [(0,0,.09),(.06,0,.15),(.16,0,.17)], .020, K, e, 4); tube('grd', [(.02,0,.03),(.09,0,.06),(.13,0,.13)], .006, S, e, 3); return e

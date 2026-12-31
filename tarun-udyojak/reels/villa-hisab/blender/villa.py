"""The full-size Mulshi pool villa of the villa-hisab reel: modern 3BHK, pool with refracting water and moving caustics, deck, garden, palms, dam backwater and Sahyadri ridges.
Real metres, ground z=0, front of the house faces -y (towards the camera). Shares the library of the earlier Cycles reels."""
import sys, os
_VB = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(_VB+'/../../petrol-pump/blender'))
import pprops; from pprops import *
HERE = _VB; UI = os.path.abspath(_VB+'/../ui'); os.makedirs(UI, exist_ok=True)
AP = _VB+'/assets/pbr/'
# photo skies (Poly Haven, CC0) with one warm lamp where the photo's sun stood
SUN = dict(kind='day', elev=30, az=222, power=9.0, col='#ffd29c', gain=1.0)
WARM = dict(kind='day', elev=17, az=228, power=7.0, col='#ffc48c', gain=1.0)
DUSK = dict(kind='dusk', elev=6, az=300, power=.9, col='#ff9a70', gain=1.0)
HOT = dict(kind='hot', elev=52, az=208, power=8.6, col='#fff0d6', gain=1.0)
HORIZON = {}
def sky(kind='day', elev=25, az=222, power=7, col='#ffd9ae', gain=1.0, sun=True):
    w = D().worlds.new('w'); C.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground'); en = nt.nodes.new('ShaderNodeTexEnvironment'); im = D().images.load(AP+f'sky_{kind}.exr', check_existing=True); en.image = im
    nt.links.new(en.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = gain; nt.links.new(bg.outputs[0], o.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 512
    if kind not in HORIZON: import OpenImageIO as oi; q = oi.ImageInput.open(AP+f'sky_{kind}.exr'); a = q.read_image(0, 0, 0, 3, oi.FLOAT).reshape(q.spec().height, q.spec().width, 3); q.close(); h, wd = a.shape[:2]; HORIZON[kind] = np.median(a[int(h*.475):int(h*.497), int(wd*.17):int(wd*.33)].reshape(-1, 3), 0)*gain*np.array([.80,.95,1.12])   # u=.25 looks along +y; a touch bluer, like real distance haze
    global HAZE; HAZE = HORIZON[kind]
    if sun: l = D().lights.new('sun', 'SUN'); l.energy = power; l.angle = math.radians(.9); l.color = srgb(col)[:3]; so = link(D().objects.new('sun', l)); e, a = math.radians(elev), math.radians(az); so.rotation_euler = Vector((math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler()
def pbr(fn, s=1.0, rough=.8, nstr=.8, proj='BOX', mul=None, splash=False, var=0, coat=0):
    """photo material: colour map (its own dirt and tone changes), normal map, roughness that follows the colour, optional splash dirt near the ground"""
    def f():
        n = N('pbr_'+fn); v = n.coord('Object', s); c = n.tex(AP+fn+'.jpg', v, True, proj).outputs[0]; bw = n.add('RGBToBW'); n.set(bw.inputs[0], c)
        if var: c2 = n.tex(AP+fn+'.jpg', n.coord('Object', s*.13, (0,0,.7)), True, proj); b2 = n.add('RGBToBW'); n.set(b2.inputs[0], c2.outputs[0]); c = n.mix(var, c, n.ramp(b2.outputs[0], .05, .40, srgb('#8f8f8f'), srgb('#ffffff')), 'MULTIPLY')   # the same photo, 8 times larger, breaks up the tiling
        if mul: c = n.mix(1.0, c, srgb(mul), 'MULTIPLY')
        if splash: g = n.add('NewGeometry'); q = n.add('SeparateXYZ'); n.set(q.inputs[0], g.outputs['Position']); c = n.mix(n.math('MULTIPLY', n.math('SUBTRACT', 1.0, n.math('MINIMUM', n.math('MULTIPLY', n.math('ABSOLUTE', q.outputs[2]), 1.5), 1.0)), .34), c, srgb('#7a5a3e'))
        n.p(Base_Color=c, Roughness=n.math('SUBTRACT', rough+.16, n.math('MULTIPLY', bw.outputs[0], .34), True), Coat_Weight=coat, Specular_IOR_Level=.4)
        if nstr and os.path.exists(AP+fn+'_n.jpg'): n.p(Normal=n.nmap(n.tex(AP+fn+'_n.jpg', v, False, proj).outputs[0], nstr))
        return n.m
    return mat(('pbr', fn, s, rough, nstr, proj, mul, splash, var, coat), f)
TEAL, CORAL, YELO, PINK, LIME = '#12989c', '#ee5640', '#f6b425', '#dc2a78', '#7cb03e'
def TILE(col='#f4f2ea', gr='', s=(1,1), rough=.45, vert=True):
    if col in ('#cdb48f', '#d9cbb0'): return pbr('pavers', .42, .85)
    return pbr('deck', .26, max(.42, rough), .7)
WHITE = lambda: pbr('plaster', .30, .85, .35, splash=True)
TEAK = lambda t='#b9713a', r=.42, s=1.1: pbr('walnut', .9, .42, 0, mul=None) if t in ('#8a4f28', '#8a4522') else pbr('teak', .9, .46, 0) if t == '#c98545' else pbr('soffit', .55, .50, .5)
CLAD = lambda: pbr('stack', .42, .9, 1.0)
FRM = lambda: simple('#22252a', .35, .5, name='alu')
LAWN = lambda: pbr('lawn', .13, .92, .7, 'FLAT', var=.75)
# ------------------------------------------------------------------ water
def _drive(sock, sp):
    """socket value follows the frame, so ripples keep moving"""
    d = sock.driver_add('default_value').driver; d.type = 'SCRIPTED'; d.expression = f'frame*{sp}'
def water(tint='#bfe9e4', amp=1.0, sp=.012, sc=1.0):
    """refracting surface with fresnel reflection; shadow rays pass, so the sun still lights the pool floor"""
    def f():
        n = N('water'); n.n.remove(n.b); v = n.coord('Object'); h = None
        for s, a, w in ((1.1*sc, 1.0, sp), (3.2*sc, .42, sp*1.9), (8.5*sc, .16, sp*3)):
            t = n.add('TexNoise', noise_dimensions='4D'); t.inputs['Scale'].default_value = s; t.inputs['Detail'].default_value = 1.5; n.set(t.inputs['Vector'], v); _drive(t.inputs['W'], w); q = n.math('MULTIPLY', t.outputs[0], a); h = q if h is None else n.math('ADD', h, q)
        b = n.add('Bump'); b.inputs['Strength'].default_value = .55*amp; b.inputs['Distance'].default_value = .085; n.set(b.inputs['Height'], h)
        rf = n.add('BsdfRefraction'); rf.inputs['Color'].default_value = srgb(tint); rf.inputs['Roughness'].default_value = .0; rf.inputs['IOR'].default_value = 1.18; n.set(rf.inputs['Normal'], b.outputs[0])
        gl = n.add('BsdfGlossy'); gl.inputs['Roughness'].default_value = .02; n.set(gl.inputs['Normal'], b.outputs[0]); fr = n.add('Fresnel'); fr.inputs['IOR'].default_value = 1.33; n.set(fr.inputs['Normal'], b.outputs[0])
        m = n.add('MixShader'); n.set(m.inputs[0], n.math('MULTIPLY', fr.outputs[0], .85)); n.l.new(rf.outputs[0], m.inputs[1]); n.l.new(gl.outputs[0], m.inputs[2])
        lp = n.add('LightPath'); tr = n.add('BsdfTransparent'); tr.inputs[0].default_value = srgb('#c4f4f2'); m2 = n.add('MixShader'); n.set(m2.inputs[0], n.math('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray'])); n.l.new(m.outputs[0], m2.inputs[1]); n.l.new(tr.outputs[0], m2.inputs[2]); n.l.new(m2.outputs[0], n.out.inputs[0]); return n.m
    return mat(('water', tint, amp, sp, sc), f)
def pooltile(night=False, empty_=False):
    """blue mosaic with a moving web of caustic light"""
    def f():
        n = N('ptile'); v = n.coord('Object'); q = n.add('SeparateXYZ'); n.set(q.inputs[0], v); j = None
        for a in (q.outputs[0], q.outputs[1], q.outputs[2]): g = n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', n.math('MULTIPLY', n.math('ADD', a, 50.003), 5.0)), .5)); l = n.ramp(g, .468, .488); j = l if j is None else n.math('MAXIMUM', j, l)
        wn = n.add('TexWhiteNoise'); s = n.add('VectorMath', operation='SNAP'); n.set(s.inputs[0], v); s.inputs[1].default_value = (.2,.2,.2); n.set(wn.inputs[0], s.outputs[0]); c = n.mix(wn.outputs[0], srgb('#1f8fa6'), srgb('#4fb8c4')); c = n.mix(n.math('MULTIPLY', j, .55), c, srgb('#c9f2f0')); n.p(Base_Color=c, Roughness=.25)
        if not empty_:
            x = None
            for sc, vx, vy, rz in ((.31, .0009, .0006, 0), (.26, -.0007, .0007, .9)):   # two small maps drift over each other; the darker of the two is the moving light web
                mp = n.add('Mapping'); u = n.add('CombineXYZ'); n.set(u.inputs[0], n.math('ADD', q.outputs[0], n.math('MULTIPLY', q.outputs[2], .6))); n.set(u.inputs[1], n.math('ADD', q.outputs[1], n.math('MULTIPLY', q.outputs[2], .5))); n.set(mp.inputs[0], u.outputs[0]); mp.inputs['Scale'].default_value = (sc,)*3; mp.inputs['Rotation'].default_value = (0,0,rz)
                for ax, sp in ((0, vx), (1, vy)): d = mp.inputs['Location'].driver_add('default_value', ax).driver; d.type = 'SCRIPTED'; d.expression = f'frame*{sp}'
                k = n.tex(AP+'caustic.png', mp.outputs[0], False).outputs[0]; x = k if x is None else n.math('MINIMUM', x, k)
            n.p(Emission_Color=srgb('#d6fbf4'), Emission_Strength=n.math('ADD', n.math('MULTIPLY', x, 1.5 if not night else .8), .02 if not night else .50))
        return n.m
    return mat(('ptile', night, empty_), f)
# pool: inner x -5..5, y -4.2..2.0, shallow ledge on the left
PX0, PX1, PY0, PY1, PZ = -5.0, 5.0, -4.2, 2.0, -.10
def pool(night=False, lvl=PZ, amp=1.0, wet=True):
    T = pooltile(night, not wet); D_ = 1.35; plane('pf', PX0, PX1, PY0, PY1, -D_, T)
    for a, b in (((PX0,PY0),(PX1,PY0)),((PX1,PY0),(PX1,PY1)),((PX1,PY1),(PX0,PY1)),((PX0,PY1),(PX0,PY0))): mesh('pw', [(*a,-D_),(*b,-D_),(*b,.0),(*a,.0)], [(0,1,2,3)], T, smooth=False)
    box('ldg', (1.7,PY1-PY0,.95), (PX0+.85,(PY0+PY1)/2,-D_+.475), T, None, 0); [box('stp', (.40,2.0,.30), (PX0+1.9+i*.40,(PY0+PY1)/2+1.4,-D_+.60-i*.26), T, None, 0) for i in range(3)]
    if wet: plane('water', PX0, PX1, PY0, PY1, lvl, water(amp=amp))
    C_ = TILE('#efe6d4', '#cbbfa8', (1.6,1.6), .45, False); w = .42   # coping
    for x0, x1, y0, y1 in ((PX0-w,PX1+w,PY0-w,PY0),(PX0-w,PX1+w,PY1,PY1+w),(PX0-w,PX0,PY0,PY1),(PX1,PX1+w,PY0,PY1)): box('cop', (x1-x0,y1-y0,.09), ((x0+x1)/2,(y0+y1)/2,.0), C_, None, .015)
    if night: [light('AREA', (x,PY0+.4 if q else PY1-.4,-.75), 26, '#55f0ff', .6, (x,-1.1,-1.0)) for q in (0,1) for x in (-3,0,3)]
# ------------------------------------------------------------------ garden
def palm(loc, h=5.0, seed=0, s=1.0, rot=None):
    """coconut palm: scanned bark on a leaning trunk, drooping folded fronds cut out by alpha, a few dry ones hanging"""
    k = ('palmcrown', seed % 3)
    if k not in MESHC or MESHC[k].name not in D().meshes:
        r = np.random.default_rng(seed % 3+11); V, F_, U, M_ = [], [], [], []; nf = 24
        for i in range(nf):
            dry = i >= nf-3; az = 2.39996*i+r.uniform(-.2,.2); up = 1.25-1.25*(i/nf)**.8 if not dry else -.75; L = r.uniform(2.3,2.8)*(1 if not dry else .8); n = 10; p = Vector((0,0,.05)); d = up; P_ = [p.copy()]
            for q in range(n): d -= (.10+.17*(q/n))*(1.0 if not dry else .35); p = p+Vector((math.cos(az)*math.cos(d), math.sin(az)*math.cos(d), math.sin(d)))*(L/n); P_.append(p.copy())
            sd = Vector((-math.sin(az), math.cos(az), 0)); tw = r.uniform(-.35,.35); K = len(V); W = .60 if not dry else .34
            for q, p in enumerate(P_):
                t = (P_[min(n, q+1)]-P_[max(0, q-1)]).normalized(); nm = sd.cross(t).normalized(); a = sd*math.cos(tw*q/n)+nm*math.sin(tw*q/n); b = t.cross(a).normalized()
                for x in (-1, 0, 1): V.append(p+a*(x*W*.92)+(b*(-.20) if x and b.z > 0 else b*(.20) if x else Vector((0,0,0)))); 
            for q in range(n):
                for x in (0, 1): A = K+q*3+x; F_.append((A, A+1, A+4, A+3)); U += [(x*.5, 1-q/n) if False else (x*.5, q/n), (x*.5+.5, q/n), (x*.5+.5, (q+1)/n), (x*.5, (q+1)/n)]; M_.append(1 if dry else 0)
        me = D().meshes.new('palmc'); me.from_pydata([tuple(v) for v in V], [], F_); me.uv_layers.new().data.foreach_set('uv', np.array(U, np.float32).ravel())
        def f(col, hv):
            n = N('frond'+col); t = n.tex(AP+'frond.png', n.coord('UV')); hs = n.add('HueSaturation'); n.set(hs.inputs['Color'], t.outputs[0]); oi = n.add('ObjectInfo'); n.set(hs.inputs['Hue'], n.math('ADD', .485, n.math('MULTIPLY', oi.outputs['Random'], .03))); hs.inputs['Value'].default_value = hv; c = n.mix(1.0, hs.outputs[0], srgb(col), 'MULTIPLY'); n.p(Base_Color=c, Roughness=.46, Specular_IOR_Level=.35)
            tr = n.add('BsdfTranslucent'); n.set(tr.inputs[0], c); mx = n.add('MixShader'); mx.inputs[0].default_value = .28; n.l.new(n.b.outputs[0], mx.inputs[1]); n.l.new(tr.outputs[0], mx.inputs[2]); tp = n.add('BsdfTransparent'); m2 = n.add('MixShader'); n.set(m2.inputs[0], n.math('GREATER_THAN', t.outputs[1], .5)); n.l.new(tp.outputs[0], m2.inputs[1]); n.l.new(mx.outputs[0], m2.inputs[2]); n.l.new(m2.outputs[0], n.out.inputs[0]); return n.m
        me.materials.append(mat(('frondA',), lambda: f('#ffffff', 1.05))); me.materials.append(mat(('frondB',), lambda: f('#c99a62', 1.1))); me.polygons.foreach_set('material_index', M_); me.polygons.foreach_set('use_smooth', [True]*len(F_)); MESHC[k] = me
    r = np.random.default_rng(seed); lean = r.uniform(.10,.30); a = r.uniform(0, 6.28) if rot is None else rot; x, y, z = loc; TR = pbr('bark', .9, .95, .8, 'FLAT') if False else pbr('bark', 1.0, .95, .9)
    pts = [(x+lean*h*u*u*math.cos(a), y+lean*h*u*u*math.sin(a), z+h*u) for u in np.linspace(0,1,9)]; rad = lambda u: (.18-.075*u**.6+.10*math.exp(-u*22))*s
    tube_('ptr', pts, [rad(u) for u in np.linspace(0,1,9)], TR); o = link(D().objects.new('palmc', MESHC[k])); o.location = pts[-1]; o.scale = (s,)*3; o.rotation_euler = (0,0,r.uniform(0,6.28)); nut = simple('#7d8436', .5, name='nut')
    [ell('nt', (pts[-1][0]+.19*s*math.cos(q*1.3),pts[-1][1]+.19*s*math.sin(q*1.3),pts[-1][2]-.13*s), (.095*s,.095*s,.12*s), nut, None, 14) for q in range(5)]; return o
def tube_(name, pts, rad, m, n=16):
    V, F_ = [], []
    for p, r in zip(pts, rad): V += [(p[0]+r*math.cos(2*PI*i/n), p[1]+r*math.sin(2*PI*i/n), p[2]) for i in range(n)]
    F_ = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(pts)-1) for i in range(n)]; return mesh(name, V, F_, m, None, True, 0, angle=180)
PLANTS = {}
def plant(name, loc, h, rot=None, seed=0, hsv=None):
    """scanned plant from assets/plants.blend, instanced"""
    if name not in PLANTS or PLANTS[name][0].name not in D().meshes:
        with D().libraries.load(_VB+'/assets/plants.blend') as (src, dst): dst.meshes = [n for n in src.meshes if n == 'pl_'+name]
        me = dst.meshes[0]; co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', co); PLANTS[name] = (me, float(co.reshape(-1, 3)[:, 2].max()))
        for m in me.materials:
            q = m.node_tree.nodes.get('HS')
            if q and 'jacaranda' in name: q.inputs['Saturation'].default_value = .82; q.inputs['Value'].default_value = 1.15
            if q and name.startswith(('searsia', 'shrub')): q.inputs['Saturation'].default_value = .85; q.inputs['Value'].default_value = 1.25
    me, H_ = PLANTS[name]; r = np.random.default_rng(int(abs(loc[0]*37+loc[1]*91))+seed); o = link(D().objects.new('plant', me)); s = h/H_; o.location = loc; o.rotation_euler = (0,0,r.uniform(0,6.28) if rot is None else rot); o.scale = (s*r.uniform(.92,1.1),s*r.uniform(.92,1.1),s); return o
def tree(kind, loc, h=7, rot=None):
    if kind.startswith('bush'): i = int(abs(loc[0]*7+loc[1]*13)) % 5; return plant(('searsia_lucida_0','searsia_lucida_1','shrub_02_1','searsia_lucida_2','shrub_02_0')[i], loc, h*1.15, rot)
    return plant('jacaranda_tree_0', loc, h*.95, rot)
def bougain(loc, s=1.0, col=PINK, seed=0, droop=False):
    col = {PINK: '#b52a6c', '#ff8a1f': '#cf7a35'}.get(col, col)
    """flowering shrub: leaf ball under a cloud of paper bracts"""
    k = ('boug', col, seed % 2)
    if k not in MESHC or MESHC[k].name not in D().meshes:
        r = np.random.default_rng(seed % 2+4); V, F_, M_ = [], [], []
        for i in range(2600):
            d = r.normal(size=3); d /= np.linalg.norm(d); d[2] = abs(d[2])*1.0-.10; R = (.80+.22*r.random())*(1+.16*math.sin(d[0]*7+1)*math.cos(d[1]*6)); p = Vector(d*R); a = Vector(r.normal(size=3)).normalized(); b = p.cross(a).normalized() if p.cross(a).length > .01 else Vector((1,0,0)); a = (b.cross(p).normalized()*.7+a*.5).normalized(); fl = r.random() < .40; q = r.uniform(.024,.044) if fl else r.uniform(.04,.07); K = len(V); V += [p-a*q, p+b*q*.8, p+a*q, p-b*q*.8]; F_.append((K,K+1,K+2,K+3)); M_.append(0 if fl else 1)
        me = D().meshes.new('boug'); me.from_pydata([tuple(v) for v in V], [], F_); L1 = simple(col, .6, name='br'+col); L2 = simple('#4f6b30', .6, name='bleafy'); me.materials.append(L1); me.materials.append(L2); me.polygons.foreach_set('material_index', M_); MESHC[k] = me
    e = empty('bg_', loc); e.scale = (s,s,s); link(D().objects.new('boug', MESHC[k]), e); ell('core', (0,0,.05), (.74,.74,.66), simple('#2f5f22', .9, name='bcore'), e, 20); return e
def hedge(x0, x1, y, h=.8, n=None):
    for i, x in enumerate(np.arange(x0, x1, .62)): tree(('bush1','bush2')[i % 2], (x,y,0), h*(.9+.2*((i*7) % 3)/2))
def lounger(loc, rot=0, col=YELO, towel=None):
    def b(e):
        W = TEAK('#c98545'); [box('rl', (.07,1.95,.07), (s*.31,0,.27), W, e, .012) for s in (-1,1)]; [box('lg', (.06,.06,.27), (s*.31,y,.135), W, e, .008) for s in (-1,1) for y in (-.8,.75)]; [box('sl', (.60,.075,.02), (0,-.92+i*.105,.305), W, e, .004) for i in range(12)]
        M = simple(col, .85, name='cush'+col, bump=.25); box('cu', (.62,1.25,.10), (0,-.33,.37), M, e, .045, seg=4); box('cb', (.62,.80,.10), (0,.60,.57), M, e, .045, rot=(.62,0,0), seg=4); box('pl', (.42,.20,.10), (0,.80,.78), simple('#ffffff', .85, name='pilw'), e, .045, rot=(.62,0,0), seg=4)
        if towel: box('tw', (.34,.46,.05), (0,-.62,.445), simple(towel, .95, name='twl'+towel, bump=.6), e, .02, seg=3)
    return place_(('lng', col, towel), b, loc, rot)
def place_(k, build, loc=(0,0,0), rot=0, parent=None, s=1.0):
    if k not in MESHC or any(m.name not in D().meshes for _, m, _ in MESHC[k]):
        e = empty('tmp'); build(e); C.view_layer.update(); dg = C.evaluated_depsgraph_get(); L = []
        for o in list(e.children_recursive):
            if o.type in ('MESH','CURVE','FONT'): L.append((o.name, D().meshes.new_from_object(o.evaluated_get(dg)), o.matrix_world.copy()))
        for o in list(e.children_recursive)+[e]: D().objects.remove(o, do_unlink=True)
        MESHC[k] = L
    e = empty('pl', loc, parent, rot if hasattr(rot, '__len__') else (0,0,rot)); e.scale = (s,)*3
    for nm, me, mw in MESHC[k]: o = link(D().objects.new(nm, me), e); o.matrix_local = mw
    return e
def umbrella(loc, col=CORAL, r=1.45, h=2.45, open_=1.0):
    e = empty('umb', loc); W = TEAK('#c98545'); cyl('p', (0,0,0), (0,0,h+.12), .028, W, e, 14); revolve('bs', [(.001,0),(.26,0),(.26,.06),(.05,.10),(.001,.10)], simple('#d8d2c4', .8, name='ubase'), e, 28, axis='Z'); n = 8; V, F_, M_ = [], [], []; rr = r*open_
    for i in range(n):
        a0, a1 = 2*PI*i/n, 2*PI*(i+1)/n
        for q in range(4): K = len(V); u0, u1 = q/4, (q+1)/4; zz = lambda u: h+.10-(.52+1.0*(1-open_))*u**1.35; V += [(rr*u0*math.cos(a0),rr*u0*math.sin(a0),zz(u0)),(rr*u1*math.cos(a0),rr*u1*math.sin(a0),zz(u1)),(rr*u1*math.cos(a1),rr*u1*math.sin(a1),zz(u1)),(rr*u0*math.cos(a1),rr*u0*math.sin(a1),zz(u0))]; F_.append((K,K+1,K+2,K+3)); M_.append(i % 2)
        K = len(V); z1 = zz(1); V += [(rr*math.cos(a0),rr*math.sin(a0),z1),(rr*math.cos(a1),rr*math.sin(a1),z1),(rr*1.005*math.cos(a1),rr*1.005*math.sin(a1),z1-.14),(rr*1.005*math.cos(a0),rr*1.005*math.sin(a0),z1-.14)]; F_.append((K,K+1,K+2,K+3)); M_.append(i % 2)
    def cloth(c): return mat(('uc', c), lambda: (lambda n: (lambda t, m: (n.p(Base_Color=srgb(c), Roughness=.85), n.set(t.inputs[0], srgb(c)), setattr(m.inputs[0], 'default_value', .35), n.l.new(n.b.outputs[0], m.inputs[1]), n.l.new(t.outputs[0], m.inputs[2]), n.l.new(m.outputs[0], n.out.inputs[0]), n.m)[6])(n.add('BsdfTranslucent'), n.add('MixShader')))(N('uc')))
    o = mesh('uc', V, F_, cloth(col), e, False); o.data.materials.append(cloth('#fff7ea')); o.data.polygons.foreach_set('material_index', M_); return e
def ring(loc, col=CORAL, r=.46, tilt=0, parent=None):
    """striped swim ring"""
    e = empty('ring', loc, parent, (tilt,0,0)); A = simple(col, .25, coat=.8, name='rg'+col); B = simple('#ffffff', .25, coat=.8, name='rgw'); t = .13
    for i in range(8):
        V, F_ = [], []; a0 = 2*PI*i/8
        for q in range(7):
            a = a0+2*PI/8*q/6
            for w in range(16): b = 2*PI*w/16; V.append(((r+t*math.cos(b))*math.cos(a), (r+t*math.cos(b))*math.sin(a), t*math.sin(b)))
        for q in range(6):
            for w in range(16): F_.append((q*16+w, q*16+(w+1) % 16, (q+1)*16+(w+1) % 16, (q+1)*16+w))
        mesh('rs', V, F_, A if i % 2 else B, e, angle=180)
    return e
def flamingo(loc, rot=0, s=1.0):
    e = empty('flm', loc, None, (0,0,rot)); e.scale = (s,)*3; P_ = simple('#ff6fa5', .22, coat=.9, name='flpink'); r, t = .52, .19; V, F_ = [], []
    for q in range(48):
        for w in range(18): a, b = 2*PI*q/48, 2*PI*w/18; V.append(((r+t*math.cos(b))*math.cos(a)*1.12,(r+t*math.cos(b))*math.sin(a),t*math.sin(b)))
    for q in range(48):
        for w in range(18): F_.append((q*18+w,q*18+(w+1) % 18,((q+1) % 48)*18+(w+1) % 18,((q+1) % 48)*18+w))
    mesh('fb', V, F_, P_, e, angle=180); tube('nk', [(.58,0,.10),(.78,0,.42),(.66,0,.80),(.62,0,1.02),(.76,0,1.16),(.90,0,1.06)], .085, P_, e, 8); ell('hd', (.88,0,1.07), (.13,.10,.10), P_, e); ell('bk', (1.02,0,1.00), (.10,.05,.05), simple('#16181b', .3, coat=.6, name='flb'), e, rot=(0,.6,0)); ell('bw', (.965,0,1.035), (.06,.062,.062), simple('#fff4e6', .3, name='flw'), e); [ell('ey', (.92,s_*.088,1.10), (.017,.010,.017), simple('#101214', .2, coat=1, name='fle'), e, 12) for s_ in (-1,1)]
    [ell('wg', (-.10,s_*.62,.16), (.40,.10,.20), simple('#ff8fbb', .22, coat=.9, name='flp2'), e, rot=(0,.25,0)) for s_ in (-1,1)]; ell('tl', (-.74,0,.26), (.16,.14,.20), P_, e, rot=(0,-.6,0)); return e
def planter(loc, s=1.0, kind='bush1', pot='#ffffff', h=.9): e = place_(('plnt', pot), lambda e: box('p', (.52,.52,.55), (0,0,.275), simple(pot, .5, name='pot'+pot), e, .03), loc, 0, None, s); plant('potted_plant_02_0', (loc[0],loc[1],loc[2]+(.40 if h < 1.2 else .30)*s), h*s*1.0); return e
# ------------------------------------------------------------------ the house
GF, FF, H1, H2 = .15, 3.55, 3.05, 2.95
def room_in(x0, x1, y0, y1, z, h, wall, kind, lit):
    """what is seen through the glass: floor, back wall, furniture, warm light"""
    W = simple(wall, .9, name='rw'+wall, emit='#ffe2b8', es=.55*lit) if lit else simple(wall, .9, name='rw'+wall); plane('rf', x0, x1, y0, y1, z+.012, TILE('#e9dcc2', '#c8b898', (1.2,1.2), .15, False)); box('rb', (x1-x0,.06,h), ((x0+x1)/2,y1,z+h/2), W, None, 0); [box('rs', (.06,y1-y0,h), (x,(y0+y1)/2,z+h/2), W, None, 0) for x in (x0+.03,x1-.03)]
    xm, ym = (x0+x1)/2, (y0+y1)/2; S = simple('#2d8f96', .9, name='sofa', bump=.3); C2 = simple('#ffb52e', .9, name='scush')
    if kind == 'living':
        box('so', (2.7,.92,.42), (xm-.5,y1-1.2,z+.24), S, None, .10, seg=4); box('sb', (2.7,.28,.52), (xm-.5,y1-.84,z+.66), S, None, .10, seg=4); [box('sa', (.24,.92,.62), (xm-.5+s*1.38,y1-1.2,z+.33), S, None, .08, seg=4) for s in (-1,1)]; [box('sc', (.42,.16,.40), (xm-.5+q,y1-1.02,z+.66), c, None, .07, rot=(.2,0,.1), seg=4) for q, c in ((-.95,C2),(.9,simple(CORAL, .9, name='scush2')))]
        box('ct', (1.2,.6,.05), (xm-.5,ym-.5,z+.40), TEAK(), None, .01); [box('cl', (.05,.05,.38), (xm-.5+a*.52,ym-.5+b*.24,z+.19), FRM(), None, 0) for a in (-1,1) for b in (-1,1)]; plane('rug', xm-2.1, xm+1.1, ym-1.5, ym+1.0, z+.02, simple('#c9503a', .95, name='rug', bump=.6)); box('art', (1.7,.05,1.0), (xm-.5,y1-.06,z+1.85), simple('#1d6f8a', .6, name='art'), None, .01); ell('ar2', (xm-.2,y1-.10,z+1.9), (.32,.01,.32), simple('#ffb52e', .6, name='art2'), None); planter((x1-.7,y1-.8,z), 1.0, 'bush2', '#ffffff', 1.4)
        [(cyl('pc', (x,ym-.4,z+h), (x,ym-.4,z+2.05), .008, FRM(), None, 6, 0), ell('pb', (x,ym-.4,z+1.95), (.17,.17,.15), emis('#ffd79a', 3.0 if lit else .9), None, 18)) for x in (x1-2.5,x1-1.9)]; box('dt', (1.7,.85,.05), (x1-2.2,ym-.4,z+.74), TEAK(), None, .01); [box('dc', (.42,.42,.05), (x1-2.2+a*.5,ym-.4+b*.72,z+.45), C2, None, .02) for a in (-1,1) for b in (-1,1)]
    else: bed((xm,y1-1.15,z), 0)
    if lit: light('AREA', (xm,ym,z+h-.12), 210*lit, '#ffca85', min(x1-x0,3.0), (xm,ym,z))
def bed(loc, rot=0, made=1.0, cover='#ff8a4a'):
    e = empty('bed', loc, None, (0,0,rot)); W = TEAK('#8a4f28'); L_ = mat(('linen',), lambda: (lambda n, v: (n.p(Base_Color=srgb('#fdfbf5'), Roughness=.9), n.bump(n.noise(3.5, 4, .55, v), .55, .05), n.m)[2])(*(lambda n: (n, n.coord('Object')))(N('linen')))); box('bf', (1.95,2.10,.26), (0,0,.17), W, e, .02); box('hb', (2.15,.08,1.15), (0,1.05,.62), W, e, .02); box('mt', (1.86,2.0,.24), (0,-.02,.42), L_, e, .08, seg=5); box('dv', (1.96,1.25,.10), (0,-.40,.56), L_, e, .05, seg=5); box('rn', (2.0,.50,.045), (0,-.66,.625), simple(cover, .9, name='runner', bump=.5), e, .02, seg=4); [box('pl', (.70,.44,.17), (s*.45,.70,.64), L_, e, .08, rot=(.35,0,s*.03), seg=5) for s in (-1,1)]; [box('pc', (.44,.34,.13), (s*.36,.42,.67), simple(cover if s > 0 else TEAL, .9, name='pcs%d' % s, bump=.4), e, .06, rot=(.45,0,s*.1), seg=4) for s in (-1,1)]; return e
def glassrow(x0, x1, y, z, h, n, op=.10, open_=None, parent=None, name='gls'):
    """sliding glass front: slim black frames"""
    F_ = FRM(); w = (x1-x0)/n; G = glass('#dff0ee', op); [box('gf', (x1-x0,.09,.07), ((x0+x1)/2,y,q), F_, parent, .006) for q in (z+.035,z+h-.035)]
    for i in range(n+1): box('gm', (.055,.09,h), (x0+i*w,y,z+h/2), F_, parent, .006)
    for i in range(n):
        if open_ is None or i not in open_: box(name, (w-.05,.012,h-.10), (x0+(i+.5)*w,y+(.02 if i % 2 else -.02),z+h/2), G, parent, 0)
def rail(x0, x1, y, z, side=None):
    box('rg', (x1-x0,.014,.98), ((x0+x1)/2,y,z+.52), glass('#d6eeec', .12), None, 0); box('rt', (x1-x0+.04,.05,.05), ((x0+x1)/2,y,z+1.03), simple('#c9ccd0', .22, 1.0, name='rlc'), None, .01); [box('rp', (.04,.05,.10), (x,y,z+.05), simple('#c9ccd0', .22, 1.0, name='rlc'), None, .006) for x in np.arange(x0+.25, x1, 1.2)]
def house(lit=0.0, sign=True, parts=None):
    """parts: dict of empties for the build-up shot; None = one static house"""
    W, T, K = WHITE(), TEAK(), CLAD(); g = lambda: (GF, H1)
    def part(k):
        if parts is None: return None
        parts.setdefault(k, empty('part_'+k)); return parts[k]
    def cap(k, fn):
        b = set(D().objects); fn()
        if parts is not None:
            p = part(k)
            for o in [o for o in D().objects if o not in b and o != p and o.parent is None]: o.parent = p
    def plinth(): box('pln', (15.6,9.6,.15), (.2,9.6,.075), TILE('#e6dac2', '#bfb197', (1.25,1.25), .35, False), None, .02)
    def ground():
        box('gb', (12.4,.25,H1), (.9,13.6,GF+H1/2), W, None, 0); box('gl', (.25,7.4,H1), (-6.1,9.9,GF+H1/2), W, None, .01); box('gr', (4.1,7.6,H1), (5.35,9.8,GF+H1/2), W, None, .02); room_in(-6.0, 3.2, 6.6, 13.4, GF, H1, '#f6ead6', 'living', lit); glassrow(-6.0, 3.2, 6.35, GF, H1-.02, 6)
        # stone tower and front door
        box('st', (1.55,3.2,7.25), (4.15,6.9,3.62), K, None, .02); box('dr', (1.05,.10,2.35), (6.05,5.96,GF+1.18), TEAK('#8a4522', .35, 1.5), None, .01); box('df', (1.25,.08,2.50), (6.05,5.99,GF+1.25), FRM(), None, .01); [box('dg', (.05,.03,1.7), (5.68,5.89,GF+1.2), simple('#d8b36a', .25, 1.0, name='brs'), None, .01)]; box('dc', (2.3,1.5,.14), (6.2,5.4,GF+2.78), T, None, .01)
        [box('wl', (.10,.10,.34), (x,5.26,GF+1.9), emis('#ffd08a', 3+22*lit), None, .02) for x in (3.7,4.6)]
    def slab(): box('sl', (14.6,10.4,.34), (.6,9.0,GF+H1+.17), W, None, .02); box('sf', (13.9,4.6,.04), (.5,6.2,GF+H1-.02), T, None, 0); [box('dl', (.13,.13,.03), (x,5.0,GF+H1-.045), emis('#ffe2b0', 1.5+16*lit), None, 0) for x in np.linspace(-5.4, 3.0, 7)]
    def upper():
        z = FF; box('ub', (11.2,.25,H2), (1.9,13.2,z+H2/2), W, None, 0); box('ul', (.25,7.6,H2), (-3.6,9.5,z+H2/2), W, None, .01); box('ur', (.25,7.6,H2), (7.35,9.5,z+H2/2), W, None, .01); room_in(-3.45, 1.7, 6.3, 12.6, z, H2, '#f4e4cc', 'bed', lit); room_in(4.95, 7.2, 6.3, 12.0, z, H2, '#d9e4d8', 'bed2', 0); glassrow(-3.45, 1.7, 6.1, z, H2-.02, 4); glassrow(4.95, 7.2, 6.1, z, H2-.02, 2)
        box('um', (1.9,.25,H2), (2.55,6.1,z+H2/2), W, None, .01); [box('sv', (.07,.16,H2-.02), (1.85+i*.155,5.92,z+H2/2), T, None, .008) for i in range(11)]; rail(-6.4, 3.3, 4.05, z); rail(5.0, 7.7, 4.05, z); planter((-5.6,4.8,z), .9, 'bush1', '#ffffff', .8); planter((2.6,4.7,z), .9, 'bush2', '#ffffff', .8)
        [box('oc', (.62,.62,.38), (x,5.2,z+.22), simple(c, .85, name='och'+c), None, .06, seg=3) for x, c in ((-2.6,YELO),(-1.4,YELO))]
        if lit: light('AREA', (-1,4.9,z+2.7), 40*lit, '#ffc985', 2, (-1,5,z))
    def roof(): z = FF+H2; box('rf', (13.6,10.6,.30), (1.7,8.8,z+.15), W, None, .02); box('rs', (12.9,4.6,.04), (1.6,5.95,z-.02), T, None, 0); box('rp', (13.7,.10,.12), (1.7,3.47,z+.30), FRM(), None, .01); [box('dl', (.13,.13,.03), (x,4.6,z-.045), emis('#ffe2b0', 1.5+16*lit), None, 0) for x in np.linspace(-3.6, 6.4, 6)]; box('wt', (1.5,1.5,1.1), (6,11.5,z+.85), simple('#f1efe9', .6, name='tank'), None, .06); [box('sp', (1.7,1.0,.05), (-3.0+i*1.85,10.5,z+.75), simple('#12284a', .1, .2, coat=1, name='solar'), None, .008, rot=(.35,0,0)) for i in range(4)]
    for k, fn in (('plinth',plinth),('ground',ground),('slab',slab),('upper',upper),('roof',roof)): cap(k, fn)
    if sign and parts is None: label('सह्याद्री\nव्हिला', .30, (4.15,5.262,2.62), (PI/2,0,0), '#fff3d6', None, emit=.35+1.4*lit)
def sahyadri(night=False, lake=True):
    """three ridges with a scanned rock-and-grass surface; each one sinks further into the horizon colour of the sky photo"""
    hz = (*[float(c) for c in HAZE], 1); nx, ny = 700, 34; A = np.radians(np.linspace(-25, 205, nx))
    for L, (R, H, k) in enumerate(((330, 62, .16), (560, 125, .40), (900, 215, .66))):
        def f(L=L, k=k):
            n = N('hill%d' % L); c = n.tex(AP+'hill.jpg', n.coord('Object', .011/(1+L*.5)), True, 'BOX').outputs[0]; e = n.add('Emission'); e.inputs[0].default_value = hz; g = n.add('NewGeometry'); q = n.add('SeparateXYZ'); n.set(q.inputs[0], g.outputs['Position']); fac = n.math('ADD', k-.06, n.math('MULTIPLY', n.math('SUBTRACT', 1.0, n.math('MINIMUM', n.math('DIVIDE', n.math('MAXIMUM', q.outputs[2], 0.0), H*.7), 1.0)), .22))   # thicker haze low down
            mx = n.add('MixShader'); n.set(mx.inputs[0], fac); n.p(Base_Color=c, Roughness=1.0, Specular_IOR_Level=0.0); n.l.new(n.b.outputs[0], mx.inputs[1]); n.l.new(e.outputs[0], mx.inputs[2]); n.l.new(mx.outputs[0], n.out.inputs[0]); return n.m
        U, T_ = np.meshgrid(A, np.linspace(0, 1, ny)); r = R*(1+.42*T_); x, y = r*np.cos(U), r*np.sin(U); big = env.fbm(x, y, R*.42, 4, 3+L); rid = 1-np.abs(2*env.fbm(x, y, R*.16, 5, 11+L)-1); prof = np.sin(np.pi*np.clip(T_*1.15, 0, 1)*.5)**1.3; flat = np.clip((big-.30)*2.3, 0, 1); z = -3+H*prof*(.18+.82*np.minimum(flat, .86))*(.72+.28*rid)
        V = np.stack([x, y, z], -1).reshape(-1, 3); me = D().meshes.new('hill'); i, j = np.meshgrid(np.arange(nx-1), np.arange(ny-1)); a = (j*nx+i).ravel(); Q = np.stack([a, a+1, a+nx+1, a+nx], 1)
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.astype(np.int32).ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0, Q.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(Q), bool)); me.update(); me.materials.append(mat(('hillp', L, night), f)); link(D().objects.new('hill', me))
    if lake:
        def f():
            n = N('lake'); v = n.coord('Object'); t = n.add('TexNoise', noise_dimensions='4D'); t.inputs['Scale'].default_value = .55; t.inputs['Detail'].default_value = 2; n.set(t.inputs['Vector'], v); _drive(t.inputs['W'], .01); n.p(Base_Color=srgb('#24586a' if not night else '#1c2b3c'), Roughness=.09, Specular_IOR_Level=.6); n.bump(t.outputs[0], .30, .22); cd = n.add('CameraData'); e = n.add('Emission'); e.inputs[0].default_value = hz; mx = n.add('MixShader'); n.set(mx.inputs[0], n.math('MINIMUM', n.math('DIVIDE', cd.outputs['View Distance'], 1400.0), .30)); n.l.new(n.b.outputs[0], mx.inputs[1]); n.l.new(e.outputs[0], mx.inputs[2]); n.l.new(mx.outputs[0], n.out.inputs[0]); return n.m
        plane('lake', -900, 900, 47, 700, -1.2, mat(('lake', night), f)); mesh('bank', [(x, y, z) for y, z in ((47.5,-.02),(50.5,-1.5)) for x in (-150,150)], [(0,1,3,2)], pbr('soil', .2, .95, .8, 'FLAT', mul='#d8c8b0'))
        r = np.random.default_rng(6)
        for x in np.arange(-70, 71, 4.6): tree('bush1', (x+r.uniform(-1.5,1.5),47+r.uniform(-1.2,.8),-.1), r.uniform(1.2,2.6))
# ------------------------------------------------------------------ real grass blades, only near the camera
def tufts(p0, p1, zone, reach=8.5, seed=0):
    ks = [('patch', i) for i in range(3)]
    for q, k in enumerate(ks):
        if k in MESHC and MESHC[k].name in D().meshes: continue
        r = np.random.default_rng(q); n = 4200; X, Y = r.uniform(-.55,.55,n), r.uniform(-.55,.55,n); a = r.uniform(0,6.28,n); cl = env.fbm(X+q*3, Y, .22, 3, q); h = (.022+.050*r.random(n)**1.6)*(.55+.9*cl); ln = r.uniform(.15,.95,n); w = .0024+.0016*r.random(n); c, s = np.cos(a), np.sin(a); V = np.empty((n,3,3), np.float32); V[:,0] = np.stack([X-s*w,Y+c*w,0*X-.008],1); V[:,1] = np.stack([X+s*w,Y-c*w,0*X-.008],1); V[:,2] = np.stack([X+c*h*ln,Y+s*h*ln,h],1)
        me = D().meshes.new('patch'); me.vertices.add(n*3); me.vertices.foreach_set('co', V.ravel()); me.loops.add(n*3); me.loops.foreach_set('vertex_index', np.arange(n*3, dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0,n*3,3, dtype=np.int32)); me.update(); P_ = np.array([srgb(x) for x in ('#4d6a2a','#5f7d35','#708b40','#83944c','#a39a5c')], np.float32); col = P_[r.choice(5, n, p=(.24,.32,.25,.12,.07))]*r.uniform(.8,1.2,(n,1)); col[:,3] = 1; at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.repeat(col, 3, 0).astype(np.float32).ravel())
        def f(): n_ = N('blade'); t = n_.add('Attribute', attribute_name='Col'); n_.p(Base_Color=t.outputs[0], Roughness=.55, Specular_IOR_Level=.25); return n_.m
        me.materials.append(mat(('blade',), f)); MESHC[k] = me
    r = np.random.default_rng(seed+5); x0, x1, y0, y1, hole = zone; n = 0
    for y in np.arange(max(y0, min(p0[1], p1[1])+.7), y1, 1.0):
        d = min(abs(y-p0[1]), abs(y-p1[1])); 
        if d > reach: continue
        xc = (p0[0]+p1[0])/2; hw = .40*max(abs(y-p0[1]), abs(y-p1[1]))+abs(p0[0]-p1[0])/2+.6
        for x in np.arange(max(x0, xc-hw), min(x1, xc+hw)+.99, 1.0):
            if hole and hole[0] < x+.5 and x-.5 < hole[1] and hole[2] < y+.5 and y-.5 < hole[3]: continue
            yy = min(y+.0, y1-.56); o = link(D().objects.new('patch', MESHC[ks[r.integers(3)]])); o.location = (x+r.uniform(-.04,.04),yy,-.012); o.rotation_euler = (0,0,int(r.integers(4))*PI/2); o.scale = (1,1,r.uniform(.8,1.25)); n += 1
    return n
def site(night=False, lit=.22, wet=True, amp=1.0, trees=True, furn=True, flo=True, house_=True, dry=False, sign=True, parts=None, back=True, lawn=None):
    """everything: garden, pool, deck, villa, lake, hills. camera looks +y from y about -14"""
    G = LAWN() if not dry else pbr('field_dry', .22, .95, 0, 'FLAT', var=.7); X0, X1, Y0, Y1 = PX0-.42, PX1+.42, PY0-.42, PY1+.42
    for x0, x1, y0, y1 in ((-150,150,-90,Y0),(-150,X0,Y0,Y1),(X1,150,Y0,Y1),(-150,150,Y1,48)): plane('lawn', x0, x1, y0, y1, -.012, G)
    pool(night, amp=amp, wet=wet); DK = TILE('#f0e2c8', '#cdb994', (1.1,1.1), .4, False)
    for x0, x1, y0, y1 in ((-8.6,X0,Y0-.6,4.9),(X1,8.6,Y0-.6,4.9),(X0,X1,Y1,4.9)): box('dk', (x1-x0,y1-y0,.10), ((x0+x1)/2,(y0+y1)/2,-.01), DK, None, 0)
    box('dkf', (X1-X0,.6,.10), (0,Y0-.3,-.01), DK, None, 0)
    if house_: house(lit, sign, parts)
    if back: sahyadri(night)
    if furn:
        for x, c in ((-7.35,YELO),(-6.35,YELO)): lounger((x,.9,.04), .0, c, TEAL)
        umbrella((-6.85,2.35,.04), CORAL); lounger((7.0,1.2,.04), 0, YELO, CORAL); umbrella((7.95,2.4,.04), CORAL, 1.25); box('st', (.42,.42,.42), (-6.85,.55,.25), TEAK(), None, .01); [cyl('jc', (-6.92+i*.14,.5,.46), (-6.92+i*.14,.5,.60), .032, simple(c, .1, coat=1, name='jc'+c), None, 18, .003, .040) for i, c in enumerate(('#ff8c1a','#ffd23f'))]
    if trees:
        for x, y, h, s in ((-9.8,4.5,6.4,0),(-11.6,.5,5.2,1),(10.4,3.6,6.8,2),(12.2,-1.5,5.4,3),(-9.4,12.5,8.4,4),(10.6,13,8.8,5),(-13.5,9,7.2,6)): palm((x,y,0), h, s, 1.25)
        [tree(k, (x,y,-.1), h) for k, x, y, h in (('mango1',-15,20,8.5),('neem1',14.5,20,9.5),('mango2',-22,14,8),('neem2',23,16,9),('mango1',3,32,8))]
        [tree(('bush1','bush2')[i % 2], (s*(9.6+(i % 3)*.5),-4+i*1.5,0), .85+.25*(i % 2)) for i in range(7) for s in (-1,1)]
    if flo:
        for i, (x, y, s, c) in enumerate(((-9.2,3.4,.95,PINK),(-9.6,-1.4,.85,PINK),(9.3,2.0,1.0,PINK),(9.8,-2.6,.85,'#ff8a1f'),(-7.6,6.6,.85,PINK),(8.6,6.4,.95,PINK),(-10.4,-3.8,.75,'#ff8a1f'))): bougain((x,y,.35*s), s, c, i)
    if night: [light('POINT', (x,y,.35), 26, '#ffbe73', .08) for x, y in ((-8.9,-3.8),(8.9,-3.8),(-8.9,3),(8.9,3))]; [cyl('gl', (x,y,0), (x,y,.5), .05, emis('#ffcf8a', 9), None, 14) for x, y in ((-8.9,-4.1),(8.9,-4.1),(-8.9,3),(8.9,3))]

def estate():
    """what a drone sees around the villa: compound wall, gate, driveway, stepping stones, tree belt, access road, neighbouring fields"""
    W = WHITE(); CP = TEAK(); X0, X1, Y0, Y1 = -17.5, 17.5, -17.0, 24.0; PV = TILE('#cdb48f', '#957f60', (1.6,1.6), .7, False); RD = pbr('road', .33, .92, 0, 'FLAT')
    for x0, x1, y0, y1 in ((X0,9.6,Y0,Y0+.22),(14.6,X1,Y0,Y0+.22),(X0,X1,Y1,Y1+.22),(X0,X0+.22,Y0,Y1),(X1-.22,X1,Y0,Y1)): box('cw', (x1-x0,y1-y0,1.5), ((x0+x1)/2,(y0+y1)/2,.75), W, None, .02); box('cc', (x1-x0+.10,y1-y0+.10,.08), ((x0+x1)/2,(y0+y1)/2,1.54), simple('#8d5a3a', .7, name='cope'), None, .01)
    [box('gp', (.55,.55,2.2), (x,Y0+.11,1.1), CLAD(), None, .02) for x in (9.6,14.6)]
    plane('drv', 10.0, 14.2, -20.5, 9.5, .015, PV); plane('road', -120, 120, -26.5, -20.5, .012, RD); [plane('rl', -60+i*4.0, -58+i*4.0, -23.6, -23.4, .020, simple('#cfcabb', .85, name='rline')) for i in range(31)]
    [box('ss', (.95,.60,.06), (-1.0+.35*math.sin(i*.9),-6.0-i*1.02,.01), TILE('#efe6d4', '#cbbfa8', (1.0,1.0), .6, False), None, .02) for i in range(10)]
    r = np.random.default_rng(8)
    for i, (x, y) in enumerate(((-15.6,-14.5),(-15.8,-8.5),(-15.6,-2.5),(-15.8,15),(-15.4,21),(15.9,-13.5),(15.9,-6),(15.8,14),(15.6,20.5),(-7,21.5),(1,21.8),(8,21.6))): palm((x,y,0), r.uniform(5.2,7.6), 20+i, 1.25)
    [bougain((x,-16.2,.3), r.uniform(.65,.9), (PINK,PINK,'#ff8a1f')[i % 3], i) for i, x in enumerate(np.arange(-14, 9, 1.9))]; [bougain((x,-5.6-i*1.9,.25), .6, PINK, i) for i in range(5) for x in (-9.2,)]
    K = ('mango1','neem1','mango2','neem2')
    for i in range(34):
        x, y = r.uniform(-70,70), r.uniform(-60,42)
        if -20 < x < 20 and -29 < y < 27 or -30 < y < -17: continue
        tree(K[i % 4], (x,y,-.1), r.uniform(6,10))
    for x0, x1, y0, y1 in ((-150,X0,-20.5,47),(X1,150,-20.5,47),(X0,X1,Y1+.2,47),(-150,150,-90,-26.5)): plane('wild', x0, x1, y0, y1, -.004, pbr('field_green', .10, .95, 0, 'FLAT', var=.9))
    for fn, x0, x1, y0, y1 in (('field_dry',-62,-24,-14,18),('field_soil',24,64,-15,6),('field_green',26,66,10,38),('field_dry',-64,-26,22,42),('field_soil',-50,-4,-56,-31),('field_dry',6,54,-58,-31)):
        plane('fld', x0, x1, y0, y1, .004, pbr(fn, .17, .95, 0, 'FLAT', var=.6)); [tree('bush1', (x+.4*math.sin(x*3),y,-.05), 1.0+.5*abs(math.sin(x))) for y in (y0,) for x in np.arange(x0, x1, 3.2)]

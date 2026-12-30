"""Prasanna Explains, realistic kit: photo-scanned CC0 materials (kit/ph, see fetch_ph.py), HDRI skies, aerial haze in the shaders, instanced forest, height-field terrain, cars.
Units are real metres."""
import sys, os, math
KIT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, KIT); sys.path.insert(0, os.path.abspath(KIT+'/../../tarun-udyojak/reels/jcb-hisab/blender'))
import pe
from pe import *
import cars
PH = KIT+'/ph/'
# ------------------------------------------------------------------ materials
def scan(n, name, size, tint=None, tf=1.0, vec=None, sat=1.0, val=1.0, two=True):
    """box-projected photo texture, size = metres per tile; a second, larger copy hides the repeat. returns colour, roughness, height"""
    v = vec or n.coord('Object', 1/size); c = n.tex(PH+name+'_diff.jpg', v, True, 'BOX').outputs[0]; r = n.tex(PH+name+'_rough.jpg', v, False, 'BOX').outputs[0]; h = n.tex(PH+name+'_disp.jpg', v, False, 'BOX').outputs[0]
    if two: v2 = n.coord('Object', 1/(size*3.7), (0,0,.6)); c2 = n.tex(PH+name+'_diff.jpg', v2, True, 'BOX').outputs[0]; c = n.mix(n.ramp(n.noise(1.3/size, 3), .40, .60), c, c2)
    if sat != 1 or val != 1: q = n.add('HueSaturation'); q.inputs['Saturation'].default_value = sat; q.inputs['Value'].default_value = val; n.set(q.inputs['Color'], c); c = q.outputs[0]
    if tint: c = n.mix(tf, c, srgb(tint), 'MULTIPLY')
    return c, r, h
def pbrm(name, size, tint=None, tf=1.0, bump=.5, dist=None, sat=1.0, val=1.0, rough=None, two=True, wet=0.0, coat=0.0):
    def f():
        n = N('ph_'+name); c, r, h = scan(n, name, size, tint, tf, None, sat, val, two)
        if rough is not None: r = n.math('ADD', n.math('MULTIPLY', r, .35), rough-.2)
        if wet: r = n.math('MULTIPLY', r, 1-wet); c = n.mix(wet*.5, c, (.01,.01,.012,1))
        n.p(Base_Color=c, Roughness=r, Coat_Weight=coat); n.bump(h, bump, dist or size*.02); return n.m
    return pmat(('ph', name, size, tint, tf, bump, dist, sat, val, rough, two, wet, coat), f)
def concrete(tint='#c9c7c0', size=6.0, val=1.25, joint=0.0, rough=None): 
    """formwork concrete with rain streaks; joint = pour height"""
    def f():
        n = N('conc'); c, r, h = scan(n, 'brushed_concrete', size, None, 1, None, .25, val*1.55); c = n.mix(1.0, c, srgb(tint), 'MULTIPLY'); st = n.noise(1.0, 5, .65, n.coord('Object', (.9, .9, .05))); c = n.mix(n.math('MULTIPLY', n.ramp(st, .48, .72), .32), c, srgb('#5b5750')); b = h
        if joint:
            s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); fr = n.math('FRACT', n.math('DIVIDE', s.outputs[2], joint)); j = n.math('LESS_THAN', fr, .035); c = n.mix(n.math('MULTIPLY', j, .45), c, srgb('#4c4943'))
        n.p(Base_Color=c, Roughness=.78 if rough is None else rough); n.bump(b, .25, .03); return n.m
    return pmat(('concr', tint, size, val, joint, rough), f)
def asphaltm(size=5.0, val=.75, wet=0.0): return pbrm('asphalt_04', size, '#b9bbbf', 1.0, .35, .02, .3, val, None, True, wet)
def line(c='#e8e6de'): 
    def f(): n = N('ln'); o = n.coord('Object'); w = n.ramp(n.noise(7, 5, .7, o), .30, .52); n.p(Base_Color=n.mix(w, srgb('#77777a'), srgb(c)), Roughness=.6); return n.m
    return pmat(('ln', c), f)
def terrain_mat(green=1.0, cl=46.0, gr=38.0, season='#a8b56a', wet=0.0):
    def f():
        n = N('terr'); g = n.add('NewGeometry'); s = n.add('SeparateXYZ'); n.l.new(g.outputs['Normal'], s.inputs[0]); o = n.coord('Object'); nz = n.noise(.045, 6, .65, o)
        c1, r1, h1 = scan(n, 'cliff_side', cl, '#d6b49a', .75, None, .62, .92); c1b, _, h1b = scan(n, 'rock_face_03', cl*.55, '#a8988c', .8, None, .7, .9, False); c1 = n.mix(n.ramp(n.noise(.03, 4, .6, n.coord('Object', (.4,.4,3.2))), .42, .60), c1, c1b)
        c1 = n.mix(n.math('MULTIPLY', n.ramp(n.noise(.05, 5, .7, n.coord('Object', (1,1,.12))), .5, .72), .45), c1, srgb('#3a322c'))    # water stains
        c2, r2, h2 = scan(n, 'forrest_ground_01', gr, season, .85, None, .95, .75); c3, _, _ = scan(n, 'dirt_aerial_02', gr*1.7, '#c9a888', .8, None, .8, .95, False); c2 = n.mix(n.ramp(nz, .50, .64), c2, c3)
        k = n.math('ADD', s.outputs[2], n.math('MULTIPLY', n.math('SUBTRACT', nz, .5), .35)); k = n.ramp(k, .60, .78); c = n.mix(k, c1, c2); n.p(Base_Color=c, Roughness=.92-.45*wet, Specular_IOR_Level=.25+.3*wet); n.bump(n.mix(k, h1, h2), .9, .9); return n.m
    return pmat(('terr', green, cl, gr, season, wet), f)
# ------------------------------------------------------------------ sky + haze
HD = dict(day='kloofendal_48d_partly_cloudy_puresky', gold='qwantani_late_afternoon_puresky', storm='kloofendal_overcast_puresky', eve='qwantani_puresky')
FOG = {}
def hdri(kind='day', rot=0.0, k=1.0, sun=(48, 200), e=3.5, col='#fff1dc', ang=.8):
    """HDRI sky plus a sun lamp that gives crisp shadows. sun = elevation, azimuth from +y clockwise"""
    w = D().worlds.new('w'); C.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground'); en = nt.nodes.new('ShaderNodeTexEnvironment'); mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); en.image = D().images.load(PH+HD[kind]+'.hdr'); mp.inputs['Rotation'].default_value = (0,0,math.radians(rot))
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'DARKEN'; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (6,6,6,1)   # the lamp is the sun: clip the one in the picture
    nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], en.inputs[0]); nt.links.new(en.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = k; nt.links.new(bg.outputs[0], o.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 512
    if e: l = D().lights.new('sun', 'SUN'); l.energy = e; l.angle = math.radians(ang); l.color = srgb(col)[:3]; so = link(D().objects.new('sun', l)); se, sa = math.radians(sun[0]), math.radians(sun[1]); so.rotation_euler = Vector((math.sin(sa)*math.cos(se), math.cos(sa)*math.cos(se), math.sin(se))).to_track_quat('Z', 'Y').to_euler(); return so
def fog(L=2600.0, col='#a9bccd', s=1.0, start=0.0, mx=.93):
    """aerial perspective mixed into every surface by distance from the camera: no volume, no noise. call last"""
    for m in D().materials:
        if not m.use_nodes or m.get('fog'): continue
        nt = m.node_tree; out = next((x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'), None)
        if not out or not out.inputs[0].links: continue
        src = out.inputs[0].links[0].from_socket; cd = nt.nodes.new('ShaderNodeCameraData'); q = lambda op, a, b=0: (lambda nn: ([nt.links.new(v, nn.inputs[i]) if hasattr(v, 'links') else setattr(nn.inputs[i], 'default_value', v) for i, v in enumerate((a, b))], nn.outputs[0])[1])((lambda nn: (setattr(nn, 'operation', op), nn)[1])(nt.nodes.new('ShaderNodeMath')))
        d = q('MAXIMUM', q('SUBTRACT', cd.outputs['View Distance'], start), 0.0); f = q('MULTIPLY', q('SUBTRACT', 1.0, q('EXPONENT', q('DIVIDE', d, -L))), mx); lp = nt.nodes.new('ShaderNodeLightPath'); f = q('MULTIPLY', f, lp.outputs['Is Camera Ray']); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = srgb(col); em.inputs[1].default_value = s; mi = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(f, mi.inputs[0]); nt.links.new(src, mi.inputs[1]); nt.links.new(em.outputs[0], mi.inputs[2]); nt.links.new(mi.outputs[0], out.inputs[0]); m['fog'] = 1; m.cycles.emission_sampling = 'NONE'
CACHE = os.environ.get('PE_CACHE', '/tmp/pe_cache'); os.makedirs(CACHE, exist_ok=True)
def cached(key, fn):
    """arrays that take long to compute, shared by all shots"""
    p = f"{CACHE}/{hashlib.md5(repr(key).encode()).hexdigest()[:12]}.npz"
    if os.path.exists(p): z = np.load(p); return [z[k] for k in sorted(z.files)]
    r = [np.asarray(a) for a in fn()]; np.savez(p+'.%d.npz' % os.getpid(), **{'a%02d' % i: a for i, a in enumerate(r)}); os.replace(p+'.%d.npz' % os.getpid(), p); return r
# ------------------------------------------------------------------ noise on arrays
fbm = env.fbm
def nz(x, y, L, o=5, seed=0): return (env.fbm(np.asarray(x, float)/L+31.7*seed, np.asarray(y, float)/L-17.3*seed, 1.0, o, seed)-.5)*2
def gridm(name, X, Y, Z, m, keep=None):
    """regular grid arrays -> mesh"""
    h, w = X.shape; me = D().meshes.new(name); V = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32); i = np.arange(h*w).reshape(h, w); Fc = np.stack([i[:-1,:-1], i[:-1,1:], i[1:,1:], i[1:,:-1]], -1).reshape(-1, 4)
    if keep is not None: Fc = Fc[keep.reshape(-1)]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(Fc.size); me.loops.foreach_set('vertex_index', Fc.astype(np.int32).ravel()); me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(len(Fc), dtype=np.int32)*4); me.polygons.foreach_set('use_smooth', np.ones(len(Fc), bool)); me.materials.append(m); me.update(); return link(D().objects.new(name, me))
# ------------------------------------------------------------------ forest: opaque leaf clumps, instanced
def leafmat(a='#1f3315', b='#4d6a28', k=0):
    def f():
        n = N('leaf'); r = n.add('ObjectInfo').outputs['Random']; q = n.add('NewGeometry').outputs['Random Per Island']; c = n.mix(r, srgb(a), srgb(b)); dry = n.math('GREATER_THAN', n.math('FRACT', n.math('MULTIPLY', r, 17.3)), .93); c = n.mix(n.math('MULTIPLY', dry, .75), c, srgb('#8a7142')); c = n.mix(n.math('MULTIPLY', q, .32), c, srgb('#7f9440')); n.p(Base_Color=c, Roughness=.62, Specular_IOR_Level=.3, Subsurface_Weight=0.0); return n.m
    return pmat(('leaf', a, b, k), f)
def tree_proto(seed=0, H=9.0, leaves=1500, ls=.55, trunk=True, m=None):
    r = np.random.default_rng(seed); nb = r.integers(6, 10); R = H*.40; B = []
    for i in range(nb): a = r.uniform(0, 6.28); d = R*math.sqrt(r.uniform(0, .75)); B.append((d*math.cos(a), d*math.sin(a), H*r.uniform(.52, .80)-d*.18, R*r.uniform(.36, .60)))
    V, Fc = [], []; per = leaves//nb
    for x, y, z, rad in B:
        u = r.normal(size=(per, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True); u[:, 2] = np.where(u[:, 2] < -.35, -u[:, 2], u[:, 2]); p = np.array([x, y, z])+u*rad*r.uniform(.72, 1.08, (per, 1))*np.array([1.15,1.15,.80])
        nrm = u+r.normal(0, .55, (per, 3)); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True); t = np.cross(nrm, r.normal(size=(per, 3))); t /= np.linalg.norm(t, axis=1, keepdims=True)+1e-9; b = np.cross(nrm, t); s = ls*r.uniform(.6, 1.35, (per, 1))
        q = np.stack([p-t*s, p-b*s*.55, p+t*s, p+b*s*.55], 1); k = len(V)*1; V.append(q.reshape(-1, 3))
    V = np.concatenate(V); Fc = np.arange(len(V)).reshape(-1, 4); me = D().meshes.new('tree%d' % seed); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(V)); me.loops.foreach_set('vertex_index', Fc.astype(np.int32).ravel()); me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(len(Fc), dtype=np.int32)*4); me.materials.append(m or leafmat()); me.update(); o = D().objects.new('tree%d' % seed, me)
    core = [ell_((x,y,z), rad*.86) for x, y, z, rad in B]; dk = simple('#1d2a12', .95, name='core'); cv = np.concatenate([c[0] for c in core]); cf = np.concatenate([c[1]+i*len(core[0][0]) for i, c in enumerate(core)]); cm = D().meshes.new('core'); cm.from_pydata(cv.tolist(), [], cf.tolist())
    bm = bmesh.new(); bm.from_mesh(me); bm.from_mesh(cm); me.materials.append(dk); bm.faces.ensure_lookup_table()
    for fa in bm.faces[len(Fc):]: fa.material_index = 1
    if trunk:
        tm = D().meshes.new('trk'); A = [(math.cos(i*PI/3)*H*.022, math.sin(i*PI/3)*H*.022) for i in range(6)]; tm.from_pydata([(x*1.5,y*1.5,-1.0) for x, y in A]+[(x,y,H*.6) for x, y in A], [], [(i,(i+1) % 6,6+(i+1) % 6,6+i) for i in range(6)]); k = len(bm.faces); bm.from_mesh(tm); me.materials.append(simple('#5b4a3a', .95, name='bark')); bm.faces.ensure_lookup_table()
        for fa in bm.faces[k:]: fa.material_index = 2
    bm.to_mesh(me); bm.free(); return o
def ell_(p, r):
    V, Fc = ico(1); return V*r*np.array([1.15,1.15,.80])+np.array(p), np.array(Fc)
def scatter(name, protos, P, S, R=None, idx=None, seed=0):
    """GPU-style instancing with geometry nodes: points P, scale S"""
    q = np.random.default_rng(seed); n = len(P); col = D().collections.new(name+'_p')
    for i, o in enumerate(protos):
        o.name = f'{name}_{i:02d}'
        if o.name not in col.objects: col.objects.link(o)
    me = D().meshes.new(name); me.vertices.add(n); me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel())
    for k, t, v in (('sc', 'FLOAT', np.broadcast_to(np.asarray(S, np.float32), n)), ('rz', 'FLOAT', q.uniform(0, 6.28, n) if R is None else np.asarray(R)), ('ix', 'INT', q.integers(0, len(protos), n) if idx is None else np.asarray(idx))): at = me.attributes.new(k, t, 'POINT'); at.data.foreach_set('value', np.ascontiguousarray(v, np.float32 if t == 'FLOAT' else np.int32))
    o = link(D().objects.new(name, me)); g = D().node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); A = lambda t: g.nodes.new(t); i_, o_ = A('NodeGroupInput'), A('NodeGroupOutput'); ip = A('GeometryNodeInstanceOnPoints'); ci = A('GeometryNodeCollectionInfo'); ci.inputs[0].default_value = col; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    def at(k, t): a = A('GeometryNodeInputNamedAttribute'); a.data_type = t; a.inputs[0].default_value = k; return a.outputs[0]
    cx = A('ShaderNodeCombineXYZ'); g.links.new(at('rz', 'FLOAT'), cx.inputs[2]); er = A('FunctionNodeEulerToRotation'); g.links.new(cx.outputs[0], er.inputs[0]); ip.inputs['Pick Instance'].default_value = True
    for a, b in ((i_.outputs[0], ip.inputs['Points']), (ci.outputs[0], ip.inputs['Instance']), (at('ix', 'INT'), ip.inputs['Instance Index']), (er.outputs[0], ip.inputs['Rotation']), (at('sc', 'FLOAT'), ip.inputs['Scale']), (ip.outputs[0], o_.inputs[0])): g.links.new(a, b)
    m = o.modifiers.new('g', 'NODES'); m.node_group = g; return o
def forest(P, S, name='for', big=True, seed=0, a='#1f3315', b='#4d6a28', leaves=1500): return scatter(name, [tree_proto(10+i, 9, leaves, .55, True, leafmat(a, b)) for i in range(5)], P, S, seed=seed)
# ------------------------------------------------------------------ cars as cheap instances
COL = ('#e9ebec','#8f1a16','#5d666d','#1d3c66','#d8d3c6','#23262a','#b9bec4','#f2f2ef')
_CAR = {}
def car(col='#e9ebec', kind='suv', loc=(0,0,0), rot=0, lamp=0.0, plate='MH 12 PE 2026'):
    """nose +x. baked parts are shared between cars of the same look"""
    k = (col, kind, lamp)
    if k not in _CAR:
        e, h = cars.car((0,0,-500), 0, col, kind, plate, lamp); _CAR[k] = (e, h)
    e0, h0 = _CAR[k]; e = empty('car', loc, None, (0,0,rot)); hubs = []
    for c in e0.children_recursive:
        if c.type != 'MESH': continue
        p = c.parent; n = c.copy(); link(n)
        if p in h0: q = empty('wh', p.location, e); n.parent = q; hubs.append(q)
        else: n.parent = e
        n.location = (0,0,0); n.matrix_parent_inverse.identity()
    return e, hubs
def roll(v, ks, R=.34):
    """ks = [(t, (x,y,z)[, yaw])]: constant heading = direction of travel along the car's own x"""
    e, hubs = v; d = 0; last = None
    for k in ks:
        t, p = k[:2]; e.location = p; e.keyframe_insert('location', frame=F(t))
        if len(k) > 2: e.rotation_euler[2] = k[2]; e.keyframe_insert('rotation_euler', index=2, frame=F(t))
        d += (Vector(p)-Vector(last)).length if last is not None else 0; last = p
        for h in hubs: h.rotation_euler = (0, d/R, 0); h.keyframe_insert('rotation_euler', frame=F(t))
    linear(e); [linear(h) for h in hubs]

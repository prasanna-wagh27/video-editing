"""animation helpers and plants. Time is in seconds from the start of the shot; every move is baked per frame."""
from kit import *
DUR = [4.0]
def fr(t): return t*30+1
def ease(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def curve(ks, t, e=ease):
    """ks = [(sec, value or tuple)]; smooth between keys, monotone cubic so speed never jumps"""
    from scipy.interpolate import PchipInterpolator
    T = np.array([k[0] for k in ks], float); V = np.array([np.atleast_1d(k[1]) for k in ks], float)
    if e is lin and t > T[-1]: v1 = curve(ks, T[-1], e); v0 = curve(ks, T[-1]-.1, e); return v1+(v1-v0)/.1*(t-T[-1])
    if len(T) == 2: return V[0]+(V[1]-V[0])*float(e(np.array((t-T[0])/(T[1]-T[0]))))
    return PchipInterpolator(T, V)(np.clip(t, T[0], T[-1]))
def lin(x): return np.clip(x, 0, 1)
def bake(o, path, f, step=1, idx=-1):
    for k in range(0, int(DUR[0]*30)+16, step):
        v = f(k/30)
        if idx < 0: setattr(o, path, v if not isinstance(v, np.ndarray) else tuple(v))
        else: getattr(o, path)[idx] = v
        o.keyframe_insert(path, index=idx, frame=k+1)
def camk(ks, lens=28, f=4.0, focus=None, e=ease, shake=0.0):
    """ks = [(sec, pos, target)]; focus = [(sec, distance)] or None (= target)"""
    c = cam(ks[0][1], ks[0][2], lens, f); c.rotation_mode = 'QUATERNION'; P = [(k[0], k[1]) for k in ks]; T = [(k[0], k[2]) for k in ks]; q0 = None
    for k in range(int(DUR[0]*30)+16):
        t = k/30; p, g = Vector(curve(P, t, e)), Vector(curve(T, t, e)); p += Vector((math.sin(t*1.1), 0, math.sin(t*1.7+1)))*shake; q = (g-p).to_track_quat('-Z', 'Y')
        if q0 and q.dot(q0) < 0: q.negate()
        q0 = q; c.location = p; c.rotation_quaternion = q; c.data.dof.focus_distance = float(curve(focus, t, e)[0]) if focus else (g-p).length
        c.keyframe_insert('location', frame=k+1); c.keyframe_insert('rotation_quaternion', frame=k+1); c.data.dof.keyframe_insert('focus_distance', frame=k+1)
    if isinstance(lens, list): bake(c.data, 'lens', lambda t: float(curve(lens, t, e)[0]))
    return c
# ---------------------------------------------------------------- plants
_L = {}
def plants(*pre):
    """meshes from plants.blend whose names start with one of the prefixes"""
    with D.libraries.load(PH+'/plants.blend') as (a, b): b.objects = [n for n in a.objects if n.startswith(pre) and n not in _L]
    for o in b.objects: _L[o.name] = o
    return [o for n, o in _L.items() if n.startswith(pre)]
def scans(*pre, sat=None, val=1.0, tint=None):
    """photo-scanned rocks, cliffs, wood, food from scans.blend; sat/val/tint grade the scan's own colours"""
    with D.libraries.load(PH+'/scans.blend') as (a, b): b.objects = [n for n in a.objects if n.startswith(pre) and n not in _L]
    for o in b.objects: _L[o.name] = o
    O = [o for n, o in _L.items() if n.startswith(pre)]
    if sat is None: return O
    R = []
    for o in O:
        q = o.copy(); q.data = o.data.copy()
        for i, m in enumerate(q.data.materials):
            m = m.copy(); q.data.materials[i] = m; t = m.node_tree; b = [x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'][0].inputs['Base Color']
            if b.links: src = b.links[0].from_socket; h = t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value, h.inputs['Value'].default_value = sat, val; t.links.new(src, h.inputs['Color']); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = srgb(tint or '#ffffff'); t.links.new(h.outputs[0], x.inputs[6]); t.links.new(x.outputs[2], b)
        R.append(q)
    return R
def put(o, loc, s=1.0, rot=(0, 0, 0)): q = link(D.objects.new(o.name, o.data)); q.location, q.rotation_euler = loc, rot; q.scale = (s,)*3 if not hasattr(s, '__len__') else s; return q
def scatter(protos, pts, seed=1, s=(.8, 1.2), tilt=.05, base=None):
    """linked copies: pts = [(x, y, z)]"""
    r = np.random.default_rng(seed)
    for i, p in enumerate(pts):
        q = protos[int(r.integers(len(protos)))]; o = link(D.objects.new('sc', q.data)); o.rotation_mode = 'XYZ'; k = r.uniform(*s); b = q.matrix_basis.to_3x3(); m = Matrix.Rotation(r.uniform(0, 2*PI), 3, 'Z') @ Matrix.Rotation(r.normal(0, tilt), 3, 'X') @ b; o.matrix_world = Matrix.Translation(p) @ (m*k).to_4x4()
def curve_obj(pts, r, m, cyclic=False, res=3, name='cv'):
    c = D.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; s = c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u = cyclic; s.points.foreach_set('co', np.c_[np.array(pts, float), np.ones(len(pts))].ravel()); c.materials.append(m); return link(D.objects.new(name, c))
def leafy(a='#3f6a24', b='#7f9a3c', key='palm'):
    k = ('leafy', a, b)
    if k not in _M: N = Nodes('leaf'); N.set(Base_Color=N.mix(N.ramp(N.noise(.8, 3), .3, .7), srgb(a), srgb(b)), Roughness=.45, Subsurface_Weight=0.0, Transmission_Weight=0.0); _M[k] = N.m
    return _M[k]
from kit import _M
def palm(h=9.0, seed=0, lean=1.4):
    """coconut palm: ringed trunk with a bend, arching fronds with drooping leaflets. returns a hidden prototype"""
    r = np.random.default_rng(seed); bend = lambda t: Vector((lean*t**1.7, .3*lean*math.sin(t*2), h*t)); path = []
    prof = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2*PI, 11)]
    for i in range(41): t = i/40; c = bend(t); R = (.20-.09*t+.10*math.exp(-t*14))*(1+.05*(i % 2)); path.append(lambda u, w, c=c, R=R: (c.x+u*R, c.y+w*R, c.z))
    tr = sweep('trunk', prof, path, scan('palm_tree_bark', 1.2, '#cfc3b0', .7, .85)); V, F = [], []; top = bend(1)
    for k in range(22):
        az = k*2.399+r.uniform(-.2, .2); up = r.uniform(-.15, 1.15); Lh = r.uniform(2.6, 3.5); d = Vector((math.cos(az), math.sin(az), 0)); sd = Vector((-d.y, d.x, 0)); n = 34
        P = [top+d*(Lh*s*(1-.16*s*(1.2-up*.6)))+Vector((0, 0, Lh*(up*.62*s-(.62+.25*(1.2-up))*s*s))) for s in np.linspace(0, 1, n)]
        for i in range(2, n-1):
            s = i/(n-1); ll = .78*math.sin(PI*min(1, s*.93+.12))**.7; w = .030
            for g in (-1, 1): 
                a = P[i]; t = (P[i+1]-P[i-1]).normalized(); q = a+sd*g*ll*.80+t*ll*.45-Vector((0, 0, ll*(.42+.2*r.random()))); m = (a+q)/2+Vector((0, 0, ll*.14)); b = len(V); V += [a-t*w*.6, a+t*w*.6, m+t*w, m-t*w, q]; F += [(b, b+1, b+2, b+3), (b+3, b+2, b+4)]
        for i in range(n-1): b = len(V); V += [P[i]-sd*.022, P[i]+sd*.022, P[i+1]+sd*.018, P[i+1]-sd*.018]; F.append((b, b+1, b+2, b+3))
    fr_ = mesh('fronds', V, F, leafy(), smooth=True)
    for k in range(7): a = k*.9; s = mesh('nut', *ico(.13, 2), plain('#5d6a2a' if k % 3 else '#a07a35', .5), smooth=True); s.location = top+Vector((math.cos(a)*.2, math.sin(a)*.2, -.18)); s.scale = (1, 1, 1.25); s.parent = None; bpy.context.view_layer.update(); s.data.transform(s.matrix_world); s.matrix_world = Matrix.Identity(4); _join(fr_, s)
    _join(tr, fr_); tr.hide_render = True; return tr
def _join(a, b):
    n0 = len(a.data.materials); [a.data.materials.append(m) for m in b.data.materials]; bm = bmesh.new(); bm.from_mesh(a.data); k = len(bm.faces); bm.from_mesh(b.data); bm.faces.ensure_lookup_table()
    for f in bm.faces[k:]: f.material_index += n0; f.smooth = True
    bm.to_mesh(a.data); bm.free(); D.objects.remove(b)
def ico(r, sub=1):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); V = [tuple(v.co) for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); return V, F
def many(name, V, F, T, m, smooth=True):
    """one mesh made of len(T) transformed copies (4x4 matrices) of V, F: fast for thousands of small things"""
    V = np.c_[np.array(V, float), np.ones(len(V))]; T = np.array(T, float); n, k = len(T), len(V); A = np.einsum('nij,kj->nki', T, V)[..., :3].reshape(-1, 3); G = []; ls = [len(f) for f in F]; fl = np.concatenate([np.array(f) for f in F]); lp = (fl[None]+np.arange(n)[:, None]*k).ravel().astype(np.int32); st = np.r_[0, np.cumsum(np.tile(ls, n))[:-1]].astype(np.int32)
    me = D.meshes.new(name); me.vertices.add(len(A)); me.vertices.foreach_set('co', A.astype(np.float32).ravel()); me.loops.add(len(lp)); me.loops.foreach_set('vertex_index', lp); me.polygons.add(len(st)); me.polygons.foreach_set('loop_start', st); me.update(calc_edges=True); me.materials.append(m)
    if smooth: me.shade_smooth()
    return link(D.objects.new(name, me))
def TRS(p, s=1.0, R=None):
    M_ = np.eye(4); M_[:3, :3] = (np.eye(3) if R is None else np.array(R))*np.array(s); M_[:3, 3] = p; return M_
def dots(pts, r, col, e=3.0, name='dots', sub=1):
    """glowing points; r = number or list"""
    V, F = ico(1.0, sub); r = np.broadcast_to(r, len(pts)); return many(name, V, F, [TRS(p, q) for p, q in zip(pts, r)], glow(col, e))
def glow(c, e): 
    m = plain(c, .5, 0.0, e); m.cycles.emission_sampling = 'NONE'; return m
def water(col='#1c4a4a', deep='#0d2b30', sc=1.0, bump=.35, rough=.04, speed=.5, rings=None):
    """rippled water; rings = [(x, y)] adds spreading circles around those points"""
    N = Nodes('water'); co = N.coord('Object'); mp = N.n('Mapping'); N.l(co, mp.inputs[0]); mp.inputs['Scale'].default_value = (sc*.55, sc*1.5, 1); n1 = N.n('TexNoise', noise_dimensions='4D'); n1.inputs['Scale'].default_value = .9; n1.inputs['Detail'].default_value = 5; n1.inputs['Roughness'].default_value = .55; N.l(mp.outputs[0], n1.inputs['Vector']); w = n1.inputs['W']; w.default_value = 0; w.keyframe_insert('default_value', frame=1); w.default_value = speed*20; w.keyframe_insert('default_value', frame=601)
    fcl(N.t); h = n1.outputs[0]
    if rings:
        sep = N.n('SeparateXYZ'); N.l(co, sep.inputs[0]); M_ = lambda op, a, b=None: (lambda x: ([N.l(v, x.inputs[i]) if hasattr(v, 'links') else setattr(x.inputs[i], 'default_value', v) for i, v in enumerate((a, b)) if v is not None], x.outputs[0])[1])(N.n('Math', operation=op)); ph = N.n('Value'); ph.outputs[0].default_value = 0; ph.outputs[0].keyframe_insert('default_value', frame=1); ph.outputs[0].default_value = 150; ph.outputs[0].keyframe_insert('default_value', frame=601); fcl(N.t)
        for x, y in rings: dx, dy = M_('SUBTRACT', sep.outputs[0], x), M_('SUBTRACT', sep.outputs[1], y); d = M_('SQRT', M_('ADD', M_('MULTIPLY', dx, dx), M_('MULTIPLY', dy, dy))); a = M_('MULTIPLY', M_('SINE', M_('SUBTRACT', M_('MULTIPLY', d, 13), ph.outputs[0])), M_('DIVIDE', .55, M_('ADD', 1.0, M_('MULTIPLY', d, 1.1)))); h = M_('ADD', h, a)
    b = N.n('Bump'); b.inputs[0].default_value = bump; b.inputs['Distance'].default_value = .12; N.l(h, b.inputs['Height']); N.set(Base_Color=N.mix(N.ramp(n1.outputs[0], .3, .75), srgb(deep), srgb(col)), Roughness=rough, IOR=1.33, Specular_IOR_Level=.8, Normal=b.outputs[0]); return N.m
def fcl(id_):
    for l in id_.animation_data.action.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for f in cb.fcurves: [setattr(k, 'interpolation', 'LINEAR') for k in f.keyframe_points]
def land(xr, yr, h, m, n=500, name='land'):
    X, Y = np.meshgrid(np.linspace(*xr, n), np.linspace(*yr, n)); return grid(name, X, Y, h(X, Y), m)
def ground(a, b, sa, sb, ta='#ffffff', tb='#ffffff', big=.08, bump=.6):
    """two scans mixed by large noise"""
    N = Nodes('ground'); f = N.ramp(N.noise(big, 6), .42, .60); c = N.mix(f, N.mix(1.0, N.tex(f'{PH}/{a}_diff.jpg', N.mapped(1/sa)), srgb(ta), 'MULTIPLY'), N.mix(1.0, N.tex(f'{PH}/{b}_diff.jpg', N.mapped(1/sb)), srgb(tb), 'MULTIPLY')); nm = N.n('NormalMap'); nm.inputs[0].default_value = bump; N.l(N.tex(f'{PH}/{a}_nor.jpg', N.mapped(1/sa), True), nm.inputs[1]); N.set(Base_Color=c, Roughness=.9, Specular_IOR_Level=.2, Normal=nm.outputs[0]); return N.m
fb = lambda X, Y, L, o=4, s=0: sum(vnoise(np.asarray(X, float)/L*2**k+7.3*s, np.asarray(Y, float)/L*2**k-3.1*s, s+k)[0]*.5**(k+1) for k in range(o))-.5+.5**(o+1)

"""Real-looking buildings in metres: free footprints (curves, notches, setbacks), slab edges, recessed windows with rooms behind the glass,
balconies with glass rails, fins, louvres, ledges, AC units, roof plant. Floors are built once and tiled, so a 50-storey tower costs under a second.
Facade UVs are metres (u along the wall, v up). Footprints are counter-clockwise lists of (x, y)."""
from real import *
# ------------------------------------------------------------------ mesh collector
class Geo:
    def __init__(s): s.V, s.F, s.M, s.U, s.nv = [], [], [], [], 0; s.mats = []
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def quads(s, V, m, uv=None):
        """V = (n,4,3)"""
        V = np.asarray(V, float); n = len(V)
        if not n: return
        s.V.append(V.reshape(-1, 3)); s.F.append(np.arange(n*4).reshape(-1, 4)+s.nv); s.nv += n*4; s.M.append(np.full(n, s.mi(m))); s.U.append(np.zeros((n, 4, 2)) if uv is None else np.asarray(uv, float))
    def obox(s, P, u, o, u0, u1, o0, o1, z0, z1, m):
        """boxes in a wall frame: P = corner of the wall, u = along, o = outwards (2D unit vectors); all limits may be arrays"""
        a = np.broadcast_arrays(*[np.asarray(x, float) for x in (u0, u1, o0, o1, z0, z1)]); a = [x.ravel() for x in a]; n = len(a[0])
        if not n: return
        u, o, P = [np.asarray(x, float) for x in (u, o, P)]; C_ = []
        for iu, io, iz in ((0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1)):
            xy = P[None]+a[iu][:, None]*u+a[2+io][:, None]*o; C_.append(np.concatenate([xy, a[4+iz][:, None]], 1))
        C_ = np.stack(C_, 1); fl = u[0]*o[1]-u[1]*o[0] < 0; Q = []
        for f in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): Q.append(C_[:, f[::-1] if fl else f])
        s.quads(np.concatenate(Q), m)
    def cyls(s, P0, P1, r, m, k=8):
        P0, P1 = np.atleast_2d(np.asarray(P0, float)), np.atleast_2d(np.asarray(P1, float)); d = P1-P0; L = np.linalg.norm(d, axis=1, keepdims=True); d = d/np.maximum(L, 1e-9); a = np.where(np.abs(d[:, 2:3]) < .9, [[0,0,1.0]], [[1.0,0,0]]); x = np.cross(a, d); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(d, x); t = np.arange(k+1)*2*PI/k; r = np.broadcast_to(np.asarray(r, float), len(P0))[:, None, None]
        R = (x[:, None]*np.cos(t)[None, :, None]+y[:, None]*np.sin(t)[None, :, None])*r; A, B = P0[:, None]+R, P1[:, None]+R; s.quads(np.stack([A[:, :-1], A[:, 1:], B[:, 1:], B[:, :-1]], 2).reshape(-1, 4, 3), m)
        for E_, c, fl in ((A, P0, 1), (B, P1, 0)): q = np.stack([np.repeat(c[:, None], k, 1), E_[:, :-1], E_[:, 1:], E_[:, 1:]], 2).reshape(-1, 4, 3); s.quads(q[:, ::-1] if fl else q, m)
    def bars(s, P0, P1, w, h, m, up=(0,0,1)):
        """square steel members from P0 to P1, w wide and h deep"""
        P0, P1 = np.atleast_2d(np.asarray(P0, float)), np.atleast_2d(np.asarray(P1, float)); d = P1-P0; d = d/np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); up = np.broadcast_to(np.asarray(up, float), d.shape); up = np.where(np.abs((d*up).sum(1, keepdims=True)) > .95, [[1.0,.01,0]], up); x = np.cross(d, up); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(x, d); w, h = [np.broadcast_to(np.asarray(q, float), len(P0))[:, None]/2 for q in (w, h)]
        c = [P+a*x*w+b*y*h for P in (P0, P1) for a, b in ((-1,-1),(1,-1),(1,1),(-1,1))]; c = np.stack(c, 1); s.quads(np.concatenate([c[:, f] for f in ((0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3))]), m)
    def slab(s, P, z0, z1, m, mt=None, uv=True):
        """prism over any footprint, z0/z1 may be arrays (floors)"""
        P = np.asarray(P, float); n = len(P); z0, z1 = np.atleast_1d(np.asarray(z0, float)), np.atleast_1d(np.asarray(z1, float)); Q = np.roll(P, -1, 0); L = np.r_[0, np.cumsum(np.linalg.norm(Q-P, axis=1))]
        for a, b in zip(z0, z1):
            V = np.stack([np.c_[P, np.full(n, a)], np.c_[Q, np.full(n, a)], np.c_[Q, np.full(n, b)], np.c_[P, np.full(n, b)]], 1); U = np.stack([np.c_[L[:-1], np.full(n, a)], np.c_[L[1:], np.full(n, a)], np.c_[L[1:], np.full(n, b)], np.c_[L[:-1], np.full(n, b)]], 1); s.quads(V, m, U)
        t = tris(P); T = P[t]
        for zz, fl in [(a, 1) for a in z0]+[(b, 0) for b in z1]:
            q = np.concatenate([T, np.full(T.shape[:2]+(1,), zz)], -1); q = q[:, [0, 1, 2, 2]]; s.quads(q[:, ::-1] if fl else q, mt or m)
    def mesh(s, name, smooth=False):
        V = np.concatenate(s.V).astype(np.float32); Fc = np.concatenate(s.F).astype(np.int32); U = np.concatenate(s.U).astype(np.float32); M = np.concatenate(s.M).astype(np.int32); tri = np.all(np.abs(V[Fc[:, 2]]-V[Fc[:, 3]]) < 1e-7, 1)|np.all(np.abs(V[Fc[:, 0]]-V[Fc[:, 1]]) < 1e-7, 1)
        t2 = np.where(np.all(np.abs(V[Fc[:, 0]]-V[Fc[:, 1]]) < 1e-7, 1)[:, None], [[1, 2, 3]], [[0, 1, 2]]); q = ~tri; idx = np.concatenate([Fc[q].ravel(), np.take_along_axis(Fc[tri], t2[tri], 1).ravel()]); uv = np.concatenate([U[q].reshape(-1, 2), np.take_along_axis(U[tri], t2[tri][..., None], 1).reshape(-1, 2)]); lt = np.r_[np.full(q.sum(), 4), np.full(tri.sum(), 3)]; ls = np.r_[0, np.cumsum(lt)[:-1]].astype(np.int32)
        me = D().meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(idx)); me.loops.foreach_set('vertex_index', idx); me.polygons.add(len(lt)); me.polygons.foreach_set('loop_start', ls); me.polygons.foreach_set('material_index', np.concatenate([M[q], M[tri]])); me.polygons.foreach_set('use_smooth', np.zeros(len(lt), bool)); me.uv_layers.new().data.foreach_set('uv', uv.ravel()); [me.materials.append(m) for m in s.mats]; me.update(); o = link(D().objects.new(name, me)); o['uvok'] = 1; return o
def tris(P):
    from mathutils.geometry import tessellate_polygon
    return np.array(tessellate_polygon([[Vector((*p, 0)) for p in P]]))[:, ::1] if area2(P) > 0 else np.array(tessellate_polygon([[Vector((*p, 0)) for p in P]]))[:, ::-1]
def area2(P): P = np.asarray(P); Q = np.roll(P, -1, 0); return float((P[:, 0]*Q[:, 1]-P[:, 1]*Q[:, 0]).sum())
def offset(P, d):
    """footprint pushed outwards by d (mitred)"""
    P = np.asarray(P, float); a, b = np.roll(P, 1, 0), np.roll(P, -1, 0); n1, n2 = P-a, b-P; n1 = np.c_[n1[:, 1], -n1[:, 0]]/np.linalg.norm(n1, axis=1, keepdims=True); n2 = np.c_[n2[:, 1], -n2[:, 0]]/np.linalg.norm(n2, axis=1, keepdims=True); m = n1+n2; return P+m*(2*d/np.maximum((m**2).sum(1, keepdims=True), .5))
def rounded(P, r, k=6):
    """round chosen corners: r = one radius or a list"""
    P = np.asarray(P, float); n = len(P); r = [r]*n if np.isscalar(r) else r; O = []
    for i in range(n):
        p, a, b = P[i], P[i-1], P[(i+1) % n]
        if not r[i]: O.append(p); continue
        u, v = (a-p)/np.linalg.norm(a-p), (b-p)/np.linalg.norm(b-p); s, e = p+u*r[i], p+v*r[i]; c = p+(u+v)*r[i]; w0 = math.atan2(*(s-c)[::-1]); w1 = math.atan2(*(e-c)[::-1]); dw = (w1-w0+PI) % (2*PI)-PI; O += [c+r[i]*np.array([math.cos(w0+dw*t), math.sin(w0+dw*t)]) for t in np.linspace(0, 1, k+1)]
    return np.array(O)
rect = lambda w, d, x=0, y=0: np.array([(x-w/2, y-d/2), (x+w/2, y-d/2), (x+w/2, y+d/2), (x-w/2, y+d/2)], float)
def notched(w, d, nx, ny, kx=0, ky=0, kd=0):
    """cross-shaped plan: corners cut by nx, ny; optional recess (width kx, depth kd) in the long sides"""
    a, b = w/2, d/2; S = [(-a+nx,-b)]+([(-kx/2,-b),(-kx/2,-b+kd),(kx/2,-b+kd),(kx/2,-b)] if kx else [])+[(a-nx,-b),(a-nx,-b+ny),(a,-b+ny)]; S += [(a,b-ny),(a-nx,b-ny),(a-nx,b)]+([(kx/2,b),(kx/2,b-kd),(-kx/2,b-kd),(-kx/2,b)] if kx else [])+[(-a+nx,b),(-a+nx,b-ny),(-a,b-ny),(-a,-b+ny),(-a+nx,-b+ny)]; return np.array(S, float)
# ------------------------------------------------------------------ materials
_MEAN = {}
def scn(n, name, size, target, k=1.0, vec=None, two=True, big=3.3):
    """photo scan re-toned so that its average is exactly `target` (hex or socket) while all of its real contrast stays. k = contrast. returns colour, roughness, height"""
    import cv2
    if name not in _MEAN: i = cv2.imread(PH+name+'_diff.jpg')[..., ::-1]; i = cv2.resize(i, (256, 256), interpolation=cv2.INTER_AREA)/255.0; i = np.where(i <= .04045, i/12.92, ((i+.055)/1.055)**2.4); _MEAN[name] = i.reshape(-1, 3).mean(0)
    v = vec or n.coord('Object', 1/size); c = n.tex(PH+name+'_diff.jpg', v, True, 'BOX').outputs[0]; r = n.tex(PH+name+'_rough.jpg', v, False, 'BOX').outputs[0]; h = n.tex(PH+name+'_disp.jpg', v, False, 'BOX').outputs[0]
    if two: c2 = n.tex(PH+name+'_diff.jpg', n.coord('Object', 1/(size*big), (0,0,.6)), True, 'BOX').outputs[0]; c = n.mix(.42, c, c2)
    m = _MEAN[name]; q = n.add('Mix', data_type='RGBA', blend_type='MULTIPLY'); q.inputs[0].default_value = 1; n.set(q.inputs[6], c); q.inputs[7].default_value = tuple(1/x for x in m)+(1,)
    c = q.outputs[2] if k == 1 else n.mix(k, (1,1,1,1), q.outputs[2]); return n.mix(1.0, c, srgb(target) if isinstance(target, str) else target, 'MULTIPLY'), r, h
def rgm(n, v, a, b): m = n.add('MapRange'); n.set(m.inputs[0], v); m.inputs[1].default_value, m.inputs[2].default_value = a, b; m.interpolation_type = 'SMOOTHSTEP'; return m.outputs[0]
def roomglass(bay=3.0, fh=3.5, tint='#8fb0ba', refl=.9, lit=.25, blind=.5, depth=5.0, warm=1.0, wob=.006, home=True, dirt=.12, amb=.34):
    """window glass over furnished dark rooms (interior mapping), blinds and curtains, and slightly uneven panes that break up the reflection"""
    def f():
        n = N('rglass'); M = n.math; uv = n.add('SeparateXYZ'); n.l.new(n.coord('UV'), uv.inputs[0]); U, V = M('DIVIDE', uv.outputs[0], bay), M('DIVIDE', uv.outputs[1], fh); iu, iv = M('FLOOR', U), M('FLOOR', V); px, py = M('MULTIPLY', M('FRACT', U), bay), M('MULTIPLY', M('FRACT', V), fh)
        cb = n.add('CombineXYZ'); n.set(cb.inputs[0], iu); n.set(cb.inputs[1], iv); n.set(cb.inputs[2], M('MULTIPLY', n.add('ObjectInfo').outputs['Random'], 97.0)); wn = n.add('TexWhiteNoise'); n.l.new(cb.outputs[0], wn.inputs['Vector']); r = wn.outputs['Value']; rs = n.add('SeparateColor'); n.l.new(wn.outputs['Color'], rs.inputs[0]); r1, r2, r3 = rs.outputs[0], rs.outputs[1], rs.outputs[2]
        g = n.add('NewGeometry'); DOT = lambda a, b: (lambda d: (setattr(d, 'operation', 'DOT_PRODUCT'), n.l.new(a, d.inputs[0]), n.l.new(b, d.inputs[1]), d.outputs['Value'])[3])(n.add('VectorMath')); z = n.add('CombineXYZ'); z.inputs[2].default_value = 1; cr = n.add('VectorMath'); cr.operation = 'CROSS_PRODUCT'; n.l.new(z.outputs[0], cr.inputs[0]); n.l.new(g.outputs['Normal'], cr.inputs[1]); I = g.outputs['Incoming']
        dz = M('MAXIMUM', DOT(I, g.outputs['Normal']), .06); dx = M('MULTIPLY', DOT(I, cr.outputs[0]), -1.0); dy = M('MULTIPLY', DOT(I, z.outputs[0]), -1.0); A = lambda v: M('MAXIMUM', M('ABSOLUTE', v), .001)
        gt = lambda a, b: M('GREATER_THAN', a, b); lt = lambda a, b: M('LESS_THAN', a, b); sel = lambda c, a, b: M('ADD', M('MULTIPLY', c, a), M('MULTIPLY', M('SUBTRACT', 1.0, c), b))
        tx = M('DIVIDE', sel(gt(dx, 0), M('SUBTRACT', bay, px), px), A(dx)); ty = M('DIVIDE', sel(gt(dy, 0), M('SUBTRACT', fh, py), py), A(dy)); tz = M('DIVIDE', depth, dz); t = M('MINIMUM', tz, M('MINIMUM', tx, ty)); hx, hy, hz = [M('ADD', p_, M('MULTIPLY', d_, t)) for p_, d_ in ((px, dx), (py, dy))]+[M('MULTIPLY', dz, t)]
        isy = M('MULTIPLY', lt(ty, tx), lt(ty, tz)); ceil = M('MULTIPLY', isy, gt(dy, 0)); flr = M('MULTIPLY', isy, lt(dy, 0)); wallc = n.mix(r2, srgb('#d8c6a6'), srgb('#b9c3c4')) if home else srgb('#c4c8c9'); c = n.mix(flr, wallc, n.mix(r3, srgb('#6b4a30'), srgb('#8d8474')))
        fx, fz = M('FRACT', M('DIVIDE', hx, 1.5)), M('FRACT', M('DIVIDE', hz, 1.5)); pan = M('MULTIPLY', M('MULTIPLY', gt(fx, .25), lt(fx, .72)), M('MULTIPLY', gt(fz, .2), lt(fz, .8))); on = lt(r, lit); c = n.mix(ceil, c, n.mix(M('MULTIPLY', pan, on), srgb('#c9c6be'), (5, 4.1, 2.9, 1)))
        fur = M('MULTIPLY', lt(hy, M('ADD', .55, M('MULTIPLY', r2, .75))), gt(M('SINE', M('ADD', M('MULTIPLY', hx, 3.1), M('MULTIPLY', r3, 30.0))), -.15)); fur = M('MULTIPLY', fur, M('SUBTRACT', 1.0, isy)); c = n.mix(fur, c, n.mix(r1, srgb('#3a2c22'), srgb('#56616a')))
        fall = M('SUBTRACT', 1.0, M('MULTIPLY', M('DIVIDE', hz, depth), .82)); br = M('MULTIPLY', fall, sel(on, .95*warm, amb))
        bl = M('MULTIPLY', gt(r1, 1-blind), 1.0); dr = M('MULTIPLY', fh, M('SUBTRACT', 1.0, M('MULTIPLY', r3, .75))); cu = M('MULTIPLY', gt(r3, .5), M('MAXIMUM', lt(px, M('MULTIPLY', bay, .30)), gt(px, M('MULTIPLY', bay, .72)))) if home else 0.0; cov = M('MAXIMUM', M('MULTIPLY', bl, gt(py, dr)), M('MULTIPLY', bl, cu)); cc = n.mix(r2, srgb('#d9d0bd'), srgb('#a89f92')); fold = M('SINE', M('MULTIPLY', px, 42.0)) if home else M('SINE', M('MULTIPLY', py, 70.0)); cc = n.mix(M('MULTIPLY', M('ADD', fold, 1.0), .18), cc, srgb('#50483e'))
        em = n.mix(1.0, c, srgb(tint), 'MULTIPLY'); em = n.mix(cov, em, (0,0,0,1)); base = n.mix(cov, srgb('#050709'), n.mix(.75, cc, srgb(tint), 'MULTIPLY'))
        ds = rgm(n, n.noise(.9, 5, .7, n.coord('Object', (1,1,.12))), .45, .8); base = n.mix(M('MULTIPLY', ds, dirt), base, srgb('#8f8878'))
        tl = n.add('CombineXYZ'); [n.set(tl.inputs[i], M('MULTIPLY', M('SUBTRACT', q, .5), 2*wob)) for i, q in enumerate((r1, r2, r3))]; wv = n.add('TexNoise'); wv.inputs['Scale'].default_value = .55; wv.inputs['Detail'].default_value = 1; n.l.new(n.coord('Object'), wv.inputs['Vector']); w2 = n.add('VectorMath'); w2.operation = 'SUBTRACT'; n.l.new(wv.outputs['Color'], w2.inputs[0]); w2.inputs[1].default_value = (.5,.5,.5); w3 = n.add('VectorMath'); w3.operation = 'SCALE'; n.l.new(w2.outputs[0], w3.inputs[0]); w3.inputs['Scale'].default_value = wob*1.6
        a1 = n.add('VectorMath'); n.l.new(g.outputs['Normal'], a1.inputs[0]); n.l.new(tl.outputs[0], a1.inputs[1]); a2 = n.add('VectorMath'); n.l.new(a1.outputs[0], a2.inputs[0]); n.l.new(w3.outputs[0], a2.inputs[1]); nn = n.add('VectorMath'); nn.operation = 'NORMALIZE'; n.l.new(a2.outputs[0], nn.inputs[0])
        n.p(Base_Color=base, Roughness=M('ADD', .025, M('MULTIPLY', ds, .10)), IOR=1.45+.9*refl, Specular_IOR_Level=.5, Specular_Tint=srgb(tint) if refl > .7 else (1,1,1,1), Emission_Color=em, Emission_Strength=M('MULTIPLY', br, .55), Normal=nn.outputs[0]); return quiet(n.m)
    return pmat(('rglass', bay, fh, tint, refl, lit, blind, depth, warm, wob, home, dirt, amb), f)
def wpaint(c='#e9e2d3', c2=None, scanm='white_rough_plaster', size=3.0, stain=.45, rough=.82, var=()):
    """painted plaster: fine texture, rain streaks that start at ledges, soft patches, sun-faded. var = colours picked per instance"""
    def f():
        n = N('wpaint'); M = n.math; o = n.coord('Object'); b = srgb(c)
        if var:
            R = n.add('ValToRGB'); R.color_ramp.interpolation = 'CONSTANT'; e = R.color_ramp.elements
            while len(e) < len(var): e.new(.5)
            for i, q in enumerate(var): e[i].position = i/len(var); e[i].color = srgb(q)
            n.l.new(n.add('ObjectInfo').outputs['Random'], R.inputs[0]); b = R.outputs[0]
        cc, r, h = scn(n, scanm, size, b, .9); t3, _, _ = scn(n, 'damaged_plaster', 9.0, b, .8, None, False); cc = n.mix(.38*min(1, stain+.35), cc, t3); pt = rgm(n, n.noise(.16, 5, .62, o), .42, .72); cc = n.mix(M('MULTIPLY', pt, .16+.25*stain), cc, n.mix(.5, b, srgb('#7b705f'), 'MULTIPLY'))
        st = rgm(n, n.noise(1.0, 5, .7, n.coord('Object', (1.5,1.5,.055))), .50, .76); cc = n.mix(M('MULTIPLY', st, stain), cc, srgb('#5b5347')); n.p(Base_Color=cc, Roughness=rough, Specular_IOR_Level=.3); n.bump(h, .5, .012); return n.m
    return pmat(('wpaint', c, c2, scanm, size, stain, rough, var), f)
def alum(c='#c3c7ca', r=.34, k=.85): return pmat(('alum', c, r, k), lambda: (lambda n: (n.p(Base_Color=n.mix(n.math('MULTIPLY', n.ramp(n.noise(.7, 5, .7, n.coord('Object', (1,1,.15))), .45, .75), .3), srgb(c), srgb('#6a6760')), Roughness=n.math('ADD', r, n.math('MULTIPLY', n.noise(2.0, 4, .6, n.coord()), .18)), Metallic=k), n.m)[1])(N('alum')))
def railglass(c='#9fc2bd'):
    """balcony glass: see-through, green edge, sky reflection"""
    def f():
        n = N('railg'); n.n.remove(n.b); t = n.add('BsdfTransparent'); t.inputs[0].default_value = srgb(c); g = n.add('BsdfGlossy'); g.inputs['Roughness'].default_value = .03; lw = n.add('LayerWeight'); lw.inputs[0].default_value = .45; m = n.add('MixShader'); n.set(m.inputs[0], n.math('ADD', n.math('MULTIPLY', n.math('POWER', lw.outputs['Facing'], 3.0), .7), .10, True)); n.l.new(t.outputs[0], m.inputs[1]); n.l.new(g.outputs[0], m.inputs[2]); n.l.new(m.outputs[0], n.out.inputs[0]); return n.m
    return pmat(('railg', c), f)
def roofdeck(c='#d6d0c4'):
    def f():
        n = N('rdeck'); M = n.math; t, r, h = scn(n, 'concrete_floor_02', 6, c, 1.0); t2, _, _ = scn(n, 'rough_concrete', 11, c, 1.0); t = n.mix(.45, t, t2); w = rgm(n, n.noise(.22, 6, .68), .46, .66); t = n.mix(M('MULTIPLY', w, .5), t, srgb('#5a5347')); ck = n.add('TexBrick'); ck.inputs['Scale'].default_value = 1.0; ck.inputs['Brick Width'].default_value = 1.2; ck.inputs['Row Height'].default_value = 1.2; ck.offset = 0; ck.inputs['Mortar Size'].default_value = .012; n.l.new(n.coord('Object'), ck.inputs['Vector']); t = n.mix(M('MULTIPLY', ck.outputs['Fac'], .5), t, srgb('#55504a')); n.p(Base_Color=t, Roughness=M('SUBTRACT', .9, M('MULTIPLY', w, .25))); n.bump(h, .3, .03); return n.m
    return pmat(('rdeck', c), f)
# ------------------------------------------------------------------ facade programs. each draws one wall of one section, all floors at once
class Wall:
    def __init__(s, g, A, B, z, fh): s.g, s.A, s.B = g, np.asarray(A, float), np.asarray(B, float); d = s.B-s.A; s.L = float(np.linalg.norm(d)); s.u = d/s.L; s.o = np.array([s.u[1], -s.u[0]]); s.z = np.asarray(z, float); s.fh = fh
    def lim(s, o0, o1):
        """wall ends stop 5 mm short: two walls meeting at a corner must not share a face (renders black)"""
        return (.005, s.L-.005) if np.max(o1) <= .001 else (-9, s.L+9)
    def b(s, u0, u1, o0, o1, z0, z1, m, fl=None):
        """box repeated on every floor (or fl); u0/u1 arrays give a row of boxes"""
        z = s.z if fl is None else s.z[fl]; u0, u1 = np.clip(np.atleast_1d(np.asarray(u0, float)), *s.lim(o0, o1)), np.clip(np.atleast_1d(np.asarray(u1, float)), *s.lim(o0, o1)); s.g.obox(s.A, s.u, s.o, np.tile(u0, len(z)), np.tile(u1, len(z)), o0, o1, np.repeat(z, len(u0))+z0, np.repeat(z, len(u0))+z1, m)
    def col(s, u0, u1, o0, o1, m, a=0, b=0): s.g.obox(s.A, s.u, s.o, u0, u1, o0, o1, s.z[0]+a, s.z[-1]+s.fh+b, m)
def cells(L, bay): n = max(1, int(round(L/bay))); return n, np.arange(n)*L/n, L/n
def curtain(w, K, bay=1.5, span=.85, fin=0, finm=None, fine=True):
    n, x, bw = cells(w.L, bay); w.b(0, w.L, -.06, .03, -.15, span-.15, K['span']); w.b(0, w.L, 0, .07, span-.20, span-.13, K['alu']); w.b(0, w.L, 0, .07, -.18, -.11, K['alu'])
    w.col(x[1:]-.03 if n > 1 else [], x[1:]+.03 if n > 1 else [], 0, .11, K['alu'])
    if fine: w.b(0, w.L, 0, .05, 2.55, 2.60, K['alu'])
    if fin: k = np.arange(0, n+1, fin)*bw; w.col(np.maximum(k-.06, 0), np.minimum(k+.06, w.L), .08, .55, finm or K['trim'], -.2, .9)
def punch(w, K, bay=3.2, ww=.58, sill=.85, head=.55, ac=.3, seed=0, frame=.06, shade=.5, fine=True, tall=0):
    """wall with recessed windows, sills, sunshades, AC units"""
    n, x, bw = cells(w.L, bay); q = np.random.default_rng(seed); a, b = x+bw*(1-ww)/2, x+bw*(1+ww)/2; H = w.fh; W_ = K['wall']
    w.b(np.r_[0, b], np.r_[a, w.L], -.30, 0, 0, H, W_); w.b(a, b, -.30, 0, 0, sill if not tall else .12, W_); w.b(a, b, -.30, 0, H-head, H, W_); w.b(a-.08, b+.08, -.05, .10, (sill if not tall else .12)-.07, (sill if not tall else .12), K['trim'])
    if shade: w.b(a-.15, b+.15, 0, shade, H-head, H-head+.09, K['trim'])
    z0, z1 = sill if not tall else .12, H-head; w.b(a, a+frame, -.24, -.16, z0, z1, K['alu']); w.b(b-frame, b, -.24, -.16, z0, z1, K['alu']); w.b((a+b)/2-frame/2, (a+b)/2+frame/2, -.24, -.16, z0, z1, K['alu']); w.b(a, b, -.24, -.16, z1-frame, z1, K['alu'])
    if fine: w.b(a, b, -.24, -.17, z0+(z1-z0)*.72, z0+(z1-z0)*.72+.05, K['alu'])
    if ac:
        for f in range(len(w.z)):
            k = np.nonzero(q.random(n) < ac)[0]
            if len(k): u = b[k]-.9-q.random(len(k))*.2; acunit(w, u, .0, f, K)
def acunit(w, u, z, f, K, o=.12): fl = [f]; w.b(u, u+.84, o, o+.32, z+.10, z+.68, K['ac'], fl); w.b(u+.10, u+.56, o+.32, o+.335, z+.17, z+.61, K['dark'], fl); w.b(u+.05, u+.09, 0, o+.3, z+.02, z+.10, K['dark'], fl); w.b(u+.75, u+.79, 0, o+.3, z+.02, z+.10, K['dark'], fl)
def balcony(w, K, bay=4.2, dp=1.6, rail='glass', fins=True, seed=0, fine=True, skip=0, laundry=.2):
    """deep balconies: slab, soffit, rail, side fins, sliding doors with frames behind"""
    n, x, bw = cells(w.L, bay); q = np.random.default_rng(seed); H = w.fh; k = np.arange(n); k = k[(k % skip) != skip-1] if skip else k; a, b = x[k]+.10, x[k]+bw-.10
    w.b(0, w.L, -.30, 0, H-.45, H, K['wall']); w.b(x, x+.32, -.30, 0, 0, H, K['wall']); w.b(x+bw-.32, x+bw, -.30, 0, 0, H, K['wall']); w.b(x+.32, x+bw-.32, -.30, -.14, 0, .10, K['trim'])
    for t in (.32, .5, .68): w.b(x+bw*t-.035, x+bw*t+.035, -.25, -.15, .1, H-.45, K['alu'])
    w.b(a, b, 0, dp, -.16, .04, K['trim'])
    if rail == 'glass': w.b(a+.04, b-.04, dp-.07, dp-.05, .08, 1.02, K['rglass']); w.b(a+.02, b-.02, dp-.09, dp-.02, 1.02, 1.09, K['alu']); w.b(np.r_[a+.04, b-.06], np.r_[a+.06, b-.04], .05, dp-.05, .08, 1.02, K['rglass'])
    elif rail == 'wall': w.b(a, b, dp-.12, dp, .0, .95, K['wall']); w.b(np.r_[a, b-.10], np.r_[a+.10, b], 0, dp, 0, .95, K['wall']); w.b(a, b, dp-.14, dp+.02, .95, 1.02, K['trim'])
    else: w.b(a, b, dp-.08, dp-.03, 1.0, 1.06, K['dark']); [w.b(u+.03, u+.05, dp-.07, dp-.04, .04, 1.0, K['dark']) for u in np.concatenate([np.arange(p, r, .16 if fine else .4) for p, r in zip(a, b)])[None]]; w.b(np.r_[a, b-.05], np.r_[a+.05, b], .03, dp-.03, 1.0, 1.06, K['dark'])
    if fins: w.col(x[k], x[k]+.18, 0, dp+.05, K['acc'])
    for f in range(len(w.z)):
        j = np.nonzero(q.random(len(a)) < .5)[0]; len(j) and acunit(w, a[j]+.25, .0, f, K, .25)
        j = np.nonzero(q.random(len(a)) < laundry)[0]; [w.b(a[i]+bw*.45, a[i]+bw*.45+q.uniform(.5, 1.2), dp-.03, dp+.01, .35, 1.12, K['cloth'][int(q.integers(len(K['cloth'])))], [f]) for i in j]
def louvre(w, K, step=.22): H = w.fh; z = np.arange(.05, H, step); [w.b(.12, w.L-.12, -.10, .04, q, q+.05, K['alu']) for q in z]; w.b(0, .12, -.3, .05, 0, H, K['wall']); w.b(w.L-.12, w.L, -.3, .05, 0, H, K['wall']); w.b(0, w.L, -.32, -.30, 0, H, K['dark'])
def solid(w, K, groove=3.0, m=None): n, x, bw = cells(w.L, groove); w.b(x+.012, x+bw-.012, -.3, 0, .012, w.fh, m or K['wall']); w.b(0, w.L, -.3, -.02, 0, w.fh, K['dark'])
PROG = dict(curtain=curtain, punch=punch, balcony=balcony, louvre=louvre, solid=solid)
# ------------------------------------------------------------------ whole building
def kit(wall='#e9e2d3', trim='#f3f0e8', acc='#6a5245', glass=dict(), span='#2f4650', var=(), stain=.4, rail='#9fc2bd'):
    return dict(wall=wpaint(wall, var=var, stain=stain), trim=wpaint(trim, stain=stain*.8), acc=wpaint(acc, stain=.25), alu=alum(), span=simple(span, .12, .35, coat=.6, name='spn'+span), glass=roomglass(**glass), rglass=railglass(rail), ac=simple('#e2e1da', .45, name='acu', bump=.1), dark=simple('#23272b', .5, .4, name='drk'), roof=roofdeck(), cloth=[simple(c, .9, name='cl'+c) for c in ('#8f4540','#3f5d7c','#bfa468','#d8d4ca','#5f7d68')], tank=simple('#1b1d20', .5, name='tnk', bump=.15), tank2=simple('#e9e7e0', .5, name='tnk2', bump=.15), pipe=alum('#9a9d9c', .5, .5))
def section(g, P, z0, nf, fh, K, prog, ledge=None, inset=.16, body=None):
    """one run of equal floors over footprint P. prog(i, length, direction) -> (name, options) for wall i"""
    z = z0+np.arange(nf)*fh; body(offset(P, -inset), z0, z0+nf*fh) if body else g.slab(offset(P, -inset), [z0], [z0+nf*fh], K['glass'], K['roof']); n = len(P)
    if ledge: e, t0, t1, m = ledge; g.slab(offset(P, e), z+t0, z+t1, K[m])
    for i in range(n):
        A, B = P[i], P[(i+1) % n]; L = float(np.linalg.norm(B-A))
        if L < .05: continue
        nm, op = prog(i, L, B-A)
        if nm: PROG[nm](Wall(g, A, B, z, fh), K, **op)
    return z0+nf*fh
def parapet(g, P, z, h, K, th=.22, m='wall', rail=False):
    n = len(P)
    for i in range(n): w = Wall(g, P[i], P[(i+1) % n], [z], h); w.b(-.0, w.L, -th, 0, 0, h, K[m]); w.b(-.04, w.L+.04, -th-.05, .05, h, h+.09, K['trim']); rail and (w.b(0, w.L, -.14, -.09, h+.5, h+.55, K['alu']), w.b(np.arange(.5, w.L, 1.8)-.02, np.arange(.5, w.L, 1.8)+.02, -.14, -.09, h, h+.55, K['alu']))
def plant(g, P, z, K, seed=0, n=10, room=True, k=.62, block=None):
    """things on the roof: lift room, tanks, chillers, ducts, pipes, solar, aerials"""
    q = np.random.default_rng(seed); P = np.asarray(P); lo, hi = P.min(0)*k, P.max(0)*k; X, Y = (1.0, 0.0), (0.0, 1.0); used = [] if block is None else [block]
    def free(x, y, a, b):
        if any(abs(x-u[0]) < (a+u[2])/2+.5 and abs(y-u[1]) < (b+u[3])/2+.5 for u in used): return False
        used.append((x, y, a, b)); return True
    bx = lambda x, y, a, b, z0, z1, m: g.obox((x, y), X, Y, -a/2, a/2, -b/2, b/2, z+z0, z+z1, K[m])
    if room:
        x, y = q.uniform(-.12, .12, 2)*(hi-lo); a, b = min(8.5, (hi-lo)[0]*.5), min(6.5, (hi-lo)[1]*.55); used.append((x, y, a, b)); bx(x, y, a, b, 0, 3.4, 'wall'); bx(x, y, a+.5, b+.5, 3.4, 3.6, 'trim'); bx(x-a*.2, y, a*.45, b*.7, 3.6, 5.6, 'wall'); bx(x-a*.2, y, a*.45+.3, b*.7+.3, 5.6, 5.75, 'trim'); bx(x+a*.2, y-b/2, 1.0, .08, 0, 2.1, 'dark'); [bx(x-a*.3+i*1.3, y-b/2-.03, .8, .06, 1.6, 2.4, 'alu') for i in range(3)]
    for _ in range(n*4):
        if len(used) > n: break
        x, y = q.uniform(lo, hi); t = q.random()
        if t < .30 and free(x, y, 3.2, 1.6): [(g.cyls((x+i*.8, y, z+.5), (x+i*.8, y, z+1.9), .66, K['tank' if q.random() < .6 else 'tank2'], 14), bx(x+i*.8, y, 1.3, 1.3, .35, .5, 'trim'), [bx(x+i*.8+c, y+d, .15, .15, 0, .35, 'trim') for c in (-.5, .5) for d in (-.5, .5)]) for i in (-1, 1)]
        elif t < .55 and free(x, y, 3.4, 2.2): bx(x, y, 3.2, 2.0, .25, 1.9, 'ac'); [g.cyls((x+i*.8, y, z+1.9), (x+i*.8, y, z+2.05), .62, K['dark'], 16) for i in (-1, 1)]; [bx(x+i, y-1.01, .8, .04, .5, 1.6, 'dark') for i in (-1, 0, 1)]
        elif t < .70 and free(x, y, 5.5, .9): bx(x, y, 5.2, .7, .5, 1.2, 'pipe'); [bx(x+i, y, .1, .7, 0, .5, 'dark') for i in (-2, 0, 2)]
        elif t < .85 and free(x, y, 4.2, 2.2): [g.quads([[(x+i-.48, y-.9, z+.35), (x+i+.48, y-.9, z+.35), (x+i+.48, y+.9, z+1.1), (x+i-.48, y+.9, z+1.1)]], simple('#14213a', .12, coat=.8, name='sol')) for i in (-1.5, -.5, .5, 1.5)]; [bx(x+i, y+.8, .06, .06, 0, 1.0, 'alu') for i in (-1.9, 0, 1.9)]
        elif free(x, y, .8, .8): g.cyls((x, y, z), (x, y, z+q.uniform(3, 7)), .05, K['alu'], 8)
    L = (hi-lo); [g.cyls((lo[0], y_, z+.18), (hi[0], y_, z+.18), .07, K['pipe'], 8) for y_ in (lo[1]*.98, lo[1]*.94)]
# ------------------------------------------------------------------ building types. each returns one mesh, origin at the centre of the footprint on the ground
def podium(g, P, K, fh=4.6, n=1, shop=True):
    """street level: shopfronts with lit signs, canopy, columns"""
    z = section(g, P, 0, n, fh, K, lambda i, L, d: ('curtain', dict(bay=2.4, span=.9)) if L > 6 else ('solid', {})); m = len(P)
    for i in range(m):
        w = Wall(g, P[i], P[(i+1) % m], [0.0], fh)
        if w.L < 6: continue
        k = np.arange(0, w.L+.1, w.L/max(1, round(w.L/6.0))); w.b(np.maximum(k-.35, 0), np.minimum(k+.35, w.L), -.1, .45, 0, n*fh, K['trim']); w.b(0, w.L, 0, 1.9, fh-.55, fh-.35, K['trim']); q = np.random.default_rng(i+int(w.L*10))
        if shop: [w.b(a+.5, b-.5, .05, .22, fh-1.35, fh-.62, K['cloth'][int(q.integers(5))]) for a, b in zip(k[:-1], k[1:]) if q.random() < .8]
    return z
def b_lux(nf=40, seed=1, **k):
    """cream residential tower: cross plan, deep glass balconies, brown fins, crown frame"""
    g = Geo(); K = kit(**{**dict(wall='#e8dfcd', acc='#5f4a3e', var=('#e8dfcd','#dcd6ca','#e6d2b4','#d9dcd9'), glass=dict(bay=1.4, fh=3.2, refl=.55, tint='#a9c0c2')), **k}); P = notched(31, 25, 6, 5.5, 5, 0, 3.2); B_ = notched(36, 30, 6, 5.5); z = podium(g, B_, K); g.slab(B_, [z], [z+.25], K['trim'], K['roof'])
    def pr(i, L, d): return ('balcony', dict(bay=max(4.0, L/max(1, round(L/4.6))), dp=1.7, seed=seed*50+i)) if L > 6.5 else ('louvre', {}) if L < 3.3 else ('punch', dict(bay=L, ww=.5, ac=.35, seed=seed+i))
    zt = section(g, P, z+.25, nf, 3.2, K, pr); parapet(g, P, zt, 1.2, K); plant(g, P, zt, K, seed, 9); [g.obox((x, y), (1,0), (0,1), -.35, .35, -.35, .35, zt, zt+7.5, K['acc']) for x in (-8.9, -3, 3, 8.9) for y in (-12, 12)]; [g.obox((0, y), (1,0), (0,1), -9.25, 9.25, -.35, .35, zt+7.0, zt+7.6, K['acc']) for y in (-12, 12)]; return g.mesh('b_lux')
def b_glass(nf=34, seed=2, tint='#7fa6b4', **k):
    """office tower: rounded glass plan, two setbacks, white fins, louvred crown"""
    g = Geo(); K = kit(**{**dict(glass=dict(bay=1.5, fh=3.9, tint=tint, refl=1.0, lit=.3, blind=.35, home=False), span='#27414c'), **k}); P = rounded(rect(42, 30), [9, 2, 9, 2], 8); z = podium(g, rounded(rect(50, 38), 4, 4), K, 5.2, 2); g.slab(rounded(rect(50, 38), 4, 4), [z], [z+.3], K['trim'], K['roof']); pr = lambda i, L, d: ('curtain', dict(bay=1.5, fin=2 if L > 8 else 0, finm=K['trim'])); n1 = int(nf*.62); z = section(g, P, z+.3, n1, 3.9, K, pr); parapet(g, P, z, 1.1, K, m='alu'); g.slab(offset(P, -.3), [z], [z+.1], K['roof'])
    P2 = rounded(rect(34, 30, -4), [9, 2, 2, 2], 8); z2 = section(g, P2, z, nf-n1, 3.9, K, pr); g.slab(offset(P2, .35), [z2], [z2+.5], K['trim'], K['roof'])
    for i in range(len(P2)): w = Wall(g, P2[i], P2[(i+1) % len(P2)], [z2+.5], 5.2); [w.b(0, w.L, -.25, .0, q, q+.16, K['alu']) for q in np.arange(.2, 5.2, .42)]
    plant(g, P2, z2+.5, K, seed, 12, True, .55); return g.mesh('b_glass')
def b_ellipse(nf=38, seed=3, **k):
    """curved tower with white sunshade rings"""
    g = Geo(); K = kit(**{**dict(glass=dict(bay=1.6, fh=3.7, tint='#86aab0', refl=.9, home=False, blind=.4)), **k}); t = np.arange(40)*2*PI/40; P = np.c_[20*np.sign(np.cos(t))*np.abs(np.cos(t))**.82, 13.5*np.sign(np.sin(t))*np.abs(np.sin(t))**.82]; z = podium(g, rounded(rect(50, 36), 8, 5), K, 5, 1); g.slab(rounded(rect(50, 36), 8, 5), [z], [z+.3], K['trim'], K['roof'])
    z2 = section(g, P, z+.3, nf, 3.7, K, lambda i, L, d: ('curtain', dict(bay=1.6, fine=False)), ledge=(.95, -.22, .02, 'trim')); parapet(g, offset(P, .3), z2, 1.6, K, m='trim'); g.slab(offset(P, -.3), [z2], [z2+.15], K['roof']); plant(g, P, z2+.15, K, seed, 10, True, .5); return g.mesh('b_ellipse')
def b_slab(nf=22, seed=4, **k):
    """wide residential slab, colour panels, grille balconies, two lift cores, stilt floor"""
    g = Geo(); K = kit(**{**dict(wall='#e6c9a0', acc='#8a5f4c', var=('#ecd9bd','#e2b98a','#d5dde0','#f0e2c4','#cf9a76'), stain=.75, glass=dict(bay=1.55, fh=3.05, refl=.35, tint='#b6c2bd', blind=.65)), **k}); P = notched(46, 15, 4, 2.6, 7, 0, 3.0); z = 3.6; g.slab(offset(P, -4.5), [0], [z], K['wall']); [g.obox((x, y), (1,0), (0,1), -.3, .3, -.45, .45, 0, z, K['trim']) for x in np.linspace(-18, 18, 9) for y in (-6.6, 0, 6.6)]; g.slab(P, [z-.3], [z], K['trim'])
    def pr(i, L, d): return ('balcony', dict(bay=4.2, dp=1.35, rail='grille' if i % 2 else 'wall', seed=seed*50+i, fine=False, skip=2, laundry=.5, fins=False)) if L > 9 else ('louvre', {}) if L < 2.9 else ('punch', dict(bay=3.1, ww=.5, ac=.4, seed=seed+i))
    zt = section(g, P, z, nf, 3.05, K, pr); parapet(g, P, zt, 1.1, K); plant(g, P, zt, K, seed, 12, True, .7)
    for x in (-3.5, 3.5): g.obox((x, -7.5), (1,0), (0,1), -.5, .5, -.2, .35, z, zt+2.6, K['acc'])
    return g.mesh('b_slab')
def b_old(nf=5, seed=5, w=17, d=12, **k):
    """older society building: weathered paint, chajjas, window grilles, tanks, shops below"""
    g = Geo(); K = kit(**{**dict(wall='#e3cfa4', acc='#7f5d4e', var=('#ead9b6','#d9a983','#c9d4cf','#e7c98f','#b9c8d2','#d8c3b2','#efe6d2'), stain=1.0, glass=dict(bay=1.5, fh=3.1, refl=.25, tint='#aab4ac', blind=.7, lit=.15)), **k}); q = np.random.default_rng(seed); P = notched(w, d, 2.6, 2.0) if seed % 2 else np.array([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(w*.12,d/2),(w*.12,d/2-2.4),(-w*.12,d/2-2.4),(-w*.12,d/2),(-w/2,d/2)]); z = podium(g, offset(P, .2), K, 3.8)
    def pr(i, L, d_): return ('balcony', dict(bay=3.6, dp=1.2, rail=('grille','wall')[(i+seed) % 2], seed=seed*50+i, skip=2 if L > 8 else 0, laundry=.7, fins=False)) if L > 6 and (i+seed) % 3 else ('punch', dict(bay=3.0, ww=.48, ac=.45, seed=seed*9+i, shade=.55)) if L > 2.2 else ('solid', {})
    zt = section(g, P, z, nf, 3.1, K, pr); g.slab(offset(P, .35), [zt-.02], [zt+.14], K['trim'], K['roof']); parapet(g, P, zt, 1.0, K); plant(g, P, zt+.14, K, seed, 7, True, .72)
    if seed % 3 == 0: x, y = -w*.2, 0; g.quads([[(x-3.5, -d*.4, zt+2.5), (x+3.5, -d*.4, zt+2.5), (x+3.5, d*.35, zt+3.4), (x-3.5, d*.35, zt+3.4)]], simple('#2c68a8', .5, .2, name='shed')); [g.cyls((x+a, b, zt), (x+a, b, zt+2.5), .05, K['dark'], 6) for a in (-3.4, 3.4) for b in (-d*.38, d*.33)]
    return g.mesh('b_old')
def b_stripe(nf=29, seed=6, **k):
    """slim tower with vertical white and grey bands and full-height window bays, stepped top"""
    g = Geo(); K = kit(**{**dict(wall='#efece4', acc='#59616a', var=('#efece4','#e5ddd0','#dfe3e4'), glass=dict(bay=1.45, fh=3.15, refl=.6, tint='#90aab4')), **k}); P = notched(24, 24, 7, 4); z = podium(g, rounded(rect(34, 32), 3, 4), K, 4.5, 2); g.slab(rounded(rect(34, 32), 3, 4), [z], [z+.3], K['trim'], K['roof']); pr = lambda i, L, d: ('balcony', dict(bay=5, dp=1.5, seed=seed+i, fins=True)) if 9 < L < 11 else ('punch', dict(bay=3.5, ww=.62, tall=1, ac=.1, seed=seed+i, shade=.3)) if L > 5 else ('solid', dict(m=K['acc']))
    n1 = nf-5; z = section(g, P, z+.3, n1, 3.15, K, pr); parapet(g, P, z, 1.1, K); g.slab(offset(P, -.2), [z], [z+.1], K['roof']); P2 = notched(18, 22, 4, 3); z2 = section(g, P2, z, 5, 3.15, K, pr); parapet(g, P2, z2, 1.1, K); plant(g, P2, z2, K, seed, 8); return g.mesh('b_stripe')
def b_mid(nf=11, seed=7, w=24, d=18, **k):
    """newer mid-rise: wood-tone panels, corner balconies, glazed stair, roof pergola"""
    g = Geo(); K = kit(**{**dict(wall='#f1ede3', acc='#6d5344', var=('#f1ede3','#d8d2c6','#ead8bb','#c7ced0'), glass=dict(bay=1.5, fh=3.2, refl=.5, tint='#9db4b6')), **k}); P = np.array([(-w/2,-d/2),(w/2-4,-d/2),(w/2-4,-d/2+2),(w/2,-d/2+2),(w/2,d/2),(-w/2+5,d/2),(-w/2+5,d/2-2.5),(-w/2,d/2-2.5)], float); z = podium(g, P, K, 4.0); pr = lambda i, L, d_: ('balcony', dict(bay=4.6, dp=1.6, seed=seed*3+i, skip=3)) if L > 12 else ('curtain', dict(bay=1.3)) if 3.6 < L < 5.5 else ('solid', dict(m=K['acc'], groove=.6)) if L < 3 else ('punch', dict(bay=3.2, ww=.6, tall=i % 2, seed=seed+i, ac=.3))
    zt = section(g, P, z, nf, 3.2, K, pr); parapet(g, P, zt, 1.1, K, rail=True); plant(g, P, zt, K, seed, 9); [g.obox((x, d*.22), (1,0), (0,1), -.06, .06, -3, 3, zt+2.7, zt+2.9, K['acc']) for x in np.arange(-w*.42, -w*.1, .6)]; [g.obox((x, y), (1,0), (0,1), -.1, .1, -.1, .1, zt, zt+2.7, K['acc']) for x in (-w*.42, -w*.1) for y in (d*.22-2.9, d*.22+2.9)]; return g.mesh('b_mid')
def models():
    """the city set: (object, width, depth, height class) tall, mid, low"""
    T = [b_lux(44, 1), b_glass(33, 2), b_ellipse(36, 3), b_stripe(38, 6), b_lux(30, 8, wall='#dfe2e0', acc='#3f4a55', var=('#dfe2e0','#e9ddc8')), b_glass(24, 9, tint='#a8a58e', span='#4a4436')]
    M = [b_slab(20, 4), b_stripe(22, 16), b_mid(11, 7), b_mid(14, 17, 20, 20), b_slab(13, 14), b_old(8, 12, 20, 14)]
    L = [b_old(5, 5), b_old(4, 6, 14, 11), b_old(6, 9, 22, 12), b_old(3, 10, 13, 12), b_mid(6, 27, 22, 15), b_old(7, 15, 18, 13)]
    for o in T+M+L: o.location = (0,0,-2000)
    return T, M, L

"""Props of the poha-brand reel: poha (every flake is a mesh), bowls, cup, tiffin, kadhai, stove, the 80 sq ft kiosk 'Pahat', sign, steam, phone, pass, receipt.
Look: indigo dawn + turmeric. Units are metres for table-top props; the kiosk is modelled at real size and scaled where it is used as a miniature."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); JB = os.path.abspath(HERE+'/../../jcb-hisab/blender'); sys.path.insert(0, JB)
import lib
from lib import *
HERE = os.path.dirname(os.path.abspath(__file__)); PI = math.pi; FD = os.path.abspath(HERE+'/../fonts'); TX = os.path.join(HERE, 'tex'); os.makedirs(TX, exist_ok=True)
INDIGO, NIGHT, MARI, SUN, CREAM, CORAL = '#22347f', '#141d4d', '#f0a21c', '#ff8a1f', '#fff3dc', '#e8542f'
T0 = 0.0
def F(t): return (t-T0)*30+1
# ------------------------------------------------------------------ materials
def _m(key, fn): return mat(('pk',)+key, fn)
def brass(): return _m(('brass',), lambda: (lambda n: (n.p(Base_Color=n.mix(n.ramp(n.noise(5, 5, .6, n.coord()), .35, .75), srgb('#d9a441'), srgb('#b67a26')), Metallic=1.0, Roughness=n.math('ADD', .16, n.math('MULTIPLY', n.noise(9, 5, .7, n.coord()), .16))), n.m)[1])(N('brass')))
def steel(r=.24): return simple('#c4c8cc', r, 1.0, name='pksteel')
def iron(): return _m(('iron',), lambda: (lambda n: (n.p(Base_Color=srgb('#1a1a1c'), Metallic=.6, Roughness=n.math('ADD', .30, n.math('MULTIPLY', n.noise(12, 5, .7, n.coord()), .25))), n.bump(n.noise(90, 3, .6, n.coord()), .12, .001), n.m)[2])(N('iron')))
def oxide(c=NIGHT, c2=INDIGO, r=.26):
    """polished oxide floor: cloudy pigment, trowel marks, hairline scratches"""
    def f():
        n = N('oxide'); v = n.coord(); a = n.ramp(n.noise(2.6, 7, .62, v), .30, .72); b = n.noise(26, 5, .7, v); c_ = n.mix(a, srgb(c), srgb(c2)); c_ = n.mix(n.math('MULTIPLY', n.ramp(b, .50, .78), .22), c_, srgb('#6b7fc4')); n.p(Base_Color=c_, Roughness=n.math('ADD', r, n.math('MULTIPLY', a, .16)), Coat_Weight=.25, Coat_Roughness=.18); n.bump(b, .05, .002); return n.m
    return _m(('oxide', c, c2, r), f)
def walnut(t='#6a3f26', s=2.0): return textured('wood-color.jpg', 'wood-normal.jpg', s, .36, t, .75, nstr=.35, vary=.10, name='walnut')
def kraft(c='#c08e58'):
    def f(): n = N('kraftp'); v = n.coord(); q = n.noise(120, 4, .7, v); n.p(Base_Color=n.mix(n.math('MULTIPLY', q, .35), srgb(c), srgb('#8a5c32')), Roughness=.82); n.bump(q, .08, .0006); return n.m
    return _m(('kraft', c), f)
def pcoat(c=CREAM, r=.42):
    def f(): n = N('pcoat'); n.p(Base_Color=srgb(c), Roughness=r, Coat_Weight=.15, Subsurface_Weight=.0); n.bump(n.noise(260, 2, .5, n.coord()), .03, .0004); return n.m
    return _m(('pcoat', c, r), f)
def island(name, cols, rough=.45, sss=0.0, coat=0.0, trans=0.0):
    """colour picked per loose part"""
    def f():
        n = N(name); g = n.add('NewGeometry'); r = n.add('ValToRGB'); e = r.color_ramp.elements
        while len(e) < len(cols): e.new(.5)
        for i, c in enumerate(cols): e[i].position = i/(len(cols)-1); e[i].color = srgb(c)
        n.l.new(g.outputs['Random Per Island'], r.inputs[0]); n.p(Base_Color=r.outputs[0], Roughness=rough, Coat_Weight=coat, Coat_Roughness=.25, Subsurface_Weight=sss, Transmission_Weight=trans)
        if sss: n.b.inputs['Subsurface Radius'].default_value = (1.0, .55, .15); n.b.inputs['Subsurface Scale'].default_value = .0025
        return n.m
    return _m(('isl', name, tuple(cols)), f)
def tiles(cols=('#16245f','#22368a','#2c47a6','#1a2a70','#3a5bbd'), w=.075, h=.15, grout='#0d1330'):
    """zellige: hand-cut glazed tiles, each with its own tint, tilt and gloss. Object XZ plane"""
    def f():
        n = N('zell'); v = n.coord(); s = n.add('SeparateXYZ'); n.l.new(v, s.inputs[0]); g = n.add('NewGeometry')
        nz = n.add('SeparateXYZ'); tc = n.add('TexCoord'); n.l.new(tc.outputs['Normal'], nz.inputs[0]); side = n.math('GREATER_THAN', n.math('ABSOLUTE', nz.outputs[0]), .6)
        x = n.math('ADD', n.math('MULTIPLY', s.outputs[0], n.math('SUBTRACT', 1.0, side)), n.math('MULTIPLY', s.outputs[1], side)); x = n.math('ADD', x, 50*w); z = n.math('ADD', s.outputs[2], 50*h)
        u, q = n.math('DIVIDE', x, w), n.math('DIVIDE', z, h); iu, iq = n.math('FLOOR', u), n.math('FLOOR', q); fu, fq = n.math('FRACT', u), n.math('FRACT', q)
        cb = n.add('CombineXYZ'); n.l.new(iu, cb.inputs[0]); n.l.new(iq, cb.inputs[1]); wn = n.add('TexWhiteNoise'); wn.noise_dimensions = '2D'; n.l.new(cb.outputs[0], wn.inputs['Vector'])
        r = n.add('ValToRGB'); r.color_ramp.interpolation = 'LINEAR'; e = r.color_ramp.elements
        while len(e) < len(cols): e.new(.5)
        for i, c in enumerate(cols): e[i].position = i/(len(cols)-1); e[i].color = srgb(c)
        n.l.new(wn.outputs[0], r.inputs[0]); gl = n.noise(38, 4, .6, v); c = n.mix(n.math('MULTIPLY', gl, .30), r.outputs[0], srgb(cols[-1]))
        eu = n.math('MINIMUM', fu, n.math('SUBTRACT', 1.0, fu)); eq = n.math('MINIMUM', fq, n.math('SUBTRACT', 1.0, fq)); d = n.math('MINIMUM', n.math('MULTIPLY', eu, w), n.math('MULTIPLY', eq, h)); ed = n.ramp(d, .0016, .0032); hd = n.ramp(d, .0012, .010)
        n.p(Base_Color=n.mix(ed, srgb(grout), c), Roughness=n.math('SUBTRACT', .85, n.math('MULTIPLY', ed, n.math('ADD', .62, n.math('MULTIPLY', wn.outputs[0], .10)))), Coat_Weight=n.math('MULTIPLY', ed, .4))
        # each tile leans a little: height = plane through the tile
        sp = n.add('SeparateColor'); n.l.new(wn.outputs[1], sp.inputs[0]); lean = n.math('ADD', n.math('MULTIPLY', n.math('SUBTRACT', sp.outputs[0], .5), fu), n.math('MULTIPLY', n.math('SUBTRACT', sp.outputs[1], .5), fq)); H = n.math('ADD', n.math('ADD', hd, n.math('MULTIPLY', lean, .55)), n.math('MULTIPLY', gl, .22)); n.bump(H, .6, .004); return n.m
    return _m(('tiles', tuple(cols), w, h), f)
def boards(c='#e39a1d', w=.11):
    """painted tongue-and-groove panel"""
    def f():
        n = N('tng'); v = n.coord(); s = n.add('SeparateXYZ'); n.l.new(v, s.inputs[0]); u = n.math('DIVIDE', n.math('ADD', s.outputs[0], 50*w), w); fu = n.math('FRACT', u); d = n.math('MULTIPLY', n.math('MINIMUM', fu, n.math('SUBTRACT', 1.0, fu)), w); g = n.ramp(d, .001, .006); gr = n.noise(14, 5, .7, n.coord('Object', (3, 3, .25)))
        n.p(Base_Color=n.mix(g, srgb('#5c3405'), n.mix(n.math('MULTIPLY', gr, .3), srgb(c), srgb('#a9640c'))), Roughness=.48); n.bump(n.math('ADD', g, n.math('MULTIPLY', gr, .12)), .5, .004); return n.m
    return _m(('boards', c, w), f)
# ------------------------------------------------------------------ text
def ftext(s, size, loc, rot, m, parent=None, fn='YatraOne.ttf', align='CENTER', ext=.004, bevel=.001): return text(s, size, loc, rot, m, parent, os.path.join(FD, fn), align, ext, 0, bevel)
def paint_png(name, wh, draw, ss=1):
    """draw(d, F, im) on a transparent canvas, cached by name; F(size, font) -> ImageFont with full shaping"""
    from PIL import Image, ImageDraw, ImageFont
    p = f'{TX}/{name}.png'
    if not os.path.exists(p) or os.environ.get('RETEX'):
        im = Image.new('RGBA', wh, (0, 0, 0, 0)); d = ImageDraw.Draw(im); draw(d, lambda s, f='Mukta-ExtraBold.ttf': ImageFont.truetype(f'{FD}/{f}', s), im); t = f'{p}.{os.getpid()}.png'; im.save(t); os.replace(t, p)
    return p
def decal(png, w, h, loc=(0,0,0), rot=(0,0,0), parent=None, rough=.55, emit=0.0, wipe=None, curve=None, axis=0, name='decal', soft=.03, blend=None):
    """picture on a plane (local XY, facing +Z). wipe=[(sec, 0..1)] reveals it along u (axis 0) or from the top (axis 1). curve=R bends it round the vertical (local Y) axis of a cup of radius R. returns (object, material)"""
    n = N(name); uv = n.coord('UV'); t = n.tex(png, uv); a = t.outputs[1]
    if wipe:
        s = n.add('SeparateXYZ'); n.l.new(uv, s.inputs[0]); v = n.add('Value'); q = s.outputs[0] if axis == 0 else n.math('SUBTRACT', 1.0, s.outputs[1])
        for ts, x in wipe: v.outputs[0].default_value = x*(1+soft); v.outputs[0].keyframe_insert('default_value', frame=F(ts))
        for fc in fcurves(n.t):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        a = n.math('MULTIPLY', a, n.math('DIVIDE', n.math('SUBTRACT', v.outputs[0], q), soft, True))
    n.p(Base_Color=t.outputs[0], Roughness=rough, Alpha=a)
    if emit: n.p(Emission_Color=t.outputs[0], Emission_Strength=emit)
    k = 24 if curve else 1; V, FC, UV = [], [], []
    for i in range(k+1):
        u = i/k; x = (u-.5)*w
        for y, vv in ((-h/2, 0), (h/2, 1)):
            if curve: R = curve(vv) if callable(curve) else curve; th = x/R; V.append((R*math.sin(th), y, R*math.cos(th)))
            else: V.append((x, y, 0))
    for i in range(k): FC.append((2*i, 2*i+2, 2*i+3, 2*i+1)); UV += [(i/k, 0), ((i+1)/k, 0), ((i+1)/k, 1), (i/k, 1)]
    me = D().meshes.new(name); me.from_pydata(V, [], FC); me.uv_layers.new().data.foreach_set('uv', np.array(UV, np.float32).ravel()); me.materials.append(n.m); me.polygons.foreach_set('use_smooth', [True]*len(FC)); me.update()
    o = link(D().objects.new(name, me), parent); o.location = loc; o.rotation_euler = rot; o.visible_shadow = False; return o, n
def note(name, lines, wh, col=CREAM, font='Kalam-Bold.ttf', gap=1.25, align='mm'):
    """lines = [(text, size[, colour])] stacked and centred"""
    def d_(d, Fn, im):
        H = sum(l[1]*gap for l in lines); y = (wh[1]-H)/2
        for l in lines: d.text((wh[0]/2 if align == 'mm' else 20, y+l[1]*gap/2), l[0], font=Fn(l[1], font), fill=l[2] if len(l) > 2 else col, anchor=align); y += l[1]*gap
    return paint_png(name, wh, d_)
# ------------------------------------------------------------------ animation helpers
def keys(o, path, ks, lin=False):
    """ks = [(sec, value)]"""
    for t, v in ks: setattr(o, path, v); o.keyframe_insert(path, frame=F(t))
    if lin:
        for fc in fcurves(o):
            if fc.data_path == path:
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def pop(o, t, d=.30, s=None):
    """scale in with overshoot"""
    b = np.array(o.scale if s is None else (s,)*3, float)
    for tt, v in ((t-.034, 0.0), (t, .02), (t+d*.45, 1.13), (t+d*.75, .97), (t+d, 1.0)): o.scale = tuple(b*v+1e-5); o.keyframe_insert('scale', frame=F(tt))
def shrink(o, t, d=.2):
    b = np.array(o.scale, float)
    for tt, v in ((t, 1), (t+d, 0)): o.scale = tuple(b*v+1e-5); o.keyframe_insert('scale', frame=F(tt))
def drop(o, t, h=.4, d=.22, squash=.0, show=True):
    """fall from h, land at t, small settle"""
    x, y, z = o.location; s0 = tuple(o.scale)
    for q in range(7): u = q/6; o.location = (x, y, z+h*(1-u*u)); o.keyframe_insert('location', frame=F(t-d*(1-u)))
    for tt, dz in ((.05, h*.045), (.10, 0)): o.location = (x, y, z+dz); o.keyframe_insert('location', frame=F(t+tt))
    if show:
        for tt, v in ((t-d-.034, 0), (t-d, 1)): o.scale = tuple(c*v+1e-6 for c in s0); o.keyframe_insert('scale', frame=F(tt))
def slidein(o, t0, t1, d, k=2.6):
    L = tuple(o.location)
    for q in range(9): u = q/8; e = (1-u)**k; o.location = tuple(L[i]+d[i]*e for i in range(3)); o.keyframe_insert('location', frame=F(t0+(t1-t0)*u))
def cam(ks, lens=50, f=2.8, focus=None, bk=1.0):
    """ks = [(sec, pos, target)]; focus = point or list of (sec, distance)"""
    ks = [(k[0], tuple(Vector(k[2])+(Vector(k[1])-Vector(k[2]))*bk), k[2]) for k in ks]   # bk > 1 steps back along the view
    o = camera([(F(k[0]), *k[1:]) for k in ks], lens, f, 1.0)
    if focus is None: fk = [(t[0], (Vector(t[1])-Vector(t[2])).length) for t in ks]
    elif hasattr(focus[0], '__len__'): fk = focus
    else: fk = [(t[0], (Vector(t[1])-Vector(focus)).length) for t in ks]
    for t, d in fk: o.data.dof.focus_distance = d; o.data.dof.keyframe_insert('focus_distance', frame=F(t))
    o.data.dof.aperture_blades = 0; return o
# ------------------------------------------------------------------ poha
def _merge(base_v, base_f, M):
    """many transformed copies of one little mesh -> arrays. M: (n,4,4)"""
    n, k = len(M), len(base_v); hv = np.concatenate([base_v, np.ones((k, 1))], 1); V = np.einsum('nij,kj->nki', M, hv)[..., :3].reshape(-1, 3); Fc = (np.asarray(base_f)[None]+np.arange(n)[:, None, None]*k).reshape(-1, len(base_f[0])); return V, Fc
def _obj(name, V, Fc, m, parent=None):
    me = D().meshes.new(name); k = Fc.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(Fc.size); me.loops.foreach_set('vertex_index', Fc.astype(np.int32).ravel()); me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(len(Fc), dtype=np.int32)*k); me.polygons.foreach_set('use_smooth', np.ones(len(Fc), bool)); me.materials.append(m); me.update(); me.validate(); return link(D().objects.new(name, me), parent)
def _flake(L=.0098, W=.0064, curl=.0016):
    """one flattened rice flake: a thin, slightly cupped leaf with thickness"""
    nu, nv = 6, 4; P = []
    for s in (1, -1):
        for i in range(nu):
            for j in range(nv): u, v = i/(nu-1)*2-1, j/(nv-1)*2-1; w = math.sqrt(max(0, 1-(abs(u)**2.4)))*.96+.04; P.append((u*L/2, v*W/2*w, curl*(u*u-.35)+curl*.7*(v*v)*w+s*.00035*(1-.5*u*u)))
    q = nu*nv; Fs = []
    for i in range(nu-1):
        for j in range(nv-1): a = i*nv+j; Fs.append((a, a+nv, a+nv+1, a+1)); Fs.append((q+a, q+a+1, q+a+nv+1, q+a+nv))
    for i in range(nu-1): a = i*nv; Fs.append((a, q+a, q+a+nv, a+nv)); a = i*nv+nv-1; Fs.append((a, a+nv, q+a+nv, q+a))
    return np.array(P), Fs
def _blob(rx, ry, rz, a=8, b=5, bend=0):
    P = np.array([(rx*math.cos(2*PI*i/a)*max(.06, math.sin(PI*j/b)), ry*math.sin(2*PI*i/a)*max(.06, math.sin(PI*j/b)), -rz*math.cos(PI*j/b)) for j in range(b+1) for i in range(a)]); P[:, 2] += bend*P[:, 0]**2
    return P, [(j*a+i, j*a+(i+1) % a, (j+1)*a+(i+1) % a, (j+1)*a+i) for j in range(b) for i in range(a)]
def _basis(nrm, yaw, tilt, r):
    """rotation matrices with z along nrm, spun by yaw, tipped at random"""
    n = nrm+r.normal(size=nrm.shape)*tilt[:, None]; n /= np.linalg.norm(n, axis=1, keepdims=True); a = np.stack([np.cos(yaw), np.sin(yaw), np.zeros_like(yaw)], 1); x = a-(a*n).sum(1, keepdims=True)*n; x /= np.linalg.norm(x, axis=1, keepdims=True)+1e-9; y = np.cross(n, x); return np.stack([x, y, n], 2)
def _mats(R, p, s): M = np.zeros((len(p), 4, 4)); M[:, :3, :3] = R*s[:, None, None]; M[:, :3, 3] = p; M[:, 3, 3] = 1; return M
POHA = ('#f2b41c','#fac62c','#ffd84a','#f6bd20','#ffe276')
MP = lambda: island('poha', POHA, .42, .22, .22); MN = lambda: island('peanut', ('#a8622a','#c07a3a','#8f4d20'), .35, 0, .3); MC = lambda: island('corr', ('#3f8f2a','#2f7420','#57a838'), .5); MS = lambda: island('sev', ('#f0a92a','#e89a18','#f7c04a'), .55); MO = lambda: island('onion', ('#f3d9d6','#e3a9b4','#f7ead8'), .25, .15, .3); ML = lambda: island('cleaf', ('#1f4d1a','#2a5f20','#173d14'), .32, 0, .3); MM = lambda: simple('#1a1210', .4, name='mustard')
def heap(R, H, parent=None, loc=(0,0,0), seed=1, n=None, top=True, prof=None, sev=True, edge=.0, k=1.0, flat=False):
    """a mound of poha of radius R and height H. prof(r/R) -> 0..1 height profile. returns the empty"""
    r = np.random.default_rng(seed); e = empty('heap', loc, parent); prof = prof or (lambda q: np.clip(1-q**2.2, 0, 1)**.8); fl = .0098*k; n = n or int(3.6*PI*R*R*(1+1.2*(H/R)**2)/(fl*.0064*k*.78)); bump = lambda x, y: .0030*k*(np.sin(x*210/k+seed)+np.cos(y*180/k+x*90/k))
    g = 40; a = np.linspace(0, 2*PI, g, endpoint=False); rr = np.linspace(0, 1, 14); V = [(R*q*.985*math.cos(t), R*q*.985*math.sin(t), H*float(prof(np.array(q)))-.0035*k) for q in rr for t in a]; Fc = [(i*g+j, i*g+(j+1) % g, (i+1)*g+(j+1) % g, (i+1)*g+j) for i in range(len(rr)-1) for j in range(g)]; _obj('base', np.array(V), np.array(Fc), simple('#c9860a', .7, name='pbase'), e)
    def spots(m, lift=0.0, rm=1.0):
        q = np.sqrt(r.uniform(0, rm**2, m)); t = r.uniform(0, 2*PI, m); x, y = R*q*np.cos(t), R*q*np.sin(t); z = H*prof(q)+bump(x, y)*(1-q)+lift; d = .01; s = -(H*prof(np.minimum(q+d, 1))-H*prof(np.maximum(q-d, 0)))/(2*d*R); nr = np.stack([s*np.cos(t), s*np.sin(t), np.ones(m)], 1); nr /= np.linalg.norm(nr, axis=1, keepdims=True); return np.stack([x, y, z], 1), nr
    p, nr = spots(n); p += nr*r.uniform(-.0022, .0036, n)[:, None]*k; bv, bf = _flake(); V, Fc = _merge(bv, bf, _mats(_basis(nr, r.uniform(0, 2*PI, n), r.uniform(.10, .55, n), r), p, r.uniform(.8, 1.18, n)*k)); _obj('flakes', V, Fc, MP(), e)
    if top:
        A = PI*R*R; dens = lambda c: max(2, int(c*A/.0133))
        def put(bm, m, mt, lift, tilt, s=(.85, 1.2), nm='t', rm=.90):
            p, nr = spots(m, 0, rm); p += nr*lift*k; V, Fc = _merge(bm[0], bm[1], _mats(_basis(nr, r.uniform(0, 2*PI, m), np.full(m, tilt), r), p, r.uniform(*s, m)*k)); _obj(nm, V, Fc, mt, e)
        put(_blob(.0072, .0046, .0044), dens(17), MN(), .0045, .5, nm='peanut'); put(_blob(.0010, .0010, .0010, 6, 4), dens(60), MM(), .0040, .3, nm='mustard'); put(_blob(.0052, .0030, .0005, 6, 4, 40), dens(75), MC(), .0052, .7, (.5, 1.25), 'coriander'); put(_blob(.0062, .0016, .0012, 6, 4, 30), dens(26), MO(), .0046, .5, nm='onion'); put(_blob(.0165, .0062, .0006, 8, 5, 14), dens(5), ML(), .0065, .45, nm='cleaf', rm=.7)
        if sev: put(_blob(.0085, .0011, .0011, 6, 4, 45), dens(95), MS(), .0058, .50, (.5, 1.25), 'sev', .62)
    return e
def flying(n, box_, t0, t1, seed=2, parent=None, k=1.0, vel=(0,0,-1.2), extra=True, sz=(.9, 1.5), floor=None):
    """loose flakes and garnish crossing the air: 6 rigid clusters, each spinning on its own. box_ = ((x0,x1),(y0,y1),(z0,z1)) at mid time"""
    r = np.random.default_rng(seed); out = []
    for c in range(9):
        kinds = [(_flake(), MP(), n//9)]+([(_blob(.0072, .0046, .0044), MN(), n//90), (_blob(.0052, .0030, .0005, 6, 4, 40), MC(), n//45), (_blob(.0085, .0011, .0011, 6, 4, 45), MS(), n//36)] if extra else [])
        ctr = np.array([r.uniform(*q) for q in box_]); e = empty('fly', ctr, parent)
        for bm, mt, m in kinds:
            if m < 1: continue
            p = np.stack([r.uniform(*q, m) for q in box_], 1)-ctr; nr = r.normal(size=(m, 3)); nr /= np.linalg.norm(nr, axis=1, keepdims=True); V, Fc = _merge(bm[0], bm[1], _mats(_basis(nr, r.uniform(0, 6.28, m), np.full(m, .4), r), p*.55, r.uniform(*sz, m)*k)); _obj('ff', V, Fc, mt, e)
        v = np.array(vel)*r.uniform(.75, 1.25); w = r.uniform(-2.6, 2.6, 3); T = t1-t0
        for q in range(7): u = q/6-.5; dt = u*T; L_ = ctr+v*dt+np.array([0, 0, -4.9])*dt*dt*.35; e.scale = (1,)*3 if floor is None or L_[2] > floor else (.05,)*3; e.keyframe_insert('scale', frame=F(t0+T*q/6)); L_[2] = max(L_[2], floor if floor is not None else -9); e.location = tuple(L_); e.rotation_euler = tuple(w*dt); e.keyframe_insert('location', frame=F(t0+T*q/6)); e.keyframe_insert('rotation_euler', frame=F(t0+T*q/6))
        out.append(e)
    return out
# ------------------------------------------------------------------ containers
SUNLOGO = lambda: paint_png('sunlogo', (700, 620), _sunlogo)
def _sunlogo(d, Fn, im, c=CREAM, y=MARI):
    cx, cy = 350, 380
    for i in range(9):
        a = PI*(i+.5)/9; r0, r1 = 205, 262+(18 if i % 2 == 0 else 0); d.line([(cx+r0*math.cos(a), cy-r0*math.sin(a)), (cx+r1*math.cos(a), cy-r1*math.sin(a))], fill=c, width=22)
    d.pieslice([cx-165, cy-165, cx+165, cy+165], 180, 360, fill=y); d.pieslice([cx-190, cy-172, cx+190, cy+208], 0, 180, fill=c); d.rounded_rectangle([cx-215, cy+4, cx+215, cy+40], 18, fill=c); d.rounded_rectangle([cx-78, cy+196, cx+78, cy+222], 10, fill=c)
def _band(d, Fn, im, bg=INDIGO, sub='पोहे'):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=bg)
    from PIL import Image
    s = Image.open(SUNLOGO());
    for i in range(3):
        x = W*i//3; q = s.resize((int(H*.62*700/620), int(H*.62)), Image.LANCZOS); im.alpha_composite(q, (x+int(W*.03), int(H*.17))); d.text((x+int(W*.03)+q.width+18, H*.50), 'पहाट', font=Fn(int(H*.50), 'YatraOne.ttf'), fill=CREAM, anchor='lm')
    for y in (H*.05, H*.92): d.rectangle([0, y, W, y+H*.03], fill=MARI)
def bowl(loc=(0,0,0), parent=None, R=.068, h=.052, fill=.92, seed=1, inside=CREAM, band=True, sev=True, rot=0, heapH=.026, outer='#c08e58'):
    """paper bowl with printed band; fill = level of the poha (0 = empty). returns empty"""
    e = empty('bowl', loc, parent, (0,0,rot)); rb = R*.70; th = .0012; ri = lambda z: rb+(R-rb)*(z/h)
    revolve('bo', [(.001,0),(rb,0),(R,h),(R+.0022,h+.0006),(R+.0022,h+.0028),(R-.0006,h+.0030),(R-th,h)], pcoat(outer) if outer == INDIGO else kraft(outer), e, 72, axis='Z', angle=50); revolve('bi', [(.001,.0016),(rb-th,.0016),(rb+(R-rb)*.06,.0042),(R-th,h+.0002)], pcoat(inside), e, 72, axis='Z', angle=60)
    if band:   # printed sleeve: full turn, conical
        p = paint_png('band', (2400, 300), _band); n = mat(('band',), lambda: (lambda q: (q.p(Base_Color=q.tex(p, q.coord('UV')).outputs[0], Roughness=.45, Coat_Weight=.2), q.m)[1])(N('band'))); k = 72; z0, z1 = h*.20, h*.82; V, Fc, UV = [], [], []
        for i in range(k+1): a = 2*PI*i/k; [V.append(((ri(z)+.0007)*math.cos(a), (ri(z)+.0007)*math.sin(a), z)) for z in (z0, z1)]
        for i in range(k): Fc.append((2*i, 2*i+2, 2*i+3, 2*i+1)); UV += [(i/k, 0), ((i+1)/k, 0), ((i+1)/k, 1), (i/k, 1)]
        me = D().meshes.new('bd'); me.from_pydata(V, [], Fc); me.uv_layers.new().data.foreach_set('uv', np.array(UV, np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True]*k); me.materials.append(n); link(D().objects.new('bd', me), e)
    if fill > 0: z = h*fill; e['heap'] = heap(ri(z)*.93, heapH, e, (0,0,z-.004), seed, sev=sev).name
    return e
def cupp(loc=(0,0,0), parent=None, seed=5, rot=0, s=1.0, label_=True):
    """to-go paper cup heaped with poha, wooden fork"""
    e = empty('cupp', loc, parent, (0,0,rot)); e.scale = (s,)*3; R, rb, h = .042, .030, .096; ri = lambda z: rb+(R-rb)*z/h
    revolve('co', [(.001,.003),(rb-.002,.003),(rb,0),(R,h),(R+.0022,h+.0006),(R+.0022,h+.0030),(R-.0006,h+.0034),(R-.0014,h),(ri(h*.7)-.0014,h*.7)], pcoat(INDIGO), e, 64, axis='Z', angle=50)
    revolve('cs', [(ri(.018)+.0006,.018),(ri(.024)+.0006,.024)], simple(MARI, .5, name='cst'), e, 64, axis='Z'); revolve('cs', [(ri(.080)+.0006,.080),(ri(.084)+.0006,.084)], simple(MARI, .5, name='cst'), e, 64, axis='Z')
    if label_:
        def f(d, Fn, im):
            from PIL import Image
            s_ = Image.open(SUNLOGO()).resize((330, 292), Image.LANCZOS); im.alpha_composite(s_, (135, 0)); d.text((300, 385), 'पहाट', font=Fn(190, 'YatraOne.ttf'), fill=CREAM, anchor='mm')
        decal(paint_png('cuplogo', (600, 520), f), .046, .040, (0,0,.050), (PI/2,0,0), e, .45, curve=lambda v: ri(.030+.040*v)+.0009)
    heap(ri(h*.93)*.91, .022, e, (0,0,h*.90), seed, sev=True); fork((.012,.010,h+.012), (.42,-.30,.3), e); return e
def fork(loc, rot, parent=None, s=1.0):
    e = empty('fork', loc, parent, rot); e.scale = (s,)*3; w = simple('#d9b27c', .6, name='fwood'); box('h', (.0085,.0018,.085), (0,0,.060), w, e, .0006); box('n', (.014,.0018,.022), (0,0,.010), w, e, .0006); [box('t', (.0026,.0018,.020), (x,0,-.009), w, e, .0005) for x in (-.0055,0,.0055)]; return e
def dabba(loc=(0,0,0), parent=None, rot=0, seed=7, lid=True, s=1.0):
    """heavy steel tiffin: open box piled high, clip lid leaning behind"""
    e = empty('dab', loc, parent, (0,0,rot)); e.scale = (s,)*3; S = steel(.20); R, h = .088, .070
    revolve('d', [(.001,.0),(R-.006,.0),(R,.006),(R,h),(R+.003,h+.001),(R+.003,h+.004),(R-.0015,h+.0045),(R-.002,h),(R-.002,.006),(.001,.004)], S, e, 80, axis='Z', angle=40); [revolve('r', [(R,z),(R+.0016,z+.002),(R,z+.004)], S, e, 80, axis='Z') for z in (.020,.046)]
    heap(R*.93, .040, e, (0,0,h*.88), seed)
    for sx in (-1, 1): box('cl', (.006,.026,.046), (sx*(R+.006),0,h*.62), S, e, .002); box('cl2', (.012,.022,.005), (sx*(R+.004),0,h+.006), S, e, .001)
    if lid: l = empty('lid', (.010,.150,.074), e, (1.18,0,0)); revolve('l', [(.001,.010),(R-.02,.010),(R-.012,.004),(R+.003,.002),(R+.004,-.010),(R+.002,-.010),(R,.0),(.001,.007)], S, l, 80, axis='Z', angle=30); decal(SUNLOGO(), .074, .066, (0,0,.0106), (0,0,0), l, .4)
    return e
def kadhai(loc=(0,0,0), parent=None, R=.22, fill=True, seed=9, dense=1.0):
    e = empty('kad', loc, parent); B = brass(); pr = [(R*math.sin(a), R*.52*(1-math.cos(a))) for a in np.linspace(.02, PI/2, 14)]
    revolve('k', [(max(.001, r), z) for r, z in pr]+[(R+.012,R*.52+.002),(R+.012,R*.52+.006),(R-.004,R*.52+.005)]+[(max(.001, r*.978), z*.975+.004) for r, z in reversed(pr)], B, e, 96, axis='Z', angle=40)
    for s in (-1, 1): tube('hd', [(s*(R+.006),-.045,R*.50),(s*(R+.045),-.040,R*.58),(s*(R+.055),0,R*.61),(s*(R+.045),.040,R*.58),(s*(R+.006),.045,R*.50)], .0075, B, e, 4)
    if fill: heap(R*.93, .055, e, (0,0,R*.40), seed, n=int(9000*dense), k=1.25)
    return e
def ladle(parent=None, loc=(0,0,0), rot=(0,0,0)):
    e = empty('lad', loc, parent, rot); S = steel(.18); box('h', (.016,.004,.34), (0,0,.20), S, e, .0015); revolve('b', [(.001,0),(.030,.003),(.046,.010),(.047,.012),(.030,.005),(.001,.002)], S, e, 40, (0,.0,.012), (1.15,0,0), 'Z'); return e
def flame(parent, loc, R=.055, n=22, t=(0, 3), seed=1):
    """ring burner with flickering blue flames"""
    r = np.random.default_rng(seed); m = _m(('flame',), lambda: _flame()); revolve('bn', [(.001,.02),(R*.9,.02),(R,.012),(R,-.01),(R*.6,-.02)], iron(), parent, 40, loc, axis='Z')
    for i in range(n):
        a = 2*PI*i/n; o = revolve('fl', [(.0005,0),(.0062,.006),(.0050,.018),(.0005,.040)], m, parent, 10, (loc[0]+R*math.cos(a), loc[1]+R*math.sin(a), loc[2]+.010), (-.5*math.sin(a),.5*math.cos(a),0), 'Z'); o.visible_shadow = False
        for q in range(int((t[1]-t[0])*10)+2): o.scale = (1, 1, r.uniform(.72, 1.25)); o.keyframe_insert('scale', frame=F(t[0]+q*.1))
def _flame():
    n = N('flame'); c = n.coord('Generated'); s = n.add('SeparateXYZ'); n.l.new(c, s.inputs[0]); col = n.ramp(s.outputs[2], .15, .95, srgb('#2a6bff'), srgb('#8fc4ff')); n.n.remove(n.b); em = n.add('Emission'); n.set(em.inputs[0], col); em.inputs[1].default_value = 5.5; tr = n.add('BsdfTransparent'); mx = n.add('MixShader'); n.set(mx.inputs[0], n.math('SUBTRACT', .85, n.math('MULTIPLY', s.outputs[2], .7))); n.l.new(tr.outputs[0], mx.inputs[1]); n.l.new(em.outputs[0], mx.inputs[2]); n.l.new(mx.outputs[0], n.out.inputs[0]); return n.m
def stove(loc=(0,0,0), parent=None, w=.62, t=(0, 3), burners=(-.0,)):
    e = empty('stv', loc, parent); box('b', (w,.40,.055), (0,0,.0375), iron(), e, .010); box('tp', (w-.02,.38,.004), (0,0,.067), simple('#0c0d10', .08, coat=1, name='sglass'), e, .001); [cyl('ft', (x,y,0), (x,y,.012), .014, iron(), e) for x in (-w/2+.05, w/2-.05) for y in (-.15,.15)]
    for bx in burners:
        [box('gr', (.23,.010,.010), (bx,0,.104), iron(), e, .002, (0,0,q)) for q in (0, PI/2, PI/4, -PI/4)]; flame(e, (bx,0,.080), .056, t=t)
        k = cyl('kn', (bx,-.200,.0375), (bx,-.222,.0375), .018, brass(), e, 28)
    return e
# ------------------------------------------------------------------ steam: camera-facing sheets of scrolling ridged noise
def steam(loc, w=.16, h=.34, t=(0, 3), op=.5, parent=None, seed=0, layers=2, speed=.45, on=None):
    for L in range(layers):
        n = N('steam'); uv = n.coord('UV'); s = n.add('SeparateXYZ'); n.l.new(uv, s.inputs[0]); u, v = s.outputs[0], s.outputs[1]; tv = n.add('Value'); q = seed*7.3+L*3.1
        for ts, x in ((t[0]-1, 0), (t[1]+1, (t[1]-t[0]+2)*speed*(1+.25*L))): tv.outputs[0].default_value = x; tv.outputs[0].keyframe_insert('default_value', frame=F(ts))
        for fc in fcurves(n.t):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        warp = n.noise(2.2, 3, .5, _cv(n, n.math('MULTIPLY', u, 1.4), n.math('SUBTRACT', n.math('MULTIPLY', v, 1.3), tv.outputs[0]), q)); uu = n.math('ADD', n.math('SUBTRACT', u, .5), n.math('MULTIPLY', n.math('SUBTRACT', warp, .5), n.math('ADD', .12, n.math('MULTIPLY', v, .75))))
        nz_ = n.noise(1.0, 5, .52, _cv(n, n.math('MULTIPLY', uu, 5.2), n.math('SUBTRACT', n.math('MULTIPLY', v, 1.7), n.math('MULTIPLY', tv.outputs[0], 1.35)), q+9)); ridge = n.math('POWER', n.math('SUBTRACT', 1.0, n.math('ABSOLUTE', n.math('MULTIPLY', n.math('SUBTRACT', nz_, .5), 5.0)), True), 2.2)
        wd = n.math('ADD', .16, n.math('MULTIPLY', v, .24)); side = n.math('SUBTRACT', 1.0, n.math('POWER', n.math('DIVIDE', n.math('ABSOLUTE', uu), wd, True), 2.0), True); fade = n.math('MULTIPLY', n.math('MULTIPLY', v, 9.0, True), n.math('POWER', n.math('SUBTRACT', 1.0, v, True), 1.35)); a = n.math('MULTIPLY', n.math('MULTIPLY', n.math('ADD', ridge, .10), side), n.math('MULTIPLY', fade, op), True)
        n.n.remove(n.b); em = n.add('Emission'); em.inputs[0].default_value = (1, .93, .84, 1); em.inputs[1].default_value = .95; tr = n.add('BsdfTransparent'); mx = n.add('MixShader'); n.set(mx.inputs[0], a); n.l.new(tr.outputs[0], mx.inputs[1]); n.l.new(em.outputs[0], mx.inputs[2]); n.l.new(mx.outputs[0], n.out.inputs[0])
        o = mesh('steam', [(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)], [(0,1,2,3)], n.m, parent, False, uv=[(0,0),(1,0),(1,1),(0,1)], loc=(loc[0]+L*.013,loc[1]+L*.02-.01,loc[2])); fixuv(o); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
        c = o.constraints.new('LOCKED_TRACK'); c.target = C.scene.camera; c.track_axis = 'TRACK_NEGATIVE_Y'; c.lock_axis = 'LOCK_Z'; o['steam'] = 1
        if on is not None:   # starts with the food, grows in
            for tt, q_ in ((on-.034, 0), (on, .02), (on+.45, 1.0)): o.scale = (1, 1, max(q_, 1e-4)); o.keyframe_insert('scale', frame=F(tt))
            for tt, hh in ((on-9, True), (on, False)): o.hide_render = hh; o.keyframe_insert('hide_render', frame=F(tt))
def _cv(n, x, y, z): c = n.add('CombineXYZ'); n.set(c.inputs[0], x); n.set(c.inputs[1], y); c.inputs[2].default_value = z; return c.outputs[0]
def fixuv(o):
    """from_pydata + recalc may reorder the quad: write UVs from the vertex index"""
    me = o.data; Q = ((0,0),(1,0),(1,1),(0,1))
    for l in me.loops: me.uv_layers[0].data[l.index].uv = Q[l.vertex_index]
def aim_steam():
    for o in D().objects:
        if o.get('steam'):
            for c in o.constraints: c.target = C.scene.camera
# ------------------------------------------------------------------ studio
_light = lib.light
def area(loc, e, col='#ffffff', size=1.0, tgt=(0,0,0), sy=None):
    o = _light('AREA', loc, e, col, size, tgt); o.visible_camera = False; return o
def studio(mood='dawn', table=True, surf=None, back=True, k=1.0):
    """table-top set. dawn: indigo air + low warm sun; noon: bright; night: lamp"""
    w = D().worlds.new('w'); C.scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background'] if 'Background' in w.node_tree.nodes else w.node_tree.nodes.new('ShaderNodeBackground'); M = dict(dawn=('#33458f', .55, '#ffb267', 3.9), day=('#9db4d8', .75, '#ffe0b0', 4.6), warm=('#7a5a58', .55, '#ffc27a', 4.2), night=('#141b45', .35, '#ff9d4a', .0))[mood]; bg.inputs[0].default_value = srgb(M[0]); bg.inputs[1].default_value = M[1]*k
    if 'World Output' not in w.node_tree.nodes: q = w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0], q.inputs[0])
    if M[3]:
        l = D().lights.new('sun', 'SUN'); l.energy = M[3]*k; l.angle = math.radians(2.0); l.color = srgb(M[2])[:3]; so = link(D().objects.new('sun', l)); so.rotation_euler = Vector((-.95, .55, .62)).to_track_quat('Z', 'Y').to_euler()
    area((1.0,-1.1,1.1), 13*k, '#cfdcff', 1.2); area((-.9,.9,.8), 22*k, '#ffc68a', .7, (0,0,.05)); area((.2,-.3,1.6), 9*k, '#fff1dd', 1.0)
    if table: mesh('tb', [(-3,-1.6,0),(3,-1.6,0),(3,1.3,0),(-3,1.3,0)], [(0,1,2,3)], surf or oxide(), smooth=False)
    if back:   # out-of-focus stall far behind: panels and lamps
        r = np.random.default_rng(3); cols = {'dawn': ('#2b3a86','#c9771f','#1c2760','#e39a1d','#33459c'), 'day': ('#e39a1d','#f2c879','#3a55b0','#d9e2f2','#e8b04a'), 'warm': ('#8a4a22','#c9771f','#3a2a4a','#e39a1d','#6b3a22'), 'night': ('#10163a','#1c2760','#2a1f3f','#0c1130','#1c2760')}[mood]
        mesh('wl', [(-6,3.4,-1.5),(6,3.4,-1.5),(6,3.4,4),(-6,3.4,4)], [(0,1,2,3)], simple(cols[0], .9, name='bwall'), smooth=False); x = -3.4; i = 0
        while x < 3.4: ww = r.uniform(.25, .8); box('pn', (ww*.86,.1,4), (x+ww/2,3.2-r.uniform(0,.5),.9), simple(cols[i % 5], .8, name='pn'+cols[i % 5]), None, 0); x += ww; i += 1
        for i in range(12): o = _orb((r.uniform(-1.8,1.8), r.uniform(2.0,2.8), r.uniform(.25,1.9)), r.uniform(.018,.035), ('#ffb347','#ffd79a','#ff8f3f')[i % 3], 11)
def _orb(p, r, col, es): o = revolve('orb', [(max(.001, r*math.cos(t)), r*math.sin(t)) for t in np.linspace(-PI/2, PI/2, 9)], emis(col, es), None, 16, p, axis='Z', angle=180); o.visible_shadow = False; return o
# ------------------------------------------------------------------ sign and kiosk
def sign(loc=(0,0,0), parent=None, w=1.5, h=.50, rot=(0,0,0), t=None, bowl3d=True, glow=0.0):
    """board in local XY facing +Z: sun-bowl + the word. t = dict(letters=[sec..], bowl=sec) animates them. returns empty, letters, bowl"""
    e = empty('sign', loc, parent, rot); box('b', (w,h,.036), (0,0,-.018), simple(NIGHT, .42, coat=.25, name='sgb'), e, .008)
    for a in ((w+.03,.022,.05,0,h/2),(w+.03,.022,.05,0,-h/2),(.022,h+.03,.05,w/2,0),(.022,h+.03,.05,-w/2,0)): box('fr', a[:3], (a[3],a[4],-.012), brass(), e, .004)
    cr = simple(CREAM, .35, coat=.4, name='sgl', emit='#ffe2b0' if glow else None, es=glow or 1); L = []; sz = h*.98; x = -w*.115
    for i, (g, dx) in enumerate((('प',.0),('हा',.0),('ट',.0))):
        o = ftext(g, sz, (x, h*.045, .002), (0,0,0), cr, e, 'YatraOne.ttf', 'LEFT', .010, .002); C.view_layer.update(); x += max(c[0] for c in o.bound_box)*.985-(.004*h/.5 if i else 0); L.append(o)
    b = empty('sb', (-w*.295,-h*.02,.004), e); b.scale = (h/.50,)*3; q = 40
    half = lambda R, z0, z1, m, s, y0=0: prism2([(R*math.cos(a), y0+s*R*math.sin(a)) for a in np.linspace(0, PI, q)], z0, z1, m, b)
    half(.150, 0, .016, cr, -1); half(.128, 0, .020, simple(MARI, .4, coat=.4, name='sgy', emit=MARI, es=.35), 1, .006); box('rim', (.330,.024,.026), (0,.0,.012), cr, b, .010); box('ft', (.11,.018,.016), (0,-.150,.008), cr, b, .006); R_ = []
    for i in range(9): a = PI*(i+.5)/9; r = .182+(.006 if i % 2 == 0 else 0); o = box('ry', (.042,.013,.012), (r*math.cos(a), .012+r*math.sin(a), .006), simple(SUN, .4, coat=.4, name='sgr', emit=SUN, es=.5), b, .005, (0,0,a)); R_.append(o)
    e['w'] = w; return e, L, b, R_
def prism2(pts, z0, z1, m, parent=None, bevel=.003):
    n = len(pts); v = [(p[0], p[1], z0) for p in pts]+[(p[0], p[1], z1) for p in pts]; f = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]; return mesh('pr2', v, f, m, parent, True, bevel, 2)
def lampshade(loc, parent, top=.5, on=1.0):
    e = empty('lmp', loc, parent); revolve('ls', [(.014,.13),(.030,.12),(.055,.085),(.120,.015),(.128,0),(.124,0),(.050,.080),(.014,.118)], brass(), e, 48, axis='Z', angle=40); cyl('w', (0,0,.12), (0,0,top), .003, iron(), e, 8); o = _orb((0,0,.030), .030, '#ffd08a', 14*on+.2); o.parent = e
    if on: _light('POINT', (0,0,-.02), 7*on, '#ffc27a', .04, None, e)
    return e
def kiosk(parent=None, stuff=True, side_wm=True, lamps=1.0, shutter=None, hero=True, t=(0, 3)):
    """the 80 sq ft counter, real size: 2.44 m wide, front towards -y, floor z=0. returns dict"""
    e = parent or empty('kiosk'); W, Dp, H = 2.44, 1.9, 2.72; T = tiles(); wd = walnut(); G = dict(root=e)
    box('ct', (W,.56,1.0), (0,-.55,.50), T, e, .004); box('tp', (W+.10,.68,.05), (0,-.56,1.025), walnut('#7a4a2b', 1.6), e, .010); box('kick', (W-.02,.50,.08), (0,-.56,.04), simple('#0c1026', .6, name='kick'), e, .003); box('ed', (W+.104,.012,.018), (0,-.902,1.025), brass(), e, .003)
    box('bk', (W,.05,H), (0,.95,H/2), boards(), e, 0);
    for s in (-1, 1): box('sd', (.05,Dp-.35,H), (s*(W/2-.0),.20,H/2), simple(NIGHT, .55, name='kside'), e, .006); box('post', (.07,.07,H), (s*(W/2),-.80,H/2), wd, e, .008)
    box('rf', (W+.42,2.35,.10), (0,.02,H+.05), wd, e, .012); box('fa', (W+.46,.05,.20), (0,-1.17,H+.04), simple(NIGHT, .45, coat=.2, name='fascia'), e, .006); box('fl', (W+.46,.055,.022), (0,-1.172,H-.05), brass(), e, .003); box('fl', (W+.46,.055,.022), (0,-1.172,H+.13), brass(), e, .003)
    for z, m in ((1.42, 0), (1.78, 1)):
        box('sh', (W-.10,.24,.035), (0,.80,z), wd, e, .005)
        for i in range(12):
            x = -W/2+.20+i*(W-.40)/11
            if m == 0: bowlstack((x,.78,z+.018), e, 3+(i*5) % 4)
            else: o = revolve('jar', [(.001,0),(.055,0),(.060,.02),(.060,.13),(.045,.15),(.045,.165),(.001,.165)], simple(('#f0a21c','#a8622a','#2f7420','#e8d7b0')[i % 4], .25, coat=.8, name='jar%d' % (i % 4)), e, 24, (x,.78,z+.018), axis='Z'); revolve('jl', [(.001,.03),(.048,.03),(.050,0)], brass(), e, 24, (x,.78,z+.180), axis='Z')
    s, L, b, R_ = sign((0,-.62,2.32), e, 1.62, .50, (PI/2,0,0), glow=.0); G.update(sign=s, letters=L, bowl=b, rays=R_); [cyl('ch', (x,-.63,2.57), (x,-.63,H), .006, brass(), e, 8) for x in (-.62,.62)]
    G['lamps'] = [lampshade((x,-.55,1.92), e, H-1.92, lamps) for x in (-1.0,1.0)]
    if stuff:
        st = stove((.42,-.52,1.05), e, .60, t=t); G['kad'] = kadhai((.42,-.52,1.155), e, .20, dense=.6); [bowl((x,-.70,1.05), e, seed=11+i) for i, x in enumerate((-.86,-.66,-.46))]; bowlstack((-.95,-.42,1.05), e, 9); bowlstack((-.78,-.42,1.05), e, 7)
    if side_wm:   # outside and inside of both side walls
        for sx in (-1, 1): wm_plate((sx*(W/2+.028),.12,1.62), (PI/2,0,sx*PI/2), e, 1.10); wm_plate((sx*(W/2-.028),.15,1.55), (PI/2,0,-sx*PI/2), e, .95)
    def fascia(d, Fn, im): d.text((im.size[0]/2, im.size[1]*.52), 'गरमागरम पोहे   •   ६० सेकंदांत   •   सकाळी ६:३० ते ११', font=Fn(92, 'Mukta-Bold.ttf'), fill=CREAM, anchor='mm')
    decal(paint_png('fascia', (2400, 150), fascia), 2.5, .156, (0,-1.197,H+.04), (PI/2,0,0), e, .5); return G
def _wm(d, Fn, im):
    W, H = im.size; d.rounded_rectangle([6, 6, W-7, H-7], 46, fill=(20, 29, 77, 255), outline=MARI, width=9); d.text((W/2, H*.40), 'Tarun Udyojak', font=Fn(int(H*.40), 'Mukta-ExtraBold.ttf'), fill=CREAM, anchor='mm'); d.text((W/2, H*.75), 'तरुण उद्योजक', font=Fn(int(H*.24), 'Mukta-Bold.ttf'), fill=MARI, anchor='mm')
def wm_plate(loc, rot, parent=None, w=.5, name='wm'):
    """in-world Tarun Udyojak plate"""
    p = paint_png('wm', (1100, 330), _wm); return decal(p, w, w*.30, loc, rot, parent, .45)[0]
def bowlstack(loc, parent, n, R=.066):
    e = empty('bst', loc, parent); m = pcoat('#e9d3ac'); [revolve('s', [(.001,.006*i),(R*.7,.006*i),(R,.006*i+.050),(R+.002,.006*i+.052),(R-.002,.006*i+.053),(R*.69,.006*i+.004)], pcoat(CREAM) if i % 2 else kraft(), e, 32, axis='Z', angle=50) for i in range(n)]; return e
# ------------------------------------------------------------------ phone
def phone(png, loc=(0,0,0), rot=(0,0,0), parent=None, w=.075, es=1.05, stand=False):
    """phone, screen facing local -y, bottom edge at z=0"""
    h = w*2.06; e = empty('phone', loc, parent, rot); box('b', (w,.0078,h), (0,0,h/2), simple('#15171c', .22, .85, name='phb'), e, .0035, seg=4); box('g', (w*.965,.001,h*.982), (0,-.0036,h/2), simple('#050607', .07, coat=1, name='phg'), e, .0004)
    n = N('scr'); t = n.tex(png, n.coord('UV')); n.p(Base_Color=(0,0,0,1), Roughness=.2, Emission_Color=t.outputs[0], Emission_Strength=es); sw, sh = w*.93, h*.955; o = mesh('s', [(-sw/2,-.0044,h/2-sh/2),(sw/2,-.0044,h/2-sh/2),(sw/2,-.0044,h/2+sh/2),(-sw/2,-.0044,h/2+sh/2)], [(0,1,2,3)], n.m, e, False, uv=[(0,0),(1,0),(1,1),(0,1)]); fixuv(o)
    if stand: box('st', (w*.72,.040,.010), (0,0,-.001), brass(), e, .003); box('st2', (w*.72,.006,.020), (0,-.012,.006), brass(), e, .002)
    return e, n

def skyg(low='#ff9c5c', mid='#8a5a9a', top='#1f2f7a', k=.9):
    """dawn gradient behind the full-size kiosk"""
    t = C.scene.world.node_tree; bg = [n for n in t.nodes if n.type == 'BACKGROUND'][0]; c = t.nodes.new('ShaderNodeTexCoord'); s = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e.new(.5)
    for q, p, h in zip(e, (.0, .16, .42), (low, mid, top)): q.position = p; q.color = srgb(h)
    t.links.new(c.outputs['Generated'], s.inputs[0]); t.links.new(s.outputs[2], r.inputs[0]); t.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = k

"""(vafa-momos: jamun + deep teal + bamboo + chutney coral) Materials, helpers, stove, steam, sets and phone of the "Miniature Dukaan" style, taken over from poha-brand and recoloured for the vadapav-brand reel (props of this reel: props.py).
Look: red oxide, chilli red, mirchi green, besan gold. Fonts: Hind + Anek Devanagari. Units are metres for table-top props; the kiosk is modelled at real size and scaled where it is used as a miniature."""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); JB = os.path.abspath(HERE+'/../../jcb-hisab/blender'); sys.path.insert(0, JB)
import lib
from lib import *
HERE = os.path.dirname(os.path.abspath(__file__)); PI = math.pi; FD = os.path.abspath(HERE+'/../fonts'); TX = os.path.join(HERE, 'tex'); os.makedirs(TX, exist_ok=True)
INDIGO, NIGHT, MARI, SUN, CREAM, CORAL = '#7d1f5e', '#0b2a33', '#f6b23c', '#ff7a3a', '#fff3df', '#ef5a3c'   # jamun, deep teal ink, bamboo gold, orange, dough cream, chutney coral
T0 = 0.0
def F(t): return (t-T0)*30+1
# ------------------------------------------------------------------ materials
def _m(key, fn): return mat(('pk',)+key, fn)
def brass(): return _m(('brass',), lambda: (lambda n: (n.p(Base_Color=n.mix(n.ramp(n.noise(5, 5, .6, n.coord()), .35, .75), srgb('#d9a441'), srgb('#b67a26')), Metallic=1.0, Roughness=n.math('ADD', .16, n.math('MULTIPLY', n.noise(9, 5, .7, n.coord()), .16))), n.m)[1])(N('brass')))
def steel(r=.24): return simple('#c4c8cc', r, 1.0, name='pksteel')
def iron(): return _m(('iron',), lambda: (lambda n: (n.p(Base_Color=srgb('#1a1a1c'), Metallic=.6, Roughness=n.math('ADD', .30, n.math('MULTIPLY', n.noise(12, 5, .7, n.coord()), .25))), n.bump(n.noise(90, 3, .6, n.coord()), .12, .001), n.m)[2])(N('iron')))
def oxide(c='#08303a', c2='#12626a', r=.26):
    """polished green oxide floor: cloudy pigment, trowel marks, hairline scratches"""
    def f():
        n = N('oxide'); v = n.coord(); a = n.ramp(n.noise(2.6, 7, .62, v), .30, .72); b = n.noise(26, 5, .7, v); c_ = n.mix(a, srgb(c), srgb(c2)); c_ = n.mix(n.math('MULTIPLY', n.ramp(b, .50, .78), .22), c_, srgb('#6fb6b8')); n.p(Base_Color=c_, Roughness=n.math('ADD', r, n.math('MULTIPLY', a, .16)), Coat_Weight=.25, Coat_Roughness=.18); n.bump(b, .05, .002); return n.m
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
        if sss and 0: n.b.inputs['Subsurface Radius'].default_value = (1.0, .55, .15); n.b.inputs['Subsurface Scale'].default_value = .0025
        return n.m
    return _m(('isl', name, tuple(cols)), f)
def tiles(cols=('#5e1546','#7d1f5e','#93306f','#6c1a50','#b0528c'), w=.075, h=.15, grout='#2a0a20'):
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
def boards(c='#f3dcae', w=.11):
    """painted tongue-and-groove panel"""
    def f():
        n = N('tng'); v = n.coord(); s = n.add('SeparateXYZ'); n.l.new(v, s.inputs[0]); u = n.math('DIVIDE', n.math('ADD', s.outputs[0], 50*w), w); fu = n.math('FRACT', u); d = n.math('MULTIPLY', n.math('MINIMUM', fu, n.math('SUBTRACT', 1.0, fu)), w); g = n.ramp(d, .001, .006); gr = n.noise(14, 5, .7, n.coord('Object', (3, 3, .25)))
        n.p(Base_Color=n.mix(g, srgb('#8a6a3c'), n.mix(n.math('MULTIPLY', gr, .3), srgb(c), srgb('#d8b478'))), Roughness=.48); n.bump(n.math('ADD', g, n.math('MULTIPLY', gr, .12)), .5, .004); return n.m
    return _m(('boards', c, w), f)
# ------------------------------------------------------------------ text
def ftext(s, size, loc, rot, m, parent=None, fn='Anek-800.ttf', align='CENTER', ext=.004, bevel=.001): return text(s, size, loc, rot, m, parent, os.path.join(FD, fn), align, ext, 0, bevel)
def stext(s, size, loc, rot, m, parent=None, fn='Anek-800.ttf', ext=.004, bevel=.001):
    """3D text with proper Devanagari shaping (conjuncts): shaped by PIL, traced, extruded. centred on x, baseline-ish at the middle"""
    import cv2; from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(f'{FD}/{fn}', 700); b = f.getbbox(s); im = Image.new('L', (b[2]-b[0]+80, b[3]-b[1]+80), 0); ImageDraw.Draw(im).text((40-b[0], 40-b[1]), s, font=f, fill=255); a = cv2.GaussianBlur(np.array(im), (0, 0), 1.6); cs, _ = cv2.findContours((a > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    cu = D().curves.new('stx', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; k = size/700; W, H = im.size
    for c in cs:
        q = cv2.approxPolyDP(c, .9, True)[:, 0]
        if len(q) < 4: continue
        sp = cu.splines.new('POLY'); sp.points.add(len(q)-1); sp.use_cyclic_u = True
        for p, (x, y) in zip(sp.points, q): p.co = ((x-W/2)*k, (H/2-y)*k, 0, 1)
    cu.extrude = ext; cu.bevel_depth = bevel; cu.bevel_resolution = 2; cu.materials.append(m); o = link(D().objects.new('stx', cu), parent); o.location = loc; o.rotation_euler = rot; return o
def _digits(d, FF):
    """Hind draws Devanagari digits in Latin shapes: digits inside Hind text are set in Anek"""
    raw = d.text
    def text(xy, s, font=None, fill=None, anchor='la', **k):
        if 'Hind' not in str(font.path) or not re.search('[०-९]', s): return raw(xy, s, font=font, fill=fill, anchor=anchor, **k)
        A = FF(font.size, 'Anek-700.ttf'); R = [(t, A if t[0] in '०१२३४५६७८९' else font) for t in re.findall('[०-९]+|[^०-९]+', s)]; w = [f.getlength(t) for t, f in R]; x = xy[0]-dict(l=0, m=.5, r=1)[anchor[0]]*sum(w)
        base = xy[1]+(sum(font.getmetrics())/2-font.getmetrics()[1] if anchor[1] == 'm' else font.getmetrics()[0])
        for (t, f), q in zip(R, w): raw((x, base), t, font=f, fill=fill, anchor='ls'); x += q
    d.text = text
def paint_png(name, wh, draw, ss=1):
    """draw(d, F, im) on a transparent canvas, cached by name; F(size, font) -> ImageFont with full shaping"""
    from PIL import Image, ImageDraw, ImageFont
    p = f'{TX}/{name}.png'
    if not os.path.exists(p) or os.environ.get('RETEX'):
        im = Image.new('RGBA', wh, (0, 0, 0, 0)); d = ImageDraw.Draw(im); FF = lambda s, f='Anek-800.ttf': ImageFont.truetype(f'{FD}/{f}', int(s)); _digits(d, FF); draw(d, FF, im); t = f'{p}.{os.getpid()}.png'; im.save(t); os.replace(t, p)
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
def note(name, lines, wh, col=CREAM, font='Hind-Bold.ttf', gap=1.25, align='mm'):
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
def fork(loc, rot, parent=None, s=1.0):
    e = empty('fork', loc, parent, rot); e.scale = (s,)*3; w = simple('#d9b27c', .6, name='fwood'); box('h', (.0085,.0018,.085), (0,0,.060), w, e, .0006); box('n', (.014,.0018,.022), (0,0,.010), w, e, .0006); [box('t', (.0026,.0018,.020), (x,0,-.009), w, e, .0005) for x in (-.0055,0,.0055)]; return e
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
        wd = n.math('ADD', .16, n.math('MULTIPLY', v, .24)); side = n.math('SUBTRACT', 1.0, n.math('POWER', n.math('DIVIDE', n.math('ABSOLUTE', uu), wd, True), 2.0), True); fade = n.math('MULTIPLY', n.math('MULTIPLY', v, 9.0, True), n.math('POWER', n.math('SUBTRACT', 1.0, v, True), 1.35)); a = n.math('MULTIPLY', n.math('MULTIPLY', n.math('ADD', ridge, .10), side), n.math('MULTIPLY', fade, op*.58), True)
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
    """table-top set in red oxide. dawn: warm key + cool rim; day: bright; warm: lamp glow; night: dark"""
    w = D().worlds.new('w'); C.scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background'] if 'Background' in w.node_tree.nodes else w.node_tree.nodes.new('ShaderNodeBackground'); M = dict(dawn=('#6d5a5e', .55, '#ffd2a0', 5.2), day=('#d8cbb8', .75, '#ffeacb', 5.0), warm=('#7a5a4a', .55, '#ffcb8c', 5.0), night=('#2a1418', .35, '#ff9d4a', .0))[mood]; bg.inputs[0].default_value = srgb(M[0]); bg.inputs[1].default_value = M[1]*k
    if 'World Output' not in w.node_tree.nodes: q = w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0], q.inputs[0])
    if M[3]:
        l = D().lights.new('sun', 'SUN'); l.energy = M[3]*k; l.angle = math.radians(2.0); l.color = srgb(M[2])[:3]; so = link(D().objects.new('sun', l)); so.rotation_euler = Vector((-.95, .55, .62)).to_track_quat('Z', 'Y').to_euler()
    area((1.0,-1.1,1.1), 21*k, '#fff3e6', 1.2); area((-.9,.9,.8), 20*k, '#ffc68a', .7, (0,0,.05)); area((.2,-.3,1.6), 13*k, '#fff1dd', 1.0); area((1.2,.8,.7), 8*k, '#9fd0c0', .7, (0,0,.05))
    if table: mesh('tb', [(-3,-1.6,0),(3,-1.6,0),(3,1.3,0),(-3,1.3,0)], [(0,1,2,3)], surf or oxide(), smooth=False)
    if back:   # out-of-focus stall far behind: panels and bulbs
        r = np.random.default_rng(3); cols = {'dawn': ('#4a1338','#d9973a','#0c3b44','#d9512f','#17616a'), 'day': ('#f0cf96','#f8ead0','#d9512f','#e6ad58','#1f7f86'), 'warm': ('#5e1a48','#d98a34','#0f4650','#d0502c','#4a1a3a'), 'night': ('#160a1c','#22102a','#0a2028','#1c0c22','#2a1434')}[mood]
        mesh('wl', [(-6,3.4,-1.5),(6,3.4,-1.5),(6,3.4,4),(-6,3.4,4)], [(0,1,2,3)], simple(cols[0], .9, name='bwall'), smooth=False); x = -3.4; i = 0
        while x < 3.4: ww = r.uniform(.25, .8); box('pn', (ww*.86,.1,4), (x+ww/2,3.2-r.uniform(0,.5),.9), simple(cols[i % 5], .8, name='pn'+cols[i % 5]), None, 0); x += ww; i += 1
        for i in range(12): o = _orb((r.uniform(-1.8,1.8), r.uniform(2.0,2.8), r.uniform(.25,1.9)), r.uniform(.018,.035), ('#ffb347','#ffd79a','#ff8f3f')[i % 3], 11)
def _orb(p, r, col, es): o = revolve('orb', [(max(.001, r*math.cos(t)), r*math.sin(t)) for t in np.linspace(-PI/2, PI/2, 9)], emis(col, es), None, 16, p, axis='Z', angle=180); o.visible_shadow = False; return o
def prism2(pts, z0, z1, m, parent=None, bevel=.003):
    n = len(pts); v = [(p[0], p[1], z0) for p in pts]+[(p[0], p[1], z1) for p in pts]; f = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]; return mesh('pr2', v, f, m, parent, True, bevel, 2)
def lampshade(loc, parent, top=.5, on=1.0):
    e = empty('lmp', loc, parent); revolve('ls', [(.014,.13),(.030,.12),(.055,.085),(.120,.015),(.128,0),(.124,0),(.050,.080),(.014,.118)], brass(), e, 48, axis='Z', angle=40); cyl('w', (0,0,.12), (0,0,top), .003, iron(), e, 8); o = _orb((0,0,.030), .030, '#ffd08a', 14*on+.2); o.parent = e
    if on: _light('POINT', (0,0,-.02), 7*on, '#ffc27a', .04, None, e)
    return e
def _wm(d, Fn, im):
    W, H = im.size; d.rounded_rectangle([6, 6, W-7, H-7], 46, fill=(11, 42, 51, 255), outline=MARI, width=9); d.text((W/2, H*.40), 'Tarun Udyojak', font=Fn(int(H*.40), 'Anek-800.ttf'), fill=CREAM, anchor='mm'); d.text((W/2, H*.75), 'तरुण उद्योजक', font=Fn(int(H*.24), 'Hind-Bold.ttf'), fill=MARI, anchor='mm')
def wm_plate(loc, rot, parent=None, w=.5, name='wm'):
    """in-world Tarun Udyojak plate"""
    p = paint_png('wm', (1100, 330), _wm); return decal(p, w, w*.30, loc, rot, parent, .45)[0]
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

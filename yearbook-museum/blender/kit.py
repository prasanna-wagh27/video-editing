"""Museum yearbook kit: render setup, PBR materials from Poly Haven scans, gold frames, text, noise terrain. Units are metres."""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.environ['YB']; PH = ROOT+'/ph'; PHOTOS = ROOT+'/photos'
PI = math.pi; D = bpy.data
def srgb(h, a=1.0):
    c = [int(h.lstrip('#')[i:i+2], 16)/255 for i in (0, 2, 4)]; return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)+(a,)
def reset(): 
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils; addon_utils.enable('cycles'); addon_utils.enable('io_scene_gltf2'); _M.clear()
_M = {}
def link(o): bpy.context.scene.collection.objects.link(o); return o
def setup(w=1080, h=1920, spp=48, exposure=0.0, bounces=6, view='Khronos PBR Neutral'):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = bounces; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.render.use_persistent_data = True; s.view_settings.view_transform = view; s.view_settings.exposure = exposure; s.render.fps = 30; s.render.image_settings.file_format = 'PNG'
# ---------------------------------------------------------------- materials
class Nodes:
    def __init__(s, name):
        s.m = D.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.t.nodes.new('ShaderNodeOutputMaterial'); s.b = s.t.nodes.new('ShaderNodeBsdfPrincipled'); s.t.links.new(s.b.outputs[0], s.out.inputs[0])
    def n(s, k, **a):
        x = s.t.nodes.new('ShaderNode'+k); [setattr(x, p, v) for p, v in a.items()]; return x
    def l(s, a, b): s.t.links.new(a, b)
    def set(s, **a):
        for k, v in a.items():
            i = s.b.inputs[k.replace('_', ' ')]; s.l(v, i) if hasattr(v, 'links') else setattr(i, 'default_value', v)
    def coord(s, k='Object'): return s.n('TexCoord').outputs[k]
    def mapped(s, scale, vec=None):
        m = s.n('Mapping'); m.inputs['Scale'].default_value = (scale,)*3 if not hasattr(scale, '__len__') else scale; s.l(vec or s.coord(), m.inputs[0]); return m.outputs[0]
    def tex(s, f, vec, data=False):
        t = s.n('TexImage', projection='BOX', projection_blend=.25); t.image = D.images.load(f, check_existing=True)
        if data: t.image.colorspace_settings.name = 'Non-Color'
        s.l(vec, t.inputs[0]); return t.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.n('Mix', data_type='RGBA', blend_type=mode); ins = (x.inputs[0], x.inputs[6], x.inputs[7])
        for i, v in zip(ins, (f, a, b)): s.l(v, i) if hasattr(v, 'links') else setattr(i, 'default_value', v)
        return x.outputs[2]
    def ramp(s, v, a, b):
        r = s.n('MapRange', interpolation_type='SMOOTHSTEP'); s.l(v, r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value = a, b; return r.outputs[0]
    def noise(s, scale, det=5, vec=None):
        n = s.n('TexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; s.l(vec or s.coord(), n.inputs[0]); return n.outputs[0]
def scan(name, size, tint='#ffffff', bump=.6, rough=None, rk=1.0, coat=0.0, val=1.0, sat=1.0, **kw):
    k = ('scan', name, size, tint, bump, rough, rk, coat, val, sat)
    if k in _M: return _M[k]
    N = Nodes(name); v = N.mapped(1/size); c = N.tex(f'{PH}/{name}_diff.jpg', v); h = N.n('HueSaturation'); N.l(c, h.inputs['Color']); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val
    N.set(Base_Color=N.mix(1.0, h.outputs[0], srgb(tint), 'MULTIPLY'), Coat_Weight=coat, Coat_Roughness=.06, **kw)
    if rough is None: m = N.n('Math', operation='MULTIPLY'); N.l(N.tex(f'{PH}/{name}_rough.jpg', v, True), m.inputs[0]); m.inputs[1].default_value = rk; N.set(Roughness=m.outputs[0])
    else: N.set(Roughness=rough)
    if bump: nm = N.n('NormalMap'); nm.inputs[0].default_value = bump; N.l(N.tex(f'{PH}/{name}_nor.jpg', v, True), nm.inputs[1]); N.set(Normal=nm.outputs[0])
    _M[k] = N.m; return N.m
def gold(c='#d9a441', r=.26, wear=.5):
    k = ('gold', c, r)
    if k not in _M:
        N = Nodes('gold'); a = N.noise(9, 7); b = N.noise(60, 4); x = N.ramp(a, .45, .85); N.set(Base_Color=N.mix(x, srgb(c), srgb('#b07a30')), Metallic=1.0); q = N.n('MapRange'); N.l(a, q.inputs[0]); q.inputs[3].default_value, q.inputs[4].default_value = r*.7, r*1.7; N.set(Roughness=q.outputs[0]); bp = N.n('Bump'); bp.inputs[0].default_value = .12; bp.inputs['Distance'].default_value = .003; N.l(b, bp.inputs['Height']); N.set(Normal=bp.outputs[0]); _M[k] = N.m
    return _M[k]
MEAN = {'plastered_wall_04': .27, 'worn_plaster_wall': .155, 'white_rough_plaster': .45, 'painted_plaster_wall': .37, 'plastered_wall_02': .46, 'terry_cloth': .3, 'weathered_planks': .065}
def plain(c, r=.5, metal=0.0, emit=0.0, real=('plastered_wall_04', 1.1, .8), ao=0.0, **kw):
    """painted or moulded surface. Never one flat colour: a photo-scanned surface gives it stains, wear, uneven gloss and small bumps. real = (scan, size in metres, strength)"""
    k = ('plain', c, r, metal, emit, real, ao, tuple(kw))
    if k in _M: return _M[k]
    N = Nodes('plain')
    if emit or not real: N.set(Base_Color=srgb(c), Roughness=r, Metallic=metal, **kw)
    else:
        f, size, st = real; v = N.mapped(1/size); bw = N.n('RGBToBW'); N.l(N.tex(f'{PH}/{f}_diff.jpg', v), bw.inputs[0]); q = N.n('Math', operation='MULTIPLY_ADD'); N.l(bw.outputs[0], q.inputs[0]); q.inputs[1].default_value = st/MEAN.get(f, .3); q.inputs[2].default_value = 1-st
        g = N.n('MapRange'); N.l(N.noise(1.1/size, 6), g.inputs[0]); g.inputs[1].default_value, g.inputs[2].default_value = .3, .7; g.inputs[3].default_value, g.inputs[4].default_value = 1-.22*st, 1.06; m = N.n('Math', operation='MULTIPLY'); N.l(q.outputs[0], m.inputs[0]); N.l(g.outputs[0], m.inputs[1]); col = N.mix(1.0, srgb(c), m.outputs[0], 'MULTIPLY')
        if ao: a = N.n('AmbientOcclusion', samples=2); a.inputs['Distance'].default_value = ao; w = N.ramp(a.outputs['AO'], .25, .95); col = N.mix(1.0, col, N.mix(w, srgb('#8a7358'), (1, 1, 1, 1)), 'MULTIPLY')
        t = N.n('MapRange'); N.l(N.tex(f'{PH}/{f}_rough.jpg', v, True), t.inputs[0]); t.inputs[1].default_value, t.inputs[2].default_value = .3, 1.0; t.inputs[3].default_value, t.inputs[4].default_value = r*.75, min(1, r*1.3); nm = N.n('NormalMap'); nm.inputs[0].default_value = .45*st; N.l(N.tex(f'{PH}/{f}_nor.jpg', v, True), nm.inputs[1]); N.set(Base_Color=col, Roughness=t.outputs[0], Metallic=metal, Normal=nm.outputs[0], **kw)
    if emit: N.set(Emission_Color=srgb(c), Emission_Strength=emit)
    _M[k] = N.m; return N.m
def wood(name='weathered_planks', size=1.6, tint='#ffffff', val=1.0, sat=1.0, rough=.85, bump=1.0, axis=0):
    """scanned timber; every object gets its own part of the plank, grain along the given axis"""
    k = ('wood', name, size, tint, val, sat, axis)
    if k in _M: return _M[k]
    N = Nodes(name); rnd = N.n('ObjectInfo').outputs['Random']; mv = N.n('Mapping'); N.l(N.coord(), mv.inputs[0]); mv.inputs['Scale'].default_value = (1/size,)*3; co = N.n('CombineXYZ'); 
    for i, f in enumerate((7.3, 3.1, 5.7)): q = N.n('Math', operation='MULTIPLY'); N.l(rnd, q.inputs[0]); q.inputs[1].default_value = f; N.l(q.outputs[0], co.inputs[i])
    N.l(co.outputs[0], mv.inputs['Location'])
    if axis: mv.inputs['Rotation'].default_value = (0, 0, PI/2) if axis == 1 else (0, PI/2, 0)
    h = N.n('HueSaturation'); N.l(N.tex(f'{PH}/{name}_diff.jpg', mv.outputs[0]), h.inputs['Color']); h.inputs['Saturation'].default_value = sat; b = N.n('MapRange'); N.l(rnd, b.inputs[0]); b.inputs[3].default_value, b.inputs[4].default_value = val*.75, val*1.2; N.l(b.outputs[0], h.inputs['Value']); nm = N.n('NormalMap'); nm.inputs[0].default_value = bump; N.l(N.tex(f'{PH}/{name}_nor.jpg', mv.outputs[0], True), nm.inputs[1]); N.set(Base_Color=N.mix(1.0, h.outputs[0], srgb(tint), 'MULTIPLY'), Roughness=rough, Normal=nm.outputs[0]); _M[k] = N.m; return N.m
def photomat(f, glow=.80):
    """printed photo: mostly its own colours, so the warm lamps do not turn white skies beige; a little room light on top"""
    N = Nodes('photo'); t = N.n('TexImage', extension='EXTEND'); t.image = D.images.load(f, check_existing=True); N.l(N.coord('UV'), t.inputs[0]); x = N.n('VectorMath', operation='SCALE'); x.inputs['Scale'].default_value = .2; N.l(t.outputs[0], x.inputs[0]); N.set(Base_Color=x.outputs[0], Roughness=.55, Specular_IOR_Level=.25, Emission_Color=t.outputs[0], Emission_Strength=glow); N.m.cycles.emission_sampling = 'NONE'; return N.m
# ---------------------------------------------------------------- meshes
def mesh(name, v, f, m=None, uv=None, smooth=False, bevel=0, loc=(0,0,0), rot=(0,0,0)):
    me = D.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], [tuple(i) for i in f]); me.update()
    if uv is not None: me.uv_layers.new().data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    if m: me.materials.append(m)
    o = link(D.objects.new(name, me)); o.location, o.rotation_euler = loc, rot
    if smooth: me.shade_smooth()
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    return o
def box(size, loc, m, bevel=.01, rot=(0,0,0), name='box'):
    x, y, z = (s/2 for s in size); v = [(a*x, b*y, c*z) for c in (-1,1) for a, b in ((-1,-1),(1,-1),(1,1),(-1,1))]; return mesh(name, v, [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], m, bevel=bevel, loc=loc, rot=rot)
def sweep(name, prof, path, m, closed=False, smooth=True):
    """profile points are given per path station: path = list of functions (u, w) -> xyz"""
    n = len(prof); V = [p(u, w) for p in path for u, w in prof]; k = len(path); F = [(i*n+j, i*n+j+1, ((i+1) % k)*n+j+1, ((i+1) % k)*n+j) for i in range(k if closed else k-1) for j in range(n-1)]
    o = mesh(name, V, F, m, smooth=smooth); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if smooth: e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(38)
    return o
def lathe(prof, loc, m, seg=40, name='lathe'):
    path = [(lambda u, w, a=a: (u*math.cos(a), u*math.sin(a), w)) for a in np.linspace(0, 2*PI, seg, endpoint=False)]; o = sweep(name, prof, path, m, True); o.location = loc; return o
def text(s, size, loc, rot, m, font='Cormorant-600', ext=.002, spacing=1.0, align='CENTER'):
    c = D.curves.new('t', 'FONT'); c.body = s; c.size = size; c.font = D.fonts.load(f'{HERE}/../fonts/{font}.ttf', check_existing=True); c.align_x = align; c.align_y = 'CENTER'; c.extrude = ext; c.bevel_depth = ext*.3; c.space_character = spacing; c.materials.append(m); o = link(D.objects.new('t', c)); o.location, o.rotation_euler = loc, rot; return o
FRAME = [(0,.0),(.0,.055),(.012,.07),(.03,.072),(.04,.055),(.055,.045),(.085,.05),(.11,.07),(.125,.095),(.145,.105),(.165,.1),(.175,.08),(.18,.05),(.18,-.0)]
CLIPS = ROOT+'/clips'
def clipmat(n, glow=.80):
    m = photomat(f'{CLIPS}/{n}/0001.jpg', glow); t = [x for x in m.node_tree.nodes if x.type == 'TEX_IMAGE'][0]; k = len(os.listdir(f'{CLIPS}/{n}')); t.image.source = 'SEQUENCE'; u = t.image_user; u.frame_duration = k; u.frame_start = 1; u.frame_offset = 0; u.use_auto_refresh = True; return m
def frame(name, h=1.9, loc=(0,0,0), yaw=0.0, k=1.0, mat_w=.09, title=None, sub=None, plate=True, lamp=True):
    """framed photo on a wall. local axes: x right, z up, -y out of the wall. returns the parent empty and its picture size"""
    clip = os.path.isdir(f'{CLIPS}/{name}'); im = D.images.load(f'{CLIPS}/{name}/0002.jpg' if clip else f'{PHOTOS}/{name}.jpg', check_existing=True); a = im.size[0]/im.size[1]; w = h*a; e = link(D.objects.new('fr_'+name, None)); objs = []
    X, Z = w/2+mat_w, h/2+mat_w; cs = [(-1,-1),(1,-1),(1,1),(-1,1)]
    path = [(lambda u, q, sx=sx, sz=sz: (sx*(X+u*k), -q*k, sz*(Z+u*k))) for sx, sz in cs]
    objs.append(sweep('gold', FRAME, path, gold(), True)); objs.append(mesh('mount', [(-X,-.014,-Z),(X,-.014,-Z),(X,-.014,Z),(-X,-.014,Z)], [(0,1,2,3)], plain('#f1eadb', .9)))
    objs.append(sweep('fillet', [(0,.014),(0,.026),(.012,.026),(.014,.014)], [(lambda u, q, sx=sx, sz=sz: (sx*(w/2+u), -q, sz*(h/2+u))) for sx, sz in cs], gold('#c99335', .3), True))
    objs.append(mesh('photo', [(-w/2,-.02,-h/2),(w/2,-.02,-h/2),(w/2,-.02,h/2),(-w/2,-.02,h/2)], [(0,1,2,3)], clipmat(name) if clip else photomat(f'{PHOTOS}/{name}.jpg'), uv=[(0,0),(1,0),(1,1),(0,1)]))
    top = Z+.18*k; bot = -top
    if plate and title:
        g = plain('#e9d3a0', .35, .55); objs.append(box((max(.74, .066*len(title)+.12), .018, .23 if sub else .15), (0, -.012, bot-.22), g, .006)); ink = plain('#2a1a0a', .5); objs.append(text(title, .115, (0, -.024, bot-.22+(.035 if sub else 0)), (PI/2,0,0), ink, ext=.001, spacing=1.05))
        if sub: objs.append(text(sub, .07, (0, -.024, bot-.292), (PI/2,0,0), ink, 'Cormorant-500i', .001))
    if lamp:
        g = gold('#d8b066', .22); objs += [box((.05,.03,.12), (0,-.015,top+.1), g, .008), box((.02,.34,.02), (0,-.18,top+.17), g, .006), box((min(w*.55,.9),.06,.045), (0,-.36,top+.165), g, .018)]
        L = D.lights.new('pl', 'AREA'); L.shape = 'RECTANGLE'; L.size, L.size_y = min(w*.5,.85), .05; L.energy = 26*h/1.9; L.color = srgb('#ffdfb0')[:3]; lo = link(D.objects.new('pl', L)); lo.location = (0,-.36,top+.135); lo.rotation_euler = (Vector((0,.05,-h*.35))-Vector(lo.location)).to_track_quat('-Z','X').to_euler(); objs.append(lo)
    for o in objs: o.parent = e
    e.location, e.rotation_euler = loc, (0,0,yaw); return e, w, h
def model(k, loc=(0,0,0), scale=1.0, rot=0.0, pick=None):
    before = set(D.objects); bpy.ops.import_scene.gltf(filepath=f'{PH}/m/{k}/{k}.gltf'); new = [o for o in D.objects if o not in before]; e = link(D.objects.new(k, None))
    for o in new:
        if o.parent is None: o.parent = e
    e.location, e.rotation_euler, e.scale = loc, (0,0,rot), (scale,)*3; return e, new
def area(loc, tgt, e, size, col='#ffffff', sy=None, cam=False):
    L = D.lights.new('a', 'AREA'); L.energy = e; L.color = srgb(col)[:3]; L.shape = 'RECTANGLE'; L.size, L.size_y = size, sy or size; o = link(D.objects.new('a', L)); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera = cam; o.visible_glossy = cam; return o
def cam(pos, tgt, lens=28, f=4.0, focus=None):
    c = D.cameras.new('c'); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.clip_end = 60000; c.dof.use_dof = f > 0; c.dof.aperture_fstop = f or 8; c.dof.focus_distance = focus or (Vector(tgt)-Vector(pos)).length; o = link(D.objects.new('c', c)); o.location = pos; o.rotation_euler = (Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera = o; return o
def world(k, s=1.0, rot=0.0, sat=1.0):
    w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputWorld'); b = t.nodes.new('ShaderNodeBackground'); t.links.new(b.outputs[0], o.inputs[0]); b.inputs[1].default_value = s
    e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = D.images.load(f'{PH}/{k}.hdr'); m = t.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value = (0,0,rot); c = t.nodes.new('ShaderNodeTexCoord'); t.links.new(c.outputs['Generated'], m.inputs[0]); t.links.new(m.outputs[0], e.inputs[0]); h = t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; t.links.new(e.outputs[0], h.inputs['Color']); t.links.new(h.outputs[0], b.inputs[0]); return w
def sun(el, az, e=4, col='#fff0dc', ang=.6):
    L = D.lights.new('s', 'SUN'); L.energy = e; L.angle = math.radians(ang); L.color = srgb(col)[:3]; o = link(D.objects.new('s', L)); a, b = math.radians(el), math.radians(az); o.rotation_euler = Vector((math.cos(a)*math.sin(b), math.cos(a)*math.cos(b), math.sin(a))).to_track_quat('Z','Y').to_euler(); return o
# ---------------------------------------------------------------- noise with slope damping: gives eroded-looking ridges
def vnoise(x, y, seed=0):
    r = np.random.default_rng(seed).random((256, 256)); i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, g = x-i, y-j; u, v = f*f*f*(f*(f*6-15)+10), g*g*g*(g*(g*6-15)+10); du, dv = 30*f*f*(f*(f-2)+1), 30*g*g*(g*(g-2)+1); q = lambda a, b: r[a & 255, b & 255]
    a, b, c, d = q(i,j), q(i+1,j), q(i,j+1), q(i+1,j+1); return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v, du*((b-a)+(a-b-c+d)*v), dv*((c-a)+(a-b-c+d)*u)
def eroded(x, y, octv=11, seed=0):
    a = np.zeros_like(x); b = 1.0; dx = np.zeros_like(x); dy = np.zeros_like(x)
    for k in range(octv): n, p, q = vnoise(x, y, seed+k); dx += p*b; dy += q*b; a += b*n/(1+dx*dx+dy*dy); b *= .5; x, y = 1.6*x-1.2*y+13.7, 1.2*x+1.6*y-7.1
    return a
def grid(name, X, Y, Z, m):
    n, k = X.shape; V = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32); i = (np.arange(n-1)[:, None]*k+np.arange(k-1)).ravel(); F = np.stack([i, i+1, i+k+1, i+k], 1).astype(np.int32)
    me = D.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth(); me.materials.append(m); return link(D.objects.new(name, me))

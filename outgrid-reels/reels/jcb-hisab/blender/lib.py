"""Blender helpers for the jcb-hisab reel: mesh builders, materials, assets, text, render settings."""
import bpy, bmesh, math, os, json, random
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
HERE = os.path.dirname(os.path.abspath(__file__)); AS = os.path.join(HERE, 'assets'); TEX = os.path.join(AS, 'tex')
FONTS = os.path.abspath(os.path.join(HERE, '../../../shared/fonts'))
C = bpy.context
def D(): return bpy.data
def srgb(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple((x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c) + (a,)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils
    addon_utils.enable('cycles'); addon_utils.enable('io_scene_fbx'); addon_utils.enable('io_scene_gltf2')
    MATS.clear(); IMGS.clear(); FNT.clear(); MESHC.clear()
MATS, IMGS, FNT, MESHC = {}, {}, {}, {}
# ------------------------------------------------------------------ objects
def link(o, parent=None):
    C.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def empty(name, loc=(0,0,0), parent=None, rot=(0,0,0)):
    o = D().objects.new(name, None); o.location = loc; o.rotation_euler = rot; o.empty_display_size = .1
    return link(o, parent)
def mesh(name, v, f, mat=None, parent=None, smooth=True, bevel=0, seg=2, loc=(0,0,0), rot=(0,0,0), uv=None, angle=35):
    me = D().meshes.new(name); me.from_pydata([tuple(p) for p in v], [], [tuple(i) for i in f]); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if uv is not None:
        l = me.uv_layers.new(); l.data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    o = D().objects.new(name, me); o.location = loc; o.rotation_euler = rot
    if mat: me.materials.append(mat)
    link(o, parent)
    if bevel:
        m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(angle); m.harden_normals = True
    if smooth:
        me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
        if not bevel:
            try: me.set_sharp_from_angle(angle=math.radians(angle))
            except Exception: pass
    return o
def box(name, size, loc=(0,0,0), mat=None, parent=None, bevel=.015, rot=(0,0,0), seg=2, taper=None):
    x, y, z = [s/2 for s in size]; t = taper or (1, 1)
    v = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x*t[0],-y*t[1],z),(x*t[0],-y*t[1],z),(x*t[0],y*t[1],z),(-x*t[0],y*t[1],z)]
    f = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    return mesh(name, v, f, mat, parent, True, min(bevel, min(size)*.45) if bevel else 0, seg, loc, rot)
def prism(name, pts, y0, y1, mat=None, parent=None, bevel=.012, loc=(0,0,0), rot=(0,0,0), seg=2, angle=35):
    """side profile pts [(x,z)] extruded along y"""
    n = len(pts); v = [(p[0], y0, p[1]) for p in pts] + [(p[0], y1, p[1]) for p in pts]
    f = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))] + [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    return mesh(name, v, f, mat, parent, True, bevel, seg, loc, rot, angle=angle)
def shell(name, pts, y0, y1, th, mat, parent=None, bevel=.006, loc=(0,0,0), rot=(0,0,0)):
    """open polyline (x,z) thickened by th, extruded along y (curved sheet: buckets, fenders)"""
    P = [Vector((p[0], p[1])) for p in pts]; a, b = [], []
    for i, p in enumerate(P):
        d = (P[min(i+1, len(P)-1)] - P[max(i-1, 0)]).normalized(); n = Vector((-d.y, d.x))*th/2
        a.append(p+n); b.append(p-n)
    return prism(name, [tuple(p) for p in a] + [tuple(p) for p in reversed(b)], y0, y1, mat, parent, bevel, loc, rot, 1, 50)
def cyl(name, p0, p1, r, mat, parent=None, seg=20, bevel=.004, r2=None):
    p0, p1 = Vector(p0), Vector(p1); L = (p1-p0).length; q = (p1-p0).to_track_quat('Z', 'Y'); r2 = r if r2 is None else r2
    v = [(r*math.cos(2*math.pi*i/seg), r*math.sin(2*math.pi*i/seg), 0) for i in range(seg)] + [(r2*math.cos(2*math.pi*i/seg), r2*math.sin(2*math.pi*i/seg), L) for i in range(seg)]
    f = [tuple(range(seg-1, -1, -1)), tuple(range(seg, 2*seg))] + [(i, (i+1) % seg, seg+(i+1) % seg, seg+i) for i in range(seg)]
    o = mesh(name, v, f, mat, parent, True, bevel, 2, p0, q.to_euler(), angle=60); return o
def tube(name, pts, r, mat, parent=None, res=3, smooth=True, cyclic=False):
    cu = D().curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res; cu.resolution_u = 8; cu.use_fill_caps = True
    if smooth:
        s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
        for b, p in zip(s.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    else:
        s = cu.splines.new('POLY'); s.points.add(len(pts)-1)
        for b, p in zip(s.points, pts): b.co = (*p, 1)
    s.use_cyclic_u = cyclic
    if mat: cu.materials.append(mat)
    return link(D().objects.new(name, cu), parent)
def revolve(name, prof, mat, parent=None, seg=48, loc=(0,0,0), rot=(0,0,0), axis='Y', angle=35):
    """profile [(r, t)] around axis"""
    n = len(prof); v = []; f = []
    for i in range(seg):
        a = 2*math.pi*i/seg; c, s = math.cos(a), math.sin(a)
        for r, t in prof: v.append((r*c, t, r*s) if axis == 'Y' else (r*c, r*s, t))
    for i in range(seg):
        j = (i+1) % seg
        for k in range(n-1): f.append((i*n+k, i*n+k+1, j*n+k+1, j*n+k))
    return mesh(name, v, f, mat, parent, True, 0, 2, loc, rot, angle=angle)
def join(objs, name=None):
    for o in C.selected_objects: o.select_set(False)
    dg = C.evaluated_depsgraph_get(); C.view_layer.update()
    bm = bmesh.new(); mats = []; base = objs[0]; inv = base.matrix_world.inverted()
    out = D().meshes.new(name or base.name)
    for o in objs:
        ev = o.evaluated_get(dg); me = ev.to_mesh(); me2 = me.copy() if False else me
        off = []
        for m in (o.data.materials if len(o.data.materials) else [None]):
            if m not in mats: mats.append(m)
            off.append(mats.index(m))
        n0 = len(bm.faces); bm.from_mesh(me2); bm.faces.ensure_lookup_table()
        nv = [v for f in bm.faces[n0:] for v in f.verts]
        bmesh.ops.transform(bm, matrix=inv @ o.matrix_world, verts=list(set(nv)))
        for f in bm.faces[n0:]: f.material_index = off[min(f.material_index, len(off)-1)]
        ev.to_mesh_clear()
    bm.to_mesh(out); bm.free()
    for m in mats: out.materials.append(m)
    o = D().objects.new(name or base.name, out); o.matrix_world = base.matrix_world; link(o)
    p = base.parent
    if p: o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted()
    for x in objs: D().objects.remove(x, do_unlink=True)
    return o
def inst(o, loc, rot=(0,0,0), scale=1, parent=None):
    n = o.copy(); n.location = loc; n.rotation_euler = rot; n.scale = (scale,)*3 if not hasattr(scale, '__len__') else scale
    n.hide_render = False; n.parent = None
    return link(n, parent)
# ------------------------------------------------------------------ materials
def img(fn, color=True):
    k = (fn, color)
    if k not in IMGS:
        i = D().images.load(fn if os.path.isabs(fn) else os.path.join(TEX, fn), check_existing=False)
        i.colorspace_settings.name = 'sRGB' if color else 'Non-Color'; IMGS[k] = i
    return IMGS[k]
class N:
    """tiny node-tree builder"""
    def __init__(s, name):
        s.m = D().materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.n = s.t.nodes; s.l = s.t.links
        s.n.clear(); s.out = s.n.new('ShaderNodeOutputMaterial'); s.b = s.n.new('ShaderNodeBsdfPrincipled'); s.l.new(s.b.outputs[0], s.out.inputs[0])
    def add(s, t, **kw):
        n = s.n.new('ShaderNode'+t)
        for k, v in kw.items():
            if k.startswith('i_'): s.set(n.inputs[k[2:].replace('_', ' ')], v)
            else: setattr(n, k, v)
        return n
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.l.new(v, sock)
        elif isinstance(v, bpy.types.Node): s.l.new(v.outputs[0], sock)
        else: sock.default_value = v
    def p(s, **kw):
        for k, v in kw.items(): s.set(s.b.inputs[k.replace('_', ' ')], v)
        return s
    def noise(s, scale, detail=4, rough=.6, vec=None, out='Fac'):
        n = s.add('TexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
        if vec: s.set(n.inputs['Vector'], vec)
        return n.outputs[0] if out == 'Fac' else n.outputs[1]
    def ramp(s, v, a, b, ca=(0,0,0,1), cb=(1,1,1,1)):
        r = s.add('ValToRGB'); r.color_ramp.elements[0].position = a; r.color_ramp.elements[1].position = b; r.color_ramp.elements[0].color = ca; r.color_ramp.elements[1].color = cb
        s.set(r.inputs[0], v); return r.outputs[0]
    def math(s, op, a, b=0.0, clamp=False):
        n = s.add('Math', operation=op, use_clamp=clamp); s.set(n.inputs[0], a); s.set(n.inputs[1], b); return n.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        n = s.add('Mix', data_type='RGBA', blend_type=mode); s.set(n.inputs[0], f); s.set(n.inputs[6], a); s.set(n.inputs[7], b); return n.outputs[2]
    def bump(s, h, strength=.3, dist=.02, normal=None):
        n = s.add('Bump'); n.inputs['Strength'].default_value = strength; n.inputs['Distance'].default_value = dist; s.set(n.inputs['Height'], h)
        if normal: s.set(n.inputs['Normal'], normal)
        s.set(s.b.inputs['Normal'], n.outputs[0]); return n.outputs[0]
    def coord(s, kind='Object', scale=1.0, rot=(0,0,0)):
        c = s.add('TexCoord'); m = s.add('Mapping'); s.l.new(c.outputs[kind], m.inputs[0]); m.inputs['Scale'].default_value = (scale,)*3 if not hasattr(scale, '__len__') else scale; m.inputs['Rotation'].default_value = rot
        return m.outputs[0]
    def tex(s, fn, vec, color=True, proj='FLAT'):
        n = s.add('TexImage'); n.image = img(fn, color); n.projection = proj; n.projection_blend = .2
        if vec: s.set(n.inputs[0], vec)
        return n
    def nmap(s, col, strength=1.0):
        n = s.add('NormalMap'); n.inputs['Strength'].default_value = strength; s.set(n.inputs['Color'], col); return n.outputs[0]
def mat(key, fn):
    if key not in MATS: MATS[key] = fn()
    return MATS[key]
def simple(col, rough=.5, metal=0.0, name=None, bump=0, spec=.5, coat=0, emit=None, es=1.0):
    def f():
        n = N(name or col); n.p(Base_Color=srgb(col), Roughness=rough, Metallic=metal, Specular_IOR_Level=spec, Coat_Weight=coat)
        if bump: n.bump(n.noise(60, 3), bump, .004)
        if emit: n.p(Emission_Color=srgb(emit), Emission_Strength=es)
        return n.m
    return mat(('s', col, rough, metal, name, bump, coat, emit, es), f)
def emis(col, s=1.0):
    return mat(('e', col, s), lambda: (lambda n: (n.p(Base_Color=(0,0,0,1), Roughness=.4, Emission_Color=srgb(col), Emission_Strength=s), n.m)[1])(N('em'+col)))
def dusty(col, rough=.38, dust=.6, metal=0.0, coat=.25, top=2.2, name='paint', dcol='#8a6a4a'):
    """machine paint with ground-up dust: heavier low on the machine and in noise patches"""
    def f():
        n = N(name); g = n.add('NewGeometry'); s = n.add('SeparateXYZ'); n.l.new(g.outputs['Position'], s.inputs[0])
        v = n.coord('Object')
        n1 = n.noise(2.2, 6, .65, v); n2 = n.noise(28, 4, .7, v)
        h = n.math('SUBTRACT', 1.0, n.math('DIVIDE', s.outputs[2], top), True)
        nz = n.add('SeparateXYZ'); n.l.new(g.outputs['Normal'], nz.inputs[0])
        up = n.math('MULTIPLY', n.math('MAXIMUM', nz.outputs[2], 0.0), .35)
        d = n.math('ADD', n.math('MULTIPLY', h, n.math('ADD', n1, .25)), up)
        d = n.math('MULTIPLY', d, n.math('ADD', n.math('MULTIPLY', n2, .9), .45))
        d = n.math('MULTIPLY', n.ramp(d, .16, .75), dust, True)
        base = n.mix(n.math('MULTIPLY', n.ramp(n1, .45, .7), .12), srgb(col), (0.01,0.01,0.01,1))
        n.p(Base_Color=n.mix(d, base, srgb(dcol)), Roughness=n.math('ADD', rough, n.math('MULTIPLY', d, .5), True), Metallic=metal, Coat_Weight=coat, Coat_Roughness=.12)
        n.bump(n2, .04, .004)
        return n.m
    return mat(('d', col, rough, dust, metal, coat, top, dcol), f)
def glass(tint='#cfe0e0', op=.12, name='glass'):
    """cheap architectural glass: mostly transparent, fresnel reflections"""
    def f():
        n = N(name); n.n.remove(n.b); t = n.add('BsdfTransparent'); t.inputs[0].default_value = srgb(tint); g = n.add('BsdfGlossy'); g.inputs['Roughness'].default_value = .02
        lw = n.add('LayerWeight'); lw.inputs[0].default_value = .5; m = n.add('MixShader'); n.set(m.inputs[0], n.math('ADD', n.math('MULTIPLY', n.math('POWER', lw.outputs['Facing'], 4.0), .75), op*.45, True)); n.l.new(t.outputs[0], m.inputs[1]); n.l.new(g.outputs[0], m.inputs[2]); n.l.new(m.outputs[0], n.out.inputs[0])
        return n.m
    return mat(('g', tint, op), f)
def textured(col_fn, nrm_fn=None, scale=1.0, rough=.8, tint=None, tf=.5, proj='BOX', nstr=1.0, coord='Object', hue=None, name=None, vary=0):
    def f():
        n = N(name or col_fn); v = n.coord(coord, scale); c = n.tex(col_fn, v, True, proj).outputs[0]
        if tint: c = n.mix(tf, c, srgb(tint), 'MULTIPLY' if hue is None else hue)
        if vary: c = n.mix(n.math('MULTIPLY', n.noise(.35, 5, .6, n.coord('Object')), vary), c, (0.02,0.015,0.01,1))
        n.p(Base_Color=c, Roughness=rough)
        if nrm_fn: n.p(Normal=n.nmap(n.tex(nrm_fn, v, False, proj).outputs[0], nstr))
        return n.m
    return mat(('t', col_fn, nrm_fn, scale, rough, tint, tf, proj, coord, hue, vary), f)
# ------------------------------------------------------------------ text
def font(fn='Anek-600.ttf'):
    if fn not in FNT:
        p = fn if os.path.isabs(fn) else (os.path.join(AS, 'fonts', fn) if os.path.exists(os.path.join(AS, 'fonts', fn)) else os.path.join(FONTS, fn))
        FNT[fn] = D().fonts.load(p)
    return FNT[fn]
def text(s, size, loc, rot, m, parent=None, fn='Poppins-Black.ttf', align='CENTER', ext=.001, shear=0, bevel=0, spacing=1.0):
    cu = D().curves.new('txt', 'FONT'); cu.body = s; cu.size = size; cu.font = font(fn); cu.align_x = align; cu.align_y = 'CENTER'; cu.extrude = ext; cu.shear = shear; cu.bevel_depth = bevel; cu.space_character = spacing
    cu.materials.append(m); o = D().objects.new('txt', cu); o.location = loc; o.rotation_euler = rot; return link(o, parent)
def card(png, w, h, loc=(0,0,0), rot=(0,0,0), parent=None, emit=0.0, rough=.5, alpha=False, name='card'):
    """picture plane in local XY, facing +Z"""
    def f():
        n = N(name); n.m.name = os.path.basename(png); t = n.tex(png, None); n.set(t.inputs[0], n.coord('UV'))
        n.p(Base_Color=t.outputs[0], Roughness=rough)
        if emit: n.p(Emission_Color=t.outputs[0], Emission_Strength=emit)
        if alpha: n.p(Alpha=t.outputs[1])
        return n.m
    m = mat(('card', png, emit, rough), f)
    return mesh(name, [(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)], [(0,1,2,3)], m, parent, False, 0, loc=loc, rot=rot, uv=[(0,0),(1,0),(1,1),(0,1)])
# ------------------------------------------------------------------ animation
def key(o, path, frames):
    """frames: [(frame, value)], bezier eased"""
    for f, v in frames:
        cur = getattr(o, path)
        setattr(o, path, v); o.keyframe_insert(path, frame=f)
def fcurves(o):
    a = o.animation_data.action
    for l in getattr(a, 'layers', []):
        for st in l.strips:
            for cb in st.channelbags: yield from cb.fcurves
def linear(o):
    for fc in fcurves(o):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
# ------------------------------------------------------------------ camera, sky, render
def camera(keys, lens=35, fstop=None, focus=None, name='cam'):
    """keys: [(frame, (x,y,z), (tx,ty,tz)[, lens])]"""
    cd = D().cameras.new(name); cd.lens = lens; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_end = 3000; cd.clip_start = .02
    o = link(D().objects.new(name, cd)); C.scene.camera = o; prev = None
    for k in keys:
        f, p, t = k[:3]; q = (Vector(t)-Vector(p)).to_track_quat('-Z', 'Y'); e = q.to_euler('XYZ', prev) if prev else q.to_euler()
        prev = e; o.location = p; o.rotation_euler = e; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        if len(k) > 3: cd.lens = k[3]; cd.keyframe_insert('lens', frame=f)
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        if hasattr(focus, 'location'): cd.dof.focus_object = focus
        else: cd.dof.focus_distance = focus
    return o
def sky(elev=8, az=220, strength=.12, sun=True, dust=1.5, air=1.0, sun_size=1.0, tint=None, sun_int=.6, clouds=.0, ccol='#ffe9d2', cscale=1.0, sun_strength=None, sat=1.0):
    """physical sky + matching sun lamp + procedural clouds"""
    w = D().worlds.new('w'); C.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground'); s = nt.nodes.new('ShaderNodeTexSky')
    try: s.sky_type = 'MULTIPLE_SCATTERING'
    except Exception: s.sky_type = s.bl_rna.properties['sky_type'].enum_items[0].identifier
    s.sun_elevation = math.radians(elev); s.sun_rotation = math.radians(az); s.sun_disc = False; s.air_density = air
    for a in ('dust_density', 'aerosol_density'):
        if hasattr(s, a): setattr(s, a, dust)
    col = s.outputs[0]
    L = nt.links
    if tint or sat != 1:
        h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; L.new(col, h.inputs['Color']); col = h.outputs[0]
        if tint:
            m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1; L.new(col, m.inputs[6]); m.inputs[7].default_value = srgb(tint); col = m.outputs[2]
    if clouds:
        tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0])
        def M(op, a, b):
            n = nt.nodes.new('ShaderNodeMath'); n.operation = op
            for i, v in enumerate((a, b)):
                if isinstance(v, bpy.types.NodeSocket): L.new(v, n.inputs[i])
                else: n.inputs[i].default_value = v
            return n.outputs[0]
        z = M('ADD', M('MAXIMUM', sp.outputs[2], 0.0), .12); cb = nt.nodes.new('ShaderNodeCombineXYZ'); L.new(M('DIVIDE', sp.outputs[0], z), cb.inputs[0]); L.new(M('DIVIDE', sp.outputs[1], z), cb.inputs[1])
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .9*cscale; nz.inputs['Detail'].default_value = 9; nz.inputs['Roughness'].default_value = .58; nz.inputs['Distortion'].default_value = .3; L.new(cb.outputs[0], nz.inputs[0])
        r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .62-.3*clouds; r.color_ramp.elements[1].position = .86-.3*clouds; L.new(nz.outputs[0], r.inputs[0])
        fade = M('MINIMUM', M('MULTIPLY', M('MAXIMUM', sp.outputs[2], 0.0), 7.0), 1.0)
        m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; L.new(M('MULTIPLY', M('MULTIPLY', r.outputs[0], fade), .85), m.inputs[0]); L.new(col, m.inputs[6]); m.inputs[7].default_value = tuple(x*(1/strength)*.55 for x in srgb(ccol)[:3])+(1,); col = m.outputs[2]
    L.new(col, bg.inputs[0]); bg.inputs[1].default_value = strength; L.new(bg.outputs[0], o.inputs[0])
    import hashlib
    d0 = os.path.join(AS, 'sky'); os.makedirs(d0, exist_ok=True); p = f"{d0}/{hashlib.md5(repr((elev, az, strength, dust, air, tint, clouds, ccol, cscale, sat)).encode()).hexdigest()[:10]}.exr"
    if not os.path.exists(p):   # bake sky+clouds once: evaluating them per ray is slow
        sc = D().scenes.new('bk'); sc.world = w; cd = D().cameras.new('bk'); cd.type = 'PANO'
        cd.panorama_type = 'EQUIRECTANGULAR'
        co = D().objects.new('bk', cd); sc.collection.objects.link(co); co.rotation_euler = (math.pi/2, 0, -math.pi/2); sc.camera = co; sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.use_denoising = False
        sc.render.resolution_x = 3072; sc.render.resolution_y = 1536; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = p; bpy.ops.render.render(write_still=True, scene=sc.name); D().scenes.remove(sc)
    nt.links.clear(); en = nt.nodes.new('ShaderNodeTexEnvironment'); en.image = D().images.load(p); L.new(en.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0; L.new(bg.outputs[0], o.inputs[0])
    w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 512
    if sun:
        l = D().lights.new('sun', 'SUN'); l.energy = sun_strength if sun_strength is not None else 4.0; l.angle = math.radians(sun_size); so = link(D().objects.new('sun', l))
        e, a = math.radians(elev), math.radians(az); d = Vector((math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), math.sin(e)))
        so.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        k = max(0, min(1, elev/35)); l.color = (1, .52+.42*k, .25+.6*k)
        return so
def light(kind, loc, energy, col='#ffffff', size=1.0, target=None, parent=None, spot=60, blend=.5):
    l = D().lights.new(kind, kind); l.energy = energy; l.color = srgb(col)[:3]
    if kind == 'AREA': l.size = size
    elif kind == 'SPOT': l.spot_size = math.radians(spot); l.spot_blend = blend; l.shadow_soft_size = size
    else: l.shadow_soft_size = size
    o = link(D().objects.new(kind, l), parent); o.location = loc
    if target: o.rotation_euler = (Vector(loc)-Vector(target)).to_track_quat('Z', 'Y').to_euler()
    return o
def setup(w=720, h=1280, samples=24, exposure=0.0, look='AgX - Medium High Contrast', bounces=4, thr=.06, vec=False):
    s = C.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = thr; c.adaptive_min_samples = 6
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    try: c.denoising_prefilter = 'ACCURATE'; c.denoising_quality = 'BALANCED'
    except Exception: pass
    c.max_bounces = bounces; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 24; c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4; c.sample_clamp_direct = 20; c.use_light_tree = True; c.pixel_filter_type = 'BLACKMAN_HARRIS'
    s.render.use_persistent_data = True; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.render.fps = 30
    s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = look
    except Exception: pass
    s.view_settings.exposure = exposure; s.render.image_settings.file_format = 'PNG'; s.render.threads_mode = 'AUTO'
    c.texture_limit_render = '1024' if hasattr(c, 'texture_limit_render') else None
def haze(near, far, col, amount=.8):
    """distance fog, done in every material-free way: a compositor-free mist pass is costly here, so use world-aligned fog cards"""
    pass

def bake(root):
    """collapse every rigid part group (children of one empty) into a single mesh: much faster scene sync per frame"""
    C.view_layer.update(); groups = {}
    for o in root.children_recursive:
        if o.type in ('MESH', 'CURVE', 'FONT') and o.parent and o.parent.type == 'EMPTY' and not o.get('nobake'): groups.setdefault(o.parent, []).append(o)
    dg = C.evaluated_depsgraph_get()
    for p, objs in groups.items():
        V, F, S, Mi, mats, nv = [], [], [], [], [], 0; LS, LT = [], []; UV = []; NR = []
        inv = p.matrix_world.inverted(); nl = 0
        for o in objs:
            ev = o.evaluated_get(dg); me = ev.to_mesh()
            if not len(me.polygons): ev.to_mesh_clear(); continue
            mw = np.array(inv @ o.matrix_world); v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
            li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', ls); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt)
            nn = np.empty(len(me.loops)*3, np.float32); me.corner_normals.foreach_get('vector', nn); nn = nn.reshape(-1, 3) @ np.linalg.inv(mw[:3, :3]); nn /= np.linalg.norm(nn, axis=1, keepdims=True)+1e-9
            mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); om = list(o.data.materials) or [None]
            for m in om:
                if m not in mats: mats.append(m)
            mp = np.array([mats.index(m) for m in om]); mi = mp[np.clip(mi, 0, len(om)-1)]
            uv = np.zeros((len(li), 2), np.float32)
            if me.uv_layers: t = np.empty(len(li)*2, np.float32); me.uv_layers.active.data.foreach_get('uv', t); uv = t.reshape(-1, 2)
            V.append(v); F.append(li+nv); LS.append(ls+nl); LT.append(lt); Mi.append(mi); UV.append(uv); NR.append(nn); nv += len(v); nl += len(li); ev.to_mesh_clear()
        me = D().meshes.new(p.name+'_m'); V = np.concatenate(V); F = np.concatenate(F); LS = np.concatenate(LS); LT = np.concatenate(LT)
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(F)); me.loops.foreach_set('vertex_index', F); me.polygons.add(len(LS)); me.polygons.foreach_set('loop_start', LS)
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', np.concatenate(Mi)); me.polygons.foreach_set('use_smooth', np.ones(len(LS), bool)); me.uv_layers.new().data.foreach_set('uv', np.concatenate(UV).ravel()); me.update()
        me.normals_split_custom_set(np.concatenate(NR).tolist())
        for o in objs: D().objects.remove(o, do_unlink=True)
        link(D().objects.new(p.name+'_m', me), p)
def label(s, size, loc, rot, col='#ffffff', parent=None, fn='Anek-700.ttf', align='CENTER', emit=0.0, bg=None, pad=(.35,.18), rad=.18, rough=.5, border=None):
    """shaped (HarfBuzz) text as a picture plane; size = cap-ish height in metres like text(); bg = rounded plate colour. returns object (local XY plane)"""
    from PIL import Image, ImageDraw, ImageFont
    import hashlib
    k = hashlib.md5(repr((s, col, fn, bg, pad, rad, border)).encode()).hexdigest()[:12]; d0 = os.path.join(AS, 'labels'); os.makedirs(d0, exist_ok=True); p = f'{d0}/{k}.png'; px = 150
    F = ImageFont.truetype(os.path.join(AS, 'fonts', fn), px); lines = s.split('\n'); lh = int(px*1.22)
    ws = [F.getlength(l) for l in lines]; PX, PY = int(pad[0]*px), int(pad[1]*px); W = int(max(ws))+2*PX; H = lh*len(lines)+2*PY
    if not os.path.exists(p):
        c0 = Image.new('RGB', (W, H), col).getpixel((0, 0)); im = Image.new('RGBA', (W, H), (*c0, 0)); d = ImageDraw.Draw(im)
        if bg: d.rounded_rectangle([2, 2, W-3, H-3], int(rad*px), fill=bg, outline=border, width=6 if border else 0)
        for i, l in enumerate(lines): d.text((W/2, PY+lh*i+lh*.5), l, font=F, fill=col, anchor='mm')
        im.save(p)
    sc = size/px; o = card(p, W*sc, H*sc, loc, rot, parent, emit, rough, True, 'label')
    dx = {'LEFT': W*sc/2-PX*sc, 'RIGHT': -W*sc/2+PX*sc}.get(align, 0)
    if dx: o.data.transform(Matrix.Translation((dx, 0, 0)))
    return o

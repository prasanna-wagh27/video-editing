"""quality pass: cached splashes, rocks with real physics, clean sea. Imported by shots.py for the shots in NEW."""
from scenes import *
import scenes as Q, city, subprocess, json
SPL = CACHE+'/splash'; HERE = os.path.dirname(os.path.abspath(__file__)); UPS = []; _ME = {}
def water_mat(kind):
    def f():
        n = N('w_'+kind); M = n.math; L = n.l.new; out = next(x for x in n.nt.nodes if x.type == 'OUTPUT_MATERIAL') if hasattr(n, 'nt') else next(x for x in n.m.node_tree.nodes if x.type == 'OUTPUT_MATERIAL')
        if kind == 'sheet':
            lw = n.add('LayerWeight'); lw.inputs[0].default_value = .35; fo = n.ramp(n.noise(2.2, 8, .8, n.coord('Object', (2.2,2.2,.55))), .44, .66); fo = M('MAXIMUM', fo, M('MULTIPLY', lw.outputs['Facing'], .9)); col = n.mix(fo, srgb('#7fb0bc'), srgb('#d4e6f4')); n.p(Base_Color=col, Roughness=M('ADD', .08, M('MULTIPLY', fo, .5)), Specular_IOR_Level=.6, Alpha=M('ADD', .10, M('MULTIPLY', fo, .48))); n.bump(n.noise(7, 4, .6, n.coord('Object')), .35, .05); tr = n.add('BsdfTranslucent'); tr.inputs[0].default_value = srgb('#d8ebef'); a = n.add('AddShader'); mx = n.add('MixShader'); mx.inputs[0].default_value = .0; tp = n.add('BsdfTransparent')
            src = out.inputs[0].links[0].from_socket; L(src, mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
        else:
            n.p(Base_Color=srgb('#cfe3f2'), Roughness=.35, Specular_IOR_Level=.5); tr = n.add('BsdfTranslucent'); tr.inputs[0].default_value = srgb('#cfe3f2'); mx = n.add('MixShader'); mx.inputs[0].default_value = .5; src = out.inputs[0].links[0].from_socket; L(src, mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); o_ = mx.outputs[0]
            if kind == 'mist': tp = n.add('BsdfTransparent'); m2 = n.add('MixShader'); m2.inputs[0].default_value = .62; L(tp.outputs[0], m2.inputs[1]); L(o_, m2.inputs[2]); o_ = m2.outputs[0]
            L(o_, out.inputs[0])
        return n.m
    return pmat(('w_'+kind,), f)
def _mesh(fr, kind, thin):
    k = (fr, kind, thin)
    if k in _ME: return _ME[k]
    z = np.load(f'{SPL}/{fr:03d}.npz'); me = D().meshes.new('spl_%s%03d' % (kind, fr))
    if kind == 'sheet':
        V, F_ = z['sv'], z['sf']
        if len(F_): me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F_.size); me.loops.foreach_set('vertex_index', F_.ravel()); me.polygons.add(len(F_)); me.polygons.foreach_set('loop_start', np.arange(len(F_), dtype=np.int32)*3); me.polygons.foreach_set('use_smooth', np.ones(len(F_), bool)); me.update()
    else:
        P, r, v = (z['p'], z['r'], z['v']) if kind == 'drops' else (z['m'], z['mr'], z['mv']); P, r, v = P[::thin], np.minimum(r[::thin], .0125 if kind == 'drops' else .01)*(1+.25*(thin-1)), v[::thin]; me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel()); a = me.attributes.new('rad', 'FLOAT', 'POINT'); len(P) and a.data.foreach_set('value', r.astype(np.float32)); a = me.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT'); len(P) and a.data.foreach_set('vector', v.ravel())
    me.materials.append(water_mat(kind)); me.use_fake_user = True; _ME[k] = me; return me
def _ptnodes(kind='drops'):
    g = D().node_groups.get('pts_'+kind)
    if g: return g
    g = D().node_groups.new('pts_'+kind, 'GeometryNodeTree'); g.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); i, o = g.nodes.new('NodeGroupInput'), g.nodes.new('NodeGroupOutput'); mp = g.nodes.new('GeometryNodeMeshToPoints'); a = g.nodes.new('GeometryNodeInputNamedAttribute'); a.data_type = 'FLOAT'; a.inputs[0].default_value = 'rad'; sm = g.nodes.new('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value = water_mat(kind)
    g.links.new(i.outputs[0], mp.inputs[0]); g.links.new(a.outputs[0], mp.inputs['Radius']); g.links.new(mp.outputs[0], sm.inputs[0]); g.links.new(sm.outputs[0], o.inputs[0]); return g
def splash(p, t0, s=1.0, yaw=0.0, tilt=(0, 0), sx=1.0, thin=1, mist=True):
    """one use of the cached splash. s = size (a splash twice as big also lasts 1.41 times as long)"""
    O = []
    for kind in ('sheet', 'drops')+(('mist',) if mist else ()):
        o = link(D().objects.new('sp_'+kind, _mesh(0, kind, 1 if kind == 'sheet' else thin))); o.location = p; o.rotation_euler = (tilt[0], tilt[1], yaw); o.scale = (s*sx, s, s); o['uvok'] = 1
        if kind != 'sheet': m = o.modifiers.new('g', 'NODES'); m.node_group = _ptnodes(kind)
        if kind == 'mist': o.visible_shadow = False
        O.append((o, kind, 1 if kind == 'sheet' else thin))
    UPS.append((O, t0, math.sqrt(s)))
def _upd(scn, *_):
    t = T0[0]+(scn.frame_current-1)/30
    for O, t0, k in UPS:
        fr = int(math.floor((t-t0)*30/k+.5)); on = 0 <= fr < 78
        for o, kind, th in O: o.hide_render = o.hide_viewport = not on; on and setattr(o, 'data', _mesh(fr, kind, th))
def arm():
    if not os.path.exists(SPL+'/077.npz'): subprocess.run([sys.executable, HERE+'/splash.py', SPL], check=True)
    H = bpy.app.handlers.frame_change_pre; [H.remove(h) for h in list(H) if h.__name__ == '_upd']; H.append(_upd)
# ------------------------------------------------------------------ rocks: 11 scans, dark and wet near the water, real collisions
ROCKS = 'namaqualand_boulder_02 namaqualand_boulder_03 namaqualand_boulder_04 namaqualand_boulder_05 namaqualand_boulder_06 boulder_01 stone_01 rock_07 moon_rock_03 moon_rock_05 moon_rock_07'.split(); _RK = {}
def wetten(m, lvl, warm='#b08d68'):
    """lower parts near the water go dark and shiny; all scans pulled to one basalt-brown family"""
    nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); A = nt.nodes.new; L = nt.links.new
    def mt(op, x, y): q = A('ShaderNodeMath'); q.operation = op; [L(v_, q.inputs[i_]) if hasattr(v_, 'links') else setattr(q.inputs[i_], 'default_value', v_) for i_, v_ in ((0, x), (1, y))]; return q.outputs[0]
    g = A('ShaderNodeNewGeometry'); s = A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], s.inputs[0]); nn = A('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = .9; nn.inputs['Detail'].default_value = 5; L(g.outputs['Position'], nn.inputs['Vector']); mr = A('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; L(mt('ADD', s.outputs[2], mt('MULTIPLY', nn.outputs[0], -1.6)), mr.inputs[0]); mr.inputs[1].default_value = lvl-.2; mr.inputs[2].default_value = lvl+.9; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; w = mr.outputs[0]
    bc = b.inputs['Base Color']; src = bc.links[0].from_socket if bc.links else None
    if src:
        hs = A('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .75; L(src, hs.inputs['Color']); t = A('ShaderNodeMix'); t.data_type = 'RGBA'; t.blend_type = 'MULTIPLY'; t.inputs[0].default_value = .8; L(hs.outputs[0], t.inputs[6]); oi = A('ShaderNodeObjectInfo'); tn = A('ShaderNodeMix'); tn.data_type = 'RGBA'; L(oi.outputs['Random'], tn.inputs[0]); tn.inputs[6].default_value = srgb(warm); tn.inputs[7].default_value = srgb('#e0cbb0'); L(tn.outputs[2], t.inputs[7]); d = A('ShaderNodeMix'); d.data_type = 'RGBA'; d.blend_type = 'MULTIPLY'; L(w, d.inputs[0]); L(t.outputs[2], d.inputs[6]); d.inputs[7].default_value = (.20,.21,.20,1); L(d.outputs[2], bc)
    r = b.inputs['Roughness']
    for l in list(r.links): nt.links.remove(l)
    L(mt('SUBTRACT', .88, mt('MULTIPLY', w, .58)), r); return m
def rockset(lvl=2.4):
    """each scan is 1 m across its longest side, centred"""
    if lvl in _RK: return _RK[lvl]
    O = []
    for k in ROCKS:
        o = phm(k, {'moon_rock_03': .5, 'moon_rock_05': .35, 'moon_rock_07': .5, 'rock_07': .4, 'stone_01': .12}.get(k, .09)); n = len(o.data.vertices); V = np.empty(n*3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); lo, hi = V.min(0), V.max(0); V = (V-(lo+hi)/2)/(hi-lo).max()
        ext = V.max(0)-V.min(0); V = V*np.maximum(.62/np.maximum(ext, .01), 1).clip(1, 1.7); o.data.vertices.foreach_set('co', V.ravel()); o.data.update(); [wetten(m, lvl) for m in o.data.materials if m and not m.get('wet') and not m.__setitem__('wet', 1)]; O.append(o)
    _RK[lvl] = O; return O
def physics(items, hf, a, b, lvl, fps=30, pre=2.6):
    """Bullet run in a scene of its own. items = [(release time, position, velocity, size, rock index, spin)]; hf = (X, Y, Z) static ground. -> [(frames, loc, quat)]"""
    key = ('phys8', repr(items), float(np.sum(hf[2])), a, b, lvl)
    def run():
        main = bpy.context.window.scene if bpy.context.window else C.scene; cur = {o.name for o in D().objects}; sc = D().scenes.new('phys'); R = rockset(lvl); n = len(items); N0 = int((b-a+pre)*fps)+2; out = np.zeros((N0, n, 7), np.float32)
        with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
            bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.collection = D().collections.new('rbc'); w.substeps_per_frame = 12; w.solver_iterations = 20; w.point_cache.frame_start = 1; w.point_cache.frame_end = N0+2; sc.render.fps = fps; sc.frame_start = 1; sc.frame_end = N0+2
            X, Y, Z = hf; g = gridm('hf', X, Y, Z, None) if False else None
            h_, w_ = X.shape; i = np.arange(h_*w_).reshape(h_, w_); me = D().meshes.new('hf'); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], np.stack([i[:-1,:-1], i[:-1,1:], i[1:,1:], i[1:,:-1]], -1).reshape(-1, 4).tolist()); gnd = D().objects.new('hf', me); sc.collection.objects.link(gnd); w.collection.objects.link(gnd); gnd.rigid_body.type = 'PASSIVE'; gnd.rigid_body.collision_shape = 'MESH'; gnd.rigid_body.friction = .8; gnd.rigid_body.restitution = .12; gnd.rigid_body.collision_margin = .02; OB = []
            for k, (t, p, v, s, ri, sp) in enumerate(items):
                o = D().objects.new('rb%d' % k, R[ri].data.copy()); sc.collection.objects.link(o); w.collection.objects.link(o); rb = o.rigid_body; rb.type = 'ACTIVE'; rb.collision_shape = 'CONVEX_HULL'; rb.friction = .75; rb.restitution = .18; rb.angular_damping = .05; rb.linear_damping = .01; rb.mass = 2600*.35*s**3; o.scale = (s,)*3; f0 = max(8, int(round((t-a+pre)*fps))+1); p = np.array(p, float); v = np.array(v, float)
                for f_ in (1, f0-5, f0+1): u = (f_-f0)/fps; o.location = p+v*u if f_ >= f0-5 else p+np.array([0, 0, 60+k*4]); o.rotation_euler = np.array([k*1.3, k*.7, k*2.1])+np.array(sp)*u*(f_ > 1); o.keyframe_insert('location', frame=f_); o.keyframe_insert('rotation_euler', frame=f_)
                for fc in fcurves(o):
                    for q_ in fc.keyframe_points: q_.interpolation = 'CONSTANT' if q_.co[0] < f0-5 else 'LINEAR'
                rb.kinematic = True; rb.keyframe_insert('kinematic', frame=1); rb.kinematic = False; rb.keyframe_insert('kinematic', frame=f0); OB.append(o)
            for f_ in range(1, N0+1):
                sc.frame_set(f_); dg = sc.view_layers[0].depsgraph; dg.update()
                for k, o in enumerate(OB): M = o.evaluated_get(dg).matrix_world; q_ = M.to_quaternion(); out[f_-1, k] = (*M.translation, *q_)
        for o in OB+[gnd]: D().objects.remove(o, do_unlink=True)
        D().scenes.remove(sc); return [out]
    return cached(key, run)[0]
def heap_ground(end, c, cone=13.0):
    """wall top, its rubble slopes and the rubble cone in front of the unfinished end"""
    X, Y = np.meshgrid(np.arange(-46, 50, .5), np.arange(end-34, end+46, .5)); d = X-c(Y); pz = np.interp(np.abs(d), [0, 4.4, 15.5, 30], [5.5, 5.5, -2.4, -4.0]); u = np.clip((Y-end)/cone, 0, None); cz = 5.3-7.6*np.hypot(np.clip(u, 0, 9), np.clip((np.abs(d)-3.2)/10.5, 0, 9)); Z = np.where(Y < end, pz, np.maximum(cz, -4.0)); return X, Y, Z+nz(X, Y, 3.0, 3, 21)*.45
def rubble(end, c, lvl, cone=13.0, n=1500, seed=3):
    """the same slope as loose stone, 11 scans"""
    q = np.random.default_rng(seed); X, Y, Z = heap_ground(end, c, cone); y = end+q.uniform(-16, cone+1, n); x = c(y)+q.uniform(-15, 13, n); z = samp(Z[::-1].astype(np.float32), (X[0,0], X[0,-1], Y[0,0], Y[-1,0]), x, y); k = (z > -.6)&((y > end-4.2)|(np.abs(x-c(y)) > 6.2)); s = np.exp(q.normal(.28, .36, n)).clip(.6, 2.5); scatter('rub', rockset(lvl), np.c_[x, y, z-.12*s][k], s[k], idx=q.integers(0, 11, n)[k])
def rocks(items, end, c, a, b, lvl, cone=13.0, kspl=1.0, pre=2.6):
    hf = heap_ground(end, c, cone); T = physics(items, hf, a, b, lvl, pre=pre); R = rockset(lvl); ns = 0
    for k, (t, p, v, s, ri, sp) in enumerate(items):
        o = R[ri].copy(); link(o); o.scale = (s,)*3; o.rotation_mode = 'QUATERNION'; tr = T[:, k]; ts = a-pre+np.arange(len(tr))/30; on = ts >= t-.01; hit = None
        for i in np.nonzero(on&(ts > a-.15)&(ts < b+.15))[0]: o.location = tr[i, :3]; o.rotation_quaternion = tr[i, 3:]; o.keyframe_insert('location', frame=F(ts[i])); o.keyframe_insert('rotation_quaternion', frame=F(ts[i]))
        linear(o); vis(o, [(a-60, False), (max(t, a-59), True)])
        for i in range(1, len(tr)):      # crossing the water: one splash, its size from the rock's size and speed
            if on[i] and tr[i, 2] <= lvl+.25*s < tr[i-1, 2]:
                vv = (tr[i, :3]-tr[i-1, :3])*30; sp_ = float(np.linalg.norm(vv)); e = (s/2.0)**.9*min(1.25, (max(sp_, 1.5)/11)**.75)*kspl
                if e > .12 and ts[i] > a-2.2 and ts[i] < b: splash((float(tr[i,0]), float(tr[i,1]), lvl+.12), float(ts[i])-.02, e, k*2.4, sx=1.1, thin=1 if e > .6 else 2, mist=True); ns += 1; patch((float(tr[i,0]), float(tr[i,1])), float(ts[i]), e, lvl, a, b, k)
                break
    print('rocks', len(items), 'splashes', ns, flush=True)
# ------------------------------------------------------------------ foam left on the water, breaks up and fades
PATCH = []
def patch(p, t0, e, lvl, a, b, k=0): PATCH.append((p, t0, e, k))
def patches(a, b, surf_='swell'):
    """discs that lie on the moving swell"""
    tgt = next((o for o in D().objects if o.name.startswith(surf_)), None)
    for (x, y), t0, e, k in PATCH:
        n = N('fpat'); M = n.math; V_ = n.add('Value'); va = V_.outputs[0]
        for dt_, v_ in ((0, 1.0), (.5, 1.0), (3.6, 0.0)): va.default_value = v_; va.keyframe_insert('default_value', frame=F(t0+dt_))
        o_ = n.coord('Object'); s = n.add('SeparateXYZ'); n.l.new(o_, s.inputs[0]); r = M('SQRT', M('ADD', M('POWER', s.outputs[0], 2.0), M('POWER', s.outputs[1], 2.0))); wp = n.add('NewGeometry').outputs['Position']; vo = n.add('TexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 1.15; mx = n.add('VectorMath'); mx.operation = 'ADD'; ns = n.add('TexNoise'); ns.inputs['Scale'].default_value = .8; ns.inputs['Detail'].default_value = 5; n.l.new(wp, ns.inputs['Vector']); n.l.new(wp, mx.inputs[0]); n.l.new(ns.outputs['Color'], mx.inputs[1]); n.l.new(mx.outputs[0], vo.inputs['Vector'])
        lace = M('SUBTRACT', 1.0, n.rg(vo.outputs['Distance'], .02, M('ADD', .10, .22) if False else .26)); dens = M('MULTIPLY', M('SUBTRACT', 1.0, n.rg(M('ADD', r, M('MULTIPLY', M('SUBTRACT', ns.outputs['Fac'], .5), 1.1)), .25, 1.0)), va); al = n.rg(M('ADD', M('MULTIPLY', lace, .55), M('MULTIPLY', dens, .95)), .78, 1.15); n.p(Base_Color=srgb('#edf3f4'), Roughness=.6, Alpha=M('MULTIPLY', M('MULTIPLY', al, .92), n.rg(va, 0.0, .25)))
        g = np.linspace(-1, 1, 25); X, Y = np.meshgrid(g, g); o = gridm('fpat', X, Y, X*0, n.m); o.location = (x, y, 9); o.visible_shadow = False; o['uvok'] = 1; r0 = 1.6*e; r1 = 5.2*e; keys(o, 'scale', [(t0, (r0, r0, 1)), (t0+.9*math.sqrt(e), (r1, r1, 1)), (t0+3.6, (r1*1.35, r1*1.35, 1))]); vis(o, [(a-60, False), (t0+.02, True), (t0+3.7, False)])
        if tgt: m = o.modifiers.new('s', 'SHRINKWRAP'); m.target = tgt; m.wrap_method = 'PROJECT'; m.use_project_z = True; m.use_negative_direction = True; m.use_positive_direction = False; m.offset = .035; m.use_apply_on_spline = False
    PATCH.clear()
# ------------------------------------------------------------------ sea without speckle at the horizon; lace foam
def calm_far(L=420.0, lo=.10, rmax=.34):
    """ripples smaller than a pixel turn into glitter: fade the bump with distance and give the roughness back instead"""
    for m in D().materials:
        if not m.name.startswith(('sea','swell','oldsea')) or m.get('calm'): continue
        nt = m.node_tree; A = nt.nodes.new; Lk = nt.links.new; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); cd = A('ShaderNodeCameraData').outputs['View Distance']; mr = A('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHERSTEP'; Lk(cd, mr.inputs[0]); mr.inputs[1].default_value = L*.25; mr.inputs[2].default_value = L*4; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = lo; m['calm'] = 1; ge = A('ShaderNodeNewGeometry'); dp = A('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'; Lk(ge.outputs['Incoming'], dp.inputs[0]); Lk(ge.outputs['True Normal'], dp.inputs[1]); g2 = A('ShaderNodeMapRange'); g2.interpolation_type = 'SMOOTHSTEP'; Lk(dp.outputs['Value'], g2.inputs[0]); g2.inputs[1].default_value = .0; g2.inputs[2].default_value = .13; g2.inputs[3].default_value = .0; g2.inputs[4].default_value = 1
        def mt(op, x, y): q = A('ShaderNodeMath'); q.operation = op; [Lk(v_, q.inputs[i_]) if hasattr(v_, 'links') else setattr(q.inputs[i_], 'default_value', v_) for i_, v_ in ((0, x), (1, y))]; return q.outputs[0]
        fac = mt('MULTIPLY', mr.outputs[0], g2.outputs[0])
        for bp in [x for x in nt.nodes if x.type == 'BUMP']: s = bp.inputs['Strength']; src = s.links[0].from_socket if s.links else s.default_value; Lk(mt('MULTIPLY', src, fac), s)
        r = b.inputs['Roughness']; src = r.links[0].from_socket if r.links else r.default_value; Lk(mt('MINIMUM', mt('ADD', src, mt('MULTIPLY', mt('SUBTRACT', 1.0, fac), rmax)), .6), r)
def burst(y0, t0, s, c, lvl, side=-9.5, yaw=0.0, n=3):
    """a wave breaking on the stones: several uses of the splash in a row along the wall, thrown up and back"""
    q = np.random.default_rng(int(y0*10)+3)
    for i in range(n): yy = y0+(i-(n-1)/2)*3.4*s+q.uniform(-.6, .6); splash((float(c(yy))+side, yy, lvl), t0+abs(i-(n-1)/2)*.10+q.uniform(0, .08), s*q.uniform(.8, 1.1), yaw+q.uniform(0, 6.28), (q.uniform(-.10, .10), .16), 1.0, 1 if s > .8 else 2); patch((float(c(yy))+side-2, yy), t0+.25, s*1.1, lvl, 0, 0)
if __name__ == '__main__':      # test: v2.py out.png frame...
    reset(); T0[0] = 0; pe.T0[0] = 0; arm(); world('kloofendal_48d_partly_cloudy_puresky', rot=250, k=.85, sat=1.35, sun=(34, 128), e=7.5, col='#ffe6c4', grad=(.35, '#cfe6f2', '#cfe6f2', '#58b2e6', '#1767ae')); sea((0, 4), '#034e66', '#0a7f86', 1.2, rough=.07); splash((0,0,.1), 0.0); splash((-7,9,.1), .0, .6, 2.1)
    HZ(11000, '#a8cfe4', .9, .7); cam([(0, (2,-17,3.4), (0,0,3.0))], 30, 16); far(); setup(bounces=4); s = C.scene; s.render.resolution_x, s.render.resolution_y, s.cycles.samples = 360, 640, 4; s.view_settings.exposure = .12; s.cycles.transparent_max_bounces = 24
    for f in map(int, sys.argv[2:]): t = time.time(); s.frame_set(f); s.render.filepath = sys.argv[1] % f; bpy.ops.render.render(write_still=True); print(f, 'took %.1f' % (time.time()-t), flush=True)

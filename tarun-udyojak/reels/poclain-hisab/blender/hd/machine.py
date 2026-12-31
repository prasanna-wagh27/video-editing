"""The HD poclain: 750,000-face excavator with a working boom, stick, bucket, four-bar linkage, rams and flexible hoses. Same calls as poclain.py: build(), reach(), play(), load()."""
import sys, os; _H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(_H))
from psets import *
import psets as PSX
HD = _H+'/assets'; J_ = {k: np.array(v) for k, v in json.load(open(HD+'/machine.json')).items()} if os.path.exists(HD+'/machine.json') else {}
NAME = 'प्रतिक्षा'
def hd_paint(col='#f0920a', dust=.35, rough=.30, name='hdY', dcol='#a5603a', wear=1.0, img_='body_yellow', top=1.9):
    """enamel over steel: fine scratches and chips, rain-streaked mud, dust lying on every upward face, thick low down"""
    def f():
        n = N(name); g = n.add('NewGeometry'); s = n.add('SeparateXYZ'); n.set(s.inputs[0], g.outputs['Position']); nz = n.add('SeparateXYZ'); n.set(nz.inputs[0], g.outputs['Normal']); v = n.coord('Object')
        big = n.noise(1.3, 6, .62, v); mid = n.noise(7, 6, .68, v); fine = n.noise(70, 5, .72, v); stre = n.noise(1, 5, .6, n.coord('Object', (9,9,.7)))
        base = n.mix(n.math('MULTIPLY', n.ramp(big, .35, .75), .30), srgb(col), tuple(c*.62 for c in srgb(col)[:3])+(1,))
        ed = n.add('NewGeometry').outputs['Pointiness']; chip = n.math('MULTIPLY', n.ramp(n.noise(34, 7, .78, v), .66, .69), n.ramp(big, .45, .6)); sc = n.add('TexNoise'); sc.inputs['Scale'].default_value = 1; sc.inputs['Detail'].default_value = 8; n.set(sc.inputs['Vector'], n.coord('Object', (5,5,90), (.4,.3,.2))); scr = n.math('MULTIPLY', n.ramp(sc.outputs[0], .665, .70), n.ramp(mid, .48, .62)); w = n.math('MULTIPLY', n.math('MAXIMUM', chip, n.math('MULTIPLY', scr, .8)), wear, True)
        base = n.mix(w, base, srgb('#4a4038')); h = n.math('SUBTRACT', 1.0, n.math('DIVIDE', s.outputs[2], top), True); up = n.ramp(nz.outputs[2], .35, 1.0)
        d = n.math('ADD', n.math('MULTIPLY', n.math('POWER', h, 1.3), 1.15), n.math('MULTIPLY', up, .55)); d = n.math('ADD', d, n.math('MULTIPLY', n.ramp(stre, .52, .75), .30)); d = n.math('MULTIPLY', d, n.math('ADD', n.math('MULTIPLY', mid, 1.3), n.math('MULTIPLY', fine, .35))); d = n.math('MULTIPLY', n.ramp(d, .12, .95), min(1, dust*2.2), True)
        dc = n.mix(fine, srgb(dcol), tuple(c*.6 for c in srgb(dcol)[:3])+(1,)); n.p(Base_Color=n.mix(d, base, dc), Roughness=n.math('ADD', n.math('ADD', rough, n.math('MULTIPLY', mid, .16)), n.math('MULTIPLY', d, .5), True), Metallic=0, Coat_Weight=n.math('MULTIPLY', n.math('SUBTRACT', 1, d, True), .5), Coat_Roughness=.10, Specular_IOR_Level=.45)
        n.bump(n.math('ADD', n.math('MULTIPLY', n.math('MULTIPLY', d, fine), .9), n.math('MULTIPLY', w, -.4)), .35, .006); return n.m
    return mat(('hdp', col, dust, rough, name, wear), f)
def hd_steel(col='#3a3d40', rough=.42, metal=.85, dust=.6, name='hdS', dcol='#96573a', top=1.4, shine=0): 
    """bare or dark steel, worn bright on raised edges, packed soil in the hollows"""
    def f():
        n = N(name); g = n.add('NewGeometry'); s = n.add('SeparateXYZ'); n.set(s.inputs[0], g.outputs['Position']); nz = n.add('SeparateXYZ'); n.set(nz.inputs[0], g.outputs['Normal']); v = n.coord('Object'); mid = n.noise(6, 6, .7, v); fine = n.noise(60, 5, .72, v); ed = g.outputs['Pointiness']; e = n.math('MULTIPLY', n.ramp(n.noise(18, 7, .75, v), .55, .66), n.ramp(mid, .45, .65)); hol = n.ramp(ed, .5, .44)
        c = n.mix(e, n.mix(n.ramp(mid, .4, .7), srgb(col), tuple(x*.55 for x in srgb(col)[:3])+(1,)), srgb('#a7a29a')); h = n.math('SUBTRACT', 1.0, n.math('DIVIDE', s.outputs[2], top), True); d = n.math('ADD', n.math('MULTIPLY', h, .9), n.math('MULTIPLY', n.ramp(nz.outputs[2], .4, 1), .5)); d = n.math('MULTIPLY', d, n.math('ADD', n.math('MULTIPLY', mid, 1.4), n.math('MULTIPLY', fine, .3))); d = n.math('MULTIPLY', n.math('MULTIPLY', n.ramp(d, .15, .85), dust, True), n.math('SUBTRACT', 1, n.math('MULTIPLY', e, .8)))
        n.p(Base_Color=n.mix(d, c, n.mix(fine, srgb(dcol), tuple(x*.55 for x in srgb(dcol)[:3])+(1,))), Roughness=n.math('ADD', n.math('ADD', rough, n.math('MULTIPLY', fine, .2)), n.math('MULTIPLY', d, .5), True), Metallic=n.math('MULTIPLY', n.math('SUBTRACT', 1, d, True), metal)); n.bump(n.math('ADD', n.math('MULTIPLY', fine, .5), n.math('MULTIPLY', d, mid)), .35, .006); return n.m
    return mat(('hds', col, rough, metal, dust, name), f)
def hd_glass(tint='#cfe2e0', dirt=.25, name='hdG'):
    def f():
        n = N(name); n.n.remove(n.b); t = n.add('BsdfTransparent'); t.inputs[0].default_value = srgb(tint); g = n.add('BsdfGlossy'); g.inputs['Roughness'].default_value = .015; fr = n.add('Fresnel'); fr.inputs[0].default_value = 1.5; m = n.add('MixShader'); n.set(m.inputs[0], n.math('MULTIPLY', fr.outputs[0], 1.5, True)); n.l.new(t.outputs[0], m.inputs[1]); n.l.new(g.outputs[0], m.inputs[2]); d = n.add('BsdfDiffuse'); d.inputs[0].default_value = srgb('#b98a68'); m2 = n.add('MixShader'); n.set(m2.inputs[0], n.math('MULTIPLY', n.ramp(n.noise(5, 8, .7, n.coord('Object')), .42, .8), dirt)); n.l.new(m.outputs[0], m2.inputs[1]); n.l.new(d.outputs[0], m2.inputs[2]); n.l.new(m2.outputs[0], n.out.inputs[0]); return n.m
    return mat(('hdg', tint, dirt), f)
def _mats(dust, col):
    k = 'n' if dust < .1 else 'd'; Y = hd_paint(col, dust, name='hdY'+k+col); B = hd_paint('#23272a', dust, .42, 'hdB'+k, wear=.6); T = hd_steel('#34363a', dust=min(.95, .25+dust*2.0), name='hdT'+k)
    return dict(body_yellow=Y, body_black=T, track_rust=T, black=B, black_elements=B, steel=hd_steel('#777b80', .30, .9, dust*1.1, 'hdSt'+k), glass=hd_glass(dirt=min(.10, dust*.35)), gum=simple('#0c0d0e', .75, name='hdgum'), inside=simple('#8d8a84', .7, name='hdin'), shield=simple('#2a2d30', .5, name='hdsh'), alarm=simple('#ff7a0c', .15, coat=1, emit='#ff6a00', es=1.4, name='hdal'), **{'alarm-orange_glass': simple('#ff7a0c', .12, coat=1, emit='#ff6a00', es=.8, name='hdal'), 'alarm_-bulb': simple('#ffd080', .3, name='hdab'), 'alarm_mirror': CHROME(), 'fl-bulb': simple('#fff3cf', .2, emit='#fff0c8', es=1.0, name='pchl'), 'fl_glass': simple('#e8f0f0', .05, coat=1, name='hdfl'), 'fl_mirror': CHROME()}), Y
def decal(txt, size, loc, rot, parent, col='#0b2f36', op=.90):
    """vinyl lettering: chipped a little, follows the panel, no glow"""
    o = label(txt, size, loc, rot, col, parent); m0 = o.data.materials[0]; k = ('dcl', m0.name)
    def f():
        m = m0.copy(); nt = m.node_tree; p = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); l = p.inputs['Alpha'].links[0]; s = l.from_socket; tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 26; nz.inputs['Detail'].default_value = 7; nz.inputs['Roughness'].default_value = .75; nt.links.new(tc.outputs['Object'], nz.inputs[0]); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .33; r.color_ramp.elements[1].position = .37; nt.links.new(nz.outputs[0], r.inputs[0]); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(s, mu.inputs[0]); nt.links.new(r.outputs[0], mu.inputs[1]); nt.links.new(mu.outputs[0], p.inputs['Alpha']); p.inputs['Roughness'].default_value = .38; return m
    o.data.materials[0] = mat(k, f); o.visible_shadow = False; return o
def _app():
    if not D().meshes.get('hd_under'):
        with bpy.data.libraries.load(HD+'/machine.blend') as (a, b): b.meshes = [m for m in a.meshes if m.startswith('hd_')]
def flexhose(name, pa, a0, a1, pb, b0, b1, r, m):
    """hose between two moving parts: each end is hooked to its own part, the middle bends freely"""
    C.view_layer.update(); cu = D().curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.resolution_u = 20; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(1); Wm = lambda p, q: p.matrix_world @ Vector(q)
    for bp, c, h, s in ((sp.bezier_points[0], Wm(pa,a0), Wm(pa,a1), 1), (sp.bezier_points[1], Wm(pb,b0), Wm(pb,b1), -1)): bp.handle_left_type = bp.handle_right_type = 'FREE'; bp.co = c; o_ = c-(h-c)*.3; (setattr(bp, 'handle_right', h), setattr(bp, 'handle_left', o_)) if s > 0 else (setattr(bp, 'handle_left', h), setattr(bp, 'handle_right', o_))
    cu.materials.append(m); o = link(D().objects.new(name, cu))
    for i, p in enumerate((pa, pb)): hk = o.modifiers.new('h%d' % i, 'HOOK'); hk.object = p; hk.matrix_inverse = p.matrix_world.inverted(); hk.vertex_indices_set([i*3, i*3+1, i*3+2])
    return o
def build(loc=(0,0,0), rot=0, slew=0, dust=.22, operator=True, col='#f0920a', beacon=False, baked=True, name=True):
    _app(); mt, Y = _mats(dust, '#f0920a'); root = empty('POC', loc, None, (0,0,rot)); r = dict(root=root, hd=1)
    def part(k, par, rest=0):
        me = D().meshes['hd_'+k].copy(); [me.materials.__setitem__(i, mt.get(m.name[2:].split('.')[0], mt['steel'])) for i, m in enumerate(list(me.materials))]; o = link(D().objects.new('hd_'+k, me), par); o.rotation_euler = (0, rest, 0); return o
    part('under', root); S = r['swing'] = empty('swing', (0,0,ZS), root, (0,0,slew)); u = part('upper', S); u.location = (0,0,-ZS)
    bp = J_['boom']; B = r['boom'] = empty('boom', (bp[0],0,bp[1]-ZS), S); part('boom', B); LB = r['LB'] = float(np.hypot(*(J_['arm']-J_['boom']))); LA = r['LA'] = float(np.hypot(*(J_['bucket']-J_['arm']))); r['BP'] = (float(bp[0]), float(bp[1]))
    A = r['arm'] = empty('arm', (LB,0,0), B); part('arm', A); H = r['bucket'] = empty('bucket', (LA,0,0), A); part('bucket', H, -math.radians(107))
    def loc_in(p, o, t): d = p-o; a = math.atan2(*(t-o)[::-1]); ca, sa = math.cos(a), math.sin(a); return (float(d[0]*ca+d[1]*sa), 0, float(-d[0]*sa+d[1]*ca))
    ib = lambda k: loc_in(J_[k], J_['boom'], J_['arm']); ia = lambda k: loc_in(J_[k], J_['arm'], J_['bucket']); r['idl'] = Vector(ia('idler')); r['Li'] = float(np.hypot(*(J_['kc1']-J_['idler']))); r['Lk'] = float(np.hypot(*(J_['pin']-J_['kc1'])))
    d = J_['pin']-J_['bucket']; a = -math.radians(107); r['pin'] = Vector((float(d[0]*math.cos(a)+d[1]*math.sin(a)), 0, float(-d[0]*math.sin(a)+d[1]*math.cos(a))))      # in the bucket empty's frame (angle 0)
    I = r['idler'] = empty('idler', r['idl'], A); part('idler', I); K = r['link'] = empty('link', (r['Li'],0,0), I); part('link', K); [box('idb', (r['Li']+.13,.030,.125), (r['Li']/2,.034*-1+s*.235,0), mt['body_yellow'], I, .045, seg=4) for s in (-1,1)]; cyl('idp', (0,-.29,0), (0,.22,0), .042, mt['steel'], I, 28)
    def ram_(k, pa, a_, pb, b_):
        E_ = [empty(k+s, q, p) for s, q, p in (('A',a_,pa),('B',b_,pb),('At',a_,pa),('Bt',b_,pb))]
        for o, t in ((E_[0],E_[3]),(E_[1],E_[2])): c = o.constraints.new('DAMPED_TRACK'); c.target = t; c.track_axis = 'TRACK_X'
        x = part(k+'_bar', E_[0]); y = part(k+'_rod', E_[1]); y.data.materials[[m.name for m in y.data.materials].index(mt['steel'].name)] = simple('#d9dde0', .10, 1.0, name='hdrod')
    ut = lambda k: (float(J_[k][0]), 0, float(J_[k][1])-ZS); [ram_(k, S, ut('bc0'), B, ib('bc1')) for k in ('bL','bR')]; ram_('ac', B, ib('ac0'), A, ia('ac1')); ram_('kc', A, ia('kc0'), I, (r['Li'],0,0))
    r['soilm'] = MURUM(); r['op'] = None; sl = env.pile((0,0,0), .46, .30, 3, r['soilm'], n=60); sl.parent = H; sl.location = (-.02,-.03,-.42); sl.rotation_euler = (0,-PI/2,0); sl.location = (.04,-.03,-.62); r['soil'] = sl; sl.scale = (1.0,1.12,1.0); r['fill'] = box('fill', (.62,1.02,.86), (.40,-.03,-.62), r['soilm'], H, .20, seg=4); r['fill'].hide_render = True
    if operator:
        import people_hd as PHD; e, arm, _ = PHD.person('opr', 'm_sit_chair_idle_neutral_01', (0,0,0), PI/2, 1, 20, sit=True); e.parent = S; e.location = (.30,.84,.36); e['rider'] = 1; r['op'] = e
    if name:
        for s in (1,-1):
            g = empty('bn', (3.78,-.034,.545), B, (0,.21,0)); decal('PRATIKSHA', .30, (0,s*.2085,0), (PI/2,0,0 if s < 0 else PI), g)
            decal(NAME, .27, (1.30,-.034+s*.1690,.19), (PI/2,0,0 if s < 0 else PI), A); decal(NAME, .36, (-1.62,s*1.482,1.02), (PI/2,0,0 if s < 0 else PI), S)
        decal(NAME, .44, (-3.150,0,1.02), (PI/2,0,-PI/2), S)
    reach(r); C.view_layer.update(); GUM = simple('#101112', .55, name='hdgum2'); [flexhose('eh%d' % i, B, (LB-1.15,y,.50), (LB-.35,y,.80), A, (-.62,y,.52), (-1.05,y,.95), .026, GUM) for i, y in enumerate((-.13,.06))]
    return r
def load(r, on, f=None):
    for o in (r['soil'],):
        s0 = o.get('s0') or tuple(o.scale); o['s0'] = s0; o.scale = tuple(x*(1 if on else .0001) for x in s0)
        if f is not None: o.keyframe_insert('scale', frame=f); [setattr(k, 'interpolation', 'CONSTANT') for fc in fcurves(o) for k in fc.keyframe_points if fc.data_path == 'scale']
def reach(r, x=6.0, z=1.7, b=-20, slew=None, f=None):
    bl, al = r['LB'], r['LA']; dx, dz = x-r['BP'][0], z-r['BP'][1]; d = max(abs(bl-al)+.35, min(math.hypot(dx, dz), bl+al-.10)); a = math.atan2(dz, dx); A1 = math.acos(max(-1, min(1, (bl*bl+d*d-al*al)/(2*bl*d)))); th = a+A1; q = math.acos(max(-1, min(1, (bl*bl+al*al-d*d)/(2*bl*al)))); ps = q-PI; be = -(math.radians(b)-th-ps)
    be = max(-1.35, min(1.45, be-PI*2*round((be)/(2*PI)))) if False else be
    # four-bar: where the ram's lower pin sits, from the stick pivot of the idler and the bucket's link pin
    p = r['pin']; ca, sa = math.cos(be), math.sin(be); P_ = Vector((r['LA']+p.x*ca+p.z*sa, 0, -p.x*sa+p.z*ca)); I = r['idl']; v = P_-I; D_ = max(abs(r['Li']-r['Lk'])+.002, min(v.length, r['Li']+r['Lk']-.002)); k = (r['Li']**2-r['Lk']**2+D_*D_)/(2*D_); h = math.sqrt(max(0, r['Li']**2-k*k)); u = v.normalized(); nrm = Vector((-u.z,0,u.x)); Q = I+u*k+nrm*h; ai = math.atan2(Q.z-I.z, Q.x-I.x); w = P_-Q; al_ = math.atan2(w.z, w.x)
    for o, vv in ((r['boom'],-th),(r['arm'],-ps),(r['bucket'],be),(r['idler'],-ai),(r['link'],-(al_-ai))):
        pv = o.get('pv', vv); vv += 2*PI*round((pv-vv)/(2*PI)); o['pv'] = vv; o.rotation_euler[1] = vv
        if f is not None: o.keyframe_insert('rotation_euler', index=1, frame=f)
    if slew is not None:
        r['swing'].rotation_euler[2] = math.radians(slew)
        if f is not None: r['swing'].keyframe_insert('rotation_euler', index=2, frame=f)
def play(r, K, step=1):
    """hydraulic motion: eased between poses, with a small overshoot as the load settles"""
    ff = np.array([k[0] for k in K], float); V = np.array([k[1:] for k in K], float); s = lambda u: u*u*u*(u*(6*u-15)+10)
    for f in np.arange(ff[0], ff[-1]+step, step):
        i = min(max(int(np.searchsorted(ff, f, 'right'))-1, 0), len(K)-2); u = s(min(1, max(0, (f-ff[i])/(ff[i+1]-ff[i])))); v = V[i]*(1-u)+V[i+1]*u; t = f-ff[i]
        if i: j = abs(V[i]-V[i-1])[1]; v[1] += .012*min(j, 2)*math.sin(t*.9)*math.exp(-t*.18)
        reach(r, *v, f=float(f))
    [linear(r[k]) for k in ('boom','arm','bucket','swing','idler','link')]

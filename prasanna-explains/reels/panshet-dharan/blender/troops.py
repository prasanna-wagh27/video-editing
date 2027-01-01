"""detailed jawans of 1961: olive drill uniform with web belt, straps, pouches and anklets, netted steel helmet, simulated rain cape (capesim.py)"""
import subprocess
from figures import *
def drive(who, clip, off, carry):
    """avatar on a clip; carry: the right arm comes from a clip with the hand at the ear, so it can steady a sack on the shoulder"""
    e, arm, objs = people.person(who, clip, (0,0,0), 0, 1, off, 1.0, 1.0)
    if carry:
        e2, a2, o2 = people.person(who, 'm_cell_phone_talk_01', (0,0,0), 0, 1, 60, 1.0, .4)
        for o in o2:
            if o.type == 'MESH': o.hide_render = True
        for b in arm.pose.bones:
            if any(k in b.name for k in ('R UpperArm', 'R Forearm', 'R Hand', 'R Finger')):
                for c in b.constraints: c.target = a2; c.subtarget = b.name
        e2.parent = e
    return e, arm, objs
def bone(arm, s): return next(b for b in arm.pose.bones if b.name.endswith(s))
def webm(): 
    def f(): n = N('web'); c, _, h = scan(n, 'hessian_230', .10, '#8f8a62', .9, None, .5, .75, False); n.p(Base_Color=n.mix(.25, c, srgb('#2a2817')), Roughness=.6); n.bump(h, .7, .002); return n.m
    return pmat(('webm',), f)
def uniform(who, src, n_, sh='#6a6a42', tr='#5d5b39'):
    """the avatar's own photo folds, dyed olive; belt, cross straps, anklets and boots drawn in rest-pose coordinates (cm)"""
    def f():
        n = N('uni'+who); uv = n.coord('UV'); c = n.tex(src, uv).outputs[0]; s = n.add('SeparateColor'); n.l.new(c, s.inputs[0]); R_, G_, B_ = s.outputs[:3]; p = n.add('SeparateXYZ'); n.l.new(n.add('Attribute', attribute_name='rest').outputs[1], p.inputs[0]); x, y, z = p.outputs[:3]; M, A, S_ = (lambda a, b: n.math('MULTIPLY', a, b)), (lambda a, b: n.math('ADD', a, b)), (lambda a, b: n.math('SUBTRACT', a, b)); gt, lt = (lambda a, b: n.math('GREATER_THAN', a, b)), (lambda a, b: n.math('LESS_THAN', a, b)); ab = lambda a: n.math('ABSOLUTE', a); band = lambda v, a, b: M(gt(v, a), lt(v, b))
        skin = M(n.ramp(S_(R_, B_), .17, .24), gt(z, 40.)); bw = n.add('RGBToBW'); n.l.new(c, bw.inputs[0]); up = gt(z, 101.); L = n.mix(up, n.math('POWER', n.math('MULTIPLY', bw.outputs[0], {'v08': 14., 'v14': 5.2, 'kaka2': 5.2}[who]), .8), n.math('MULTIPLY', bw.outputs[0], {'v08': 2.1, 'v14': 3.4, 'kaka2': 3.6}[who])); ld = n.add('CombineColor'); q = n.add('RGBToBW'); n.l.new(L, q.inputs[0]); lv = n.math('MINIMUM', A(.25, M(q.outputs[0], .85)), 1.7); [n.set(ld.inputs[i], lv) for i in range(3)]
        o = n.coord('Object'); cl = n.mix(1.0, n.mix(up, srgb(tr), srgb(sh)), ld.outputs[0], 'MULTIPLY'); wet = n.ramp(A(M(n.noise(.055, 6, .7, n.add('Attribute', attribute_name='rest').outputs[1]), .8), M(z, .0016)), .48, .66); cl = n.mix(M(wet, .5), cl, (.012,.014,.008,1)); mud = n.ramp(A(M(n.noise(.12, 6, .75, n.add('Attribute', attribute_name='rest').outputs[1]), 45.), M(S_(60., z), 1.0)), 34/100, 62/100) if 0 else n.math('MULTIPLY', n.math('MAXIMUM', S_(1.0, n.math('DIVIDE', z, 58.)), 0.), n.ramp(n.noise(.10, 6, .75, n.add('Attribute', attribute_name='rest').outputs[1]), .35, .6)); cl = n.mix(M(mud, .85), cl, srgb('#5b3c26'))
        sk = n.mix(1.0, c, srgb('#f0c09c'), 'MULTIPLY'); sk = n.mix(.10, sk, srgb('#4a2a1a')); c = n.mix(skin, cl, sk)
        back = gt(y, -3.5); w = band(z, 97.5, 103.2); fr = M(M(band(ab(x), 7.6, 11.6), band(z, 103, 149.)), lt(ab(x), 30.)); xl = S_(10.5, M(S_(z, 103.), .43)); bk = M(M(n.math('MAXIMUM', lt(ab(S_(x, xl)), 2.3), lt(ab(A(x, xl)), 2.3)), band(z, 103, 149.)), lt(ab(x), 30.)); st = n.math('MAXIMUM', w, A(M(back, bk), M(S_(1.0, back), fr))); ank = band(z, 9., 23.); web = n.math('MAXIMUM', M(st, S_(1.0, skin)), ank); wv, _, wh = scan(n, 'hessian_230', .0, None, 1, n.coord('UV', 16), .5, .8, False); wc = n.mix(.5, n.mix(1.0, wv, srgb('#e6dcae'), 'MULTIPLY'), srgb('#9a9166')); wc = n.mix(M(M(ank, mud), .8), wc, srgb('#4b3222')); c = n.mix(web, c, wc); boot = lt(z, 9.); c = n.mix(boot, c, n.mix(n.ramp(n.noise(.3, 5, .7, n.add('Attribute', attribute_name='rest').outputs[1]), .45, .6), srgb('#15100c'), srgb('#5a3c27')))
        n.p(Base_Color=c, Roughness=n.mix(boot, n.mix(M(wet, .7), (.72,)*3+(1,), (.34,)*3+(1,)), (.28,)*3+(1,)), Specular_IOR_Level=.4); nm = n.nmap(n.tex(n_, uv, False).outputs[0], 1.5); b1 = n.bump(M(web, 1.0), .9, .006, nm); tw, _, th_ = scan(n, 'denim_fabric_04', 0, None, 1, n.coord('UV', 9), 1, 1, False); n.bump(A(M(th_, .5), M(M(web, wh), .8)), .45, .002, b1); return n.m
    return pmat(('uniform', who, sh, tr), f)
def headm(who, src, n_):
    def f(): n = N('hd'+who); uv = n.coord('UV'); c = n.tex(src, uv).outputs[0]; n.p(Base_Color=n.mix(1.0, c, srgb('#edb994'), 'MULTIPLY'), Roughness=.36, Specular_IOR_Level=.5, Normal=n.nmap(n.tex(n_, uv, False).outputs[0], 1.2)); return n.m
    return pmat(('hdm', who), f)
def helmetm():
    """painted steel under a string net, rain beads"""
    def f():
        n = N('helm'); o = n.coord('Object'); a = n.noise(30, 5, .7, o); s = n.add('SeparateXYZ'); n.l.new(o, s.inputs[0]); an = n.math('ARCTAN2', s.outputs[1], s.outputs[0]); u = n.math('MULTIPLY', an, 26/(2*PI)*2); v = n.math('MULTIPLY', s.outputs[2], 62.); w1, w2 = (n.math('ABSOLUTE', n.math('SINE', n.math('MULTIPLY', n.math(op, u, v), PI/2))) for op in ('ADD', 'SUBTRACT')); net = n.math('LESS_THAN', n.math('MINIMUM', w1, w2), .22); vo = n.add('TexVoronoi'); vo.inputs['Scale'].default_value = 95; n.set(vo.inputs['Vector'], o); bead = n.math('MAXIMUM', n.math('SUBTRACT', .35, vo.outputs[0]), 0.)
        c = n.mix(n.ramp(a, .35, .7), srgb('#3c4226'), srgb('#565a36')); c = n.mix(n.ramp(n.noise(60, 4, .8, o), .66, .70), c, srgb('#1d1c17')); c = n.mix(net, c, srgb('#5f5636')); n.p(Base_Color=c, Roughness=n.mix(net, (.30,)*3+(1,), (.8,)*3+(1,)), Coat_Weight=.35, Coat_Roughness=.1); n.bump(n.math('ADD', n.math('MULTIPLY', net, .6), n.math('MULTIPLY', bead, 1.2)), .8, .004); return n.m
    return pmat(('helmnet',), f)
def helmet2(parent):
    revolve('hel', [(.001,.137),(.035,.135),(.07,.124),(.10,.098),(.118,.060),(.128,.015),(.134,-.004),(.158,-.020),(.163,-.027),(.160,-.031),(.132,-.014),(.124,.0)], helmetm(), parent, 48, axis='Z', angle=60); L = simple('#2b1d12', .5, name='chin'); [tube('ch', [(-.02,s*.118,-.01),(-.055,s*.092,-.10),(-.085,s*.045,-.155),(-.090,0,-.165)], .006, L, parent, 2) for s in (-1, 1)]
def capem(col):
    """wet oilcloth: weave, seams, hem, streaks of water and beads; uv = (metres along the hem, metres from the neck)"""
    def f():
        n = N('oilc'); uv = n.coord('UV'); s = n.add('SeparateXYZ'); n.l.new(uv, s.inputs[0]); u, v = s.outputs[0], s.outputs[1]; M, A, S_ = (lambda a, b: n.math('MULTIPLY', a, b)), (lambda a, b: n.math('ADD', a, b)), (lambda a, b: n.math('SUBTRACT', a, b)); cv, _, ch = scan(n, 'denim_fabric_04', 0, None, 1, n.coord('UV', 4.5), 0, 1.5, False); bw = n.add('RGBToBW'); n.l.new(cv, bw.inputs[0]); a = n.noise(3.2, 7, .7, uv); str_ = n.noise(1.0, 6, .72, n.coord('UV', (26,1.7,1))); c = n.mix(n.ramp(a, .32, .68), srgb(col), n.mix(.45, srgb(col), srgb('#77754f'))); cc = n.add('CombineColor'); lv = A(.40, M(bw.outputs[0], 1.8)); [n.set(cc.inputs[i], lv) for i in range(3)]; c = n.mix(1.0, c, cc.outputs[0], 'MULTIPLY'); wet = n.ramp(A(str_, M(a, .25)), .52, .72); c = n.mix(M(wet, .62), c, (.010,.012,.006,1))
        fu = n.math('ABSOLUTE', S_(n.math('FRACT', n.math('DIVIDE', u, .92)), .5)); seam = n.math('LESS_THAN', fu, .007); st = M(n.math('LESS_THAN', n.math('ABSOLUTE', S_(fu, .016)), .0022), n.math('GREATER_THAN', n.math('FRACT', M(v, 90.)), .45)); hem = n.math('GREATER_THAN', v, 1.30); he = n.math('LESS_THAN', n.math('ABSOLUTE', S_(v, 1.302)), .003); mud = n.ramp(A(M(S_(v, .95), .9), M(n.noise(9, 6, .75, uv), .8)), .50, .74); c = n.mix(M(mud, .75), c, srgb('#5a3b25')); c = n.mix(n.math('MAXIMUM', seam, he), c, (.008,.009,.005,1)); c = n.mix(M(st, .6), c, srgb('#9a9468')); vo = n.add('TexVoronoi'); vo.inputs['Scale'].default_value = 70; n.set(vo.inputs['Vector'], uv); bead = M(n.math('MAXIMUM', S_(.30, vo.outputs[0]), 0.), 1.5); wr = n.noise(1.0, 5, .65, n.coord('UV', (9,16,1)))
        n.p(Base_Color=c, Roughness=n.mix(wet, (.50,)*3+(1,), (.17,)*3+(1,)), Specular_IOR_Level=.5, Coat_Weight=n.mix(wet, (.1,)*3+(1,), (.6,)*3+(1,)), Coat_Roughness=.12); b = n.bump(A(M(wr, 1.0), A(M(hem, .25), M(seam, .5))), .55, .012); n.bump(A(M(ch, .3), bead), .5, .0025, b); return n.m
    return pmat(('oilc', col), f)
def getcape(who, clip, off, seed, n, carry):
    import capesim as cs; p = cs.path(who, clip, off, seed, n, carry)
    if not os.path.exists(p): subprocess.run([sys.executable, os.path.join(HB, 'capesim.py'), who, clip, str(off), str(seed), str(n), str(int(carry))], check=True, stdout=subprocess.DEVNULL)
    return np.load(p)['v'].astype(np.float32), cs
def jawan2(loc, yaw=0.0, clip='m_idle_neutral_01', who='v08', off=0, seed=0, cape_=True, carry=False, n=8, t0=None, col='#565c34', at=0.0):
    """yaw 0 = looks towards -y. walking clips move by themselves; `at` = second at which the man is exactly at loc. n = frames of cape to simulate"""
    t0 = T0[0] if t0 is None else t0; e, arm, objs = drive(who, clip, off+44 if cape_ else off, carry) if 0 else drive(who, clip, off, carry); ps = people.P+f'/{who}/'; W = 45
    for a_ in (arm, *[o for o in e.children_recursive if o.type == 'ARMATURE']): pass
    r = empty('jw', (0,0,0), None, (0,0,yaw)); e.parent = r
    for o in objs:
        if o.type != 'MESH' or o.hide_render: continue
        co = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', co); at_ = o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', co)
        for sl in o.material_slots:
            k = sl.material.name
            if 'head' in k: sl.material = headm(who, ps+'head_color.jpg', ps+'head_normal.jpg')
            elif 'body' in k: sl.material = uniform(who, ps+'body_color.jpg', ps+'body_normal.jpg')
        o['uvok'] = 1
        ss = o.modifiers.new('ss', 'SUBSURF'); ss.levels = ss.render_levels = 1
    # clips start at frame 1; the cape needed W frames to settle, so the whole man is shifted back in time
    for a_ in [q for q in D().objects if q.type == 'ARMATURE' and q.animation_data and not q.get('sh')]:
        a_['sh'] = 1
        for tr in a_.animation_data.nla_tracks:
            for s_ in tr.strips: s_.frame_start -= W; s_.frame_end = s_.frame_end
    sc = C.scene; f0 = sc.frame_current; sc.frame_set(int(1+at*30)); C.view_layer.update(); pv = bone(arm, 'Pelvis'); c = (arm.matrix_world@pv.head); r.location = (loc[0]-c.x, loc[1]-c.y, loc[2])
    def hang(bn, off_, fn, fy=0.0, fx=0.0, rot=False):
        h = empty('hg', (0,0,0), r); q = h.constraints.new('COPY_LOCATION'); q.target = arm; q.subtarget = bone(arm, bn).name; q2 = h.constraints.new('COPY_ROTATION'); q2.target = r; q = empty('hq', (fx,fy,off_), h); fn(q); return h
    hang('Head', .112, lambda q: helmet2(empty('hr', (0,0,0), q, (0,0,PI/2))), -.02)
    if cape_:
        Vc, cs = getcape(who, clip, off, seed, n, carry); nr, na = cs.NR, cs.NA; u = np.linspace(0, 1.33, nr); ang = np.linspace(0, 1, na); UV = np.stack([np.repeat((ang*5.5)[None], nr, 0), np.repeat(u[:, None], na, 1)], -1).reshape(-1, 2); o = mesh('cape', Vc[0], cs.faces(), capem(col), r, True, angle=180); vsub(o, UV); o['uvok'] = 1; so = o.modifiers.new('so', 'SOLIDIFY'); so.thickness = .004; ss = o.modifiers.new('ss', 'SUBSURF'); ss.levels = ss.render_levels = 1
        on_frame(lambda q, o=o, Vc=Vc: setco(o, Vc[int(np.clip(round((q-t0)*30), 0, len(Vc)-1))]))
        # stand-up collar of folded oilcloth
        a = np.linspace(0, 2*PI, 72, endpoint=False); k = np.linspace(0, 1, 14); V = [((.088+.030*math.sin(PI*min(1, v*1.3))+.006*math.sin(7*t+seed+v*4))*math.cos(t), (.094+.030*math.sin(PI*min(1, v*1.3))+.006*math.sin(5*t+v*6))*math.sin(t), -.035+.085*v+.012*math.sin(3*t+seed)*v-(.02 if v > .99 else 0)) for v in k for t in a]; hang('Neck', .035, lambda q: vsub(mesh('col', V, [(i*72+j, i*72+(j+1) % 72, (i+1)*72+(j+1) % 72, (i+1)*72+j) for i in range(13) for j in range(72)], capem(col), q, True, angle=180), np.array([(t*.1, .2+v*.08) for v in k for t in a])), .012)
    else:
        W_ = webm()
        def kit(q):
            for s_ in (-1, 1): box('pch', (.105,.055,.145), (s_*.095,-.135,.035), W_, q, .012); box('pfl', (.11,.06,.05), (s_*.095,-.139,.085), W_, q, .01)
            box('bk', (.05,.012,.045), (0,-.128,.055), simple('#a98a45', .3, .9, name='buck'), q, .004); revolve('wb', [(.001,-.10),(.055,-.095),(.06,.05),(.03,.085),(.018,.11),(.001,.115)], cloth('#5a5638', .6), q, 20, (.185,.02,-.02), axis='Z')
        hang('Pelvis', .02, kit)
    if carry: hang('Neck', .135, lambda q: setattr(sack(1.0, seed+3, .35), 'parent', q), .02, -.215)
    sc.frame_set(f0); return r
# ------------------------------------------------------------------ sacks
def sackm():
    """wet jute: real weave, dark water stains, a stencil on some, mud at the foot"""
    def f():
        n = N('sack'); o = n.coord('Object'); uv = n.coord('UV'); q = n.add('NewGeometry').outputs['Random Per Island']; c, _, h = scan(n, 'hessian_230', .0, None, 1, n.coord('UV', 2.3), .72, 1.25, False); c = n.mix(1.0, c, n.mix(q, srgb('#f2e2c0'), srgb('#b7a07c')), 'MULTIPLY'); a = n.noise(4.5, 6, .72, o); c = n.mix(n.math('MULTIPLY', n.ramp(a, .42, .60), .55), c, srgb('#2b1c10')); c = n.mix(n.math('MULTIPLY', n.ramp(n.noise(7, 6, .75, n.coord('Object', 1, (1,1,0))), .54, .68), .6), c, srgb('#5b3a23')); s = n.add('SeparateXYZ'); n.l.new(uv, s.inputs[0]); sm = n.math('LESS_THAN', n.math('ABSOLUTE', n.math('SUBTRACT', s.outputs[1], .50)), .008); c = n.mix(n.math('MULTIPLY', sm, .7), c, srgb('#1d130b')); wr = n.noise(1.0, 6, .7, n.coord('UV', (7,13,1)))
        n.p(Base_Color=c, Roughness=n.mix(n.ramp(a, .42, .60), (.75,)*3+(1,), (.38,)*3+(1,)), Specular_IOR_Level=.4); b = n.bump(wr, .7, .016); n.bump(h, 1.0, .005, b); return n.m
    return pmat(('sackm',), f)
def _sack(seed, droop=0.0):
    """0.62 x 0.36 x 0.17 m jute sack, lumpy, with puckered sewn ends and ears"""
    nx, na = 34, 40; r = np.random.default_rng(seed); u = np.linspace(-1, 1, nx)[:, None]; a = np.linspace(0, 2*PI, na, endpoint=False)[None]; w = np.clip(1-np.abs(u)**4.5, 0, 1)**.5*.93+.07; cs, sn = np.cos(a), np.sin(a); sq = lambda v, p: np.sign(v)*np.abs(v)**p; P = np.stack([u*.315+0*a, .178*sq(cs, .82)*(w*.55+.45), .088*w*sq(sn, .68)+.0*u], -1); pu = np.abs(u)**3; P[..., 2] += pu*.010*np.sin(a*9+seed); P[..., 1] *= 1-.10*pu
    f = lambda k, L: nz(u*.31/L+seed*3.1+cs*.18/L+k, sn*.09/L+cs*.1/L+k*2+0*u, 1.0, 4, k); g = f(1, .16)*.026+f(2, .06)*.012; nrm = np.stack([0*a+0*u, cs*np.ones_like(u), sn*np.ones_like(u)], -1); P = P+nrm*g[..., None]; P[..., 2] = np.maximum(P[..., 2], -.082)-droop*(P[..., 0]/.31)**2*.5; V = P.reshape(-1, 3); F_ = [(i*na+j, i*na+(j+1) % na, (i+1)*na+(j+1) % na, (i+1)*na+j) for i in range(nx-1) for j in range(na)]; UV = np.stack([np.repeat((u+1)*.31, na, 1), np.repeat(a/(2*PI), nx, 0)], -1).reshape(-1, 2); return V, np.array(F_), UV
def sack(s=1.0, seed=0, droop=0.0): V, F_, UV = _sack(seed, droop); o = mesh('sack', V*s, [tuple(f) for f in F_], sackm(), None, True, angle=180); vsub(o, UV); o.rotation_euler = (0,0,PI/2); return o
def sacks(P, rz, seed=1, nv=6):
    r = np.random.default_rng(seed); P = np.asarray(P, float); rz = np.asarray(rz, float); k = r.integers(0, nv, len(P))
    for v in range(nv):
        if not (k == v).any(): continue
        V, F_, UV = _sack(v+1); Q = P[k == v]; m = len(Q); o = merged('sk%d' % v, V, F_, TRS(Q, r.uniform(.95, 1.10, (m, 3)), rz[k == v]+r.normal(0, .07, m)), sackm()); li = np.tile(UV, (m, 1))+np.repeat(r.uniform(0, 5, (m, 2)).round(1), len(UV), 0)*np.array([1, 0]); [o.data.uv_layers.remove(l) for l in list(o.data.uv_layers)]; vsub(o, li); o.data.polygons.foreach_set('use_smooth', [True]*len(o.data.polygons))
def sackwall(x0, x1, y, z, rows=7, depth=3, hfun=None, seed=2):
    P, R = [], []; r = np.random.default_rng(seed)
    for k in range(rows):
        for d in range(max(1, depth-k//3)):
            for x in np.arange(x0+(k % 2)*.3, x1, .595):
                if hfun is None or k < hfun(x): P.append((x+r.normal(0, .025), y+(d-(depth-k//3-1)/2)*.36+r.normal(0, .02), z+.07+k*.140+r.normal(0, .006))); R.append(r.choice([0, PI]))
    return sacks(P, R, seed)

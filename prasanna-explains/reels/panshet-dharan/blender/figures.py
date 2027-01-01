"""soldiers of 1961 in rain capes and steel helmets, sandbags, lanterns, army truck. bodies: Rocketbox avatars (MIT)"""
from water import *
import people
OL, OL2, KH = '#4b4f2e', '#3a3f26', '#8a7a52'
def cloth(c, w=.35):
    def f(): n = N('cloth'); o = n.coord('Object'); a = n.noise(5, 5, .65, o); n.p(Base_Color=n.mix(n.ramp(a, .3, .7), srgb(c), n.mix(.45, srgb(c), (.01,.012,.01,1))), Roughness=w, Coat_Weight=.12, Coat_Roughness=.4); n.bump(a, .5, .03); return n.m
    return pmat(('cloth', c, w), f)
def bagm():
    def f(): n = N('jute'); o = n.coord('Object'); r = n.add('ObjectInfo').outputs['Random']; q = n.add('NewGeometry').outputs['Random Per Island']; c, _, h = scan(n, 'rough_concrete', .5, None, 1, None, .2, 1.2, False); w = n.add('TexWave'); w.inputs['Scale'].default_value = 60; n.set(w.inputs['Vector'], o); c = n.mix(1.0, n.mix(q, srgb('#a88a5c'), srgb('#7f6a48')), c, 'MULTIPLY'); c = n.mix(n.math('MULTIPLY', w.outputs[1], .25), c, srgb('#4a3b26')); n.p(Base_Color=c, Roughness=.62, Specular_IOR_Level=.4); n.bump(n.math('ADD', h, n.math('MULTIPLY', w.outputs[1], .5)), .6, .01); return n.m
    return pmat(('jute',), f)
def _bag():
    """0.62 x 0.36 x 0.17 m pillow with tied ends"""
    V, F_ = [], []; nx, na = 15, 16
    for i in range(nx):
        u = -1+2*i/(nx-1); w = (1-abs(u)**5)**.5*.94+.06; 
        for j in range(na): a = 2*PI*j/na; c, s = math.cos(a), math.sin(a); sq = lambda v, p: math.copysign(abs(v)**p, v); V.append((u*.31, .18*w*sq(c, .8), .085*w*sq(s, .7)+.012*math.sin(u*9+j)*w))
    for i in range(nx-1):
        for j in range(na): F_.append((i*na+j, i*na+(j+1) % na, (i+1)*na+(j+1) % na, (i+1)*na+j))
    F_2 = F_+[(0,0,0,0)][:0]; return np.array(V), np.array(F_2)
def bags(P, rz, s=1.0, seed=1, name='bags'):
    """P (n,3) centres, rz yaw"""
    r = np.random.default_rng(seed); V, Fc = _bag(); P = np.asarray(P, float); return merged(name, V, Fc, TRS(P, np.broadcast_to(np.array([1,1,1.])*s, (len(P), 3))*r.uniform(.93, 1.08, (len(P), 3)), np.asarray(rz)+r.normal(0, .06, len(P))), bagm())
def bagwall(x0, x1, y, z, rows=7, depth=3, hfun=None, seed=2):
    """wall of bags along x; hfun(x) = number of rows there"""
    P, R = [], []; r = np.random.default_rng(seed)
    for k in range(rows):
        for d in range(max(1, depth-k//3)):
            for x in np.arange(x0+(k % 2)*.3, x1, .60):
                if hfun is None or k < hfun(x): P.append((x+r.normal(0, .02), y+(d-(depth-k//3-1)/2)*.37+r.normal(0, .015), z+.08+k*.150)); R.append(r.choice([0, PI]))
    return bags(P, R, 1, seed)
def helmet(parent, loc=(0,0,0)):
    h = revolve('hel', [(.001,.135),(.06,.128),(.10,.095),(.122,.045),(.132,-.005),(.158,-.022),(.160,-.028),(.130,-.018)], cloth('#3f4428', .32), parent, 28, loc, axis='Z', angle=60); return h
def cape(parent, H=1.02, sh=.25, seed=0, col=OL):
    """wet rain cape from the shoulders to the knees"""
    r = np.random.default_rng(seed); V, Fc = [], []; nz_, na = 12, 40; ph = r.uniform(0, 6, 4)
    for i in range(nz_):
        u = i/(nz_-1); rx = np.interp(u, [0,.10,.22,.6,1], [.085,.19,sh,sh+.05,sh+.12]); ry = np.interp(u, [0,.10,.22,.6,1], [.085,.12,.155,.21,.27])
        for j in range(na): a = 2*PI*j/na; f = 1+(.05+.06*u)*u*math.sin(a*7+ph[0])+.04*u*math.sin(a*11+ph[1]); V.append((ry*f*math.cos(a), rx*f*math.sin(a), -u*H+.03*u*math.sin(a*5+ph[2])))
    for i in range(nz_-1):
        for j in range(na): Fc.append((i*na+j, (i+1)*na+j, (i+1)*na+(j+1) % na, i*na+(j+1) % na))
    return mesh('cape', V, Fc, cloth(col, .58), parent, True, angle=80)
def jawan(clip='m_idle_neutral_01', loc=(0,0,0), yaw=0.0, who='v08', off_=0, seed=0, bag=None, walk=None, t0=0.0, lean=0.0, capecol=OL, speed=1.0):
    """yaw 0 = looks towards -y. walk = (x, y) metres per second. bag = 'shoulder' | 'arms' | None"""
    e, arm, objs = people.person(who, clip, (0,0,0), 0, 1, off_, 1.0, speed)
    for o in objs:
        if o.type == 'MESH':
            for sl in o.material_slots:
                if sl.material and sl.material.use_nodes and not sl.material.get('ol') and 'head' not in sl.material.name:
                    nt = sl.material.node_tree; b = next((q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'), None)
                    if b and b.inputs[0].links: m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.inputs[0].default_value = .86; nt.links.new(b.inputs[0].links[0].from_socket, m.inputs[6]); m.inputs[7].default_value = srgb(OL2); nt.links.new(m.outputs[2], b.inputs[0]); sl.material['ol'] = 1
    r = empty('jw', loc, None, (0,0,yaw)); e.parent = r; C.view_layer.update(); pb = arm.pose.bones; hd = next(b for b in pb if b.name.endswith('Head')); nk = next(b for b in pb if b.name.endswith('Neck')); dg = C.evaluated_depsgraph_get(); 
    def hang(bone, off_z, fn, fy=0.0):
        h = empty('hg', (0,0,0), r); c = h.constraints.new('COPY_LOCATION'); c.target = arm; c.subtarget = bone.name; c2 = h.constraints.new('COPY_ROTATION'); c2.target = r; q = empty('hq', (0,fy,off_z), h); fn(q); return h
    hang(hd, .115, lambda q: helmet(q), -.02); hang(nk, .02, lambda q: setattr(cape(q, .98+.04*(seed % 3), .245, seed, capecol), 'rotation_euler', (lean*.0,0,PI/2)), .0)
    if bag == 'shoulder': hang(nk, .06, lambda q: setattr(bags([(.21,.02,.0)], [PI/2], .95, seed), 'parent', q))
    if walk: keys(r, 'location', [(t0, loc), (t0+10, (loc[0]+walk[0]*10, loc[1]+walk[1]*10, loc[2]))], True)
    return r
def lantern(p, e=60, parent=None, s=1.0, hang=False, col='#ffb45e'):
    """hurricane lantern, 30 cm"""
    g = empty('lan', p, parent); g.scale = (s,)*3; m = simple('#3c3b38', .45, .7, name='lanm'); revolve('lb', [(.001,0),(.085,0),(.088,.03),(.06,.055),(.045,.06)], m, g, 20, axis='Z'); revolve('lg', [(.045,.06),(.065,.10),(.066,.14),(.045,.185)], glow(col, 9), g, 20, axis='Z'); revolve('lt', [(.045,.185),(.055,.20),(.035,.23),(.03,.26),(.001,.265)], m, g, 20, axis='Z'); [tube('lw', [(s_*.08,0,.03),(s_*.092,0,.12),(s_*.05,0,.24)], .006, m, g, 1) for s_ in (-1, 1)]; tube('lh', [(-.06,0,.22),(-.05,0,.33),(.05,0,.33),(.06,0,.22)], .004, m, g, 1)
    l = light('POINT', (0,0,.34), e, '#ffae5a', .10, parent=g); return g
def truck(loc, yaw=0.0, lamp=1.0, col='#4a5130'):
    """army lorry of the time, nose +x, 6.4 m"""
    g = empty('trk', loc, None, (0,0,yaw)); P_ = dusty(col, .5, .5, top=1.6, name='army'); K = simple('#15161a', .7, name='tk'); G = DGL(); cv = cloth('#5b5a3c', .6)
    box('ch', (6.0,.9,.22), (-.1,0,.78), K, g, .03); box('bd', (3.7,2.2,.12), (-1.3,0,1.08), P_, g, .02); [box('sd', (3.7,.06,.62), (-1.3,s*1.08,1.42), P_, g, .01) for s in (-1, 1)]; [box('sr', (.06,.03,.62), (-1.3+x,s*1.12,1.42), P_, g, 0) for s in (-1, 1) for x in (-1.6,-.8,0,.8,1.6)]; box('tg', (.06,2.2,.62), (-3.15,0,1.42), P_, g, .01)
    A = [(1.10*math.cos(a)*1.0, 1.72+1.05*math.sin(a)**.7) for a in np.linspace(0, PI, 15)]; V = [(x+.02*math.sin(i*3), y, z+(.035 if i % 2 else 0)) for i, x in enumerate(np.linspace(-3.15, .52, 11)) for y, z in A]; n = 15; mesh('cv', V, [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(10) for j in range(n-1)], cv, g, True, angle=70); mesh('cf', [V[-15+j] for j in range(15)], [tuple(range(15))], cv, g, False)
    prism('cab', [(.62,.95),(.62,2.12),(.78,2.22),(1.55,2.20),(1.80,1.62),(1.85,.95)], -1.0, 1.0, P_, g, .05); prism('ws', [(1.585,2.10),(1.80,1.66),(1.83,1.66),(1.615,2.10)], -.86, .86, G, g, 0); [box('wn', (.72,.02,.42), (1.16,s*1.005,1.84), G, g, .0) for s in (-1, 1)]; prism('bn', [(1.80,.85),(1.80,1.50),(2.55,1.42),(2.85,1.28),(2.92,.85)], -.62, .62, P_, g, .07); [prism('fd', [(1.45,1.0),(1.62,1.16),(2.55,1.16),(2.85,.86),(2.80,.80),(2.5,1.08),(1.65,1.08),(1.5,.95)], s*.98-.22, s*.98+.22, P_, g, .03) for s in (-1, 1)]; [box('gr', (.03,.05,.42), (2.93,y,1.06), K, g, 0) for y in np.linspace(-.45, .45, 8)]; box('bp', (.10,2.1,.16), (3.06,0,.72), K, g, .02)
    for s in (-1, 1): cyl('hl', (2.80,s*.82,1.24), (2.96,s*.82,1.24), .12, glow('#ffe2a8', 14*lamp) if lamp else simple('#dfe3e0', .1, name='hlo'), g, 20, .01)
    for x in (2.05, -1.25, -2.35):
        for s in (-1, 1): revolve('wh', [(.001,-.12),(.28,-.12),(.30,-.14),(.46,-.14),(.50,-.08),(.50,.08),(.46,.14),(.30,.14),(.28,.10),(.001,.05)], K, g, 28, (x,s*.95,.50))
    if lamp:
        for s in (-1, 1): l = light('SPOT', (3.0,s*.82,1.24), 2600*lamp, '#ffdca0', .1, parent=g, spot=46, blend=.6); l.rotation_euler = (Vector((-1,0,.16))).to_track_quat('Z', 'Y').to_euler()
    return g
from cars import DGL
def night(k=.055, moon=.16, col='#8ea6d6', fogc='#0c1422', L=900, fs=.5, cloud='storm', sun=(38, 150)):
    hdri(cloud, 0, k, sun, moon, col, 3); w = C.scene.world.node_tree; bg = next(q for q in w.nodes if q.type == 'BACKGROUND'); m = w.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1; w.links.new(bg.inputs[0].links[0].from_socket, m.inputs[6]); m.inputs[7].default_value = (.50,.68,1.25,1); w.links.new(m.outputs[2], bg.inputs[0]); return lambda: fog(L, fogc, fs, 10, .95)

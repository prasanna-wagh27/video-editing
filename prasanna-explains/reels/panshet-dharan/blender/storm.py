"""wet close-up ground with real relief (ruts, boot prints, clods, pebbles, puddles), 3D rain, splash crowns, ripples, lantern glow"""
from troops import *
from pune import *
def bootprint(px, py):
    """depth of a 30 x 11 cm ammunition boot, px along the foot (m), py across; heel, sole and hobnails"""
    w = .050-.010*np.clip((-px-.0)/.15, 0, 1)+.006*np.clip(px/.10, 0, 1); ins = np.clip((w-np.abs(py))/.010, 0, 1)*np.clip((.150-np.abs(px))/.012, 0, 1); gap = np.exp(-((px+.055)/.014)**2)*.55; nail = .22*(np.sin(px*2*PI/.028)*np.sin(py*2*PI/.026) > .5); rim = np.exp(-((np.hypot(px/.17, py/(w+.018))-1.0)/.14)**2)*.35; return ins*(1-gap-nail)-rim*(1-ins)
def mudfield(x0, x1, y0, y1, d=.018, z=CREST, lev=-.030, ruts=(-.45, -2.35), seed=5, nprint=260, t=None):
    """height field around z; returns (X, Y, H) and builds mud, puddle water and pebbles. lev = puddle level below z"""
    def f():
        a, b = np.arange(x0, x1, d), np.arange(y0, y1, d); X, Y = np.meshgrid(a, b); H = nz(X, Y, 3.1, 4, 3)*.030+nz(X, Y, .8, 4, 9)*.020+nz(X, Y, .17, 4, 12)*.016+np.maximum(nz(X, Y, .09, 3, 15), 0)**2*.030; r = np.random.default_rng(seed)
        for y_ in ruts: w = y_+.10*nz(X, X*0, 3.0, 3, 7); q = (Y-w); tread = .012*(np.sin(X*2*PI/.11+np.sign(q)*q*38) > .2); k = np.exp(-(q/.15)**4); H = H-k*(.050+.055*nz(X, Y, 1.1, 3, 4)-tread)+np.exp(-((np.abs(q)-.24)/.07)**2)*(.035+.03*nz(X, Y, .3, 3, 5))
        for i in range(nprint):
            cx, cy = r.uniform(x0, x1), r.normal(.4, 1.5); th_ = (0 if r.uniform() < .5 else PI)+r.normal(0, .35) if r.uniform() < .7 else r.uniform(0, 2*PI); k = (np.abs(a-cx) < .25); m = (np.abs(b-cy) < .25)
            if k.sum() < 3 or m.sum() < 3: continue
            ix = np.ix_(m, k); dx, dy = X[ix]-cx, Y[ix]-cy; u, v = dx*math.cos(th_)+dy*math.sin(th_), -dx*math.sin(th_)+dy*math.cos(th_); H[ix] -= bootprint(u, v)*r.uniform(.018, .042)
        return [X.astype(np.float32), Y.astype(np.float32), H.astype(np.float32)]
    X, Y, H = cached(('mudf', 4, x0, x1, y0, y1, d, ruts, seed, nprint), f)
    def m():
        n = N('mudhq'); o = n.coord('Object'); p = n.add('SeparateXYZ'); n.l.new(n.add('NewGeometry').outputs['Position'], p.inputs[0]); c1, r1, h1 = scan(n, 'brown_mud', 1.5, '#d6a883', .9, None, 1.25, 1.5); c2, _, h2 = scan(n, 'brown_mud_rocks_01', 1.1, '#c99a78', .9, None, .9, 1.25, False); c3, _, h3 = scan(n, 'red_laterite_soil_stones', 1.9, '#e0b090', .9, None, .9, 1.5, False); a = n.noise(.75, 6, .7, o); k1, k2 = n.ramp(a, .50, .60), n.ramp(n.noise(.5, 5, .7, n.coord('Object', 1, (.5,0,1))), .54, .62); c = n.mix(k1, c1, c2); c = n.mix(k2, c, c3); h = n.mix(k1, h1, h2); h = n.mix(k2, h, h3)
        rel = n.math('SUBTRACT', p.outputs[2], z+lev); wet = n.math('SUBTRACT', 1.0, n.ramp(n.math('ADD', n.math('MULTIPLY', rel, 9.0), n.math('MULTIPLY', n.math('SUBTRACT', a, .5), .7)), .05, .62)); c = n.mix(n.math('ADD', .18, n.math('MULTIPLY', wet, .45)), c, (.018,.011,.007,1)); n.p(Base_Color=c, Roughness=n.mix(wet, (.50,)*3+(1,), (.16,)*3+(1,)), Specular_IOR_Level=.5, Coat_Weight=n.math('MULTIPLY', wet, .35), Coat_Roughness=.10); n.bump(h, 1.0, .020); return n.m
    gridm('mudhq', X, Y, z+H, pmat(('mudhq', z, lev), m)); puddle(x0, x1, y0, y1, z+lev, t or (0, 1)); r = np.random.default_rng(seed+1); n = 2600; px, py = r.uniform(x0, x1, n), r.uniform(y0, y1, n); pz_ = H[np.clip(((py-y0)/d).astype(int), 0, H.shape[0]-1), np.clip(((px-x0)/d).astype(int), 0, H.shape[1]-1)]; s = .0075*r.lognormal(0, .6, n); Vb, Fb = ico(2, .55, 6, (1.4,1,.6)); merged('peb', Vb, Fb, TRS(np.stack([px, py, z+pz_-s*.10], 1), np.stack([s*r.uniform(.7, 1.3, n), s, s*.8], 1), r.uniform(0, 6, n)), pbrm('rock_wall_02', .5, '#a08c7a', .8, .6, .004, .6, 1.4, .4, True, .3)); return X, Y, H
def puddle(x0, x1, y0, y1, z, t):
    """muddy water with rings that spread from every drop"""
    def f():
        n = N('pud'); g = n.add('NewGeometry').outputs['Position']; hs = []
        for i, (sc, sp) in enumerate(((5.5, 2.1), (8.5, 2.7), (4.0, 1.7))):
            tv = n.add('Value'); tv.outputs[0].default_value = 0
            for tt in (t[0]-2, t[1]+2): tv.outputs[0].default_value = (tt-t[0])*sp+i*.37+20; tv.outputs[0].keyframe_insert('default_value', frame=F(tt))
            vo = n.add('TexVoronoi'); vo.voronoi_dimensions = '2D'; vo.inputs['Scale'].default_value = sc; mp = n.add('Mapping'); n.l.new(g, mp.inputs[0]); mp.inputs['Location'].default_value = (i*3.3, i*1.7, 0); n.l.new(mp.outputs[0], vo.inputs['Vector']); s = n.add('SeparateColor'); n.l.new(vo.outputs['Color'], s.inputs[0]); ph = n.math('FRACT', n.math('ADD', tv.outputs[0], n.math('MULTIPLY', s.outputs[0], 7.))); R = n.math('MULTIPLY', ph, .48); dd = n.math('SUBTRACT', vo.outputs['Distance'], R); env = n.math('EXPONENT', n.math('MULTIPLY', n.math('MULTIPLY', dd, dd), -520.)); hs.append(n.math('MULTIPLY', n.math('MULTIPLY', n.math('SINE', n.math('MULTIPLY', dd, 95.)), env), n.math('SUBTRACT', 1.0, ph)))
        lin(n); h = n.math('ADD', n.math('ADD', hs[0], hs[1]), hs[2]); n.p(Base_Color=srgb('#3a2616'), Roughness=.035, Specular_IOR_Level=.6); n.bump(h, .55, .006); return n.m
    return quad(x0, x1, y0, y1, z, f(), 'puddle')
def rain3d(cm, tg, t, n=5200, near=1.3, far=16, lens=24, seed=1, floor=CREST, wind=(.9, .25), L=.26, op=.38):
    """falling drops as thin bright streaks in the real space of the shot, so lanterns light them and men hide them"""
    r = np.random.default_rng(seed); cm, tg = np.array(cm, float), np.array(tg, float); f = tg-cm; f[2] = 0; f /= np.linalg.norm(f); s = np.array([f[1], -f[0], 0]); d = near+(far-near)*r.uniform(0, 1, n)**.6; w = d*(18/lens)*1.0*.62+.8; P = cm+f*d[:, None]+s*(r.uniform(-1, 1, n)*w)[:, None]; H0 = 9.5; ph = r.uniform(0, H0, n); vz = r.uniform(7.0, 9.0, n); W = .0011+.00028*d; W *= r.uniform(.7, 1.3, n); dr = np.array([wind[0], wind[1], -8.0]); dr /= np.linalg.norm(dr); ln = L*r.uniform(.6, 1.3, n); m = N('rainm'); m.p(Base_Color=(.85,.9,1,1), Roughness=.2, Alpha=op, Emission_Color=srgb('#9fb4d6'), Emission_Strength=.03, Transmission_Weight=0.0); m.b.inputs['Subsurface Weight'].default_value = 0; m.m['fog'] = 1
    o = mesh('rain3', np.zeros((4*n, 3)), [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(n)], quiet(m.m), None, False); o.visible_shadow = False; o.visible_diffuse = False
    def up(q): z = floor+H0-((ph+vz*(q-t[0])) % H0); k = (floor+H0-z)/8.0; c = np.stack([P[:, 0]+wind[0]*k, P[:, 1]+wind[1]*k, z], 1); a = s*W[:, None]; b = dr*ln[:, None]; setco(o, np.stack([c-a, c+a, c+a*.35-b, c-a*.35-b], 1).reshape(-1, 3))
    on_frame(up); up(t[0]); return o
def splashes(x0, x1, y0, y1, hf, t, n=420, seed=2, life=.20, s=1.0):
    """tiny crowns: a ring of beads and a centre jet, reborn at new places"""
    r = np.random.default_rng(seed); kb = 9; Vb, Fb = ico(1); m = simple('#dfe9f2', .08, name='spl', spec=.9, emit='#a9bbd6', es=.05); o = merged('spl', Vb, Fb, TRS(np.zeros((n*(kb+1), 3)), np.ones(n*(kb+1))), m); o.visible_shadow = False; ph = r.uniform(0, 1, n); an = np.linspace(0, 2*PI, kb, endpoint=False)
    def up(q):
        u_ = (q-t[0])/life+ph; cy = np.floor(u_).astype(int); u = u_-cy; h = lambda a, b: np.modf(np.sin((np.arange(n)+1)*a+cy*b)*43758.5453)[0]*.5+.5; x, y = x0+(x1-x0)*h(12.9898, 78.233), y0+(y1-y0)*h(39.425, 11.135); z = hf(x, y); g = h(7.1, 3.3)*.6+.7; R = .034*u**.7*g*s; Z = (.050*u*4*(1-u))*g*s; c = np.stack([x[:, None]+R[:, None]*np.cos(an), y[:, None]+R[:, None]*np.sin(an), z[:, None]+Z[:, None]*(1+.3*np.sin(an*3))], -1); c2 = np.stack([x, y, z+Z*1.5], -1)[:, None]; c = np.concatenate([c, c2], 1).reshape(-1, 3); k = np.repeat((1-u)**1.5*.0023*g*s, kb+1); setco(o, (c[:, None]+Vb[None]*k[:, None, None]*np.array([1,1,1.5])).reshape(-1, 3))
    on_frame(up); up(t[0]); return o
def stormsky(k=.05, rot=40, tint=(.42,.62,1.15), con=1.7, sun=(38, 205), moon=1.1, mc='#8ea6d6'):
    """night version of a real heavy cloud deck"""
    import fetch_ph; fetch_ph.sky('overcast_soil_puresky'); w = D().worlds.new('sw'); C.scene.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputWorld'); b = t.nodes.new('ShaderNodeBackground'); e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = D().images.load(PH+'overcast_soil_puresky.hdr'); c = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0,0,math.radians(rot)); t.links.new(c.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], e.inputs[0]); g = t.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = con; t.links.new(e.outputs[0], g.inputs[0]); m = t.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1; t.links.new(g.outputs[0], m.inputs[6]); m.inputs[7].default_value = (*tint, 1); t.links.new(m.outputs[2], b.inputs[0]); b.inputs[1].default_value = k; t.links.new(b.outputs[0], o.inputs[0]); el, az = math.radians(sun[0]), math.radians(sun[1]); l = light('SUN', (0,0,50), moon, mc, 1); l.data.angle = math.radians(3); l.rotation_euler = Vector((math.cos(el)*math.sin(az), math.cos(el)*math.cos(az), math.sin(el))).to_track_quat('Z', 'Y').to_euler(); return l
def daysky(name, rot, k, sun, e, col, ang=.8, con=1.0):
    import fetch_ph; fetch_ph.sky(name); l = stormsky(k, rot, (1,1,1), con, sun, e, col); nt = C.scene.world.node_tree; next(q for q in nt.nodes if q.type == 'TEX_ENVIRONMENT').image = D().images.load(PH+name+'.hdr'); l.data.angle = math.radians(ang); return l
def prop(k, loc, rz=0.0, s=1.0, rx=0.0, tint=None):
    """Poly Haven model (CC0)"""
    import fetch_ph; fetch_ph.model(k); b = set(D().objects); bpy.ops.import_scene.gltf(filepath=f'{PH}{k}/{k}.gltf'); new = [o for o in D().objects if o not in b]; g = empty('prop_'+k, loc, None, (rx,0,rz)); g.scale = (s,)*3; [setattr(o, 'parent', g) for o in new if o.parent not in new]
    for o in new: o['uvok'] = 1
    return g
def spade(loc, rz=0.0, lean=.25):
    g = empty('spd', loc, None, (lean,0,rz)); w = teak('#8a6238'); st = simple('#4a4742', .38, .8, name='spst', bump=.3); cyl('h', (0,0,.28), (0,0,1.12), .017, w, g, 12, 0); cyl('t', (-.06,0,1.13), (.06,0,1.13), .016, w, g, 10, 0); V = [(x, .018*math.cos(x*16)-.02+.0*z, z) for z in np.linspace(.30, -.02, 7) for x in np.linspace(-.095, .095, 9)*1.0]; mesh('bl', V, [(i*9+j, i*9+j+1, (i+1)*9+j+1, (i+1)*9+j) for i in range(6) for j in range(8)], st, g, True).modifiers.new('s', 'SOLIDIFY').thickness = .004; cyl('sk', (0,0,.24), (0,0,.42), .022, st, g, 12, 0); return g

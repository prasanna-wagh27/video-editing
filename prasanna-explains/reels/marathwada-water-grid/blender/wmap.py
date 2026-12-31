"""Marathwada from space: real Sentinel-2 picture on real SRTM heights. 1 unit = 1 km, x east, y north, origin in the middle of the region. Heights exaggerated."""
from dam import *
import json
MP = ME_+'/map/'; GEO = json.load(open(MP+'geo.json')); GW, GH = GEO['W'], GEO['H']; CX_, CY_ = 278.0, 222.0; ZX = 16.0
_h = np.load(MP+'dem.npz')['h'].astype(np.float32)
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.ndimage import grey_closing
_h = np.clip(_h, 200, 1500); _c = grey_closing(_h, 17); _h = np.where(gaussian_filter(((_c-_h) > 26).astype(np.float32), 2) > .04, _c, _h); HZG = gaussian_filter(_h, 1.0)
def k2w(p): return np.array([p[0]-CX_, CY_-p[1]])
def mz(x, y): x, y = np.asarray(x, float), np.asarray(y, float); q = mz_(np.atleast_1d(x), np.atleast_1d(y)); return q if x.ndim else float(q[0])
def mz_(x, y): return (map_coordinates(HZG, [(CY_-np.asarray(y, float))/GH*(HZG.shape[0]-1), (np.asarray(x, float)+CX_)/GW*(HZG.shape[1]-1)], order=1, mode='nearest')-450)/1000*ZX
CT = {k: k2w(v) for k, v in GEO['city'].items()}; DM_ = {k: k2w(v) for k, v in GEO['dams'].items()}; DS_ = {k: k2w(v) for k, v in GEO['damsite'].items()}
NET = [('d:jaya','chh'),('d:jaya','jalna'),('d:jaya','d:maja'),('d:maja','beed'),('d:maja','parbhani'),('d:maja','d:manj'),('beed','d:manj'),('d:manj','latur'),('d:manj','dhara'),('dhara','d:ujani'),('dhara','d:terna'),('d:terna','latur'),('latur','d:manar'),('d:manar','nanded'),('nanded','parbhani'),('parbhani','hingoli'),('parbhani','jalna')]
def P2(k): return DS_[k[2:]] if k.startswith('d:') else CT[k]
def route(a, b, n=40, w=5.0):
    """gently winding schematic line between two places"""
    a, b = np.array(P2(a) if isinstance(a, str) else a, float), np.array(P2(b) if isinstance(b, str) else b, float); u = np.linspace(0, 1, n); d = b-a; L = np.hypot(*d); q = np.array([-d[1], d[0]])/L; s = nz(u*L+a[0], u*0+a[1], 60, 3, 3)*w*np.sin(PI*u); return a+u[:, None]*d+s[:, None]*q
def val(n, ks):
    v = n.add('Value')
    for t, x in ([(0, ks)] if np.isscalar(ks) else ks):
        v.outputs[0].default_value = x
        if not np.isscalar(ks): v.outputs[0].keyframe_insert('default_value', frame=F(t))
    return v.outputs[0]
def mkbg(wd): t = wd.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputWorld'); b = t.nodes.new('ShaderNodeBackground'); t.links.new(b.outputs[0], o.inputs[0]); return b
def mapset(out=.55, dry=0.0, wet=0.0, dist=None, ridge=0.0, gain=2.0, sun=(38, 300), resv=1.0, step=1):
    """dist = {'chh': [(t, 0..1)]...}; dry / wet = values or keys"""
    H_ = HZG[::step, ::step]; a = np.linspace(0, GW, H_.shape[1])-CX_; b = CY_-np.linspace(0, GH, H_.shape[0]); X, Y = np.meshgrid(a, b); Z = (H_-450)/1000*ZX; o = gridm('map', X, Y, Z, None); n = N('map'); g = n.add('TexCoord'); m = n.add('Mapping'); n.l.new(g.outputs['Object'], m.inputs[0]); m.inputs['Scale'].default_value = (1/GW, 1/GH, 1); m.inputs['Location'].default_value = (CX_/GW, 1-CY_/GH, 0); uv = m.outputs[0]
    c = n.tex(MP+'sat.jpg', uv).outputs[0]; A = n.add('SeparateColor'); n.l.new(n.tex(MP+'ida.png', uv, False).outputs[0], A.inputs[0]); B = n.add('SeparateColor'); n.l.new(n.tex(MP+'idb.png', uv, False).outputs[0], B.inputs[0])
    q = n.add('HueSaturation'); q.inputs['Saturation'].default_value = .92; q.inputs['Value'].default_value = gain; n.l.new(c, q.inputs['Color']); c = q.outputs[0]; reg = B.outputs[1]; w = n.noise(.02, 6, .65, n.coord('Object')); f = n.noise(.35, 6, .7, n.coord('Object'))
    dr = n.mix(n.ramp(n.math('ADD', n.math('MULTIPLY', w, .6), n.math('MULTIPLY', f, .4)), .40, .62), srgb('#a3825a'), srgb('#d3bc92')); c = n.mix(n.math('MULTIPLY', n.math('MULTIPLY', reg, val(n, dry)), .82), c, n.mix(.5, dr, c, 'OVERLAY'))
    s = n.add('SeparateXYZ'); n.l.new(g.outputs['Object'], s.inputs[0]); side = n.ramp(n.math('ADD', n.math('DIVIDE', n.math('SUBTRACT', s.outputs[0], n.math('MULTIPLY', s.outputs[1], .5)), 190.0), n.math('MULTIPLY', n.math('SUBTRACT', w, .5), .7)), .02, .22); c = n.mix(n.math('MULTIPLY', n.math('MULTIPLY', n.math('MULTIPLY', reg, side), val(n, wet)), .85), c, n.mix(n.ramp(f, .35, .65), srgb('#2f4a2c'), srgb('#64804c')))
    rv = n.math('MULTIPLY', n.ramp(B.outputs[2], .35, .6), resv); c = n.mix(rv, c, srgb('#1e6f9c')); em = srgb('#000000'); es = 0.0
    if dist:
        for k, sk, col in (('chh', A.outputs[0], '#e8941c'), ('beed', A.outputs[1], '#d9661f'), ('latur', A.outputs[2], '#2f9f8c'), ('dhara', B.outputs[0], '#8c6bd0')):
            if k in dist: v = n.math('MULTIPLY', n.ramp(sk, .4, .6), val(n, dist[k])); v2 = n.math('MULTIPLY', v, .66); c = n.mix(v2, c, srgb(col)); em = n.mix(v, em, srgb(col)); es = .20
    c = n.mix(n.math('MULTIPLY', n.math('SUBTRACT', 1.0, reg), out), c, srgb('#0a1118')); ex = n.math('DIVIDE', n.math('SUBTRACT', s.outputs[0], 0.0), 262.0); ey = n.math('DIVIDE', n.math('SUBTRACT', s.outputs[1], -8.0), 236.0); e = n.math('SQRT', n.math('ADD', n.math('POWER', n.math('ABSOLUTE', ex), 4.0), n.math('POWER', n.math('ABSOLUTE', ey), 4.0))); vg = n.ramp(e, .50, .86); c = n.mix(vg, c, srgb('#000000')); em = n.mix(vg, em, srgb('#0c1a2b')); es = n.math('ADD', es, n.math('MULTIPLY', vg, 1.0-es))
    n.p(Base_Color=c, Roughness=n.math('SUBTRACT', .92, n.math('MULTIPLY', rv, .62)), Specular_IOR_Level=.25, Emission_Color=em, Emission_Strength=es); n.bump(f, .25, .3); o.data.materials.clear(); o.data.materials.append(n.m)
    box('und', (30000,30000,.1), (0,0,-9), quiet(emis('#0c1a2b', 1.0)), None, 0); wd = D().worlds.new('w'); C.scene.world = wd; wd.use_nodes = True; bg = mkbg(wd); bg.inputs[0].default_value = srgb('#1a2836'); bg.inputs[1].default_value = 1.35
    l = D().lights.new('sun', 'SUN'); l.energy = 5.4; l.angle = .02; l.color = srgb('#fff0d8')[:3]; so = link(D().objects.new('sun', l)); se, sa = math.radians(sun[0]), math.radians(sun[1]); so.rotation_euler = Vector((math.sin(sa)*math.cos(se), math.cos(sa)*math.cos(se), math.sin(se))).to_track_quat('Z', 'Y').to_euler(); return o
def mline(P, r=.8, col=SKY, t=None, d=.8, es=2.6, lift=1.2, name='ml', rev=False):
    """glowing line laid on the relief; grows from t in d seconds"""
    P = np.asarray(P, float); P = P[::-1] if rev else P; z = np.maximum.reduce([mz(P[:, 0]+a, P[:, 1]+b) for a, b in ((0,0),(2,0),(-2,0),(0,2),(0,-2))])+lift; o = tube(name, [(x, y, float(q)) for (x, y), q in zip(P, z)], r, glow(col, es), None, 1, False); o.visible_shadow = False
    if t is not None: cu = o.data; [(setattr(cu, 'bevel_factor_end', v), cu.keyframe_insert('bevel_factor_end', frame=F(q))) for q, v in ((t, 0), (t+d, 1))]; vis(o, [(t-20, False), (t, True)])
    return np.stack([P[:, 0], P[:, 1], z], 1)
def pulses(P3, a, b, n=2, v=26, r=1.7, col='#e9fbff', ph=0.0, rev=None, show=None):
    """beads of water running along a map line"""
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P3, axis=0), axis=1))]); L = d[-1]; V, Fc = ico(2); m = glow(col, 5)
    for i in range(n):
        o = mesh('pls', (V*r).tolist(), Fc, m, None); o.visible_shadow = False; last = None; vis(o, [(a-20, False), (show, True)]) if show else None
        for k in range(0, int((b-a)*30)+4, 2):
            t = a+k/30; q = v*(t-a) if rev is None or t < rev else v*(2*rev-a-t); u = (q+(i+ph)*L/n) % L; o.location = [np.interp(u, d, P3[:, j]) for j in range(3)]; o.keyframe_insert('location', frame=F(t)); s = min(1, min(u, L-u)/(L*.1)); o.scale = (max(.01, s),)*3; o.keyframe_insert('scale', frame=F(t))
        linear(o)
def outline(t=None, col='#ffffff', r=.8, d=1.2, es=1.6): E = np.array(GEO['edge']); E = E[0] if E.ndim == 3 else E; P = np.array([k2w(p) for p in E]); return mline(P, r, col, t, d, es, 1.0, 'ol')
def dline(k, t, col, r=.7):
    G = GEO['dist'][k]; G = G if np.ndim(G[0][0]) else [G]; [mline(np.array([k2w(p) for p in np.array(g)[::3]]), r, col, t, .5, 2.2, 1.1, 'dl') for g in G if len(g) > 40]
NOSH = []
def tag(p, txt, w, z=22, t=None, col=AMBER, pitch=-.62, post=True, out=None, yaw=0, dx=0, size=1.0, tc=WHITE, edge=None):
    """glowing post on the map with a sign on top"""
    x, y = p; g = float(mz(x, y)); e = empty('tg', (x,y,g)); NOSH.append(e)
    if post: cyl('po', (0,0,0), (dx,0,z-1), .42, glow(col, 2.2), e, 8, 0); V, Fc = ico(2); mesh('bd', (V*1.9).tolist(), Fc, glow(col, 3), e); [setattr(o, 'visible_shadow', False) for o in e.children]
    s = sign([(txt, size, tc)], w, (dx,0,z+w*.12), yaw, edge or col, e, pitch=pitch)
    if t is not None: pop(e, t, s=1)
    if out is not None: gone(e, out)
    return e
def mcam(ks, lens=30): cam([(t, p, q) for t, p, q in ks], lens, 22); C.scene.camera.data.clip_end = 6000; C.scene['map'] = 1; [setattr(o, 'visible_shadow', False) for o in D().objects if o.name.startswith(('sb','se'))]

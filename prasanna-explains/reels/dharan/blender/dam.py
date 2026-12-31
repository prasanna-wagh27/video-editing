"""Dam set, real metres. River flows towards -y, dam axis along x at y = 0 (upstream face), river bed z about 0, crest z = 32 (about 105 ft), full lake level 29.
Section views: everything with x < 0 is removed; the camera looks along +x, lake on the left, river on the right."""
import sys, os; HB = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HB); sys.path.insert(1, HB+'/../../missing-link/blender'); sys.path.insert(1, HB+'/../../../kit')
import trees
from tunnels import *
from trees import grove, tree_real
from scipy.ndimage import map_coordinates
H_, FULL, TAIL = 32.0, 29.0, 1.6
UPD = []                                  # functions f(t) that move mesh points on every frame
def on_frame(f): UPD.append(f)
def _hook(sc, *_):
    t = T0[0]+(sc.frame_current-1)/30
    for f in UPD: f(t)
def hook():
    bpy.app.handlers.frame_change_pre.clear()
    if UPD: bpy.app.handlers.frame_change_pre.append(_hook)
def setco(o, V): o.data.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); o.data.update()
def lin(n):
    for fc in fcurves(n.t):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
# ------------------------------------------------------------------ ground
VER = 8
def cxl(y): y = np.asarray(y, float); return 46*np.sin(y/330)*np.clip((np.abs(y)-110)/260, 0, 1)
def dh(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); up = np.clip((y-50)/420, 0, 1); dn = np.clip((-y-120)/420, 0, 1); d = np.abs(x-cxl(y)+nz(x, y, 120, 4, 2)*22*np.clip((np.abs(y)-70)/90, 0, 1))/(1+1.5*up+1.1*dn)
    h = np.interp(d, [0, 22, 34, 44, 66, 104, 150, 230, 330, 420, 700, 1300], [-1.9, -1.2, .4, 3.4, 14, 37, 50, 66, 104, 126, 176, 205]); far = np.clip((d-120)/200, 0, 1)
    h = h+nz(x, y, 300, 5, 5)*34*far+nz(x, y, 75, 5, 6)*5.5*np.clip((d-40)/60, 0, 1)+nz(x, y, 1000, 4, 9)*70*np.clip((d-300)/500, 0, 1)
    st = 27.0; q = (h+nz(x, y, 110, 4, 9)*7)/st; f = q-np.floor(q); s = (np.floor(q)+np.where(f < .62, f*.45, .279+(f-.62)*1.897))*st; k = np.clip((h-60)/40, 0, 1)*.8; h = h*(1-k)+s*k
    return h+nz(x, y, 17, 4, 11)*1.1*np.clip((d-26)/20, .12, 1)+nz(x, y, 5, 3, 12)*.30
def bare(y0=1.0): return y0
def landm(level=31.0, lush=1.0, wet=0.0):
    """river pebbles low down, bare washed soil under the lake line, muted grass above, basalt on steep faces"""
    def f():
        n = N('land'); g = n.add('NewGeometry'); s = n.add('SeparateXYZ'); n.l.new(g.outputs['Normal'], s.inputs[0]); p = n.add('SeparateXYZ'); n.l.new(g.outputs['Position'], p.inputs[0]); o = n.coord('Object'); a, b, c_ = n.noise(.030, 7, .68, o), n.noise(.011, 6, .62, o), n.noise(.24, 5, .7, o)
        g1, _, gh = scan(n, 'leafy_grass', 9, '#d2d49a', .8, None, .80, 1.55); g2, _, _ = scan(n, 'sparse_grass', 15, '#d9cfa4', .9, None, .75, 1.85, False); g3, _, _ = scan(n, 'dirt_aerial_02', 33, '#cbab8a', .9, None, .7, 1.2, False); G = n.mix(n.ramp(a, .48, .74), g1, g2); G = n.mix(n.math('MULTIPLY', n.ramp(b, .50, .66), .85/lush), G, g3); G = n.mix(n.math('MULTIPLY', n.ramp(c_, .5, .75), .25), G, srgb('#4c5a2c'))
        r1, _, rh = scan(n, 'cliff_side', 34, '#d8bda2', .8, None, .6, 1.05); r2, _, _ = scan(n, 'rock_face_03', 19, '#b3a598', .8, None, .6, 1.05, False); R = n.mix(n.ramp(n.noise(.05, 5, .65, n.coord('Object', (.5,.5,3))), .42, .60), r1, r2); R = n.mix(n.math('MULTIPLY', n.ramp(n.noise(.08, 5, .7, n.coord('Object', (1,1,.12))), .5, .72), .4), R, srgb('#40372f'))
        s1, _, sh = scan(n, 'aerial_rocks_02', 13, '#c6b8a6', .85, None, .5, 1.25); s2, _, _ = scan(n, 'aerial_beach_01', 25, '#c2b195', .9, None, .5, 1.25, False); S = n.mix(n.ramp(a, .42, .58), s1, s2); w1, _, _ = scan(n, 'brown_mud_03', 12, '#c9a98a', .9, None, .7, 1.75); W = n.mix(n.ramp(c_, .35, .7), w1, s2)
        band = n.math('FRACT', n.math('MULTIPLY', n.math('ADD', p.outputs[2], n.math('MULTIPLY', a, 2.0)), .55)); W = n.mix(n.math('MULTIPLY', n.ramp(band, .55, .95), .28), W, srgb('#7a6048'))
        z = n.math('ADD', p.outputs[2], n.math('MULTIPLY', n.math('SUBTRACT', a, .5), 5.0)); ups = n.math('GREATER_THAN', p.outputs[1], 1.0); lake = n.math('MULTIPLY', ups, n.math('SUBTRACT', 1.0, n.ramp(n.math('DIVIDE', z, 60.0), (level-1)/60, (level+1.6)/60)))
        k = n.math('ADD', s.outputs[2], n.math('MULTIPLY', n.math('SUBTRACT', a, .5), .30)); k = n.ramp(k, .62, .77); c = n.mix(n.ramp(n.math('DIVIDE', z, 30.0), .10, .24), S, G); c = n.mix(lake, c, W); c = n.mix(k, R, c); dmp = n.math('SUBTRACT', 1.0, n.ramp(n.math('DIVIDE', n.math('ADD', p.outputs[2], 3.0), 10.0), .45, .58)); c = n.mix(n.math('MULTIPLY', dmp, .6), c, srgb('#2a241d'))
        n.p(Base_Color=c, Roughness=n.math('SUBTRACT', .93-.4*wet, n.math('MULTIPLY', dmp, .45)), Specular_IOR_Level=.3); n.bump(n.mix(k, rh, n.mix(n.ramp(n.math('DIVIDE', z, 30.0), .10, .24), sh, gh)), .9, .6); return n.m
    return pmat(('land', level, lush, wet), f)
def ground(cut=False, level=31.0, trees=1.0, hole=None, seed=3, lush=2.4, wet=0.0, leaf=('#4a6326','#9aab52'), clear=None, pit=None, rx=250, y0=-460, y1=520):
    """near mesh 1.8 m, far mesh 15 m. cut = only x > 0. hole(x, y, t) -> depth taken away on every frame"""
    f = 1.8; a = np.arange(0 if cut else -rx+(rx % f), rx+.1, f); b = np.arange(y0, y1+.1, f); X, Y = np.meshgrid(a, b); Z, = cached(('gA', VER, cut, f, rx, y0, y1), lambda: [dh(X, Y).astype(np.float32)]); Z = np.where((np.abs(X) < HW+1.6)&(Y < -16)&(Y > pit), np.minimum(Z, -3.2), Z) if pit else Z; m = landm(level, lush, wet); o = gridm('near', X, Y, Z, m)
    if hole:
        i = np.nonzero((np.abs(X) < 60).ravel()&(Y > -120).ravel()&(Y < 10).ravel())[0]; V = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32); xi, yi = X.ravel()[i], Y.ravel()[i]; z0 = V[i, 2].copy()
        def up(t): V[i, 2] = z0-hole(xi, yi, t); setco(o, V)
        on_frame(up)
    q = 15.0; a = np.arange(-2700, 2701, q); a = a[a >= 0] if cut else a; b = np.arange(-2400, 3301, q); X2, Y2 = np.meshgrid(a, b); Z2, = cached(('gB', VER, cut, q), lambda: [dh(X2, Y2).astype(np.float32)]); cx, cy = (X2[:-1,:-1]+X2[1:,1:])/2, (Y2[:-1,:-1]+Y2[1:,1:])/2; gridm('far', X2, Y2, Z2-1.2, m, ~((np.abs(cx) < rx-q)&(cy > y0+q)&(cy < y1-q)))
    if trees:
        low = level < 10
        def pts():
            r = np.random.default_rng(seed); n = 260000; x = r.normal(0, 1, n)*430; y = r.uniform(-900, 1500, n); h = dh(x, y); e = 3.0; sl = np.hypot(dh(x+e, y)-dh(x-e, y), dh(x, y+e)-dh(x, y-e))/(2*e); den = nz(x, y, 95, 5, 21)*.9+.50; ok = (sl < .95)&(r.uniform(0, 1, n) < den)&np.where((y > 0)&(not low), h > 32.5, h > 5.5)&~((np.abs(x) < 125)&(y < 16)&(y > -62)); return np.stack([x, y, h-.25], 1)[ok].astype(np.float32), np.clip(r.lognormal(-.12, .30, ok.sum()), .35, 1.7).astype(np.float32)
        P, S = cached(('pts', VER, seed, low), pts); k = np.random.default_rng(1).uniform(0, 1, len(P)) < trees
        if cut: k &= P[:, 0] > 4
        if clear is not None: k &= ~clear(P[:, 0], P[:, 1])
        P, S = P[k], S[k]; near = np.hypot(P[:, 0], P[:, 1]+20) < 330; grove(P[near], S[near], 'grN', 5, 15000, 2, *leaf); grove(P[~near], S[~near], 'grF', 4, 3800, 3, *leaf, ls=1.0)
        r = np.random.default_rng(9); n = 30000; x, y = r.uniform(-210, 210, n), r.uniform(-330, 210, n); h = dh(x, y); k = np.where((y > 0)&(not low), h > 31.5, h > 2.6)&(nz(x, y, 40, 4, 31)+.25 > r.uniform(0, .8, n))&~((np.abs(x) < 122)&(y < 14)&(y > -50))
        if cut: k &= x > 2
        if clear is not None: k &= ~clear(x, y)
        grove(np.stack([x, y, h-.15], 1)[k], r.uniform(.10, .30, k.sum()), 'shr', 3, 2600, 5, '#5a6a2c', '#a9ac5e', ls=1.35)
    return o
def rocks(n=900, seed=4, cut=False, y=(-330, -38), big=1.0, x=(-46, 46)):
    r = np.random.default_rng(seed); yy = r.uniform(*y, n); xx = cxl(yy)+r.uniform(*x, n); h = dh(xx, yy); s = np.clip(r.lognormal(-.6, .6, n), .2, 3.2)*big; k = (h < 6)&((xx > 1.5) if cut else True); boulders(np.stack([xx, yy, h+s*.12], 1)[k], s[k], pbrm('rock_face_03', 3.2, '#a79c8f', .85, .9, .12, .5, 1.15, None, True, .0), seed)
# ------------------------------------------------------------------ water
from importlib import util as _u
def _wave():
    def f():
        q = np.random.default_rng(3); n = 512; f_ = np.fft.fftfreq(n, 1/n); kx, ky = np.meshgrid(f_, f_); k = np.hypot(kx, ky)+1e-6; P = np.exp(-(9/k)**2)/k**3.0*(.2+.8*np.abs((kx*.85+ky*.5)/k)**2)*np.exp(-(k/170)**2); P[0, 0] = 0; h = np.fft.ifft2(np.sqrt(P)*(q.normal(size=(n, n))+1j*q.normal(size=(n, n)))).real; return [(h/h.std()).astype(np.float32)]
    return cached(('wv', 2), f)[0]
def wpng():
    p = f'{CACHE}/dwave.png'
    if not os.path.exists(p): import cv2; h = np.clip(.5+_wave()*.13, 0, 1); cv2.imwrite(p+'.%d.png' % os.getpid(), (h*65535).astype(np.uint16)); os.replace(p+'.%d.png' % os.getpid(), p)
    return p
def waterm(t, c='#1d5560', c2='#3f7f78', chop=1.0, rough=.05, flow=(.6,.3), foam=0.0, key=0):
    n = N('wtr'); a0, b0 = t
    def layer(tile, v, rot):
        tc = n.add('NewGeometry'); m = n.add('Mapping'); n.l.new(tc.outputs['Position'], m.inputs[0]); m.inputs['Scale'].default_value = (1/tile,)*3; m.inputs['Rotation'].default_value = (0,0,rot); ca, sa = math.cos(rot), math.sin(rot); vv = (v[0]*ca-v[1]*sa, v[0]*sa+v[1]*ca)
        for tt in (a0-10, b0+10): m.inputs['Location'].default_value = (-vv[0]*(tt-a0)/tile, -vv[1]*(tt-a0)/tile, 0); m.inputs['Location'].keyframe_insert('default_value', frame=F(tt))
        return n.tex(wpng(), m.outputs[0], False).outputs[0]
    A = layer(74, flow, .2); B = layer(27, (flow[0]*1.3+.3, flow[1]*1.3-.2), 1.1); D_ = layer(7.5, (flow[0]+.5, flow[1]+.4), 2.3); lin(n); cd = n.add('CameraData').outputs['View Distance']; near = lambda L: n.math('EXPONENT', n.math('DIVIDE', cd, -L)); h = n.math('ADD', n.math('MULTIPLY', A, 1.1), n.math('ADD', n.math('MULTIPLY', B, .55), n.math('MULTIPLY', n.math('MULTIPLY', D_, .20), near(170))))
    sil = n.noise(.006, 5, .6, n.coord('Object', (1,.45,1))); gust = n.noise(.010, 4, .6, n.coord('Object', (1.6,1,1))); col = n.mix(n.ramp(sil, .32, .72), srgb(c), srgb(c2)); ro = n.math('ADD', rough, n.math('MULTIPLY', gust, .10))
    if foam: fm_ = n.ramp(n.math('ADD', n.math('MULTIPLY', B, .6), n.math('MULTIPLY', D_, .5)), .62-.10*foam, .80-.10*foam); col = n.mix(fm_, col, srgb('#e6ebe8')); ro = n.math('ADD', ro, n.math('MULTIPLY', fm_, .5))
    n.p(Base_Color=col, Roughness=ro, Specular_IOR_Level=.5); bp = n.bump(h, 1.0, 1.0); n.set(bp.node.inputs['Strength'], n.math('ADD', .16*chop, n.math('MULTIPLY', near(420), .42*chop))); return n.m
_NS = {}
def quad(x0, x1, y0, y1, z, m, name='wq'): return mesh(name, [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)], [(0,1,2,3)], m, None, False)
def lake(t, z=FULL, z1=None, tz=None, cut=False, m=None, y0=0.0, **k):
    """surface of the lake; z1, tz = level animation [(t, z)]"""
    o = quad(0 if cut else -1500, 1500, y0, 3000, 0, m or waterm(t, **k), 'lake'); o.location.z = z
    if tz: keys(o, 'location', [(a, (0,0,b)) for a, b in tz], True)
    return o
def river(t, cut=False, z=TAIL, up=True, y1=None, m=None, **k):
    k = dict(dict(c='#2c5a5a', c2='#557a68', flow=(0,-2.6), chop=.8), **k); return quad(0 if cut else -700, 700, -1800, (900 if up else -.5) if y1 is None else y1, z, m or waterm(t, **k), 'river')
def _wsm():
    from scipy.ndimage import gaussian_filter as g
    w = g(_wave(), 9.0, mode='wrap'); return [(w/w.std()).astype(np.float32)]
def nsamp(u, v, tile): w = cached(('wvs', 4), _wsm)[0] if 'w' not in _NS else _NS['w']; _NS['w'] = w; n = w.shape[0]; return map_coordinates(w, [(v/tile*n) % n, (u/tile*n) % n], order=1, mode='grid-wrap')
def foamm(t, v=0.0, op=1.0, tint='#eef3f2', c='#7fa3a2', key=0, vf=None, stretch=5.0, edge=True, body=.62):
    """falling or churning white water. uv in metres: u across, v along the flow; v = speed. vf = [(t, metres)] position of the water front"""
    n = N('white'); uv = n.coord('UV'); s = n.add('SeparateXYZ'); n.l.new(uv, s.inputs[0]); m = n.add('Mapping'); n.l.new(uv, m.inputs[0]); m.inputs['Scale'].default_value = (1, 1/stretch, 1)
    for tt in (t[0]-2, t[1]+2): m.inputs['Location'].default_value = (0, -v*(tt-t[0])/stretch, .35*(tt-t[0])); m.inputs['Location'].keyframe_insert('default_value', frame=F(tt))
    a = n.noise(.42, 6, .70, m.outputs[0]); b = n.noise(1.9, 5, .72, m.outputs[0]); d = n.math('ADD', n.math('MULTIPLY', a, .62), n.math('MULTIPLY', b, .38)); fi = n.noise(6.5, 4, .75, m.outputs[0]); d2 = n.math('ADD', n.math('MULTIPLY', d, .80), n.math('MULTIPLY', fi, .20)); w = n.ramp(d2, .64-body*.42, .78-body*.34); at = n.add('Attribute', attribute_name='al'); al = n.math('MULTIPLY', at.outputs[2], op)
    if edge: al = n.math('MULTIPLY', al, n.ramp(n.math('ADD', d, n.math('SUBTRACT', at.outputs[2], .62)), .30, .46))
    if vf:
        q = n.add('Value')
        for tt, x in vf: q.outputs[0].default_value = x; q.outputs[0].keyframe_insert('default_value', frame=F(tt))
        al = n.math('MULTIPLY', al, n.ramp(n.math('ADD', .5, n.math('MULTIPLY', .16, n.math('SUBTRACT', n.math('ADD', q.outputs[0], 5.0), n.math('ADD', s.outputs[1], n.math('ADD', n.math('MULTIPLY', a, 6.0), n.math('MULTIPLY', d2, 7.0)))))), .45, .75))
    lin(n); n.p(Base_Color=n.mix(w, srgb(c), srgb(tint)), Roughness=n.math('ADD', .18, n.math('MULTIPLY', w, .55)), Specular_IOR_Level=.4, Alpha=al, Subsurface_Weight=0.0); n.bump(d2, 1.0, .9); return n.m
def sheet(path, x0, x1, t, v=17.0, th=.45, m=None, amp=.22, nx=None, fan=0.0, alpha=None, vf=None, seed=0, ds=.7, **k):
    """water running down the polyline path [(y, z)] between x0 and x1; the surface really moves"""
    P = np.array(path, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = d[-1]; ns = int(L/ds)+1; s = np.linspace(0, L, ns); y, z = np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1]); T_ = np.gradient(np.stack([y, z], 1), axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); ny, nz_ = T_[:, 1], -T_[:, 0]; sg = np.where(nz_ < 0, -1, 1); ny, nz_ = ny*sg, nz_*sg; nx = nx or max(8, int((x1-x0)/.8)); u = np.linspace(x0, x1, nx)
    U, S = np.meshgrid(u, s); Yb, Zb = np.repeat(y[:, None], nx, 1), np.repeat(z[:, None], nx, 1); X = (x0+x1)/2+(U-(x0+x1)/2)*(1+fan*S/L); e = np.minimum(U-x0, x1-U)/max(1.0, (x1-x0)*.05); al = np.clip(e, 0, 1) if alpha is None else alpha(U, S, L); me = m or foamm(t, v, vf=vf, **k); o = gridm('sheet', X, Yb, Zb, me); lay = o.data.uv_layers.new(); li = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', li); lay.data.foreach_set('uv', np.stack([U.ravel()[li], S.ravel()[li]], 1).astype(np.float32).ravel()); o['uvok'] = 1; at = o.data.attributes.new('al', 'FLOAT', 'POINT'); at.data.foreach_set('value', al.astype(np.float32).ravel()); gr = np.clip(S/6, .15, 1)
    def up(q): h = th+amp*gr*(nsamp(U*1.0+seed*7, (S-v*(q-t[0]))*.42, 24)+.5*nsamp(U*1.3+seed*3, (S-v*1.05*(q-t[0]))*.6, 11)); h = h if vf is None else h*np.clip((np.interp(q, *zip(*vf))+.5-S)/7, .05, 1); h = np.maximum(h, .03); setco(o, np.stack([X, Yb+ny[:, None]*h, Zb+nz_[:, None]*h], -1))
    if vf: o.visible_shadow = False   # a thin front must not throw a black gap on the concrete
    on_frame(up); up(t[0]); return o
def churn(x0, x1, y0, y1, z, t, amp=.6, fade=(.25, .6), v=5.0, d=.9, body=.55, op=1.0, grow=None, prof=None, solid=False, **k):
    """boiling foam where water lands: strongest at y1 (the dam side), calm at y0"""
    nx, ny = int((x1-x0)/d)+2, int((y1-y0)/d)+2; X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y1, y0, ny)); S = y1-Y; q_ = S/(y1-y0); a = np.clip(1.0-np.clip((q_-fade[0])/(1.0001-fade[0]), 0, 1)**fade[1], 0, 1)*np.clip((x1-X if solid else np.minimum(X-x0, x1-X))/((x1-x0)*.08+.1), 0, 1); m = foamm(t, v, stretch=1.7, body=body, op=op, **k); Fc = np.arange(nx*ny).reshape(ny, nx); o = gridm('churn', X, Y, X*0+z, m); lay = o.data.uv_layers.new(); li = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', li); lay.data.foreach_set('uv', np.stack([X.ravel()[li], S.ravel()[li]], 1).astype(np.float32).ravel()); o['uvok'] = 1; at = o.data.attributes.new('al', 'FLOAT', 'POINT'); at.data.foreach_set('value', a.astype(np.float32).ravel()); e = a**.8
    def up(q): g = 1 if grow is None else grow(q); w = .8*nsamp(X+2*(q-t[0]), S-v*(q-t[0]), 46)+.35*nsamp(X*1.2-2*(q-t[0]), S-v*1.4*(q-t[0]), 21); setco(o, np.stack([X, Y, z+.08+g*((0 if prof is None else prof(S))+min(amp, 1.0)*.55*e*np.maximum(w+.6, -.1))], -1))
    o['v'] = v
    on_frame(up); up(t[0]); return o
def mist(x, y, z, t, n=26, size=(7, 15), op=.42, col='#e9eff0', v=(0,-2.2,3.6), seed=2, life=2.6):
    """spray cloud, endlessly refilled"""
    q = np.random.default_rng(seed)
    for i in range(n): p = (q.uniform(*x), q.uniform(*y), q.uniform(*z)); s = t[0]-q.uniform(0, life); smoke_loop(p, s, t[1], life, col, op, size, v, seed*100+i)
    C.scene['fc'] = 1
def smoke_loop(p, s, t1, life, col, op, size, v, seed):
    k = 0
    while s < t1: smoke([p], s, s+life, col, op, size, v, 1.7, seed+k*997, (.25, .45)); s += life; k += 1
def chop_drops(p, v, t, n=300, s=.10, seed=1, g=9.8, life=1.2, sp=(2,2,2), spread=(1,1,.2), col='#f2f7f7', rock=None):
    """flying drops (or stones), all in one mesh, moved every frame"""
    r = np.random.default_rng(seed); p0 = np.array(p)+r.normal(0, 1, (n, 3))*spread; v0 = np.array(v)+r.normal(0, 1, (n, 3))*sp; ph = r.uniform(0, life, n); sz = s*r.lognormal(-.2, .5, n); Vb, Fb = ico(1) if rock is None else ico(1, .30, 4, (1.2,1,.75)); sz = sz*(.42 if rock is None else 1.0); m = rock or simple(col, .25, name='drp', emit=col, es=.10); o = merged('drops', Vb, Fb, TRS(p0, sz), m); o.visible_shadow = False
    def up(q): u = (q-t[0]+ph) % life; c = p0+v0*u[:, None]+np.array([0,0,-g/2])*u[:, None]**2; k = sz*np.minimum(1, u*8)*np.clip((life-u)*5, 0, 1); setco(o, (c[:, None]+Vb[None]*k[:, None, None]).reshape(-1, 3))
    on_frame(up); up(t[0]); return o
# ------------------------------------------------------------------ concrete
def damc(c='#c9c5ba', stain=1.0, wetz=None):
    """mass concrete of a dam: 2 m pours, 15 m blocks, rain streaks, lime, moss near the foot, patches"""
    def f():
        n = N('damc'); cc, r, h = scan(n, 'concrete_wall_006', 9, None, 1, None, .30, 1.70); c2, _, h2 = scan(n, 'concrete_wall_008', 13, None, 1, None, .35, 1.35, False); a = n.noise(.10, 6, .66, n.coord('Object')); cc = n.mix(n.math('MULTIPLY', n.ramp(a, .42, .62), .5), cc, c2); cc = n.mix(1.0, cc, srgb(c), 'MULTIPLY'); s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); u = n.math('ADD', n.math('DIVIDE', s.outputs[0], 15.0), 40.5); v = n.math('ADD', n.math('DIVIDE', s.outputs[2], 2.0), 40.0); cb = n.add('CombineXYZ'); n.set(cb.inputs[0], n.math('FLOOR', u)); n.set(cb.inputs[1], n.math('FLOOR', v)); wn = n.add('TexWhiteNoise'); n.l.new(cb.outputs[0], wn.inputs['Vector']); cc = n.mix(n.math('MULTIPLY', wn.outputs[0], .26), cc, srgb('#8f887b'))
        st = n.noise(1.0, 6, .68, n.coord('Object', (.75,.12,.028))); st2 = n.noise(1.0, 5, .7, n.coord('Object', (1.9,.2,.05))); cc = n.mix(n.math('MULTIPLY', n.ramp(st, .47, .68), .62*stain), cc, srgb('#4b463d')); cc = n.mix(n.math('MULTIPLY', n.ramp(st2, .60, .72), .45*stain), cc, srgb('#e9e6dc'))
        mo = n.math('MULTIPLY', n.math('SUBTRACT', 1.0, n.ramp(n.math('DIVIDE', n.math('ADD', s.outputs[2], n.math('MULTIPLY', a, 10.0)), 30.0), .16, .60)), n.ramp(n.noise(.35, 6, .72, n.coord('Object')), .42, .62)); cc = n.mix(n.math('MULTIPLY', mo, .60*stain), cc, srgb('#56602f')); ju = n.math('LESS_THAN', n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', u), .5)), .0035); jv = n.math('LESS_THAN', n.math('FRACT', v), .045); cc = n.mix(n.math('MULTIPLY', jv, .38), cc, srgb('#4f4a41')); cc = n.mix(n.math('MULTIPLY', ju, .7), cc, srgb('#35322c'))
        ro = n.math('SUBTRACT', .88, n.math('MULTIPLY', n.ramp(st, .47, .68), .18)); n.p(Base_Color=cc, Roughness=ro); n.bump(n.math('ADD', n.math('ADD', h, h2), n.math('MULTIPLY', jv, -.5)), .45, .06); return n.m
    return pmat(('damc', c, stain), f)
def cutm(c='#d8d2c4'):
    """fresh cut face through mass concrete: stones in cement"""
    def f(): n = N('cutc'); cc, _, h = scan(n, 'rough_concrete', 6, None, 1, None, .3, 1.7); vo = n.add('TexVoronoi'); vo.inputs['Scale'].default_value = 1.5; n.set(vo.inputs['Vector'], n.coord('Object')); st = n.math('LESS_THAN', vo.outputs[0], .30); cc = n.mix(1.0, cc, srgb(c), 'MULTIPLY'); cc = n.mix(n.math('MULTIPLY', st, .30), cc, n.mix(.5, srgb('#8b7f70'), vo.outputs[1])); s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); jv = n.math('LESS_THAN', n.math('FRACT', n.math('ADD', n.math('DIVIDE', s.outputs[2], 2.0), 40.0)), .03); cc = n.mix(n.math('MULTIPLY', jv, .4), cc, srgb('#5a5348')); n.p(Base_Color=cc, Roughness=.85); n.bump(h, .4, .05); return n.m
    return pmat(('cutc', c), f)
def ext(name, pts, x0, x1, m, parent=None, capm=None, bevel=0, smooth=30):
    """closed profile [(y, z)] extruded along x; capm = material of the face at x0"""
    n = len(pts); V = [(x0, y, z) for y, z in pts]+[(x1, y, z) for y, z in pts]; Fc = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n)), tuple(range(2*n-1, n-1, -1))]; o = mesh(name, V, Fc, m, parent, True, bevel, 2, angle=smooth)
    if capm: o.data.materials.append(capm); o.data.polygons[n].material_index = 1
    return o
THIN = [(0,-7),(0,H_),(-3.0,H_),(-3.0,-7)]
GRAV = [(0,-7),(0,H_),(-7,H_),(-7,26.5),(-8.2,24.2),(-29.5,-3.0),(-29.5,-7)]
OG = [(-1.0,20.9),(-2.4,21.7),(-4,22),(-6,21.75),(-8.2,20.8),(-10.6,18.9),(-13.2,16.2),(-22.4,4.6),(-24.6,2.3),(-27.2,.7),(-30.2,-.35),(-33.5,-.8)]
SPIL = [(0,-7),(0,19.6)]+OG+[(-33.5,-7)]
BX = 13.2; BAYS = [-26.4,-13.2,0,13.2,26.4]; HW = 34.1                    # bay pitch, bay centres, half width of the spillway
def parapets(x0, x1, y0=-6.8, y1=-.2, parent=None, lamps=True, z=H_):
    c = concrete('#d6d2c6', 4, 1.25); [box('pp', (x1-x0,.35,1.15), ((x0+x1)/2,y,z+.57), c, parent, .05) for y in (y0+.18, y1-.18)]; box('rd', (x1-x0,y1-y0-.8,.10), ((x0+x1)/2,(y0+y1)/2,z+.04), asphaltm(4, .85), parent, 0)
    if lamps:
        m = simple('#9aa1a6', .4, .8, name='pole')
        for x in np.arange(math.ceil(x0/14)*14+2, x1-1, 14): cyl('lp', (x,y0+.2,z+1), (x,y0+.2,z+6.4), .08, m, parent, 8, 0); tube('la', [(x,y0+.2,z+6.3),(x,y0+.9,z+6.7),(x,y0+1.9,z+6.75)], .05, m, parent, 1); box('lh', (.3,.8,.1), (x,y0+2.1,z+6.74), m, parent, 0)
def thin(x0=-112, x1=112, parent=None, m=None, cut=False): return ext('thin', THIN, x0, x1, m or damc('#d2cec4', .55), parent, cutm() if cut else None, .06)
def gravity(x0=-112, x1=112, parent=None, cut=False, lamps=True, top=True, hole=None):
    e = parent or empty('grav', (0,0,0)); ext('gr', GRAV, x0, x1, damc(), e, cutm() if cut else None)
    if top: parapets(x0, x1, parent=e, lamps=lamps)
    return e
def gate_m():
    def f(): n = N('gate'); c0, r, h = scan(n, 'blue_metal_plate', 4, None, 1, None, .0, 1.9); c = n.mix(.4, srgb('#c23a22'), n.mix(1.0, srgb('#d9502f'), c0, 'MULTIPLY')); st = n.noise(1.0, 6, .7, n.coord('Object', (2.2,.4,.12))); ru, _, _ = scan(n, 'rust_coarse_01', 4, '#a5735a', .8, None, .7, 1.0); c = n.mix(n.math('MULTIPLY', n.ramp(st, .52, .70), .6), c, ru); n.p(Base_Color=c, Roughness=.5, Coat_Weight=.15); n.bump(h, .2, .02); return n.m
    return pmat(('gate',), f)
GO = (-13.0, 25.6); GR_ = 9.7
def gate(x, parent=None, w=10.9, rot=0.0):
    """radial gate: curved skin plate, ribs, arms, trunnion. rotation about x opens it"""
    e = empty('gate', (x,GO[0],GO[1]), parent); m = gate_m(); a0, a1 = math.radians(-22.0), math.radians(33.0); A = np.linspace(a0, a1, 14); P = [(GR_*math.cos(a), GR_*math.sin(a)) for a in A]+[((GR_-.22)*math.cos(a), (GR_-.22)*math.sin(a)) for a in A[::-1]]; ext('sk', P, -w/2, w/2, m, e)
    for a in np.linspace(a0+.05, a1-.05, 6): box('rb', (w,.35,.16), (0,(GR_-.42)*math.cos(a),(GR_-.42)*math.sin(a)), m, e, .01, (a,0,0))
    for s in (-1, 1): [cyl('am', (s*w*.40,.2,0), (s*w*.36,(GR_-.5)*math.cos(a),(GR_-.5)*math.sin(a)), .24, m, e, 8, 0) for a in (a0*.75, a1*.7)]; cyl('tr', (s*w*.34,0,0), (s*w*.5,0,0), .5, simple('#4a4f54', .4, .8, name='trn'), e, 16, .02)
    e.rotation_euler[0] = rot; return e
def pier_sp(x, parent=None, w=2.3):
    """pier with a rounded nose towards the lake"""
    m = damc(); pts = [(2.2,-7),(2.2,H_-.9),(-15.5,H_-.9),(-15.5,28.5),(-19.5,12),(-21,-7)]; n_ = 9; V, Fc = [], []; ys = [(2.2+w/2*math.cos(a), w/2*math.sin(a)) for a in np.linspace(-PI/2, PI/2, n_)]
    ext('ps', pts, x-w/2, x+w/2, m, parent, None, .10); V = [(x+q, y, z) for z in (-7, H_-.9) for y, q in ys]; Fc = [(i, i+1, n_+i+1, n_+i) for i in range(n_-1)]+[tuple(range(n_)), tuple(range(2*n_-1, n_-1, -1))]; mesh('pn', V, Fc, m, parent, True, angle=50)
def spillway(x0=-112, x1=112, parent=None, gates=0.0, basin=False, blocks=True, lamps=True, wallsz=None, bridge_=True, cut=False, gs=None):
    """gravity dam with five gated bays. returns empty, gate list. cut: only the half x > 0, sliced through the middle bay"""
    e = parent or empty('sp', (0,0,0)); m = damc(); cm = cutm() if cut else None; xs = 0 if cut else -HW; G = []
    if not cut: ext('gl', GRAV, x0, -HW, m, e); parapets(x0, -HW, parent=e, lamps=lamps)
    ext('grr', GRAV, HW, x1, m, e); parapets(HW, x1, parent=e, lamps=lamps); ext('sp', SPIL, xs, HW, m, e, cm)
    for i in range(6):
        x = -33+i*13.2
        if not cut or x > 0: pier_sp(x, e)
    if bridge_: box('bd', (HW-xs,7.6,.9), ((HW+xs)/2,-3.6,H_-.45), concrete('#cbc7bb', 5, 1.2), e, .05); parapets(xs, HW, parent=e, lamps=lamps)
    for i, x in enumerate(BAYS):
        if cut and x < -.1: continue
        if gs is None or i in gs: G.append(gate(x, e, rot=gates)) if not (cut and x < .1) else G.append(gate(2.75, e, 5.4, gates))
        cb = concrete('#bfbab0', 3, 1.2); hx = x if not (cut and x < .1) else 2.7; box('ho', (3.6,2.6,2.6), (hx,-13.6,H_+.4), cb, e, .05); box('hr', (4.1,3.1,.25), (hx,-13.6,H_+1.8), simple('#6f7a80', .5, .5, name='roof'), e, .02); box('hb', (13.2 if not (cut and x < .1) else 6.6,2.6,.8), (x if not (cut and x < .1) else 3.3,-13.6,H_-1.3), cb, e, .04)
    W = wallsz or (8.0 if basin else 5.0); L = -78 if basin else -36
    for s in ((1,) if cut else (-1, 1)): ext('tw', [(-14,-7),(-14,20.5),(-19,14.2),(-25,W+.4),(-31,W),(L,W),(L,-7)], s*(HW+1.1)-1.1, s*(HW+1.1)+1.1, m, e, None, .08)
    if basin: basin_(e, xs, blocks, cm)
    return e, G
def basin_(e, xs, blocks=True, cm=None, only=None):
    ext('bf', [(-33.4,-7),(-33.4,-.8),(-74,-.8),(-74,.2),(-76.5,2.4),(-79,2.4),(-79,-7)], xs, HW, damc('#cfcabd', .8), e, cm)
    if blocks: return [bl(x, y, e) for x, y in BLK if x > xs]
BLK = [(x, -36.0) for x in np.arange(-31, 32, 4.45)]+[(x, -50.0) for x in np.arange(-29.4, 30, 4.9)]+[(x, -60.0) for x in np.arange(-31.8, 32, 4.9)]
def bl(x, y, e=None):
    m = damc('#d6d1c4', .6); big = y < -40
    return ext('blk', [(0,-1.2),(0,2.7),(-.9,2.7),(-3.4,-1.2)] if big else [(1.0,-1.2),(-2.6,1.0),(-2.6,-1.2)], x-1.25, x+1.25, m, empty('bl', (0,y,0), e), None, .10)
def path(gap=True):
    """water line over the spillway, from the gate sill down to the basin"""
    return [(-3.4,22.0)]+OG[3:]
# ------------------------------------------------------------------ section (cut) world
def cutrock(top=None, hole=None, y0=-470, y1=530, zb=-120, m=None, x=.03):
    ys = np.arange(y0, y1, 1.2); z = dh(ys*0+.0, ys); o = gridm('cf', np.full((2, len(ys)), x), np.stack([ys, ys]), np.stack([np.full(len(ys), zb), z]), m or rockface('dam', 21)); V = np.stack([np.full((2, len(ys)), x), np.stack([ys, ys]), np.stack([np.full(len(ys), zb), z])], -1).astype(np.float32)
    if hole:
        def up(t): V[1, :, 2] = z-hole(ys*0, ys, t); setco(o, V)
        on_frame(up)
    return o
def waterface(t, y0, y1, z, tz=None, c='#1f7f94', c2='#0b3f52', zb=-3.0, x=-.06, ys=None):
    """cut face through water: lighter near the surface, drifting light"""
    def f():
        n = N('wface'); p = n.add('SeparateXYZ'); n.l.new(n.add('NewGeometry').outputs['Position'], p.inputs[0]); g = n.ramp(n.math('DIVIDE', p.outputs[2], 30.0), .0, 1.0); m = n.add('Mapping'); n.l.new(n.add('NewGeometry').outputs['Position'], m.inputs[0]); m.inputs['Scale'].default_value = (1,1,1.3)
        for tt in (t[0]-3, t[1]+3): m.inputs['Location'].default_value = (.5*(tt-t[0]),.25*(tt-t[0]),.1*(tt-t[0])); m.inputs['Location'].keyframe_insert('default_value', frame=F(tt))
        lin(n); a = n.noise(.13, 5, .6, m.outputs[0]); col = n.mix(g, srgb(c2), srgb(c)); col = n.mix(n.math('MULTIPLY', n.ramp(a, .45, .75), .13), col, srgb('#58b4bd')); n.p(Base_Color=col, Roughness=.12, Specular_IOR_Level=.5, Emission_Color=col, Emission_Strength=.22, Coat_Weight=.3); n.bump(a, .25, .4); return quiet(n.m)
    pts = [(y0,0),(y1,0),(y1,1),(y0,1)] if ys is None else ys; o = mesh('wf', [(x,y,q) for y, q in pts], [tuple(range(len(pts)))], f(), None, False); o.location.z = zb; o.scale.z = z-zb
    if tz: keys(o, 'scale', [(a, (1,1,b-zb)) for a, b in tz], True)
    return o
def section(t, kind='grav', z=FULL, tz=None, hole=None, trees=1.0, tail=True, x1=112, move=None, top=True, lakekw={}):
    """returns the dam empty"""
    ground(True, 31, trees, hole); cutrock(hole=hole); rocks(420, cut=True, y=(-330, -60)); e = empty('dam', (0,0,0))
    if kind == 'thin': thin(0, x1, e, cut=True)
    elif kind == 'grav': gravity(0, x1, e, True, top=top)
    if z is not None: lake(t, z, tz=tz, cut=True, **dict(dict(y0=-6 if kind == 'grav' else -2.5), **lakekw)); waterface(t, -6 if kind == 'grav' else -2.5, 520, z, tz, x=.05)
    if tail: river(t, True, up=False, y1=-1.0 if kind == 'thin' else -23); waterface(t, -470, -1 if kind == 'thin' else -23, TAIL, x=.05, c='#3b8a86', c2='#2a6a6c')
    return e
# ------------------------------------------------------------------ explain-it graphics that stand in the world
def arrow(p, d, L, r=.5, col=RED, t=None, parent=None, es=1.1, grow=None, x=-.5):
    """solid arrow in the section plane from p (y, z) along direction d (y, z)"""
    e = empty('arr', (x, p[0], p[1]), parent); a = math.atan2(d[1], d[0]); e.rotation_euler = (a, 0, 0); m = quiet(simple(col, .35, name='arr'+col, emit=col, es=es*.32, coat=.3)); hl = min(r*3.6, L*.5); w = r*.62; o = mesh('ar', [(0,0,-w),(0,L-hl,-w),(0,L-hl,-r*1.75),(0,L,0),(0,L-hl,r*1.75),(0,L-hl,w),(0,0,w)]+[(-.5,0,-w),(-.5,L-hl,-w),(-.5,L-hl,-r*1.75),(-.5,L,0),(-.5,L-hl,r*1.75),(-.5,L-hl,w),(-.5,0,w)], [tuple(range(7)), tuple(range(13, 6, -1))]+[(i, (i+1) % 7, 7+(i+1) % 7, 7+i) for i in range(7)], m, e, False, .06); o.visible_shadow = False
    if t is not None: keys(e, 'scale', [(t-.034, (1e-4,)*3), (t, (.3,.05,.3)), (t+.35, (1,1.06,1)), (t+.5, (1,1,1))])
    return e
def pulse(e, a, b, amp=.10, hz=1.1, ph=0.0):
    for t in np.arange(a, b+.1, .1): e.scale = (1, 1+amp*math.sin(2*PI*hz*(t-a)+ph), 1); e.keyframe_insert('scale', frame=F(t))
def band(pts, w, col, x=-.25, t=None, es=1.2, name='bnd', wob=0.0):
    """glowing line through (y, z) points in the section plane; drawn from the first point on during t = (t0, t1)"""
    P = np.array(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True)+1e-9; N_ = np.stack([-T_[:, 1], T_[:, 0]], 1); w_ = np.broadcast_to(np.asarray(w, float), len(P))[:, None]/2; A, B = P+N_*w_, P-N_*w_; V = [(x,*p) for q in zip(A, B) for p in q]; n = len(P); o = mesh(name, V, [(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)], None, None, False, uv=[c for i in range(n-1) for c in ((d[i]/d[-1],0),(d[i+1]/d[-1],0),(d[i+1]/d[-1],1),(d[i]/d[-1],1))]); o['uvok'] = 1; o.visible_shadow = False
    m = N(name); s = m.add('SeparateXYZ'); m.l.new(m.coord('UV'), s.inputs[0]); m.p(Base_Color=srgb(col), Emission_Color=srgb(col), Emission_Strength=es*.45, Roughness=.3)
    if t:
        v = m.add('Value')
        for tt, x_ in ((t[0], 0.0), (t[1], 1.001)): v.outputs[0].default_value = x_; v.outputs[0].keyframe_insert('default_value', frame=F(tt))
        lin(m); m.p(Alpha=m.math('LESS_THAN', s.outputs[0], v.outputs[0]))
    m.m['fog'] = 1; o.data.materials.append(quiet(m.m)); return o
def crackline(p0, p1, n=16, amp=.6, seed=1, w=.35):
    r = np.random.default_rng(seed); u = np.linspace(0, 1, n); a, b = np.array(p0, float), np.array(p1, float); d = (b-a)/np.linalg.norm(b-a); m = np.array([-d[1], d[0]]); o = np.cumsum(r.normal(0, 1, n)); o = (o-np.linspace(o[0], o[-1], n)); o = o/max(1e-6, np.abs(o).max())*amp; return a+(b-a)*u[:, None]+m*o[:, None], w*(.35+.65*np.sin(PI*np.clip(u*.9+.1, 0, 1)))*r.uniform(.6, 1.3, n)
def facecrack(P, y, w=.22, t=None, parent=None):
    """dark crack on a face y = const; P = [(x, z)]"""
    P = np.array(P, float); r = np.random.default_rng(len(P)); q = np.repeat(P, 1, 0); T_ = np.gradient(q, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True)+1e-9; N_ = np.stack([-T_[:, 1], T_[:, 0]], 1)*(w*r.uniform(.4, 1.3, len(q)))[:, None]/2; V = [(a[0], y(a[1]) if callable(y) else y, a[1]) for z in zip(q+N_, q-N_) for a in z]; n = len(q); d = np.linspace(0, 1, n); o = mesh('fc', V, [(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)], None, parent, False, uv=[c for i in range(n-1) for c in ((d[i],0),(d[i+1],0),(d[i+1],1),(d[i],1))]); o['uvok'] = 1; m = N('fcm'); s = m.add('SeparateXYZ'); m.l.new(m.coord('UV'), s.inputs[0]); m.p(Base_Color=srgb('#12100e'), Roughness=.95, Specular_IOR_Level=0)
    if t:
        v = m.add('Value')
        for tt, x_ in ((t[0], 0.0), (t[1], 1.001)): v.outputs[0].default_value = x_; v.outputs[0].keyframe_insert('default_value', frame=F(tt))
        lin(m); m.p(Alpha=m.math('LESS_THAN', s.outputs[0], v.outputs[0]))
    o.data.materials.append(m.m); return o
def jag(p0, p1, n=18, amp=1.2, seed=1): P, _ = crackline(p0, p1, n, amp, seed); return P
def fly(ks, lens=26, f=11, focus=None, ease=False):
    o = cam(ks, lens, f, focus)
    if not ease: linear(o)
    return o

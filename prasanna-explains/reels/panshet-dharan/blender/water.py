"""water, foam, spray, arrows and cracks (from the dam reel)"""
from geo import *
FULL_, TAIL = FULL, 1.6
MUD = dict(c='#6e5a40', c2='#8d7654')
from importlib import util as _u
def _wave():
    def f():
        q = np.random.default_rng(3); n = 512; f_ = np.fft.fftfreq(n, 1/n); kx, ky = np.meshgrid(f_, f_); k = np.hypot(kx, ky)+1e-6; P = np.exp(-(9/k)**2)/k**3.0*(.2+.8*np.abs((kx*.85+ky*.5)/k)**2)*np.exp(-(k/170)**2); P[0, 0] = 0; h = np.fft.ifft2(np.sqrt(P)*(q.normal(size=(n, n))+1j*q.normal(size=(n, n)))).real; return [(h/h.std()).astype(np.float32)]
    return cached(('wv', 2), f)[0]
def wpng():
    p = f'{CACHE}/dwave.png'
    if not os.path.exists(p): import cv2; h = np.clip(.5+_wave()*.13, 0, 1); cv2.imwrite(p+'.%d.png' % os.getpid(), (h*65535).astype(np.uint16)); os.replace(p+'.%d.png' % os.getpid(), p)
    return p
def waterm(t, c='#1d5560', c2='#3f7f78', chop=1.0, rough=.05, flow=(.6,.3), foam=0.0, key=0, fc='#cbb68f'):
    n = N('wtr'); a0, b0 = t
    def layer(tile, v, rot):
        tc = n.add('NewGeometry'); m = n.add('Mapping'); n.l.new(tc.outputs['Position'], m.inputs[0]); m.inputs['Scale'].default_value = (1/tile,)*3; m.inputs['Rotation'].default_value = (0,0,rot); ca, sa = math.cos(rot), math.sin(rot); vv = (v[0]*ca-v[1]*sa, v[0]*sa+v[1]*ca)
        for tt in (a0-10, b0+10): m.inputs['Location'].default_value = (-vv[0]*(tt-a0)/tile, -vv[1]*(tt-a0)/tile, 0); m.inputs['Location'].keyframe_insert('default_value', frame=F(tt))
        return n.tex(wpng(), m.outputs[0], False).outputs[0]
    A = layer(74, flow, .2); B = layer(27, (flow[0]*1.3+.3, flow[1]*1.3-.2), 1.1); D_ = layer(7.5, (flow[0]+.5, flow[1]+.4), 2.3); lin(n); cd = n.add('CameraData').outputs['View Distance']; near = lambda L: n.math('EXPONENT', n.math('DIVIDE', cd, -L)); h = n.math('ADD', n.math('MULTIPLY', A, 1.1), n.math('ADD', n.math('MULTIPLY', B, .55), n.math('MULTIPLY', n.math('MULTIPLY', D_, .20), near(170))))
    sil = n.noise(.006, 5, .6, n.coord('Object', (1,.45,1))); gust = n.noise(.010, 4, .6, n.coord('Object', (1.6,1,1))); col = n.mix(n.ramp(sil, .32, .72), srgb(c), srgb(c2)); ro = n.math('ADD', rough, n.math('MULTIPLY', gust, .10))
    if foam: fm_ = n.ramp(n.math('ADD', n.math('MULTIPLY', B, .6), n.math('MULTIPLY', D_, .5)), .62-.10*foam, .80-.10*foam); col = n.mix(n.math('MULTIPLY', fm_, .75), col, srgb(fc)); ro = n.math('ADD', ro, n.math('MULTIPLY', fm_, .5))
    n.p(Base_Color=col, Roughness=ro, Specular_IOR_Level=.5); bp = n.bump(h, 1.0, 1.0); n.set(bp.node.inputs['Strength'], n.math('ADD', .16*chop, n.math('MULTIPLY', near(420), .42*chop))); return n.m
_NS = {}
def quad(x0, x1, y0, y1, z, m, name='wq'): return mesh(name, [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)], [(0,1,2,3)], m, None, False)
def lake(t, z=FULL, z1=None, tz=None, m=None, y0=0.0, **k):
    o = mesh('lake', [(-3600,y0,0),(2400,y0,0),(2400,6000,0),(-3600,6000,0)], [(0,1,2,3)], m or waterm(t, **k), None, False); o.location.z = z
    if tz: keys(o, 'location', [(a, (0,0,b)) for a, b in tz], True)
    return o
def _wsm():
    from scipy.ndimage import gaussian_filter as g
    w = g(_wave(), 9.0, mode='wrap'); return [(w/w.std()).astype(np.float32)]
def nsamp(u, v, tile): w = cached(('wvs', 4), _wsm)[0] if 'w' not in _NS else _NS['w']; _NS['w'] = w; n = w.shape[0]; return map_coordinates(w, [(v/tile*n) % n, (u/tile*n) % n], order=1, mode='grid-wrap')
def foamm(t, v=0.0, op=1.0, tint='#eef3f2', c='#7fa3a2', key=0, vf=None, stretch=5.0, edge=True, body=.62):
    """falling or churning white water. uv in metres: u across, v along the flow; v = speed. vf = [(t, metres)] position of the water front"""
    n = N('white'); uv = n.coord('UV'); s = n.add('SeparateXYZ'); n.l.new(uv, s.inputs[0]); m = n.add('Mapping'); n.l.new(uv, m.inputs[0]); m.inputs['Scale'].default_value = (1, 1/stretch, 1)
    for tt in (t[0]-2, t[1]+2): m.inputs['Location'].default_value = (0, -v*(tt-t[0])/stretch, .35*(tt-t[0])); m.inputs['Location'].keyframe_insert('default_value', frame=F(tt))
    a = n.noise(.42, 6, .70, m.outputs[0]); b = n.noise(1.9, 5, .72, m.outputs[0]); d = n.math('ADD', n.math('MULTIPLY', a, .62), n.math('MULTIPLY', b, .38)); fi = n.noise(6.5, 4, .75, m.outputs[0]); d2 = n.math('ADD', n.math('MULTIPLY', d, .80), n.math('MULTIPLY', fi, .20)); w = n.ramp(d2, .64-body*.42, .78-body*.34); big = n.noise(.045, 5, .62, m.outputs[0]); w = n.math('MULTIPLY', w, n.math('ADD', .22, n.math('MULTIPLY', .78, n.ramp(big, .42, .62)))); at = n.add('Attribute', attribute_name='al'); al = n.math('MULTIPLY', at.outputs[2], op)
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
"""Khadakwasla: the stone dam of 1879. wall along x on a gentle curve, lake +y, rocky river bed -y at z = 0, crest z = 31; and the flood coming down from Panshet"""
from pune import *
KC, KF = 31.0, 27.5
def kc(x): x = np.asarray(x, float); return .00022*(x-120)**2*np.where(x > 120, .8, 1.0)
def kth(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); d = np.abs(x+18*np.sin(y/170)); w = np.clip(1+(-y-60)/900, .9, 1.8); v = np.interp(d/w, [0, 70, 130, 210, 330, 480, 900, 2400], [-1, .5, 3, 13, 27, 36, 46, 60]); up = np.clip((y-20)/90, 0, 1); lake = np.interp(d, [0, 300, 520, 900, 1400, 2400], [4, 6, 20, 40, 70, 90]); h = v*(1-up)+lake*up
    R = np.hypot(x*.8, y-300); far = np.clip((R-900)/1600, 0, 1); mesa = np.clip(nz(x, y, 1500, 5, 7)*2.2+.30, 0, 1); ms = mesa*mesa*(3-2*mesa); h = h+far*ms*260+nz(x, y, 420, 4, 4)*16*np.clip((d-250)/300, 0, 1); rk = np.clip((110-d/w)/50, 0, 1)*(y < -8); h = h+rk*(np.abs(nz(x, y, 34, 5, 6))*5.0-1.5)+nz(x, y, 60, 4, 9)*1.8*np.clip((d-120)/120, 0, 1)+nz(x, y, 8, 3, 2)*.35; return h
def kmat(wet=.5):
    def f():
        n = N('kh'); o = n.coord('Object'); g = n.add('NewGeometry'); s = n.add('SeparateXYZ'); n.l.new(g.outputs['Normal'], s.inputs[0]); p = n.add('SeparateXYZ'); n.l.new(g.outputs['Position'], p.inputs[0]); a = n.noise(.02, 7, .68, o); b = n.noise(.006, 5, .6, o); g1, _, gh = scan(n, 'leafy_grass', 9, '#bccb80', .9, None, .95, 1.5); g2, _, _ = scan(n, 'sparse_grass', 15, '#cfcf96', .9, None, .9, 1.6, False); g3, _, _ = scan(n, 'dirt_aerial_02', 33, '#c09c7c', .9, None, .8, 1.15, False)
        vo = n.add('TexVoronoi'); vo.inputs['Scale'].default_value = .014; n.set(vo.inputs['Vector'], o); q = n.add('SeparateColor'); n.l.new(vo.outputs[1], q.inputs[0]); fl = n.mix(n.ramp(q.outputs[0], .3, .7), g1, n.mix(n.math('GREATER_THAN', q.outputs[1], .62), g2, g3)); G = n.mix(n.ramp(a, .46, .66), n.mix(.5, g1, fl), fl); G = n.mix(n.math('MULTIPLY', n.ramp(b, .5, .7), .45), G, srgb('#4a5f2c')); r1, _, rh = scan(n, 'aerial_rocks_02', 22, '#8f8b86', .9, None, .4, 1.15); r2, _, _ = scan(n, 'rock_face_03', 17, '#857f7a', .9, None, .4, .95, False); R_ = n.mix(n.ramp(a, .42, .6), r1, r2)
        z = n.math('ADD', p.outputs[2], n.math('MULTIPLY', n.math('SUBTRACT', a, .5), 9.0)); k = n.ramp(n.math('DIVIDE', z, 20.0), .22, .42); st = n.ramp(n.math('ADD', s.outputs[2], n.math('MULTIPLY', n.math('SUBTRACT', a, .5), .3)), .66, .8); k = n.math('MULTIPLY', k, st); n.p(Base_Color=n.mix(k, R_, G), Roughness=.9-.4*wet); n.bump(n.mix(k, rh, gh), .9, .6); return n.m
    return pmat(('kh', wet), f)
def kground(wet=.5, trees_=1.0, leaf=('#33521c','#7f9a42')):
    m = kmat(wet); a, b = np.arange(-620, 621, 3.5), np.arange(-620, 421, 3.5); X, Y = np.meshgrid(a, b); Z, = cached(('kn', 3), lambda: [kth(X, Y)]); gridm('kn', X, Y, Z, m); a = np.arange(-5000, 5001, 25.0); X2, Y2 = np.meshgrid(a, a); Z2, = cached(('kf', 3), lambda: [kth(X2, Y2)]); cx, cy = X2[:-1,:-1]+12, Y2[:-1,:-1]+12; gridm('kf', X2, Y2, Z2-1.5, m, ~((np.abs(cx) < 595)&(cy > -595)&(cy < 395)))
    def pts(): r = np.random.default_rng(5); n = 90000; x, y = r.uniform(-1700, 1700, n), r.uniform(-1700, 1900, n); h = kth(x, y); k = (h > np.where(y > kc(x)-30, KF+1.5, 6))&(nz(x, y, 110, 5, 21)*.9+.34 > r.uniform(0, 1, n))&~((np.abs(y-kc(x)) < 34)&(np.abs(x) < 620)); return np.stack([x, y, h-.3], 1)[k].astype(np.float32), np.clip(r.lognormal(-.1, .33, k.sum()), .35, 1.6).astype(np.float32)
    P, S = cached(('kp', 4), pts); q = np.hypot(P[:, 0], P[:, 1]+60) < 420; k = np.random.default_rng(1).uniform(0, 1, len(P)) < trees_; grove(P[q&k], S[q&k], 'kN', 5, 8000, 2, *leaf); grove(P[~q&k], S[~q&k], 'kF', 4, 2400, 3, *leaf)
def stonem():
    """squared basalt blocks in lime, black rain streaks, lime tears, moss low down"""
    def f():
        n = N('bas'); uv = n.coord('UV'); br = n.add('TexBrick'); n.l.new(uv, br.inputs['Vector']); br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = 1.15; br.inputs['Row Height'].default_value = .52; br.inputs['Mortar Size'].default_value = .028; br.inputs['Color1'].default_value = srgb('#8d877b'); br.inputs['Color2'].default_value = srgb('#6a665e'); br.inputs['Mortar'].default_value = srgb('#8f8674'); o = n.coord('Object'); cc, _, h = scan(n, 'rock_face_03', 4, None, 1, None, .25, 1.7); c = n.mix(.75, br.outputs[0], n.mix(1.0, br.outputs[0], cc, 'MULTIPLY')); hs = n.add('HueSaturation'); hs.inputs['Value'].default_value = .92; n.set(hs.inputs['Color'], c); c = hs.outputs[0]
        st = n.noise(1.0, 6, .7, n.coord('Object', (.35,.35,.02))); c = n.mix(n.math('MULTIPLY', n.ramp(st, .46, .66), .68), c, srgb('#26241f')); s2 = n.noise(1.0, 5, .7, n.coord('Object', (1.1,1.1,.05))); c = n.mix(n.math('MULTIPLY', n.ramp(s2, .62, .74), .45), c, srgb('#cfc8b6')); s = n.add('SeparateXYZ'); n.l.new(o, s.inputs[0]); mo = n.math('MULTIPLY', n.math('SUBTRACT', 1.0, n.ramp(n.math('DIVIDE', s.outputs[2], 31.0), .05, .6)), n.ramp(n.noise(.3, 6, .7, o), .44, .62)); c = n.mix(n.math('MULTIPLY', mo, .6), c, srgb('#566031')); n.p(Base_Color=c, Roughness=.72); n.bump(n.math('ADD', n.math('MULTIPLY', br.outputs[1], -1.0), n.math('MULTIPLY', h, .5)), .9, .06); return n.m
    return pmat(('bas',), f)
KP = [(0,-6),(0,31.9),(-.5,31.9),(-.5,30.9),(-4.0,30.9),(-4.0,31.9),(-4.6,31.9),(-4.6,30.2),(-5.4,26),(-7.4,20),(-10.6,13),(-14.6,6),(-19,-2),(-21,-6)]
def kwall(cut=None, x0=-520, x1=560, dx=1.2):
    """cut(x, t) -> height left of the wall"""
    P = np.array(KP, float); q = [P[0]]
    for a, b in zip(P[:-1], P[1:]): n = max(1, int(np.linalg.norm(b-a)/2.5)); q += [a+(b-a)*(i+1)/n for i in range(n)]
    q = np.array(q); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; xs = np.arange(x0, x1, dx); U, V = np.meshgrid(xs, s); Yp, Zp = np.repeat(q[:, :1], len(xs), 1), np.repeat(q[:, 1:], len(xs), 1); Y = Yp+kc(U); o = gridm('kw', U, Y, Zp, stonem()); vsub(o, np.stack([U, V], -1)); o.data.polygons.foreach_set('use_smooth', np.zeros(len(o.data.polygons), bool))
    if cut:
        jx = nz(U, Zp, 9, 4, 3)*3.2
        def up(t): z = np.minimum(Zp, np.maximum(-6, cut(U+jx, t)+nz(U, Yp*2, 7, 3, 9)*1.6)); setco(o, np.stack([U, Y, z], -1))
        on_frame(up); up(T0[0])
    # gate towers and the water works at the foot, as on the old postcards
    st = stonem(); tl = tilem()
    for x in (-150, 210): g = empty('gt', (x, float(kc(x))-2.5, 30.9)); box('b', (6,5.4,4.2), (0,0,2.1), plaster('#b7ab92', .6), g, .05); roof(6, 5.4, 4.2, 1.7, g, tl, .5); bake(g)
    for i in range(4): g = empty('ww', (250+i*9, -52+float(kc(250)), float(kth(260, -40))-.3)); box('b', (8.6,20,5), (0,0,2.5), plaster('#c9bfa6', .7), g, .05); roof(8.6, 20, 5, 2.6, g, tl, .4, False); bake(g)
    return o
def kstrip(path, x0, x1, t, v=15.0, th_=.8, dx=.9, ds=.6, body=.5, tint='#e9dcc2', c='#8d6f4b', alpha=None, amp=.35, front=None, stretch=7, name='ks', gap=None, **k):
    """sheet of water that follows the curved wall; path = [(y from the wall, z)]"""
    P = np.array(path, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = d[-1]; s = np.linspace(0, L, int(L/ds)+1); y, z = np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1]); xs = np.arange(x0, x1, dx); U, S = np.meshgrid(xs, s); Yb, Zb = y[:, None]+kc(U), np.repeat(z[:, None], len(xs), 1); T_ = np.gradient(np.stack([y, z], 1), axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); ny, nq = T_[:, 1], -T_[:, 0]; sg = np.where(nq < 0, -1, 1); ny, nq = (ny*sg)[:, None], (nq*sg)[:, None]
    al = np.clip(np.minimum(U-x0, x1-U)/8, 0, 1) if alpha is None else alpha(U, S, L); o = vsub(gridm(name, U, Yb, Zb, foamm(t, v, tint=tint, c=c, body=body, stretch=stretch, **k)), np.stack([U, S], -1), al=al)
    def up(q): h = th_+amp*np.clip(S/6, .15, 1)*(nsamp(U, (S-v*(q-t[0]))*.42, 24)+.5*nsamp(U*1.3, (S-v*(q-t[0]))*.6, 11)); h = np.maximum(h, .05); dz = 0 if gap is None else gap(U, S, q); setco(o, np.stack([U, Yb+ny*h, Zb+nq*h-dz], -1))
    on_frame(up); up(t[0]); return o
OVER = [(26,34.0),(8,34.0),(1,33.7),(-3,33.0),(-6.5,31.0),(-9.5,27),(-12.5,21),(-15.5,13),(-19,4),(-22,-2)]
def kflood(t, z=6.0, y1=-14, amp=1.6, body=.42, y0=-640, **k):
    a, b = np.arange(-330, 331, 2.2), np.arange(y0, y1, 2.2); X, Y = np.meshgrid(a, b); al = np.ones_like(X); o = vsub(gridm('kfl', X, Y, X*0+z, foamm(t, 9, tint='#dccbac', c='#7c603f', stretch=2.6, body=body, edge=False)), np.stack([X, -Y], -1), al=al); fall = np.clip((Y+kc(X)*0-y1)/-260, 0, 1)
    def up(q): u = q-t[0]; setco(o, np.stack([X, Y, z-fall*2+(nsamp(X, -Y-9*u, 70)+.5*nsamp(X*1.2, -Y-10*u, 31))*amp*(1-.65*fall)*.6+2.2*amp*np.exp(-((Y+26-kc(X))/9)**2)], -1))
    on_frame(up); up(t[0]); return o
# ------------------------------------------------------------------ Panshet: breach
BX0 = 30.0
def bcut(t0, t1, W=(4, 95), D0=48.0, z1=1.5):
    """height field left standing: a notch that deepens, then widens"""
    def f(X, Y, t):
        k = float(np.clip((t-t0)/(t1-t0), 0, 1)); dk = 1-(1-min(1, k*1.9))**2; w = W[0]+(W[1]-W[0])*k**1.15; fl = CREST+.5-(CREST-z1)*dk if k > 0 else 99; j = nz(X, Y, 34, 5, 4)*9*min(1, k*3)+nz(X, Y, 9, 3, 5)*2.2; return fl+np.maximum(0, np.abs(X-BX0+j)-w)*2.6+np.clip(Y, -60, 60)*.05
    return f
def bwater(t, t0, t1, yend=-900, fast=95.0, W=(4, 95), zl=FULL, started=False):
    """brown water through the breach and down the valley"""
    a, b = np.arange(-300, 361, 2.4), np.arange(yend, 73, 2.4); X, Y = np.meshgrid(a, b); G = th(X, Y); al = np.ones_like(X); o = vsub(gridm('bw', X, Y, X*0, foamm(t, 17, tint='#d8c09a', c='#6f5233', stretch=4.0, body=.40, edge=False)), np.stack([X, -Y], -1), al=al); vx = -Y
    def up(q):
        k = float(np.clip((q-t0)/(t1-t0), 0, 1)); u = max(0, q-t0); dk = 1-(1-min(1, k*1.9))**2; fl = CREST-(CREST-1.5)*dk; lev = zl; top = max(fl+.58*(lev-fl), fl+.5) if k > 0 else -20; w = W[0]+(W[1]-W[0])*k**1.15
        prof = np.interp(Y, [-900,-420,-230,-150,-118,-60,-18,0,34,60], [4.5,6.5,9,13,10,top*.38+5,top*.80,top,lev-.15,lev-.1]) if k > 0 else Y*0-20; lat = np.clip((np.abs(X-BX0)-w*.9)/(16+np.clip(-Y-60, 0, 500)*.9), 0, 1); prof = np.where(Y > -150, prof*(1-.45*lat**1.5*np.clip((-Y)/90, 0, 1)), prof); f = 0 if started else 1; yf = -fast*u*1.0; fr = np.clip((Y-yf+20+12*nsamp(X, Y*0+7*u, 90))/40, 0, 1) if f else 1.0; fr = fr*fr*(3-2*fr)
        n = (nsamp(X, vx-22*u, 170)+.30*nsamp(X*1.2, vx-25*u, 80))*(.4+1.7*np.clip(-Y/80, 0, 1)*np.exp(np.clip(Y+150, -900, 0)/420)); wall_ = np.where(Y > -125, np.where(np.abs(X-BX0) < w+26, 0, -60)*np.clip((8-Y)/8, 0, 1), 0); z = (prof+n*.75)*fr+(1-fr)*(G-3)+wall_; sd = np.clip((np.abs(X-BX0)-w-2)/26, 0, 1) if k > 0 else X*0+1; z = np.where(Y > 8, prof*(1-sd)+(lev-.12)*sd if k > 0 else X*0+lev-.12, z); setco(o, np.stack([X, Y, z], -1))
    on_frame(up); up(T0[0]); return o

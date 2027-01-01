"""cutaway of the earth dam along its outlet tunnel, sand castle, big map"""
from khad import *
BLUE = SKY
CUL = (1.0, 5.0)           # outlet tunnel: floor and crown height
def yzface(x, Y, Z, m, name='cf', uv=None): return gridm(name, np.full_like(Y, x), Y, Z, m)
def corem(loose=0.0):
    """cut face of rolled earth: casing, darker clay heart, thin layers; loose soil round the tunnel"""
    def f():
        n = N('core'); o = n.coord('Object'); s = n.add('SeparateXYZ'); n.l.new(o, s.inputs[0]); y, z = s.outputs[1], s.outputs[2]; c1, _, h1 = scan(n, 'brown_mud_03', 12, '#cfa884', .9, None, .8, 1.9); c2, _, h2 = scan(n, 'brown_mud_03', 9, '#a07c5e', .9, None, .8, 1.5, False); a = n.noise(.10, 6, .7, o); half = n.math('ADD', 7.0, n.math('MULTIPLY', n.math('SUBTRACT', 53.0, z), .42)); k = n.ramp(n.math('ADD', .5, n.math('MULTIPLY', .05, n.math('SUBTRACT', n.math('ADD', half, n.math('MULTIPLY', n.math('SUBTRACT', a, .5), 6.0)), n.math('ABSOLUTE', n.math('SUBTRACT', y, 2.0))))), .44, .56); c = n.mix(k, c1, c2); ly = n.math('FRACT', n.math('ADD', n.math('DIVIDE', z, 1.9), n.math('MULTIPLY', a, .55))); c = n.mix(n.math('MULTIPLY', n.ramp(ly, .78, .98), .34), c, srgb('#4e3828')); b = n.ramp(n.noise(1.0, 4, .6, n.coord('Object', (.02,.02,.28))), .42, .6); c = n.mix(n.math('MULTIPLY', b, .25), c, srgb('#7b5436'))
        vo = n.add('TexVoronoi'); vo.inputs['Scale'].default_value = 1.7; n.set(vo.inputs['Vector'], o); sp = n.math('LESS_THAN', vo.outputs[0], .14); c = n.mix(n.math('MULTIPLY', sp, .35), c, srgb('#8f8577'))
        if loose: d = n.math('SUBTRACT', 1.0, n.ramp(n.math('DIVIDE', n.math('ABSOLUTE', n.math('SUBTRACT', z, 6.0)), 10.0), .22, .52)); k1, _, kh = scan(n, 'aerial_rocks_02', 5.5, '#c8966a', .95, None, .8, 1.5); nn = n.ramp(n.noise(.5, 5, .7, o), .40, .60); c = n.mix(n.math('MULTIPLY', d, .95*loose), c, n.mix(n.math('MULTIPLY', nn, .55), k1, srgb('#2a1b11'))); h1 = n.math('ADD', h1, n.math('MULTIPLY', kh, 1.5))
        n.p(Base_Color=c, Roughness=.9); n.bump(n.math('ADD', h1, n.math('MULTIPLY', h2, .5)), .8, .25); return n.m
    return pmat(('core', loose), f)
def wface(t, y0, y1, z, zb=-30, x=.04, c='#4a7e78', c2='#12343a', tz=None):
    def f():
        n = N('wface'); p = n.add('SeparateXYZ'); n.l.new(n.add('NewGeometry').outputs['Position'], p.inputs[0]); g = n.ramp(n.math('DIVIDE', p.outputs[2], 50.0), .0, 1.0); m = n.add('Mapping'); n.l.new(n.add('NewGeometry').outputs['Position'], m.inputs[0])
        for tt in (t[0]-3, t[1]+3): m.inputs['Location'].default_value = (.5*(tt-t[0]),.25*(tt-t[0]),.1*(tt-t[0])); m.inputs['Location'].keyframe_insert('default_value', frame=F(tt))
        lin(n); a = n.noise(.08, 5, .6, m.outputs[0]); col = n.mix(g, srgb(c2), srgb(c)); col = n.mix(n.math('MULTIPLY', n.ramp(a, .45, .75), .16), col, srgb('#8fb0a0')); n.p(Base_Color=col, Roughness=.14, Emission_Color=col, Emission_Strength=.20, Coat_Weight=.3); n.bump(a, .25, .4); return quiet(n.m)
    b = np.linspace(y0, y1, 120); g = np.where(b < 170, 0, -99); top = np.full_like(b, z); lo = np.minimum(np.maximum(g, th(b*0, b)), z); o = gridm('wf', np.full((2, 120), x), np.stack([b, b]), np.stack([lo, top]), f()); return o
def cavm(t):
    def f():
        n = N('cavw'); m = n.add('Mapping'); n.l.new(n.add('NewGeometry').outputs['Position'], m.inputs[0]); m.inputs['Scale'].default_value = (1,.28,1)
        for tt in (t[0]-3, t[1]+3): m.inputs['Location'].default_value = (.3*(tt-t[0]),4.2*(tt-t[0]),0); m.inputs['Location'].keyframe_insert('default_value', frame=F(tt))
        lin(n); a = n.noise(.55, 6, .68, m.outputs[0]); b = n.noise(2.2, 4, .7, m.outputs[0]); d = n.math('ADD', n.math('MULTIPLY', a, .7), n.math('MULTIPLY', b, .3)); col = n.mix(n.ramp(d, .36, .56), srgb('#174a58'), srgb('#3f93a6')); col = n.mix(n.ramp(d, .56, .68), col, srgb('#e3ead9')); n.p(Base_Color=col, Roughness=.16, Coat_Weight=.5, Emission_Color=col, Emission_Strength=.12); n.bump(d, .9, .5); return n.m
    return f()
def section(t, sag=None, level=FULL, loose=0.0, cav=None, trees_=.5, tail=1.5, pipe=None, arrows=None):
    """everything with x < 0 is cut away; camera on -x looks along +x: lake on the left, river on the right. sag(y, t) lowers the crest; cav(y, t) = height of the washed-out hollow above the tunnel"""
    o = ground(x0=0.0, forest_=trees_, far=True, bush=False); ys = np.arange(-540, 541, 1.5); g = th(ys*0, ys); rk = rockface('pan', 24); yzface(.0, np.stack([ys, ys]), np.stack([np.full(len(ys), -120.), g]), rk); e = np.maximum(emb(ys), g); k = np.abs(ys) < 190; yy = ys[k]; E = e[k]; G = g[k]; nz_ = 14; U = np.linspace(0, 1, nz_)[:, None]; Yf = np.repeat(yy[None], nz_, 0); fc = yzface(-.02, Yf, G+(E-G)*U, corem(loose), 'core')
    Xn = np.meshgrid(np.arange(0, 560.1, 3.0), np.arange(-560, 560.1, 3.0))
    if sag:
        co = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); z0 = co[:, 2].copy(); dm = np.empty(len(z0), np.float32); o.data.attributes['dam'].data.foreach_get('value', dm); wx = np.exp(-(co[:, 0]/42)**2)
        def up(q): s = sag(co[:, 1], q)*wx*dm; V = co.copy(); V[:, 2] = z0-s; setco(o, V); s2 = sag(yy, q); setco(fc, np.stack([np.full_like(Yf, -.02), Yf, np.maximum(G, G+(E-G-s2)*U)], -1))
        on_frame(up); up(t[0])
    quad(0, 3000, 2.0, 6000, level, waterm(t, c='#4f6a58', c2='#7c8a6c'), 'lk'); wface(t, 2.0, 540, level)
    quad(0, 500, -1500, -128, tail, waterm(t, c='#5f6a4c', c2='#86835c', flow=(0,-2)), 'tail'); conc_ = concrete('#cfc9bb', 5, 1.3); y0, y1 = 142.0, -116.0; f0, f1 = CUL; box('cf', (2.6,y0-y1,1.0), (0,(y0+y1)/2,f0-.5), conc_, None, .05); box('cr', (2.6,y0-y1,1.1), (0,(y0+y1)/2,f1+.55), conc_, None, .05); box('bk', (.04,y0-y1,f1-f0), (-.10,(y0+y1)/2,(f0+f1)/2), simple('#2a2622', .8, name='culb', bump=.3), None, 0); [box('jt', (2.64,.14,1.14), (0,y,f1+.55), simple('#5a5348', .9, name='jt'), None, 0) for y in np.arange(y1+6, y0, 9)]
    box('cw', (1.0,y0-y1,1.5), (-.62,(y0+y1)/2,f0+.75), waterm(t, c='#24525c', c2='#3f7274', flow=(0,-6), chop=.8), None, 0); box('tw', (9,7,FULL+12), (5,y0+3.5,(FULL+12)/2), conc_, None, .1); box('tt', (10.5,8.5,.6), (5,y0+3.5,FULL+12.3), conc_, None, .05)
    if cav:
        w = cavm(t); yc = np.linspace(136, -116, 180); cv = gridm('cv', np.full((5, 180), -.10), np.repeat(yc[None], 5, 0), np.zeros((5, 180)), w); rim = gridm('cr_', np.full((2, 180), -.07), np.stack([yc, yc]), np.zeros((2, 180)), simple('#1d130b', .95, name='rim')); uq = np.linspace(0, 1, 5)[:, None]
        def up2(q): h = np.maximum(0, cav(yc, q)+np.minimum(1, cav(yc, q))*(nz(yc, yc*0+q*.35, 11, 4, 5)*1.5)); b = f1+1.05; setco(cv, np.stack([np.full((5, 180), -.10), np.repeat(yc[None], 5, 0), b+h*uq], -1)); hh = np.where(h > .05, h+.55, 0); setco(rim, np.stack([np.full((2, 180), -.07), np.stack([yc, yc]), np.stack([b+hh*0, b+hh])], -1))
        on_frame(up2); up2(t[0])
    return o
def emb_y(z): return 4.5+(CREST-z)*2.6
# ------------------------------------------------------------------ sand castle (centimetre scale: 1 unit = 1 m here, castle 0.5 m tall)
def sandm(wet=.25):
    def f(): n = N('sand'); o = n.coord('Object'); c, r, h = scan(n, 'aerial_beach_01', .9, '#d9b483', .9, None, .9, 1.45); g = n.noise(160, 3, .8, o); a = n.noise(7, 5, .65, o); c = n.mix(n.math('MULTIPLY', n.ramp(a, .42, .62), .40+wet), c, srgb('#8a6238')); c = n.mix(n.math('MULTIPLY', n.ramp(g, .55, .7), .35), c, srgb('#f0d7ad')); n.p(Base_Color=c, Roughness=.92-.4*wet, Specular_IOR_Level=.3); n.bump(n.math('ADD', g, n.math('MULTIPLY', a, .6)), .75, .006); return n.m
    return pmat(('sand', wet), f)
def castle(t, t0=None, t1=None, hole=None):
    """t0..t1 = collapse; hole(t) = 0..1 size of the hole at the foot (front, -y)"""
    bm_ = []; r = np.random.default_rng(2)
    def rv(prof, x, y, seg=64):
        P = np.array(prof, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.linspace(0, d[-1], max(8, int(d[-1]/.008))); R, Z = np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1]); A = np.linspace(0, 2*PI, seg+1); return np.stack([x+R[:, None]*np.cos(A), y+R[:, None]*np.sin(A), np.repeat(Z[:, None], seg+1, 1)], -1)
    def mer(R, z, n, x, y): out = []; return out
    T = [rv([(.13,0),(.115,.16),(.11,.30),(.128,.315),(.128,.345),(.10,.345),(.10,.33),(.001,.33)], 0, .02, 96)]
    T += [rv([(.055,.33),(.05,.40),(.062,.405),(.001,.50)], 0, .02, 48)]
    for x, y in ((-.24,-.10),(.24,-.10),(-.24,.20),(.24,.20)): T += [rv([(.085,0),(.072,.20),(.085,.21),(.085,.235),(.001,.34)], x, y, 64)]
    def wallg(x0, y0, x1, y1, h=.145, th_=.045):
        L = math.hypot(x1-x0, y1-y0); n = int(L/.008); s = np.linspace(0, 1, n); cr = h+.022*(np.floor(s*L/.035) % 2); nx, ny = -(y1-y0)/L, (x1-x0)/L; pr = [(-th_*1.25,0),(-th_*1.1,.5),(-th_,1),(th_,1),(th_*1.1,.5),(th_*1.25,0)]; q = []
        for a, b in zip(pr[:-1], pr[1:]): q += [(a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u) for u in np.linspace(0, 1, 9)[:-1]]
        q.append(pr[-1]); q = np.array(q); return np.stack([x0+(x1-x0)*s+nx*q[:, :1], y0+(y1-y0)*s+ny*q[:, :1], q[:, 1:]*cr], -1)
    T += [wallg(-.24,-.10,.24,-.10), wallg(-.24,.20,.24,.20), wallg(-.24,-.10,-.24,.20), wallg(.24,-.10,.24,.20)]
    m = sandm(.15); O = []
    for i, G in enumerate(T):
        n_ = nz(G[..., 0]*900, G[..., 1]*900+G[..., 2]*700, 60, 4, 3); G = G+n_[..., None]*np.array([.0035,.0035,.002]); o = gridm('cs', G[..., 0], G[..., 1], G[..., 2], m); O.append((o, G))
    a = np.r_[np.linspace(-6, -.9, 30), np.linspace(-.88, .88, 260), np.linspace(.9, 6, 30)]; X, Y = np.meshgrid(a, a+.0); Z0_ = nz(X*100, Y*100, 60, 5, 7)*.012+nz(X*100, Y*100, 9, 3, 8)*.0025; gr = gridm('bg', X, Y, Z0_, sandm(.30)); hx, hy = .0, -.155
    def hz(x, y, k): return .085*k*np.exp(-(((x-hx)/(.05+.05*k))**2+((y-hy)/(.05+.07*k))**2)**1.5)+.018*k*np.exp(-((x-hx-.05*np.sin(y*9))/.045)**2)*np.clip((-y-.12)/.08, 0, 1)*np.clip((y+1.6)/.5, 0, 1)
    def up(q):
        k = hole(q) if hole else 0; c = 0 if t0 is None else max(0, q-t0)/(t1-t0); setco(gr, np.stack([X, Y, Z0_-hz(X, Y, k)+(np.exp(-((X/.33)**2+((Y-.04)/.27)**2)**1.6)*.15*ss_np(c, .2, 1.0)*(1+nz(X*100, Y*100, 11, 4, 6)))], -1))
        for o, G in O:
            x, y, z = G[..., 0], G[..., 1], G[..., 2]; d = np.hypot(x-hx, (y-hy)*.8); tun = k*np.exp(-((x-hx)/.055)**4-((z)/(.07*max(k, .01)))**4)*(y < -.02); ph = np.clip(c*1.9-d*1.5-nz(x*100, y*100+z*40, 16, 3, 5)*.20, 0, 1); s = ph*ph*(3-2*ph); z2 = z*(1-s)+s*(.060+.16*z*z/.5+.022*nz(x*100, y*100+z*130, 8, 4, 9)); cx, cy = x-0, y-.04; o_ = 1+.45*s*np.clip(z*2.6, 0, 1); lean = -.10*s*(1-s)*4*z; y2 = .04+cy*o_+lean+tun*.05; setco(o, np.stack([cx*o_*(1+0*tun)+nz(x*100, z*100+y*50, 7, 3, 4)*.022*s, y2, np.maximum(z2, .0)], -1))
    on_frame(up); up(t[0]); return O
def ss_np(v, a, b): t = np.clip((v-a)/(b-a), 0, 1); return t*t*(3-2*t)
# ------------------------------------------------------------------ map of the whole river, 1 unit = 100 m, heights x 2.2
MX = 73.715; MY = 18.44
def mpos(lon, lat): return (lon-MX)*KX/100, (lat-MY)*KY/100
def _wide():
    z = np.load(PH+'geo_wide.npz'); h = cv2.medianBlur(z['h'].astype(np.float32), 5); lo, la, lo1, la1 = z['box']; H, W = h.shape; im = cv2.resize(cv2.imread(PH+'geo_wide.jpg'), (W, H)); lon = lo+(np.arange(W)+.5)/W*(lo1-lo); lat = la1-(np.arange(H)+.5)/H*(la1-la); LO, LA = np.meshgrid(lon, lat); wat = (cv2.GaussianBlur(im.astype(np.float32), (0, 0), 1.0).max(-1) < 62)&(np.hypot(*np.gradient(h)) < 1.2); wat = cv2.morphologyEx(wat.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5))); nl, lab, st, _ = cv2.connectedComponentsWithStats(wat, connectivity=4)
    def at(lon_, lat_): i, j = int((la1-lat_)/(la1-la)*H), int((lon_-lo)/(lo1-lo)*W); q = lab[max(0, i-12):i+13, max(0, j-12):j+13]; q = q[q > 0]; return np.bincount(q).argmax() if len(q) else -1
    pan, kha, var = at(73.606, 18.372), at(73.757, 18.433), at(73.60, 18.392); keep = (lab == pan)|(lab == kha); rm = (lab > 0)&~keep&(st[lab, 4] > 250); print('lakes', pan, kha, var, [int(st[i, 4]) for i in (pan, kha, var)]); rmd = cv2.dilate(rm.astype(np.uint8), np.ones((7, 7))); q = cv2.inpaint(cv2.resize(im, (W//3, H//3)), cv2.resize(rmd, (W//3, H//3), interpolation=cv2.INTER_NEAREST), 4, cv2.INPAINT_TELEA); q = cv2.resize(q, (W, H)); nn = cv2.GaussianBlur(np.random.default_rng(1).normal(size=(H, W)).astype(np.float32), (0, 0), 2.5)*60; a = cv2.GaussianBlur(rmd.astype(np.float32), (0, 0), 2)[..., None]; c = im*(1-a)+np.clip(q+nn[..., None], 0, 255)*a; h = h-rm*np.minimum(40, distance_transform_edt(rm)*4)
    # river: cheapest way downhill between the known points
    import heapq; s = 4; h4 = cv2.resize(h, (W//s, H//s), interpolation=cv2.INTER_AREA); dk = cv2.resize(im, (W//s, H//s), interpolation=cv2.INTER_AREA).astype(np.float32).max(-1); base = cv2.GaussianBlur(h4, (0, 0), 14); cost = np.exp(np.clip((h4-base)/9, -3, 4))+np.clip((dk-60)/40, 0, 2)*.6+.05; pts = [(73.6135,18.3785),(73.640,18.3835),(73.676,18.389),(73.735,18.415),(73.768,18.4425),(73.786,18.4625),(73.815,18.482),(73.848,18.514),(73.861,18.530)]; ij = [(int((la1-b)/(la1-la)*H/s), int((a_-lo)/(lo1-lo)*W/s)) for a_, b in pts]; path = []
    for A, B in zip(ij[:-1], ij[1:]):
        D = {A: 0.}; pr = {}; Q = [(0., A)]
        while Q:
            d, u = heapq.heappop(Q)
            if u == B: break
            if d > D[u]: continue
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    v = (u[0]+dy, u[1]+dx)
                    if v != u and 0 <= v[0] < h4.shape[0] and 0 <= v[1] < h4.shape[1]:
                        nd = d+cost[v]*math.hypot(dx, dy)
                        if nd < D.get(v, 1e9): D[v] = nd; pr[v] = u; heapq.heappush(Q, (nd, v))
        seg = [B]
        while seg[-1] != A: seg.append(pr[seg[-1]])
        path += seg[::-1][:-1]
    path = np.array(path+[ij[-1]], float); path = np.stack([gaussian_filter(path[:, k], 2.0, mode='nearest') for k in (0, 1)], 1); pl = np.stack([lo+(path[:, 1]+.5)*s/W*(lo1-lo), la1-(path[:, 0]+.5)*s/H*(la1-la)], 1); return [h.astype(np.float32), c.astype(np.float32), z['box'], keep.astype(np.uint8), pl, np.array([len(pl)])]
def wide(): return cached(('wide', 5), _wide)
ZK = 2.2/100
def mapset(t, wet=0.0):
    h, c, box_, keep, pl, _ = wide(); lo, la, lo1, la1 = box_; H, W = h.shape; p = f'{CACHE}/widecol5.png'
    if not os.path.exists(p):
        v = c.max(-1); red = np.clip((c[..., 2]-c[..., 1]+2)/24, 0, 1)[..., None]; dk = np.clip((92-v)/36, 0, 1)[..., None]; gy = np.clip(1-(c.max(-1)-c.min(-1))/22, 0, 1)[..., None]*np.clip((v-85)/25, 0, 1)[..., None]; L = lambda q: np.array([int(q[i:i+2], 16)/255 for i in (5, 3, 1)], np.float32); c2 = L('#869c52')*(1-red)+L('#b0905f')*red; c2 = c2*(1-dk)+L('#3f5729')*dk; c2 = c2*(1-gy)+L('#b9ad98')*gy; loc = v/(cv2.GaussianBlur(v, (0, 0), 12)+1); q = c2*np.clip(.2+.8*loc, .55, 1.7)[..., None]; k = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), .8)[..., None]; q = q*(1-k)+L('#4b6a63')*k; q = cv2.resize(np.clip(q*255, 0, 255).astype(np.uint8), None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); cv2.imwrite(p+'.%d.png' % os.getpid(), q); os.replace(p+'.%d.png' % os.getpid(), p)
    s = 2; hh = h[::s, ::s]; yy, xx = np.meshgrid(np.arange(H)[::s], np.arange(W)[::s], indexing='ij'); LO, LA = lo+(xx+.5)/W*(lo1-lo), la1-(yy+.5)/H*(la1-la); X, Y = mpos(LO, LA); Z = (gaussian_filter(hh, .8)-550)*ZK
    def f(): n = N('map'); tc = n.tex(p, n.coord('UV')).outputs[0]; k = n.tex(p, n.coord('UV')); lk = n.add('Attribute', attribute_name='lk').outputs[2]; d = n.noise(6, 6, .7, n.coord('Object')); col = n.mix(n.math('MULTIPLY', n.ramp(d, .35, .7), .22), tc, srgb('#2e3b1e')); n.p(Base_Color=col, Roughness=n.math('SUBTRACT', .9, n.math('MULTIPLY', lk, .8))); n.bump(n.math('MULTIPLY', d, n.math('SUBTRACT', 1.0, lk)), .6, .12); return n.m
    o = gridm('map', X, Y, Z, pmat(('map',), f)); vsub(o, np.stack([(LO-lo)/(lo1-lo), (LA-la)/(la1-la)], -1), lk=keep[::s, ::s].astype(np.float32)); return o
def mz(lon, lat): h, _, b, *_r = wide(); H, W = h.shape; return float((h[int((b[3]-lat)/(b[3]-b[1])*H), int((lon-b[0])/(b[2]-b[0])*W)]-550)*ZK)
def rivline(t0, t1, w=1.3, col='#ff5a3c', a=0.0, b=1.0, es=2.2, lift=.55, name='rv'):
    """glowing flood line that runs down the real river from a to b (0 = Panshet, 1 = Pune)"""
    pl = wide()[4]; x, y = mpos(pl[:, 0], pl[:, 1]); z = np.array([mz(*q) for q in pl])+lift; z = np.minimum.accumulate(gaussian_filter(z, 3, mode='nearest')+.02); P = np.stack([x, y], 1); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True)+1e-9; N_ = np.stack([-T_[:, 1], T_[:, 0]], 1)*w/2; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; d /= d[-1]; V = [(*(p+s*n_), q) for p, n_, q in zip(P, N_, z) for s in (1, -1)]; n = len(P); o = mesh(name, V, [(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)], None, None, False, uv=[c for i in range(n-1) for c in ((d[i],0),(d[i+1],0),(d[i+1],1),(d[i],1))]); o['uvok'] = 1; o.visible_shadow = False; m = N(name); s = m.add('SeparateXYZ'); m.l.new(m.coord('UV'), s.inputs[0]); v = m.add('Value')
    for tt, q in ((t0, a), (t1, b+.001)): v.outputs[0].default_value = q; v.outputs[0].keyframe_insert('default_value', frame=F(tt))
    lin(m); ed = m.math('SUBTRACT', 1.0, m.math('MULTIPLY', m.math('ABSOLUTE', m.math('SUBTRACT', s.outputs[1], .5)), 2.0)); m.p(Base_Color=srgb(col), Emission_Color=m.mix(m.ramp(ed, .2, .9), srgb(col), srgb('#ffe0c0')), Emission_Strength=es*.6, Roughness=.4, Alpha=m.math('MULTIPLY', m.math('LESS_THAN', s.outputs[0], v.outputs[0]), m.ramp(ed, .0, .35))); m.m['fog'] = 1; o.data.materials.append(quiet(m.m)); return o
# ------------------------------------------------------------------ small props
def rebar(x0, x1, y0, y1, z, h=1.6, s=.45, seed=1, th_=.03):
    r = np.random.default_rng(seed); P = [(x, y, z+h/2*q) for x in np.arange(x0, x1+.01, s) for y in np.arange(y0, y1+.01, s) for q in [r.uniform(.75, 1.15)]]; return merged('rb', *CUBE, TRS(P, np.tile([th_,th_,h], (len(P), 1))), pbrm('rust_coarse_01', 1.0, '#a5663f', 1, .5))
def scaffold(x0, x1, y, z0, z1, d=1.3, sx=2.2, sz=2.0, seed=1):
    """bamboo poles tied with rope, planks"""
    r = np.random.default_rng(seed); m = simple('#a98a52', .7, name='bamb', bump=.3); g = empty('scf', (0,0,0))
    for yy in (y, y-d):
        [cyl('p', (x+r.normal(0,.05),yy,z0-1), (x+r.normal(0,.12),yy+r.normal(0,.08),z1+r.uniform(.3,1.4)), .055, m, g, 8, 0) for x in np.arange(x0, x1+.1, sx)]; [cyl('q', (x0-.5,yy,z+r.normal(0,.06)), (x1+.5,yy,z+r.normal(0,.06)), .045, m, g, 8, 0) for z in np.arange(z0+sz, z1+.1, sz)]
    [cyl('b', (x,y+.3,z), (x,y-d-.3,z), .04, m, g, 8, 0) for x in np.arange(x0, x1+.1, sx) for z in np.arange(z0+sz, z1+.1, sz)]; [box('pk', (x1-x0+.6,.28,.05), ((x0+x1)/2,y-.25-k*.33,z+.08), simple('#7d6340', .85, name='plank', bump=.4), g, .01) for z in np.arange(z0+sz, z1+.1, sz) for k in range(3)]; bake(g); return g
def heap(x, y, z, R=4.0, H=2.2, m=None, seed=1):
    a = np.linspace(-R*1.2, R*1.2, 60); X, Y = np.meshgrid(a, a); d = np.hypot(X, Y)/R; Z = H*np.maximum(0, 1-d)**.9*(1+.25*nz(X*9, Y*9, 12, 4, seed))+nz(X*9, Y*9, 5, 4, seed+1)*.12*(d < 1)-.2*(d >= 1); return gridm('heap', X+x, Y+y, Z+z, m or pbrm('brown_mud_03', 3, '#c4a585', .9, .8, .1, .6, 1.5))
def stones(x, y, z, n=160, R=5, s=.5, seed=2, hf=None):
    r = np.random.default_rng(seed); a, q = r.uniform(0, 2*PI, n), R*np.sqrt(r.uniform(0, 1, n)); X, Y = x+q*np.cos(a), y+q*np.sin(a); Z = (hf(X, Y) if hf else z)+np.maximum(0, 1-q/R)*s*2.2*r.uniform(0, 1, n); return boulders([(X[i],Y[i],Z[i]) for i in range(n)], s*r.lognormal(-.1, .35, n), pbrm('rock_face_03', 3, '#9a958c', .9, .8, .1, .4, 1.2), seed)
def lane(t, tz, W=6.4, n=6, seed=60, mark=None):
    """narrow street of an old peth along y, facades face each other; brown water rises"""
    a = np.arange(-60, 61, 1.0); X, Y = np.meshgrid(a*.25, a*1.2+20); gridm('ln', X, Y, nz(X, Y, 3, 4, 2)*.05, pbrm('brown_mud_03', 4, '#bfa78a', .9, .7, .05, .5, 1.3, None, True, .6))
    for s in (-1, 1):
        y = -14
        for i in range(n): w = 8.5+((i*37+seed*(s+2)) % 30)/10; h = house(seed+i*3+(0 if s < 0 else 31), w=w, d=10, fl=2+(i+(s > 0)) % 2); h.location = (s*W/2, y+w/2, 0); h.rotation_euler = (0,0,-s*PI/2); y += w+.15
    tm_ = temple((0,58,0), .8); flood(t, tz=tz, chop=.55, flow=(.1,3.0), foam=.35)
def floats(t, tz, P, v=(0,2.2), seed=3):
    """things the water carries away: cots, pots, planks, baskets"""
    r = np.random.default_rng(seed); W_ = simple('#6b4a2e', .7, name='fw', bump=.4); B_ = simple('#b0803a', .28, .9, name='brs'); K = simple('#a87d4a', .85, name='bsk', bump=.6)
    for i, (x, y) in enumerate(P):
        g = empty('flo', (x,y,0)); k = i % 4
        if k == 0: [box('c', (.07,1.8,.07), (s*.42,0,.05), W_, g, .01) for s in (-1, 1)]; [box('c', (.9,.07,.07), (0,s*.9,.05), W_, g, .01) for s in (-1, 1)]; box('m', (.8,1.7,.03), (0,0,.06), simple('#c4ae84', .95, name='cot', bump=.5), g, .01); [cyl('l', (sx*.42,sy*.9,-.3), (sx*.42,sy*.9,.35), .035, W_, g, 10, 0) for sx in (-1, 1) for sy in (-1, 1)]
        elif k == 1: revolve('pt', [(.001,-.16),(.15,-.13),(.20,0),(.15,.12),(.085,.17),(.12,.21),(.11,.21)], B_, g, 28, axis='Z')
        elif k == 2: [box('pl', (.22,2.1,.05), (j*.25,r.uniform(-.3,.3),.02), W_, g, .01, (0,0,r.normal(0,.12))) for j in range(3)]
        else: revolve('bk', [(.001,-.1),(.26,-.08),(.36,.12),(.33,.12),(.24,-.05)], K, g, 24, axis='Z')
        ph = r.uniform(0, 6); rz = r.uniform(0, 6); ks = np.arange(t[0], t[1]+.2, .2); zz = np.interp(ks, *zip(*tz)); keys(g, 'location', [(float(q), (x+v[0]*(q-t[0])+.15*math.sin(q*1.7+ph), y+v[1]*(q-t[0]), float(z)+.05*math.sin(q*3+ph))) for q, z in zip(ks, zz)]); keys(g, 'rotation_euler', [(float(q), (.10*math.sin(q*2.6+ph), .10*math.cos(q*2.1+ph), rz+.35*(q-t[0]))) for q in ks])
def modern(t, R=900):
    """Pune today: flats, trees, two bridges"""
    city(t, protos=[tower(i) for i in range(12)], keep=.30, trees_=3.2, wet=.1, R=R); flood(t, -6.2, c='#4a5f52', c2='#71806a', chop=.5, foam=0)
    for y in (0, 420):
        c = float(rc(y)); box('dk', (2*RW+70,15,1.5), (c,y,3.4), concrete('#cfccc4', 6), None, .1); box('rd', (2*RW+70,12,.1), (c,y,4.2), asphaltm()); [box('pa', (2*RW+70,.4,1.1), (c,y+s*7.2,4.7), concrete('#dedbd2', 5), None, .05) for s in (-1, 1)]; [box('pr', (2.2,11,13), (c+x,y,-3.5), concrete(), None, .2) for x in np.arange(-60, 61, 30)]
def dominoes(t0, t):
    """the chain: earth dam, stone dam, town; each knocks over the next"""
    fl = pbrm('brown_mud_03', 5, '#c0a688', .9, .6, .05, .6, 1.5); a = np.linspace(-60, 60, 90); X, Y = np.meshgrid(a, a); gridm('fl', X, Y, nz(X, Y, 25, 4, 3)*.5*np.clip((np.hypot(X, Y)-8)/20, 0, 1), fl); D_ = []
    M_ = [corem(0.0) if False else pbrm('dirt_aerial_02', 2.2, '#c08e68', .9, .9, .05, .8, 1.35), stonem(), plaster('#d2bb90', .7)]
    for i, (x, m, tx, col) in enumerate(zip((-3.0, 0.0, 3.0), M_, ('पानशेत','खडकवासला','पुणे'), (AMBER, BLUE, GREEN))):
        h = empty('dm', (x+.45,0,0)); b = box('b', (.9,3.6,5.2), (-.45,0,2.6), m, h, .09); 
        if i == 1: o = b
        sg_ = sign([(tx,1.0,col)], 1.75, (-.45,-2.02,4.3), 0, col, parent=h); D_.append(h)
        if i == 2: roof(1.5, 4.0, 5.2, .9, empty('rr', (-.45,0,0), h), tilem(), .25)
    F_ = [(t0, 46), (t0+.42, 46), (t0+.84, 84)]
    for h, (s, mx) in zip(D_, F_): d = .62 if mx < 80 else .75; keys(h, 'rotation_euler', [(s, (0,0,0))]+[(s+d*q, (0,math.radians(mx)*q**2.2,0)) for q in np.linspace(.1, 1, 10)]+[(s+d+.12, (0,math.radians(mx-2.5),0)), (s+d+.24, (0,math.radians(mx),0))], True)
    return D_

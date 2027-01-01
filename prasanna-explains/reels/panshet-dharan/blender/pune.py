"""Pune in 1961 (wadas with tiled roofs, lanes, the Mutha and its stone arch bridge), relief huts, and Pune today. metres; river flows towards -y along x = 0, old peths on +x, Deccan side on -x; streets at z = 0, river bed z = -8"""
from figures import *
RW = 62.0                        # half width between the banks
def pz(x, y): x = np.asarray(x, float); c = 30*np.sin(np.asarray(y, float)/260); d = np.abs(x-c); return np.interp(d, [0, 30, 48, RW, RW+14, RW+60], [-8.5, -8, -6.2, -1.6, -.3, 0])+nz(x, y, 40, 4, 2)*.5*(d < RW+10)+nz(x, y, 300, 3, 5)*1.2*(d > RW+20)
def rc(y): return 30*np.sin(np.asarray(y, float)/260)
def tilem(c='#8f4a30'):
    """Mangalore tiles: rows and rolls, moss and dark weathering"""
    def f():
        n = N('tile'); uv = n.coord('UV'); s = n.add('SeparateXYZ'); n.l.new(uv, s.inputs[0]); u, v = n.math('MULTIPLY', s.outputs[0], 1/.26), n.math('MULTIPLY', s.outputs[1], 1/.34); fu, fv = n.math('FRACT', u), n.math('FRACT', v); roll = n.math('SINE', n.math('MULTIPLY', fu, PI)); h = n.math('ADD', n.math('MULTIPLY', roll, .6), n.math('MULTIPLY', n.math('SUBTRACT', 1.0, fv), .7))
        cb = n.add('CombineXYZ'); n.set(cb.inputs[0], n.math('FLOOR', u)); n.set(cb.inputs[1], n.math('FLOOR', v)); n.set(cb.inputs[2], n.math('MULTIPLY', n.add('ObjectInfo').outputs['Random'], 50.)); wn = n.add('TexWhiteNoise'); n.l.new(cb.outputs[0], wn.inputs['Vector']); o = n.coord('Object'); a = n.noise(.55, 6, .7, o); rn = n.add('ObjectInfo').outputs['Random']
        col = n.mix(wn.outputs[0], srgb(c), srgb('#6b3422')); col = n.mix(n.math('MULTIPLY', rn, .75), col, srgb('#6a5344')); col = n.mix(n.math('MULTIPLY', n.ramp(a, .44, .64), .70), col, srgb('#2f2b25')); col = n.mix(n.math('MULTIPLY', n.ramp(n.noise(.9, 5, .7, n.coord('Object', (1,1,2))), .58, .72), .45), col, srgb('#5a6233')); col = n.mix(n.math('MULTIPLY', n.math('LESS_THAN', fv, .10), .55), col, srgb('#1c1512')); n.p(Base_Color=col, Roughness=.72); n.bump(h, .9, .05); return n.m
    return pmat(('tile', c), f)
def plaster(c='#d8c7a2', dirt=1.0, water=None):
    """old lime plaster: patches fallen off down to brick, damp at the foot; water = height of the brown flood mark"""
    def f():
        n = N('plas'); o = n.coord('Object'); cc, r, h = scan(n, 'concrete_wall_006', 3.2, None, 1, None, .35, 2.1); rn = n.add('ObjectInfo').outputs['Random']; base = n.mix(1.0, cc, n.mix(n.math('MULTIPLY', rn, .0), srgb(c), srgb(c)), 'MULTIPLY'); br, _, bh = scan(n, 'rock_wall_02', 1.5, '#a5654a', 1, None, .5, 1.2, False); q = n.noise(.55, 7, .72, o); k = n.ramp(q, .60, .625); col = n.mix(n.math('MULTIPLY', k, .9*dirt), base, br); s = n.add('SeparateXYZ'); n.l.new(o, s.inputs[0]); st = n.noise(1.0, 6, .7, n.coord('Object', (1.6,1.6,.14))); col = n.mix(n.math('MULTIPLY', n.ramp(st, .48, .70), .50*dirt), col, srgb('#57493a')); dm = n.math('SUBTRACT', 1.0, n.ramp(n.math('DIVIDE', n.math('ADD', s.outputs[2], n.math('MULTIPLY', q, .9)), 4.0), .12, .42)); col = n.mix(n.math('MULTIPLY', dm, .55*dirt), col, srgb('#4b4233'))
        if water: w = n.math('SUBTRACT', 1.0, n.ramp(n.math('DIVIDE', n.math('ADD', s.outputs[2], n.math('MULTIPLY', q, .12)), 8.0), water/8-.004, water/8+.004)); col = n.mix(n.math('MULTIPLY', w, .58), col, srgb('#7d5f41'))
        n.p(Base_Color=col, Roughness=.86); n.bump(n.mix(k, h, bh), .6, .03); return n.m
    return pmat(('plas', c, dirt, water), f)
def teak(c='#4b3222'):
    def f(): n = N('teak'); a = n.noise(1.0, 6, .7, n.coord('Object', (7,7,.8))); n.p(Base_Color=n.mix(n.ramp(a, .3, .7), srgb('#241711'), srgb(c)), Roughness=.6); n.bump(a, .5, .01); return n.m
    return pmat(('teak', c), f)
def roof(w, d, z, h, par, m, over=.75, hip=True):
    """hipped tile roof on a w x d plan; uv in metres along the slope"""
    a, b = w/2+over, d/2+over; long_x = w >= d; r = (a-b if long_x else b-a) if hip else (a if long_x else b); R = [(-r,0,z+h),(r,0,z+h)] if long_x else [(0,-r,z+h),(0,r,z+h)]; z0 = z-over*h/min(a, b)*.8; c = [(-a,-b,z0),(a,-b,z0),(a,b,z0),(-a,b,z0)]
    F_ = [(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)] if long_x else [(1,2,5,4),(3,0,4,5),(0,1,4),(2,3,5)]; V = c+R; uv = []
    for f in F_:
        p0, p1 = Vector(V[f[0]]), Vector(V[f[1]]); e = (p1-p0).normalized(); nr = (p1-p0).cross(Vector(V[f[2]])-p0).normalized(); up = nr.cross(e)
        for i in f: q = Vector(V[i])-p0; uv += [(q.dot(e), q.dot(up))]
    me = D().meshes.new('roof'); me.from_pydata(V, [], F_); me.uv_layers.new().data.foreach_set('uv', np.array(uv, np.float32).ravel()); me.materials.append(m); me.update(); o = link(D().objects.new('roof', me), par); o['uvok'] = 1
    box('ev', (2*a,2*b,.10), (0,0,z0-.07), teak('#3a281c'), par, 0); cyl('rg', R[0], R[1], .14, simple('#4a2a1e', .8, name='ridge'), par, 8, 0); return o
def house(seed=0, w=None, d=None, fl=None, lit=0.0, detail=True):
    """a wada street house, front on -y, origin at the middle of the front foot"""
    r = np.random.default_rng(seed); w = w or r.uniform(7.5, 13); d = d or r.uniform(9, 14); fl = fl or int(r.choice([2,2,3])); g = empty('hs', (0,0,0)); c = ['#cdb98f','#c2a683','#b9b49e','#a9bba6','#c79b78','#d0c4a4','#8fa5a8'][seed % 7]; W_ = plaster(c); T_ = teak(['#553a27','#3f4a3a','#5e4a34','#2f4650'][seed % 4]); H = fl*3.0+.3; cy = d/2; b = empty('hb', (0,cy,0), g)
    box('wl', (w,d,H), (0,0,H/2), W_, b, .03); box('pl', (w+.3,d+.3,.55), (0,0,.27), simple('#5d564b', .9, name='plinth', bump=.4), b, .04); roof(w, d, H, min(w, d)*.27, b, tilem(['#8f4a30','#7d4330','#96583a'][seed % 3]))
    dk = simple('#0e0c0b', .6, name='dkwin'); lg = glow('#ffb765', 2.2) if lit else dk; nb = max(3, int(w/2.3)); bx = np.linspace(-w/2+1.1, w/2-1.1, nb); fy = -d/2
    for f_ in range(fl):
        z = f_*3.0
        for i, x in enumerate(bx):
            if f_ == 0:
                big = i == nb//2; hw = .62 if big else .48; hh = 2.3 if big else 1.25; zc = .55+hh/2 if big else 1.95; box('op', (2*hw,.05,hh), (x,fy-.02,zc), dk, b, 0); [box('lf', (hw-.03,.06,hh-.06), (x+s*hw/2,fy-.06,zc), T_, b, .01) for s in (-1, 1)]; [box('fr', (.11,.14,hh+.2), (x+s*(hw+.05),fy-.06,zc), teak(), b, .01) for s in (-1, 1)]; box('ln', (2*hw+.45,.18,.16), (x,fy-.06,zc+hh/2+.08), teak(), b, .01)
            else:
                on = r.uniform() < lit; zc = z+1.75; box('op', (.92,.05,1.45), (x,fy-.02,zc), lg if on else dk, b, 0); [box('sh', (.46,.05,1.42), (x+s*.68,fy-.11,zc), T_, b, .008, (0,0,s*-.35)) for s in (-1, 1)]; [box('fr', (.09,.13,1.6), (x+s*.49,fy-.05,zc), teak(), b, 0) for s in (-1, 1)]; [box('br', (.022,.03,1.4), (x+q,fy-.05,zc), teak(), b, 0) for q in (-.24,0,.24)]; box('sl', (1.2,.2,.08), (x,fy-.08,zc-.78), teak(), b, 0)
        if f_:
            if seed % 3 != 1:      # wooden gallery on carved brackets
                box('gl', (w*.94,.95,.12), (0,fy-.46,z+.35), teak(), b, .01); [box('bk', (.14,.8,.14), (x,fy-.36,z+.02), teak(), b, .01, (.55,0,0)) for x in np.linspace(-w*.44, w*.44, nb+1)]; [box('ps', (.11,.11,2.3), (x,fy-.86,z+1.5), teak(), b, .01) for x in np.linspace(-w*.45, w*.45, nb+1)]; [box('rl', (w*.92,.05,.07), (0,fy-.88,z+zz), teak(), b, 0) for zz in (1.25,.55)]; merged('bl', *CUBE, TRS([(x,fy-.88,z+.55) for x in np.arange(-w*.44, w*.44, .17)], np.tile([.03,.03,.7], (len(np.arange(-w*.44, w*.44, .17)), 1))), teak(), b)
            box('bm', (w+.06,.16,.2), (0,fy-.03,z+.1), teak(), b, .01)
    for x in (-w/2+.12, w/2-.12): box('cp', (.22,.2,H), (x,fy-.04,H/2), teak(), b, .01)
    bake(g); return g
def block_proto(seed, lit=0.0):
    """house as one baked object for scatter()"""
    g = house(seed, lit=lit); m = [o for o in g.children_recursive if o.type == 'MESH']; 
    o = join(m, 'hp%d' % seed) if len(m) > 1 else m[0]; C.scene.collection.objects.unlink(o); o.parent = None; o.matrix_world = Matrix.Identity(4); return o
def temple(loc, s=1.0):
    g = empty('tm', loc); g.scale = (s,)*3; st = pbrm('rock_wall_02', 2, '#8d8880', 1, .6, .05, .25, 1.0); wh = plaster('#e8dfc8', .6); box('b', (7,9,4.5), (0,0,2.25), st, g, .05)
    for i in range(7): w = 4.6*(1-i/8.5)**.9; box('s', (w,w,1.5), (0,1,4.5+i*1.35), wh, g, .25); [box('m', (.5,.5,1.3), (sx*w*.42,1+sy*w*.42,5.2+i*1.35), wh, g, .15) for sx in (-1,1) for sy in (-1,1)]
    revolve('k', [(.001,0),(.5,.1),(.75,.5),(.5,.9),(.15,1.1),(.2,1.5),(.001,2.0)], simple('#c99a35', .25, .9, name='brass'), g, 20, (0,1,13.9), axis='Z'); cyl('fp', (0,1,15), (0,1,19), .04, teak(), g, 6, 0); mesh('fl', [(0,1,18.9),(1.9,1,18.2),(0,1,17.4)], [(0,1,2)], simple('#e8761a', .7, name='saffron'), g, False); return g
def arch_bridge(y=0.0, x0=None, x1=None, z=3.6, n=9, w=8.5, broken=None, parent=None):
    """stone arch bridge over the river, along x"""
    st = pbrm('rock_wall_02', 2.6, '#a49a88', 1, .7, .06, .35, 1.25, None, True, .1); c = float(rc(y)); x0 = c-RW-12 if x0 is None else x0; x1 = c+RW+12 if x1 is None else x1; g = parent or empty('ab', (0,y,0)); L = (x1-x0)/n; rA = L*.41; zs = z-1.5-rA*.95
    for i in range(n):
        if broken and i in broken: continue
        a = x0+i*L; cx = a+L/2; A = [(cx+rA*math.cos(t), zs+rA*.95*math.sin(t)) for t in np.linspace(0, PI, 17)]; P = [(a+L,-9.5),(a+L,z),(a,z),(a,-9.5),(cx-rA,-9.5)]+A[::-1]+[(cx+rA,-9.5)]
        n_ = len(P); from mathutils.geometry import tessellate_polygon; T = tessellate_polygon([[Vector((p[0],p[1],0)) for p in P]]); V = [(p[0],-w/2,p[1]) for p in P]+[(p[0],w/2,p[1]) for p in P]; mesh('ar', V, [tuple(t) for t in T]+[tuple(q+n_ for q in t[::-1]) for t in T]+[(k,(k+1) % n_,n_+(k+1) % n_,n_+k) for k in range(n_)], st, g, True, angle=40)
        for s in (-1, 1): prism('rg', [(cx+(rA+.55)*math.cos(t), zs+(rA*.95+.55)*math.sin(t)) for t in np.linspace(0, PI, 17)]+[(cx+rA*math.cos(t), zs+rA*.95*math.sin(t)) for t in np.linspace(PI, 0, 17)], s*(w/2+.06)-.08, s*(w/2+.06)+.08, pbrm('rock_wall_02', 3.5, '#c0b6a2', 1, .5, .04, .3, 1.3), g, 0); mesh('cw', [(a-1.0,s*w/2,-9.5),(a+1.0,s*w/2,-9.5),(a,s*(w/2+2.4),-9.5),(a-1.0,s*w/2,zs+1.5),(a+1.0,s*w/2,zs+1.5),(a,s*(w/2+1.6),zs+1.0),(a,s*w/2,zs+3.4)], [(0,2,5,3),(1,4,5,2),(3,5,6),(4,6,5)], st, g, False)
        [box('pp', (L+.02,.45,1.0), (cx,s*(w/2-.22),z+.5), st, g, .05) for s in (-1, 1)]; box('rd', (L+.02,w-.9,.1), (cx,0,z+.03), pbrm('aerial_mud_1', 6, '#a59480', .9, .5, .03, .6, 1.3), g, 0)
    bake(g); return g
SX, SY_ = 62.0, 74.0     # street grid
def city(t=(0,4), lit=0.0, trees_=1.0, R=900, near=None, night_=False, wet=.4, seed=4, leaf=('#33521c','#7f9a42'), nb=14, protos=None, keep=1.0):
    """ground, rows of wadas, trees"""
    def gm():
        n = N('pg'); o = n.coord('Object'); a = n.noise(.05, 6, .68, o); c1, _, h1 = scan(n, 'brown_mud_03', 7, '#cdb597', .9, None, .6, 1.6); c2, _, _ = scan(n, 'dirt_aerial_02', 21, '#c4a888', .9, None, .6, 1.5, False); c3, _, _ = scan(n, 'leafy_grass', 9, '#b8c486', .9, None, .9, 1.4, False); c = n.mix(n.ramp(a, .42, .58), c1, c2); s = n.add('SeparateXYZ'); n.l.new(n.add('NewGeometry').outputs['Position'], s.inputs[0]); bank = n.math('MULTIPLY', n.math('SUBTRACT', 1.0, n.ramp(n.math('ADD', .5, n.math('MULTIPLY', s.outputs[2], .1)), .40, .48)), n.ramp(n.noise(.06, 5, .7, o), .40, .55)); c = n.mix(bank, c, c3); n.p(Base_Color=c, Roughness=.85-.35*wet); n.bump(h1, .6, .05); return n.m
    a = np.arange(-R, R+1, 6.0); X, Y = np.meshgrid(a, a); gridm('pg', X, Y, pz(X, Y)-.02, pmat(('pg', wet), gm)); a = np.arange(-6000, 6001, 150.0); X, Y = np.meshgrid(a, a); H = nz(X, Y, 2600, 4, 8); gridm('pgf', X, Y, -3+np.clip((np.hypot(X, Y)-2200)/1500, 0, 1)*np.clip(H*220+50, 0, 190), pmat(('pg', wet), gm), ~((np.abs(X[:-1,:-1]+75) < R-150)&(np.abs(Y[:-1,:-1]+75) < R-150)))
    r = np.random.default_rng(seed); P, Rz, Ix, W_ = [], [], [], []
    for side in (1, -1):
        for i in range(0, int((R-RW-30)/SX)+1):
            for yr in np.arange(-R+30, R-30, SY_):
                xr = side*(RW+44+i*SX); 
                for (ox, oy, rz) in ((0,-SY_/2+8,0),(0,SY_/2-8,PI),(-SX/2+7,0,-PI/2),(SX/2-7,0,PI/2)):
                    L = (SX-16) if abs(ox) < 1 else (SY_-44); u = -L/2
                    while u < L/2-4:
                        w = r.uniform(8.5, 12.5); k = r.uniform(); q = (u+w/2); u += w+r.choice([.1,.1,.3,2.2])
                        if k > (.93 if side > 0 else .60): continue
                        dx, dy = (q, 0) if abs(ox) < 1 else (0, q); x, y = xr+ox+dx, yr+oy+dy; d = abs(x-rc(y))
                        if d < RW+22: continue
                        P.append((x, y, float(pz(x, y))-.1)); Rz.append(rz); Ix.append(r.integers(0, nb)); W_.append(w/10.3)
    P, Rz, Ix, W_ = np.array(P), np.array(Rz), np.array(Ix), np.array(W_); k = np.ones(len(P), bool)
    if near is not None: k = ~near(P[:, 0], P[:, 1])
    k &= np.random.default_rng(77).uniform(0, 1, len(P)) < keep
    pr = protos or [block_proto(40+i, lit) for i in range(nb)]; Ix = Ix % len(pr); scatter('hou', pr, P[k], np.clip(W_[k], .85, 1.2), Rz[k], Ix[k])
    if trees_:
        n = int(26000*trees_); x, y = r.uniform(-R, R, n), r.uniform(-R, R, n); d = np.abs(x-rc(y)); gx = np.abs((np.abs(x)-RW-44+SX/2) % SX-SX/2); gy = np.abs((y+R-30+SY_/2) % SY_-SY_/2); inn = (gx < 9)&(gy < 12); kk = np.where(d < RW+24, (d > RW-14)&(r.uniform(0, 1, n) < .55), (inn|(r.uniform(0, 1, n) < np.where(x < 0, .10, .02)))&(r.uniform(0, 1, n) < .5)); kk &= ~((np.abs(y) < 9)&(d < RW+30))
        if near is not None: kk &= ~near(x, y)
        grove(np.stack([x, y, pz(x, y)-.2], 1)[kk], r.uniform(.6, 1.35, kk.sum()), 'ptr', 4, 4200, 6, *leaf)
def flood(t, z=None, tz=None, m=None, **k):
    o = quad(-6000, 6000, -6000, 6000, 0, m or waterm(t, **dict(dict(c='#6b5236', c2='#8f7450', chop=1.5, flow=(.2,-5.0), foam=.05), **k)), 'flood'); o.location.z = z if z is not None else tz[0][1]
    if tz: keys(o, 'location', [(a, (0,0,b)) for a, b in tz], True)
    return o
# ------------------------------------------------------------------ after the flood
def nissen(loc, yaw=0.0, seed=0, L=11.0):
    """half-round hut of corrugated iron, door on -y"""
    def m_():
        n = N('corr'); s = n.add('SeparateXYZ'); n.l.new(n.coord('UV'), s.inputs[0]); w = n.math('SINE', n.math('MULTIPLY', s.outputs[0], 2*PI/.16)); o = n.coord('Object'); a = n.noise(.7, 6, .7, o); ru, _, _ = scan(n, 'rust_coarse_01', 2.5, '#b98058', .8, None, .8, 1.1); c = n.mix(n.ramp(a, .48, .66), srgb('#9fa9a6'), ru); c = n.mix(n.math('MULTIPLY', n.math('LESS_THAN', w, -.5), .35), c, srgb('#3b3a36')); n.p(Base_Color=c, Roughness=.48, Metallic=.45); n.bump(w, .8, .03); return n.m
    g = empty('nis', loc, None, (0,0,yaw)); R = 2.9; A = np.linspace(-.12, PI+.12, 25); V = [(R*math.cos(a), y, max(0, .35+R*math.sin(a))) for y in (-L/2, L/2) for a in A]; n = len(A); F_ = [(i, i+1, n+i+1, n+i) for i in range(n-1)]; uv = [c for i in range(n-1) for c in ((0,i*.36),(0,(i+1)*.36),(L,(i+1)*.36),(L,i*.36))]; mesh('sh', V, F_, pmat(('corr',), m_), g, True, uv=uv, angle=60)['uvok'] = 1
    gm = simple(['#8fb3ae','#c9c0a2','#a7b58c','#b7a48f'][seed % 4], .6, name='nisf%d' % (seed % 4), bump=.2)
    for s in (-1, 1): E = [(R*.985*math.cos(a), .35+R*.985*math.sin(a)) for a in A if .35+R*math.sin(a) > .0]; prism('en', [(E[0][0],0)]+E+[(E[-1][0],0)], s*(L/2-.1)-.03, s*(L/2-.1)+.03, gm, g, 0)
    dk = simple('#20262a', .5, name='nisd'); box('dr', (.95,.06,2.0), (0,-L/2+.03,1.0), simple('#4f6a7a', .5, name='nisdr'), g, .01); [box('wn', (.6,.06,.7), (s*1.45,-L/2+.03,1.45), dk, g, .01) for s in (-1, 1)]; box('st', (1.4,.7,.18), (0,-L/2-.3,.09), simple('#8a8378', .9, name='nst'), g, .02); [box('wd', (.05,.8,.6), (s*(R*.995),y,1.25), dk, g, 0) for s in (-1, 1) for y in (-3, 0, 3)]; bake(g); return g
def colony_block(loc, yaw=0.0, c='#d9c79c', n=4, fl=3):
    """plain three-storey housing board building with galleries"""
    g = empty('cb', loc, None, (0,0,yaw)); W_ = plaster(c, .45); L = n*6.0; box('b', (L,8,fl*3.1), (0,0,fl*1.55), W_, g, .03); wn = simple('#26343a', .2, name='cbw'); gr = simple('#3e6a55', .5, name='cbg')
    for f in range(fl):
        z = f*3.1; box('sl', (L+.2,1.5,.14), (0,-4.7,z+.05), simple('#b9b2a0', .8, name='cbs'), g, .01); box('pr', (L,.10,.95), (0,-5.4,z+.55), plaster('#c9b78d', .4), g, .01); [box('pl', (.25,.25,3.0), (x,-5.35,z+1.55), W_, g, .01) for x in np.linspace(-L/2+.15, L/2-.15, n+1)]
        for i in range(n): x = -L/2+3+i*6; box('d', (.95,.06,2.05), (x-1.6,-4.0,z+1.1), gr, g, 0); box('w', (1.3,.06,1.15), (x+.8,-4.0,z+1.6), wn, g, 0); box('w2', (1.3,.06,1.2), (x,4.0,z+1.6), wn, g, 0); box('ch', (1.7,.5,.07), (x,4.2,z+2.35), W_, g, 0)
    box('pa', (L+.3,8.3,.7), (0,0,fl*3.1+.3), W_, g, .02); [cyl('tk', (x,1,fl*3.1+.6), (x,1,fl*3.1+2.1), .75, simple('#1d1f22', .5, name='tank'), g, 16, .05) for x in (-L/4, L/4)]; bake(g); return g
def facade(base, cell=(3.4,3.2), sd=0):
    """modern flats: windows, slab lines and balcony shadows"""
    def f():
        n = N('fac'); s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); q = n.add('SeparateXYZ'); n.l.new(n.add('TexCoord').outputs['Normal'], q.inputs[0]); side = n.math('GREATER_THAN', n.math('ABSOLUTE', q.outputs[0]), .6); top = n.math('GREATER_THAN', n.math('ABSOLUTE', q.outputs[2]), .5); u = n.math('ADD', n.math('MULTIPLY', s.outputs[1], side), n.math('MULTIPLY', s.outputs[0], n.math('SUBTRACT', 1.0, side))); u = n.math('ADD', n.math('DIVIDE', u, cell[0]), 200.); v = n.math('DIVIDE', s.outputs[2], cell[1]); fu, fv = n.math('FRACT', u), n.math('FRACT', v); nt = n.math('SUBTRACT', 1.0, top)
        w = n.math('MULTIPLY', n.math('MULTIPLY', n.math('GREATER_THAN', fu, .22), n.math('LESS_THAN', fu, .78)), n.math('MULTIPLY', n.math('GREATER_THAN', fv, .30), n.math('LESS_THAN', fv, .80))); w = n.math('MULTIPLY', w, nt); sl = n.math('MULTIPLY', n.math('LESS_THAN', fv, .10), nt); bay = n.math('MULTIPLY', n.math('LESS_THAN', n.math('FRACT', n.math('DIVIDE', u, 3.0)), .33), nt); st = n.noise(1.0, 5, .7, n.coord('Object', (.5,.5,.05))); rn = n.add('ObjectInfo').outputs['Random']
        c = n.mix(n.math('MULTIPLY', rn, .5), srgb(base), srgb('#c9c2b4')); c = n.mix(n.math('MULTIPLY', bay, .35), c, srgb('#8d7d6c')); c = n.mix(n.math('MULTIPLY', n.ramp(st, .5, .75), .25), c, srgb('#6b645a')); c = n.mix(n.math('MULTIPLY', sl, .4), c, srgb('#5d5850')); c = n.mix(n.math('MULTIPLY', w, .92), c, srgb('#27343d')); n.p(Base_Color=c, Roughness=n.math('SUBTRACT', .85, n.math('MULTIPLY', w, .72))); n.bump(n.math('SUBTRACT', sl, w), .8, .25); return n.m
    return pmat(('fac', base, cell, sd), f)
def tower(seed):
    r = np.random.default_rng(seed); g = empty('tw', (0,0,-900)); fl = int(r.choice([5,7,7,11,12,16,20])); a, b = r.uniform(13, 22), r.uniform(13, 20); H = fl*3.2; m = facade(['#e6ddcb','#d9c9b0','#dfe3e2','#cf9f7e','#e9e4d8','#b9c6cb'][seed % 6], sd=seed); box('a', (a,b*.62,H), (0,0,H/2), m, g, .1); box('b', (a*.5,b,H-3.2*(seed % 2)), (a*.1,0,(H-3.2*(seed % 2))/2), m, g, .1); [box('bal', (2.6,1.5,.25), (s*a*.33,t*(b*.31+.7),3.2*f), simple('#cfc8ba', .8, name='bal'), g, 0) for f in range(1, fl) for s in (-1, 1) for t in (-1, 1)]; box('lr', (4,4,3.2), (0,0,H+1.5), m, g, .05); [cyl('tk', (x,y,H), (x,y,H+1.9), .9, simple('#1b2023', .5, name='tank'), g, 12, 0) for x, y in ((a*.3,b*.1),(-a*.3,-b*.1))]; C.view_layer.update(); o = join([q for q in g.children_recursive if q.type == 'MESH'], 'tw%d' % seed); C.scene.collection.objects.unlink(o); o.parent = None; o.matrix_world = Matrix.Identity(4); o.data.transform(Matrix.Translation((0,0,0))); return o

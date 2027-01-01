"""props for the story shots: money (one bundle = 100 notes of Rs 100 = Rs 10,000), clock, calendar, papers, market produce, stove, steam"""
from world import *
import json
SJ = json.load(open(os.path.dirname(os.path.abspath(__file__))+'/shots.json')); CUTS = {k: tuple(v) for k, v in SJ['cuts'].items()}; NOW = ['s01']
def w(txt, end=False):
    for t, a, e, s in SJ['words']:
        if s == NOW[0] and txt in t: return e if end else a
    raise KeyError((NOW[0], txt))
def _note():
    """plain Rs 100 note: no portrait, no emblem, not a copy of real money"""
    def dr(d, Fn, im):
        W, H = 1024, 460; d.rectangle((0,0,W,H), fill='#b9b2d6')
        for i in range(0, W+H, 14): d.line((i,0,i-H,H), fill='#aea6cf', width=3)
        for k in range(24): d.ellipse((420-k*8,230-k*8,420+k*8,230+k*8), outline='#8d84b8', width=2)
        d.rectangle((14,14,W-15,H-15), outline='#6b6399', width=6); d.ellipse((335,145,505,315), fill='#9a91c4', outline='#5d558c', width=5); d.text((420,238), '₹', font=Fn(130), fill='#453d73', anchor='mm'); d.text((806,335), '₹१००', font=Fn(118), fill='#4a3f86', anchor='mm'); d.text((130,95), '१००', font=Fn(80), fill='#4a3f86', anchor='mm'); d.text((890,90), '१००', font=Fn(80), fill='#4a3f86', anchor='mm'); d.rectangle((612,16,626,H-17), fill='#5a8f7a')
    return paint('note100', (1024,460), dr)
env.note_tex = _note
R0 = (0, .9, .90)         # middle of the thela top in the world
def at(p, o=R0): return (p[0]+o[0], p[1]+o[1], p[2]+o[2])
def camL(ks, lens=45, f=5.6, focus=None, o=R0): return cam([(k[0], at(k[1], o), at(k[2], o)) for k in ks], lens, f, None if focus is None else at(focus, o))
AM, RD, GN, BL, WH = AMBER, RED, GREEN, SKY, WHITE
POPS = []
def tag(lines, wd, loc, col=AM, t=None, o=None, yaw=0.0, pitch=0.0, out=None):
    """small dark sign standing in the scene"""
    t is not None and POPS.append(t)
    L = [(x, 1.0, WHITE) if isinstance(x, str) else x for x in lines]; p = loc if o is None else at(loc, o); e = sign(L, wd, p, yaw, col, t=t, out=out, pitch=pitch)
    for q in e.children_recursive: q.visible_shadow = wd < .6 and q.visible_shadow
    return e
def bun(p, rot=0.0, par=None, th=1.0): o = env.bundle((0,0,0), rot, par); o.location = p; o.scale = (1,1,th); return o
def piles(n, o=(0,0,0), par=None, cols=5, seed=1, h=3, dx=.165, dy=.080):
    """n bundles in neat-ish piles, h high; returns them in counting order"""
    q = R(seed); L = []
    for i in range(n): k = i//h; c, r = sorted(range(cols), key=lambda j: abs(j-(cols-1)/2))[k % cols], k//cols; L.append(bun((o[0]+(c-(cols-1)/2)*dx+q.uniform(-.004,.004), o[1]+r*dy+q.uniform(-.004,.004), o[2]+(i % h)*.0222), q.uniform(-.09,.09), par))
    return L
def drop(o, t, h=.25, d=.16):
    p = Vector(o.location)
    for u in (0, .35, .7, 1): o.location = p+Vector((0,0,h*(1-u*u))); o.keyframe_insert('location', frame=F(t+d*u))
    vis(o, [(CUTS[NOW[0]][0]-9, False), (t, True)]) if t > CUTS[NOW[0]][0] else None
def slide(o, t, to, d=.45):
    p = Vector(o.location)
    for i in range(9): u = i/8; o.location = p+Vector(to)*(u*u); o.keyframe_insert('location', frame=F(t+d*u))
def clock(loc, r=.17, ks=None, wedge=None, parent=None):
    """steel wall clock; ks = [(sec, hour as a float)]"""
    e = empty('clk', loc, parent, (PI/2,0,0))
    def dr(d, Fn, im):
        S = 1200; d.ellipse((0,0,S-1,S-1), fill='#f3efe4')
        if wedge: d.pieslice((190,190,S-190,S-190), wedge[0]*30-90, wedge[1]*30-90, fill='#f4b52c')
        for i in range(60): a = i*PI/30; q = 545; l = 44 if i % 5 == 0 else 20; d.line((S/2+q*math.sin(a),S/2-q*math.cos(a),S/2+(q-l)*math.sin(a),S/2-(q-l)*math.cos(a)), fill='#1a1a1c', width=13 if i % 5 == 0 else 5)
        for i in range(1, 13): a = i*PI/6; d.text((S/2+430*math.sin(a),S/2-430*math.cos(a)+8), ''.join('०१२३४५६७८९'[int(c)] for c in str(i)), font=Fn(135), fill='#1a1a1c', anchor='mm')
        d.text((S/2,S*.66), 'Tarun Udyojak', font=Fn(54), fill='#8a1f1f', anchor='mm')
    pic(paint('clk' + (str(wedge[0]) if wedge else ''), (1200,1200), dr), 2*r*.93, 2*r*.93, (0,0,.004), (0,0,0), e, 0, .5); revolve('rim', [(r*.90,.0),(r*.93,.018),(r,.022),(r*1.05,.010),(r*1.05,-.03),(.001,-.03)], steel_(.2, '#b8a27a', dents=.1), e, 96, axis='Z'); g = revolve('gl', [(.001,.017),(r*.92,.015)], glass('#ffffff', .05), e, 64, axis='Z'); g.visible_shadow = False
    K = simple('#141416', .4); H = empty('hh', (0,0,.007), e); M = empty('mh', (0,0,.010), e); box('h', (.013*r/.17,r*.52,.002), (0,r*.20,0), K, H, .0008); box('m', (.008*r/.17,r*.80,.002), (0,r*.32,0), K, M, .0008); cyl('c', (0,0,.004), (0,0,.014), r*.045, simple('#a31d1d', .35), e, 24)
    for t, h in ks or [(0, 7)]:
        for o, a in ((H, -h*PI/6), (M, -h*2*PI)): o.rotation_euler = (0,0,a); o.keyframe_insert('rotation_euler', index=2, frame=F(t))
    return e
def paper(name, wh, draw, ww, hh, loc, rz=0.0, parent=None, curl=.006, rough=.75):
    """sheet lying on a table, slightly curled"""
    png = paint(name, wh, draw); V, Fc, U = [], [], []; nx, ny = 14, 10; q = R(len(name))
    for j in range(ny+1):
        for i in range(nx+1): u, v = i/nx, j/ny; V.append(((u-.5)*ww, (v-.5)*hh, curl*((2*u-1)**4+(2*v-1)**4)+.0008*math.sin(9*u+5*v)))
    for j in range(ny):
        for i in range(nx): Fc.append((j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i)); U += [i/nx,j/ny,(i+1)/nx,j/ny,(i+1)/nx,(j+1)/ny,i/nx,(j+1)/ny]
    def f(): n = N('pp'); t = n.tex(png, n.coord('UV')); g = n.noise(9, 6, .7); n.p(Base_Color=n.mix(n.math('MULTIPLY', n.ramp(g, .5, .8), .25), t.outputs[0], srgb('#a08a62')), Roughness=rough); n.bump(n.noise(30, 5, .6), .25, .001); return n.m
    me = D().meshes.new(name); me.from_pydata(V, [], Fc); me.uv_layers.new().data.foreach_set('uv', U); me.polygons.foreach_set('use_smooth', [True]*len(Fc)); me.materials.append(pmat(('ppr', png), f)); o = link(D().objects.new(name, me), parent); o.location = loc; o.rotation_euler = (0,0,rz); o['uvok'] = 1; return o
def galla(loc, parent=None, rz=0.0, W=.34, Dp=.24, H=.10, lid=True):
    e = empty('gal', loc, parent, (0,0,rz)); m = paintm('#1f5b3a', wear=.7, size=.35); t = .003
    for s, l in (((W,Dp,t),(0,0,t/2)),((W,t,H),(0,-Dp/2,H/2)),((W,t,H),(0,Dp/2,H/2)),((t,Dp,H),(-W/2,0,H/2)),((t,Dp,H),(W/2,0,H/2)),((t,Dp-.01,H*.8),(W*.12,0,H*.4))): box('gb', s, l, m, e, .001)
    for s, l in (((W+.008,.008,.008),(0,-Dp/2,H)),((W+.008,.008,.008),(0,Dp/2,H)),((.008,Dp,.008),(-W/2,0,H)),((.008,Dp,.008),(W/2,0,H))): box('gr', s, l, m, e, .002)
    if lid:
        q = empty('ld', (0,Dp/2,H), e, (-1.75,0,0)); box('gl_', (W+.01,Dp+.01,t), (0,-Dp/2,0), m, q, .001)
        def dr(d, Fn, im): d.text((500,200), 'गल्ला', font=Fn(270), fill='#f3dfa0', anchor='mm'); d.text((500,420), 'Tarun Udyojak', font=Fn(96), fill='#f3dfa0', anchor='mm')
        pic(paint('gallat', (1000,520), dr), .24, .125, (0,-Dp/2,-.0035), (PI,0,0), q, 0, .6)
    return e
def calendar(loc, W=.62, parent=None):
    """printed wall calendar; returns (empty, cell centre function)"""
    e = empty('cal', loc, parent); H = W*1.28; dig = lambda i: ''.join('०१२३४५६७८९'[int(c)] for c in str(i))
    def dr(d, Fn, im):
        d.rectangle((0,0,1000,1280), fill='#f6f1e3'); d.rectangle((0,0,1000,250), fill='#a51f1f'); d.text((500,118), 'महिना', font=Fn(170), fill='#ffe9b0', anchor='mm'); d.text((500,218), 'Tarun Udyojak', font=Fn(52), fill='#ffe9b0', anchor='mm')
        for i in range(30): c, r = i % 6, i//6; x, y = 40+c*154, 290+r*190; d.rectangle((x,y,x+148,y+182), outline='#b9ad90', width=4); d.text((x+74,y+80), dig(i+1), font=Fn(105), fill='#a51f1f' if i % 7 == 6 else '#23232a', anchor='mm')
    poster('cal', (1000,1280), dr, W, H, (0,-.004,0), parent=e, dirt=.12, bend=.004); cyl('cr', (-W/2,-.006,H/2), (W/2,-.006,H/2), .008, steel_(.3), e, 12); cyl('nl', (0,0,H/2+.05), (0,-.02,H/2+.05), .004, rustm(.1), e, 8); [tube('st', [(s*W*.3,-.006,H/2),(0,-.012,H/2+.05)], .0012, simple('#d8d0c0', .8), e, 1) for s in (-1,1)]
    k = W/1000; return e, lambda i: (((40+((i-1) % 6)*154+74)-500)*k, -.012, (640-(290+((i-1)//6)*190+95))*k)
def pentick(e, p, t, s=.032): o = tube('tk', [(-s*.6,0,s*.05),(-s*.15,0,-s*.5),(s*.75,0,s*.75)], s*.085, simple('#c4141c', .45), e, 1, False); o.location = p; vis(o, [(CUTS[NOW[0]][0]-9, False), (t, True)]); return o
def stem_(): return simple('#6f9a45', .5, name='stm')
_B = {}
def bunch(loc, rot=(0,0,0), kind='k', seed=0, parent=None, s=1.0):
    """tied bunch of kothimbir (k) or pudina (p); stems along +y, about 26 cm"""
    k = (kind, seed % 3)
    if k not in _B:
        q = R(seed % 3+(9 if kind == 'p' else 0)); V, Fc = [], []; n0 = 0; V2, F2 = [], []
        for _ in range(64):
            a = q.uniform(0,6.28); r = math.sqrt(q.uniform(0,1)); d = np.array([math.cos(a)*r*.075, 0, math.sin(a)*r*.055+.012]); L = q.uniform(.17,.27); b = np.array([math.cos(a)*r*.014, -.05, math.sin(a)*r*.014]); P_ = [b+(np.array([d[0]*u**1.6, L*u, d[2]*u**1.6])) for u in (0,.33,.66,1)]
            k0 = len(V2)
            for p in P_: V2 += [tuple(p+np.array(x)*.0012) for x in ((1,0,0),(-.5,0,.87),(-.5,0,-.87))]
            F2 += [(k0+3*i+j,k0+3*i+(j+1) % 3,k0+3*i+3+(j+1) % 3,k0+3*i+3+j) for i in range(3) for j in range(3)]
            for _l in range(13):
                u = q.uniform(.45,1.06); p = b+np.array([d[0]*u**1.6, L*u, d[2]*u**1.6])+q.normal(size=3)*.010; sz = q.uniform(.006,.012)*(1.25 if kind == 'p' else 1); nn = q.normal(size=3)*.8+np.array([0,.2,1]); nn /= np.linalg.norm(nn); g = q.uniform(0,6.28); u1 = np.cross(nn, [math.cos(g),math.sin(g),0]); u1 /= np.linalg.norm(u1); w1 = np.cross(nn, u1); m = 9
                rad = lambda t: (1+.42*math.cos(3*t)) if kind == 'k' else (1.25-.55*abs(math.sin(t)))
                V.append(tuple(p-nn*.002)); V += [tuple(p+(u1*math.cos(t)+w1*math.sin(t))*sz*rad(t)+nn*q.uniform(-.001,.002)) for t in np.linspace(0,6.28,m,endpoint=False)]; Fc += [(n0,n0+1+i,n0+1+(i+1) % m) for i in range(m)]; n0 += m+1
        def lf():
            n = N('lf'); o = n.coord('Object'); c = n.mix(n.ramp(n.noise(70, 4), .32, .68), srgb('#1f5a16' if kind == 'k' else '#17491a'), srgb('#5da032' if kind == 'k' else '#3f8a35')); n.p(Base_Color=c, Roughness=.42, Specular_IOR_Level=.4); tl = n.add('BsdfTranslucent'); n.set(tl.inputs[0], c); mx = n.add('MixShader'); mx.inputs[0].default_value = .35; n.l.new(n.b.outputs[0], mx.inputs[1]); n.l.new(tl.outputs[0], mx.inputs[2]); n.l.new(mx.outputs[0], n.out.inputs[0]); return n.m
        a = D().meshes.new('bun'+kind); a.from_pydata(V, [], Fc); a.materials.append(pmat(('leaf', kind), lf)); a.polygons.foreach_set('use_smooth', [True]*len(Fc)); b_ = D().meshes.new('bst'); b_.from_pydata(V2, [], F2); b_.materials.append(stem_()); _B[k] = (a, b_)
    e = empty('bch', loc, parent, rot); e.scale = (s,)*3; [link(D().objects.new('bch', m), e) for m in _B[k]]; revolve('tie', [(.0155,-.004),(.018,0),(.0155,.004)], simple('#c23a2a', .6), e, 16, (0,0,0)); return e
def onions(loc, n=90, bx=(.26,.20), seed=3, parent=None):
    model('yellow_onion', None, (0,0,-50)); me = next(v for k, v in __import__('world')._M.items() if k[0] == 'yellow_onion')[0][0][0]; e = empty('on', loc, parent); q = R(seed)
    for p in heap_xf(n, bx, seed, .037): o = link(D().objects.new('on', me), e); o.location = p[:3]; o.rotation_euler = p[3:]; o.scale = (q.uniform(.85,1.05),)*3
    return e
def flame(loc, r=.09, parent=None, t0=0, t1=3):
    e = empty('flm', loc, parent); m = quiet(emis('#3f7bff', 7)); m2 = quiet(emis('#ffb066', 5)); q = R(2); revolve('br', [(r*.4,0),(r*1.05,0),(r*1.1,.02),(r*.95,.035),(r*.4,.03)], rustm(.2), e, 40, axis='Z')
    for i in range(22):
        a = i*2*PI/22; o = revolve('fl', [(.0065,0),(.0085,.010),(.005,.028),(.0004,.046)], m if i % 5 else m2, e, 10, (r*math.cos(a),r*math.sin(a),.034), axis='Z'); o.rotation_euler = (-.5*math.sin(a),.5*math.cos(a),0); o.visible_shadow = False
        for t in np.arange(t0, t1, .10): o.scale = (1,1,q.uniform(.75,1.3)); o.keyframe_insert('scale', frame=F(t))
    light('POINT', at((0,0,.06), loc), 3, '#6f9bff', .05); return e
def steam(loc, wd=.30, h=.55, t=(0,3), op=.35, yaw=0.0, n_=3, seed=0):
    """soft drifting steam on a few see-through cards"""
    for i in range(n_):
        def f():
            n = N('stm%d' % i); tc = n.add('TexCoord'); mp = n.add('Mapping'); n.l.new(tc.outputs['UV'], mp.inputs[0]); mp.inputs['Scale'].default_value = (1.6,1.1,1)
            for tt in t: mp.inputs['Location'].default_value = (seed*3.1+i*2.7, -(tt-t[0])*.42, (tt-t[0])*.12); mp.inputs['Location'].keyframe_insert('default_value', frame=F(tt))
            for fc in fcurves(n.t):
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'
            z = n.noise(2.6, 5, .6, mp.outputs[0]); s = n.add('SeparateXYZ'); n.l.new(tc.outputs['UV'], s.inputs[0]); X, Y = s.outputs[0], s.outputs[1]; ex = n.math('MULTIPLY', n.math('MULTIPLY', X, n.math('SUBTRACT', 1, X)), 4); ey = n.math('MULTIPLY', n.math('MULTIPLY', n.math('SUBTRACT', 1, Y), n.math('MINIMUM', n.math('MULTIPLY', Y, 7), 1)), 1.0); a = n.math('MULTIPLY', n.math('MULTIPLY', n.ramp(z, .46, .74), n.math('MULTIPLY', ex, ex)), n.math('MULTIPLY', ey, op))
            em = n.add('Emission'); em.inputs[0].default_value = srgb('#fff4e4'); em.inputs[1].default_value = .85; tr = n.add('BsdfTransparent'); mx = n.add('MixShader'); n.set(mx.inputs[0], a); n.l.new(tr.outputs[0], mx.inputs[1]); n.l.new(em.outputs[0], mx.inputs[2]); n.l.new(mx.outputs[0], n.out.inputs[0]); return quiet(n.m)
        me = D().meshes.new('stm'); me.from_pydata([(-wd/2,0,0),(wd/2,0,0),(wd/2,0,h),(-wd/2,0,h)], [], [(0,1,2,3)]); me.uv_layers.new().data.foreach_set('uv', [0,0,1,0,1,1,0,1]); me.materials.append(f()); o = link(D().objects.new('stm', me)); o.location = (loc[0]+(i-1)*wd*.1, loc[1]+(i-1)*.05, loc[2]); o.rotation_euler = (0,0,yaw); o['uvok'] = 1; o.visible_shadow = False; o.visible_glossy = False; o.visible_diffuse = False
def pilemesh(pts, m, name='pm'): return mesh(name, pts[0], pts[1], m, None, True)
def marigold(p0, p1, sag=.25, n=34, parent=None):
    def f(): n_ = N('mg'); oi = n_.add('ObjectInfo'); c = n_.mix(n_.math('GREATER_THAN', oi.outputs['Random'], .5), srgb('#f07a08'), srgb('#f7b50c')); c = n_.mix(n_.ramp(n_.noise(120, 3), .4, .7), c, srgb('#a83c02')); n_.p(Base_Color=c, Roughness=.7, Sheen_Weight=.3); n_.bump(n_.noise(150, 3, .7), 1.0, .008); return n_.m
    V, Fc = ico(3); V = np.asarray(V, float); V = V*(1+.10*np.sin(V[:, 0]*17+V[:, 1]*13)*np.sin(V[:, 2]*19))[:, None]*[.034,.034,.022]
    if 'mgm' not in _B: me = D().meshes.new('mg'); me.from_pydata(V.tolist(), [], np.asarray(Fc).tolist()); me.materials.append(pmat(('mari',), f)); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); _B['mgm'] = me
    a, b = Vector(p0), Vector(p1); q = R(n)
    for i in range(n+1): u = i/n; o = link(D().objects.new('mg', _B['mgm']), parent); o.location = a.lerp(b, u)-Vector((0,0,sag*4*u*(1-u))); o.rotation_euler = tuple(q.uniform(0,6.28,3)); o.scale = (q.uniform(.85,1.15),)*3
def fairy(p0, p1, sag=.3, n=40, r=.012, es=30):
    a, b = Vector(p0), Vector(p1); m = [quiet(emis(c, es)) for c in ('#ffcf7a','#ffb84a','#ffe2ae')]
    if 'fb' not in _B: V, Fc = ico(1); me = D().meshes.new('fb'); me.from_pydata(np.asarray(V).tolist(), [], np.asarray(Fc).tolist()); _B['fb'] = me
    for i in range(n+1): u = i/n; me = _B.setdefault(('fb', i % 3), None) or _B['fb'].copy(); (len(me.materials) == 0) and me.materials.append(m[i % 3]); _B[('fb', i % 3)] = me; o = link(D().objects.new('fb', me)); o.location = a.lerp(b, u)-Vector((0,0,sag*4*u*(1-u))); o.scale = (r,)*3; o.visible_shadow = False
def drips(x0, x1, y, z, h, a, b, n=26, seed=1):
    """water running off the tarp edge"""
    q = R(seed); m = simple('#dfe9ee', .05, spec=.8, coat=1)
    for i in range(n):
        x = q.uniform(x0, x1); per = q.uniform(.30,.55); t = a-q.uniform(0,per)
        o = revolve('dp', [(.0003,.02),(.0018,-.004),(.0026,-.012),(.0016,-.018),(.0002,-.020)], m, None, 8, (x,y,z), axis='Z')
        while t < b+.1:
            for u in (0,.33,.66,1): o.location = (x,y,z-h*u*u); o.keyframe_insert('location', frame=F(t+per*.8*u))
            t += per



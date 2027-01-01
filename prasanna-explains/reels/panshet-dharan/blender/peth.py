"""old Pune in detail, seen from the air: courtyard wadas, street rows, terraces with washing, tin sheds, ghats, palms, people, carts. metres; same river as pune.py"""
from storm import *
def patch(n, o, s1=.35, s2=1.3): return n.noise(s1, 5, .72, o), n.noise(s2, 4, .7, o)
def roofm(k=0):
    """photo of clay tiles, metre-true, with replaced patches, rain streaks down the slope, soot, moss; lighter or darker per house"""
    def f():
        n = N('rooft'); uv = n.coord('UV'); nm, sz, tn = (('clay_roof_tiles_02', 3.0, '#c79a80'), ('roof_tiles_14', 3.4, '#d8a088'), ('clay_roof_tiles_03', 3.6, '#b98a74'))[k]; t = n.tex(PH+nm+'_diff.jpg', n.coord('UV', 1/sz), True).outputs[0]; h = n.tex(PH+nm+'_disp.jpg', n.coord('UV', 1/sz), False).outputs[0]; rn = n.add('ObjectInfo').outputs['Random']; o = n.coord('Object'); mp = n.add('VectorMath', operation='ADD'); n.l.new(o, mp.inputs[0]); cb = n.add('CombineXYZ'); n.set(cb.inputs[0], n.math('MULTIPLY', rn, 97.)); n.l.new(cb.outputs[0], mp.inputs[1]); q = mp.outputs[0]; a, b = patch(n, q); c = n.mix(1.0, t, srgb(tn), 'MULTIPLY'); hs = n.add('HueSaturation'); n.set(hs.inputs['Value'], n.math('ADD', .85, n.math('MULTIPLY', rn, .95))); n.set(hs.inputs['Saturation'], n.math('ADD', .62, n.math('MULTIPLY', n.math('FRACT', n.math('MULTIPLY', rn, 7.)), .42))); n.set(hs.inputs['Color'], c); c = hs.outputs[0]
        c = n.mix(n.math('MULTIPLY', n.ramp(a, .47, .60), .62), c, srgb('#33271f')); c = n.mix(n.math('MULTIPLY', n.ramp(b, .60, .66), .55), c, srgb('#c77a55')); s = n.add('SeparateXYZ'); n.l.new(uv, s.inputs[0]); cs = n.add('CombineXYZ'); n.set(cs.inputs[0], n.math('MULTIPLY', s.outputs[0], 1.6)); n.set(cs.inputs[1], n.math('MULTIPLY', s.outputs[1], .16)); n.set(cs.inputs[2], n.math('MULTIPLY', rn, 40.)); st = n.noise(1.0, 5, .7, cs.outputs[0]); c = n.mix(n.math('MULTIPLY', n.ramp(st, .52, .68), .5), c, srgb('#211b17')); c = n.mix(n.math('MULTIPLY', n.ramp(n.noise(.55, 6, .75, q), .57, .68), .5), c, srgb('#57602f')); n.p(Base_Color=c, Roughness=.74); n.bump(h, 1.0, .08); return n.m
    return pmat(('rooft', k), f)
def wallm(k=0):
    """lime wash in the colours of the old city, peeling down to brick, rain streaks, damp foot"""
    def f():
        n = N('wallp'); o = n.coord('Object'); rn = n.add('ObjectInfo').outputs['Random']; c1, _, h1 = scan(n, 'worn_plaster_wall', 4.6, None, 1, None, .35, 1.9); r = n.add('ValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; E_ = r.color_ramp.elements; P = ['#efe6cf','#e3cf9f','#d9b68a','#c9d3c2','#9fbcc4','#e2b7a0','#f2ecdf','#cdb58c','#b4c6a4','#dfc7b8']; [E_.new(i/len(P)) for i in range(1, len(P)-1)]
        for i, c in enumerate(P): E_[i].position = i/len(P); E_[i].color = srgb(c)
        n.set(r.inputs[0], n.math('FRACT', n.math('ADD', n.math('MULTIPLY', rn, 13.7), k*.31))); c = n.mix(1.0, c1, r.outputs[0], 'MULTIPLY'); c = n.mix(.30, c, r.outputs[0]); br, _, bh = scan(n, 'rough_plaster_brick_02', 2.6, '#d08a6a', .9, None, 1.1, 1.5, False); a, b = patch(n, o, .5, 1.6); kk = n.ramp(a, .59, .62); c = n.mix(n.math('MULTIPLY', kk, .9), c, br); st = n.noise(1.0, 5, .72, n.coord('Object', (2.2,2.2,.18))); c = n.mix(n.math('MULTIPLY', n.ramp(st, .50, .68), .6), c, srgb('#4b4136')); s = n.add('SeparateXYZ'); n.l.new(o, s.inputs[0]); c = n.mix(n.math('MULTIPLY', n.math('SUBTRACT', 1.0, n.ramp(n.math('DIVIDE', s.outputs[2], 5.0), .05, .35)), .6), c, srgb('#473a2d')); n.p(Base_Color=c, Roughness=.86); n.bump(n.mix(kk, h1, bh), .7, .04); return n.m
    return pmat(('wallp', k), f)
def tinm():
    def f(): n = N('tin'); uv = n.coord('UV'); s = n.add('SeparateXYZ'); n.l.new(uv, s.inputs[0]); w = n.math('SINE', n.math('MULTIPLY', s.outputs[0], 2*PI/.10)); ru, _, _ = scan(n, 'rust_coarse_01', 2.2, '#c58a5e', .8, None, .9, 1.2); a = n.noise(.6, 6, .72, n.coord('Object')); pn = n.math('FRACT', n.math('DIVIDE', s.outputs[0], .8)); c = n.mix(n.ramp(a, .44, .60), srgb('#a9aeaa'), ru); c = n.mix(n.math('MULTIPLY', n.math('LESS_THAN', pn, .04), .6), c, srgb('#2a2522')); n.p(Base_Color=c, Roughness=.5, Metallic=.35); n.bump(w, .7, .03); return n.m
    return pmat(('tin',), f)
def flatm():
    def f(): n = N('flat'); c, _, h = scan(n, 'worn_plaster_wall', 5, '#b5a894', .9, None, .4, 1.3); a = n.noise(.5, 6, .72, n.coord('Object')); n.p(Base_Color=n.mix(n.math('MULTIPLY', n.ramp(a, .44, .62), .7), c, srgb('#39342c')), Roughness=.85); n.bump(h, .5, .03); return n.m
    return pmat(('flatr',), f)
CC = ['#c8452f','#e9b93a','#2f6f8f','#f1ece0','#3f7f4f','#b8447a','#ef8a3a','#5b4b8a']
class Bld:
    """collects boxes and roof faces per material, builds one object"""
    def __init__(s, seed): s.r = np.random.default_rng(seed); s.g = empty('b', (0,0,0)); s.B = {}; s.Q = {}
    def box(s, m, c, z, rz=0.0): s.B.setdefault(m.name, (m, []))[1].append((c, z, rz))
    def face(s, m, V, d=None):
        """polygon with uv in metres; d = index pair of the eave edge"""
        V = [Vector(v) for v in V]; e = (V[1]-V[0]).normalized(); nr = (V[1]-V[0]).cross(V[2]-V[0]).normalized(); up = nr.cross(e); s.Q.setdefault(m.name, (m, []))[1].append((V, [((q-V[0]).dot(e), (q-V[0]).dot(up)) for q in V]))
    def done(s, name):
        ob = []
        for m, L in s.B.values(): c, z, rz = (np.array([l[i] for l in L], float) for i in range(3)); ob.append(merged('bx', *CUBE, TRS(c-z*np.array([0,0,.5]), z, rz), m))
        for m, L in s.Q.values():
            V, F_, U = [], [], []
            for P, uv in L: F_.append(tuple(range(len(V), len(V)+len(P)))); V += [tuple(p) for p in P]; U += uv
            o = mesh('rf', V, F_, m, None, False, uv=U); o['uvok'] = 1; ob.append(o)
        C.view_layer.update(); o = join(ob, name) if len(ob) > 1 else ob[0]; C.scene.collection.objects.unlink(o); o.parent = None; o.matrix_world = Matrix.Identity(4); return o
    def wall(s, p0, p1, H, fl, wm, th=.3, bal=False, shop=False):
        """wall from p0 to p1, outside on the right-hand side, with shuttered windows, sills, beams and maybe a gallery"""
        p0, p1 = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(p1-p0); e = (p1-p0)/L; o_ = np.array([e[1], -e[0]]); rz = math.atan2(e[1], e[0]); at = lambda u, d, z: (*(p0+e*u+o_*d), z); T_ = teak(['#5b3d27','#44604e','#3c5f74','#7a4b2c'][s.r.integers(0, 4)]); D_ = simple('#15110e', .7, name='dkop'); fr = teak('#4b3222'); s.box(wm, at(L/2, -th/2, H/2), (L, th, H), rz); nb = max(1, int(L/2.1))
        for f in range(fl):
            z = f*3.0
            if f: s.box(fr, at(L/2, .03, z+.08), (L, .10, .18), rz)
            for i in range(nb):
                u = (i+.5)*L/nb; 
                if s.r.uniform() < .07: continue
                if f == 0 and shop: s.box(D_, at(u, .01, 1.25), (L/nb*.74, .05, 2.3), rz); s.box(T_, at(u, .55, 2.55), (L/nb*.86, 1.1, .06), rz); continue
                zc, hh, w = (1.15, 2.1, 1.05) if f == 0 and i == nb//2 else (z+1.7, 1.35, .88); s.box(D_, at(u, .01, zc), (w, .05, hh), rz); op = s.r.uniform() < .7
                for q in (-1, 1): s.box(T_, at(u+q*w*(.78 if op else .25), .05, zc), (w*.5, .05, hh), rz)
                s.box(fr, at(u, .07, zc-hh/2-.05), (w+.25, .2, .08), rz); s.box(fr, at(u, .12, zc+hh/2+.08), (w+.4, .34, .07), rz)
            if f and bal:
                s.box(fr, at(L/2, .5, z+.10), (L*.96, 1.0, .12), rz); s.box(fr, at(L/2, .97, z+1.05), (L*.96, .07, .08), rz)
                for u in np.arange(.3, L-.2, .30): s.box(fr, at(u, .97, z+.6), (.045, .045, .9), rz)
                for u in np.linspace(.3, L-.3, nb+1): s.box(fr, at(u, .95, z+1.45), (.12, .12, 2.8), rz)
                if s.r.uniform() < .6:
                    for u in s.r.uniform(.6, L-.6, 4): s.box(simple(CC[s.r.integers(0, 8)], .8, name='clo'), at(u, 1.02, z+.72), (.8, .03, .9), rz)
    def ridge(s, a, b, w=.34): a, b = np.array(a, float), np.array(b, float); n = max(1, int(np.linalg.norm(b-a)/.9)); m = simple('#c4b296', .85, name='mortar', bump=.4); [s.tri_cap(m, a+(b-a)*i/n, a+(b-a)*(i+1)/n, w) for i in range(n)]
    def tri_cap(s, m, a, b, w):
        d = b-a; d /= np.linalg.norm(d); sd = np.cross(d, [0,0,1]); sd /= np.linalg.norm(sd)+1e-9; u = np.array([0,0,.13]); A = [a-sd*w/2-u*.3, a+u, a+sd*w/2-u*.3]; B = [b-sd*w/2-u*.3, b+u, b+sd*w/2-u*.3]; s.face(m, [A[0], B[0], B[1], A[1]]); s.face(m, [A[1], B[1], B[2], A[2]])
def wada(seed):
    """courtyard mansion: four wings with a ridge roof round an open chowk"""
    b = Bld(seed); r = b.r; W, D_ = r.uniform(17, 23), r.uniform(18, 25); q = r.uniform(4.6, 5.8); fl = int(r.choice([2,2,3])); H = fl*3+.3; wm = wallm(seed % 5); rm = roofm(seed % 3); a, c = W/2, D_/2; O = [(-a,-c),(a,-c),(a,c),(-a,c)]; I = [(-a+q,-c+q),(a-q,-c+q),(a-q,c-q),(-a+q,c-q)]
    for i in range(4): b.wall(O[i], O[(i+1) % 4], H, fl, wm, bal=(i == 0), shop=(i == 0 and seed % 2 == 0)); b.wall(I[(i+1) % 4], I[i], H, fl, wm, bal=True)
    ov = .85; h = q*.36; zo = H-.25; mid = [( math.copysign(abs(x)-q/2, x), math.copysign(abs(y)-q/2, y)) for x, y in O]; sg_ = lambda p, d: (math.copysign(abs(p[0])+d, p[0]), math.copysign(abs(p[1])+d, p[1]))
    for i in range(4):
        j = (i+1) % 4; e0, e1 = sg_(O[i], ov), sg_(O[j], ov); m0, m1 = mid[i], mid[j]; k0, k1 = sg_(I[i], -ov), sg_(I[j], -ov); b.face(rm, [(*e0, zo), (*e1, zo), (*m1, zo+h+.3), (*m0, zo+h+.3)]); b.face(rm, [(*k1, zo), (*k0, zo), (*m0, zo+h+.3), (*m1, zo+h+.3)]); b.ridge((*m0, zo+h+.33), (*m1, zo+h+.33)); b.ridge((*e0, zo+.04), (*m0, zo+h+.33), .28)
    b.box(flatm(), (0,0,.1), (W-2*q, D_-2*q, .25)); b.box(simple('#8a6a4c', .9, name='tuls'), (0,0,.7), (.8,.8,1.2)); b.box(simple('#3f6a2c', .8, name='tull'), (0,0,1.5), (.55,.55,.6)); return b.done('wd%d' % seed)
def gable(b, W, D_, H, rm, ov=.8, k=.40, cx=0, cy=0):
    a, c = W/2+.12, D_/2+ov; h = (D_/2)*k; z0 = H-.25; b.face(rm, [(cx-a,cy-c,z0),(cx+a,cy-c,z0),(cx+a,cy,z0+h+.4),(cx-a,cy,z0+h+.4)]); b.face(rm, [(cx+a,cy+c,z0),(cx-a,cy+c,z0),(cx-a,cy,z0+h+.4),(cx+a,cy,z0+h+.4)]); b.ridge((cx-a,cy,z0+h+.43), (cx+a,cy,z0+h+.43)); return z0, h
def rowhouse(seed):
    b = Bld(seed); r = b.r; W, D_ = r.uniform(7.5, 12), r.uniform(9, 12.5); fl = int(r.choice([1,2,2,2,3])); H = fl*3+.3; wm = wallm(seed % 5); a, c = W/2, D_/2; O = [(-a,-c),(a,-c),(a,c),(-a,c)]; [b.wall(O[i], O[(i+1) % 4], H, fl, wm, bal=(i == 0 and seed % 3 != 0), shop=(i == 0 and seed % 2 == 0)) for i in range(4)]; z0, h = gable(b, W, D_, H, roofm(seed % 3)); [b.face(wm, [(s_*a,-s_*c,H-.1),(s_*a,s_*c,H-.1),(s_*a,0,z0+h+.3)]) for s_ in (-1, 1)]
    w2 = W*r.uniform(.5, .95); b.box(wm, (0,c+1.9,1.35), (w2,3.8,2.7)); b.face(tinm(), [(w2/2+.3,c+4.2,2.6),(-w2/2-.3,c+4.2,2.6),(-w2/2-.3,c-.1,3.5),(w2/2+.3,c-.1,3.5)])
    if seed % 4 == 1: x = r.uniform(-a*.4, a*.4); b.box(wm, (x,-c*.45,z0+h*.75), (1.7,1.8,1.5)); b.face(roofm(1), [(x-1.1,-c*.45-1.2,z0+h*.75+.6),(x+1.1,-c*.45-1.2,z0+h*.75+.6),(x+1.1,-.2,z0+h+.9),(x-1.1,-.2,z0+h+.9)])
    return b.done('rh%d' % seed)
def terrace(seed):
    b = Bld(seed); r = b.r; W, D_ = r.uniform(8, 12), r.uniform(9, 13); fl = int(r.choice([2,2,3])); H = fl*3.1+.2; wm = wallm(seed % 5); a, c = W/2, D_/2; O = [(-a,-c),(a,-c),(a,c),(-a,c)]; [b.wall(O[i], O[(i+1) % 4], H, fl, wm, bal=(i == 0)) for i in range(4)]; b.box(flatm(), (0,0,H), (W,D_,.2))
    for x, y, w, d in ((0,-c,W+.2,.18),(0,c,W+.2,.18),(-a,0,.18,D_),(a,0,.18,D_)): b.box(wm, (x,y,H+.5), (w,d,1.0))
    b.box(wm, (a-1.5,c-1.7,H+1.3), (2.6,3.0,2.5)); b.face(tinm(), [(a-3.1,c-3.5,H+2.5),(a+.1,c-3.5,H+2.5),(a+.1,c+.1,H+2.85),(a-3.1,c+.1,H+2.85)])
    for i in range(3): y = -c+1.4+i*1.5; [b.box(simple(CC[r.integers(0, 8)], .85, name='clo'), (x,y,H+1.25), (r.uniform(.7, 1.5),.03,r.uniform(.8, 1.2))) for x in np.arange(-a+1.2, a-3.4, 1.35) if r.uniform() < .8]
    [b.box(simple('#3a3430', .7, .2, name='drum'), (a-.9,-c+.9+i*.9,H+.6), (.6,.6,.95)) for i in range(2)]; return b.done('tc%d' % seed)
def shed(seed): b = Bld(seed); r = b.r; W, D_ = r.uniform(6, 13), r.uniform(5, 8); wm = wallm(3); b.box(wm, (0,0,1.5), (W,D_,3.0)); [b.box(simple('#15110e', .7, name='dkop'), (x,-D_/2-.02,1.2), (1.5,.05,2.2)) for x in np.arange(-W/2+1.3, W/2-1, 2.4)]; gable(b, W, D_, 3.1, tinm(), .6, .34); return b.done('sh%d' % seed)
def folk(seed):
    """very small person for aerial shots"""
    r = np.random.default_rng(seed); g = empty('f', (0,0,0)); wh = ['#d8ceb8','#5b4a3a','#8f8468','#3f4652'][seed % 4]; sari = CC[seed % 8]; wo = seed % 3 == 1; m1 = simple(sari if wo else wh, .85, name='fk1'+(sari if wo else wh)); m2 = simple(sari if wo else ['#e3dac6','#a5713f','#5f7488','#8a3f34','#c9b98f','#4f6a52'][seed % 6], .85, name='fk2%d' % (seed % 24)); sk = simple('#6b4630', .6, name='fks'); hd = simple('#17120f' if wo else ['#f4efe4','#e07a2a','#17120f'][seed % 3], .8, name='fkh%d' % (seed % 6)); revolve('l', [(.001,.0),(.24 if wo else .15,.02),(.20,.5),(.18,.92),(.001,.95)], m1, g, 8, axis='Z'); revolve('t', [(.001,.9),(.20,.92),(.27,1.25),(.24,1.42),(.05,1.5),(.001,1.5)], m2, g, 8, axis='Z'); revolve('h', [(.001,1.47),(.11,1.53),(.13,1.62),(.10,1.68)], sk, g, 8, axis='Z'); revolve('c', [(.15,1.62),(.15,1.71),(.08,1.79),(.001,1.77)], hd, g, 8, axis='Z'); [cyl('a', (s_*.26,0,1.38), (s_*.34,-.16,.95), .06, sk, g, 6, 0) for s_ in (-1, 1)]
    if seed % 4 == 1: revolve('p', [(.001,1.76),(.16,1.82),(.18,1.94),(.08,2.05),(.001,2.05)], simple('#b0793f', .4, .6, name='pot'), g, 10, axis='Z')
    C.view_layer.update(); o = join([q for q in g.children_recursive if q.type == 'MESH'], 'fk%d' % seed); C.scene.collection.objects.unlink(o); o.parent = None; o.matrix_world = Matrix.Identity(4); return o
def cart(seed=0):
    """bullock cart with two bullocks, along x"""
    g = empty('ct', (0,0,0)); w = teak('#6b4a30'); hay = simple('#c2a45c', .95, name='hay', bump=.6); box('b', (2.6,1.3,.12), (0,0,1.0), w, g, 0); [box('s', (2.6,.05,.5), (0,s*.65,1.25), w, g, 0) for s in (-1, 1)]; [box('w', (1.5,.08,.12), (0,s*.8,.72), w, g, 0, (0,a,0)) for s in (-1, 1) for a in (0, .785, 1.57, 2.36)]; [tube('wr', [(.74*math.cos(q),s*.8,.74+.74*math.sin(q)) for q in np.linspace(0, 2*PI, 17)], .06, w, g, 1) for s in (-1, 1)]; cyl('p', (1.2,0,1.0), (3.9,0,1.15), .06, w, g, 6, 0)
    if seed % 2: revolve('h', [(.001,1.0),(.75,1.05),(.8,1.5),(.5,2.0),(.001,2.1)], hay, g, 10, axis='Z')
    for s in (-1, 1):
        m = simple(['#e4dccb','#b89a78'][seed % 2], .8, name='ox%d' % (seed % 2)); box('ob', (1.5,.55,.7), (3.1,s*.55,1.05), m, g, .18); box('oh', (.55,.28,.32), (4.15,s*.55,1.25), m, g, .08); [box('ol', (.13,.13,.8), (3.1+x,s*.55+y,.4), m, g, 0) for x in (-.55,.55) for y in (-.17,.17)]; [tube('hn', [(4.15,s*.55+y*.1,1.4),(4.1,s*.55+y*.25,1.65),(4.2,s*.55+y*.2,1.85)], .03, w, g, 1) for y in (-1, 1)]
    C.view_layer.update(); o = join([q for q in g.children_recursive if q.type == 'MESH'], 'ct%d' % seed); C.scene.collection.objects.unlink(o); o.parent = None; o.matrix_world = Matrix.Identity(4); return o
def palm(seed):
    r = np.random.default_rng(seed); g = empty('pl', (0,0,0)); H = r.uniform(9, 14); bx, by = r.uniform(-1.5, 1.5, 2); P = [(bx*(q**2), by*(q**2), H*q) for q in np.linspace(0, 1, 9)]; tube('t', P, .17, simple('#7a6a56', .9, name='ptk', bump=.5), g, 2); V, F_ = [], []; top = np.array(P[-1]); nf = 17
    for i in range(nf):
        a = i*2.399; el = r.uniform(-.35, 1.0); L = r.uniform(3.0, 4.2); d = np.array([math.cos(a), math.sin(a), 0]); sd = np.array([-math.sin(a), math.cos(a), 0]); q = np.linspace(0, 1, 15); S = top+d*(q*L*math.cos(el*.8))[:, None]+np.array([0,0,1])*((math.sin(el)*q-1.25*q**2)*L*.75)[:, None]
        for k in range(1, 15):
            for s_ in (-1, 1): w = .85*math.sin(PI*min(1, .15+q[k]*.9))+.1; b0 = len(V); V += [S[k-1], S[k-1]+(S[k]-S[k-1])*.34, S[k]+sd*s_*w+np.array([0,0,-.35*w])+d*.15]; F_.append((b0, b0+1, b0+2))
    mesh('fr', V, F_, leafmat('#3c5a24', '#8a9a4a', 9), g, False); C.view_layer.update(); o = join([q for q in g.children_recursive if q.type == 'MESH'], 'plm%d' % seed); C.scene.collection.objects.unlink(o); o.parent = None; o.matrix_world = Matrix.Identity(4); return o
def warp(x, y): return x+24*np.sin(y/205+1)+13*np.sin((x+y)/128), y+17*np.sin(x/180)+9*np.sin((x-y)/95)
def wyaw(x, y): (x0, y0), (x1, y1) = warp(x-2, y), warp(x+2, y); return np.arctan2(y1-y0, x1-x0)
def pz2(x, y): x, y = np.asarray(x, float), np.asarray(y, float); d = np.abs(x-rc(y))+nz(x, y, 55, 4, 14)*9+nz(x, y, 9, 3, 15)*1.6; return np.interp(d, [0, 30, 48, RW, RW+14, RW+60], [-8.5, -8, -6.2, -1.6, -.3, 0])+nz(x, y, 40, 4, 2)*.5*(d < RW+10)+nz(x, y, 300, 3, 5)*1.2*(d > RW+20)+nz(x, y, 4, 3, 19)*.12
def groundm(wet=.3):
    def f():
        n = N('pgh'); o = n.coord('Object'); a, b = n.noise(.035, 6, .70, o), n.noise(.25, 5, .72, o); p = n.add('SeparateXYZ'); n.l.new(n.add('NewGeometry').outputs['Position'], p.inputs[0]); A = lambda k: n.add('Attribute', attribute_name=k).outputs[2]; c1, _, h1 = scan(n, 'dirt_floor', 7, '#c9a98a', .9, None, .7, 1.05); c2, _, _ = scan(n, 'brown_mud', 9, '#c8a585', .9, None, 1.1, 1.6); g1, _, h2 = scan(n, 'leafy_grass', 7, '#b9c67a', .9, None, .95, 1.5); g2, _, _ = scan(n, 'sparse_grass', 12, '#c8cb90', .9, None, .9, 1.6); soil = n.mix(n.ramp(b, .42, .58), c1, c2); soil = n.mix(n.math('MULTIPLY', n.ramp(a, .5, .66), .5), soil, srgb('#6b5039')); gr = n.mix(n.ramp(b, .40, .62), g1, g2); k = n.ramp(n.math('ADD', A('green'), n.math('MULTIPLY', n.math('SUBTRACT', n.noise(.11, 6, .75, o), .5), .9)), .38, .62); c = n.mix(k, soil, gr); z = n.math('ADD', p.outputs[2], n.math('MULTIPLY', b, 1.0)); w = n.math('SUBTRACT', 1.0, n.ramp(n.math('DIVIDE', n.math('ADD', z, 6.0), 6.0), .28, .50)); c = n.mix(n.math('MULTIPLY', w, .70), c, srgb('#33261b')); n.p(Base_Color=c, Roughness=n.math('SUBTRACT', .9-.2*wet, n.math('MULTIPLY', w, .4))); n.bump(n.mix(k, h1, h2), .8, .12); return n.m
    return pmat(('pgh', wet), f)
def farm():
    """farmland and scrub to the horizon"""
    def f(): n = N('farm'); o = n.coord('Object'); vo = n.add('TexVoronoi'); vo.inputs['Scale'].default_value = .0065; n.set(vo.inputs['Vector'], n.coord('Object', (1,1.7,1), (0,0,.4))); s = n.add('SeparateColor'); n.l.new(vo.outputs['Color'], s.inputs[0]); c = n.mix(s.outputs[0], srgb('#5f7434'), srgb('#9a8a55')); c = n.mix(n.ramp(s.outputs[1], .55, .6), c, srgb('#7f5f42')); g, _, _ = scan(n, 'aerial_grass_rock', 130, '#b8c088', .9, None, .9, 1.4); c = n.mix(.5, c, g); c = n.mix(.55, c, srgb('#3f5c26')); a = n.noise(.004, 7, .7, o); c = n.mix(n.ramp(a, .48, .58), c, srgb('#3a4d22')); n.p(Base_Color=c, Roughness=.95); return n.m
    return pmat(('farm',), f)
def ghat(y0, y1, side=1, z0=-7.5, z1=.25, n=17):
    """stone steps down to the river, following the bank"""
    st = pbrm('stone_brick_wall_001', 3.0, '#cbb79c', .9, .8, .06, .5, 2.1); ys = np.arange(y0, y1+.1, 3.0); V, F_ = [], []; m = len(ys); R_ = []
    for i in range(n): d = RW-25+i*1.45; z = z0+(z1-z0)*i/(n-1); R_ += [(d-.0, z-(z1-z0)/(n-1)), (d, z)]; R_ += [(d+1.45, z)]
    R_ += [(RW+22, z1-.3)]; k = len(R_)
    for d, z in R_: V += [(float(rc(y))+side*d, y, z) for y in ys]
    F_ = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j)[::-side] for i in range(k-1) for j in range(m-1)]; mesh('gh', V, F_, st, None, False)
    for y in (y0, (y0+y1)/2, y1): x = float(rc(y))+side*(RW-1); cyl('gt', (x,y,-7), (x,y,2.2), 2.1, st, None, 10, .1); revolve('gd', [(.001,0),(2.2,0),(2.3,.3),(1.5,1.3),(.3,1.9),(.1,2.6),(.001,2.7)], wallm(1), None, 12, (x,y,2.2), axis='Z')
def farz(X, Y): q = np.hypot(X, Y); H = nz(X, Y, 2300, 6, 8); return -4+np.clip((q-2600)/2400, 0, 1)*np.clip(H*420+150+np.abs(nz(X, Y, 700, 5, 3))*120, 0, 520)+105*np.exp(-((X-900)**2+(Y-1500)**2)/230**2)*(1+.25*nz(X, Y, 160, 4, 2))
def oldcity(t, R=900, trees_=1.0, seed=4, folk_=1.0, keep=1.0, near=None):
    a = np.arange(-R, R+1, 3.0); X, Y = np.meshgrid(a, a); Zg = pz2(X, Y); dg = np.abs(X-rc(Y)); green = np.where(X < rc(Y), np.clip((dg-RW+12)/20, 0, 1)*.62, .18+.5*np.exp(-((dg-RW-8)/14)**2)); path_ = np.exp(-((X-rc(Y)+RW+34+9*np.sin(Y/47))/3.2)**2)+np.exp(-((X-rc(Y)+RW+70+14*np.sin(Y/63))/2.2)**2)*(X < 0)+np.exp(-((Y-2+6*np.sin(X/40))/4.5)**2)*(X < rc(0)-RW); green = green*(1-np.clip(path_, 0, 1)); vsub(gridm('pg', X, Y, Zg, groundm()), None, green=green); a = np.arange(-9000, 9001, 75.0); X, Y = np.meshgrid(a, a); gridm('pgf', X, Y, farz(X, Y), farm(), ~((np.abs(X[:-1,:-1]+60) < R-130)&(np.abs(Y[:-1,:-1]+60) < R-130)))
    r = np.random.default_rng(seed); A_, B_ = [], []       # (x, y, yaw, kind)
    for side in (1, -1):
        for i in range(0, int((R-RW-30)/SX)+1):
            for yr in np.arange(-R+30, R-30, SY_):
                xr = side*(RW+44+i*SX); dens = .97 if side > 0 else .34
                if side > 0 or r.uniform() < .3: [A_.append((xr+ox, yr+oy, r.choice([0, PI/2, PI, -PI/2]))) for ox, oy in ((0,-7+r.uniform(-3, 3)),) if r.uniform() < dens]
                for (ox, oy, rz) in ((0,-SY_/2+9,0),(0,SY_/2-9,PI),(-SX/2+8,0,-PI/2),(SX/2-8,0,PI/2)):
                    L = (SX-16) if abs(ox) < 1 else (SY_-40); u = -L/2
                    while u < L/2-4:
                        w = r.uniform(8.2, 11.5); q_ = u+w/2; u += w+r.choice([.1,.1,.2,1.6]); dx, dy = (q_, 0) if abs(ox) < 1 else (0, q_)
                        if r.uniform() < dens: B_.append((xr+ox+dx, yr+oy+dy, rz, r.uniform()))
    def put(L): L = np.array(L, float); x, y = warp(L[:, 0], L[:, 1]); yaw = L[:, 2]+wyaw(L[:, 0], L[:, 1]); k = (np.abs(x-rc(y)) > RW+27)&(np.abs(x) < R-10)&(np.abs(y) < R-10)&(r.uniform(0, 1, len(x)) < keep)&~((np.abs(y) < 11)&(np.abs(x-rc(y)) < RW+60)); k &= True if near is None else ~near(x, y); return x[k], y[k], yaw[k], L[k]
    x, y, w, _ = put(A_); P = [wada(200+i) for i in range(6)]; scatter('wd', P, np.stack([x, y, pz2(x, y)-.3], 1), r.uniform(.92, 1.08, len(x)), w, r.integers(0, 6, len(x))); occ = [(x, y, 13.)]
    x, y, w, L = put(B_); P = [rowhouse(300+i) for i in range(12)]+[terrace(400+i) for i in range(4)]+[shed(500+i) for i in range(2)]; ix = np.where(L[:, 3] < .76, r.integers(0, 12, len(x)), np.where(L[:, 3] < .94, r.integers(12, 16, len(x)), r.integers(16, 18, len(x)))); scatter('rw', P, np.stack([x, y, pz2(x, y)-.25], 1), r.uniform(.94, 1.1, len(x)), w, ix); occ.append((x, y, 8.))
    from scipy.spatial import cKDTree; T1, T2 = (cKDTree(np.stack(o[:2], 1)) for o in occ); free = lambda x, y, m=0.: (T1.query(np.stack([x, y], 1))[0] > 13+m)&(T2.query(np.stack([x, y], 1))[0] > 7.2+m)
    tr = R*.95; n = int(15000*trees_); x, y = r.uniform(-tr, tr, n), r.uniform(-tr, tr, n); d = np.abs(x-rc(y)); k = free(x, y, -.5)&(d > RW-4)&~((np.abs(y) < 9)&(d < RW+30))&(r.uniform(0, 1, n) < np.where(d < RW+26, .9, np.where(x < rc(y), .75, .30))); x, y = x[k], y[k]; s = r.uniform(.7, 1.75, len(x)); C.scene['lf'] = 1; g = r.uniform(0, 1, len(x)); PP = np.stack([x, y, pz2(x, y)-.2], 1)
    for i, (c1, c2) in enumerate((('#2c4a1a', '#7c9a40'), ('#31501f', '#5f7f35'), ('#3d5220', '#a0a04c'))): k = (g*3).astype(int) == i; grove(PP[k], s[k], 'pt%d' % i, 3, 15000, 6+i, c1, c2)
    n = int(120000*trees_); x, y = r.uniform(-500, 500, n), r.uniform(-500, 500, n); d = np.abs(x-rc(y)); k = free(x, y, 1.)&(d > RW-2)&((d < RW+30)|(x < rc(y)))&(nz(x, y, 30, 4, 3) > -.15); grove(np.stack([x, y, pz2(x, y)-.1], 1)[k], r.uniform(.05, .24, k.sum())**1.15, 'bsh', 3, 2600, 9, '#4f6a28', '#a3ac58', ls=1.3)
    x, y = r.uniform(-900, 5200, 130000), r.uniform(-900, 5200, 130000); k = (np.maximum(np.abs(x), np.abs(y)) > R)&(nz(x, y, 420, 5, 31) > -.06); grove(np.stack([x, y, farz(x, y)-.5], 1)[k], r.uniform(1.0, 2.2, k.sum()), 'fgr', 3, 2200, 11, '#2f4a1c', '#6f8a3a')
    n = int(15000*folk_); x, y = r.uniform(-420, 420, n), r.uniform(-420, 420, n); d = np.abs(x-rc(y)); k = free(x, y, .8)&(d > RW+10)&(r.uniform(0, 1, n) < np.where(x > rc(y), .8, .12)); xb = np.r_[x[k], rc(0)+r.uniform(-RW, RW, 70)]; yb = np.r_[y[k], r.uniform(-3, 3, 70)]; zb = np.r_[pz2(x[k], y[k]), np.full(70, 3.7)]; m = len(xb); scatter('folk', [folk(i) for i in range(12)], np.stack([xb, yb, zb], 1), r.uniform(.92, 1.06, m), r.uniform(0, 6, m), r.integers(0, 12, m)); k = np.where(r.uniform(0, 1, len(x)) < .016)[0]; k = k[free(x[k], y[k], 1.5)&(d[k] > RW+14)]; xb, yb = np.r_[x[k], rc(0)-22, rc(0)+30], np.r_[y[k], -1.8, 1.8]; zb = np.r_[pz2(x[k], y[k]), 3.7, 3.7]; scatter('cart', [cart(0), cart(1)], np.stack([xb, yb, zb], 1), np.ones(len(xb)), np.r_[r.uniform(0, 6, len(k)), 0, PI], r.integers(0, 2, len(xb)))
    yy = np.concatenate([r.uniform(-130, -22, 90), r.uniform(30, 150, 110)]); st_ = r.uniform(8, 19, len(yy)); dd = RW-25+np.floor(st_)*1.45+.7; zz = -7.5+7.75*np.floor(st_)/16; m = len(yy); scatter('fgh', [folk(20+i) for i in range(8)], np.stack([rc(yy)+dd, yy, zz], 1), r.uniform(.92, 1.06, m), r.uniform(0, 6, m), r.integers(0, 8, m))
    py = r.uniform(-215, 120, 26); px = rc(py)-RW-34-9*np.sin(py/47)+r.normal(0, 1.2, 26); scatter('fpt', [folk(30+i) for i in range(6)], np.stack([px, py, pz2(px, py)], 1), np.ones(26), r.uniform(0, 6, 26), r.integers(0, 6, 26))
    for i, (x_, y_) in enumerate(((118,-62),(96,58),(210,170),(330,40),(260,-190),(450,260),(150,330))): temple((x_+float(rc(y_))*0, y_, float(pz2(x_, y_))), (.9, .7, 1.0, .8, .9, 1.1, .8)[i])
    n = 2600; y = r.uniform(-420, 420, n); sd = r.choice([-1, 1], n); x = rc(y)+sd*(RW-9+r.normal(0, 4, n)); Vb, Fb = ico(2, .5, 3, (1.2,1,.7)); merged('bld', Vb, Fb, TRS(np.stack([x, y, pz2(x, y)], 1), .35*r.lognormal(0, .6, n), r.uniform(0, 6, n)), pbrm('rock_wall_02', 2, '#9c9184', .9, .7, .04, .4, 1.3, .6, True, .3))

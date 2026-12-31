"""tunnel interior, lake cutaway, long section, waterproofing layers, plan cutaway. Real metres: bore 23.2 m wide, 9.6 m high, lake bed about 50 m above."""
from valley import *
from mathutils.geometry import tessellate_polygon
def strip(pts, x0, x1, m, parent=None, nx=1, name='st'): return tube_yz(name, pts, x0, x1, m, parent, nx=nx)
def panelm():
    """light wall cladding: 1.2 m panels, fine joints, soiled near the road"""
    def f():
        n = N('panel'); o = n.coord('Object'); s = n.add('SeparateXYZ'); n.l.new(o, s.inputs[0]); fr = lambda v, k, w: n.math('LESS_THAN', n.math('FRACT', n.math('ADD', n.math('DIVIDE', v, k), 500.0)), w); j = n.math('MAXIMUM', fr(s.outputs[0], 3.0, .008), fr(s.outputs[2], 1.7, .012)); d = n.math('MULTIPLY', n.math('SUBTRACT', 1.0, n.math('DIVIDE', s.outputs[2], 2.4), True), n.noise(.8, 5, .7, o)); c = n.mix(n.math('MULTIPLY', d, .9), srgb('#d9dcd6'), srgb('#6f6a60')); c = n.mix(n.math('MULTIPLY', j, .7), c, srgb('#4a4c4c')); n.p(Base_Color=c, Roughness=.32, Coat_Weight=.25); return n.m
    return pmat(('panel',), f)
def fan(x, y, z=7.55, parent=None, rot=0, s=1.0):
    """jet fan: silencers, bellmouth, guard, spinning rotor. axis along x"""
    e = empty('fan', (x,y,z), parent, (0,0,rot)); e.scale = (s,)*3; b = empty('fb', (0,0,0), e); G = simple('#b8bfc4', .34, .85, name='galv', bump=.05); K = simple('#15171a', .5, name='fk')
    revolve('sh', [(.60,-2.3),(.72,-2.42),(.80,-2.36),(.80,-.75),(.76,-.72),(.76,.72),(.80,.75),(.80,2.36),(.72,2.42),(.60,2.3),(.60,-2.3)], G, b, 40, rot=(0,0,-PI/2)); [revolve('rb', [(.80,x_-.04),(.835,x_-.04),(.835,x_+.04),(.80,x_+.04)], simple('#7f878d', .4, .8, name='galv2'), b, 40, rot=(0,0,-PI/2)) for x_ in (-2.2,-.8,.8,2.2)]
    revolve('nc', [(.001,-1.0),(.16,-.85),(.22,-.5),(.22,.5),(.15,.85),(.001,1.0)], K, b, 24, rot=(0,0,-PI/2)); [box('br', (.10,.08,1.35), (x_,s_*.55,1.05), G, b, .01) for x_ in (-1.4,1.4) for s_ in (-1,1)]; box('mt', (.55,.42,.30), (0,.0,.92), simple('#5c6469', .5, name='mtb'), b, .03)
    for sx in (-1, 1): [revolve('gd', [(r_-.008,sx*2.38),(r_,sx*2.40),(r_+.008,sx*2.38)], G, b, 32, rot=(0,0,-PI/2)) for r_ in (.2,.4)]; [cyl('gs', (sx*2.39,0,0), (sx*2.39,.6*math.cos(a),.6*math.sin(a)), .01, G, b, 6, 0) for a in np.arange(4)*PI/2]
    rt = empty('rot', (-1.55,0,0), e); V, Fc = [], []
    for i in range(9):
        a = 2*PI*i/9; ca, sa = math.cos(a), math.sin(a); k = len(V); V += [(dx, r_*(ca*math.cos(t)-sa*math.sin(t)), r_*(sa*math.cos(t)+ca*math.sin(t))) for r_, dx, t in ((.2,-.09,-.16),(.2,.09,.16),(.58,.05,.16),(.58,-.07,-.06))]; Fc.append((k,k+1,k+2,k+3))
    mesh('bl', V, Fc, simple('#d7a21c', .4, .3, name='fbl'), rt, False); bake(b); e['rot'] = rt.name; return e, rt
def spinf(rt, a, b, hz=4.3): keys(rt, 'rotation_euler', [(a, (0,0,0)), (b, (2*PI*hz*(b-a),0,0))], True)
def tunnel(x0=-40, x1=260, lit=1.0, fans=True, W=11.6, H=9.6, wall=3.2, marks=True, bare=False, t=(0,5), door=None, warm='#fbf6ea', nofloor=False, yo=0, wet=0.0, spinning=True):
    """driving direction +x"""
    e = empty('tun', (0,yo,0)); A = arch(W, wall, H); L = x1-x0; e['H'] = H
    lm = pbrm('rock_wall_02', 9, '#8f8a84', 1, .8, .25, .4, 1.3) if bare else concrete('#cfcfcb', 7, 1.35, 0, .8); strip(A, x0, x1, lm, e, int(L/6), 'lin')
    if not bare: [strip([(y*.9985, z*.9985) for y, z in A], x, x+.10, simple('#55534e', .9, name='jt'), e, 1, 'jnt') for x in np.arange(x0, x1, 12)]
    road = pbrm('asphalt_04', 6, '#d6d4ce', 1, .25, .015, .25, 1.05, .62, True, wet) if not bare else asphaltm(5, .6, wet); w2 = W-1.1 if not bare else W+.3; box('rd', (L,2*w2,.3), ((x0+x1)/2,0,-.15), road, e, 0)
    if not bare:
        for s in (-1, 1):
            if door is None or s < 0: strip([(s*(W-.05),.35),(s*(W-.05),3.3)], x0, x1, panelm(), e, 1, 'pan')
            else:
                for a_, b_ in [(x0, door-2.2), (door+2.2, x1)]: strip([(s*(W-.05),.35),(s*(W-.05),3.3)], a_, b_, panelm(), e, 1, 'pan')
            box('wk', (L,1.15,.36), ((x0+x1)/2,s*(W-.55),.17), concrete('#bdb9ae', 5, 1.1), e, 0); V, Fc = [[],[]], [[],[]]
            for i in range(int(L/1.5)): k = i % 2; a_ = x0+i*1.5; q = len(V[k]); y = s*(W-1.13); V[k] += [(a_,y,0),(a_+1.5,y,0),(a_+1.5,y,.355),(a_,y,.355)]; Fc[k].append((q,q+1,q+2,q+3))
            [mesh('kr', V[k], Fc[k], (simple('#dedcd4', .6, name='kw'), simple('#1a1b1d', .55, name='kb'))[k], e, False) for k in (0,1)]
        strip([(W-.02,3.5),(W-.55,3.5)], x0, x1, simple('#8d949a', .4, .8, name='tray'), e); [cyl('cb', (x0,(W-.25-.1*i),3.56), (x1,(W-.25-.1*i),3.56), .035, simple(('#111214','#a02018','#20232a')[i], .6, name='cb%d' % i), e, 6, 0) for i in range(3)]
        tube_yz('lg', [(-9.4,6.0),(-9.6,6.1)], x0, x1, simple('#b02a1e', .4, name='hyd'), e)
    if marks:
        V, Fc = [], []
        def q(a_, b_, y, w=.18): k = len(V); V.extend([(a_,y-w/2,.008),(b_,y-w/2,.008),(b_,y+w/2,.008),(a_,y+w/2,.008)]); Fc.append((k,k+1,k+2,k+3))
        if bare: [q(a_, a_+3, 0) for a_ in np.arange(x0, x1, 9)]; [q(x0, x1, s*(W-1.0)) for s in (-1,1)]
        else: q(x0, x1, -9.9); q(x0, x1, 5.5, .22); [q(a_, a_+3.5, y) for a_ in np.arange(x0, x1, 10) for y in (-6.0,-2.2,1.6)]
        mesh('mk', V, Fc, line('#f4f2ea'), e, False)
    cap = [(y,z) for y, z in A]; mesh('cap', [(x1-.2,y,z) for y, z in cap], [tuple(range(len(cap)))], glow('#cfd2cc', .55*lit), e, False)
    rows = (-4.6, 4.6) if not bare else (0,)
    for y in rows:
        z = wall+(H-wall)*math.sqrt(max(0, 1-(y/W)**2))-.42; [box('lf', (1.5,.34,.09), (x,y,z), glow(warm, 16*lit), e, 0) for x in np.arange(x0+2, x1, 6 if not bare else 14)]; box('ltr', (L,.10,.08), ((x0+x1)/2,y,z+.12), simple('#777d82', .4, .8, name='ltray'), e, 0)
        if lit:
            for a_ in np.arange(x0, x1, 60): o = area((a_+30,y,z-.15), 6500*lit*(1 if not bare else .55), warm, 1.0, (a_+30,y,0)); o.data.shape = 'RECTANGLE'; o.data.size = 58; o.data.size_y = .7; o.rotation_euler = (0,0,0)
    fs = []
    if fans and not bare:
        for x in np.arange(x0+25, x1, 48):
            for y in (-1.7, 1.7): f, rt = fan(x, y, 7.75, e); fs.append(rt); spinning and spinf(rt, t[0]-.1, t[1]+.1)
    if not bare:
        for x in np.arange(x0+12, x1, 50): exit_sign((x,W-.35,4.3), PI, e)
    return dict(root=e, fans=fs)
def exit_sign(loc, yaw=0, parent=None, w=1.5):
    """green running-man board with the brand on the strip below, facing traffic"""
    def dr(d, Fn, im):
        W, H = im.size; d.rounded_rectangle([4,4,W-5,H-5], 26, fill='#0c8a4a', outline='#ffffff', width=10); x, y = 150, 60; d.ellipse([x+30,y-20,x+70,y+20], fill='#fff'); d.line([(x+40,y+30),(x+20,y+90)], fill='#fff', width=30); [d.line(p, fill='#fff', width=17, joint='curve') for p in ([(x+20,y+90),(x+60,y+120),(x+50,y+170)], [(x+20,y+90),(x-10,y+130),(x-60,y+135)], [(x+40,y+34),(x+85,y+62),(x+105,y+40)], [(x+36,y+34),(x-10,y+45),(x-25,y+80)])]; d.rectangle([300,46,420,230], outline='#fff', width=14); d.text((650,140), 'EXIT', font=Fn(140), fill='#fff', anchor='mm')
    return pic(paint('exit', (880, 280), dr), w, w*.318, loc, (PI/2,0,-PI/2), parent, 1.6, .4)
def smoke(P, t0, t1, col='#56524d', op=.5, size=(2, 5), v=(0,0,0), grow=1.6, seed=1, fade=(.15, .3), turn=.4):
    """camera-facing soft puffs drifting with velocity v; P = start points"""
    q = np.random.default_rng(seed); png = os.path.join(TEX, 'puff.png')
    for i, p in enumerate(P):
        n = N('puff'); n.m['fog'] = 1; tx = n.tex(png, n.coord('UV')); vl = n.add('Value'); o_ = n.add('ObjectInfo'); mv = n.coord('Object', 1.1); ns = n.noise(1.6, 5, .65, mv); em = .0; n.p(Base_Color=srgb(col), Roughness=1, Specular_IOR_Level=0, Alpha=n.math('MULTIPLY', n.math('MULTIPLY', tx.outputs[1], n.ramp(ns, .25, .75)), n.math('MULTIPLY', vl.outputs[0], op)))
        me = D().meshes.new('pf'); me.from_pydata([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)], [], [(0,1,2,3)]); me.uv_layers.new().data.foreach_set('uv', [0,0,1,0,1,1,0,1]); me.materials.append(n.m); o = link(D().objects.new('pf', me)); o['uvok'] = 1; o['face'] = 1; o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; s = q.uniform(*size); d = t1-t0; sp = q.uniform(.7, 1.25)
        for k, a in ((0, 0), (fade[0], 1), (1-fade[1], 1), (1, 0)): vl.outputs[0].default_value = a; vl.outputs[0].keyframe_insert('default_value', frame=F(t0+k*d))
        for k in (0, 1): o.location = [p[j]+v[j]*sp*d*k for j in range(3)]; o.scale = (s*(1+(grow-1)*k),)*3; o.keyframe_insert('location', frame=F(t0+k*d)); o.keyframe_insert('scale', frame=F(t0+k*d))
        linear(o)
def fire(loc, s=2.0, t=(0,5), n=7, seed=1):
    """layered flame cards with rising noise"""
    q = np.random.default_rng(seed)
    for i in range(n):
        k = N('fire'); k.m['fog'] = 1; k.n.remove(k.b); uv = k.add('TexCoord').outputs['UV']; mp = k.add('Mapping'); k.l.new(uv, mp.inputs[0]); mp.inputs['Scale'].default_value = (1.7,1.5,1); o0 = q.uniform(0, 50)
        for tt in (t[0]-1, t[1]+1): mp.inputs['Location'].default_value = (o0,o0-tt*2.2,tt*.8+o0); mp.inputs['Location'].keyframe_insert('default_value', frame=F(tt))
        for fc in fcurves(k.t): [setattr(x, 'interpolation', 'LINEAR') for x in fc.keyframe_points]
        ns = k.noise(2.2, 6, .62, mp.outputs[0]); sx = k.add('SeparateXYZ'); k.l.new(uv, sx.inputs[0]); cx = k.math('ABSOLUTE', k.math('SUBTRACT', sx.outputs[0], .5)); body = k.math('SUBTRACT', 1.0, k.math('ADD', k.math('MULTIPLY', cx, k.math('ADD', 1.35, k.math('MULTIPLY', sx.outputs[1], 2.4))), k.math('MULTIPLY', sx.outputs[1], .75))); f_ = k.math('SUBTRACT', k.math('MULTIPLY', k.math('ADD', body, .12), 1.25), k.math('MULTIPLY', ns, 1.15)); a = k.ramp(f_, .02, .30); bot = k.ramp(sx.outputs[1], .0, .10); a = k.math('MULTIPLY', a, bot)
        r = k.add('ValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = .02, .55; e[0].color, e[1].color = srgb('#c42a04'), srgb('#ffd76a'); m_ = e.new(.22); m_.color = srgb('#ff7a10'); k.set(r.inputs[0], f_); em = k.add('Emission'); k.set(em.inputs[0], r.outputs[0]); em.inputs[1].default_value = 5.5; tr = k.add('BsdfTransparent'); mx = k.add('MixShader'); k.set(mx.inputs[0], a); k.l.new(tr.outputs[0], mx.inputs[1]); k.l.new(em.outputs[0], mx.inputs[2]); k.l.new(mx.outputs[0], k.out.inputs[0]); quiet(k.m)
        me = D().meshes.new('fl'); w, h = s*q.uniform(.7, 1.1), s*q.uniform(.9, 1.6); me.from_pydata([(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)], [], [(0,1,2,3)]); me.uv_layers.new().data.foreach_set('uv', [0,0,1,0,1,1,0,1]); me.materials.append(k.m); o = link(D().objects.new('fl', me)); o['uvok'] = 1; o.location = (loc[0]+q.uniform(-.8,.8)*s*.4, loc[1]+q.uniform(-.5,.5)*s*.35, loc[2]); o['facez'] = 1; o.visible_shadow = False
    l = light('POINT', (loc[0],loc[1],loc[2]+1.2), 1300*s, '#ff8a30', .8); r = np.random.default_rng(2)
    for tt in np.arange(t[0], t[1]+.1, .1): l.data.energy = 1300*s*r.uniform(.6, 1.2); l.data.keyframe_insert('energy', frame=F(tt))
def facez():
    for o in D().objects:
        if o.get('facez') and not o.constraints: c = o.constraints.new('LOCKED_TRACK'); c.target = C.scene.camera; c.track_axis = 'TRACK_NEGATIVE_Y'; c.lock_axis = 'LOCK_Z'
# ------------------------------------------------------------------ cut faces
def rock_nodes(n, size=26):
    """banded basalt: colour and height sockets"""
    c, r, h = scan(n, 'cliff_side', size, '#b09a8c', .9, None, .38, .72); c2, _, h2 = scan(n, 'rock_face_03', size*.7, '#8b8580', .9, None, .3, .75); z = n.noise(.12, 5, .6, n.coord('Object', (.25,.25,2.2))); c = n.mix(n.ramp(z, .42, .60), c, c2); bd = n.noise(.055, 4, .55, n.coord('Object', (.12,.12,2.6))); tint = n.mix(n.ramp(bd, .40, .47), srgb('#8d8a88'), srgb('#cdb59c')); tint = n.mix(n.ramp(bd, .53, .58), tint, srgb('#c3bab2')); c = n.mix(.85, c, n.mix(1.0, c, tint, 'MULTIPLY')); hs = n.add('HueSaturation'); hs.inputs['Value'].default_value = 1.55; hs.inputs['Saturation'].default_value = .78; n.set(hs.inputs['Color'], c); c = hs.outputs[0]; return c, n.math('ADD', h, h2)
def rockface(key='basalt', size=26):
    def f(): n = N('cutrock'); c, h = rock_nodes(n, size); n.p(Base_Color=c, Roughness=.9); n.bump(h, .9, .5); return n.m
    return pmat(('cutrock', key, size), f)
def facepoly(name, outer, holes, m, y=0.0, parent=None):
    """flat face in the xz plane with holes"""
    L = [[Vector((a, b, 0)) for a, b in outer]]+[[Vector((a, b, 0)) for a, b in h] for h in holes]; T = tessellate_polygon(L); P = [p for l in L for p in l]; o = mesh(name, [(p.x, y, p.y) for p in P], T, m, parent, False); return o
def ringxz(name, A, B, y0, y1, m, parent=None, xo=0):
    """solid shell between outlines A (inner) and B (outer), extruded along y"""
    n = len(A); V = [(xo+a, y, b) for y in (y0, y1) for q in (A, B) for a, b in q]; Fc = []
    for i in range(n-1): Fc += [(i,i+1,n+i+1,n+i),(2*n+i,3*n+i,3*n+i+1,2*n+i+1),(i,2*n+i,2*n+i+1,i+1),(n+i,n+i+1,3*n+i+1,3*n+i)]
    for i in (0, n-1): Fc.append((i,n+i,3*n+i,2*n+i))
    return mesh(name, V, Fc, m, parent, True, angle=40)
def off(A, d):
    """outline pushed outwards"""
    P = np.array(A); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True)+1e-9; Nn = np.stack([-T_[:, 1], T_[:, 0]], 1); c = P-np.array([0, 2.5]); sg = np.sign((Nn*c).sum(1)).mean(); return [tuple(x) for x in P+Nn*d*(1 if sg > 0 else -1)]
TX_, LZ = 21.0, 50.0     # tunnel centre offset, lake level above the road
def bore(xo, y1=190, t=(0,5), cars_=True, lit=1.0, shell_=True, seed=1, v=22):
    """one finished tunnel running into the block (+y), seen from its cut end"""
    r = tunnel(0, y1, lit, True, t=t); e = r['root']; e.rotation_euler = (0,0,PI/2); e.location = (xo,0,0)
    for l in list(D().objects):
        if l.type == 'LIGHT' and l.data.type == 'AREA' and l.parent is None and not l.get('mv'): p = l.location.copy(); l.location = (xo-p.y, p.x, p.z); l.rotation_euler = (0,0,PI/2); l['mv'] = 1
    A = arch()
    if shell_: ringxz('sh', A, off(A, 1.1), -.35, 14, concrete('#d4d1c8', 6, 1.25), None, xo); ringxz('mb', off(A, 1.1), off(A, 1.45), -.22, 14, simple('#1f8fe0', .3, coat=.5, name='membr'), None, xo); ringxz('sc', off(A, 1.45), off(A, 2.2), -.10, 14, concrete('#8d8a84', 4, .9), None, xo)
    if cars_:
        q = np.random.default_rng(seed)
        for i in range(9): L = (-6.0-1.9,-4.1,-.3,3.55)[q.integers(0, 4)]; y0 = q.uniform(15, y1-20); s = 1; c = car(COL[q.integers(0, 8)], ('suv','hatch','sedan')[q.integers(0, 3)], lamp=.3); roll(c, [(t[0], (xo-L, y0-10, 0), PI/2), (t[1], (xo-L, y0-10+v*(t[1]-t[0]), 0), PI/2)])
    return e
def cutblock(X=64, zb=-300, holes=True, lake=True, t=(0,5), water_=LZ, depth=150):
    """block of the hill cut open: basalt face, lake on top, forest on the banks. face at y = 0"""
    R = rockface(); xs = np.linspace(-X, X, 90); bed = lambda x: np.interp(np.abs(x), [0, 26, 40, 47, 56, X], [LZ-9, LZ-8, LZ-4, LZ+.6, LZ+3.5, LZ+5])+nz(x, x*0+3, 14, 4, 2)*.8; top = [(x, float(z)) for x, z in zip(xs, bed(xs))]; H_ = [[(s*TX_+a, b) for a, b in off(arch(), 2.1)] for s in (-1, 1)] if holes else []
    H_ = [h+[(h[-1][0], -1.6), (h[0][0], -1.6)] for h in H_]; facepoly('fc', [(-X,zb),(X,zb)]+top[::-1], H_, R); [mesh('sd', [(s*X,0,zb),(s*X,depth,zb),(s*X,depth,LZ+5),(s*X,0,LZ+5)], [(0,1,2,3)], R, None, False) for s in (-1, 1)]
    if holes: [box('inv', (2*13.3,170,1.4), (s*TX_,85.1,-.95), concrete('#9a978f', 5, .95), None, 0) for s in (-1, 1)]
    if lake:
        a, b = np.meshgrid(np.linspace(-X, X, 129), np.linspace(0, depth, 151)); shore = np.clip((b-95)/45, 0, 1); Z = bed(a)*(1-shore)+shore*(LZ+3+nz(a, b, 30, 4, 6)*3+(b-95)*.10); Z = Z+nz(a, b, 9, 3, 5)*.35*(b > 1); gridm('bed', a, b, Z, terrain_mat(season='#93a45c', cl=20, gr=18)); w = 46.6
        n = N('lakew'); q = n.noise(.55, 4, .6, n.coord('Object', (1,1.8,1))); q2 = n.noise(2.2, 3, .6, n.coord('Object')); n.p(Base_Color=srgb('#0e3b42'), Roughness=.05, Specular_IOR_Level=.6); n.bump(n.math('ADD', q, n.math('MULTIPLY', q2, .35)), .35, .30); mesh('lk', [(-w,0,water_),(w,0,water_),(w,132,water_),(-w,132,water_)], [(0,1,2,3)], n.m, None, False)
        g = N('lakef'); s = g.add('SeparateXYZ'); g.l.new(g.coord('Object'), s.inputs[0]); dp = g.math('DIVIDE', g.math('SUBTRACT', water_, s.outputs[2]), 9.0, True); g.p(Base_Color=g.mix(dp, srgb('#2b6f74'), srgb('#0b2c36')), Roughness=.08, Alpha=.93, Emission_Color=g.mix(dp, srgb('#1c5a62'), srgb('#08222c')), Emission_Strength=.10, Coat_Weight=.6); g.bump(g.noise(.7, 3, .5, g.coord('Object')), .15, .2); xx = np.linspace(-w, w, 60); facepoly('lf', [(x, float(np.minimum(z, water_-.02))-.3) for x, z in zip(xx, bed(xx))]+[(w,water_),(-w,water_)], [], quiet(g.m), -.06)
        r = np.random.default_rng(4); n_ = 2600; x, y = r.uniform(-X, X, n_), r.uniform(1, depth, n_); sh = np.clip((y-95)/45, 0, 1); h = bed(x)*(1-sh)+sh*(LZ+3+nz(x, y, 30, 4, 6)*3+(y-95)*.10); ok = h > LZ+1.4; forest(np.stack([x, y, h-.2], 1)[ok], r.uniform(.32, .75, ok.sum()), 'fbk', leaves=1300)
def backdrop(z=20, seed=3):
    """far ridges behind a cutaway"""
    a, b = np.meshgrid(np.linspace(-2200, 2200, 221), np.linspace(260, 2600, 118)); Z = z-50+np.clip((b-300)/900, 0, 1)*120+nz(a, b, 620, 5, seed)*110+np.maximum(0, nz(a, b, 1500, 3, seed+2))*160; st = 38; f = Z/st-np.floor(Z/st); Z = (np.floor(Z/st)+np.where(f < .6, f*.45, .27+(f-.6)*1.825))*st; gridm('bk', a, b, Z, terrain_mat(cl=70, gr=60)); r = np.random.default_rng(1); n = 26000; x, y = r.uniform(-1500, 1500, n), r.uniform(280, 1700, n); from scipy.ndimage import map_coordinates; h = map_coordinates(Z, [(y-260)/20, (x+2200)/20], order=1); k = nz(x, y, 200, 3, 9) > -.35; forest(np.stack([x, y, h-1], 1)[k], r.uniform(.8, 1.5, k.sum()), 'fbd', leaves=350)

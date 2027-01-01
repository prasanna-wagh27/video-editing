"""real-life look: photo-scanned models and materials (fetch_real.py), a real-size Maharashtra street and a steel panipuri thela. metres."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(HERE+'/../../../../prasanna-explains/kit'))
import pe; pe.TX = HERE+'/tex'; os.makedirs(pe.TX, exist_ok=True)      # painted signs stay with this reel
import real; from real import *
HD.update(dusk='qwantani_dusk_2_puresky', dusk1='qwantani_dusk_1_puresky', sunset='belfast_sunset_puresky', eve2='evening_road_01_puresky', ind='industrial_sunset_puresky', qs='qwantani_sunset_puresky')
R = lambda s=0: np.random.default_rng(s)
# ------------------------------------------------------------------ scanned models
_M = {}
def model(k, pick=None, loc=(0,0,0), rot=0, s=1.0, parent=None, sit=True, tint=None):
    """photo-scanned object, standing on loc. pick = part name for sets with several variants"""
    q = (k, pick)
    if q not in _M:
        for o in list(C.selected_objects): o.select_set(False)
        bpy.ops.import_scene.gltf(filepath=PH+k+'/'+k+'.gltf'); L = list(C.selected_objects); C.view_layer.update(); keep = [o for o in L if o.type == 'MESH' and (pick is None or o.name.strip().split('.')[0] == pick)]; P = np.array([o.matrix_world@v.co for o in keep for v in o.data.vertices]); a, b = P.min(0), P.max(0)
        _M[q] = [(o.data, o.matrix_world.copy()) for o in keep], ((a[0]+b[0])/2, (a[1]+b[1])/2, a[2])
        for o in L: D().objects.remove(o, do_unlink=True)
    T_, c = _M[q]; e = empty('md', loc, parent, (0,0,rot) if not hasattr(rot, '__len__') else rot); e.scale = (s,)*3 if not hasattr(s, '__len__') else s
    for me, mw in T_: o = link(D().objects.new('md_'+k, me), e); o.matrix_local = Matrix.Translation((-c[0],-c[1],-c[2]))@mw if sit else mw
    return e
# ------------------------------------------------------------------ materials
def plaster(name, size=3.2, tint=None, tf=.85, val=1.0, dirt=.55, sat=1.0):
    """painted outside wall after a few monsoons: rain streaks from above, damp base"""
    def f():
        n = N('pl'); c, r, h = scan(n, name, size, tint, tf, None, sat, val); st = n.noise(1.0, 6, .7, n.coord('Object', (1.7,1.7,.10))); st2 = n.noise(.55, 5, .65); s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); low = n.ramp(n.math('ADD', s.outputs[2], n.math('MULTIPLY', st2, 1.4)), .75, 1.7, (1,1,1,1), (0,0,0,1))
        c = n.mix(n.math('MULTIPLY', n.ramp(st, .50, .74), dirt), c, srgb('#3b352e')); c = n.mix(n.math('MULTIPLY', low, dirt*.8), c, srgb('#4a4238')); n.p(Base_Color=c, Roughness=n.math('MAXIMUM', r, .6)); n.bump(h, .5, .02); return n.m
    return pmat(('plst', name, size, tint, tf, val, dirt, sat), f)
def paintm(col, name='painted_metal_shutter', size=1.2, wear=.35, rough=.42, metal=.0):
    """gloss paint on sheet metal or wood, chipped and dusty"""
    def f():
        n = N('pm'); c, r, h = scan(n, 'green_metal_rust', size*.8, None, 1, None, .9, .8); w = n.ramp(n.noise(5.5/size, 8, .72), .60-.10*wear, .66-.06*wear); d = n.noise(1.6, 6, .7); base = n.mix(n.math('MULTIPLY', n.ramp(d, .42, .75), .45), srgb(col), tuple(x*.45 for x in srgb(col)[:3])+(1,)); hsv = n.add('HueSaturation'); hsv.inputs['Saturation'].default_value = .5; n.set(hsv.inputs['Color'], c)
        ru = n.mix(n.ramp(n.noise(9, 6, .7), .4, .7), srgb('#4a2413'), srgb('#8a5230')); c = n.mix(n.math('MULTIPLY', w, min(1, wear*2.4)), base, ru); n.p(Base_Color=c, Roughness=n.mix(w, (rough,)*3+(1,), (.85,)*3+(1,)), Specular_IOR_Level=.45, Coat_Weight=.12, Coat_Roughness=.25); n.bump(n.mix(w, h, (0,0,0,1)), .22, .004); return n.m
    return pmat(('pntm', col, size, wear, rough), f)
def steel_(rough=.26, tint='#c9ccd0', scr=.5, dents=.25):
    """kitchen stainless steel: fine scratches in all directions, smears, small dents"""
    def f():
        n = N('st'); a = n.noise(1, 3, .6, n.coord('Object', (2.5,900,9))); b = n.noise(1, 2, .5, n.coord('Object', (1.2,95,4))); sm = n.noise(7, 6, .7); r = n.math('ADD', n.math('MULTIPLY', n.math('ADD', a, b), .05*scr), n.math('MULTIPLY', sm, .28)); r = n.math('ADD', r, rough-.20, True); c = n.mix(n.ramp(sm, .45, .8), srgb(tint), tuple(x*.80 for x in srgb(tint)[:3])+(1,))
        n.p(Base_Color=c, Metallic=1.0, Roughness=r); n.bump(n.math('ADD', n.math('MULTIPLY', a, .012), n.math('MULTIPLY', n.noise(9, 2, .5), dents)), .25, .004); return n.m
    return pmat(('stl', rough, tint, scr, dents), f)
def clothm(col, size=.25, name='terry_cloth', rough=.95, wet=0):
    def f(): n = N('cl'); c, r, h = scan(n, name, size, None, 1, None, 0, 1.25, False); st = n.noise(6, 5, .65); c = n.mix(1.0, c, srgb(col), 'MULTIPLY'); c = n.mix(n.math('MULTIPLY', n.ramp(st, .48, .72), .5), c, tuple(x*.35 for x in srgb(col)[:3])+(1,)); n.p(Base_Color=c, Roughness=rough-.4*wet, Sheen_Weight=.25*(1-wet)); n.bump(h, .6, .003); return n.m
    return pmat(('clo', col, size, name, wet), f)
def tarpm(col, back='#d8d4c8'):
    """woven plastic sheet: light comes through"""
    def f():
        n = N('tp'); w1 = n.noise(3.2, 6, .65); c = n.mix(n.ramp(w1, .38, .72), srgb(col), tuple(min(1, x*.55) for x in srgb(col)[:3])+(1,)); n.p(Base_Color=c, Roughness=.48, Transmission_Weight=0); tl = n.add('BsdfTranslucent'); n.set(tl.inputs[0], c); m = n.add('MixShader'); m.inputs[0].default_value = .35; n.bump(n.math('ADD', n.noise(420, 1), n.math('MULTIPLY', n.noise(5, 6, .7), 6)), .35, .004); n.l.new(n.b.outputs[0], m.inputs[1]); n.l.new(tl.outputs[0], m.inputs[2]); n.l.new(m.outputs[0], n.out.inputs[0]); return n.m
    return pmat(('trp', col), f)
def bulbm(col='#ffd9a0', s=60): return emis(col, s)
def rubber(): return pbrm('worn_asphalt', .5, '#2a2a2c', 1, .3, .004, .1, .25, .85)
def rustm(size=.8): return pbrm('rusty_painted_metal', size, '#a08070', .5, .4, .004)
def poster(name, wh, draw, w, h, loc, rot=(PI/2,0,0), parent=None, dirt=.35, emit=0.0, rough=.5, bend=0.0):
    """printed flex or painted board: real print with dust, wrinkles and faded ink"""
    png = paint(name, wh, draw)
    def f():
        n = N('po'); t = n.tex(png, n.coord('UV')); g = n.noise(2.6, 7, .7); c = n.mix(n.math('MULTIPLY', n.ramp(g, .42, .78), dirt), t.outputs[0], srgb('#7d7060')); n.p(Base_Color=c, Roughness=rough); n.bump(n.noise(2.2, 4, .55, n.coord('Object', (1,.6,1))), .35, .05)
        if emit: n.p(Emission_Color=c, Emission_Strength=emit)
        n.p(Alpha=t.outputs[1]); return quiet(n.m)
    nx = 24; V = []; Fc = []; U = []
    for i in range(nx+1):
        for j in (0, 1): x = -w/2+w*i/nx; V.append((x, -h/2+h*j, bend*math.sin(i/nx*PI*3)*.5+bend*math.sin(i/nx*PI*1.1)))
    for i in range(nx): Fc.append((2*i,2*i+2,2*i+3,2*i+1)); U += [i/nx,0,(i+1)/nx,0,(i+1)/nx,1,i/nx,1]
    me = D().meshes.new(name); me.from_pydata(V, [], Fc); me.uv_layers.new().data.foreach_set('uv', U); me.materials.append(pmat(('pos', png, dirt, emit, rough), f)); me.polygons.foreach_set('use_smooth', [True]*len(Fc)); o = link(D().objects.new(name, me), parent); o.location = loc; o.rotation_euler = rot; o['uvok'] = 1; return o
# ------------------------------------------------------------------ food
def purim(raw=False):
    def f():
        n = N('puri'); o = n.coord('Object'); a = n.noise(26, 3, .5, o); b = n.noise(95, 2, .4, o); g = n.noise(300, 3, .5, o); c = n.mix(n.ramp(a, .34, .62), srgb('#d09a14'), srgb('#96560a')); c = n.mix(n.math('MULTIPLY', n.ramp(n.noise(40, 2, .4, o), .60, .74), .55), c, srgb('#7f3d0c')); bl = n.ramp(b, .48, .74); c = n.mix(n.math('MULTIPLY', bl, .55), c, srgb('#e3bb4e'))
        oi = n.add('ObjectInfo'); h = n.add('HueSaturation'); n.set(h.inputs['Value'], n.math('ADD', .78, n.math('MULTIPLY', oi.outputs['Random'], .4))); n.set(h.inputs['Color'], c); n.p(Base_Color=h.outputs[0], Roughness=n.math('ADD', .30, n.math('MULTIPLY', a, .35)), Subsurface_Weight=.12, Subsurface_Radius=(.006,.003,.001), Coat_Weight=.45, Coat_Roughness=.16); n.bump(n.math('ADD', n.math('MULTIPLY', bl, .55), n.math('MULTIPLY', g, .12)), .8, .0016); return n.m
    return pmat(('puri',), f)
_P = {}
def puri_mesh(i, hole=False, r=.026):
    """thin fried shell: blisters, a flatter bottom, a cracked opening"""
    k = (i, hole)
    if k in _P: return _P[k]
    V, Fc = ico(5 if hole else 4); V = np.asarray(V, float); q = R(100+i); sq = np.array([1, q.uniform(.94,1.04), q.uniform(.82,.94)]); d = env.fbm(V[:, 0]*1.6+i*7, V[:, 1]*1.6+V[:, 2]*2.1, 1.0, 4, i)-.5; B = q.normal(size=(38,3)); B /= np.linalg.norm(B, axis=1)[:, None]; rb = q.uniform(.10,.30,38); hb = q.uniform(.010,.045,38); dd = np.linalg.norm(V[:, None]-B[None], axis=2); bl = (np.clip(1-(dd/rb)**2, 0, 1)**1.5*hb).max(1)
    W = V*sq*(1+d*.05+bl*1.25)[:, None]; W[:, 2] = np.where(W[:, 2] < -.6, -.6+(W[:, 2]+.6)*.45, W[:, 2]); Fc = np.asarray(Fc)
    if hole:
        ang = np.arctan2(V[:, 1], V[:, 0]); rim = .60+.10*np.sin(ang*3+i)+.07*np.sin(ang*7+i*2)+.05*np.sin(ang*17+i); top = V[:, 2] > rim; Fc = Fc[~top[Fc].any(1)]
    me = D().meshes.new('puri%d%d' % (i, hole)); me.from_pydata((W*r).tolist(), [], Fc.tolist()); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.materials.append(purim())
    _P[k] = me; return me
def puri(loc, rot=(0,0,0), i=0, parent=None, s=1.0): o = link(D().objects.new('pu', puri_mesh(i % 9)), parent); o.location = loc; o.rotation_euler = rot; o.scale = (s,)*3; return o
def herb(col='#2f6b1c'):
    def f(): n = N('hb'); oi = n.add('ObjectInfo'); c = n.mix(n.noise(300, 2), srgb('#1f5212'), srgb('#5c9a2e')); n.p(Base_Color=c, Roughness=.45, Subsurface_Weight=.1, Subsurface_Radius=(.002,.004,.001)); return n.m
    return pmat(('hrb',), f)
def bits(P, kind, parent=None, seed=0):
    """many tiny pieces in one mesh. kind: sev, dhania, vatana, onion"""
    q = R(seed); V, Fc = [], []; k = 0
    for p in np.asarray(P, float):
        if kind == 'sev':
            a = q.uniform(0, 6.28); L = q.uniform(.006,.016); d = np.array([math.cos(a), math.sin(a), q.uniform(-.35,.35)]); u = np.array([-d[1], d[0], 0]); u /= np.linalg.norm(u); w = np.cross(d, u); w /= np.linalg.norm(w); cv = q.uniform(-.004,.004); v = [p+d*L*(t-.5)+u*cv*math.sin(t*PI)+(u*math.cos(g)+w*math.sin(g))*.00075 for t in (0,.33,.66,1) for g in (0,1.57,3.14,4.71)]; f = [(4*i+j,4*i+(j+1) % 4,4*i+4+(j+1) % 4,4*i+4+j) for i in range(3) for j in range(4)]
        elif kind == 'dhania':
            a = q.uniform(0, 6.28); s = q.uniform(.0018,.0042); n_ = q.normal(size=3)*.45+np.array([0,0,1]); n_ /= np.linalg.norm(n_); u = np.cross(n_, [math.cos(a),math.sin(a),0]); u /= np.linalg.norm(u); w = np.cross(n_, u); m = 9; v = [p+(u*math.cos(t)+w*math.sin(t))*s*(1+.35*math.sin(3*t))*q.uniform(.75,1.1)+n_*q.uniform(-.0006,.0006) for t in np.linspace(0, 6.28, m, endpoint=False)]; f = [tuple(range(m))]
        elif kind == 'onion':
            s = q.uniform(.0016,.0032, 3)*np.array([1,1,.6]); T = Matrix.Rotation(q.uniform(0,6.28), 3, q.normal(size=3).tolist()); v = [p+np.array(T@Vector((sx*s[0],sy*s[1],sz*s[2]))) for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)]; f = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        else:
            U, G = ico(2); s = q.uniform(.0030,.0042); v = [p+x*s*(1+.10*math.sin(9*x[0]+i_)) for i_, x in enumerate(np.asarray(U)*[1,1,.88])]; f = [tuple(g) for g in G]
        V += [tuple(x) for x in v]; Fc += [tuple(int(y)+k for y in g) for g in f]; k += len(v)
    def sm(kd):
        def f():
            n = N(kd); c = {'sev': ('#e9a91c','#f5c840'), 'onion': ('#e9dcd8','#b34a72'), 'vatana': ('#b98a3a','#d9b25e')}[kd]; n.p(Base_Color=n.mix(n.ramp(n.noise(160, 4), .35, .65), srgb(c[0]), srgb(c[1])), Roughness=.34 if kd != 'sev' else .5, Subsurface_Weight=.15, Subsurface_Radius=(.003,.002,.001), Coat_Weight=.4 if kd == 'vatana' else 0, Coat_Roughness=.1); return n.m
        return pmat(('bt', kd), f)
    return mesh('bt', V, Fc, herb() if kind == 'dhania' else sm(kind), parent, kind != 'onion')
def waterm(col='#5b7a1e', dens=1.0):
    """green pudina pani: tinted, glossy, not glass (fast and clean)"""
    def f(): n = N('pani'); c = n.mix(n.ramp(n.noise(90, 5, .7), .35, .7), srgb(col), srgb('#2f4a10')); n.p(Base_Color=c, Roughness=.04, Subsurface_Weight=.3, Subsurface_Radius=(.004,.008,.002), Coat_Weight=1.0, Coat_Roughness=.02, Specular_IOR_Level=.6); n.bump(n.noise(40, 2), .06, .002); return n.m
    return pmat(('pn', col), f)
def filled(loc, i=0, parent=None, rz=0.0, s=1.0, pani=True, tilt=(0,0)):
    """one panipuri ready to eat"""
    e = empty('fp', loc, parent, (tilt[0],tilt[1],rz)); e.scale = (s,)*3; o = link(D().objects.new('ps', puri_mesh(i % 7, True)), e); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .0011; m.offset = -1; q = R(50+i); r = .0185
    disc = [(0,0,.0085)]+[(math.cos(a)*r*1.06, math.sin(a)*r*1.06, .0085) for a in np.linspace(0, 6.28, 28, endpoint=False)]; mesh('pn', disc, [(0,1+j,1+(j+1) % 28) for j in range(28)], waterm(), e)
    def dome(n, h, k=1.0): a = q.uniform(0, 6.28, n); t = np.sqrt(q.uniform(0, 1, n))*r*k; return np.stack([np.cos(a)*t, np.sin(a)*t, .0095+h*(1-(t/r)**2)+q.uniform(-.0012,.0016, n)], 1)
    bits(dome(60, .007), 'vatana', e, i); bits(dome(26, .0105), 'onion', e, i+1); bits(dome(150, .0128, .92), 'sev', e, i+2); bits(dome(34, .0150, .95), 'dhania', e, i+3); return e
def steelplate(loc, r=.115, parent=None, rough=.22): return revolve('pl', [(.0005,.002),(r*.70,.002),(r*.76,.004),(r*.82,.016),(r*.985,.021),(r,.0205),(r*.995,.0185),(r*.83,.0135),(r*.77,.001),(r*.70,0),(.0005,0)], steel_(rough, dents=.1), parent, 96, loc, axis='Z')
def heap_xf(n=150, bx=(.30,.20), seed=1, r=.0265):
    """puris dropped into a tray (rigid bodies), cached"""
    def sim():
        sc = D().scenes.new('sim'); w0 = C.window.scene if C.window else None; q = R(seed); L = []
        with C.temp_override(scene=sc, view_layer=sc.view_layers[0]):
            bpy.ops.rigidbody.world_add(); col = D().collections.new('rb'); sc.collection.children.link(col); sc.rigidbody_world.collection = col; sc.rigidbody_world.point_cache.frame_end = 150
            def wall(s, l): me = D().meshes.new('w'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); o = D().objects.new('w', me); o.scale = s; o.location = l; col.objects.link(o); return o
            W = [wall((bx[0]*2+.2,bx[1]*2+.2,.04), (0,0,-.02))]+[wall((.04,bx[1]*2+.2,.8), (sx*(bx[0]+.02),0,.4)) for sx in (-1,1)]+[wall((bx[0]*2+.2,.04,.8), (0,sy*(bx[1]+.02),.4)) for sy in (-1,1)]
            U, G = ico(2); me = D().meshes.new('b'); me.from_pydata((np.asarray(U)*r).tolist(), [], np.asarray(G).tolist())
            for i in range(n): o = D().objects.new('b', me); k = 24; o.location = (q.uniform(-bx[0]*.55, bx[0]*.55), q.uniform(-bx[1]*.55, bx[1]*.55), .05+(i//k)*.062); o.rotation_euler = q.uniform(0,6.28,3); col.objects.link(o); L.append(o)
            sc.view_layers[0].update()
            for o in W: o.rigid_body.type = 'PASSIVE'; o.rigid_body.collision_shape = 'BOX'
            for o in L: o.rigid_body.collision_shape = 'SPHERE'; o.rigid_body.friction = .9; o.rigid_body.restitution = .05; o.rigid_body.linear_damping = .2; o.rigid_body.angular_damping = .5; o.rigid_body.mass = .01
            for f in range(1, 151): sc.frame_set(f)
            dg = sc.view_layers[0].depsgraph; M_ = [o.evaluated_get(dg).matrix_world.copy() for o in L]
        P = np.array([[*m.to_translation(), *m.to_euler()] for m in M_]); [D().objects.remove(o, do_unlink=True) for o in L+W]; D().scenes.remove(sc); return [P]
    return cached(('heap', n, bx, seed, r, 3), sim)[0]
def heap(loc, n=150, bx=(.30,.20), seed=1, parent=None, rz=0):
    e = empty('hp', loc, parent, (0,0,rz)); [puri(p[:3], p[3:], i, e, .97) for i, p in enumerate(heap_xf(n, bx, seed))]; return e

# ------------------------------------------------------------------ the thela (steel panipuri cart), front = -y, top z .90
def wheel(p, r=.33, parent=None):
    e = empty('wh', p, parent); revolve('ty', [(r-.030,-.016),(r-.006,-.018),(r,-.008),(r,.008),(r-.006,.018),(r-.030,.016)], rubber(), e, 64); revolve('rm', [(r-.045,-.016),(r-.028,-.019),(r-.030,0),(r-.028,.019),(r-.045,.016),(r-.045,-.016)], rustm(.3), e, 64); cyl('hb', (0,-.05,0), (0,.05,0), .024, rustm(.2), e, 20)
    for i in range(20): a = i*PI/10; s = .035 if i % 2 else -.035; cyl('sp', (.022*math.cos(a+.5),s,.022*math.sin(a+.5)), ((r-.04)*math.cos(a),0,(r-.04)*math.sin(a)), .0016, steel_(.35), e, 6, 0)
    return e
def angle(p0, p1, m, parent=None, w=.028): return cyl('an', p0, p1, w*.55, m, parent, 4, .002)
def thela(e=None, stock=True, sign_=True, lamps=1.0, col='#0f5f9e', trim='#c9a227', roof='#1f6fb5', heapn=230, name='तरुण पाणीपुरी सेंटर'):
    e = e or empty('thela'); st = steel_(.24); W, Dp, T = 1.70, .82, .90; pm = paintm(col, wear=.45); tr = paintm('#b3261c', wear=.5)
    box('top', (W+.06,Dp+.06,.022), (0,0,T-.011), st, e, .004); box('lip', (W+.07,.012,.055), (0,-Dp/2-.035,T-.026), st, e, .003); box('frm', (W,Dp,.05), (0,0,T-.05), tr, e, .004); box('shelf', (W-.04,Dp-.04,.02), (0,0,.40), paintm('#6b5a46', wear=.5), e, .003)
    for s in (-1, 1): box('sd', (.018,Dp,.44), (s*(W/2-.01),0,.63), pm, e, .003)
    box('fr', (W,.018,.44), (0,-Dp/2+.01,.63), pm, e, .003)
    for x in np.linspace(-W/2+.02, W/2-.02, 4): box('rib', (.035,.012,.44), (x,-Dp/2-.004,.63), tr, e, .003)
    for z in (.42, .84): box('rb', (W,.014,.03), (0,-Dp/2-.004,z), tr, e, .003)
    def pn(d, Fn, im): d.rectangle((0,0,1600,400), fill='#f4e9c8'); d.rectangle((16,16,1583,383), outline='#b3261c', width=12); d.text((800,150), 'पाणीपुरी · शेवपुरी · रगडापुरी', font=Fn(118), fill='#b3261c', anchor='mm'); d.text((800,300), 'Tarun Udyojak', font=Fn(110), fill='#0f3f6e', anchor='mm')
    poster('th_front', (1600,400), pn, 1.30, .325, (0,-Dp/2-.012,.63), parent=e, dirt=.5)
    for sx in (-1, 1):
        for sy in (-1, 1): wheel((sx*.56,sy*.33,.33), .33, e)
        cyl('ax', (sx*.56,-.36,.33), (sx*.56,.36,.33), .014, rustm(), e, 10); box('spg', (.05,.70,.04), (sx*.56,0,.385), rustm(), e, .004)
    for sy in (-1, 1): cyl('hd', (W/2,sy*.30,.86), (W/2+.42,sy*.30,.93), .018, rustm(), e, 14)
    cyl('hdb', (W/2+.42,-.32,.93), (W/2+.42,.32,.93), .018, steel_(.4), e, 14)
    # posts and roof
    po = paintm('#d8d2c0', wear=.6, size=.5)
    for sx in (-1, 1):
        for sy in (-1, 1): box('post', (.03,.03,1.30), (sx*(W/2-.02),sy*(Dp/2-.02),T+.65), po, e, .003)
    for sy in (-1, 1): box('rl', (W+.1,.028,.028), (0,sy*(Dp/2-.02),T+1.28), po, e, .003)
    nx, ny = 44, 24; q = R(4); V = []; X0, Y0 = W/2+.22, Dp/2+.42
    for j in range(ny+1):
        for i in range(nx+1):
            u, v = i/nx*2-1, j/ny*2-1; x, y = u*X0, v*Y0-.10; sag = .055*abs(math.sin(u*PI*1.5))*(1-.4*v*v); z = T+1.40-.13*(v*.5+.5 if v > -2 else 0)*0-.10*(1-v)*.5-.05*(1+v)*.5-sag*.8+.012*math.sin(9*u+3*v)+.008*math.sin(17*u-5*v)
            V.append((x,y,z))
    Fc = [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; o = mesh('tarp', V, Fc, tarpm(roof), e, True)
    fr = [(V[i][0], V[i][1], V[i][2]) for i in range(nx+1)]; V2 = []; [V2.extend([p, (p[0],p[1]-.012-.006*math.sin(i*1.9),p[2]-.13-.022*math.sin(i*.9)-.012*math.sin(i*2.3))]) for i, p in enumerate(fr)]; mesh('flap', V2, [(2*i,2*i+2,2*i+3,2*i+1) for i in range(nx)], tarpm(trim), e, True)
    if sign_:
        def sg(d, Fn, im):
            d.rectangle((0,0,2000,520), fill='#d01f1f'); d.rectangle((0,400,2000,520), fill='#f2c21a'); d.text((1000,205), name, font=Fn(250), fill='#fff3c4', stroke_width=12, stroke_fill='#6e0b0b', anchor='mm'); d.text((1000,468), 'स्पेशल पाणीपुरी  ·  ₹३०  ·  Tarun Udyojak', font=Fn(92), fill='#5c0f0f', anchor='mm')
        poster('th_sign', (2000,520), sg, 1.86, .48, (0,-Dp/2-.36,T+1.62), parent=e, dirt=.25, emit=.12*lamps, bend=.012); [box('sgf', (1.90,.02,.02), (0,-Dp/2-.348,T+z), rustm(), e, .002) for z in (1.385, 1.86)]; [cyl('sgp', (x,-Dp/2-.34,T+1.86), (x,-Dp/2+.02,T+1.27), .010, rustm(), e, 8) for x in (-.85,.85)]
    if stock:
        al = paintm('#c9ccce', wear=.25, size=.4); gx, gw, gd, gh = -.47, .66, .46, .46
        for sx in (-1, 1):
            for sy in (-1, 1): box('ga', (.016,.016,gh), (gx+sx*gw/2,.05+sy*gd/2,T+gh/2), al, e, .002)
        for z in (.008, gh):
            for sy in (-1, 1): box('gb', (gw+.016,.016,.016), (gx,.05+sy*gd/2,T+z), al, e, .002)
            for sx in (-1, 1): box('gc', (.016,gd,.016), (gx+sx*gw/2,.05,T+z), al, e, .002)
        g = glass('#eef6f4', .08); box('gl', (gw,.004,gh-.02), (gx,.05-gd/2,T+gh/2), g, e, 0).visible_shadow = False; box('gl', (.004,gd,gh-.02), (gx-gw/2,.05,T+gh/2), g, e, 0).visible_shadow = False; box('gt', (gw,gd,.004), (gx,.05,T+gh), g, e, 0).visible_shadow = False
        heap((gx,.05,T+.006), heapn, (.31,.21), 2, e)
        # pani pot wrapped in wet red cloth
        pot((.13,.06,T), e); patela((.55,.08,T), e)
        bowls = [((.02,-.27),'sev'),((.17,-.27),'onion'),((.32,-.27),'dhania'),((.47,-.27),'vatana')]
        for (x, y), k in bowls: katori((x,y,T), k, e)
        for i in range(12): steelplate((.70,-.24,T+.0045*i), .085, e)
        def pr(d, Fn, im): d.rectangle((0,0,520,360), fill='#fdf6e0'); d.rectangle((10,10,509,349), outline='#1d5c2a', width=10); d.text((260,120), 'पाणीपुरी', font=Fn(130), fill='#1d5c2a', anchor='mm'); d.text((260,255), '₹३०', font=Fn(170), fill='#c01818', anchor='mm')
        poster('th_price', (520,360), pr, .27, .187, (-.30,-.405,T+.10), (PI/2-.18,0,0), e, .3)
    if lamps:
        for x, y in ((-.42,-.18), (.30,-.18)): bulb((x,y,T+.98), lamps, e)
    model('small_lpg_tank', None, (.45,.05,.41), .6, .62, e); model('plastic_crate_02', None, (-.30,.02,.41), .1, .8, e); return e
def bulb(p, k=1.0, parent=None, w=16):
    tube('bw', [(p[0],p[1]+.02,p[2]+.36), (p[0]+.004,p[1],p[2]+.2), (p[0],p[1],p[2]+.07)], .003, simple('#151515', .6), parent); cyl('bh', (p[0],p[1],p[2]+.03), (p[0],p[1],p[2]+.075), .017, simple('#1a1a1a', .5), parent, 20); o = revolve('bb', [(.0005,-.040),(.018,-.036),(.031,-.020),(.033,-.004),(.026,.014),(.015,.028),(.014,.036)], quiet(emis('#ffd9a4', 22*k)), parent, 32, p, axis='Z'); o.visible_shadow = False
    l = light('POINT', (0,0,0), w*k, '#ffc98a', .035); l.parent = parent; l.location = (p[0],p[1],p[2]-.02); l.visible_camera = False; return l
def pot(p, parent=None, wrap=True):
    x, y, z = p; revolve('pot', [(.001,.002),(.10,.004),(.150,.035),(.172,.10),(.168,.17),(.135,.225),(.112,.245),(.115,.262),(.140,.278),(.143,.283),(.138,.283),(.110,.266),(.106,.248)], steel_(.2, dents=.5), parent, 72, p, axis='Z'); revolve('pw', [(.0005,.238),(.108,.238)], waterm(), parent, 48, p, axis='Z')
    if wrap:
        seg = 260; V = []; rows = 30
        for j in range(rows+1):
            t = j/rows; zz = .022+.170*t; base = float(np.interp(zz, [.004,.035,.10,.17,.225], [.10,.150,.172,.168,.135]))+.0025; env_ = math.sin(math.pi*min(1, .10+.86*t))**.6
            for i in range(seg):
                a = i/seg*2*PI; k = a+.10*math.sin(t*3+a*2); f = .0075*max(0, math.sin(k*13+1.5*math.sin(a*3)))**1.6+.0050*max(0, math.sin(k*29-2*t+2*math.sin(a*2)))**1.4+.0025*math.sin(a*5+t*6); r = base+max(0, f)*env_+.0015
                V.append((x+r*math.cos(a), y+r*math.sin(a), z+zz+(.005*math.sin(a*7)+.003*math.sin(a*17) if j == 0 else 0)))
        Fc = [(j*seg+i, j*seg+(i+1) % seg, (j+1)*seg+(i+1) % seg, (j+1)*seg+i) for j in range(rows) for i in range(seg)]; cm = clothm('#8e0810', .07, wet=.2); mesh('wrap', V, Fc, cm, parent, True)
        V = []; m_ = 10      # twisted band where the cloth is tied
        for i in range(seg):
            a = i/seg*2*PI
            for j in range(m_): b_ = j/m_*2*PI; rr = .0085+.0022*math.sin(3*b_+a*34); V.append((x+(.1585+rr*math.cos(b_))*math.cos(a), y+(.1585+rr*math.cos(b_))*math.sin(a), z+.192+rr*math.sin(b_)+.002*math.sin(a*3)))
        mesh('band', V, [(i*m_+j, ((i+1) % seg)*m_+j, ((i+1) % seg)*m_+(j+1) % m_, i*m_+(j+1) % m_) for i in range(seg) for j in range(m_)], cm, parent, True)
    cyl('ld', (x+.03,y-.02,z+.20), (x+.13,y-.10,z+.42), .0045, steel_(.2), parent, 10); q = R(3); a = q.uniform(0,6.28,26); r = np.sqrt(q.uniform(0,1,26))*.10; bits(np.stack([x+np.cos(a)*r, y+np.sin(a)*r, np.full(26, z+.2395)], 1), 'dhania', parent, 9)
def patela(p, parent=None, r=.17):
    x, y, z = p; revolve('pt', [(.001,.002),(r*.93,.002),(r*.985,.012),(r,.12),(r*1.07,.128),(r*1.075,.131),(r*1.06,.132),(r*.985,.124),(r*.97,.014)], steel_(.3, '#cfd0d0', dents=.8), parent, 72, p, axis='Z'); q = R(11); n = 520; a = q.uniform(0,6.28,n); t = np.sqrt(q.uniform(0,1,n))*r*.95
    def rg(): n_ = N('rgd'); c = n_.mix(n_.ramp(n_.noise(60, 6, .7), .35, .7), srgb('#b9862f'), srgb('#d9b050')); n_.p(Base_Color=c, Roughness=.25, Coat_Weight=.6, Coat_Roughness=.12, Subsurface_Weight=.1, Subsurface_Radius=(.004,.002,.001)); n_.bump(n_.noise(70, 5, .6), .6, .004); return n_.m
    revolve('rs', [(.0005,.098),(r*.98,.096)], pmat(('ragda',), rg), parent, 48, p, axis='Z'); bits(np.stack([x+np.cos(a)*t, y+np.sin(a)*t, z+.0975+q.uniform(-.002,.003,n)], 1), 'vatana', parent, 12); bits(np.stack([x+np.cos(a[:60])*t[:60], y+np.sin(a[:60])*t[:60], np.full(60, z+.1015)], 1), 'dhania', parent, 13)
def katori(p, k, parent=None, r=.062):
    x, y, z = p; revolve('kt', [(.001,.001),(r*.62,.001),(r*.80,.012),(r*.98,.048),(r*1.02,.050),(r,.046),(r*.78,.013),(r*.6,.003)], steel_(.2, dents=.1), parent, 48, p, axis='Z'); q = R(sum(map(ord, k)) % 97); n = dict(sev=900, onion=700, dhania=420, vatana=300)[k]; a = q.uniform(0,6.28,n); t = np.sqrt(q.uniform(0,1,n)); h = .040+.017*(1-t**2)-q.uniform(0,.006,n); bits(np.stack([x+np.cos(a)*t*r*.80, y+np.sin(a)*t*r*.80, z+h], 1), k, parent, 21)
# ------------------------------------------------------------------ street (runs along x; shops face -y at y = 5.2)
def shopsign(txt, w, h, loc, bg, fg, sub='', parent=None, emit=.0):
    def dr(d, Fn, im): W_, H_ = int(420*w), int(420*h); d.rectangle((0,0,W_,H_), fill=bg); f = min(H_*.62, W_*.9/max(1, Fn(100).getlength(txt)/100)); d.text((W_/2, H_*(.52 if not sub else .42)), txt, font=Fn(f), fill=fg, anchor='mm'); sub and d.text((W_/2, H_*.84), sub, font=Fn(H_*.17), fill=fg, anchor='mm')
    poster('ss_'+hashlib.md5(repr((txt,w,h,bg,fg,sub)).encode()).hexdigest()[:9], (int(420*w),int(420*h)), dr, w, h, loc, parent=parent, dirt=.5, emit=emit, bend=.004); box('sf', (w+.06,.10,h+.06), (loc[0],loc[1]+.056,loc[2]), rustm(), parent, .004)
def window(x, y, z, w=1.1, h=1.25, lit=0, parent=None, grill=True, seed=0):
    fr = paintm(('#6e4a2c','#2f5d4c','#d9d3c2')[seed % 3], wear=.5, size=.6); box('wd', (w,.06,h), (x,y+.10,z), simple('#0c0e12', .15) if not lit else pmat(('wl', lit), lambda: quiet(emis('#ffcf8a' if lit == 1 else '#dfeaff', 1.6))), parent, 0)
    for a, b, l in (((w+.14,.16,.07),(x,y-.01,z+h/2+.03),0),((w+.14,.16,.07),(x,y-.01,z-h/2-.03),0),((.07,.16,h),(x-w/2-.03,y-.01,z),0),((.07,.16,h),(x+w/2+.03,y-.01,z),0),((.04,.07,h),(x,y+.05,z),0)): box('wf', a, b, fr, parent, .004)
    box('ch', (w+.5,.55,.07), (x,y-.24,z+h/2+.16), plaster('concrete_wall_006', 2.4, None, 1, 2.0, .6), parent, .008)
    if grill:
        for i in range(6): cyl('gv', (x-w/2+w*(i+.5)/6,y-.06,z-h/2), (x-w/2+w*(i+.5)/6,y-.06,z+h/2), .007, rustm(.3), parent, 6, 0)
        for j in range(3): cyl('gh', (x-w/2,y-.06,z-h/2+h*(j+.5)/3), (x+w/2,y-.06,z-h/2+h*(j+.5)/3), .007, rustm(.3), parent, 6, 0)
def shutter(x, y, w, h, col, parent=None):
    n = int(h/.085); prof = []
    for i in range(n): z = i*h/n; prof += [(z,0),(z+h/n*.35,-.022),(z+h/n*.75,-.020)]
    prof.append((h,0)); V = [(sx*w/2,d,z) for z, d in prof for sx in (-1,1)]; mesh('sh', V, [(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)], paintm(col, wear=.6), parent, False, loc=(x,y,0))
def shop(x, y, w, h, kind, parent=None, seed=0):
    """open shop: a real room with tube light and packed shelves"""
    q = R(seed+40); wl = plaster('painted_plaster_wall', 2.5, ('#c9b98f','#9fb9ae','#c7a78f','#b9b6a4')[seed % 4], .9, .8, .12); dp = 2.6
    for s, l in (((w,.05,h),(x,y+dp,h/2)),((.05,dp,h),(x-w/2,y+dp/2,h/2)),((.05,dp,h),(x+w/2,y+dp/2,h/2)),((w,dp,.05),(x,y+dp/2,h)),((w,dp,.06),(x,y+dp/2,.13))): box('rm', s, l, wl, parent, 0)
    box('tl', (1.15,.04,.04), (x,y+.55,h-.12), quiet(emis('#e6f0ff', 26)), parent, .01); area((x,y+.7,h-.2), 34, '#ffeed2' if seed % 2 else '#e4eeff', 1.2, (x,y+1.2,0)); pal = ['#c23a2a','#d9a53a','#2f6fa8','#3f8a52','#e4dcc8','#a8432f','#6a4a86','#d9d9d2','#e07a2c','#28475e']
    for zz in np.arange(.55, h-.35, .42):
        box('sv', (w-.1,.34,.022), (x,y+dp-.22,zz), pbrm('wood_table_worn', 1.2, None, 1, .3), parent, .002); xx = x-w/2+.10
        while xx < x+w/2-.22:
            bw = q.uniform(.07,.20); bh = q.uniform(.12,.33); k = int(q.integers(1,3)); c = pal[int(q.integers(0,10))]
            box('pk', (bw,.16,bh), (xx+bw/2,y+dp-.24,zz+.012+bh/2), prod(c, int(q.integers(0,5))), parent, .006); xx += bw+q.uniform(.004,.03)
    box('ct', (w*.62,.5,.95), (x-w*.12,y+.62,.60), pbrm('wood_table_worn', 1.4, None, 1, .4), parent, .01); box('cg', (w*.62,.02,.5), (x-w*.12,y+.36,.80), glass(), parent, 0)
    if seed % 3 == 1:      # clothes on hangers
        for i in range(int(w/.24)): drape((x-w/2+.2+i*.24,y+.25,h-.42), .20, .62+.12*(i % 3), pal[(i*3+seed) % 10], parent, seed+i)
    else:                  # strips of packets
        for i in range(int(w/.30)):
            for k in range(5): box('pkt', (.13,.02,.15), (x-w/2+.2+i*.30,y+.20,h-.30-.17*k), prod(pal[(i+seed) % 10], (i+k) % 5), parent, .006, rot=(q.uniform(-.1,.1),0,q.uniform(-.25,.25)))
    for i in range(3): box('sack', (.42,.34,.55), (x+w*.30-.46*i,y+.12,.42), clothm(('#b79a6a','#cbb88a','#a98a58')[i % 3], .3), parent, .10, seg=4)
    for i in range(3): model('cardboard_box_01', None, (x+w*.32,y+.75+.02*i,.16+.33*i), q.uniform(-.3,.3), .95, parent)
def prod(c, k):
    def f(): n = N('prd'); o = n.coord('Object', (1,1,1)); s = n.add('SeparateXYZ'); n.l.new(o, s.inputs[0]); b = n.math('LESS_THAN', n.math('ABSOLUTE', s.outputs[2]), .02+.012*k); w = n.ramp(n.noise(38, 2), .52, .55); n.p(Base_Color=n.mix(n.math('MULTIPLY', b, .85), n.mix(n.math('MULTIPLY', w, .35), srgb(c), srgb('#f0e6d0')), srgb(('#f4efe2','#f0c93a','#1d2b3a','#c22f2a','#ffffff')[k])), Roughness=.38); return n.m
    return pmat(('prod', c, k), f)
def building(x0, w, floors, wall, seed=0, y=5.2, ground=(), lit=(), balcony=False, gh=3.3, fh=3.1, dep=9):
    """one house of the bazaar street: shops below, homes above"""
    e = empty('bld'); q = R(seed); H = gh+floors*fh; xc = x0+w/2; pil = plaster('concrete_wall_006', 2.6, '#d8d2c4', .6, 2.3, .45)
    box('bw', (w-.02,dep,H-gh), (xc,y+dep/2,gh+(H-gh)/2), wall, e, .01); box('pr', (w,.18,.9), (xc,y+.05,H+.4), wall, e, .02); box('slab', (w+.02,.9,.14), (xc,y-.10,gh), pil, e, .01); box('bk', (w,.2,gh), (xc,y+3.0,gh/2), pil, e, 0)
    for f in range(1, floors): box('bd', (w,.12,.16), (xc,y-.05,gh+f*fh), pil, e, .01)
    n = max(1, len(ground)); sw = w/n
    for i, g in enumerate(ground):
        cx = x0+sw*(i+.5); kind, sgn, bg, fg, sub = g
        [box('pl', (.24,.30,gh), (cx+s*sw/2,y+.08,gh/2), plaster('painted_plaster_wall', 1.6, ('#d8c48c','#a9c4bd','#d9a98a')[seed % 3], .95, 1.1, .2), e, .01) for s in ((-1, 1) if i == n-1 else (-1,))]
        if kind == 'open': shop(cx, y+.06, sw-.26, gh-.75, None, e, seed*7+i)
        else: shutter(cx, y+.16, sw-.26, gh-.72, kind, e)
        shopsign(sgn, sw-.3, .72, (cx,y-.12,gh-.36), bg, fg, sub, e, .25 if kind == 'open' else 0)
        if i % 2 == seed % 2: awning(cx, y-.10, sw-.1, gh-.80, e, seed+i)
    nw = max(1, int(w/2.3))
    for f in range(floors):
        for i in range(nw):
            cx = x0+w*(i+.5)/nw; z = gh+f*fh+1.65
            if balcony and i == seed % nw: balc(cx, y, gh+f*fh, 2.1, e, seed+f)
            window(cx, y-.03, z, 1.05+.1*(seed % 3), 1.25, (1 if q.uniform() < .6 else 2) if (f, i) in lit else 0, e, True, seed)
            if q.uniform() < .38: model('exterior_aircon_unit', 'exterior_aircon_unit_rusted' if q.uniform() < .5 else 'exterior_aircon_unit', (cx+.35,y-.25,z-1.38), 0, .95, e)
    for xx in (x0+.22,): cyl('dp', (xx,y-.09,.1), (xx,y-.09,H), .055, simple('#8b8f8c', .55, bump=0), e, 14)
    return e
def awning(x, y, w, z, parent, seed=0): c = ('#2c6fae','#c9772b','#3a7f4c','#a83232')[seed % 4]; t = [(-w/2,0,.0),(w/2,0,.0),(w/2,-1.05,-.36),(-w/2,-1.05,-.36)]; nx = 40; V = [(-w/2+w*i/nx, -1.05*j/6, .05-.36*j/6+.018*math.sin(i*PI/1.25)) for j in range(7) for i in range(nx+1)]; mesh('aw', V, [(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(6) for i in range(nx)], paintm(c, wear=.7, size=1.5), parent, True, loc=(x,y,z)); [cyl('as', (x+s*w*.46,y,z-.55), (x+s*w*.46,y-1.0,z-.33), .012, rustm(), parent, 8) for s in (-1,1)]
def balc(x, y, z, w, parent, seed=0):
    box('bs', (w,.95,.12), (x,y-.45,z+.06), plaster('concrete_wall_006', 2.4, None, 1, 2.0, .7), parent, .01); m = paintm(('#3b4a52','#7a2f24','#23523f')[seed % 3], wear=.6, size=.5); [cyl('br', (x-w/2+.04+i*(w-.08)/16,y-.88,z+.12), (x-w/2+.04+i*(w-.08)/16,y-.88,z+1.02), .009, m, parent, 6, 0) for i in range(17)]; box('bh', (w,.05,.04), (x,y-.88,z+1.04), m, parent, .006); q = R(seed)
    for i in range(3): c = ('#b5402f','#e3dccb','#2f5f93','#d8a02e','#3f7a58')[int(q.integers(0,5))]; drape((x-w/2+.35+i*.62,y-.905,z+1.07), .46, q.uniform(.55,.95), c, parent, seed+i)
def drape(p, w, h, col, parent=None, seed=0): V = [(p[0]+w*(i/12-.5), p[1]-.012-.018*math.sin(i*1.3+seed)*(j/6), p[2]-h*j/6) for j in range(7) for i in range(13)]; mesh('dr', V, [(j*13+i,j*13+i+1,(j+1)*13+i+1,(j+1)*13+i) for j in range(6) for i in range(12)], clothm(col, .3), parent, True)
def wires(x0, x1, y, z, n=5, seed=0, sag=.55):
    q = R(seed)
    for i in range(n): dy, dz = q.uniform(-.35,.35), q.uniform(-.5,.2); s = sag*q.uniform(.7,1.5); tube('wr', [(x0+(x1-x0)*t, y+dy, z+dz-s*4*t*(1-t)) for t in np.linspace(0,1,9)], .009, simple('#101012', .6), None, 1)
def epole(x, y, h=7.2):
    m = plaster('concrete_wall_006', 1.6, None, 1, .95, .7); mesh('ep', [(sx*a,sy*b,z) for z, a, b in ((0,.13,.10),(h,.08,.07)) for sx, sy in ((-1,-1),(1,-1),(1,1),(-1,1))], [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)], m, None, False, .012, loc=(x,y,0)); [box('ca', (1.5,.07,.09), (x,y,h-z), rustm(), None, .004) for z in (.35,.85)]
    for z in (.35,.85):
        for i in (-.65,-.25,.25,.65): cyl('is', (x+i,y,h-z+.04), (x+i,y,h-z+.17), .035, simple('#5a2f20', .2, coat=.6), None, 14, .008, .022)
    model('power_box_01', None, (x,y-.16,1.55), 0, 1.0)
    # street light arm
    tube('la', [(x,y,h-1.3),(x,y-.5,h-.95),(x,y-1.5,h-.80)], .022, rustm(), None); box('lh', (.16,.42,.07), (x,y-1.65,h-.80), paintm('#b9bcbc', wear=.2), None, .02)
def ground(wet=0.0):
    mesh('rd', [(-90,-14,0),(90,-14,0),(90,2.2,0),(-90,2.2,0)], [(0,1,2,3)], asphaltm(2.6, .62, wet), None, False); mesh('pv', [(-90,2.36,.14),(90,2.36,.14),(90,9,.14),(-90,9,.14)], [(0,1,2,3)], pbrm('concrete_pavement', 2.2, None, 1, .6, .02, .8, .9), None, False)
    ka, kb = pbrm('concrete_wall_006', 1.4, '#d9b13a', .85, .5), pbrm('concrete_wall_006', 1.4, '#2a2a2a', .85, .5)
    for i in range(-40, 40): box('kb', (.595,.17,.20), (i*.6,2.28,.065), ka if i % 2 else kb, None, .018)
WALLS = dict(y=lambda: plaster('yellow_plaster', 3.0, '#e0b25a', .55, 1.1), b=lambda: plaster('blue_plaster_weathered', 3.2, None, 1, 1.05), r=lambda: plaster('red_plaster_weathered', 3.0, '#d98a6a', .4, 1.05), g=lambda: plaster('painted_plaster_wall', 3.0, '#8fb08a', .85, 1.0), w=lambda: plaster('damaged_plaster', 3.4, '#e4dccb', .6, 1.15), p=lambda: plaster('painted_plaster_wall', 3.0, '#d99a8c', .85, 1.0), c=lambda: plaster('grey_plaster_02', 3.0, None, 1, 1.0))
def bazaar(hour='dusk', lit=True, far=True, wet=0.0):
    ground(wet); B = building; L = {(0,0),(1,1),(0,2)} if lit else ()
    B(-3.4, 6.6, 2, WALLS['b'](), 1, ground=(('#4d7d8c','श्री मेडिकल','#f3f3ee','#c01c1c','२४ तास सेवा'),('open','किराणा भंडार','#0f4f8a','#ffe9a8','सर्व प्रकारचे मसाले मिळतील')), lit=L, balcony=True)
    B(3.2, 5.2, 3, WALLS['y'](), 2, ground=(('open','कापड दुकान','#8a1f3a','#ffe7c0',''),('open','मोबाईल रिपेअर','#1b1b22','#ffd23a','')), lit=L)
    B(-8.4, 5.0, 3, WALLS['p'](), 3, ground=(('open','चहा · नाश्ता','#f0c22c','#7a1414',''),('#5c6b4a','स्टेशनरी','#e9e2d0','#1c3f77','')), lit=L, balcony=True)
    if far:
        for i, (x, w, f, c) in enumerate(((8.4,6,2,'w'),(14.4,5,3,'g'),(19.4,7,2,'r'),(26.4,6,3,'c'),(32.4,8,2,'y'),(-14.4,6,2,'w'),(-20.4,6,3,'y'),(-26.4,6,2,'g'),(-34.4,8,3,'r'))): B(x, w, f, WALLS[c](), 10+i, ground=(('#7a6a55','हॉटेल','#a01818','#fff0c0',''),('open' if i % 2 else '#54646e','ज्वेलर्स','#1b3f2a','#ffe08a','')), lit=L)
    for x in (-6.2, 6.8, 20, 34, -20): epole(x, 2.75)
    for a, b in ((-20,-6.2),(-6.2,6.8),(6.8,20),(20,34)): wires(a, b, 2.75, 6.6, 7, int(a*3) % 50)
    model('plastic_monobloc_chair_01', None, (-2.7,3.6,.14), 2.7); model('metal_trash_can', 'metal_trash_can_rust', (2.55,3.1,.14), 0, 1); model('trashbag', None, (2.95,3.0,.14), .4); model('cement_bag', None, (4.2,4.6,.14), .3); model('plastic_crate_03', None, (-3.1,4.5,.14), .2, 1.1); model('plastic_crate_01', None, (-3.1,4.5,.43), .1, 1.1); model('utility_box_01', None, (5.6,4.4,.14), 0); model('potted_plant_04', None, (.2,4.9,.14), 0, 1.6)

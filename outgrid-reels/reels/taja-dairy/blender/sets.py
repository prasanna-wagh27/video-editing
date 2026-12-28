"""Full-size locations of the taja-dairy reel: farm, society, flat landing, dairy room, kitchen, main road."""
from props import *
from props import HERE, UI
SUNNY = dict(elev=40, az=212, strength=.15, dust=.35, clouds=.40, ccol='#ffffff', sun_strength=7.6, sat=1.25); MORN = dict(elev=27, az=212, strength=.14, dust=1.0, clouds=.45, ccol='#fff1dc', sun_strength=5.6, sat=1.15)
ROOM = {**SUNNY, 'sun_strength': 4.4, 'strength': .115}
GRASS = lambda: textured('grass-color.jpg', 'grass-normal.jpg', .35, .9, '#86ad4a', .75)
def TILE(col='#f4f2ea', gr='#c9c6bc', s=(5,5), rough=.18, vert=True, rot=0):
    """glazed wall / floor tiles, s = tiles per metre"""
    def f():
        n = N('tile'); v = n.coord('Object'); q = n.add('SeparateXYZ'); n.set(q.inputs[0], v); u = n.math('ADD', q.outputs[0], q.outputs[1]) if vert else q.outputs[0]; w = q.outputs[2] if vert else q.outputs[1]; j = None
        for a, k in ((u, s[0]), (w, s[1])): g = n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', n.math('MULTIPLY', n.math('ADD', a, 50.0), k)), .5)); l = n.ramp(g, .5-.006*k*.6, .5-.006*k*.3); j = l if j is None else n.math('MAXIMUM', j, l)
        c = n.mix(n.math('MULTIPLY', n.noise(.8, 4, .6, v), .10), srgb(col), srgb('#b9b4a4')); n.p(Base_Color=n.mix(j, c, srgb(gr)), Roughness=n.math('ADD', rough, n.math('MULTIPLY', j, .6), True), Coat_Weight=.2); n.bump(n.math('SUBTRACT', 1.0, j), .35, .003); return n.m
    return mat(('tile', col, s, rough, vert), f)
def blob(p, r_, m):
    k = ('blob', m.name)
    if k not in MESHC or MESHC[k].name not in D().meshes: o = revolve('fl', [(max(.001, math.cos(t)), math.sin(t)*.6) for t in np.linspace(-PI/2, PI/2, 6)], m, None, 8, axis='Z', angle=180); MESHC[k] = o.data; D().objects.remove(o)
    o = link(D().objects.new('fl', MESHC[k])); o.location = p; o.scale = (r_,)*3
def flowers(x0, x1, y0, y1, n=100, seed=5, z=0):
    r = np.random.default_rng(seed); cs = [simple(c, .6, name='fl'+c) for c in ('#f2c21a','#e8563a','#f4f2ee','#d9459a')]; [blob((r.uniform(x0,x1), r.uniform(y0,y1), z+r.uniform(.12,.28)), r.uniform(.03,.055), cs[int(r.integers(4))]) for _ in range(n)]
def sunroom(k=1.0):
    """ceilings and side walls stay visible but let sun and sky through: bright rooms without a studio look"""
    for o in D().objects:
        if o.name.split('.')[0] in ('cl','sw','bm','cl_l','cl_k','cl_d','cbm','f') and o.type == 'MESH' and max(o.dimensions) > 2.0: o.visible_shadow = False; o.visible_diffuse = False
# ------------------------------------------------------------------ farm
def fodder(x0, x1, y0, y1, n=700, h=1.0, seed=2, zb_=-.03, sc=1.2, col=('#4f8a2a','#8fbf48')):
    """tall green fodder grass: arching blade clumps, instanced"""
    k = ('fod', h)
    if k not in MESHC or MESHC[k][0].name not in D().meshes:
        m = mat('fodl', lambda: (lambda n: (n.p(Base_Color=n.mix(n.noise(.9, 3, .5, n.coord('Object')), srgb(col[0]), srgb(col[1])), Roughness=.55, Specular_IOR_Level=.25), n.m)[1])(N('fodl'))); ms = []
        for c in range(4):
            r = np.random.default_rng(c); v, f = [], []
            for b in range(20):
                a = r.uniform(0, 6.28); L = h*r.uniform(.6,1.1); lean = r.uniform(.15,.55); x0_, y0_ = r.normal(0,.05,2); w = r.uniform(.010,.018); K = len(v)
                for i in range(6): t = i/5; d = lean*L*t*t; z = L*(t-.30*lean*t*t*t); px, py = x0_+math.cos(a)*d, y0_+math.sin(a)*d; ww = w*(1-t**2)+.001; v += [(px-math.sin(a)*ww, py+math.cos(a)*ww, z), (px+math.sin(a)*ww, py-math.cos(a)*ww, z)]
                f += [(K+2*i, K+2*i+1, K+2*i+3, K+2*i+2) for i in range(5)]
            me = D().meshes.new('fod'); me.from_pydata(v, [], f); me.materials.append(m); ms.append(me)
        MESHC[k] = ms
    r = np.random.default_rng(seed)
    for i in range(n): o = link(D().objects.new('fod', MESHC[k][int(r.integers(4))])); o.location = (r.uniform(x0,x1), r.uniform(y0,y1), zb_); o.rotation_euler = (0,0,r.uniform(0,6.28)); o.scale = (sc,sc,sc*r.uniform(.65,1.0))
def thatch(): return corr('#b9bec0', 13, axis='X', rust=.18, metal=.7, rough=.42)
def farm(f0=1, f1=100, cows=True, y=4.0, x0=-4.2, trough=True, trees=True, near=False):
    """goth: tin-roof shed with buffaloes at the trough, fodder field, Sahyadri behind. camera looks +y"""
    plane('gr', -240, 240, -60, 260, -.02, GRASS()); plane('dirt', -9, 9, -3, 11.6, .0, env.soil_mat(0, .22)); env.hills(haze='#bcd0dd', base='#5f7f45')
    fodder(-26, 26, 13.5, 18, 620, 1.35); fodder(-22, -8, 6, 12, 220, 1.15, 4); fodder(8.6, 22, 5, 12, 240, 1.15, 5)
    W = WOOD('#8a6a46', 1.3, .8); zf, zb = 2.75, 3.25; ys = y+3.6
    for x in np.arange(-6, 6.1, 3.0): cyl('po', (x,ys-1.3,0), (x,ys-1.3,zf), .075, W, None, 10); cyl('pb', (x,ys+3.2,0), (x,ys+3.2,zb), .075, W, None, 10); cyl('rf', (x,ys-1.9,zf-.03), (x,ys+3.8,zb+.05), .05, W, None, 8)
    a = math.atan2(zb-zf, 4.5); box('roof', (13.4,6.3,.03), (0,ys+.95,(zf+zb)/2+.13), thatch(), None, 0, rot=(a,0,0)); box('bwl', (12.6,.18,1.15), (0,ys+3.35,.57), PLAS('#e2c9a2'), None, .02)
    if trough: box('tr', (11.6,.62,.50), (0,y-1.05,.25), PLAS('#c9bda8'), None, .05); r = np.random.default_rng(3); fm = simple('#6da03a', .7, name='fdg', bump=.8); [blob((r.uniform(-5.6,5.6), y-1.05+r.uniform(-.2,.2), .53), r.uniform(.07,.12), fm) for _ in range(150)]; fodder(-5.7, 5.7, y-1.27, y-.83, 330, 1.0, 9, .46, .34)
    if cows:
        for i, x in enumerate((-4.6,-1.75,1.55,4.5)): buffalo((x, y+1.35, 0), -PI/2+(-.10,.08,-.05,.12)[i], (1,.97,1.02,.95)[i], ('#2e2926','#282321','#332c28','#2b2624')[i], eat=(.15,.75,.05,.62)[i], seed=i, frames=(f0,f1))
    if trees: [env.tree(k, (x,yy,-.1), h) for k, x, yy, h in (('neem1',-8.5,15,8.5),('mango1',7.8,17,8),('mango2',-14,24,9),('neem2',13.5,25,10),('mango1',1,31,9))]
def hay(loc, s=1.0):
    m = mat(('hay',), lambda: (lambda n, v: (n.p(Base_Color=n.mix(n.noise(38, 5, .75, v), srgb('#c59a45'), srgb('#ecd08a')), Roughness=.95, Specular_IOR_Level=.1), n.bump(n.noise(60, 5, .8, v), 1.0, .02), n.m)[2])(*(lambda n: (n, n.coord('Object', (1,1,4))))(N('hay')))); revolve('hay', [(.001,1.5),(.35,1.38),(.75,.95),(.95,.45),(.98,.0)], m, None, 40, loc, axis='Z', angle=60).scale = (s,)*3
def farmtable(loc=(0,0,0), z=.92, w=1.5):
    """dry-stone wall with a timber top, used as the near stage on the farm"""
    e = empty('ft', loc); box('st', (w,.52,z-.06), (0,0,(z-.06)/2), textured('stone-color.jpg', 'stone-normal.jpg', 1.2, .9, '#a89c88', .8), e, .02); [box('tp', (w+.10,.185,.055), (0,(i-1)*.19,z-.0275), textured('wood-color.jpg', 'wood-normal.jpg', 1.7,   .42, '#f0ad62', .85, nstr=.35, vary=.12), e, .008) for i in range(3)]; return e
# ------------------------------------------------------------------ society
def tower(loc, wall, trim, name, floors=8, seed=0, rot=0, lit=None):
    """residential building: stilt parking, balconies with railings, chajjas, washing, water tank"""
    e = empty('tower', loc, None, (0,0,rot)); FH = 3.05; W = PLAS(wall); T = PLAS(trim); WH = simple('#f2f0ea', .5, name='wfr'); GL = simple('#26384a', .06, coat=1, name='twg'); RL = simple('#5b6166', .4, .6, name='rail'); r = np.random.default_rng(seed); X = 12.0
    box('b', (X,9,floors*FH), (0,4.5,3.0+floors*FH/2), W, e, 0); box('par', (X+.2,9.2,.9), (0,4.5,3.0+floors*FH+.45), T, e, .02); box('tk', (2.6,2.6,2.2), (2.5,5,3.0+floors*FH+2.0), W, e, .03); box('stl', (X,.3,.5), (0,.15,2.75), T, e, 0); box('dk', (X-1,.1,2.9), (0,4,1.4), simple('#3a3d40', .8, name='stdk'), e, 0)
    for x in np.linspace(-X/2+.3, X/2-.3, 5): box('col', (.45,.6,3.0), (x,.35,1.5), T, e, .02)
    def bay(e2):
        box('sl', (3.5,1.35,.14), (0,-.68,.0), T, e2, .01); box('dg', (2.3,.06,2.25), (0,-.02,1.20), GL, e2, 0); [box('df', (.07,.09,2.3), (x,-.04,1.20), WH, e2, .004) for x in (-1.15,0,1.15)]; box('dt', (2.4,.09,.07), (0,-.04,2.34), WH, e2, .004); box('tr', (3.5,.07,.10), (0,-1.31,1.05), WH, e2, .01); box('sk', (3.5,.09,.34), (0,-1.31,.24), T, e2, .01)
        for x in np.linspace(-1.7, 1.7, 15): box('bl', (.03,.03,.68), (x,-1.31,.72), RL, e2, 0)
        for s in (-1,1): box('sd', (.09,1.3,1.05), (s*1.72,-.66,.55), T, e2, .01)
    def win(e2):
        box('wg', (1.35,.06,1.35), (0,-.02,1.65), GL, e2, 0); [box('wf', a[:3], (a[3],-.05,a[4]), WH, e2, .004) for a in ((1.5,.09,.08,0,2.34),(1.5,.09,.08,0,.96),(.08,.09,1.4,-.71,1.65),(.08,.09,1.4,.71,1.65),(.05,.08,1.35,0,1.65))]; box('ch', (1.9,.60,.08), (0,-.30,2.52), T, e2, .01); box('si', (1.6,.2,.07), (0,-.10,.90), T, e2, .01)
    cl = [simple(c, .85, name='cl'+c) for c in ('#d9534a','#3a78b5','#f0c44a','#f3efe6','#5aa06a','#b0538f')]
    for f in range(floors):
        z = 3.0+f*FH
        for x in (-4.05,4.05): place(('bay',wall,trim), bay, (x,0,z), 0, e)
        for x in (-1.1,1.1): place(('win',wall,trim), win, (x,0,z), 0, e)
        for x in (-4.05,4.05):
            if r.random() < .45: [box('cl', (.34,.02,.55), (x-1.1+i*.42,-1.2,z+1.85), cl[int(r.integers(6))], e, .004) for i in range(int(r.integers(2,5)))]; cyl('ln', (x-1.7,-1.2,z+2.14), (x+1.7,-1.2,z+2.14), .008, RL, e, 6, 0)
            if r.random() < .5: [box('pp', (.22,.22,.24), (x+q,-1.10,z+.19), simple('#b9633a', .8, name='pp'), e, .02) or blob_on(e, (x+q,-1.10,z+.48), .26) for q in (-1.3,1.25)]
    if name: box('nb', (7.4,.14,1.75), (0,-1.52,3.55), simple(GRN, .4, name='nbd'), e, .03); label(name, .98, (0,-1.60,3.55), (PI/2,0,0), '#ffffff', e)
    return e
def blob_on(e, p, s):
    k = ('bushb',)
    if k not in MESHC or MESHC[k].name not in D().meshes:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); q = np.random.default_rng(1)
        for v in bm.verts: v.co *= 1+.16*math.sin(v.co.x*9+1)*math.sin(v.co.y*8)*math.sin(v.co.z*10+2)+q.uniform(-.10,.10)
        me = D().meshes.new('bushb'); bm.to_mesh(me); bm.free(); me.materials.append(simple('#4f8a34', .8, name='bushb', bump=1.0)); MESHC[k] = me
    o = link(D().objects.new('bushb', MESHC[k]), e); o.location = p; o.scale = (s,s,s*.9); return True
def asphalt():
    def f(): n = N('asph'); v = n.coord('Object'); a = n.noise(60, 3, .7, v); b_ = n.noise(.35, 6, .65, v); n.p(Base_Color=n.mix(n.math('MULTIPLY', b_, .5), srgb('#6d6f73'), srgb('#84868a')), Roughness=.8); n.bump(a, .22, .006); return n.m
    return mat(('asph',), f)
def society(n=3, wall_y=6.0, trees=True, gate=True, x0=0):
    """road in front (y<4), compound wall with gate, garden and towers behind. camera looks +y"""
    plane('gr', -200, 200, 0, 260, -.05, GRASS()); plane('rd', -120, 120, -60, 3.0, 0, asphalt()); plane('pv', -120, 120, 3.0, wall_y, .10, textured('paving-color.jpg', 'paving-normal.jpg', .6, .8, '#d8cdb8', .7, 'FLAT', .8)); plane('in', -40, 40, wall_y, 40, .02, textured('paving-color.jpg', 'paving-normal.jpg', .5, .8, '#cfc6b6', .6, 'FLAT', .8))
    for i, x in enumerate(np.arange(-24, 24, .9)): box('kb', (.88,.20,.22), (x+.45,3.0,.06), simple('#f2f1ec' if i % 2 else '#1d1e20', .7, name='kbw%d' % (i % 2)), None, .02)
    W = PLAS('#efe3cb'); T = PLAS('#b9633a'); GX = 2.6 if gate else 0
    for s in (-1,1): box('cw', (24,.22,1.45), (s*(GX+12),wall_y,.82), W, None, .02); box('cc', (24.1,.32,.10), (s*(GX+12),wall_y,1.60), T, None, .02); (box('gp', (.6,.6,2.4), (s*GX,wall_y,1.2), T, None, .03), box('gc', (.75,.75,.12), (s*GX,wall_y,2.45), W, None, .02)) if gate else None
    TW = [('#f1dfbd','#c9773f'),('#e8e4d8','#3f7f8f'),('#f0cfae','#8a4b3a')]; nm = ('सोसायटी १','सोसायटी २','सोसायटी ३'); L = []
    for i in range(n): x = (i-(n-1)/2)*14.6+x0; L.append(tower((x, 15.5+(abs(i-(n-1)/2)*1.5), 0), *TW[i], nm[i] if n > 1 else 'आपली सोसायटी', (8,9,8)[i] if n > 1 else 9, i, 0))
    if trees: [env.tree(k, (x,y,0), h) for k, x, y, h in (('mango1',-8.2,10.5,5.2),('neem1',8.6,10.8,5.6),('neem2',-20,12,6.5),('mango2',20,12,6.5))]; [env.tree(('bush1','bush2')[i % 2], (s*(3.8+i*1.5),7.2,0), 1.1+.2*(i % 3)) for i in range(9) for s in (-1,1)]
    flowers(-14, -3.2, 6.7, 7.8, 70, 4); flowers(3.2, 14, 6.7, 7.8, 70, 6); return L
# ------------------------------------------------------------------ flat landing (open gallery)
def door(x, name, no, col='#8a4f2c', open_=0, y=0.0, rot=0, hw=1.5):
    """flat entrance; returns the hinge empty"""
    e = empty('door', (x,y,0), None, (0,0,rot)); F_ = WOOD('#6b3d22', 1.6, .4); [box('fr', (.09,.16,2.18), (s*.505,-.02,1.09), F_, e, .008) for s in (-1,1)]; box('ft', (1.10,.16,.09), (0,-.02,2.20), F_, e, .008); 
    if open_:
        I_ = simple('#f3dcb0', .9, name='inn'); box('ibw', (hw*2,.05,2.9), (0,3.0,1.45), I_, e, 0); [box('isw', (.05,3.0,2.9), (s*hw,1.6,1.45), I_, e, 0) for s in (-1,1)]; box('icl', (hw*2,3.0,.05), (0,1.6,2.9), simple('#f6f0e2', .9, name='icl'), e, 0); plane('ifl', -hw, hw, .12, 3.0, .001, TILE('#ddd0b8', '#a89c88', (1.67,1.67), .14, False)).parent = e; light('AREA', (0,1.7,2.8), 60, '#ffe6bd', 1.6, (0,1.7,0), e); box('cab', (1.1,.40,.80), (-.2,2.75,.40), WOOD('#a9713f', 1.5, .4), e, .008); box('pf', (.62,.03,.44), (-.2,2.96,1.62), WOOD('#6b3d22', 2, .4), e, .006); box('pf2', (.52,.03,.34), (-.2,2.95,1.62), simple('#7fae8a', .6, name='pic1'), e, 0); revolve('vs', [(.001,0),(.05,0),(.07,.09),(.035,.19),(.045,.22),(.001,.20)], simple('#2f7f9a', .3, coat=.5, name='vase'), e, 32, (.10,2.70,.80), axis='Z')
    else: box('dk', (.92,.02,2.12), (0,.42,1.06), simple('#d9b88a', .9, name='innw'), e, 0)
    h = empty('hinge', (-.455,-.02,0), e); w = WOOD(col, 1.4, .32); box('d', (.91,.045,2.13), (.455,0,1.075), w, h, .004); w2 = WOOD('#a5683c', 1.8, .30)
    for px in (.235,.675):
        for pz, ph in ((.55,.70),(1.45,.82)): box('pn', (.32,.018,ph), (px,-.026,pz), w2, h, .012)
    B = BRASS(); cyl('kn', (.83,-.03,1.02), (.83,-.085,1.02), .012, B, h, 12); box('kl', (.115,.014,.020), (.79,-.085,1.02), B, h, .005); cyl('ph', (.455,-.024,1.60), (.455,-.036,1.60), .014, B, h, 16); h.rotation_euler = (0,0,open_)
    np_ = png('np_'+no, lambda: nameplate(name, no)); box('nb', (.34,.018,.17), (.80,-.01,1.62), WOOD('#4a2a18', 2, .35), e, .006); card(np_, .315, .145, (.80,-.0205,1.62), (PI/2,0,0), e, rough=.35); box('bl', (.075,.02,.075), (.80,-.01,1.32), simple('#f3f1ea', .35, name='bell'), e, .006); box('bb', (.035,.012,.035), (.80,-.022,1.32), simple('#d9d6cc', .3, name='bellb'), e, .004)
    try: J.garland(J.catenary((-.50,-.115,2.23), (.50,-.115,2.23), .10, 14), e, .026)
    except Exception as ex: print('garland', ex)
    for i in range(7): prism('lf', [(0,0),(.028,-.05),(0,-.15),(-.028,-.05)], -.001, .001, simple('#3d7d2c', .45, name='tor'), e, 0, (-.42+i*.14,-.125,2.20-.095*math.sin(PI*(.08+i*.14))), (.12,0,0))
    box('mt', (.85,.5,.016), (0,-.42,.008), textured('fabric-color.jpg', 'fabric-normal.jpg', 3, .95, '#7a3b2a', .9), e, .006); return h
def nameplate(name, no):
    im = Image.new('RGB', (900, 415), '#f0dcae'); d = ImageDraw.Draw(im); d.rectangle([14,14,886,401], outline='#7a4a1e', width=8); d.text((450, 165), name, font=Ft(150, 700), fill='#4a260e', anchor='mm'); d.text((450, 320), no, font=Ft(92, 600), fill='#7a4a1e', anchor='mm'); return im
NMS = [('पाटील','१०१'),('कुलकर्णी','१०२'),('शिंदे','१०३'),('जाधव','१०४'),('देशमुख','१०५'),('मोरे','१०६')]
def landing(n=1, open_=(0,), dx=2.9, x0=0, wall='#f3dfba'):
    """long gallery wall at y=0 with n doors; sun comes in from the open side behind the camera"""
    w = 40; box('wl', (w,.12,3.2), (0,.10,1.6), PLAS(wall), None, 0) if False else None; W = PLAS(wall); T = TILE('#c9a27a', '#8f7a60', (3,3), .3)
    xs = [x0+(i-(n-1)/2)*dx for i in range(n)]; edges = [-14]+[v for x in xs for v in (x-.55, x+.55)]+[14]
    for i in range(0, len(edges), 2): a, b = edges[i], edges[i+1]; box('w', (b-a,.12,3.1), ((a+b)/2,.06,1.55), W, None, 0); box('dd', (b-a-.0,.015,1.0), ((a+b)/2,-.007,.5), T, None, 0)
    for x in xs: box('wt', (1.10,.12,.86), (x,.06,2.67), W, None, 0)
    plane('fl', -14, 14, -7.5, 0.12, 0, TILE('#ddd0b8', '#a89c88', (1.67,1.67), .14, False)); box('cl', (28,7.6,.12), (0,-3.7,3.10), simple('#f4efe4', .9, name='cl_l'), None, 0); H = [door(x, *NMS[i % 6], open_=open_[i % len(open_)], hw=min(1.5, dx/2-.03) if n > 1 else 1.5) for i, x in enumerate(xs)]
    sunroom(); return xs, H
# ------------------------------------------------------------------ dairy room
def chiller(loc=(0,0,0), rot=0, w=.86, h=1.86, d=.64, stock=True, parent=None):
    """small upright glass-door chiller"""
    e = empty('chl', loc, parent, (0,0,rot)); WB = simple('#f4f5f3', .3, coat=.4, name='chw'); IN = simple('#fbfcfa', .4, name='chi', emit='#eaf6ff', es=.35); BKK = simple('#1c1f22', .5, name='chk')
    box('bk', (w,.05,h-.12), (0,d/2-.025,h/2+.04), WB, e, .01); [box('sd', (.05,d,h-.12), (s*(w/2-.025),0,h/2+.04), WB, e, .012) for s in (-1,1)]; box('tp', (w+.004,d+.004,.30), (0,0,h-.15), WB, e, .015); box('bt', (w-.004,d+.006,.26), (0,0,.17), WB, e, .012); box('ft', (w-.08,d-.10,.05), (0,0,.025), BKK, e, 0); [box('gr', (w-.16,.008,.012), (0,-d/2-.005,.11+i*.03), BKK, e, 0) for i in range(5)]; box('ib', (w-.10,.01,h-.6), (0,d/2-.055,h/2), IN, e, 0)
    box('hd', (w-.03,.012,.25), (0,-d/2-.004,h-.15), simple(GRN, .3, coat=.5, name='chh', emit=GRN, es=.35), e, .004); label('ताजं', .165, (0,-d/2-.012,h-.150), (PI/2,0,0), '#fffaf0', e, emit=.9); zs = [.31,.64,.97,1.30]
    for z in zs: box('sh', (w-.11,d-.12,.012), (0,.01,z-.008), glass('#e4f0ee', .2, 'shg'), e, .002); box('se', (w-.11,.012,.022), (0,-d/2+.075,z-.008), simple('#c9ced0', .3, .8, name='shs'), e, .002)
    [box('led', (.012,.012,h-.62), (s*(w/2-.062),-d/2+.055,h/2+.0), emis('#f2faff', 9), e, 0) for s in (-1,1)]; l = light('AREA', (0,-d/2+.10,h-.34), 7, '#f1f8ff', .5, (0,.05,.3), e)
    fr = simple('#d3d7d8', .25, .8, name='chf'); [box('df', (.045,.035,h-.60), (s*(w/2-.03),-d/2-.012,h/2-.0), fr, e, .006) for s in (-1,1)]; [box('dh', (w-.02,.038,.045), (0,-d/2-.0145,z), fr, e, .006) for z in (.315,h-.315)]; box('dg', (w-.10,.006,h-.64), (0,-d/2-.012,h/2), glass('#eaf4f4', .10), e, 0); box('hn', (.022,.035,.42), (w/2-.055,-d/2-.055,1.0), BKK, e, .008)
    if stock:
        for zi, z in enumerate(zs):
            if zi == 3:
                for i in range(6): ghee((-.30+i*.12,-.14,z), 0, 1, e); ghee((-.30+i*.12,0.0,z), 0, 1, e)
            elif zi == 2:
                for i in range(3): matka((-.235+i*.235,-.10,z), .3*i, .98, e)
            else: [bottle((-.31+i*.103,-.17+j*.13,z), .1*((i*7+j*3) % 5-2), e) for i in range(7) for j in range(3)]
    return e
def steeltable(loc=(0,0,0), w=1.7, d=.7, z=.86, rot=0):
    e = empty('stt', loc, None, (0,0,rot)); S_ = mat(('brush',), lambda: (lambda n, v: (n.p(Base_Color=srgb('#c4c8ca'), Metallic=1.0, Roughness=n.math('ADD', .22, n.math('MULTIPLY', n.noise(30, 4, .6, v), .16))), n.m)[1])(*(lambda n: (n, n.coord('Object', (.06,1,1))))(N('brush')))); box('t', (w,d,.035), (0,0,z-.0175), S_, e, .008); box('sh', (w-.12,d-.10,.02), (0,0,.25), S_, e, .004); [cyl('l', (sx*(w/2-.06),sy*(d/2-.06),0), (sx*(w/2-.06),sy*(d/2-.06),z-.03), .02, S_, e, 14) for sx in (-1,1) for sy in (-1,1)]; return e
def dairy(t=(5,45), chl=True, stacks=True, sign=False, wall='#e6d6b4'):
    """small clean dairy room, open towards -y; returns the clock"""
    TL = TILE(wall, '#f6efdd', (5,5), .16); G2 = TILE(GRN, '#d9d6cc', (5,5), .18); plane('fl', -4, 4, -7, 2.4, 0, TILE('#b98d6a', '#8a6a50', (1.67,1.67), .2, False)); box('bw', (6.0,.12,3.2), (0,2.3,1.6), TL, None, 0); box('bb', (6.0,.012,.2), (0,2.233,1.10), G2, None, 0) if False else box('bb', (6.0,.012,.20), (0,2.233,1.90), G2, None, 0); [box('sw', (.12,8.6,3.2), (s*2.65,-1.9,1.6), PLAS('#f2ead8'), None, 0) for s in (-1,1)]; box('cl', (5.6,8.6,.1), (0,-1.9,3.22), simple('#f6f3ea', .9, name='cl_d'), None, 0)
    tubelight((-1.0,.6,3.12), 1.2, 0, 6, 22); tubelight((1.0,.6,3.12), 1.2, 0, 6, 22)
    if chl: chiller((-1.15,1.85,0), 0)
    if stacks:
        for sx, k in ((1.35,4),(1.85,3)): [crate((sx,1.78,i*.195), 0, None, (4,3), i == k-1, col=(GRN,'#2b6cb0')[i % 2] if False else GRN, seed=i) for i in range(k)]
        crate((1.35,1.30,0), .06, None, (4,3), True, seed=9); can((.30,1.92,0)); can((.72,1.95,0), .5)
    plant((-2.25,1.7,0), .9); sunroom()
    return clock((.25,2.20,2.42), (0,0,0), .22, None, t)
def signwall(col='#f3b544'):
    """front wall of the dairy with room for the 3D logo"""
    box('wl', (9,.3,6), (0,.15,3), PLAS(col, .8), None, 0); box('wb', (9,.05,.9), (0,-.02,.45), PLAS('#a8482a', .8), None, .01); plane('gr', -40, 40, -40, 0, 0, textured('paving-color.jpg', 'paving-normal.jpg', .6, .8, '#d8cdb8', .7, 'FLAT', .8))
def logo3d(loc, size, parent=None, mats=None):
    """raised letters ता + ज; returns [ता, ज, drop, drop rest position]"""
    G_ = simple(GRN, .28, coat=.6, name='lgo'); e = empty('lg', loc, parent, (PI/2,0,0)); k = size; O_ = [text(g, k, (0,0,0), (0,0,0), G_, None, 'Anek-700.ttf', 'LEFT', .045*k, bevel=.004*k) for g in ('त','ा','ज')]; C.view_layer.update(); bb = [(min(c[0] for c in o.bound_box), max(c[0] for c in o.bound_box), max(c[1] for c in o.bound_box)) for o in O_]
    ov = .045*k; W = sum(b[1]-b[0] for b in bb)-2*ov; x = -W/2; X = []
    for b in bb: X.append(x-b[0]); x += b[1]-b[0]-ov
    top = bb[2][2]; g1 = (X[0]+bb[0][0]+X[1]+bb[1][1])/2; g2 = X[2]+(bb[2][0]+bb[2][1])/2; q1, q2 = empty('lta', (g1,0,0), e), empty('lja', (g2,0,0), e); out = [q1, q2]
    for o, q, xx, b in ((O_[0],q1,X[0],bb[0]),(O_[1],q1,X[1],bb[1]),(O_[2],q2,X[2],bb[2])): o.parent = q; i = O_.index(o); o.data.extrude += .0018*k*i; o.location = (xx-q.location.x, top-b[2]+.0007*k*i, 0)   # neighbours overlap: no two faces may share a plane, or the joints turn black
    xd = g2+.05*k; yd = top+.165*k; sk = empty('sk', (0,0,0), e); SM = simple('#fbe3b0', .9, name='sketch')
    for o, xx, b in zip(O_, X, bb): c_ = o.data.copy(); c_.extrude = .002; c_.bevel_depth = 0; c_.materials.clear(); c_.materials.append(SM); w_ = link(D().objects.new('skt', c_), sk); i = O_.index(o); w_.location = (xx, top-b[2]+.0005*i, .003+.0006*i)
    dr = revolve('drop', [(max(.0005, .105*k*1.02*math.sin(t)*math.sin(t/2)**1.5), (-.155*math.cos(t)*1.05)*k*-1) for t in np.linspace(.0, PI, 40)], MILK(), e, 48, axis='Y', angle=180)
    return e, out, dr, (xd, yd)
# ------------------------------------------------------------------ kitchen + main road
def kitchen(stuff=True):
    """bright home kitchen; counter top at z=.88, front edge y=-.30, wall y=.36"""
    plane('fl', -4, 4, -6, .4, 0, TILE('#d9cdb6', '#a89c88', (1.67,1.67), .2, False)); w2 = TILE('#6fae9e', '#d8e4dc', (6,6), .18); box('bw', (7,.12,3.1), (0,.44,1.55), w2, None, 0); [box('sw', (.12,7,3.1), (s*2.6,-3,1.55), PLAS('#f3e3c4'), None, 0) for s in (-1,1)]; box('cl', (5.4,7,.1), (0,-3,3.1), simple('#f6f0e2', .9, name='cl_k'), None, 0)
    box('ct', (5.2,.70,.04), (0,.04,.86), mat(('marb',), lambda: (lambda n, v: (n.p(Base_Color=n.mix(n.ramp(n.noise(2.4, 8, .72, v), .46, .62), srgb('#e9dcc6'), srgb('#c4b49a')), Roughness=.12, Coat_Weight=.3), n.m)[1])(*(lambda n: (n, n.coord('Object')))(N('marb')))), None, .008); [box('cb', (.84,.03,.76), (-2.15+i*.86,-.27,.44), simple('#2f7a58', .35, coat=.3, name='cab'), None, .01) for i in range(6)]; [box('ch', (.20,.02,.014), (-2.15+i*.86,-.295,.74), BRASS(), None, .004) for i in range(6)]; box('cbk', (5.2,.55,.84), (0,.08,.42), simple('#d9d2c2', .7, name='cbk'), None, 0)
    sunroom(); x = 1.05; box('wg', (1.05,.02,.95), (x,.372,1.72), emis('#dff0ff', 2.6), None, 0); fr = simple('#f6f4ee', .5, name='wfr'); [box('wf', a[:3], (x+a[3],.36,a[4]), fr, None, .005) for a in ((1.17,.07,.06,0,2.22),(1.17,.12,.06,0,1.22),(.06,.07,1.05,-.555,1.72),(.06,.07,1.05,.555,1.72),(.04,.05,.95,0,1.72))]
    if stuff:
        box('shl', (1.5,.22,.03), (-.85,.26,1.72), WOOD('#a9713f', 1.6, .4), None, .005); cs = ('#c0392b','#e0a030','#7a4a2a','#d9c08a','#5a7a34','#b5532a')
        for i in range(7): xx = -1.45+i*.20; revolve('jr', [(.001,0),(.048,0),(.052,.006),(.052,.12),(.046,.13),(.001,.13)], glass('#eef6f4', .12), None, 32, (xx,.26,1.735), axis='Z'); revolve('ji', [(.001,.003),(.049,.003),(.049,.095),(.001,.098)], simple(cs[i % 6], .8, name='sp%d' % (i % 6), bump=.6), None, 28, (xx,.26,1.735), axis='Z'); revolve('jl', [(.049,.128),(.050,.150),(.001,.151)], STEEL(), None, 28, (xx,.26,1.735), axis='Z')
        plant((-1.95,.12,.88), .55); plant((1.75,.16,.88), .45, pot='#c9743f'); [revolve('pot', [(.001,0),(R,0),(R+.012,.10),(R+.018,.10),(R+.01,.0)], STEEL(), None, 40, (1.35,.10,.88+i*.055), axis='Z') for i, R in enumerate((.11,.095,.08))]
def mainroad(lit=1.0, board=True):
    """big glass showroom on the main road"""
    plane('pv', -60, 60, -3.6, 14, 0, textured('paving-color.jpg', 'paving-normal.jpg', .42, .7, '#c9c0b2', .7, 'FLAT', 1.0)); box('kb', (120,.18,.16), (0,-3.68,-.06), STONE('#b5b0a6'), None, .01); plane('rd', -60, 60, -40, -3.7, -.13, asphalt()); e = empty('shop', (0,0,0)); W = PLAS('#e9e4da'); K = BLK(); w = 7.6; Hh = 3.4
    box('bw', (w,.15,Hh), (0,4.2,Hh/2), simple('#efe9dc', .7, name='shb'), e, 0); box('fl', (w,4.3,.06), (0,2.1,.05), STONE('#e6e0d4', .8, .12), e, 0); box('cl', (w,4.3,.1), (0,2.1,Hh), simple('#f4f0e6', .9, name='shc', emit='#fff3dc', es=.5*lit), e, 0); [box('sd', (.34,4.5,Hh+.1), (s*w/2,2.1,Hh/2), W, e, .01) for s in (-1,1)]; box('up', (w+.4,4.6,3.4), (0,2.15,Hh+2.3), W, e, .02); box('fa', (w+.4,.5,1.1), (0,-.12,Hh+.52), simple('#7a1420', .35, coat=.4, name='fam'), e, .02); label('मेन रोड डेअरी', .62, (0,-.385,Hh+.52), (PI/2,0,0), '#ffe2a6', e, emit=.9)
    [box('fv', (.07,.08,Hh), (x,0,Hh/2), K, e, .006) for x in np.linspace(-w/2+.2, w/2-.2, 6)]; [box('fh', (w-.3,.08,.10), (0,0,z), K, e, .006) for z in (.12,2.5,Hh-.05)]; box('gl', (w-.4,.012,Hh), (0,0,Hh/2), glass('#e4eeee', .12), e, 0); [cyl('dh', (d,-.07,.9), (d,-.07,1.7), .016, STEEL(), e, 12) for d in (.60,.84)]
    [box('ct', (1.9,.6,1.0), (x,2.6,.55), simple('#f2efe8', .2, coat=.5, name='cnm'), e, .02) for x in (-2.2,0,2.2)]; [box('dr', (1.9,.02,.5), (x,2.29,.6), emis('#fff0d2', 1.2*lit), e, 0) for x in (-2.2,0,2.2)]; [chiller((x,3.7,.08), 0, stock=False) if False else box('fr', (1.0,.5,2.1), (x,3.85,1.12), simple('#dfe8ea', .2, coat=.5, name='frz', emit='#dff2ff', es=.7*lit), e, .02) for x in (-3.0,-1.9,-.8,.3,1.4,2.5)]; light('AREA', (0,2.0,Hh-.15), 240*lit, '#fff0d8', 3.2, (0,2,0), e)
    [(cyl('ch', (x,1.9,Hh), (x,1.9,2.75), .01, BRASS(), e, 8), revolve('cs', [(.02,.18),(.24,0),(.23,0),(.015,.17)], BRASS(), e, 32, (x,1.9,2.58), axis='Z'), revolve('cb', [(.001,-.03),(.06,.03),(.001,.09)], emis('#ffe2ae', 9*lit), e, 16, (x,1.9,2.60), axis='Z')) for x in (-2.2,0,2.2)]
    for x, w_, c, h in ((-8.0,7.6,'#cdbb9b',8.5),(8.0,7.6,'#b9c4bc',9.2),(-16,8,'#c9a894',10),(16,8,'#cdb394',8)): box('nb', (w_,4,h), (x,2.0,h/2), PLAS(c), None, .02); box('nsh', (w_-1,.06,2.7), (x,-.05,1.4), corr('#7f98a5', 6, axis='Z'), None, 0); [box('nw', (1.2,.06,1.3), (x+q,-.05,5.4), simple('#26384a', .08, coat=1, name='twg'), None, 0) for q in (-2.2,0,2.2)]; box('nf', (w_-.3,.3,.8), (x,-.12,3.3), simple(('#1d4f86','#8a5a1e','#2e6b4a','#6b2e5a')[int(abs(x)+x > 10)+int(abs(x) > 10)*2], .5, name='nf%d' % int(x)), None, .02)
    return e

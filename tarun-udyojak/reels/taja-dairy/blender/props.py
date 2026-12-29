"""Products and props of the taja-dairy reel, all in real metres: glass milk bottle + printed cap, crate, milk can, chiller, matka dahi, paneer, ghee, shrikhand, plastic bag, test strip, monthly pass, buffalo, milk splash."""
import sys, os, importlib.util
_h = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('bksets', _h+'/../../bhau-kamavar/blender/sets.py'); BK = importlib.util.module_from_spec(_s); sys.modules['bksets'] = BK; _s.loader.exec_module(BK)
from bksets import *
HERE = _h; UI = os.path.join(HERE, '../ui'); GRN, DGR, CRM, YEL, RED, NVY = '#1f7a45', '#14532f', '#fbf6e9', '#f4b51e', '#d3322a', '#1d3f73'
def HindF(s, w='SemiBold'): return ImageFont.truetype(os.path.join(FONTS, f'Hind-{w}.ttf'), s) if os.path.exists(os.path.join(FONTS, f'Hind-{w}.ttf')) else Ft(s, 600)
def png(name, fn):
    """cached drawing"""
    p = os.path.join(UI, name+'.png')
    if not os.path.exists(p): fn().save(p)
    return p
MILK = lambda: mat(('milk',), lambda: (lambda n: (n.p(Base_Color=srgb('#fdf8ec'), Roughness=.16, Coat_Weight=.35, Coat_Roughness=.05, Subsurface_Weight=.12, Subsurface_Radius=(.012,.010,.008), Specular_IOR_Level=.45, Emission_Color=srgb('#fff6e4'), Emission_Strength=.05), n.m)[1])(N('milk')))
def drop_shape(d, x, y, r, fill):
    """teardrop, round end centred on (x, y)"""
    P_ = []
    for i in range(80): t = 2*PI*i/80; k = math.sin(t/2)**1.6; P_.append((x+r*1.05*math.sin(t)*k, y-r*1.55*math.cos(t)*.80-r*.42))
    d.polygon(P_, fill=fill)
def logo_xy(size): return size
def draw_logo(im, cx, cy, size, col='#fffaf0', dropc='#ffffff', glow=None):
    """ताजं with the anusvara as a drop of milk"""
    d = ImageDraw.Draw(im); f = Ft(size, 700); a, b = f.getlength('ता'), f.getlength('ज'); w = a+b; x0 = cx-w/2; d.text((x0, cy), 'ताज', font=f, fill=col, anchor='ls'); drop_shape(d, x0+a+b*.50, cy-size*.845, size*.105, dropc); return x0, w
def label_png():
    def f():
        W, H = 1500, 900; im = Image.new('RGB', (W, H), GRN); d = ImageDraw.Draw(im); d.rectangle([0,0,W,34], fill=CRM); d.rectangle([0,H-150,W,H], fill=CRM); d.rectangle([0,H-168,W,H-156], fill=YEL); draw_logo(im, W/2, 560, 500); d.text((W/2, 655), 'शेतातून थेट', font=Ft(78, 600), fill='#ffe9a8', anchor='mm'); d.text((W/2, H-72), 'शुद्ध म्हशीचं दूध  •  १ लिटर', font=Ft(72, 600), fill=DGR, anchor='mm'); return im
    return png('label', f)
def arc(name, R, w, h, z, m, parent=None, a0=-PI/2, n=40, th=0):
    """picture wrapped round a cylinder, facing -y"""
    v, f, uv = [], [], []; A = w/R
    for i in range(n+1): t = i/n; a = a0-A/2+A*t; v += [(R*math.cos(a), R*math.sin(a), z), (R*math.cos(a), R*math.sin(a), z+h)]
    for i in range(n): f.append((2*i, 2*i+2, 2*i+3, 2*i+1)); uv += [(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)]
    o = mesh(name, v, f, m, parent, True, 0, uv=uv)
    for l in o.data.loops: q = l.vertex_index; o.data.uv_layers[0].data[l.index].uv = ((q//2)/n, q % 2)
    return o
def pic(p, rough=.45, emit=0, alpha=False):
    def f():
        n = N('pic'); t = n.tex(p, None); n.set(t.inputs[0], n.coord('UV')); n.p(Base_Color=t.outputs[0], Roughness=rough, Coat_Weight=.15)
        if emit: n.p(Emission_Color=t.outputs[0], Emission_Strength=emit)
        if alpha: n.p(Alpha=t.outputs[1])
        return n.m
    return mat(('pic', p, rough, emit, alpha), f)
def cached(key_, build):
    """build() -> list of objects under one empty; later calls only link copies of the meshes"""
    if key_ not in MESHC or any(m.name not in D().meshes for _, m, _ in MESHC[key_]):
        e = empty('tmp'); build(e); C.view_layer.update(); dg = C.evaluated_depsgraph_get(); L = []
        for o in list(e.children_recursive):
            if o.type in ('MESH','CURVE','FONT'): L.append((o.name, D().meshes.new_from_object(o.evaluated_get(dg)), o.matrix_world.copy()))
        for o in list(e.children_recursive)+[e]: D().objects.remove(o, do_unlink=True)
        MESHC[key_] = L
    return MESHC[key_]
def place(key_, build, loc=(0,0,0), rot=(0,0,0), parent=None, s=1.0, name='pl'):
    L = cached(key_, build); e = empty(name, loc, parent, rot if hasattr(rot, '__len__') else (0,0,rot)); e.scale = (s,)*3
    for nm, me, mw in L: o = link(D().objects.new(nm, me), e); o.matrix_local = mw
    return e
# ------------------------------------------------------------------ bottle
BR, BH = .0425, .222
PROF = [(.001,0),(.036,0),(.0410,.004),(BR,.012),(BR,.128),(.0405,.146),(.0335,.166),(.0265,.182),(.0245,.192),(.0245,.210),(.0262,.212),(.0262,.217),(.0245,.219)]
def cap_png(line1='दूध काढलं', t='पहाटे ४:४५', v='वडगाव', stage=3):
    def f():
        im = Image.new('RGB', (900, 900), '#f7f7f2'); d = ImageDraw.Draw(im); d.ellipse([14,14,886,886], outline=GRN, width=26)
        if stage >= 1: d.text((450,238), line1, font=Ft(88,600), fill='#2b2d31', anchor='mm')
        if stage >= 2: d.text((450,400), t, font=Ft(150,700), fill='#101215', anchor='mm')
        if stage >= 3: d.line([200,510,700,510], fill=GRN, width=8); d.text((450,590), 'गाव', font=Ft(70,500), fill='#55585c', anchor='mm'); d.text((450,700), v, font=Ft(132,700), fill=DGR, anchor='mm')
        return im
    import hashlib; return png('cap_'+hashlib.md5(repr((line1, t, v, stage)).encode()).hexdigest()[:8], f)
def capmesh(e, img_=None, z=0):
    m = simple('#f4f4ee', .35, coat=.3, name='capw'); revolve('cap', [(.0285,.0),(.0290,.002),(.0290,.0145),(.0275,.0165),(.001,.0168)], m, e, 64, (0,0,z), axis='Z', angle=50)
    for i in range(48): a = 2*PI*i/48; box('rib', (.0010,.0011,.0105), (.0291*math.cos(a), .0291*math.sin(a), z+.0078), m, e, 0, rot=(0,0,a))
    if img_:
        n = 48; r = .0262; mesh('cp', [(r*math.cos(2*PI*i/n), r*math.sin(2*PI*i/n), z+.0170) for i in range(n)], [tuple(range(n))], pic(img_, .5), e, False, uv=[(.5+.5*math.cos(2*PI*i/n), .5+.5*math.sin(2*PI*i/n)) for i in range(n)])
        o = [o for o in e.children if o.name.startswith('cp')][-1]
        for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; o.data.uv_layers[0].data[l.index].uv = (.5+.5*c.x/r, .5+.5*c.y/r)
def cap(loc=(0,0,0), rot=0, parent=None, img_=None, s=1.0): return place(('cap', img_), lambda e: capmesh(e, img_), loc, rot, parent, s, 'cap')
def bottle(loc=(0,0,0), rot=0, parent=None, capimg=None, capped=True, fill=.196, lab=True, s=1.0):
    def b(e):
        revolve('gl', PROF+[(.0228,.217),(.0228,.192)], glass('#e9f4f1', .10, 'bglass'), e, 64, axis='Z', angle=50)
        if fill:
            P_ = [(max(.001, r-.0022), z+(.003 if z < .004 else 0)) for r, z in PROF if z < fill-.002]; r1 = float(np.interp(fill, [q[1] for q in PROF[3:10]], [q[0] for q in PROF[3:10]]))-.0022; revolve('mk', P_+[(r1,fill),(.001,fill)], MILK(), e, 48, axis='Z', angle=50)
        if lab: arc('lb', BR+.0004, .150, .088, .026, pic(label_png(), .38), e)
        if capped: capmesh(e, capimg or cap_png(), .2035)
    return place(('bottle', capimg, capped, round(fill, 3), lab), b, loc, rot, parent, s, 'bottle')
def crate(loc=(0,0,0), rot=0, parent=None, n=(4,3), full=True, col=GRN, caps=None, lab=True, seed=0):
    """slatted plastic crate, bottles standing inside, caps on top"""
    p = .098; W, Dp, Hh = n[0]*p+.03, n[1]*p+.03, .17
    def b(e):
        m = simple(col, .42, coat=.15, name='crate'); box('bt', (W,Dp,.008), (0,0,.006), m, e, .002)
        for z, h in ((.022,.04),(.085,.030),(.150,.040)):
            for s in (-1,1): box('s', (W,.010,h), (0,s*Dp/2,z), m, e, .003); box('s', (.010,Dp,h), (s*W/2,0,z), m, e, .003)
        for sx in (-1,1):
            for sy in (-1,1): box('c', (.028,.028,Hh), (sx*(W/2-.008),sy*(Dp/2-.008),Hh/2), m, e, .005)
        for i in range(1, n[0]): [box('p', (.012,.010,.13), (-W/2+i*W/n[0],s*Dp/2,.085), m, e, .002) for s in (-1,1)]
        if lab: [label('ताजं', .040, (0,-s*(Dp/2+.0056),.088), (PI/2,0,0 if s > 0 else PI), CRM, e, bg=DGR, pad=(.5,.10)) for s in (1,-1)]
    e = place(('crate', n, col, lab), b, loc, rot, parent, 1, 'crate'); r = np.random.default_rng(seed)
    if full:
        for i in range(n[0]):
            for j in range(n[1]): bottle(((i-(n[0]-1)/2)*p, (j-(n[1]-1)/2)*p, .011), r.uniform(-.25,.25), e, caps[(i*n[1]+j) % len(caps)] if caps else None)
    return e
def can(loc=(0,0,0), rot=0, s=1.0, lid=True, parent=None):
    """40 l aluminium milk can"""
    def b(e):
        m = mat(('alu',), lambda: (lambda n: (n.p(Base_Color=srgb('#c9ccce'), Metallic=1.0, Roughness=n.math('ADD', .24, n.math('MULTIPLY', n.noise(9, 5, .7, n.coord('Object')), .22)), Specular_IOR_Level=.5), n.bump(n.noise(6, 3, .5, n.coord('Object')), .10, .01), n.m)[2])(N('alu')))
        revolve('c', [(.001,0),(.165,0),(.172,.012),(.172,.40),(.165,.43),(.120,.505),(.105,.52),(.105,.575),(.120,.585),(.120,.598),(.100,.60),(.100,.45)], m, e, 56, axis='Z', angle=40); [revolve('r', [(.172,z-.008),(.178,z),(.172,z+.008)], m, e, 56, axis='Z') for z in (.05,.38)]
        if lid: revolve('l', [(.001,.625),(.05,.622),(.128,.612),(.132,.60),(.128,.592),(.10,.592)], m, e, 48, axis='Z', angle=40); tube('h', [(-.045,0,.62),(-.04,0,.655),(.04,0,.655),(.045,0,.62)], .007, m, e)
        else: revolve('mk', [(.001,.565),(.0995,.565)], MILK(), e, 40, axis='Z')
        for q in (-1,1): tube('hd', [(q*.118,-.03,.53),(q*.175,-.03,.50),(q*.175,.03,.50),(q*.118,.03,.53)], .008, m, e)
    return place(('can', lid), b, loc, rot, parent, s, 'can')
# ------------------------------------------------------------------ dahi, paneer, ghee, shrikhand
def terracotta(col='#b9633a'):
    return mat(('terra', col), lambda: (lambda n, v: (n.p(Base_Color=n.mix(n.ramp(n.noise(7, 6, .65, v), .3, .75), srgb(col), srgb('#9a4c2a')), Roughness=.82, Specular_IOR_Level=.25), n.bump(n.noise(70, 4, .6, v), .25, .002), n.m)[2])(*(lambda n: (n, n.coord('Object')))(N('terra'))))
def dahi_mat():
    return mat(('dahi',), lambda: (lambda n, v: (n.p(Base_Color=srgb('#fbf3df'), Roughness=.30, Coat_Weight=.4, Subsurface_Weight=.12, Subsurface_Radius=(.01,.008,.006)), n.bump(n.noise(38, 4, .55, v), .30, .004), n.m)[2])(*(lambda n: (n, n.coord('Object')))(N('dahi'))))
def lumpy(name, r, z, m, e, amp=.004, seg=64, seed=0, scoop=None):
    """creamy surface disc with soft relief"""
    v, f = [], []; k = 14; q = np.random.default_rng(seed); ph = q.uniform(0, 6, 6)
    for j in range(k+1):
        for i in range(seg):
            a = 2*PI*i/seg; R = r*j/k; x, y = R*math.cos(a), R*math.sin(a); h = amp*(math.sin(x/r*5+ph[0])*math.cos(y/r*4+ph[1])+.6*math.sin(x/r*9+y/r*7+ph[2]))*(1-(j/k)**4)
            if scoop: d = math.hypot(x-scoop[0], y-scoop[1])/scoop[2]; h -= scoop[2]*.75*math.sqrt(max(0, 1-d*d)); h += .10*scoop[2]*math.exp(-((d-1.08)/.12)**2)
            v.append((x, y, z+h))
    for j in range(k):
        for i in range(seg): i2 = (i+1) % seg; f.append((j*seg+i, j*seg+i2, (j+1)*seg+i2, (j+1)*seg+i))
    return mesh(name, v, f, m, e)
def matka(loc=(0,0,0), rot=0, s=1.0, parent=None):
    def b(e):
        T = terracotta(); revolve('m', [(.001,0),(.045,0),(.070,.010),(.098,.045),(.104,.075),(.096,.108),(.078,.126),(.074,.134),(.086,.146),(.088,.152),(.080,.152),(.068,.138),(.070,.124),(.068,.10)], T, e, 72, axis='Z', angle=60); [revolve('r', [(R-.0002,z-.0016),(R+.0010,z),(R-.0002,z+.0016)], simple('#e9d3a8', .8, name='rang'), e, 72, axis='Z') for R, z in ((.1015,.092),(.1035,.083))]
        for i in range(26): a = 2*PI*i/26; _dot = revolve('dt', [(.001,.0012),(.0028,.0)], simple('#e9d3a8', .8, name='rang'), e, 10, (.1052*math.cos(a), .1052*math.sin(a), .070), axis='Z'); _dot.rotation_euler = (0, PI/2, a)
        lumpy('dh', .0745, .132, dahi_mat(), e, .0022, scoop=(-.026,-.020,.026))
        arc('tg', .1036, .085, .040, .0355, pic(png('dahi_tag', lambda: tagpng('घट्ट मटका दही')), .5), e) if False else None
    return place(('matka',), b, loc, rot, parent, s, 'matka')
def tagpng(s, bg=GRN, fg='#fffaf0', w=900, h=360):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); d.rectangle([18,18,w-18,h-18], outline='#ffe9a8', width=6); d.text((w/2, h/2+8), s, font=Ft(int(h*.36), 700), fill=fg, anchor='mm'); return im
def paneer_mat(): return mat(('paneer',), lambda: (lambda n, v: (n.p(Base_Color=n.mix(n.ramp(n.noise(30, 5, .7, v), .35, .7), srgb('#fdf7e6'), srgb('#f2e7cb')), Roughness=.55, Subsurface_Weight=.12, Subsurface_Radius=(.01,.008,.006)), n.bump(n.math('ADD', n.noise(110, 4, .7, v), n.math('MULTIPLY', n.noise(26, 3, .5, v), 1.6)), .42, .0022), n.m)[2])(*(lambda n: (n, n.coord('Object')))(N('paneer'))))
def rough_block(size, e, loc, rot=(0,0,0), seed=0):
    """soft hand-cut block"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=9, use_grid_fill=True); q = np.random.default_rng(seed); ph = q.uniform(0, 6, 9)
    for v in bm.verts:
        c = v.co*2; k = 7; n = (abs(c.x)**k+abs(c.y)**k+abs(c.z)**k)**(1/k); m_ = max(abs(c.x),abs(c.y),abs(c.z)); c = c*(1/(n/m_))/2; w = Vector((c.x*size[0], c.y*size[1], c.z*size[2])); d = .0011*(math.sin(w.x*160+ph[0])+math.sin(w.y*190+ph[1])+math.sin(w.z*170+ph[2])+.6*math.sin((w.x+w.z)*310+ph[3])); v.co = w+w.normalized()*d
    me = D().meshes.new('pn'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.materials.append(paneer_mat()); o = link(D().objects.new('pn', me), e); o.location = loc; o.rotation_euler = rot; return o
def leaf_plate(e, r=.16):
    """banana leaf on a steel plate"""
    revolve('pl', [(.001,.004),(r*.86,.004),(r*.98,.016),(r,.018),(r*.98,.013),(r*.86,.0),(.001,.0)], STEEL(), e, 72, axis='Z', angle=60)
    m = mat(('bleaf',), lambda: (lambda n, v: (n.p(Base_Color=n.mix(n.ramp(n.noise(6, 4, .6, v), .3, .7), srgb('#4f9a35'), srgb('#7dbb4a')), Roughness=.38, Coat_Weight=.2), n.bump((lambda w: (setattr(w.inputs['Scale'], 'default_value', 95), n.set(w.inputs['Vector'], v), w.outputs[1])[2])(n.add('TexWave', wave_type='BANDS', bands_direction='X')), .35, .0015), n.m)[2])(*(lambda n: (n, n.coord('Object')))(N('bleaf'))))
    v, f = [], []; a, b = 20, 10
    for i in range(a+1):
        for j in range(b+1): x = (i/a-.5)*2*r*.93; hw = r*.62*math.sqrt(max(.02, 1-(x/(r*.96))**2)); y = (j/b-.5)*2*hw; v.append((x, y, .0065+.004*abs(j/b-.5)+.0012*math.sin(i*1.3)*abs(j/b-.5)*2))
    for i in range(a):
        for j in range(b): q = i*(b+1)+j; f.append((q, q+1, q+b+2, q+b+1))
    mesh('lf', v, f, m, e); tube('rib', [(-r*.92,0,.0085),(0,0,.0080),(r*.92,0,.0085)], .0018, simple('#b8d77a', .5, name='rib'), e)
def paneer(loc=(0,0,0), rot=0, s=1.0, parent=None):
    def b(e):
        leaf_plate(e); rough_block((.115,.085,.052), e, (-.025,.018,.036), (0,0,.12), 1); [rough_block((.030,.030,.028), e, p, (0,0,a), 5+i) for i, (p, a) in enumerate((((.070,.020,.024),.3),((.082,-.022,.024),-.4),((.048,-.052,.024),.9),((.010,-.060,.024),.1),((.064,-.012,.050),.7)))]
        for x, y, a in ((-.06,-.055,.4),(-.075,-.045,1.4),(-.052,-.045,2.4)): mint = prism('mint', [(0,-.011),(.010,0),(0,.013),(-.010,0)], -.0006, .0006, simple('#3f8f3a', .5, name='mint'), e, .0004, (x,y,.012), (PI/2-.3,0,a))
    return place(('paneer',), b, loc, rot, parent, s, 'paneer')
def ghee(loc=(0,0,0), rot=0, s=1.0, parent=None, lid=True):
    def b(e):
        G = mat(('ghee',), lambda: (lambda n, v: (n.p(Base_Color=n.mix(n.ramp(n.noise(26, 5, .65, v), .42, .72), srgb('#eda91f'), srgb('#f8d673')), Roughness=.32, Coat_Weight=.4, Subsurface_Weight=.15, Subsurface_Radius=(.02,.012,.004), Emission_Color=srgb('#e89a10'), Emission_Strength=.10), n.bump(n.noise(60, 4, .6, v), .12, .002), n.m)[2])(*(lambda n: (n, n.coord('Object')))(N('ghee'))))
        revolve('g', [(.001,0),(.044,0),(.049,.006),(.050,.014),(.050,.092),(.046,.104),(.040,.110),(.040,.122),(.037,.122),(.037,.108)], glass('#fdf3dc', .10, 'gglass'), e, 64, axis='Z', angle=50); revolve('gh', [(.001,.003),(.042,.003),(.0472,.012),(.0472,.092),(.043,.098),(.001,.099)], G, e, 56, axis='Z', angle=50)
        if lid: revolve('ld', [(.0415,.110),(.0425,.112),(.0425,.128),(.040,.131),(.001,.1315)], simple('#d9a62c', .3, .9, name='glid'), e, 56, axis='Z', angle=50)
        def L():
            im = Image.new('RGB', (1000, 520), CRM); d = ImageDraw.Draw(im); d.rectangle([0,0,1000,26], fill=GRN); d.rectangle([0,494,1000,520], fill=GRN); draw_logo(im, 330, 330, 210, DGR, YEL); d.line([610,110,610,410], fill=YEL, width=6); d.text((800, 225), 'साजूक', font=Ft(100, 600), fill='#5a3a10', anchor='mm'); d.text((800, 340), 'तूप', font=Ft(140, 700), fill='#b36b00', anchor='mm'); return im
        arc('lb', .0504, .098, .050, .026, pic(png('ghee_label', L), .4), e)
    return place(('ghee', lid), b, loc, rot, parent, s, 'ghee')
def shrikhand(loc=(0,0,0), rot=0, s=1.0, parent=None):
    def b(e):
        S_ = STEEL(); revolve('b', [(.001,0),(.036,0),(.050,.006),(.070,.034),(.076,.052),(.0785,.053),(.0745,.050),(.066,.034),(.045,.010),(.001,.006)], S_, e, 64, axis='Z', angle=50)
        m = mat(('shri',), lambda: (lambda n, v: (n.p(Base_Color=srgb('#f9c63c'), Roughness=.30, Coat_Weight=.3, Subsurface_Weight=.12, Subsurface_Radius=(.01,.007,.003)), n.bump(n.noise(40, 4, .55, v), .22, .003), n.m)[2])(*(lambda n: (n, n.coord('Object')))(N('shri'))))
        lumpy('s', .071, .045, m, e, .0050, seed=3); r = np.random.default_rng(6)
        for i in range(34): a, R = r.uniform(0, 6.28), .050*math.sqrt(r.random()); box('ps', (.0075,.0024,.0020), (R*math.cos(a), R*math.sin(a), .0510), simple(('#6f9a35','#8fb04a','#e9d6a8')[i % 3], .6, name='pst%d' % (i % 3)), e, .0006, rot=(r.uniform(-.4,.4), r.uniform(-.4,.4), r.uniform(0,6)))
        for i in range(14): a, R = r.uniform(0, 6.28), .045*math.sqrt(r.random()); tube('kes', [(R*math.cos(a), R*math.sin(a), .0515),(R*math.cos(a)+.005, R*math.sin(a)+.003, .0530),(R*math.cos(a)+.010, R*math.sin(a)+.001, .0512)], .00035, simple('#b5310c', .6, name='kes'), e, 2)
    return place(('shri',), b, loc, rot, parent, s, 'shrikhand')
# ------------------------------------------------------------------ loose milk in a plastic bag
def milkbag(loc=(0,0,0), rot=0, s=1.0, parent=None, seed=0):
    """knotted thin plastic bag of loose milk, hanging; origin at the knot"""
    def b(e):
        v, f = [], []; n, k = 56, 30; q = np.random.default_rng(seed); ph = q.uniform(0, 6, 8)
        def R(t): return .010+.066*math.sin(min(1, t*1.28)*PI/2)**1.5 if t < .80 else .076*math.sqrt(max(0, 1-((t-.80)/.20)**2))
        for j in range(k+1):
            t = j/k; z = -.02-.205*t
            for i in range(n): a = 2*PI*i/n; w = (1-t)**1.5; rr = R(t)*(1+.16*w*math.sin(a*9+ph[0])+.08*w*math.sin(a*14+ph[1])+.035*math.sin(a*2+ph[2]+t*2)); v.append((rr*math.cos(a), rr*math.sin(a)*.86, z))
        for j in range(k):
            for i in range(n): i2 = (i+1) % n; f.append((j*n+i, j*n+i2, (j+1)*n+i2, (j+1)*n+i))
        def pl():
            m = N('plb'); v_ = m.coord('Object'); m.p(Base_Color=srgb('#f3f1e8'), Roughness=.10, Coat_Weight=1.0, Coat_Roughness=.05, Subsurface_Weight=.1, Subsurface_Radius=(.01,.01,.01)); m.bump(m.noise(26, 6, .72, v_), .55, .008); return m.m
        mesh('bg', v, f, mat(('plb',), pl), e); T = simple('#eceae0', .15, coat=1, name='plt')
        for i in range(5): a = 2*PI*i/5+.3; prism('ear', [(-.006,0),(.006,0),(.020,.055),(.004,.066),(-.016,.058)], -.0004, .0004, T, e, 0, (0,0,-.006), (.45*math.sin(a), .5*math.cos(a), a))
        revolve('kn', [(.001,.008),(.010,.005),(.012,-.004),(.009,-.018),(.011,-.026)], T, e, 24, axis='Z'); revolve('rb', [(.0125,-.012),(.0140,-.009),(.0125,-.006)], simple('#c0392b', .6, name='rub'), e, 24, axis='Z')
    return place(('mbag', seed), b, loc, rot, parent, s, 'mbag')
# ------------------------------------------------------------------ paper goods
def pass_png(ticks=30):
    def f():
        W, H = 1400, 900; im = Image.new('RGB', (W, H), CRM); d = ImageDraw.Draw(im); d.rectangle([0,0,W,250], fill=GRN); draw_logo(im, 250, 190, 180); d.text((W-60, 105), 'मंथली पास', font=Ft(118, 700), fill='#ffffff', anchor='rm'); d.text((W-60, 200), 'प्रीपेड', font=Ft(64, 600), fill='#ffe9a8', anchor='rm')
        x0, y0, cw, ch = 70, 300, 126, 124
        for i in range(30):
            c, q = i % 10, i//10; x, y = x0+c*cw, y0+q*(ch+14); on = i < ticks; d.rounded_rectangle([x, y, x+cw-14, y+ch-10], 20, fill='#d8eed9' if on else '#ffffff', outline='#8fb59a' if on else '#c9c2ae', width=4); d.text((x+cw/2-7, y+ch/2-2), dv(i+1), font=Ft(58, 700), fill=DGR if on else '#6b6a62', anchor='mm')
        d.text((W/2, H-105), 'रोज सकाळी सातच्या आत दारावर', font=Ft(66, 600), fill='#4a4a44', anchor='mm'); d.rectangle([0,H-36,W,H], fill=YEL); return im
    return png('pass%d' % ticks, f)
def sheet(title, rows, col=GRN, foot=None, w=1080, h=1440):
    """clean printed A4 page"""
    import hashlib
    def f():
        im = Image.new('RGB', (w, h), '#fdfbf4'); d = ImageDraw.Draw(im); d.rectangle([0,0,w,230], fill=col); d.text((70, 122), title, font=Ft(98, 700), fill='#ffffff', anchor='lm'); big = len(rows) < 5; y = 350; g = 190 if big else 170; z1, z2 = (92, 92) if big else (72, 72)
        for l, v in rows:
            d.ellipse([70,y-14,98,y+14], fill=YEL); d.text((130, y), l, font=Ft(z1, 600), fill='#33352f', anchor='lm')
            if v: d.text((w-70, y), v, font=Ft(z2, 700), fill='#14532f', anchor='rm')
            d.line([70,y+g*.5,w-70,y+g*.5], fill='#ddd6c2', width=3); y += g
        if foot: d.rounded_rectangle([60,h-210,w-60,h-60], 26, fill='#e3f1e4'); d.text((100, h-135), foot[0], font=Ft(66, 600), fill='#33352f', anchor='lm'); d.text((w-100, h-135), foot[1], font=Ft(84, 700), fill='#14532f', anchor='rm')
        return im
    return png('sheet_'+hashlib.md5(repr((title, rows, foot)).encode()).hexdigest()[:8], f)
def paper(png_, w=.21, h=.297, loc=(0,0,0), rot=(0,0,0), parent=None):
    """slightly curved sheet"""
    v, f, uv = [], [], []; n = 12
    for i in range(n+1): y = (i/n-.5)*h; z = .0012+.010*max(0, i/n-.62)**2*h/.3+.006*max(0, .25-i/n)**2; v += [(-w/2,y,z),(w/2,y,z)]
    for i in range(n): f.append((2*i, 2*i+1, 2*i+3, 2*i+2))
    o = mesh('paper', v, f, pic(png_, .75), parent, True, 0, loc=loc, rot=rot, uv=[(0,0)]*4*n)
    for l in o.data.loops: q = l.vertex_index; o.data.uv_layers[0].data[l.index].uv = (q % 2, (q//2)/n)
    return o
# ------------------------------------------------------------------ buffalo
def hide(col='#2e2926'):
    def f():
        n = N('hide'); v = n.coord('Object'); a = n.noise(3.0, 6, .62, v); b_ = n.noise(95, 4, .65, n.coord('Object', (1,1,.35))); c = n.mix(n.ramp(a, .32, .72), srgb(col), srgb('#4b423c')); s = n.add('SeparateXYZ'); n.set(s.inputs[0], v); lo = n.ramp(s.outputs[2], .10, .45); c = n.mix(n.math('MULTIPLY', n.math('SUBTRACT', 1.0, lo, True), .45), c, srgb('#7a6650')); c = n.mix(n.math('MULTIPLY', n.ramp(b_, .5, .8), .25), c, srgb('#6d5f54')); mz = n.math('GREATER_THAN', s.outputs[0], 1.50); c = n.mix(n.math('MULTIPLY', mz, .75), c, srgb('#171412'))
        n.p(Base_Color=c, Roughness=n.math('ADD', .40, n.math('MULTIPLY', a, .22)), Specular_IOR_Level=.45, Sheen_Weight=.25, Sheen_Roughness=.45); n.bump(n.math('ADD', b_, n.math('MULTIPLY', n.noise(17, 5, .6, v), 1.4)), .30, .006); return n.m
    return mat(('hide', col), f)
def buffalo(loc=(0,0,0), rot=0, s=1.0, col='#2e2926', t0=0, chew=True, eat=0.0, seed=0, frames=None):
    """mhais: sculpted body with head nod / chew / breathing / tail and ear flicks as shape keys"""
    k = ('buf',); Z_ = np.load(HERE+'/assets/buffalo.npz'); V, Fc = Z_['v'], Z_['f']; e = empty('buf', loc, None, (0,0,rot)); e.scale = (s,)*3; r = np.random.default_rng(seed+5)
    me = D().meshes.new('buf'); me.from_pydata(V.tolist(), [], Fc.tolist()); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); o = link(D().objects.new('buf', me), e); me.materials.append(hide(col)); o.shape_key_add(name='b')
    w = np.clip((V[:,0]-.62)/.50, 0, 1); w = w*w*(3-2*w); w *= np.clip((V[:,2]-.55)/.2, 0, 1); piv = np.array((.72,0,1.02))
    def turn(pitch=0, yaw=0):
        a = pitch*w; b = yaw*w; p = V-piv; x = p[:,0]*np.cos(a)+p[:,2]*np.sin(a); z = -p[:,0]*np.sin(a)+p[:,2]*np.cos(a); y = p[:,1]; x, y = x*np.cos(b)-y*np.sin(b), x*np.sin(b)+y*np.cos(b); return np.stack([x,y,z], 1)+piv
    jaw = V.copy(); q = np.clip((V[:,0]-1.32)/.1, 0, 1)*np.clip((.955-V[:,2])/.05, 0, 1); jaw[:,2] -= q*.026; jaw[:,1] += q*.012
    br = V.copy(); q = np.exp(-((V[:,0]+.05)/.5)**2)*np.clip((V[:,2]-.5)/.2, 0, 1); br[:,1] += np.sign(V[:,1])*q*.012*np.clip(np.abs(V[:,1])/.2, 0, 1)
    ks = {}
    for nm, sh in (('down', turn(.62)), ('yaw', turn(0, .42)), ('jaw', jaw), ('breath', br)): kb = o.shape_key_add(name=nm); kb.data.foreach_set('co', sh.astype(np.float32).ravel()); ks[nm] = kb
    # head parts ride on an empty that repeats the same rotation
    hd = empty('hd', tuple(piv), e); hd.rotation_mode = 'ZYX'; HM = simple('#3a342e', .45, name='horn'); EY = simple('#0c0a09', .04, coat=1, name='beye'); H = lambda p: tuple(np.array(p)-piv); K = hide(col)
    for sd in (1,-1):
        pts = [(1.09,.085,1.285),(1.03,.18,1.30),(.93,.255,1.285),(.82,.27,1.30),(.76,.235,1.36),(.77,.19,1.40)]; cu = tube('horn', [H((x, sd*y, z)) for x, y, z in pts], .034, HM, hd, 5)
        for b_, rr in zip(cu.data.splines[0].bezier_points, (1.0,.98,.86,.66,.42,.10)): b_.radius = rr
        revolve('eye', [(max(.001, math.cos(t)*.0235), math.sin(t)*.0235) for t in np.linspace(-PI/2, PI/2, 12)], EY, hd, 24, H((1.242, sd*.123, 1.180)), axis='Z', angle=180)
        ea = empty('ear', H((1.075, sd*.115, 1.205)), hd); v, f = [], []; a, b_ = 14, 8
        for i in range(a+1):
            t = i/a; hw = .058*math.sin(PI*min(1, t*.93+.07))**.7*(1-.25*t)
            for j in range(b_+1): u = j/b_*2-1; v.append((u*hw*.9-.02*t, sd*(t*.235), -.055*t-.030*(1-u*u)*(1-t*.5)+.012))
        for i in range(a):
            for j in range(b_): q = i*(b_+1)+j; f.append((q, q+1, q+b_+2, q+b_+1))
        eo = mesh('earm', v, f, K, ea); md = eo.modifiers.new('s', 'SOLIDIFY'); md.thickness = .008
        if frames:
            f0 = frames[0]+int(r.uniform(5, 40))
            for c in range(4): [(setattr(ea, 'rotation_euler', (sd*vv, 0, 0)), ea.keyframe_insert('rotation_euler', frame=f0+c*46+df)) for df, vv in ((0,0),(5,-.45),(10,.15),(15,0))]
    tl = empty('tail', (-.985,0,1.13), e); ct = tube('tl', [(0,0,.02),(-.045,0,-.12),(-.05,.0,-.42),(-.035,0,-.66)], .021, K, tl, 4)
    for b_, rr in zip(ct.data.splines[0].bezier_points, (1.2,.8,.55,.45)): b_.radius = rr
    tf = tube('tuft', [(-.035,0,-.62),(-.032,0,-.74),(-.03,0,-.86)], .034, simple('#14110f', .8, name='tuft', bump=.8), tl, 4)
    for b_, rr in zip(tf.data.splines[0].bezier_points, (.35,1.0,.15)): b_.radius = rr
    tube('rope', [H((1.0,sd_*.165,1.10+.10*c)) for sd_, c in ((1,0),(1,1.2),(0,1.9),(-1,1.2),(-1,0),(0,-1.75),(1,0))], .008, simple('#e8641e', .8, name='rope'), hd, 3)
    if frames:
        f0, f1 = frames; per = r.uniform(15, 19); ph = r.uniform(0, 6)
        for fr in range(int(f0), int(f1)+3, 3):
            t = fr-f0; ks['jaw'].value = (.5+.5*math.sin(2*PI*t/per+ph))*(1 if chew else 0); ks['breath'].value = .5+.5*math.sin(2*PI*t/75+ph); d_ = eat+.10*math.sin(2*PI*t/95+ph)*(1 if eat < .5 else .5); y_ = .30*math.sin(2*PI*t/170+ph*1.7); ks['down'].value = max(-0.2, d_); ks['yaw'].value = y_
            for kb in ks.values(): kb.slider_min = -1; kb.keyframe_insert('value', frame=fr)
            hd.rotation_euler = (0, .62*max(-.2, d_), .42*y_); hd.keyframe_insert('rotation_euler', frame=fr); tl.rotation_euler = (.42*math.sin(2*PI*t/62+ph)*max(0, math.sin(2*PI*t/200+ph)+.4), 0, 0); tl.keyframe_insert('rotation_euler', frame=fr)
    else: ks['down'].value = eat; hd.rotation_euler = (0, .62*eat, 0)
    return e
# ------------------------------------------------------------------ splash (one mesh per frame)
def splash(kind, loc, f0, parent=None, s=1.0, rot=0, last=None):
    """plays assets/<kind>/fNNN.npz from frame f0 on"""
    import glob; F_ = sorted(glob.glob(f'{HERE}/assets/{kind}/f*.npz')); o = link(D().objects.new('splash', D().meshes.new('sp')), parent); o.location = loc; o.scale = (s,)*3; o.rotation_euler = (0,0,rot); M_ = MILK(); last = last or len(F_)
    def upd(sc, *_):
        i = int(round(sc.frame_current-f0)); old = o.data
        me = D().meshes.new('sp')
        if i >= 0: z = np.load(F_[min(i, last-1)]); v, t = z['v'].astype(np.float32), z['t']; me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(t.size); me.loops.foreach_set('vertex_index', t.ravel()); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, t.size, 3)); me.polygons.foreach_set('use_smooth', np.ones(len(t), bool)); me.update(calc_edges=True)
        me.materials.append(M_); o.data = me; D().meshes.remove(old)
    bpy.app.handlers.frame_change_pre.append(upd); return o
def stream(p0, p1, r=.006, f=None, parent=None, wob=.0015, seed=0):
    """falling milk stream with travelling ripples"""
    n = 46; seg = 18; z0, z1 = p0[2], p1[2]
    def V(fr):
        v = []
        for j in range(n+1):
            t = j/n; z = z0+(z1-z0)*t; x = p0[0]+(p1[0]-p0[0])*min(1, t*1.0); y = p0[1]+(p1[1]-p0[1])*t; k = r*(1.35-.62*math.sqrt(t))*(1+.16*math.sin(t*26-fr*1.9+seed)+.10*math.sin(t*47-fr*2.7)); ox = wob*math.sin(t*14-fr*1.3); oy = wob*math.cos(t*11-fr*1.1)
            for i in range(seg): a = 2*PI*i/seg; q = k*(1+.12*math.sin(2*a+t*9-fr*.6)); v.append((x+ox+q*math.cos(a), y+oy+q*math.sin(a), z))
        return v
    F_ = [(j*seg+i, j*seg+(i+1) % seg, (j+1)*seg+(i+1) % seg, (j+1)*seg+i) for j in range(n) for i in range(seg)]; o = mesh('stream', V(0), F_, MILK(), parent)
    bpy.app.handlers.frame_change_pre.append(lambda sc, *_: (o.data.vertices.foreach_set('co', np.asarray(V(sc.frame_current), np.float32).ravel()), o.data.update())); return o

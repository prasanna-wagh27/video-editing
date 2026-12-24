"""Sets and props of the olakhiche-kaam reel: house + brick extension (growing in courses), site props, papers, phone, cage, photo frame.
The 3D library is shared with reels/jcb-hisab/blender and reels/boring-business/blender."""
import sys, os
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(ME+'/../../boring-business/blender'))
import sets; from sets import *
HERE = ME; UI = os.path.abspath(ME+'/../ui'); FN = os.path.join(AS, 'fonts')
CON = lambda t='#a9a69d': PLAS(t, .8)
# ------------------------------------------------------------------ construction
def room(x, y, w=3.6, d=3.6, h=3.0, z=0, bands=5, m=None, col=None, top=1.0, slab=True, rebar=True, win='#22303f', gap=.004):
    """brick room, front face at y. built from horizontal courses; returns [empty per course] + [slab empty]. top = built share of the height"""
    m = m or brick('#9a5138', sc=.9); col = col or CON(); n = max(1, round(bands*top)); hb = h/bands; out = []; T = .16
    for i in range(n):
        z0, z1 = i*hb, (i+1)*hb; e = empty('course', (x,y,z+z0)); out.append(e); c = hb/2
        def seg(x0, x1, yy=0, a=0): box('w', (x1-x0,T,hb-gap), ((x0+x1)/2,yy,c), m, e, gap, rot=(0,0,a))
        door = (-w/2+.45, -w/2+1.40) if z0 < 2.15-.01 else None; wn = (.15, w/2-.45) if .95 < z0+c < 2.25 else None; xs = [-w/2]
        for g in (door, wn):
            if g: xs += list(g)
        xs.append(w/2)
        for k in range(0, len(xs), 2): seg(xs[k], xs[k+1])
        seg(-w/2, w/2, d)
        for s in (-1, 1): box('ws', (d,T,hb-gap), (s*w/2,d/2,c), m, e, gap, rot=(0,0,PI/2))
        for s in (-1, 1):
            for yy in (0, d): box('col', (.26,.26,hb), (s*w/2,yy,c), col, e, gap and .006)
    if rebar:
        R = simple('#6e4a35', .6, .6, name='rebar'); zt = z+n*hb
        for s in (-1, 1):
            for yy in (0, d):
                for a, b in ((-.07,-.07),(.07,-.07),(-.07,.07),(.07,.07)): cyl('rb', (x+s*w/2+a,y+yy+b,zt-.1), (x+s*w/2+a*1.2,y+yy+b,zt+.55), .009, R, None, 6, 0)
    if slab and top >= 1:
        e = empty('slab', (x,y,z+h)); out.append(e); box('sl', (w+.7,d+.8,.15), (0,d/2-.15,.075), col, e, .01); box('ch', (1.9,.55,.07), (.75,-.25,-.62), col, e, .01)
    if top >= 1: box('wg', (1.2,.05,1.2), (x+.75,y+.05,z+1.5), simple(win, .12, coat=1), out[n-1], 0).location = (.75,.05,1.5-(n-1)*hb)
    return out
def base_house(col='#e3c08a', trim='#2f6f8f'): return env.house((-2.62,6.9,0), 0, col, 5.0, 4.6, 3.1, trim, 'slab')
def bricks(loc, nx=5, ny=3, nz=6, rot=0):
    e = empty('bks', loc, None, (0,0,rot)); r = np.random.default_rng(int(abs(loc[0]*50))); M = [simple(c, .9, name='bk'+c, bump=.3) for c in ('#9c4f35','#8a4530','#a85c40')]
    for k in range(nz):
        for i in range(nx):
            for j in range(ny):
                if k == nz-1 and r.uniform() < .35: continue
                box('b', (.23,.11,.075), ((i-(nx-1)/2)*.238+r.normal(0, .004),(j-(ny-1)/2)*.118+r.normal(0, .003),.038+k*.077), M[int(r.integers(3))], e, .006, rot=(0,0,r.normal(0, .02)))
    bake(e); return e
def bags(loc, n=7, rot=0):
    e = empty('bags', loc, None, (0,0,rot)); m = textured('fabric-color.jpg', 'fabric-normal.jpg', 5, .9, '#c9c4b2', .9)
    for i in range(n):
        o = box('bg', (.62,.40,.15), (((i % 2)-.5)*.66,.02*(i % 3),.075+(i//2)*.14), m, e, .06, rot=(0,0,.05*((i*7) % 3-1)), seg=4); label('सिमेंट', .10, (0,-.05,.0765), (0,0,0), '#2c5a8c', o)
    return e
def mixer(loc, rot=0):
    e = empty('mix', loc, None, (0,0,rot)); O = dusty('#d8742a', .45, .8, name='mixp', top=1.6); K = simple('#1b1c1e', .6, name='mk'); d = empty('dr', (0,0,1.05), e, (0,-.55,0)); revolve('drum', [(.001,-.42),(.30,-.42),(.46,-.10),(.46,.12),(.27,.50),(.25,.50),(.42,.10),(.40,-.1),(.001,-.38)], O, d, 36, axis='Z'); revolve('rg', [(.47,-.03),(.50,-.03),(.50,.04),(.47,.04)], K, d, 36, axis='Z')
    for s in (-1, 1): cyl('l', (s*.45,-.35,.25), (0,-.30,1.05), .03, K, e, 10); cyl('l2', (s*.45,.35,.25), (0,.30,1.05), .03, K, e, 10); revolve('wh', [(.05,-.04),(.24,-.05),(.25,0),(.24,.05),(.05,.04)], K, e, 24, (s*.45,-.42,.25)); 
    box('en', (.36,.30,.34), (-.42,0,.60), simple('#2f5f3a', .5, name='eng'), e, .03); return e
def barrow(loc, rot=0):
    e = empty('brw', loc, None, (0,0,rot)); G = dusty('#3f6b8f', .5, .8, name='brp', top=.9); K = simple('#1b1c1e', .6, name='mk'); prism('tr', [(-.42,.62),(-.26,.32),(.30,.32),(.52,.62)], -.30, .30, G, e, .02); revolve('w', [(.03,-.04),(.17,-.05),(.18,0),(.17,.05),(.03,.04)], K, e, 24, (.52,0,.18))
    for s in (-1, 1): tube('h', [(.52,s*.05,.18),(.0,s*.26,.33),(-.95,s*.28,.60)], .018, K, e); cyl('lg', (-.30,s*.24,0), (-.24,s*.24,.34), .015, K, e, 8)
    p = env.pile((.05,0,.52), .42, .22, 5, n=30); p.parent = e; return e
def scaffold(x0, x1, y, h, z=0):
    B = simple('#a98a56', .7, name='bam', bump=.4); n = 4
    for i in range(n): x = x0+(x1-x0)*i/(n-1); cyl('bp', (x,y,z), (x+.03,y+.02,z+h), .035, B, None, 10)
    for k in range(int(h//1.15)):
        zz = z+1.0+k*1.15; cyl('bh', (x0-.3,y-.05,zz), (x1+.3,y-.05,zz+.03), .03, B, None, 10)
        for i in range(n): x = x0+(x1-x0)*i/(n-1); cyl('bk', (x,y-.15,zz+.04), (x,y+.75,zz+.04), .025, B, None, 8)
        box('pk', (x1-x0+.4,.34,.04), ((x0+x1)/2,y+.33,zz+.09), WOOD('#8c6a48', 1.5, .7), None, .005)
def tank(loc, parent=None):
    e = empty('tank', loc, parent); K = simple('#1d1f22', .45, name='tnk'); revolve('t', [(.001,.0),(.50,0),(.52,.05),(.50,.25),(.53,.30),(.50,.35),(.50,.55),(.53,.60),(.50,.65),(.49,.90),(.22,1.08),(.22,1.16),(.001,1.17)], K, e, 40, axis='Z'); label('पाणी', .22, (0,-.535,.46), (PI/2,0,0), '#f2f0e8', e); return e
def compound(y=.9, x0=-5.4, x1=5.4, gate=(-.9,.9), m=None):
    """front wall in segments, each its own empty (so that they can land one by one)"""
    out = []; m = m or brick('#9a5138', sc=.9); c = CON()
    for a, b, Q in ((x0,(x0+gate[0])/2,'ab'),((x0+gate[0])/2,gate[0],'b'),(gate[1],(x1+gate[1])/2,'ab'),((x1+gate[1])/2,x1,'b')):
        e = empty('cmp', ((a+b)/2,y,0)); box('w', (b-a,.16,1.05), (0,0,.525), m, e, .006); box('cp', (b-a+.02,.24,.07), (0,0,1.085), c, e, .01); out.append(e)
        for q in [{'a': a, 'b': b}[k]-(a+b)/2 for k in Q]: box('pl', (.28,.28,1.25), (q,0,.625), c, e, .01); box('pt', (.36,.36,.07), (q,0,1.28), c, e, .01)
    return out
def plot(stage='half', house=True, props=True, green=.6, trees=True, seed=0):
    """the client's site. stage: none | half | full | done | double. returns dict of the moving parts"""
    env.ground(tint='#cfae86', site=60, flat=.35, tracks=False, green=0, center=(0,0)); env.hills(haze='#d9c9b6', base='#66713f'); R = {}
    if trees:
        for k, p, h in (('mango1',(-7.6,9.5,0),6.8),('neem1',(6.6,10.5,0),7.5),('mango1',(9.5,6,0),6)): env.tree(k, p, h)
    if house: base_house()
    paint = PLAS('#e3c08a'); wt = CON('#d8d2c4')
    if stage == 'none':
        for a in ((3.9,.30,.22,1.9,3.5),(3.9,.30,.22,1.9,7.1)): box('fd', a[:3], (a[3],a[4],.08), CON(), None, .01)
        for s in (.05,3.75): box('fd', (.30,3.6,.22), (s,5.3,.08), CON(), None, .01)
    elif stage == 'half': R['a'] = room(1.9, 3.5, top=.6)
    elif stage in ('full', 'grow'): R['a'] = room(1.9, 3.5, rebar=False); R['b'] = room(1.9, 3.5, z=3.15, h=2.7, rebar=False)
    elif stage == 'one': R['a'] = room(1.9, 3.5)
    else:
        R['a'] = room(1.9, 3.5, m=paint, col=wt, rebar=False, gap=0); R['b'] = room(1.9, 3.5, z=3.15, h=2.7, m=paint, col=wt, rebar=False, gap=0); tank((-3.6,7.4,3.45)); compound(1.95, m=paint)
        box('dr', (.95,.06,2.4), (1.025,3.55,1.2), WOOD('#7a4a2a'), None, .01); box('dr2', (.95,.06,2.16), (1.025,3.55,4.23), WOOD('#7a4a2a'), None, .01)
    if props: env.pile((4.7,2.3,0), 1.5, .85, 3); bricks((-2.9,2.6,0), 6, 3, 7, .1); bricks((-1.5,2.9,0), 5, 3, 5, -.15); bags((3.1,1.5,0), 7, -.2)
    return R
def shift(objs, dz):
    for o in objs:
        if o.parent is None: o.location.z += dz
def behind(fn, *a, dy=2.2, **k):
    """build a set as the blurred background of a table-top shot: table top is z=0, ground is z=-.78"""
    b = set(D().objects); r = fn(*a, **k); new = [o for o in D().objects if o not in b]; shift(new, -.78)
    for o in new:
        if o.parent is None: o.location.y += dy
    return r
# ------------------------------------------------------------------ papers
def sheet(kind):
    from PIL import Image, ImageDraw, ImageFont
    p = f'{UI}/{kind}.png'
    if os.path.exists(p): return p
    W, H = 1080, 1440; hd = {'list': '#8a5a1f', 'bill': '#1d4f86', 'deal': '#1d6b3a'}[kind]; im = Image.new('RGB', (W, H), '#f6f2e6'); d = ImageDraw.Draw(im); F = lambda s, w=600: ImageFont.truetype(f'{FN}/Anek-{w}.ttf', s); K, G, L = '#16181a', '#4b4a45', '#b9b29c'
    d.rectangle([40,40,W-41,H-41], outline=hd, width=5); d.rectangle([54,54,W-55,240], fill=hd); d.text((W/2,150), {'list': 'कामाची यादी', 'bill': 'बिल', 'deal': 'कामाचा करार'}[kind], font=F(104,700), fill='#fff', anchor='mm')
    if kind == 'list':
        for i in range(6): y = 350+i*135; d.text((115,y), '१२३४५६'[i]+'.', font=F(66,700), fill=G, anchor='lm'); d.line([200,y+34,W-115,y+34], fill=L, width=4)
        d.text((115,1240), 'ॲडव्हान्स:', font=F(58), fill=G, anchor='lm'); d.line([400,1272,W-115,1272], fill=L, width=4); d.text((115,1345), 'सही:', font=F(58), fill=G, anchor='lm'); d.line([270,1375,640,1375], fill=L, width=4)
    else:
        rows = [('काम','घराचं बांधकाम'),('ठरलेली रक्कम','₹३,००,०००'),('ॲडव्हान्स','₹०')] if kind == 'bill' else [('कामाची यादी','लिहून ठरली'),('ॲडव्हान्स','मिळाला'),('रक्कम','ठरली')]
        for i, (a, b) in enumerate(rows): y = 370+i*150; d.text((115,y), a, font=F(62,500), fill=G, anchor='lm'); d.text((W-115,y), b, font=F(68,700), fill=K, anchor='rm'); d.line([115,y+66,W-115,y+66], fill=L, width=3)
        if kind == 'bill': d.rounded_rectangle([90,860,W-90,1090], 18, fill='#e3ebf4'); d.text((130,975), 'एकूण', font=F(80,700), fill=hd, anchor='lm'); d.text((W-130,975), '₹३,००,०००', font=F(112,700), fill=K, anchor='rm')
        else:
            for x, n in ((290,'कॉन्ट्रॅक्टर'),(790,'क्लायंट')): d.line([x-180,1240,x+180,1240], fill=G, width=4); d.text((x,1300), n, font=F(52), fill=G, anchor='mm')
            for x, s in ((290,0),(790,2)): P = [(x-140+i*7, 1200+32*math.sin(i*.55+s)*math.exp(-((i-14-s*3)/15)**2)-(i % 9)*2) for i in range(40)]; d.line(P, fill='#1f3fae', width=7, joint='curve')
        if kind == 'bill': d.text((115,1290), 'सही:', font=F(58), fill=G, anchor='lm'); d.line([270,1320,640,1320], fill=L, width=4)
    im.save(p); return p
def clip(kind, loc=(0,0,0), rot=0, w=.42):
    """paper on a clipboard; local units: paper w x w*4/3, top at local z ~ .011"""
    e = empty('clip', loc, None, (0,0,rot)); h = w*4/3; box('bd', (w+.05,h+.07,.010), (0,.01,.005), simple('#6b3f22', .5), e, .006); card(sheet(kind), w, h, (0,-.004,.0112), (0,0,0), e, rough=.75); box('cl', (.14,.045,.02), (0,h/2+.012,.020), simple('#c9ccd0', .2, 1.0), e, .006); return e
def pen(loc, rot=0, parent=None):
    e = empty('pen', loc, parent, (0,0,rot)); cyl('pb', (-.07,0,0), (.05,0,0), .0055, simple('#143f9c', .25, coat=1), e, 16, .001); cyl('pt', (.05,0,0), (.072,0,0), .005, simple('#d5a33a', .25, 1), e, 16, 0, .001); return e
def chai(loc):
    x, y, z = loc; revolve('gl', [(.001,.004),(.024,.004),(.031,.085),(.0285,.085),(.022,.010),(.001,.010)], glass('#e6e0d2', .3), None, 28, loc, axis='Z'); revolve('ch', [(.001,.008),(.0225,.008),(.0275,.062),(.001,.062)], simple('#a8652c', .25, name='chai'), None, 28, loc, axis='Z')
def scr(fn, w, h, loc, parent, es=1.0):
    """emissive picture (phone screen part), local XZ plane facing -y"""
    n = N('scr'+fn); t = n.tex(f'{UI}/{fn}', None); n.set(t.inputs[0], n.coord('UV')); n.p(Base_Color=(0,0,0,1), Roughness=.4, Specular_IOR_Level=.0, Emission_Color=t.outputs[0], Emission_Strength=es*1.25, Alpha=t.outputs[1])
    return mesh('scr', [(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)], [(0,1,2,3)], n.m, parent, False, loc=loc, rot=(PI/2,0,0), uv=[(0,0),(1,0),(1,1),(0,1)])
def helmet(loc=(0,0,0), rot=(0,0,0)):
    e = empty('hl', loc, None, rot); m = dusty('#f0c52a', .3, .5, coat=.4, name='helm', top=.5); o = revolve('h', [(.150,.0),(.146,.045),(.128,.095),(.092,.132),(.045,.150),(.001,.154)], m, e, 48, axis='Z', angle=80); o.scale = (1,1.22,1); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .004
    b = revolve('br', [(.146,.004),(.172,-.004),(.174,-.001),(.148,.010)], m, e, 48, axis='Z', angle=80); b.scale = (1,1.25,1); v = revolve('br2', [(.10,.012),(.155,.001),(.157,.004),(.10,.018)], m, e, 48, axis='Z', angle=80); v.location = (0,-.065,-.002); tube('rd', [(0,-.165,.06),(0,-.09,.142),(0,0,.160),(0,.09,.142),(0,.165,.06)], .012, m, e); return e
def trowel(loc, rot=0):
    e = empty('tw', loc, None, (0,0,rot)); S = simple('#a9aeb2', .35, 1.0, name='trs', bump=.1); mesh('bl', [(-.055,0,0),(.055,0,0),(.0,-.21,0),(0,-.02,.006)], [(0,3,2),(3,1,2),(0,1,3)], S, e, False).modifiers.new('s', 'SOLIDIFY').thickness = .002; tube('nk', [(0,-.005,.004),(0,.03,.045),(0,.075,.045)], .006, S, e); cyl('hd', (0,.07,.045), (0,.19,.045), .016, WOOD('#a9632f', 8, .5), e, 16, .004); return e
def cage(loc, nm, t0, lk0, w=.34, h=.30, bg='#c0392b'):
    """glass-and-bar box whose lid shuts at t0 (frame) and padlock appears at lk0"""
    e = empty('bx', loc); BR = simple('#2a2c30', .35, .8, name='cage'); box('b', (w,.24,.03), (0,0,.015), WOOD('#7a4a2a', 3), e, .004); box('g', (w-.012,.226,h), (0,0,.03+h/2), glass('#e3eeee', .16), e, .002)
    for q in (-1, 1):
        for y in (-1, 1): box('p', (.013,.013,h), (q*(w/2-.007),y*.114,.03+h/2), BR, e, .002)
    for k in range(6): cyl('br', (-w/2+(k+1)*w/7,-.117,.03), (-w/2+(k+1)*w/7,-.117,.03+h), .004, BR, e, 8, 0)
    lid = empty('lid', (0,.12,.03+h), e); box('l', (w,.24,.018), (0,-.12,.009), BR, lid, .003); label(nm, .058, (0,-.126,.074), (PI/2,0,0), '#ffffff', e, bg=bg, pad=(.35,.10), rad=.14)
    for f, v in ((t0-30, -1.35), (t0, -1.35), (t0+6, 0)): lid.rotation_euler = (v,0,0); lid.keyframe_insert('rotation_euler', frame=f)
    k = empty('lk', (0,-.136,.03+h-.016), e); box('lb', (.062,.024,.054), (0,0,-.036), BRASS(), k, .006); tube('ls', [(-.019,0,-.010),(-.019,0,.014),(0,0,.031),(.019,0,.014),(.019,0,-.010)], .005, STEEL(), k, 3); cyl('kh', (0,-.0135,-.034), (0,-.0115,-.034), .007, BLK(), k, 12, 0); J.popin(k, lk0, 5); return e
def wbox(loc, nm, f0, w=.40, d=.28, h=.17):
    """wooden cash box, lid opens at frame f0"""
    e = empty('wb', loc); W = WOOD('#a9642f', 2.6, .35); T = .014; IN = simple('#5a1f1c', .95, name='felt', bump=.4)
    for a in ((w,T,h,0,-d/2+T/2),(w,T,h,0,d/2-T/2),(T,d,h,-w/2+T/2,0),(T,d,h,w/2-T/2,0)): box('s', a[:3], (a[3],a[4],h/2), W, e, .003)
    box('bt', (w-T,d-T,.012), (0,0,.010), IN, e, 0); lid = empty('lid', (0,d/2,h), e); box('l', (w+.01,d+.01,.020), (0,-d/2,.010), W, lid, .004); box('hp', (.05,.012,.045), (0,-d-.006,.0), BRASS(), lid, .003); box('hb', (.06,.010,.04), (0,-d/2-.003,h-.045), BRASS(), e, .003)
    for s in (-1, 1): box('cn', (.05,d+.012,.022), (s*(w/2-.05),-d/2,.0105), BRASS(), lid, .002)
    for f, v in ((f0, 0), (f0+8, -1.75), (f0+11, -1.88), (f0+15, -1.82)): lid.rotation_euler = (v,0,0); lid.keyframe_insert('rotation_euler', frame=f)
    label(nm, .062, (0,-d/2-.0015,h*.42), (PI/2,0,0), '#ffe2a6', e); return e
def bubble(txt, w=.44, h=.20, col='#f4f1e8', tc='#23262b'):
    """solid speech bubble, front towards -y, centre at origin"""
    P = []; r = .07
    for cx, cz, a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,PI/2),(-w/2+r,-h/2+r,PI)): P += [(cx+r*math.cos(a0+PI/2*i/6), cz+r*math.sin(a0+PI/2*i/6)) for i in range(7)]
    P += [(-w*.26,-h/2),(-w*.30,-h/2-.085),(-w*.10,-h/2)]; P += [(w/2-r+r*math.cos(PI*1.5+PI/2*i/6), -h/2+r+r*math.sin(PI*1.5+PI/2*i/6)) for i in range(7)]
    e = empty('bub'); prism('b', P, -.022, .022, simple(col, .3, coat=.5, name='bubm'), e, .010, seg=3, angle=50); label(txt, .082, (0,-.0235,.0), (PI/2,0,0), tc, e); return e
def crack():
    from PIL import Image, ImageDraw
    p = UI+'/crack.png'
    if not os.path.exists(p):
        W, H = 900, 1100; im = Image.new('RGBA', (W, H), (245,250,255,0)); d = ImageDraw.Draw(im); r = np.random.default_rng(12); c = np.array([W*.52, H*.44]); R = []
        for k in range(15):
            a = 2*PI*k/15+r.normal(0,.12); q = c.copy(); L = [tuple(q)]
            for s in range(9): a += r.normal(0,.16); q = q+np.array([math.cos(a),math.sin(a)])*r.uniform(50,110); L.append(tuple(q))
            R.append(L); d.line(L, fill=(250,253,255,235), width=5); d.line([(x+4,y+4) for x, y in L], fill=(20,24,30,150), width=3)
        for j in (1, 2, 4):
            for k in range(15):
                if r.uniform() < .75: d.line([R[k][j], R[(k+1) % 15][j]], fill=(250,253,255,210), width=3)
        d.line(R[4], fill=(10,12,15,255), width=9); d.line(R[11], fill=(10,12,15,255), width=9); im.save(p)
    return p

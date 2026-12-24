"""Sets and props of the boring-business reel: college, shop street, cafe, clothing store, box gala / godown, tempo, factory, phone, calendar, balance.
The 3D library (lib, env, jcb, people, assets) is shared with reels/jcb-hisab/blender."""
import sys, os, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); JB = os.path.abspath(HERE+'/../../jcb-hisab/blender'); sys.path.insert(0, JB)
from lib import *; import env, jcb, people
_s = importlib.util.spec_from_file_location('jscenes', JB+'/scenes.py'); J = importlib.util.module_from_spec(_s); _s.loader.exec_module(J)
HERE = os.path.dirname(os.path.abspath(__file__)); PI = math.pi; UI = os.path.join(HERE, '../ui')   # lib exports its own HERE
WOOD = lambda t='#a9713f', s=1.3, r=.45: textured('wood-color.jpg', 'wood-normal.jpg', s, r, t, .45, nstr=.35, vary=.10)
PLAS = lambda t='#e6ddcd', s=.5: textured('plaster-color.jpg', 'plaster-normal.jpg', s, .9, t, 1.0, vary=.15)
STONE = lambda t='#9a958c', s=.6, r=.6: textured('stone-color.jpg', 'stone-normal.jpg', s, r, t, .85)
BLK = lambda: simple('#17181a', .45, name='blk'); STEEL = lambda: simple('#b9bdc1', .25, 1.0, name='steel'); BRASS = lambda: simple('#c99a45', .28, 1.0, name='brass')
_light = light
def light(kind, loc, energy, *a, **k):
    """studio lights must not show up as white squares in shop glass"""
    o = _light(kind, loc, energy, *a, **k); o.visible_glossy = kind != 'AREA'; o.visible_transmission = False; o.visible_camera = False; return o
def orb(p, r, col, es=8): return revolve('orb', [(.001,-1)]+[(math.cos(t), math.sin(t)) for t in np.linspace(-1.3, 1.3, 9)]+[(.001,1)], emis(col, es), None, 18, p, axis='Z') if False else _orb(p, r, col, es)
def _orb(p, r, col, es):
    k = ('orb', col, es)
    if k not in MESHC or MESHC[k].name not in D().meshes: o = revolve('orb', [(max(.001, math.cos(t)), math.sin(t)) for t in np.linspace(-PI/2, PI/2, 11)], emis(col, es), None, 20, axis='Z', angle=180); MESHC[k] = o.data; D().objects.remove(o)
    o = link(D().objects.new('orb', MESHC[k])); o.location = p; o.scale = (r,)*3; o.visible_shadow = False; return o
def table(w=1.7, d=1.0, tint='#c08a58'):
    """smooth wooden table, top at z=0"""
    m = textured('wood-color.jpg', 'wood-normal.jpg', 1.7, .38, tint, .35, nstr=.28, vary=.10); e = empty('table')
    for i in range(4): box('pl', (w,d/4-.003,.04), (0,-d/2+d/8+i*d/4,-.02), m, e, .005)
    for x in (-w/2+.07, w/2-.07):
        for y in (-d/2+.07, d/2-.07): box('leg', (.07,.07,.76), (x,y,-.42), m, e, .006)
    return e
def plane(name, x0, x1, y0, y1, z, m): return mesh(name, [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)], [(0,1,2,3)], m, smooth=False)
def corr(col='#9aa0a3', pitch=9.0, rough=.5, metal=.5, axis='X', rust=.25, bump=1.0):
    """corrugated tin sheet"""
    def f():
        n = N('corr'); v = n.coord('Object'); w = n.add('TexWave', wave_type='BANDS', bands_direction=axis, wave_profile='SIN'); w.inputs['Scale'].default_value = pitch/PI*1.0; n.set(w.inputs['Vector'], v)
        r = n.ramp(n.noise(.9, 6, .7, v), .52, .78); c = n.mix(n.math('MULTIPLY', r, rust), srgb(col), srgb('#7a4a30')); c = n.mix(n.math('MULTIPLY', w.outputs[1], .30), c, (0.02,0.02,0.02,1)); n.p(Base_Color=c, Roughness=rough, Metallic=metal); n.bump(w.outputs[1], bump, .03); return n.m
    return mat(('corr', col, pitch, axis, rust, metal), f)
def brick(col='#8a4a35', mortar='#b6a999', sc=1.0):
    def f():
        n = N('brick'); v = n.coord('Object', 1.0, (PI/2,0,0)); b = n.add('TexBrick'); n.set(b.inputs['Vector'], v); b.inputs['Scale'].default_value = 4.0*sc; b.inputs['Color1'].default_value = srgb(col); b.inputs['Color2'].default_value = srgb('#6e3a2a'); b.inputs['Mortar'].default_value = srgb(mortar); b.inputs['Mortar Size'].default_value = .012
        c = n.mix(n.math('MULTIPLY', n.noise(3, 6, .7, v), .35), b.outputs[0], (0.02,0.015,0.01,1)); n.p(Base_Color=c, Roughness=.88); n.bump(n.math('SUBTRACT', 1.0, b.outputs[1]), .6, .012); return n.m
    return mat(('brick', col, sc), f)
def neon(s, size, loc, rot, col, parent=None, es=3.2, fn='Anek-700.ttf'):
    """glowing sign: bright core + coloured halo plate behind it"""
    o = label(s, size, loc, rot, col, parent, fn, emit=es); return o
# ------------------------------------------------------------------ cartons
def kraft(dark=0):
    def f():
        n = N('kraft'); v = n.coord('Object'); c = n.mix(n.ramp(n.noise(3.5, 6, .65, v), .35, .75), srgb('#b98650' if not dark else '#a87442'), srgb('#c9965e')); c = n.mix(n.math('MULTIPLY', n.noise(60, 3, .6, v), .18), c, srgb('#6e4a28')); n.p(Base_Color=c, Roughness=.86, Specular_IOR_Level=.2); n.bump(n.noise(45, 3, .6, v), .12, .003); return n.m
    return mat(('kraft', dark), f)
def print_tex():
    from PIL import Image, ImageDraw, ImageFont
    p = os.path.join(AS, 'labels', 'carton_print.png')
    if not os.path.exists(p):
        im = Image.new('RGBA', (512, 256), (60, 34, 16, 0)); d = ImageDraw.Draw(im); c = (60, 34, 16, 225)
        for x in (60, 150): d.polygon([(x, 60), (x+36, 110), (x+13, 110), (x+13, 190), (x-13, 190), (x-13, 110), (x-36, 110)], fill=c)
        d.rectangle([20, 205, 190, 215], fill=c); d.rounded_rectangle([250, 50, 490, 215], 14, outline=c, width=7); F = ImageFont.truetype(os.path.join(AS, 'fonts', 'Anek-700.ttf'), 62); d.text((370, 105), 'बॉक्स', font=F, fill=c, anchor='mm'); d.text((370, 170), 'सप्लाय', font=F, fill=c, anchor='mm'); im.save(p)
    return p
SZ = [(.46,.34,.32), (.38,.30,.26), (.56,.40,.36)]
def carton_mesh(k=0, dark=0):
    key_ = ('carton', k, dark)
    if key_ in MESHC and MESHC[key_].name in D().meshes: return MESHC[key_]
    x, y, z = SZ[k]; e = empty('ct'); T = simple('#c7a06a', .25, coat=.4, name='tape'); m = kraft(dark); P = [box('b', (x,y,z), (0,0,z/2), m, e, .005), box('t', (x+.002,.050,.0012), (0,0,z+.0004), T, e, 0), box('t1', (.0012,.050,.085), (x/2+.0004,0,z-.042), T, e, 0), box('t2', (.0012,.050,.085), (-x/2-.0004,0,z-.042), T, e, 0), box('sm', (x-.004,.0015,.0008), (0,0,z+.0012), simple('#5a3c20', .9, name='seam'), e, 0)]
    P += [card(print_tex(), x*.62, x*.31, (0,-y/2-.0012,z*.48), (PI/2,0,0), e, alpha=True, rough=.85), card(print_tex(), x*.62, x*.31, (0,y/2+.0012,z*.48), (PI/2,0,PI), e, alpha=True, rough=.85), card(print_tex(), y*.62, y*.31, (x/2+.0012,0,z*.48), (PI/2,0,PI/2), e, alpha=True, rough=.85), card(print_tex(), y*.62, y*.31, (-x/2-.0012,0,z*.48), (PI/2,0,-PI/2), e, alpha=True, rough=.85)]
    C.view_layer.update(); bake(e); o = next(c for c in e.children); me = o.data; MESHC[key_] = me; D().objects.remove(o); D().objects.remove(e); return me
def carton(loc, rot=0, k=0, parent=None, s=1.0, dark=0):
    o = link(D().objects.new('carton', carton_mesh(k, dark)), parent); o.location = loc; o.rotation_euler = (0,0,rot); o.scale = (s,)*3; return o
def cartons(x, y, nx, ny, nz, k=0, z=0, parent=None, seed=0, rag=0, s=1.0, rot=0):
    """tidy pile, nx*ny*nz; rag = how many of the top layer are missing at random"""
    r = np.random.default_rng(seed+int(abs(x)*31+abs(y)*17)); X, Y, Z = [q*s for q in SZ[k]]; out = []; e = empty('cts', (x,y,z), parent, (0,0,rot))
    for c in range(nz):
        for a in range(nx):
            for b in range(ny):
                if c == nz-1 and r.uniform() < rag: continue
                out.append(carton(((a-(nx-1)/2)*(X+.012)+r.normal(0, .006), (b-(ny-1)/2)*(Y+.012)+r.normal(0, .006), c*(Z+.001)), r.normal(0, .018)+(PI if r.uniform() < .5 else 0), k, e, s, int(r.integers(2))))
    return out
def flats(loc, rot=0, parent=None, h=.30, w=.95, d=.62):
    """strapped bundle of flat, unfolded boxes"""
    def f():
        n = N('flat'); v = n.coord('Object'); wv = n.add('TexWave', wave_type='BANDS', bands_direction='Z'); wv.inputs['Scale'].default_value = 38; wv.inputs['Distortion'].default_value = .6; n.set(wv.inputs['Vector'], v); n.p(Base_Color=n.mix(wv.outputs[1], srgb('#c9965e'), srgb('#7a522e')), Roughness=.9); return n.m
    e = empty('flat', loc, parent, (0,0,rot)); box('f', (w,d,h), (0,0,h/2), mat('flatm', f), e, .004); box('ft', (w-.004,d-.004,.004), (0,0,h+.001), kraft(), e, 0)
    for x in (-.24,.24): box('st', (.016,d+.006,h+.010), (x,0,h/2), simple('#1f2326', .4, name='strap'), e, 0)
    return e
# ------------------------------------------------------------------ furniture
def chair(loc, rot=0, parent=None, col='#2b2d30', up=False, plastic=False):
    e = empty('chair', loc, parent, (PI if up else 0,0,rot))
    if up: e.location = (loc[0], loc[1], loc[2]+.47)
    if plastic:
        m = simple(col, .38, coat=.2, name='plas'); box('s', (.44,.43,.035), (0,0,.44), m, e, .016)
        for x in (-.19,.19):
            for y in (-.18,.18): cyl('l', (x*1.16,y*1.16,0), (x,y,.44), .021, m, e, 10)
        for i in range(5): box('bk', (.052,.018,.36), (-.17+i*.085,.215,.66), m, e, .008, rot=(-.12,0,0))
        box('bt', (.46,.026,.075), (0,.238,.85), m, e, .012, rot=(-.12,0,0))
        for x in (-.225,.225): box('ar', (.045,.40,.026), (x,.0,.655), m, e, .012); box('ap', (.032,.032,.21), (x,-.17,.55), m, e, .01)
        return e
    m = simple(col, .4, .6, name='chm'); revolve('s', [(.001,.0),(.195,.0),(.205,.012),(.195,.028),(.001,.028)], WOOD('#b98350', 3), e, 28, (0,0,.445), axis='Z')
    for a in (.8,2.35,3.93,5.5): cyl('l', (.21*math.cos(a),.21*math.sin(a),0), (.15*math.cos(a),.15*math.sin(a),.45), .011, m, e, 8)
    tube('b', [(-.17,.10,.45),(-.19,.17,.66),(-.12,.20,.86),(.12,.20,.86),(.19,.17,.66),(.17,.10,.45)], .011, m, e, 2); tube('b2', [(-.08,.20,.86),(-.06,.17,.46)], .008, m, e, 1); tube('b3', [(.08,.20,.86),(.06,.17,.46)], .008, m, e, 1); return e
def round_table(loc, parent=None, r=.34, h=.75, top='#b07a4a'):
    e = empty('rt', loc, parent); revolve('t', [(.001,h-.03),(r-.008,h-.03),(r,h-.02),(r,h-.006),(r-.008,h),(.001,h)], WOOD(top, 2, .3), e, 48, axis='Z'); cyl('p', (0,0,.02), (0,0,h-.03), .028, BLK(), e, 16); revolve('b', [(.001,0),(.21,0),(.21,.012),(.05,.03),(.001,.03)], BLK(), e, 32, axis='Z'); return e
def cup(loc, parent=None, s=1.0, col='#f2ede2'):
    k = ('cup', col)
    if k not in MESHC or MESHC[k].name not in D().meshes:
        e = empty('cu'); m = simple(col, .2, coat=.5, name='cupm'); revolve('c', [(.001,.006),(.022,.006),(.036,.03),(.040,.062),(.0375,.062),(.033,.03),(.001,.012)], m, e, 28, axis='Z'); revolve('co', [(.001,.052),(.038,.052)], simple('#4a2a15', .25, name='cof'), e, 28, axis='Z'); revolve('sa', [(.001,0),(.035,0),(.068,.010),(.067,.013),(.030,.005),(.001,.005)], m, e, 32, axis='Z'); tube('h', [(.036,0,.05),(.058,0,.045),(.055,0,.025),(.034,0,.022)], .004, m, e, 2); C.view_layer.update(); bake(e); o = e.children[0]; MESHC[k] = o.data; D().objects.remove(o); D().objects.remove(e)
    o = link(D().objects.new('cup', MESHC[k]), parent); o.location = loc; o.scale = (s,)*3; o.rotation_euler = (0,0,loc[0]*9); return o
def plant(loc, h=1.1, parent=None, pot='#d8d2c6', kind='bush1'):
    revolve('pot', [(.001,0),(.14,0),(.19,.34),(.17,.34),(.16,.30),(.001,.30)], simple(pot, .6, name='pot'), parent, 28, loc, axis='Z'); env.tree(kind, (loc[0],loc[1],loc[2]+.22), h)
def pendant(loc, top, on=1.0, col='#ffcf8a', shade='#1b1c1e', e_=28):
    """hanging lamp; returns (bulb material value setter objects) for switching"""
    x, y, z = loc; cyl('cd', (x,y,z+.14), (x,y,top), .005, BLK(), None, 6, 0); revolve('sh', [(.022,.17),(.035,.15),(.16,.0),(.155,.0),(.03,.145),(.018,.165)], simple(shade, .4, .3, name='shade'), None, 32, loc, axis='Z', angle=60)
    b = revolve('bl', [(.001,-.012),(.030,.0),(.040,.035),(.026,.07),(.001,.08)], emis(col, 14*on) if on else simple('#d8d2c0', .3), None, 20, loc, axis='Z')
    if on: return light('POINT', (x,y,z-.03), e_*on, col, .06)
def bulbs(a, b, n, sag=.35, on=True, col='#ffd08a'):
    P = J.catenary(a, b, sag, 14); tube('w', P, .006, BLK(), None, 1); m = emis(col, 11) if on else simple('#cfc8b8', .3); k = ('bulb', on)
    if k not in MESHC or MESHC[k].name not in D().meshes: o = revolve('bu', [(.001,-.075),(.022,-.055),(.028,-.035),(.014,-.008),(.012,.0),(.001,.0)], m, None, 14, axis='Z'); MESHC[k] = o.data; D().objects.remove(o)
    for i in range(n): t = (i+.5)/n; p = J.catenary(a, b, sag, 41)[int(t*40)]; o = link(D().objects.new('bu', MESHC[k])); o.location = p
def tee_mesh(col, sq=None, th=.026):
    k = ('tee', col, sq, th)
    if k in MESHC and MESHC[k].name in D().meshes: return MESHC[k]
    h = [(.0,-.045),(.05,-.035),(.075,.0),(.20,-.045),(.335,-.20),(.255,-.262),(.185,-.18),(.180,-.42),(.192,-.68)]; pts = h+[(-x, z) for x, z in reversed(h[1:])]
    def f():
        n = N('tee'); v = n.coord('Object', 9); n.p(Base_Color=srgb(col), Roughness=.92, Specular_IOR_Level=.15); n.p(Normal=n.nmap(n.tex('fabric-normal.jpg', v, False, 'BOX').outputs[0], .8)); n.bump(n.noise(7, 4, .6, n.coord('Object')), .35, .03); return n.m
    e = empty('te'); prism('t', pts, -th/2, th/2, mat(('teem', col), f), e, .011, seg=3, angle=50); tube('hk', [(0,0,-.03),(0,0,.035),(.022,0,.055),(.03,0,.035)], .003, STEEL(), e, 1)
    if sq:
        for s in (-1, 1): label(sq[0], sq[2], (0,s*(th/2+.0012),-.24), (PI/2,0,0 if s < 0 else PI), sq[1], e)
    C.view_layer.update(); bake(e); o = e.children[0]; MESHC[k] = o.data; D().objects.remove(o); D().objects.remove(e); return MESHC[k]
TEES = [('#f1efe8', ('COOL','#111111',.085)), ('#15171b', ('COOL','#ffffff',.085)), ('#c0392b', None), ('#2d4f7c', ('COOL','#f4d35e',.085)), ('#d9a441', None), ('#3f6b4f', ('COOL','#ffffff',.085)), ('#7d7f86', None), ('#e8b7a0', None)]
def rail(loc, w=1.5, n=16, rot=0, parent=None, h=1.45, sale=False, seed=0, yaw=1.15):
    e = empty('rail', loc, parent, (0,0,rot)); m = BLK(); cyl('r', (-w/2,0,h), (w/2,0,h), .013, m, e, 12)
    for x in (-w/2, w/2): cyl('l', (x,0,.03), (x,0,h), .013, m, e, 12); cyl('f', (x,-.24,.03), (x,.24,.03), .013, m, e, 10)
    r = np.random.default_rng(seed)
    for i in range(n):
        c, l = TEES[int(r.integers(len(TEES)))]; o = link(D().objects.new('tee', tee_mesh(c, l)), e); x = -w/2+.09+(w-.18)*i/(n-1); o.location = (x,0,h-.045); o.rotation_euler = (r.normal(0, .02), 0, yaw+r.normal(0, .06))
        if sale and i % 2 == 0: t = label('SALE', .042, (x+.04,-.16,h-.13), (PI/2,r.normal(0,.12),.25), '#ffffff', e, bg='#d62b1f', pad=(.3,.15))
    return e
def dummy(loc, rot, col, sq, parent=None):
    """dress form with a t-shirt"""
    e = empty('dm', loc, parent, (0,0,rot)); m = simple('#d9c7a8', .7, name='dform'); 
    for z, a, b in (): pass
    o = revolve('b', [(.001,.80),(.13,.82),(.155,.95),(.125,1.10),(.165,1.32),(.15,1.44),(.055,1.50),(.045,1.58),(.001,1.59)], m, e, 32, axis='Z', angle=70); o.scale = (1.05,.66,1); cyl('p', (0,0,.04), (0,0,.84), .016, BLK(), e, 12); revolve('f', [(.001,0),(.17,0),(.17,.015),(.02,.04),(.001,.04)], BLK(), e, 32, axis='Z')
    t = link(D().objects.new('tee', tee_mesh(col, sq, .235)), e); t.location = (0,0,1.485); t.scale = (.98,1,.95); return e
# ------------------------------------------------------------------ interiors
def cafe():
    """cafe interior seen from -y. returns list of lamps' lights"""
    plane('fl', -5, 5, -6, 3.2, 0, WOOD('#d3b592', 1.1, .35)); box('bw', (9,.15,3.6), (0,3.0,1.8), brick(), None, 0); box('lw', (.15,9,3.6), (-3.1,-1.4,1.8), PLAS('#2f5a50'), None, 0); box('rw', (.15,9,3.6), (3.1,-1.4,1.8), PLAS('#2f5a50'), None, 0); box('cl', (6.4,9.4,.1), (0,-1.4,3.62), simple('#3a302a', .9), None, 0); [box('bm', (6.2,.14,.16), (0,y,3.5), WOOD('#7a4f30', 2), None, .005) for y in (-1.6,-.2,1.2,2.5)]
    e = empty('counter'); box('c', (3.9,.70,1.02), (.35,1.55,.51), simple('#26302d', .5, name='cnt'), e, .01)
    for i in range(48): box('sl', (.055,.03,.92), (-1.56+i*.0815,1.185,.52), WOOD('#c08a55', 1.5), e, .006)
    box('ct', (4.05,.82,.05), (.35,1.52,1.045), STONE('#f0ebe2', 1.0, .18), e, .008)
    # espresso machine
    S, K = STEEL(), BLK(); box('m1', (.82,.46,.12), (1.15,1.58,1.16), S, e, .02); box('m2', (.82,.24,.30), (1.15,1.70,1.33), S, e, .02); box('m3', (.86,.48,.14), (1.15,1.58,1.53), simple('#a32a1e', .25, coat=.6, name='mred'), e, .03); label('कॅफे', .07, (1.15,1.338,1.53), (PI/2,0,0), '#ffffff', e)
    for x in (.95,1.35): cyl('g', (x,1.45,1.35), (x,1.45,1.46), .035, S, e, 20); tube('pf', [(x,1.45,1.35),(x,1.30,1.345),(x,1.20,1.335)], .014, K, e, 3); cup((x,1.45,1.222), e, .8)
    for i in range(6): cup((.85+i*.12,1.56,1.60), e, .85)
    cyl('gr', (.42,1.6,1.07), (.42,1.6,1.32), .085, K, e, 24); revolve('gh', [(.07,1.32),(.105,1.52),(.10,1.52),(.066,1.32)], glass('#d9d2c0', .3), e, 24, (.42,1.6,0), axis='Z'); box('dc', (.85,.5,.36), (-.75,1.52,1.25), glass('#dfeaea', .22), e, .006); box('dcb', (.86,.51,.03), (-.75,1.52,1.445), K, e, .005)
    for i in range(6): revolve('ck', [(.001,0),(.05,0),(.055,.05),(.001,.065)], simple(('#d9a066','#5b2d18','#e9c9b0')[i % 3], .7, name='ck%d' % (i % 3)), e, 20, (-1.05+(i % 3)*.28,1.42+(i//3)*.2,1.085), axis='Z')
    for z in (1.75,2.15): box('sh', (2.5,.26,.04), (1.05,2.80,z), WOOD('#b98350', 2), e, .005)
    r = np.random.default_rng(2)
    for z in (1.77,2.17):
        for i in range(13):
            x = -.08+i*.19; q = r.integers(3)
            if q == 0: cup((x,2.78,z), e, 1.1, '#e9e2d3')
            else: revolve('bt', [(.001,0),(.034,0),(.034,.15),(.012,.20),(.012,.25),(.001,.25)], simple(('#6b3a1c','#2d5a45','#c9a060')[int(r.integers(3))], .2, coat=.4, name='btl%d' % int(r.integers(3))), e, 16, (x,2.80,z), axis='Z')
    b = empty('menu', (-1.70,2.90,2.05), None, (PI/2,0,0)); box('mb', (1.15,1.25,.03), (0,0,0), simple('#15191a', .8), b, .005); label('मेनू', .15, (0,.42,.017), (0,0,0), '#ffd27a', b)
    for i, s in enumerate(('कॅपुचिनो','कॅफे लाटे','कोल्ड कॉफी','हॉट चॉकलेट')): label(s, .105, (0,.20-i*.20,.017), (0,0,0), '#f1ede2', b, 'Anek-500.ttf')
    return e
def store():
    plane('fl', -5, 5, -6, 3.2, 0, STONE('#cfcac0', .7, .25)); box('bw', (9,.15,3.6), (0,2.4,1.8), PLAS('#d7d2c8'), None, 0); box('lw', (.15,9,3.6), (-2.7,-1.4,1.8), PLAS('#2a2d33'), None, 0); box('rw', (.15,9,3.6), (2.7,-1.4,1.8), PLAS('#2a2d33'), None, 0); box('cl', (6.4,9,.1), (0,-1.8,3.5), simple('#2b2d31', .9), None, 0); [box('ls', (.06,3.6,.03), (x,.2,3.43), emis('#fff1dc', 9), None, 0) for x in (-1.5,0,1.5)]
    neon('COOL WEAR', .42, (0,2.29,2.62), (PI/2,0,0), '#ff5aa0', None, 4)
    rail((-1.35,1.85,0), 1.9, 20, 0, None, 1.5, seed=1); rail((1.35,1.85,0), 1.9, 20, 0, None, 1.5, seed=2); rail((-2.1,-.1,0), 1.7, 17, PI/2+.1, None, 1.45, seed=3); dummy((1.75,.35,0), -.35, *TEES[1]); dummy((2.15,-.55,0), -.55, *TEES[0])
    box('tb', (1.2,.6,.06), (.1,1.15,.80), WOOD('#c39a68', 2), None, .006)
    for x in (-.42,.62): box('tl', (.05,.5,.78), (x,1.15,.39), BLK(), None, .005)
    for i in range(3):
        for j in range(6): box('fd', (.27,.22,.028), (-.28+i*.37,1.15,.848+j*.030), simple(TEES[(i*3+j) % 8][0], .9, name='fold%d' % ((i*3+j) % 8)), None, .010)
def tubelight(loc, L=1.2, rot=0, es=9, e_=26):
    e = empty('tl', loc, None, (0,0,rot)); box('f', (L+.06,.06,.035), (0,0,.03), simple('#e4e4e0', .5), e, .005); cyl('t', (-L/2,0,-.005), (L/2,0,-.005), .015, emis('#eaf3ff', es), e, 12, 0); l = light('AREA', (0,0,-.03), e_, '#e6f0ff', L, None, e); l.data.shape = 'RECTANGLE'; l.data.size = L; l.data.size_y = .12; return e
def rack(loc, rot=0, w=2.4, shelves=(.15,.95,1.75), d=.62, fill=.92, seed=0, parent=None):
    e = empty('rack', loc, parent, (0,0,rot)); m = simple('#2e5fa3', .45, .2, name='rackm'); o = simple('#d8742a', .45, .2, name='racko'); r = np.random.default_rng(seed)
    for x in (-w/2, w/2):
        for y in (-d/2, d/2): box('u', (.05,.05,shelves[-1]+.75), (x,y,(shelves[-1]+.75)/2), m, e, .005)
    for z in shelves:
        for y in (-d/2, d/2): box('b', (w,.04,.08), (0,y,z-.05), o, e, .004)
        box('s', (w,d,.02), (0,0,z), simple('#8d8a84', .6, .4, name='shel'), e, 0); x = -w/2+.26
        while x < w/2-.2:
            k = int(r.integers(3)); X, Y, Z = SZ[k]
            if r.uniform() < fill:
                for q in range(1 if k == 2 else 2 if r.uniform() < .8 else 1): carton((x+r.normal(0, .006),-.06+r.normal(0, .02),z+.012+q*(Z+.001)), r.normal(0, .03), k, e, 1, int(r.integers(2)))
            x += X+.03
    return e
def godown(fill=.92, piles=True, sign=True):
    """box-supply godown interior, open towards -y"""
    plane('fl', -8, 8, -8, 4, 0, textured('stone-color.jpg', None, .28, .55, '#b9b3a8', .75, 'FLAT', vary=.35)); box('rf', (10,9,.08), (0,-.4,4.45), corr('#8f979a', 5), None, 0); [box('skl', (.55,7,.03), (x,-.2,4.40), emis('#dfeaf5', .9), None, 0) for x in (-1.35,1.35)]; box('bl', (10,.2,1.3), (0,3.5,.65), PLAS('#7fa3b8'), None, .005); box('bw', (10,.12,3.4), (0,3.52,2.9), corr('#a9b1b5', 5), None, 0)
    for s in (-1, 1): box('sl', (.2,9,1.3), (s*4.0,-.6,.65), PLAS('#7fa3b8'), None, .005); box('sw', (.12,9,3.4), (s*4.02,-.6,2.9), corr('#a9b1b5', 5, axis='Y'), None, 0)
    for x in (-2.7,0,2.7): box('tr', (.10,7,.16), (x,0,4.1), simple('#6d5a4c', .7, .3), None, .005)
    rack((-2.35,2.85,0), 0, 2.5, seed=1, fill=fill); rack((.35,2.85,0), 0, 2.5, seed=2, fill=fill); rack((3.0,2.85,0), 0, 2.2, seed=3, fill=fill); rack((-3.45,.35,0), PI/2, 2.6, seed=4, fill=fill)
    tubelight((-1.5,1.2,3.6)); tubelight((1.5,1.2,3.6)); tubelight((0,-1.6,3.6))
    if piles: cartons(2.95, .75, 2, 3, 5, 0, seed=3, rag=.35); cartons(2.75, -.75, 2, 2, 3, 2, seed=5, rag=.3); flats((1.75,1.75,0), .05); flats((1.75,1.75,.31), .02)
# ------------------------------------------------------------------ exteriors
def shop(x, w, sign, col, wall, kind, lit=1.0, sale=False, floors=1, neon_es=4.0):
    """glass-front shop, facade at y=0, looking towards -y"""
    e = empty('shop', (x,0,0)); W = PLAS(wall); K = BLK(); inn = simple('#d8c7a8' if kind == 'cafe' else '#c9ccd2', .8, name='inn'+kind); 
    box('bw', (w,.15,3.2), (0,3.2,1.6), brick() if kind == 'cafe' else inn, e, 0); box('fl', (w,3.3,.06), (0,1.6,.10), WOOD('#8a5c38', .8) if kind == 'cafe' else STONE('#d5d0c6', .8, .3), e, 0); box('cl', (w,3.3,.1), (0,1.6,3.25), simple('#2a2b2d', .9), e, 0)
    for s in (-1, 1): box('sd', (.30,3.5,3.4), (s*(w/2-.0),1.6,1.7), W, e, .01)
    box('fa', (w+.3,.40,.95), (0,-.05,3.55), simple('#1a1c20' if kind == 'cafe' else '#23202b', .5, name='fas'+kind), e, .02); box('up', (w+.3,3.6,3.2*floors), (0,1.75,4.0+1.6*floors), W, e, .02)
    for i in range(3): q = -w/3+i*w/3; box('uw', (1.0,.06,1.35), (q,-.06,5.5), emis('#ffcf8c', .9*lit) if (i+int(x)) % 2 and lit > .3 else simple('#22303f', .12, coat=1), e, 0); box('us', (1.2,.24,.07), (q,-.12,4.78), W, e, .01); [box('uf', (.06,.09,1.4), (q+d,-.09,5.5), simple('#e9e6df', .5), e, .005) for d in (-.5,0,.5)]
    for a in ((w-.3,.08,.10,0,2.98),(w-.3,.08,.16,0,.14)): box('fr', a[:3], (a[3],0,a[4]), K, e, .006)
    for q in (-w/2+.18,-.62,.62,w/2-.18): box('fv', (.07,.08,2.95), (q,0,1.55), K, e, .006)
    box('gl', (w-.4,.012,2.8), (0,0,1.56), glass('#dfe9ea', .16), e, 0)
    for d in (-.10,.10): cyl('dh', (d,-.06,.95), (d,-.06,1.55), .014, STEEL(), e, 12)
    s = neon(sign, .56, (0,-.27,3.55), (PI/2,0,0), col, e, neon_es*lit) if lit > .05 else label(sign, .56, (0,-.27,3.55), (PI/2,0,0), '#4b4a52', e); e['sign'] = s.name
    if lit > .05: light('AREA', (0,1.5,3.1), 110*lit, '#ffd9a4' if kind == 'cafe' else '#f3f0ff', 2.6, (0,1.5,0), e)
    if kind == 'cafe':
        box('co', (2.6,.6,1.05), (.3,2.5,.62), WOOD('#a9713f'), e, .01); box('cm', (.7,.4,.45), (.8,2.5,1.38), STEEL(), e, .03)
        for q in (-1.15,1.05): round_table((q,1.05,.13), e); chair((q-.5,1.05,.13), 1.4, e); chair((q+.5,1.15,.13), -1.6, e)
        for q in (-1.4,0,1.4): revolve('pl', [(.02,.16),(.16,0),(.15,0),(.015,.15)], K, e, 24, (q,1.1,2.25), axis='Z'); revolve('pb', [(.001,-.02),(.04,.03),(.001,.08)], emis('#ffcf8a', 14*lit) if lit > .05 else simple('#cfc8b8', .3), e, 14, (q,1.1,2.25), axis='Z')
    else:
        dummy((-1.2,.55,.13), .1, *TEES[1], e); dummy((1.2,.55,.13), -.1, *TEES[0], e); rail((0,2.3,.13), 2.6, 24, 0, e, 1.5, seed=4); rail((-1.2,1.6,.13), 1.2, 11, .9, e, 1.4, seed=5); rail((1.2,1.6,.13), 1.2, 11, -.9, e, 1.4, seed=6)
        if sale:
            for q in (-1.22,1.22): label('SALE', .30, (q,-.02,1.95), (PI/2,.12,0), '#ffffff', e, bg='#d62b1f', pad=(.3,.18))
    return e
def street(lit=1.0, sale=False, furniture=True, strings=True, neon_es=4.0):
    """two trendy shops side by side"""
    plane('pv', -60, 60, -3.6, 14, 0, textured('paving-color.jpg', 'paving-normal.jpg', .42, .7, '#b9b2a8', .7, 'FLAT', 1.0)); box('kb', (120,.18,.16), (0,-3.68,-.06), STONE('#b5b0a6'), None, .01); plane('rd', -60, 60, -40, -3.7, -.13, textured('stone-color.jpg', 'stone-normal.jpg', .5, .8, '#4a4a4c', .95, 'FLAT', .5))
    a = shop(-2.1, 3.9, 'कूल कॅफे', '#ffb347', '#cfae95', 'cafe', lit, neon_es=neon_es); b = shop(2.1, 3.9, 'COOL WEAR', '#ff5aa0', '#8b95ad', 'store', lit, sale, neon_es=neon_es)
    for x, w, c, h in ((-6.85,5.2,'#cdbb9b',7.5),(6.85,5.2,'#b9c4bc',8.2),(-12.6,6,'#b5a598',9.5),(12.6,6,'#cdb394',7.0)):
        box('nb', (w,4,h), (x,1.9,h/2), PLAS(c), None, .02); box('nsh', (w-1,.06,2.7), (x,-.12,1.4), corr('#8c9296', 6, axis='Z'), None, 0)
        for i in range(2):
            for f in range(int(h//2.6)-1): box('nw', (1.1,.06,1.2), (x-1.2+i*2.4,-.11,4.4+f*2.4), emis('#ffcf8c', .7) if lit > .5 and (i+f) % 2 else simple('#22303f', .12, coat=1), None, 0)
    if furniture:
        for x in (-3.0,): round_table((x,-1.15,0)); chair((x-.50,-1.1,0), 1.5); chair((x+.50,-1.2,0), -1.5)
        plant((-3.95,-.42,0), .9); plant((0,-.42,0), .95); plant((3.95,-.42,0), .9)
    if strings: bulbs((-4.1,-.45,4.25), (0,-.45,4.35), 11, .30, lit > .05); bulbs((0,-.45,4.35), (4.1,-.45,4.25), 11, .30, lit > .05)
    return a, b
def gala(open_=1.0, fill=.9, lit=1.0, piles=0):
    """plain rolling-shutter unit, front at y=0"""
    W = PLAS('#c9bfa9'); G = PLAS('#a9b3ad'); box('w1', (2.6,.3,4.6), (-3.1,.15,2.3), W, None, .01); box('w2', (2.6,.3,4.6), (3.1,.15,2.3), W, None, .01); box('wt', (3.6,.3,1.5), (0,.15,3.85), W, None, .01); box('slab', (9.4,1.1,.14), (0,-.35,4.55), PLAS('#b7b0a3'), None, .01); box('pl', (9,.34,.8), (0,.14,.4), G, None, .005) if False else None
    for s in (-1, 1): box('dd', (2.62,.02,.85), (s*3.1,-.01,.43), simple('#8c4a34', .8, name='dado'), None, .003); box('nx', (6,.3,4.3), (s*7.4,.35,2.15), PLAS('#b9ab98' if s < 0 else '#aeb5ae'), None, .01); box('nxs', (3.2,.05,2.7), (s*7.2,.17,1.35), corr('#7f8a90', 6, axis='Z'), None, 0)
    h = 3.05*(1-open_); 
    if h > .05: box('sh', (3.45,.05,h), (0,.12,3.08-h/2), corr('#93999c', 7, axis='Z', rust=.5), None, 0); box('shb', (3.45,.07,.08), (0,.12,3.08-h), STEEL(), None, .005)
    cyl('drum', (-1.75,.10,3.1), (1.75,.10,3.1), .16, simple('#80868a', .5, .5), None, 24)
    for s in (-1, 1): box('gd', (.07,.10,3.1), (s*1.76,.10,1.55), STEEL(), None, .004)
    plane('gf', -4.4, 4.4, 0, 6, .10, textured('plaster-color.jpg', None, .35, .8, '#8f8a80', 1.0, 'FLAT')); box('stp', (3.9,.55,.10), (0,-.25,.05), STONE('#a49d92'), None, .01); box('ib', (8.8,.1,4), (0,5.4,2), PLAS('#93a9b3'), None, 0)
    for s in (-1, 1): box('is', (.1,5.4,4), (s*2.5,2.8,2), PLAS('#93a9b3'), None, 0)
    c = box('ic', (5.2,5.5,.06), (0,2.8,4.0), PLAS('#7d8f98'), None, 0); c.visible_shadow = c.visible_diffuse = c.visible_glossy = c.visible_transmission = False   # seen by the camera only, so the light inside stays
    if fill: rack((-1.2,4.75,.1), 0, 2.2, seed=8, fill=fill); rack((1.25,4.75,.1), 0, 2.2, seed=9, fill=fill); rack((-2.0,2.9,.1), PI/2, 2.3, seed=10, fill=fill); rack((2.0,2.9,.1), -PI/2, 2.3, seed=11, fill=fill)
    if lit: tubelight((-.5,1.6,3.3), 1.2, 0, 10*lit, 34*lit); tubelight((.5,3.6,3.3), 1.2, 0, 10*lit, 34*lit)
    s = empty('sg', (0,-.03,3.78), None, (PI/2,0,0)); box('sb', (3.3,.74,.05), (0,0,0), simple('#f3efe2', .6, name='sgn'), s, .01); label('बॉक्स सप्लाय', .40, (0,.02,.028), (0,0,0), '#1f3f7a', s)
    if piles: cartons(-2.75, -.62, 3, 2, piles, 0, seed=21, rag=.3); cartons(2.85, -.62, 3, 2, max(1, piles-1), 2, seed=22, rag=.3)
def lane(tint='#cbb08f'):
    env.ground(tint=tint, site=60, flat=.35, tracks=False, green=0, center=(0,-6))
def tempo(loc, rot=0, load=3, col='#f2f0e8', flag='बॉक्स सप्लाय'):
    """small delivery truck, nose along +x. returns (empty, wheel hubs, cargo empty)"""
    e = empty('tempo', loc, None, (0,0,rot)); b = empty('tb', (0,0,0), e); O = dusty(col, .35, .35, coat=.4, name='tpaint', top=1.4); K = simple('#17191b', .6, name='tk'); GL = simple('#16232a', .05, coat=1, name='tgl'); RB = simple('#1a1a1a', .85, name='trb'); RM = simple('#c4c7ca', .35, .7, name='trm'); hubs = []
    box('fr', (3.7,.75,.16), (-.05,0,.42), K, b, .02)
    for x in (1.18,-1.12):
        for s in (1, -1): jcb.tyre('tw', .29, .17, .165, 20, e, (x,s*.66,.29), RB, RM, STEEL(), False, s); hubs.append(e.children[-1])
    prism('cab', [(.62,.36),(1.70,.36),(1.86,.44),(1.90,.80),(1.80,.98),(1.34,1.78),(1.24,1.84),(.62,1.84)], -.74, .74, O, b, .05, seg=3)
    prism('ws', [(1.815,1.02),(1.385,1.74),(1.405,1.75),(1.84,1.03)], -.64, .64, GL, b, .01)
    for s in (1, -1):
        prism('sw', [(.80,1.06),(1.62,1.06),(1.30,1.68),(.80,1.68)], s*.735, s*.752, GL, b, .012); box('dl', (.006,.01,1.1), (.74,s*.748,.95), K, b, 0); box('hd', (.13,.03,.03), (.92,s*.755,.94), K, b, .01); box('hl', (.05,.30,.17), (1.885,s*.50,.74), simple('#fff6df', .1, coat=1, emit='#fff1cf', es=1.2, name='thl'), b, .03); box('in', (.05,.10,.10), (1.875,s*.70,.60), simple('#ff8a1a', .3, name='tind'), b, .015)
        tube('mt', [(1.62,s*.74,1.20),(1.72,s*.90,1.25)], .012, K, b); box('mr', (.05,.13,.22), (1.72,s*.95,1.25), K, b, .02); prism('ar', [(1.18+.40*math.cos(t),.29+.40*math.sin(t)) for t in np.linspace(0, PI, 14)], s*.60, s*.752, K, b, 0)
        box('tl', (.03,.12,.20), (-1.92,s*.62,.60), simple('#b50d0d', .2, emit='#ff1500', es=.5), b, .01)
    box('bp', (.10,1.42,.16), (1.90,0,.47), K, b, .03); box('gr', (.02,.75,.10), (1.905,0,.86), K, b, .01); box('np', (.015,.42,.10), (1.955,0,.47), simple('#f4c430', .5), b, .004)
    c = empty('bed', (-.70,0,.58), b); BD = dusty('#2f62a8', .45, .35, coat=.2, name='tbed', top=1.4); box('bf', (2.45,1.50,.05), (0,0,0), BD, c, .008)
    for s in (1, -1):
        box('sd', (2.45,.035,.36), (0,s*.74,.20), BD, c, .008)
        for i in range(6): box('rb', (.05,.05,.36), (-1.1+i*.44,s*.757,.20), BD, c, .008)
    box('hb', (.04,1.5,.80), (1.21,0,.42), BD, c, .008); box('tg', (.035,1.5,.36), (-1.22,0,.20), BD, c, .008); label(flag, .20, (0,-.785,.21), (PI/2,0,0), '#ffffff', c); label(flag, .20, (0,.785,.21), (PI/2,0,PI), '#ffffff', c)
    cargo = cartons(.0, 0, 5, 4, load, 0, .03, c, 7, .25, .98) if load else []
    return e, hubs, cargo, b
def drive(e, hubs, f0, x0, f1, x1, R=.29, y=None):
    """ease to a stop along local heading"""
    d = Vector((math.cos(e.rotation_euler[2]), math.sin(e.rotation_euler[2]), 0)); p = Vector(e.location); n = 12
    for i in range(n+1):
        t = i/n; u = 1-(1-t)**2.2; s = x0+(x1-x0)*u; e.location = p+d*s; e.keyframe_insert('location', frame=f0+(f1-f0)*t)
        for h in hubs: h.rotation_euler = (0, s/R, 0); h.keyframe_insert('rotation_euler', frame=f0+(f1-f0)*t)
    linear(e); [linear(h) for h in hubs]
def factory():
    W = corr('#b9c3c6', 5, rust=.35); B = PLAS('#9a5f48'); box('fb', (16,.3,1.4), (0,4.0,.7), brick(), None, .01); box('fw', (16,.2,3.6), (0,4.02,3.2), W, None, 0); box('fdoor', (3.8,.1,3.4), (2.2,3.80,1.7), simple('#1b1f22', .9), None, 0); box('dd1', (3.8,.08,1.0), (2.2,3.74,2.95), corr('#5f7f95', 7, axis='Z', rust=.4), None, 0)
    for x in (.22,4.18): box('df', (.16,.2,3.5), (x,3.78,1.75), simple('#d8a020', .6), None, .01)
    for i in range(4): x = -8+i*4; prism('sw', [(x,5.0),(x+4,5.0),(x+4,6.7)], 4.0, 12, W, None, .01); 
    s = empty('fs', (-3.2,3.88,3.7), None, (PI/2,0,0)); box('sb', (4.4,1.0,.06), (0,0,0), simple('#1f4d8c', .5, name='fsg'), s, .01); label('लोकल फॅक्टरी', .52, (0,.03,.035), (0,0,0), '#ffffff', s)
    cyl('chm', (-5.5,8,0), (-5.5,8,10.5), .55, B, None, 28, .02, .40)
    for x in (-5.6,-3.4,-1.2): box('fw', (1.3,.08,1.0), (x,3.88,2.2), simple('#22303f', .1, coat=1), None, .004); [box('fg', (.05,.10,1.0), (x+q,3.86,2.2), simple('#d8d5cc', .5), None, 0) for q in (-.65,-.2,.25,.65)]
def college():
    W = PLAS('#e7d7b6'); R = PLAS('#a4543f'); e = empty('col', (0,15,0)); box('b', (26,7,8.4), (0,3.5,4.2), W, e, .02); box('c', (7.4,1.8,9.2), (0,-.6,4.6), R, e, .03); prism('p', [(-4.0,9.2),(4.0,9.2),(0,10.9)], -1.7, 0, W, e, .03)
    for x in (-3.0,-1.1,1.1,3.0): cyl('co', (x,-1.95,.6), (x,-1.95,6.2), .26, W, e, 28, .01); box('cb', (.72,.72,.35), (x,-1.95,.75), W, e, .02); box('cc', (.72,.72,.25), (x,-1.95,6.2), W, e, .02)
    box('en', (7.4,1.5,.7), (0,-1.75,6.6), W, e, .02); label('महाविद्यालय', .50, (0,-2.515,6.52), (PI/2,0,0), '#8a2f1f', e)
    for i in range(4): box('st', (8.2-i*.3,2.6-i*.45,.16), (0,-2.6+i*.22,.08+i*.16), STONE('#c4bba9'), e, .01)
    box('dr', (2.2,.1,3.0), (0,-1.55,2.1), WOOD('#7a4a2a'), e, .01); GL = simple('#22303f', .12, coat=1)
    for f in range(3):
        for s in (-1, 1):
            for i in range(4):
                x = s*(5.0+i*2.15); z = 1.75+f*2.7; box('w', (1.25,.06,1.6), (x,-.03,z), GL, e, 0); box('wh', (1.6,.4,.08), (x,-.2,z+.92), W, e, .01); [box('wf', (.05,.09,1.6), (x+q,-.05,z), simple('#f2eee2', .6), e, 0) for q in (-.62,0,.62)]; box('wm', (1.25,.09,.05), (x,-.05,z+.2), simple('#f2eee2', .6), e, 0)
    for f in (3.1,5.8,8.35): box('bd', (26.2,.25,.16), (0,-.06,f), R, e, .01)
# ------------------------------------------------------------------ table-top props
def phone(loc=(0,0,0), rot=(0,0,0), screen=None, parent=None, w=.30, uvh=1.0, es=1.0, k=None):
    """big slab phone, screen towards local -y, height along z. screen image may be a long page: uvh = visible part; returns (empty, mapping node)"""
    h = w*2.06; e = empty('phone', loc, parent, rot); box('b', (w,.024*w/.30,h), (0,0,0), simple('#1b1d21', .25, .8, name='phb'), e, .028*w/.30, seg=4); box('g', (w*.965,.004*w/.30,h*.982), (0,-.0115*w/.30,0), simple('#050607', .08, coat=1, name='phg'), e, .002*w/.30)
    n = N('screen'+os.path.basename(screen)); t = n.tex(screen, None); c = n.add('TexCoord'); mp = n.add('Mapping'); n.l.new(c.outputs['UV'], mp.inputs[0]); mp.inputs['Scale'].default_value = (1, uvh, 1); mp.inputs['Location'].default_value = (0, 1-uvh, 0); n.set(t.inputs[0], mp.outputs[0]); t.interpolation = 'Cubic'; n.p(Base_Color=(0,0,0,1), Roughness=.25, Emission_Color=t.outputs[0], Emission_Strength=es, Coat_Weight=.0)
    sw, sh = w*.925, h*.955; mesh('s', [(-sw/2,-.0142*w/.30,-sh/2),(sw/2,-.0142*w/.30,-sh/2),(sw/2,-.0142*w/.30,sh/2),(-sw/2,-.0142*w/.30,sh/2)], [(0,1,2,3)], n.m, e, False, uv=[(0,0),(1,0),(1,1),(0,1)])
    me = [o for o in e.children if o.name.startswith('s')][-1].data
    for l in me.loops: me.uv_layers[0].data[l.index].uv = ((0,0),(1,0),(1,1),(0,1))[l.vertex_index]   # face order may be flipped by recalc_face_normals
    return e, mp
def heart_mesh(col='#ff3b5c', th=.35):
    k = ('heart', col)
    if k in MESHC and MESHC[k].name in D().meshes: return MESHC[k]
    P = []
    for i in range(40): t = 2*PI*i/40; P.append((.0625*16*math.sin(t)**3, .0625*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))))
    o = prism('heart', P, -th/2, th/2, simple(col, .22, coat=.7, emit=col, es=.25, name='heart'), None, .16, seg=4, angle=60); C.view_layer.update(); ev = o.evaluated_get(C.evaluated_depsgraph_get()); me = D().meshes.new_from_object(ev); D().objects.remove(o); MESHC[k] = me; return me
def heart(loc, s=.03, parent=None, rot=(0,0,0), col='#ff3b5c'):
    o = link(D().objects.new('heart', heart_mesh(col)), parent); o.location = loc; o.scale = (s,)*3; o.rotation_euler = rot; return o
def cal_page(i, n=18):
    """wall-calendar sheet for month i of 18"""
    from PIL import Image, ImageDraw, ImageFont
    p = os.path.join(AS, 'labels', f'cal_{i:02d}.png')
    if not os.path.exists(p):
        W, H = 900, 1100; im = Image.new('RGB', (W, H), '#f7f3e8'); d = ImageDraw.Draw(im); F = lambda s, w=700: ImageFont.truetype(os.path.join(AS, 'fonts', f'Anek-{w}.ttf'), s); dv = lambda q: str(q).translate(str.maketrans('0123456789', '०१२३४५६७८९')); c = '#c0392b' if i < n else '#1d6b3a'
        d.rectangle([0, 0, W, 250], fill=c); d.text((W/2, 128), 'महिना', font=F(120), fill='#ffffff', anchor='mm'); d.text((W/2, 470), dv(i), font=F(400), fill='#1c1d20', anchor='mm')
        for r in range(4):
            for q in range(7): d.text((105+q*115, 755+r*82), dv(r*7+q+1), font=F(50, 500), fill='#c0392b' if q == 6 else '#6b675d', anchor='mm')
        im.save(p)
    return p
def hold(arm, box_, L=(.0,0,0), R=(0,0,0)):
    """arms reach two targets (empties parented to the box): replaces the clip on both arms with IK"""
    for side, p in (('L', L), ('R', R)):
        t = empty('ik'+side, p, box_); b = arm.pose.bones[f'Bip01 {side} Forearm']
        for n in (f'Bip01 {side} UpperArm', f'Bip01 {side} Forearm'):
            for c in list(arm.pose.bones[n].constraints): arm.pose.bones[n].constraints.remove(c)
        c = b.constraints.new('IK'); c.target = t; c.chain_count = 2; c.use_stretch = False
def balance(parent=None):
    """brass beam scale; returns (beam, left pan, right pan). beam rotates around y; pans hang from its ends"""
    B = BRASS(); e = empty('bal', (0,0,0), parent); revolve('bs', [(.001,0),(.15,0),(.15,.018),(.12,.030),(.05,.045),(.022,.07),(.016,.10),(.016,.60),(.024,.61),(.024,.63),(.012,.65),(.001,.66)], B, e, 48, axis='Z')
    bm = empty('beam', (0,-.03,.62), e); prism('b', [(-.36,-.008),(-.36,.008),(-.10,.020),(0,.034),(.10,.020),(.36,.008),(.36,-.008),(.10,-.012),(0,-.018),(-.10,-.012)], -.006, .006, B, bm, .003); revolve('hb', [(.001,-.02),(.026,-.02),(.026,.02),(.001,.02)], B, bm, 28); P = []
    for s in (-1, 1):
        h = empty('hang', (s*.355,0,-.004), bm); revolve('pn', [(.001,-.335),(.08,-.333),(.135,-.315),(.150,-.298),(.146,-.298),(.13,-.310),(.08,-.327),(.001,-.329)], B, h, 48, axis='Z')
        for a in (.5, 2.6, 4.7): cyl('ch', (0,0,0), (.146*math.cos(a),.146*math.sin(a),-.300), .0022, B, h, 6, 0)
        P.append(h)
    return bm, P[0], P[1]

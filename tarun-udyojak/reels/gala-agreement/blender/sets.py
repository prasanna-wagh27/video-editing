"""Sets and props of the gala-agreement reel: the rented unit (raw / as cafe, inside and from the main road), agreement papers, water tank, mini cafe, paper bridge.
Builds on reels/bhau-kamavar/blender/sets.py (which uses boring-business and jcb-hisab)."""
import sys, os, importlib.util
_h = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('bksets', _h+'/../../bhau-kamavar/blender/sets.py'); BK = importlib.util.module_from_spec(_s); sys.modules['bksets'] = BK; _s.loader.exec_module(BK)
from bksets import *
BB = BK.BB; HERE = _h; UI = os.path.join(HERE, '../ui'); W2, YB, YF, HT = 2.5, 3.0, -2.2, 3.3      # half width, back wall, shop front, ceiling height
# ------------------------------------------------------------------ materials
def checker(a='#e9dfca', b='#b4573c', s=2.2):
    def f():
        n = N('chk'); v = n.coord('Object'); c = n.add('TexChecker'); n.set(c.inputs['Vector'], v); c.inputs['Scale'].default_value = s; c.inputs['Color1'].default_value = srgb(a); c.inputs['Color2'].default_value = srgb(b)
        q = n.mix(n.math('MULTIPLY', n.noise(9, 5, .6, v), .22), c.outputs[0], (.03,.02,.015,1)); n.p(Base_Color=q, Roughness=.24, Coat_Weight=.2); return n.m
    return mat(('chk', a, b, s), f)
def tiles(col='#2c6a55', col2='#235846', mortar='#c9c4b2', sc=1.0):
    """glazed wall tiles, laid in brick bond"""
    def f():
        n = N('tiles'); v = n.coord('Object', 1.0, (PI/2,0,0)); b = n.add('TexBrick'); n.set(b.inputs['Vector'], v); b.inputs['Scale'].default_value = 4.0*sc; b.inputs['Color1'].default_value = srgb(col); b.inputs['Color2'].default_value = srgb(col2); b.inputs['Mortar'].default_value = srgb(mortar); b.inputs['Mortar Size'].default_value = .010
        n.p(Base_Color=b.outputs[0], Roughness=n.math('ADD', .16, n.math('MULTIPLY', b.outputs[1], .6)), Coat_Weight=.4); n.bump(n.math('SUBTRACT', 1.0, b.outputs[1]), .5, .008); return n.m
    return mat(('tiles', col, col2, sc), f)
RAWW = lambda: PLAS('#a39c90', .6)
# ------------------------------------------------------------------ the unit, raw
def shell(raw=True, y0=-6.2, ceil=True):
    """walls, floor and ceiling of the empty unit"""
    Wm = RAWW(); D_ = YB-y0; yc = (YB+y0)/2; box('fl0', (2*W2,D_,.10), (0,yc,-.05), textured('stone-color.jpg', None, .30, .8, '#8f8a80', .85, 'FLAT', vary=.4), None, 0); box('bw0', (2*W2+.3,.15,HT+.1), (0,YB+.075,HT/2), Wm, None, 0)
    for s in (-1, 1): box('sw0', (.15,D_,HT+.1), (s*(W2+.075),yc,HT/2), Wm, None, 0)
    if ceil: box('cl0', (2*W2+.3,D_,.1), (0,yc,HT+.05), simple('#5f5a53', .95, name='rawceil'), None, 0); [box('bm0', (2*W2,.18,.20), (0,y,HT-.10), simple('#6f6a62', .95, name='rawbeam'), None, .005) for y in (-1.6,.9)]
# ------------------------------------------------------------------ the 12 lakh interior; every group is one empty, so it can be dropped in
def machine(e, x, y, z):
    S, K = STEEL(), BLK(); box('m1', (.72,.42,.11), (x,y,z+.055), S, e, .02); box('m2', (.72,.22,.28), (x,y+.10,z+.22), S, e, .02); box('m3', (.76,.44,.13), (x,y,z+.41), simple('#c9952f', .25, .6, coat=.6, name='mgold'), e, .03)
    for q in (-.18,.18): cyl('g', (x+q,y-.12,z+.24), (x+q,y-.12,z+.35), .032, S, e, 18); tube('pf', [(x+q,y-.12,z+.24),(x+q,y-.26,z+.235),(x+q,y-.35,z+.225)], .013, K, e, 3); cup((x+q,y-.12,z+.112), e, .75)
    for i in range(5): cup((x-.24+i*.12,y,z+.476), e, .8)
def interior(sign='माझा कॅफे', scol='#ffb347', lamps=1.0, sales=0, es=4.6, y0=-6.2, tables=True, key_lights=True, ceil=True):
    """finished cafe on top of shell(); returns dict of empties / lights"""
    G = {}; Wm = PLAS('#e3b988'); D_ = YB-y0; yc = (YB+y0)/2
    G['floor'] = []
    n = 9
    for i in range(n): e = empty('fs', (0,YB-(i+.5)*D_/n,0)); m = checker(); o = box('ft', (2*W2-.01,D_/n,.012), (0,0,.006), m, e, 0); G['floor'].append(e)
    e = G['tile'] = empty('tile', (0,YB-.012,0)); box('tw', (2*W2-.01,.024,HT-.01), (0,0,HT/2), tiles(), e, 0)
    G['sides'] = []
    for s in (-1, 1): e = empty('side', (s*(W2-.012),yc,0)); box('sp', (.024,D_,HT-1.05), (0,0,1.05+(HT-1.05)/2), Wm, e, 0); box('sd', (.04,D_,1.05), (0,0,.525), simple('#234f43', .5, name='dado2'), e, 0); box('sr', (.06,D_,.05), (0,0,1.06), WOOD('#8a5733', 1.5), e, .004); G['sides'].append(e)
    if ceil:
        e = G['ceil'] = empty('ceil', (0,yc,HT)); box('c', (2*W2-.01,D_,.02), (0,0,-.212), simple('#332a25', .9, name='dkceil'), e, 0); [box('sl', (2*W2-.02,.07,.07), (0,-D_/2+.25+i*.42,-.255), WOOD('#a9713f', 1.5), e, .004) for i in range(int(D_/.42))]
    e = G['counter'] = empty('cnt', (.35,1.45,0)); wd = 3.5; box('c', (wd,.66,1.0), (0,0,.50), simple('#1f3a33', .5, name='cntb'), e, .01); [box('sl', (.052,.03,.90), (-wd/2+.045+i*.0775,-.345,.51), WOOD('#c08a55', 1.5), e, .006) for i in range(45)]; box('ct', (wd+.14,.78,.05), (0,-.02,1.025), STONE('#f3eee6', 1.0, .16), e, .008)
    e = G['machine'] = empty('mach', (1.12,1.50,1.05)); machine(e, 0, 0, 0)
    e = G['case'] = empty('case', (-.72,1.44,1.05)); box('g', (.80,.46,.34), (0,0,.17), glass('#dfeaea', .22), e, .006); box('t', (.82,.48,.025), (0,0,.352), BRASS(), e, .004)
    for i in range(6): revolve('ck', [(.001,0),(.05,0),(.055,.05),(.001,.065)], simple(('#d9a066','#5b2d18','#e9c9b0')[i % 3], .7, name='ck%d' % (i % 3)), e, 20, (-.27+(i % 3)*.27,-.10+(i//3)*.2,.006), axis='Z')
    r = np.random.default_rng(2); G['shelves'] = []
    for z in (1.62,2.02):
        e = empty('shf', (.85,YB-.17,z)); box('s', (2.5,.24,.04), (0,0,0), WOOD('#b98350', 2), e, .005); [box('br', (.02,.20,.10), (x,.0,-.06), BRASS(), e, .003) for x in (-1.0,1.0)]; G['shelves'].append(e)
        for i in range(12):
            x = -1.13+i*.205; q = int(r.integers(3)); c = int(r.integers(3))
            if q == 0: cup((x,0,.02), e, 1.1, '#e9e2d3')
            else: revolve('bt', [(.001,0),(.034,0),(.034,.15),(.012,.20),(.012,.25),(.001,.25)], simple(('#6b3a1c','#d8c7a0','#c9a060')[c], .2, coat=.4, name='btm%d' % c), e, 16, (x,0,.02), axis='Z')
    e = G['menu'] = empty('menu', (-1.62,YB-.05,1.98), None, (PI/2,0,0)); box('mb', (1.10,1.10,.03), (0,0,0), simple('#15191a', .8), e, .005); label('मेनू', .15, (0,.36,.017), (0,0,0), '#ffd27a', e); [label(s, .105, (0,.14-i*.19,.017), (0,0,0), '#f1ede2', e, 'Anek-500.ttf') for i, s in enumerate(('फिल्टर कॉफी','कोल्ड कॉफी','मसाला चहा','सँडविच'))]
    e = G['sign'] = empty('sign', (.85,YB-.06,2.64)); G['neon'] = BB.neon(sign, .46, (0,0,0), (PI/2,0,0), scol, e, es)
    G['lamps'] = []
    for x, y in ((-1.55,-.35),(1.6,-.35),(-.75,.55),(1.95,.95)): l = BB.pendant((x,y,2.22), HT-.2, lamps, e_=30) if lamps else BB.pendant((x,y,2.22), HT-.2, 0); G['lamps'].append(l)
    G['tables'] = []; G['chairs'] = []
    if tables:
        for x, y in ((-1.45,-.30),(1.55,-.35)): e = empty('tb', (x,y,0)); BB.round_table((0,0,.012), e, .33); cup((.10,-.06,.762), e, 1.1); G['tables'].append(e)
        for x, y, q in ((-2.02,-.25,1.45),(-.92,-.42,-1.75),(1.02,-.25,1.75),(2.08,-.45,-1.45)): e = empty('chh', (x,y,.012), None, (0,0,q)); chair((0,0,0), 0, e, '#23262a'); G['chairs'].append(e)
    BB.plant((-2.12,2.35,.012), 1.25, None, '#c9603f'); BB.plant((2.15,-1.35,.012), .95, None, '#e8dcc0')
    # framed prints on the left wall, seen at a slant
    for i, (y, c, s) in enumerate(((.9,'#c9603f','कॉफी'),(-.2,'#d9a441','गप्पा'),(-1.3,'#2c6a55','मित्र'))): e = empty('pr', (-W2+.045,y,1.85), None, (PI/2,0,PI/2)); box('f', (.50,.62,.02), (0,0,0), WOOD('#5b3520', 3, .35), e, .004); box('p', (.44,.56,.022), (0,0,.001), simple(c, .6, name='print'+c), e, 0); label(s, .11, (0,0,.014), (0,0,0), '#fff6e2', e)
    if key_lights: light('AREA', (0,-1.4,HT-.32), 170*max(.25, lamps), '#ffe7cd', 2.2, (0,.7,.6)); light('AREA', (1.5,-4.4,2.5), 120*max(.3, lamps), '#fff0de', 1.8, (0,-.2,1.1))
    return G
def seated(who, x, y, rot, start, off=0, clip='m_sit_chair_idle_neutral_01'):
    """on a cafe chair at (x, y) facing rot"""
    R = Matrix.Rotation(rot, 3, 'Z')@Vector((0,-.10,0)); return P(who, clip, (x+R.x, y+R.y, -.005), rot, start, off)
def tray(e, a, rot, start, n=3):
    """round tray with cups in both hands"""
    cr, B = grip(e, a, rot, start, (0,-.36,1.06), (.30,.24,.02), .012, .02, .01); revolve('tr', [(.001,0),(.17,0),(.185,.022),(.178,.022),(.165,.006),(.001,.006)], simple('#8a5733', .35, coat=.3, name='tray'), cr, 40, B, axis='Z')
    for i in range(n): cup((B[0]+.08*math.cos(i*2.1), B[1]+.08*math.sin(i*2.1), B[2]+.007), cr, 1.05)
    return cr
# ------------------------------------------------------------------ main road
NEIGH = [('मेडिकल स्टोअर','#1f6b4a','#c9bfa9'),('मोबाईल शॉपी','#1f4d8c','#c7a68a'),('कपड्यांचं दुकान','#8a2f5c','#b7bfae'),('स्टेशनरी','#b5651d','#c9b48f')]
def road(neigh=True, lit=.6):
    plane('pv', -40, 40, -5.4, YF+.1, -.10, textured('paving-color.jpg', 'paving-normal.jpg', .42, .7, '#b9aa94', .7, 'FLAT', 1.0)); box('kb', (80,.18,.14), (0,-5.46,-.15), STONE('#c9c4b8'), None, .01); plane('rd', -60, 60, -40, -5.5, -.21, textured('stone-color.jpg', 'stone-normal.jpg', .5, .8, '#4f4d4b', .95, 'FLAT', .5)); [plane('ln', -40+i*4, -38+i*4, -9.3, -9.16, -.205, simple('#e8e3d4', .8, name='lane')) for i in range(20)]; plane('gr', -80, 80, -60, 60, -.24, PLAS('#a89a80'))
    if neigh:
        for i, (x, w) in enumerate(((-5.55,5.2),(5.55,5.2),(-10.8,5.2),(10.8,5.2))):
            s, c, wl = NEIGH[i]; h = (7.4,8.3,9.0,7.0)[i]; box('nb', (w,5,h), (x,YF+2.55,h/2-.1), PLAS(wl), None, .02); box('nsb', (w-.5,.14,.72), (x,YF-.02,3.42), simple(c, .5, coat=.2, name='nsb'+c), None, .01); label(s, .40, (x,YF-.10,3.42), (PI/2,0,0), '#fff6e2')
            op = i < 2; box('nin', (w-1.0,.05,2.75), (x,YF+.04,1.38), emis('#ffdca8', .55*lit) if op else corr('#8c9296', 6, axis='Z'), None, 0)
            if op:   # shelves of goods in front of the glow
                for z in (.55,1.10,1.65,2.20): box('nsh', (w-1.05,.20,.03), (x,YF-.02,z), WOOD('#7a5233', 1.4), None, 0)
                r = np.random.default_rng(i+5)
                for z in (.565,1.115,1.665): [setattr(link(D().objects.new('gd', good_mesh(('jar','pack','box','tin')[int(r.integers(4))], GOODS[int(r.integers(8))]))), 'location', (x-w/2+.75+q*.33, YF-.03, z)) for q in range(int((w-1.3)/.33))]
            for q in range(2):
                for f in range(int(h//2.7)-1): box('nw', (1.1,.06,1.2), (x-1.2+q*2.4,YF+.03,4.9+f*2.4), emis('#ffcf8c', .7*lit) if (q+f+i) % 2 and lit > .5 else simple('#22303f', .12, coat=1), None, 0); box('nwf', (1.3,.14,.08), (x-1.2+q*2.4,YF-.0,4.24+f*2.4), PLAS('#d8cdb8'), None, .01)
def facade(state='cafe', sign='माझा कॅफे', scol='#ffb347', open_=.35, lit=1.0, es=4.2, doors=True, board=True, win=True):
    """front of the unit at y=YF. state raw: rolling shutter; cafe: glass front, awning, neon. returns dict"""
    G = {}; W = PLAS('#c9b79c'); y = YF; up = 3.55
    for s in (-1, 1): box('pi', (.34,.44,HT+.2), (s*(W2+.10),y+.05,HT/2), PLAS('#b9a486'), None, .01)
    box('top', (2*W2+.54,.42,.95), (0,y+.05,HT+.50), PLAS('#b9a486'), None, .01); box('upw', (2*W2+.54,5.2,up), (0,y+2.55,HT+.95+up/2), W, None, .02); box('chj', (2*W2+.9,.75,.09), (0,y-.28,HT+.98), PLAS('#a8977d'), None, .01)
    for x in (-1.45,0,1.45): box('uw', (1.0,.06,1.3), (x,y-.06,HT+2.35), emis('#ffcf8c', .8*lit) if x == 0 and lit > .5 and win else simple('#22303f', .12, coat=1), None, 0); [box('uf', (.05,.10,1.4), (x+q,y-.08,HT+2.35), simple('#e9e2d0', .5, name='wfr2'), None, .004) for q in (-.52,0,.52)]; box('us', (1.2,.24,.07), (x,y-.14,HT+1.66), W, None, .01)
    box('stp', (2*W2-.2,.50,.10), (0,y-.22,-.05), STONE('#a49d92'), None, .01)
    if state == 'raw':
        h = HT*(1-open_); g = G['shutter'] = empty('shut', (0,y+.14,HT-h)); box('sh', (2*W2-.12,.05,HT), (0,0,HT/2), corr('#8f979c', 7, axis='Z', rust=.6), g, 0); box('shb', (2*W2-.12,.07,.09), (0,0,0), STEEL(), g, .005); box('hdl', (.20,.05,.03), (0,-.05,.12), STEEL(), g, .005)
        if board: e = G['board'] = empty('bd', (0,y-.20,HT+.50), None, (PI/2,0,0)); box('b', (3.5,.82,.04), (0,0,0), simple('#f4d35e', .6, name='letb'), e, .01); label('गाळा भाड्याने देणे आहे', .36, (0,.02,.023), (0,0,0), '#a8281f', e)
    else:
        K = BLK(); g = G['front'] = empty('front', (0,y,0)); box('fs', (2*W2+.1,.16,.86), (0,-.20,HT+.50), simple('#1f3a33', .5, coat=.2, name='fas2'), g, .015); G['neon'] = BB.neon(sign, .58, (0,-.30,HT+.50), (PI/2,0,0), scol, g, es) if lit > .05 else label(sign, .58, (0,-.30,HT+.50), (PI/2,0,0), '#5a5548', g)
        for x in (-W2+.06,-.62,.62,W2-.06): box('fv', (.07,.08,HT-.55), (x,0,(HT-.55)/2), K, g, .006)
        for z in (HT-.55,): box('fh', (2*W2-.1,.08,.08), (0,0,z), K, g, .006)
        for s in (-1, 1): box('gl', (W2-.75,.012,HT-.62), (s*(W2+.56)/2,0,(HT-.6)/2), glass('#dfe9ea', .14), g, 0); box('lw', (W2-.75,.05,.30), (s*(W2+.56)/2,-.01,.15), WOOD('#6b4226', 2), g, .004)
        if doors:
            d = G['door'] = empty('door', (-.58,0,0), g); box('dg', (1.14,.012,2.6), (.58,0,1.33), glass('#dfe9ea', .12), d, 0); [box('df', a, b, K, d, .004) for a, b in (((.06,.05,2.66),(.03,0,1.34)),((.06,.05,2.66),(1.13,0,1.34)),((1.14,.05,.06),(.58,0,2.66)),((1.14,.05,.10),(.58,0,.06)))]; cyl('dh', (1.02,-.05,.95), (1.02,-.05,1.45), .014, BRASS(), d, 12)
        n = 14   # striped awning
        for i in range(n): box('aw', ((2*W2)/n,.95,.02), (-W2+(i+.5)*2*W2/n,-.55,HT-.23), simple('#c9603f' if i % 2 else '#f6eeda', .75, name='awn%d' % (i % 2)), g, .002, rot=(.38,0,0)); box('av', ((2*W2)/n,.015,.17), (-W2+(i+.5)*2*W2/n,-1.0,HT-.48), simple('#c9603f' if i % 2 else '#f6eeda', .75, name='awn%d' % (i % 2)), g, .002)
        BB.plant((-W2-.05,y-.62,-.10), .9, None, '#c9603f'); BB.plant((W2+.05,y-.62,-.10), .9, None, '#c9603f')
    return G
# ------------------------------------------------------------------ papers
BLUE = '#1d4f86'
def deal(kind='short'):
    """rent agreement sheet. short: 11 months, open questions left blank; full: terms filled in; plain: no terms"""
    p = os.path.join(LAB, f'deal2_{kind}.png')
    if os.path.exists(p): return p
    Wp, Hp = 1240, 1650; im = Image.new('RGB', (Wp, Hp), '#f7f3e7'); d = ImageDraw.Draw(im); hc = BLUE if kind != 'full' else '#1f6b4a'; d.rectangle([40, 40, Wp-41, Hp-41], outline=hc, width=5); d.rectangle([54, 54, Wp-55, 265], fill=hc); d.text((Wp/2, 165), 'भाडे करार', font=Ft(125, 700), fill='#ffffff', anchor='mm')
    rows = {'short': [('कालावधी', '११ महिने'), ('किती वर्षं राहणार?', None), ('भाडं किती वाढणार?', None)], 'full': [('कालावधी', '३ ते ५ वर्षं'), ('भाडं किती वाढणार', 'ठरलेलं'), ('खाली करण्याची नोटीस', 'ठरलेली')], 'plain': [('कालावधी', '११ महिने')]}[kind]; y = 400
    for l, v in rows:
        d.text((110, y), l, font=Ft(72, 600), fill='#4b4a45', anchor='lm')
        if v: d.text((Wp-110, y), v, font=Ft(84, 700), fill='#16181a' if kind != 'full' else '#1f6b4a', anchor='rm')
        else: [d.line([x, y+34, x+22, y+34], fill='#a8281f', width=6) for x in range(780, Wp-120, 40)]
        d.line([110, y+78, Wp-110, y+78], fill='#c9c3b0', width=3); y += 172
    r = np.random.default_rng(3)
    while y < 1240: d.rounded_rectangle([110, y, 110+int(r.uniform(640, 1000)), y+15], 7, fill='#d3cdbb'); y += 46
    for x, s in ((120, 'मालक'), (760, 'भाडेकरू')): d.line([x, 1450, x+360, 1450], fill='#4b4a45', width=4); d.text((x+180, 1505), s, font=Ft(60, 500), fill='#4b4a45', anchor='mm')
    im.save(p); return p
PW, PH = .46, .612
def sheet(kind, loc, rot=0):
    e = empty('sheet', loc, None, (0,0,rot)); card(deal(kind), PW, PH, (0,0,.003), (0,0,0), e, rough=.8); box('sb', (PW,PH,.002), (0,0,.0015), simple('#efe9da', .9, name='pstack'), e, 0); return e
def signature(parent, x, y, seed=0, col='#143f9c', s=1.0):
    """pen stroke that can be drawn on; returns (curve object, points in parent space)"""
    r = np.random.default_rng(seed); t = np.linspace(0, 1, 26); X = (t-.5)*.115*s+.010*np.sin(t*19+seed); Y = .017*s*np.sin(t*23+seed*1.7)*(1-.55*t)+.006*np.sin(t*7); X = np.append(X, [.062*s,-.045*s,.058*s]); Y = np.append(Y, [-.004,-.016*s,-.019*s]); pts = [(x+a, y+b, .0040) for a, b in zip(X, Y)]
    o = tube('sig', pts, .0013, simple(col, .3, name='ink'+col), parent, 1); o.data.bevel_factor_mapping_end = 'SPLINE'; return o, pts
def draw(o, f0, f1):
    for f, v in ((f0-1, 0), (f0, 0), (f1, 1)): o.data.bevel_factor_end = v; o.data.keyframe_insert('bevel_factor_end', frame=f)
    for fc in fcurves(o.data): [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
def pen(parent=None):
    """ball pen, tip at the origin, leaning back to the right"""
    e = empty('pen', (0,0,0), parent, (-.42,.62,0)); B = simple('#16387f', .22, coat=.6, name='penb2'); revolve('p', [(.0004,0),(.0022,.010),(.0062,.030),(.0068,.034),(.0068,.140),(.0060,.146),(.001,.148)], B, e, 20, axis='Z', angle=40); revolve('pg', [(.0070,.036),(.0072,.040),(.0072,.050),(.0070,.054)], BRASS(), e, 20, axis='Z'); box('cl', (.004,.003,.045), (0,-.0085,.120), BRASS(), e, .001); return e
def stamper(parent=None):
    st = empty('st', (0,0,.4), parent); revolve('sb', [(.001,0),(.056,0),(.056,.018),(.020,.030),(.013,.07),(.027,.098),(.023,.12),(.001,.125)], WOOD('#b5702f', 6, .35), st, 36, axis='Z'); return st
def rowkeys(loc=(0,0,0), rot=0, tag='गाळा', parent=None):
    """bunch of keys with a tag"""
    e = empty('keys', loc, parent, (0,0,rot)); B = BRASS(); tube('rg', [(.022*math.cos(a),.022*math.sin(a),.004) for a in np.linspace(0, 2*PI, 14)[:-1]], .0016, STEEL(), e, 3, True, True)
    for q in (-.5, .15): k = empty('k', (0,0,.004), e, (0,0,q-PI/2)); cyl('s', (.022,0,0), (.085,0,0), .0032, B, k, 10); revolve('h', [(.001,-.002),(.015,-.002),(.015,.002),(.001,.002)], B, k, 24, (.018,0,0), axis='Z'); [box('t', (.006,.010,.003), (.066+i*.010,.006,0), B, k, .0005) for i in range(2)]
    label(tag, .034, (.052,.040,.006), (0,0,.35), '#ffffff', e, bg='#a8281f', pad=(.4,.16)); return e
# ------------------------------------------------------------------ table-top builds
def tank(w=.70, d=.34, h=.46, fill=.36):
    """glass tank with water; returns (empty, water surface object)"""
    e = empty('tank', (0,0,0)); g = glass('#e6f1f1', .30); K = BLK()
    for a, b in (((w,.008,h),(0,-d/2,h/2)),((w,.008,h),(0,d/2,h/2)),((.008,d,h),(-w/2,0,h/2)),((.008,d,h),(w/2,0,h/2))): box('tg', a, b, g, e, .001)
    box('tb', (w+.02,d+.02,.02), (0,0,.0), K, e, .004); [box('tr', a, b, K, e, .003) for a, b in (((w+.02,.014,.016),(0,-d/2,h)),((w+.02,.014,.016),(0,d/2,h)),((.014,d+.02,.016),(-w/2,0,h)),((.014,d+.02,.016),(w/2,0,h)))]
    def f():
        n = N('water'); n.n.remove(n.b); t = n.add('BsdfTransparent'); t.inputs[0].default_value = srgb('#a9dde2'); gl = n.add('BsdfGlossy'); gl.inputs['Roughness'].default_value = .03; lw = n.add('LayerWeight'); lw.inputs[0].default_value = .45; m = n.add('MixShader'); n.set(m.inputs[0], n.math('ADD', n.math('MULTIPLY', n.math('POWER', lw.outputs['Facing'], 3.0), .7), .05, True)); n.l.new(t.outputs[0], m.inputs[1]); n.l.new(gl.outputs[0], m.inputs[2]); n.l.new(m.outputs[0], n.out.inputs[0]); return n.m
    wm = mat('watermat', f); W_, D_ = w-.012, d-.012; mesh('wv', [(sx*W_/2,sy*D_/2,z) for z in (.012,fill) for sx, sy in ((-1,-1),(1,-1),(1,1),(-1,1))], [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], wm, e, False)
    nx, ny = 84, 40; V = [(-W_/2+W_*i/nx, -D_/2+D_*j/ny, 0) for j in range(ny+1) for i in range(nx+1)]; Fc = [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; s = mesh('ws', V, Fc, wm, e, True, loc=(0,0,fill)); return e, s
def ripple(s, f, x, y, h=.011):
    m = s.modifiers.new('w', 'WAVE'); m.start_position_x = x; m.start_position_y = y; m.height = h; m.width = .05; m.narrowness = 26; m.speed = .012; m.time_offset = f; m.lifetime = 0; m.damping_time = 40; m.falloff_radius = .5; m.use_normal = False
def minicafe(loc, rot=0, s=1.0, sign='कॅफे', parent=None, scol='#ffd27a'):
    """table-top model of the cafe"""
    e = empty('mini', loc, parent, (0,0,rot)); e.scale = (s,)*3; W = simple('#d9c3a0', .6, name='mcw'); G = simple('#1f3a33', .5, coat=.3, name='mcg'); K = BLK(); box('ba', (.40,.30,.012), (0,-.01,.006), STONE('#b9b2a5', 3, .5), e, .003); box('b', (.34,.22,.25), (0,.02,.137), W, e, .006); box('rf', (.36,.24,.016), (0,.02,.268), PLAS('#a8977d', 2), e, .003)
    box('in', (.29,.006,.135), (0,-.0915,.082), emis('#ffd9a0', 1.7), e, 0); box('co', (.20,.012,.050), (0,-.096,.040), WOOD('#8a5733', 8), e, .002); [cyl('pl', (x,-.098,.15), (x,-.098,.125), .010, K, e, 12) for x in (-.08,0,.08)]
    for x in (-.146,-.04,.04,.146): box('fv', (.007,.010,.142), (x,-.102,.083), K, e, .001)
    box('gl', (.29,.003,.135), (0,-.103,.082), glass('#dfe9ea', .16), e, 0); box('sg', (.345,.020,.062), (0,-.100,.222), G, e, .004); label(sign, .052, (0,-.1115,.222), (PI/2,0,0), scol, e, emit=1.2)
    for i in range(8): box('aw', (.345/8,.075,.005), (-.1725+(i+.5)*.345/8,-.138,.166), simple('#c9603f' if i % 2 else '#f6eeda', .7, name='awn%d' % (i % 2)), e, .001, rot=(.42,0,0))
    for x in (-.17,.17): revolve('pt', [(.001,0),(.012,0),(.016,.024),(.001,.024)], simple('#c9603f', .6, name='mpot'), e, 16, (x,-.135,.012), axis='Z'); _orb = BB._orb((0,0,0), .020, '#3f7a45', .15); _orb.parent = e; _orb.location = (x,-.135,.050)
    return e
def plate(s, loc, col, w=None, size=.052, parent=None, rot=0):
    """standing name plate on a wood foot"""
    e = empty('plate', loc, parent, (0,0,rot)); o = label(s, size, (0,0,size*.95), (PI/2-.18,0,0), '#ffffff', e, bg=col, pad=(.55,.20)); w = o.dimensions.x; box('ft', (max(.08, w*.8),.035,.016), (0,.006,.008), WOOD('#6b4226', 6), e, .003); return e
def paper_bridge(L=.62, w=.34, z=.20, mid=0, n=40):
    """sheet of the 11-month deal lying across two blocks; shape key 'sag' lets it give way. returns (object, depth function)"""
    sg = lambda x: math.exp(-(x/.155)**2); V, Fc, uv = [], [], []
    for j in (0, 1):
        for i in range(n+1): V.append((-L/2+L*i/n, -w/2+w*j, z))
    for i in range(n): Fc.append((i, i+1, n+1+i+1, n+1+i)); uv += [(1,i/n),(1,(i+1)/n),(0,(i+1)/n),(0,i/n)]
    t = card(deal('plain'), .01, .01, (0,0,-9)); m = t.data.materials[0]; o = mesh('pb', V, Fc, m, None, True, uv=uv); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='sag')
    for i, v in enumerate(o.data.vertices): k.data[i].co = (v.co.x*(1-.10*sg(v.co.x)), v.co.y, v.co.z-.115*sg(v.co.x))
    return o, k

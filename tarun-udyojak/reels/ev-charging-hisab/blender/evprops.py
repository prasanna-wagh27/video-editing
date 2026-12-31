"""EV reel: 60 kW DC charger with CCS2 guns, EV cars with green plates, station with steel canopy, highway, transformer, meter. metres.
station layout: charger row at y = 0 facing -y, bays run to y = -5.4, highway behind along x at y = 15..31"""
from props2 import *
import cars
from evcar import ev, PORT, drivev
env.note_tex = lambda: os.path.join(env.AS, 'tex', 'note.png')
_note500 = env.__dict__.get('_n5')
GRN, DGRN, TEAL = '#17a35a', '#0d5e3a', '#0f7f86'
# ------------------------------------------------------------------ materials
def coatm(col, rough=.32, dirt=.35, name='pwd', coat=.25):
    """powder-coated sheet steel: orange-peel, dust low down, rain runs"""
    def f():
        n = N(name); o = n.coord('Object'); s = n.add('SeparateXYZ'); n.l.new(o, s.inputs[0]); low = n.ramp(n.math('ADD', s.outputs[2], n.math('MULTIPLY', n.noise(3, 6, .7), .5)), .25, .85, (1,1,1,1), (0,0,0,1)); st = n.ramp(n.noise(1, 5, .65, n.coord('Object', (9,9,.5))), .54, .74); g = n.math('MULTIPLY', n.math('MAXIMUM', n.math('MULTIPLY', st, .5), low), dirt)
        n.p(Base_Color=n.mix(g, srgb(col), srgb('#7d6e5a')), Roughness=n.math('ADD', rough, n.math('ADD', n.math('MULTIPLY', g, .45), n.math('MULTIPLY', n.noise(14, 5, .7), .12))), Coat_Weight=coat, Coat_Roughness=.18); n.bump(n.noise(420, 2), .06, .0006); return n.m
    return pmat(('coat', col, rough, dirt), f)
def blackgl(): return simple('#07090b', .06, coat=1, spec=.7, name='bgl')
def plastic(c='#17191c', r=.48): return simple(c, r, bump=.15, name='pls'+c)
def galv(): return coatm('#aeb4b8', .45, .35, 'glv')
def screen(name, wh, draw, w, h, loc, parent=None, rot=(PI/2,0,0), es=1.5): return pic(paint(name, wh, draw), w, h, loc, rot, parent, es, .1)
# ------------------------------------------------------------------ CCS2 gun: mating face looks along -y, handle hangs back and down
def ccs(loc=(0,0,0), rot=(0,0,0), parent=None, s=1.0, acc=GRN):
    e = empty('ccs', loc, parent, rot); e.scale = (s,)*3; K = plastic('#141619', .42); G = plastic(acc, .4); M = simple('#c9a45a', .25, 1.0, name='pin')
    def ring(sx, sz, z0, n=36): return [(sx*math.copysign(abs(math.cos(t))**.75, math.cos(t)), z0+sz*math.copysign(abs(math.sin(t))**.75, math.sin(t))) for t in np.linspace(0, 2*PI, n, endpoint=False)]
    def tubey(secs, m, nm='cc'):
        n = len(secs[0][1]); V = [(x,y,z) for y, P_ in secs for x, z in P_]; Fc = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(len(secs)-1) for i in range(n)]+[tuple(range(n)), tuple(range((len(secs)-1)*n, len(secs)*n))]; return mesh(nm, V, Fc, m, e, True, angle=40)
    tubey([(-.055, ring(.030,.027,.012)), (.0, ring(.031,.028,.012))], K); tubey([(-.052, ring(.029,.017,-.036)), (.0, ring(.030,.018,-.036))], K)      # AC shape above, two DC pins below
    tubey([(.0, ring(.040,.052,-.010)), (.012, ring(.043,.055,-.010)), (.050, ring(.043,.054,-.009)), (.095, ring(.036,.042,-.006)), (.115, ring(.030,.034,-.008))], K)
    tubey([(.012, ring(.0445,.0565,-.010)), (.024, ring(.0445,.0565,-.010))], G)
    for x, z, r in ((-.012,.020,.0045),(.012,.020,.0045),(0,.010,.0045),(-.010,.0,.003),(.010,.0,.003),(-.013,-.036,.0075),(.013,-.036,.0075)): cyl('pn', (x,-.0575,z), (x,-.050,z), r, simple('#030303', .7, name='hole'), e, 16, 0); cyl('pm', (x,-.0580,z), (x,-.052,z), r*.55, M, e, 12, 0)
    H = [(0,.10,-.010),(0,.150,-.012),(0,.205,-.032),(0,.245,-.075)]; tube('hd', H, .0215, K, e, 5); tube('hg', [(0,.142,-.0125),(0,.205,-.0345),(0,.236,-.064)], .0232, simple('#2a2d31', .85, name='grip'), e, 5); box('bt', (.018,.034,.010), (0,.112,.024), G, e, .004); tube('cb', [(0,.240,-.066),(0,.262,-.108),(0,.268,-.150)], .0165, plastic('#0d0e10', .6), e, 4); return e
def cable(pts, r=.0165, parent=None): return tube('cab', pts, r, simple('#0e0f11', .5, name='cbl'), parent, 5)
# ------------------------------------------------------------------ the charger: .80 x .62 x 1.95 on a plinth, faces -y
def charger(loc=(0,0,0), rot=0, scr='ready', lit=1.0, out=(), plinth=True, parent=None, led='#2dff8a', brand=True, door=0.0, bakeit=True):
    """out = sides (-1, 1) whose gun is away. returns the empty; hose exits are at (side*.43, -.02, 1.62)"""
    e = empty('chg', loc, parent, (0,0,rot)); WT = coatm('#e9ebec'); DK = coatm('#23282d', .4, .25); GR = coatm(GRN, .3, .2); z0 = .16 if plinth else .0; W, Dp, H = .80, .62, 1.85
    if plinth: box('pl', (1.15,.95,.16), (0,0,.08), concrete('#c9c7c0', 1.6, 1.15), e, .012); [cyl('ab', (sx*.36,sy*.27,.16), (sx*.36,sy*.27,.185), .014, steel_(.3), e, 6, .001) for sx in (-1,1) for sy in (-1,1)]
    b = empty('cb', (0,0,z0), e); box('ft', (W-.04,Dp-.04,.09), (0,0,.045), DK, b, .004); prism('bd', rrect(W, H-.09, .055, 8), -Dp/2, Dp/2, WT, b, .010, (0,0,.09+(H-.09)/2), seg=3)
    prism('fc', rrect(W-.10, 1.30, .04, 8), -.012, .012, blackgl(), b, .004, (0,-Dp/2-.004,1.10), seg=2); prism('fr', rrect(W-.085, 1.315, .046, 8), -.010, .010, simple('#8f979d', .3, .9, name='frm'), b, .003, (0,-Dp/2+.0005,1.10), seg=2)
    box('gs', (W+.004,Dp+.004,.055), (0,0,.40), GR, b, .004); box('cap', (W+.05,Dp+.09,.045), (0,-.02,H+.012), DK, b, .012)
    for s in (-1, 1): box('led', (.010,.006,1.20), (s*(W/2-.078),-Dp/2-.018,1.10), quiet(emis(led, 5*lit)), b, .002)
    # vents on both sides and low front
    for s in (-1, 1): [box('lv', (.010,.40,.012), (s*(W/2+.001),.02,.62+.032*i), simple('#30353a', .5, name='vnt'), b, .002, rot=(0,s*.5,0)) for i in range(16)]; box('hl', (.03,.012,.16), (s*(W/2+.004),Dp/2-.10,1.15), simple('#22262a', .4, name='hnd'), b, .004)
    [box('lf', (.52,.010,.010), (0,-Dp/2-.003,.16+.028*i), simple('#30353a', .5, name='vnt'), b, .002, rot=(.5,0,0)) for i in range(7)]
    def sc(d, Fn, im):
        W_, H_ = 900, 1160; d.rounded_rectangle((0,0,W_-1,H_-1), 30, fill='#0a1620'); d.rectangle((0,0,W_,150), fill='#0f7a48'); d.text((W_/2,82), 'EV चार्जिंग', font=Fn(98), fill='#fff', anchor='mm')
        if scr == 'ready':
            d.ellipse((290,250,610,570), outline='#2dff8a', width=18); d.polygon([(470,290),(380,430),(445,430),(425,535),(525,385),(458,385)], fill='#2dff8a'); d.text((W_/2,690), 'तयार आहे', font=Fn(150), fill='#fff', anchor='mm'); d.text((W_/2,860), '६० kW · DC', font=Fn(120), fill='#8fd8ff', anchor='mm'); d.rounded_rectangle((110,970,790,1100), 40, fill='#17a35a'); d.text((W_/2,1042), 'गाडी जोडा', font=Fn(92), fill='#fff', anchor='mm')
        if scr == 'charge':
            d.rounded_rectangle((90,215,760,470), 34, outline='#d5e6ee', width=14); d.rectangle((772,295,800,390), fill='#d5e6ee'); d.rounded_rectangle((112,237,112+int(626*.62),448), 20, fill='#2dff8a'); d.text((430,350), '६२%', font=Fn(170), fill='#fff', anchor='mm')
            for y, a, b_ in ((590,'वेग','६० kW'),(740,'वीज','२४ युनिट'),(890,'दर','₹२०–२५')): d.text((90,y), a, font=Fn(96), fill='#8fb3c4', anchor='lm'); d.text((810,y), b_, font=Fn(122), fill='#fff', anchor='rm'); d.line((90,y+76,810,y+76), fill='#234050', width=4)
            d.rounded_rectangle((90,1000,810,1110), 40, fill='#0f7a48'); d.text((W_/2,1060), 'चार्जिंग सुरू', font=Fn(86), fill='#fff', anchor='mm')
        if scr == 'idle': d.text((W_/2,560), 'गाडी नाही', font=Fn(170), fill='#ff7a6a', anchor='mm'); d.text((W_/2,760), '० युनिट', font=Fn(140), fill='#fff', anchor='mm')
    screen('evs_'+scr, (900,1160), sc, .40, .515, (0,-Dp/2-.0185,1.38), b, es=1.9*lit)
    def kw(d, Fn, im): d.text((450,130), '६० kW', font=Fn(230), fill='#ffffff', anchor='mm'); d.text((450,300), 'DC फास्ट चार्जर', font=Fn(105), fill='#2dff8a', anchor='mm')
    brand and pic(paint('evkw', (900,380), kw), .40, .169, (0,-Dp/2-.0185,.60), (PI/2,0,0), b, .5*lit, .3)
    cyl('es', (.0,-Dp/2-.010,.93), (.0,-Dp/2-.030,.93), .030, simple('#e2b714', .4, name='esy'), b, 32, .002); cyl('er', (0,-Dp/2-.028,.93), (0,-Dp/2-.060,.93), .021, simple('#c21616', .3, coat=.6, name='esr'), b, 32, .006); box('rf', (.10,.006,.066), (.15,-Dp/2-.018,.93), simple('#1d2b36', .25, coat=1, name='rfid'), b, .003); box('pr', (.10,.006,.066), (-.15,-Dp/2-.018,.93), simple('#1d2b36', .25, coat=1, name='rfid'), b, .003)
    for s in (-1, 1):      # holster + hose on each side of the front
        q = empty('hs', (s*(W/2+.058),-.12,.98), b); box('hb', (.10,.15,.20), (0,0,0), DK, q, .018, seg=3); box('hh', (.074,.006,.12), (0,-.0745,0), blackgl(), q, .002); box('ga', (.11,.17,.07), (0,.02,.66), DK, q, .014, seg=3)
        if s not in out:
            ccs((0,-.120,.0), (0,0,PI), q, 1.12); cable([(0,-.420,-.155),(s*.03,-.43,-.45),(s*.10,-.36,-.76),(s*.16,-.20,-.70),(s*.12,-.09,-.10),(s*.03,-.06,.50),(0,-.05,.64)], parent=q)
    bakeit and bake(e); return e
def hang(p, s, end, floor=.03, parent=None, over=.0):
    """cable from the side gland of a charger at p (rot 0) to a gun whose tail is at end"""
    x, y, z = p; g = (x+s*.458, y-.14, z+.16+1.62); L = Vector(end); m = (Vector(g)+L)/2; cable([g, (g[0]+s*.04,g[1]-.10,1.10), (g[0]+s*.10,g[1]-.22,.30), (m[0],m[1],floor+.01), (L[0]-(L[0]-m[0])*.35,L[1]+.10,.10), (L[0],L[1]+.03,L[2]-.22), tuple(L)], parent=parent)
# ------------------------------------------------------------------ cars
# ------------------------------------------------------------------ ground marks, wheel stops, bays
def flat(x0, x1, y0, y1, z, m, nm='fl'): return mesh(nm, [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)], [(0,1,2,3)], m, None, False)
def wornp(c, dens=.55):
    def f(): n = N('wp'); o = n.coord('Object'); w_ = n.ramp(n.math('ADD', n.math('MULTIPLY', n.noise(1.6, 7, .72, o), .6), n.math('MULTIPLY', n.noise(24, 5, .7, o), .4)), .36, .56); n.p(Base_Color=n.mix(w_, srgb('#8b8a84'), srgb(c)), Roughness=.62); n.bump(n.noise(60, 4, .6, o), .25, .003); return n.m
    return pmat(('wrn', c), f)
def baymark(x, y0=-5.3, y1=-.75, w=2.7, green=True, icon=True, z=.012):
    WH_ = wornp('#eceae2'); green and flat(x-w/2+.05, x+w/2-.05, y0, y1, z, wornp('#178a50')); [flat(x+s*w/2-(.05 if s < 0 else .049), x+s*w/2+(.05 if s < 0 else -.001), y0, y1, z+.004+.001*(s > 0), WH_) for s in (-1, 1)]; flat(x-w/2, x+w/2, y1, y1+.10, z+.004, WH_)
    if icon:
        def ic(d, Fn, im): d.text((300,330), 'EV', font=Fn(430), fill='#f2f0e8', anchor='mm'); d.polygon([(340,520),(200,760),(290,760),(255,960),(420,680),(320,680),(400,520)], fill='#f2f0e8')
        pic(paint('evic', (600,1000), ic), 1.05, 1.75, (x,y0+1.35,z+.008), (0,0,0), None, 0, .7)
def wstop(x, y=-1.05): 
    a, b = simple('#d8b012', .55, bump=.2), simple('#1b1b1c', .6, bump=.2); [box('ws', (.30,.14,.11), (x-.75+.30*i,y,.055), a if i % 2 else b, None, .025) for i in range(6)]
def bol(x, y, h=.95): cyl('bo', (x,y,0), (x,y,h), .057, coatm('#e0b013', .4, .5), None, 24, .02); [cyl('br', (x,y,h*q), (x,y,h*q+.11), .0585, simple('#17181a', .5, name='blkb'), None, 24, 0) for q in (.35,.68)]
# ------------------------------------------------------------------ canopy shed: steel posts behind the chargers, tapered beams, roof sheet, lit fascia
def shed(x0=-4.6, x1=4.6, y0=-6.2, y1=1.6, h=3.7, lit=.6, txt='EV चार्जिंग स्टेशन', posts=(-3.0,3.0), lamps=True, sub=''):
    P_ = coatm('#d9dcdd', .4, .45); G = coatm(DGRN, .35, .25); n = int((x1-x0)/.18); cx = (x0+x1)/2
    for x in posts:
        box('pt', (.20,.20,h), (x,.95,h/2), P_, None, .008); box('bp', (.42,.42,.025), (x,.95,.03), galv(), None, .003); [cyl('bn', (x+sx*.15,.95+sy*.15,.04), (x+sx*.15,.95+sy*.15,.075), .013, steel_(.3), None, 6, 0) for sx in (-1,1) for sy in (-1,1)]
        prism('bm', [(y1-.1,h+.02),(y0+.15,h+.36),(y0+.15,h+.50),(y1-.1,h+.36)], x-.07, x+.07, P_, None, .006, rot=(0,0,PI/2)) if 0 else mesh('bm', [(x+sx*.07,y,z) for sx in (-1,1) for y, z in ((y1-.1,h-.05),(.95,h-.12),(y0+.15,h+.30),(y0+.15,h+.46),(y1-.1,h+.30))], [(0,1,2,3,4),(9,8,7,6,5),(0,5,6,1),(1,6,7,2),(2,7,8,3),(3,8,9,4),(4,9,5,0)], P_, None, False, .006)
    for i in range(7): t = i/6; y = y1-.2+(y0-y1+.5)*t; z = h+.33+.15*t; box('pu', (x1-x0-.1,.06,.09), (cx,y,z), galv(), None, .004)
    V = []; m = 4
    for j in range(m+1): t = j/m; [V.append((x0+(x1-x0)*i/(n*2), y1+(y0-y1)*t, h+.42+.16*t+(.018 if i % 4 < 2 else -.012))) for i in range(n*2+1)]
    k = n*2+1; mesh('rf', V, [(j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i) for j in range(m) for i in range(k-1)], pbrm('corrugated_iron', 3.0, '#c9d2d4', .8, .1, .002, .1, 1.3, .45), None, False)
    zf = h+.55; box('ff', (x1-x0+.10,.10,.62), (cx,y0-.03,zf), G, None, .012); [box('fs', (.10,y1-y0,.62), (x,(y0+y1)/2,zf), G, None, .012) for x in (x0,x1)]; box('fl', (x1-x0+.02,.03,.035), (cx,y0-.085,zf-.24), quiet(emis('#7dffb5', 4*lit)), None, .004)
    def fa(d, Fn, im): ox = 0 if sub else 480; d.polygon([(x+ox,y) for x, y in ((150,60),(70,215),(125,215),(100,340),(215,170),(150,170),(200,60))], fill='#2dff8a'); d.text((1130+ox,200), txt, font=Fn(255), fill='#ffffff', anchor='mm'); sub and d.text((2470,215), sub, font=Fn(110), fill='#bfeed4', anchor='mm')
    L = min(x1-x0-.2, 8.6); pic(paint('fas_'+hashlib.md5((txt+sub+'b').encode()).hexdigest()[:8], (2860,400), fa), L, L*400/2860*(1 if L < 4.4 else .95), (cx,y0-.088,zf+.05), (PI/2,0,0), None, .5+1.1*lit, .4)
    if lamps:
        for x in np.linspace(x0+1.2, x1-1.2, 3):
            for y in (-1.6,-4.4): box('tl', (1.15,.13,.05), (x,y,h+.24+(.95-y)*.02), quiet(emis('#f2f7ff', 7*lit+.2)), None, .01)
        lit > .3 and [area((x,-2.9,h+.05), 95*lit, '#eaf2ff', 2.2, (x,-2.9,0)) for x in (cx-2.2,cx+2.2)]
# ------------------------------------------------------------------ transformer on a two-pole structure (100 kVA), and wires
def insul(p, h=.24, r=.055, parent=None, c='#5b2c1c'): prof = [(.001,0),(r*.5,0)]+[q for i in range(5) for q in ((r*.45,h*(i+.15)/5),(r*(1-.07*i),h*(i+.45)/5),(r*.95*(1-.07*i),h*(i+.55)/5),(r*.45,h*(i+.75)/5))]+[(r*.3,h),(.001,h*1.02)]; return revolve('ins', prof, simple(c, .16, coat=.8, name='ins'), parent, 28, p, axis='Z', angle=60)
def trafo(loc=(0,0,0), rot=0, parent=None, s=1.0):
    """oil tank with radiator fins, conservator, bushings; stands on loc"""
    e = empty('tf', loc, parent, (0,0,rot)); e.scale = (s,)*3; G = coatm('#7d8a86', .42, .75); D_ = coatm('#5e6966', .5, .8); box('tk', (1.05,.56,.95), (0,0,.60), G, e, .02); box('ld', (1.14,.66,.035), (0,0,1.09), G, e, .006); [cyl('bl', (x,y*.305,1.10), (x,y*.305,1.128), .012, rustm(.2), e, 6, 0) for x in np.linspace(-.50,.50,9) for y in (-1,1)]
    for sy in (-1, 1): [box('fn', (.014,.24,.72), (-.44+.055*i,sy*.41,.60), D_, e, .004) for i in range(17)]; cyl('fh', (-.46,sy*.44,.95), (.46,sy*.44,.95), .025, G, e, 14); cyl('fh', (-.46,sy*.44,.25), (.46,sy*.44,.25), .025, G, e, 14)
    for sx in (-1, 1): box('ch', (.10,.70,.10), (sx*.36,0,.06), rustm(), e, .004)
    cyl('cn', (-.40,.22,1.42), (.40,.22,1.42), .115, G, e, 32, .015); [box('cs', (.05,.05,.24), (x,.22,1.20), G, e, .004) for x in (-.28,.28)]; tube('cp', [(.30,.22,1.31),(.30,.12,1.24),(.30,.05,1.11)], .016, G, e)
    for x in (-.34,0,.34): insul((x,-.14,1.105), .34, .062, e); cyl('ht', (x,-.14,1.44), (x,-.14,1.50), .012, simple('#b7793f', .3, 1, name='cu'), e, 12)
    for x in np.linspace(-.30,.30,4): insul((x,-.31,.92), .10, .03, e, '#d8d4c6')
    def pl(d, Fn, im): d.rectangle((0,0,600,440), fill='#e9c51c'); d.rectangle((12,12,588,428), outline='#a01414', width=12); d.text((300,130), 'धोका', font=Fn(170), fill='#a01414', anchor='mm'); d.text((300,310), '११,००० V', font=Fn(130), fill='#1a1a1a', anchor='mm')
    pic(paint('dhoka', (600,440), pl), .34, .25, (0,-.545,.62), (PI/2,0,0), e, 0, .5); bake(e); return e
def cpole(x, y, h=9.0, m=None): m = m or plaster('concrete_wall_006', 1.6, None, 1, 1.05, .6); return mesh('ep', [(x+sx*a,y+sy*b,z) for z, a, b in ((-.3,.15,.12),(h,.09,.08)) for sx, sy in ((-1,-1),(1,-1),(1,1),(-1,1))], [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)], m, None, False, .012)
def dp(x=0, y=0, h=9.0, gap=2.4, ztf=3.0):
    """DP structure: two poles, platform with the transformer, cross-arms, fuses, 11 kV line overhead"""
    R_ = rustm(); W_ = simple('#16181a', .5, name='wire')
    for s in (-1, 1): cpole(x+s*gap/2, y, h)
    for z, L in ((h-.3,3.2),(h-1.7,2.9),(ztf-.06,2.9),(ztf-.06,2.9)): [box('ca', (L,.07,.12), (x,y+sy*.17,z), galv(), None, .005) for sy in (-1,1)]
    [box('pf', (gap+.3,.09,.05), (x,y-.45+.18*i,ztf+.03), galv(), None, .003) for i in range(6)]; [tube('br', [(x+s*gap/2,y,ztf-1.0),(x+s*gap/2-s*.02,y-.5,ztf-.05)], .025, R_, None, 2, False) for s in (-1,1)]
    trafo((x,y,ztf+.05)); tops = []
    for i, dx in enumerate((-1.25,0,1.25)):
        insul((x+dx,y,h-.24), .28, .075); insul((x+dx*.62,y-.17,h-1.66), .24, .05); tube('jw', [(x+dx,y,h+.03),(x+dx*.9,y-.25,h-.7),(x+dx*.62,y-.17,h-1.40)], .008, W_, None, 1); tube('dw', [(x+dx*.62,y-.17,h-1.62),(x+dx*.45,y-.42,ztf+2.6),(x+(-.34,0,.34)[i],y-.14,ztf+1.56)], .008, W_, None, 1); tops.append((x+dx,y,h+.03))
    box('mb', (.55,.30,.75), (x-gap/2+.05,y-.32,1.45), coatm('#8f9a97', .45, .7), None, .012); cyl('mc', (x-gap/2+.05,y-.30,1.80), (x-gap/2+.05,y-.30,ztf+.2), .045, simple('#26282a', .6, name='pvc'), None, 14); return tops
def line3(A, B_, sag=.7): 
    for a, b in zip(A, B_): tube('ln', [tuple(Vector(a).lerp(Vector(b), t)-Vector((0,0,sag*4*t*(1-t)))) for t in np.linspace(0,1,9)], .011, simple('#16181a', .5, name='wire'), None, 1)
_TR = {}
def rtree(k, keep=1.0, seed=0):
    """scanned tree as one object, upright, metres; keep = part of the leaf cards that stays (far trees)"""
    q = (k, keep)
    if q in _TR: return _TR[q]
    lib = f'{real.CACHE}/tree_{k}_1.blend'
    if os.path.exists(lib):
        with D().libraries.load(lib) as (a, b): b.objects = [k+'_o']
        o = b.objects[0]; _TR[q] = o; return o
    for o in list(C.selected_objects): o.select_set(False)
    bpy.ops.import_scene.gltf(filepath=PH+k+'/'+k+'.gltf'); L = list(C.selected_objects); C.view_layer.update(); M_ = [o for o in L if o.type == 'MESH']; V, li, ls, mi, uv, mats, nv, nl = [], [], [], [], [], [], 0, 0; rr = R(seed)
    for o in M_:
        me = o.data; n = len(me.vertices); v = np.empty(n*3, np.float32); me.vertices.foreach_get('co', v); mw = np.array(o.matrix_world); V.append(v.reshape(-1, 3)@mw[:3,:3].T+mw[:3,3]); a = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', a); li.append(a+nv); m = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', m); mi.append(m+len(mats)); u = np.empty(len(me.loops)*2, np.float32); me.uv_layers[0].data.foreach_get('uv', u); uv.append(u.reshape(-1, 2)); mats += list(me.materials); nv += n
    V, li, mi, uv = map(np.concatenate, (V, li, mi, uv)); F_ = li.reshape(-1, 3); UV = uv.reshape(-1, 3, 2); V[:, :2] -= V[V[:, 2] < V[:, 2].min()+.4][:, :2].mean(0); V[:, 2] -= V[:, 2].min(); me = D().meshes.new(k+'_m'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(F_.size); me.loops.foreach_set('vertex_index', F_.ravel()); me.polygons.add(len(F_)); me.polygons.foreach_set('loop_start', np.arange(len(F_), dtype=np.int32)*3); me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', np.ones(len(F_), bool)); me.uv_layers.new().data.foreach_set('uv', UV.astype(np.float32).ravel()); [me.materials.append(m) for m in mats]; me.update()
    for o in L: D().objects.remove(o, do_unlink=True)
    for m in mats: quiet(m)
    o = D().objects.new(k+'_o', me); o['uvok'] = 1; _TR[q] = o; D().libraries.write(lib+'.%d' % os.getpid(), {o}); os.replace(lib+'.%d' % os.getpid(), lib); print('tree', k, len(F_), 'tris', V[:, 2].max().round(1), 'm', flush=True); return o
# ------------------------------------------------------------------ land: highway with traffic, trees, fields, hills
def land(pad=(-9,9,-13,7), trees=True, traffic=True, hills=True, hy=22, seed=3, season='#b9bd78', t=(0,4), kerb=True, near=0):
    x0, x1, y0, y1 = pad; r = R(seed)
    hh = lambda x, y: np.clip((np.abs(y-hy)-60)/500, 0, 1)*(26+nz(x, y, 260, 4, 5)*30)+np.clip((y-hy-260)/600, 0, 1)*(120+nz(x, y, 420, 5, 6)*150)*hills-.10
    a = np.concatenate([np.arange(-900,-60,20.), np.arange(-60,60,2.5), np.arange(60,901,20.)]); b = np.concatenate([np.arange(-500,-60,20.), np.arange(-60,80,2.5), np.arange(80,1300,20.)]); X, Y = np.meshgrid(a, b); Z = hh(X, Y); Z = Z+(.05*nz(X, Y, 6, 3, 2))*((np.abs(Y-hy) > 11)&((X < x0-1)|(X > x1+1)|(Y < y0-1)|(Y > y1+1)))-.05; gridm('ld', X, Y, Z, terrain_mat(season=season, gr=9))
    box('pad', (x1-x0,y1-y0,.30), ((x0+x1)/2,(y0+y1)/2,-.15), asphaltm(3.6, .95), None, .02); [box('jt', (.012,y1-y0,.002), (x,(y0+y1)/2,.001), simple('#5a5751', .9, name='jnt'), None, 0) for x in np.arange(math.ceil(x0/4.5)*4.5, x1, 4.5)]
    As = asphaltm(4.0, .72); WL = line()
    for s in (-1, 1): flat(-900, 900, hy+s*5-4.2, hy+s*5+4.2, .03, As, 'hw'); [flat(-900, 900, hy+s*5+q*3.9-.07, hy+s*5+q*3.9+.07, .042, WL) for q in (-1,1)]; [flat(x, x+3, hy+s*5-.07, hy+s*5+.07, .042, WL) for x in range(-220, 220, 9)]
    box('md', (1800,1.1,.35), (0,hy,.12), concrete('#c4c1b8', 5, 1.1), None, .02); flat(x1-7, x1, y1-.1, hy-9, .02, As)
    if trees:
        n = 5200; x, y = r.uniform(-420,420,n), r.uniform(hy+14,hy+430,n); k = (r.uniform(-.25,.55,n) < nz(x, y, 55, 4, 2)); P_ = np.stack([x, y, hh(x, y)-.1], 1)[k]; row = [(x_+r.uniform(-2,2), hy+13+r.uniform(-1,2), -.1) for x_ in np.arange(-230,230,9)]+[(x_+r.uniform(-2,2), hy-12.5+r.uniform(-1,.5), -.1) for x_ in np.arange(-230,230,11) if not x0-4 < x_ < x1+4]; P_ = np.concatenate([P_, np.array(row)]); trees_(P_, r)
        g = r.uniform(size=(900,2)); gx, gy = -70+140*g[:, 0], -40+110*g[:, 1]; k = (np.abs(gy-hy) > 12)&((gx < x0-3.0)|(gx > x1+3.0)|(gy < y0-3.0)|(gy > y1+3.0)); k &= ~((gx > x1-10.5)&(gx < x1+3.5)&(gy > y1-1)&(gy < hy)); bushes(np.stack([gx, gy, gx*0-.03], 1)[k], r)
    if traffic:
        a_, b_ = t
        for i, (y, d, x_, k_, c) in enumerate(((hy-7,1,-34,'suv','#d8d3c6'),(hy-3,1,-8,'hatch','#8f1a16'),(hy+3,-1,30,'sedan','#e9ebec'),(hy+7,-1,8,'suv','#1d3c66'),(hy+7,-1,58,'hatch','#b9bec4'),(hy-7,1,-72,'sedan','#23262a'))): v = 17+2*(i % 3); roll(car(c, k_, (x_,y,.04), 0 if d > 0 else PI), [(a_-.2, (x_-d*v*.2,y,.04)), (b_+.2, (x_+d*v*(b_-a_+.2),y,.04))])
TREES = ('island_tree_02', 'tree_small_02', 'jacaranda_tree')
def trees_(P, r):
    pr = [rtree(k) for k in TREES]; H_ = np.array([max(v[2] for v in o.bound_box) for o in pr]); ix = r.integers(0, len(pr), len(P)); scatter('tr', pr, P, r.uniform(6.0, 10.5, len(P))/H_[ix], idx=ix, seed=3)
def bushes(P, r, s=(.25,.9)): 
    p = [rtree(k) for k in ('shrub_01','shrub_03','shrub_04')]; H_ = np.array([max(v[2] for v in o.bound_box) for o in p]); ix = r.integers(0, 3, len(P)); scatter('bsh', p, P, r.uniform(.35,1.3,len(P))/H_[ix], idx=ix, seed=4)
    g = [rtree(k) for k in ('grass_medium_01','grass_bermuda_01')]; q = np.repeat(P, 5, 0); q[:, :2] += np.clip(r.normal(0, 1.2, (len(q), 2)), -2.5, 2.5); scatter('grs', g, q, r.uniform(.8, 1.8, len(q)), seed=5)
# ------------------------------------------------------------------ whole station
CARC = ('#e9ebec','#1d5f8a','#8f1a16','#5d666d','#d8d3c6')
def station(lit=.35, car_=(1,), scr=None, n=1, t=(0,4), shed_=True, landk=None, guns=True, colour=0):
    """n chargers, 2 bays each; car_ = bay numbers with a car (bay i centre x)"""
    land(t=t, **{'pad': (-9,9,-19,7), **(landk or {})}); W = 2.7; bx = [(i-(2*n-1)/2)*W for i in range(2*n)]; cx = [(bx[2*i]+bx[2*i+1])/2 for i in range(n)]; [baymark(x, y1=-.95) or wstop(x, -1.35) for x in bx]
    for i, x in enumerate(cx):
        o = [s for s, b in ((-1,2*i),(1,2*i+1)) if b in car_ and guns]; charger((x,.15,0), scr=scr or ('charge' if o else 'ready'), lit=.6+lit, out=o); [bol(x+s*.78, -.55) for s in (-1,1)]
        for s in o:
            b = 2*i+(s > 0); X = bx[b]; col = CARC[(b+colour) % 5]; Yc = -3.62; ev((X,Yc,.012), PI/2, col, port=s); p = PORT(s); plug((X-p[1],Yc+p[0]+.055,p[2]+.012), s, (x,.15,0))
    shed_ and shed(bx[0]-1.7, bx[-1]+1.7, lit=lit, posts=[(c0+c1)/2 for c0, c1 in zip(cx, cx[1:])]+[bx[0]-1.5, bx[-1]+1.5]); return bx, cx
def plug(p, s, chg):
    """gun plugged into the nose of a car standing at the bay (nose +y): the gun points to -y, cable hangs back to the charger"""
    g = ccs(p, (0,0,0), None, 1.12); hang(chg, s, (p[0], p[1]+.30, p[2]-.17)); return g
def gate(p): pass

def bigsite(car_=(7,), n=10, t=(0,4), x0=0.0):
    """two facing rows of bays along x with a lane between: n bays each side"""
    W = 2.7; X1 = x0+n*W; land((x0-6,X1+8,-24,6.5), t=t, hy=24)
    for side_, y in ((0, 0.0), (1, -17.6)):
        sg = 1 if side_ == 0 else -1
        for i in range(n):
            x = x0+(i+.5)*W
            if sg > 0: baymark(x, -5.3, -.95)
            else: flat(x-W/2+.05, x+W/2-.05, y+.95, y+5.3, .012, wornp('#178a50')); [flat(x+s*W/2-(.05 if s < 0 else .049), x+s*W/2+(.05 if s < 0 else -.001), y+.95, y+5.3, .016+.001*(s > 0), wornp('#eceae2')) for s in (-1,1)]
            [box('ws', (.30,.14,.11), (x-.75+.30*k,y-sg*1.35,.055), simple('#d8b012', .55, bump=.2) if k % 2 else simple('#1b1b1c', .6, bump=.2), None, .025) for k in range(6)]
            b = side_*n+i
            if b in car_: s = -1 if i % 2 else 1; s_ = s; ev((x,y-sg*3.62,.012), PI/2*sg, CARC[(b+4) % 5], port=s_)
        for i in range(0, n, 2): charger((x0+(i+1)*W,y+sg*.15,0), 0 if sg > 0 else PI, scr='ready', lit=1.0)

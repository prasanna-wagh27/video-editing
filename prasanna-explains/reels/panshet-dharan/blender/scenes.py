"""one function per shot. scenes.py <shot> still out.png t[,t..] [w h spp] | render outdir w h spp [f0 f1 step]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extra import *
import json
BLUE = SKY
ME = os.path.dirname(os.path.abspath(__file__)); S_ = json.load(open(ME+'/shots.json')); CUTS = S_['cuts']; CUTS['cover_'] = [0, 1]; WD = json.load(open(ME+'/../public/words.json')); END = S_['dur']
def tm(l, p, k=0): return [a for w, a, e, i in WD if i+1 == l and w.startswith(p)][k]
FAST = {'s18','s19','s20','s25','s26','s29','s30','s31','s32','s33','s23','s28','s34','s39'}      # every frame rendered (moving water, things that fall)
def HZ(L=6500, c='#b7c9d6', s=.9, mx=.90): fog(L, c, s, 60, mx)
def day(**k): d = dict(rot=205, k=1.05, sun=(38, 110), e=4.8, col='#ffeed4'); d.update(k); hdri('day', **d)
def sect(): day(rot=120, sun=(36, 285), e=5.2)                       # sun on the cut face
def gold(**k): d = dict(rot=35, k=1.2, sun=(20, 110), e=4.6, col='#ffd2a0'); d.update(k); hdri('gold', **d)
def storm(**k): d = dict(rot=0, k=.72, sun=(36, 105), e=4.2, col='#ffeeda', ang=2.5); d.update(k); hdri('storm', **d)
def fly(ks, lens=26, f=None, focus=None):
    """drone move: ks = [(sec, position, target)]; deep focus unless f is given"""
    return cam(ks, lens, f or 64, focus)
SG = []
def sg(tx, col, ks, tt, u, v, w, d, lens=26, t=None, out=None):
    """board hung in the scene where the camera sees it at (u, v) (0..1 from the top left) at time tt; w = share of the picture width, d = metres away"""
    T_ = [k[0] for k in ks]; pos = []
    for q_ in np.linspace(T_[0]-.1, T_[-1]+.1, 9):
        g = (q_-T_[0])/(T_[-1]-T_[0]); gg = np.clip(g, 0, 1); p, q = [np.array([np.interp(q_, T_, [k[j][i] for k in ks]) for i in range(3)]) for j in (1, 2)]; f = (q-p)/np.linalg.norm(q-p); r = np.cross(f, [0,0,1]); r /= np.linalg.norm(r); up = np.cross(r, f); D_ = d*(1.03-.06*gg); H = 36/lens*d; W = H*9/16; H2 = 36/lens*D_; pos.append((float(q_), p+f*D_+r*(u-.5+.012*(1-2*gg))*H2*9/16+up*(.5-v)*H2, p))
    c, p = pos[4][1:]; n = p-c; n /= np.linalg.norm(n); L = [(x, s, cc) for x, s, cc in tx] if isinstance(tx, list) else [(tx, 1.0, col)]; h = empty('sgp', tuple(c)); keys(h, 'location', [(q_, tuple(c_)) for q_, c_, _ in pos], True); keys(h, 'rotation_euler', [(q_, (0,0,math.atan2((p_-c_)[0], -(p_-c_)[1]))) for q_, c_, p_ in pos], True); e = sign(L, w*W, (0,0,0), 0, col, h, t=t, out=out, pitch=-math.asin(n[2])); return e
def dface(z): ys = -np.linspace(4.5, 130, 700); return float(np.interp(-z, -emb(ys), ys))-.25
def mudroad(x0=-45, x1=50): a, b = np.arange(x0, x1, .12), np.arange(-4.8, 3.3, .12); X, Y = np.meshgrid(a, b); gridm('mr', X, Y, CREST+.05+nz(X, Y, 2.2, 5, 3)*.07+nz(X*.15, Y, .45, 3, 5)*.035-.05*np.exp(-((np.abs(Y+1.5)-.95)/.2)**2), pbrm('brown_mud_03', 2.6, '#b89a7c', .9, .6, .04, .6, 1.2, None, True, .45))
def crestlights(x0=-250, x1=250, n=26, e=420, z=CREST):
    for i, x in enumerate(np.linspace(x0, x1, n)): y = 3.0 if i % 2 else -2.6; ell = cyl('cl', (x,y,z), (x,y,z+1.5), .04, simple('#2c2a26', .7, name='clp'), None, 6, 0); b = revolve('cb', [(.001,-.17),(.17,-.06),(.17,.08),(.001,.19)], glow('#ffb35c', 16), None, 12, (x,y,z+1.6), axis='Z'); light('POINT', (x,y,z+2.0), e, '#ffae5a', .25)
def squad(x0, z=CREST, n=6, seed=0, side=1.9, walk=True):
    W = ['v08','v10','v14','v17']
    for i in range(n):
        x = x0+i*1.7
        if i % 2 == 0: jawan('m_hold_bag_idle', (x,side,z), PI+(.35 if i % 4 else -.3), W[(i+seed) % 4], i*13, i+seed)
        else: jawan('m_walk_neutral_01', (x,-1.1-.5*(i % 3),z), -PI/2, W[(i+seed) % 4], i*17, i+seed, 'shoulder', walk=(-1.15,0) if walk else None, t0=T0[0])
def nightdam(t, lev=51.6, forest_=.5, far=True, moon=2.6, k=.10, L=1800, **kw): fg = night(k, moon, L=L, sun=(38, 205)); ground(wet=.8, forest_=forest_, far=far, bush=False, **kw); lake(t, lev, chop=1.4, y0=3, c='#39423c', c2='#4d5040'); return fg
# ------------------------------------------------------------------ 1: two at night
def s01(a, b):
    t = (a, b); fg = nightdam(t); mudroad(-40, 45); bagwall(-60, 60, 3.4, CREST, 6, 2, lambda x: 6); squad(-16, n=14); crestlights(-60, 80, 15, 900); crestlights(-260, 260, 20, 3000); truck((-26,-1.7,CREST), 0.0); truck((34,-1.7,CREST), PI); fg(); k = [(a, (-27,-21,CREST+13), (5,5,CREST-1)), (b, (-20,-18.5,CREST+10.5), (6,5,CREST-.5))]; fly(k, 26); sg('रात्री २:००', AMBER, k, a, .5, .25, .60, 24, 26)
def s02(a, b):
    t = (a, b); fg = nightdam(t, far=False, moon=1.1, k=.08, L=900); z = CREST; mudroad(); bagwall(-9, 12, 3.4, z, 7, 3, lambda x: 7 if x < 2 else 7-(x-2)*.8); jawan('m_hold_bag_idle', (1.2,1.9,z), PI, 'v08', 0, 0); jawan('m_walk_neutral_01', (4.6,-.6,z), -PI/2, 'v10', 8, 1, 'shoulder', walk=(-1.1,0), t0=a); jawan('m_hold_bag_idle', (-1.2,2.0,z), PI+.5, 'v14', 20, 2); jawan('m_walk_neutral_01', (8.0,-1.4,z), -PI/2, 'v17', 20, 3, 'shoulder', walk=(-1.1,0), t0=a); [lantern(p, 75) for p in ((0,2.75,z+1.02),(-4,2.8,z+1.02),(4.0,2.4,z),(8,1,z))]; truck((-11,-1.5,z), 0.0); fg(); fly([(a, (5.8,-3.9,z+2.2), (.4,1.2,z+1.05)), (b, (3.6,-4.3,z+1.8), (-.2,1.4,z+1.05))], 24, 4)
def s03(a, b):   # from below: wet slope, water coming out of it, lights on top
    t = (a, b); fg = nightdam(t, moon=3.0, k=.10, far=False); crestlights(-120, 160, 16, 900); truck((20,-1.7,CREST), PI); truck((-16,-1.7,CREST), 0.0); g = lambda y: float(emb(np.array([y]))[0]); ys = np.linspace(-44, -92, 24); [lantern((x, dface(z)-.1, z), 900, None, 3.2) for x, z in ((-9,39.2),(4,38.0),(17,37))]; P = jag((-20, 42.5), (26, 38.5), 60, 1.6, 4); facecrack(P, dface, .30); [light('POINT', (x,-60,42), 9000, '#ffb766', 1.0) for x in (-4, 14)]; fg(); k = [(a, (26,-100,20), (3,-20,38)), (b, (20,-92,22), (3,-20,38))]; fly(k, 26)
def s04(a, b):   # water a hand below the sandbags
    t = (a, b); fg = nightdam(t, 52.75, far=False, moon=1.1, k=.09, L=900); z = CREST; mudroad(); bagwall(-14, 16, 3.4, z, 5, 2, lambda x: 5); [lantern(p, 85) for p in ((-1.6,3.5,z+.74),(2.6,3.5,z+.74),(7,3.5,z+.74))]; jawan('m_hold_bag_idle', (4.4,1.6,z), PI, 'v10', 9, 1); jawan('m_hold_bag_idle', (6.6,1.6,z), PI-.3, 'v14', 30, 2); fg(); k = [(a, (-4.6,5.6,z+1.05), (2.6,3.0,z+.35)), (b, (-3.4,5.5,z+.95), (3.2,3.0,z+.4))]; fly(k, 26, 5.6, [(a, 5.2), (b, 4.8)]); sg('पहाटेपर्यंत', AMBER, k, b, .46, .27, .58, 4.4, 26, a+.1)
# ------------------------------------------------------------------ 2
def s05(a, b): t = (a, b); fg = nightdam(t, moon=3.4, k=.14, L=3500, forest_=1.0); crestlights(-260, 260, 40, 5000); fg(); fly([(a, (-150,-300,70), (20,0,34)), (b, (-128,-262,62), (20,0,36))], 24)
def s06(a, b):
    t = (a, b); fg = night(.16, 3.0, L=2600, sun=(40, 215)); city(t, lit=.45, trees_=.7, wet=.8); flood(t, -5.5, chop=.7, c='#3a3a30', c2='#4c4a3a', foam=0); arch_bridge(0); r = np.random.default_rng(2)
    for x in np.r_[np.arange(75, 420, 62), np.arange(-420, -74, 62)]:
        for y in (-148, -74, 0, 74, 148): cyl('lp', (x,y,0), (x,y,5), .07, simple('#222222', .6, name='lpp'), None, 6, 0); revolve('lb', [(.001,-.25),(.25,0),(.001,.25)], glow('#ffbf70', 18), None, 10, (x,y,5.2), axis='Z'); light('POINT', (x,y,5.0), 5000, '#ffb766', .3)
    fg(); k = [(a, (-120,-190,72), (48,20,0)), (b, (-100,-165,64), (54,26,0))]; fly(k, 26); sg('झोपलेलं पुणे', AMBER, k, a, .5, .25, .62, 90, 26, a+.1)
# ------------------------------------------------------------------ 3: the question
def s07(a, b): t = (a, b); day(); ground(); lake(t, 46); HZ(9000); k = [(a, (-430,-600,250), (10,20,10)), (b, (-350,-520,215), (10,20,14))]; fly(k, 26); sg([('पानशेत धरण',1.0,AMBER),('मातीचं · नवं',.62,WHITE)], AMBER, k, a, .5, .25, .62, 300, 26, a+.05)
def s08(a, b): t = (a, b); storm(); ground(wet=.8, far=False); lake(t, 50.5, c='#5d5a48', c2='#7c775c', chop=1.3); P = jag((-22, 50), (34, 44), 70, 1.9, 3); facecrack(P, dface, .42, (a-.2, b-.4)); HZ(2600, '#aab6bd'); k = [(a, (70,-120,66), (4,-14,42)), (b, (52,-98,62), (4,-14,42))]; fly(k, 28); sg('पहिलाच पावसाळा', RED, k, b, .5, .26, .66, 50, 28, a+.1)
# ------------------------------------------------------------------ 4: haste
def s09(a, b):   # building site: one end still low
    t = (a, b); day(rot=150)
    def sh(X, Y, E): lo = np.clip((X-10)/95, 0, 1); cut = CREST-36*lo*lo*(3-2*lo); return np.minimum(E, cut+nz(X, Y, 14, 3, 5)*.6)
    ground(shape=sh, rip=.0, lush=.8, forest_=.8, bush=False); lake(t, 9, y0=60, c='#6f6a4e', c2='#8f8664'); [truck(p, q, 0) for p, q in (((20,-1,CREST-1.2),0),((-34,1.5,CREST),PI),((-70,-1.5,CREST),0))]; gz = lambda x, y: max(float(th(np.array([x*1.]), np.array([y*1.]))[0]), min(17., float(emb(np.array([y*1.]))[0]))); [truck((x,y,gz(x,y)+.1), r_, 0) for x, y, r_ in ((112,-2,PI),(124,5,PI+.5),(133,-6,.3))]; [heap(104+(i*13) % 40, -16+(i*7) % 30, gz(104+(i*13) % 40, -16+(i*7) % 30), 3.4, 2.4, seed=i) for i in range(9)]; HZ(7000); k = [(a, (26,-150,96), (88,4,26)), (b, (44,-132,84), (92,4,26))]; fly(k, 24); sg('१९६१', AMBER, k, a+1, .5, .25, .46, 90, 24, a+.1, None); 
def s10(a, b):   # spillway still a building site
    t = (a, b); day(rot=150); hf = lambda X, Y: np.where(np.abs(X) < 15, 0, np.clip((np.abs(X)-15)*1.3, 0, 13))+nz(X, Y, 11, 5, 3)*.9*(np.abs(X) > 14)+nz(X, Y, 3, 3, 4)*.12; x = np.arange(-70, 70.1, .8); X, Y = np.meshgrid(x, np.arange(-50, 130, .8)); gridm('cut', X, Y, hf(X, Y), rockface('pan', 16)); cn = concrete('#c9c5bb', 4, 1.25)
    for i, px in enumerate((-10.5,-3.5,3.5,10.5)): h = (6.5,4.2,2.4,1.0)[i]; box('pr', (1.8,13,h), (px,18,h/2), cn, None, .06); rebar(px-.7, px+.7, 12, 24, h, 1.9, .42, i); 
    box('sl', (26,16,.6), (0,18,.2), cn, None, .05); scaffold(-12.5, 0, 11.0, 0, 6, seed=3); heap(8, 4, 0, 3.4, 2, seed=4); stones(-7, 0, 0, 90, 4, .45, 3); HZ(3000); r = np.random.default_rng(1); P = np.array([(x, y, float(hf(np.array([x]), np.array([y]))[0])) for x, y in zip(r.choice([-1, 1], 60)*r.uniform(30, 65, 60), r.uniform(-10, 125, 60))]); grove(P, r.uniform(.5, 1.0, 60), 'sp', 4, 7000); k = [(a, (13,-16,9.5), (-2,18,2.4)), (b, (10,-13,8.4), (-2,18,2.6))]; fly(k, 24); sg([('सांडवा',1.0,AMBER),('अपूर्ण',.9,RED)], RED, k, b, .5, .26, .46, 18, 24)
def s11(a, b): t = (a, b); day(rot=20, sun=(42, 40)); ground(top=27, far=False); lake(t, 15, y0=90, c='#5c6a50', c2='#82886a'); HZ(7000); k = [(a, (-58,128,62), (16,20,33)), (b, (-46,118,58), (20,20,33))]; fly(k, 26); sg([('दगडी आवरण',1.0,AMBER),('अपूर्ण',.9,RED)], RED, k, b, .5, .25, .60, 70, 26)
def s12(a, b): t = (a, b); sect(); section(t, level=18, trees_=.3, loose=.5); HZ(9000); k = [(a, (-62,-44,20), (0,-14,11)), (b, (-48,-34,15), (0,-14,8.5))]; fly(k, 26); sg('काँक्रीटचा बोगदा', BLUE, k, b, .5, .27, .66, 34, 26, a+.1)
def s13(a, b): t = (a, b); sect(); section(t, level=18, trees_=.3, loose=1.0); HZ(9000); k = [(a, (-32,-30,11.5), (0,-16,9.2)), (b, (-26,-26,10.4), (0,-16,9.0))]; fly(k, 26); sg('सैल माती', RED, k, b, .5, .30, .48, 19, 26, a+.1)
# ------------------------------------------------------------------ 5: 23 days of rain
def s14(a, b): t = (a, b); storm(k=.6, e=3.2); ground(wet=.9, top=38); lake(t, tz=[(a, 27), (b, 46)], y0=6, c='#4b4631', c2='#6d6344', chop=1.5); HZ(6500, '#a3afb7'); k = [(a, (-190,210,118), (40,10,34)), (b, (-150,186,104), (40,10,40))]; fly(k, 25); sg([('सलग २३ दिवस',1.0,BLUE),('पाऊस',.9,WHITE)], BLUE, k, b, .5, .25, .62, 120, 25, a+.25)
def s15(a, b):   # rain gauge on a post
    t = (a, b); storm(k=.8, e=3); ground(wet=.9, forest_=.7); mudroad(-20, 20); g = empty('rg', (0,0,0)); z = CREST; box('ps', (.16,.16,2.2), (0,-.04,z-.22), teak(), None, .01); w = mat(('gls',), lambda: (lambda n: (n.p(Base_Color=srgb('#dfeeee'), Roughness=.05, Alpha=.16, Specular_IOR_Level=.8), n.m)[1])(N('gls'))); revolve('gl', [(.0,0),(.16,0),(.16,1.2),(.17,1.22)], w, None, 48, (0,-.1,z+.9), axis='Z'); revolve('fn', [(.155,1.18),(.25,1.42),(.255,1.42),(.165,1.18)], simple('#b8bfc0', .3, .9, name='zinc'), None, 48, (0,-.1,z+.9), axis='Z'); u = revolve('wa', [(.001,0),(.150,0),(.150,1.0),(.001,1.0)], simple('#3a7f9c', .06, name='wa', coat=1), None, 48, (0,-.1,z+.92), axis='Z'); keys(u, 'scale', [(a, (1,1,.18)), (b-.35, (1,1,1.1))]); [box('mk', (.10 if i % 5 else .17,.012,.012), (-.20 if i % 5 else -.235,-.14,z+.95+i*.055), simple('#101010', .6, name='mk'), None, 0) for i in range(21)]; box('pl', (.26,.02,1.24), (-.24,-.12,z+1.5), simple('#efe9da', .5, name='enam', coat=.5), None, .006); HZ(1800, '#a3afb7'); k = [(a, (.5,-3.6,z+1.75), (.02,0,z+1.62)), (b, (.3,-3.1,z+1.7), (.02,0,z+1.62))]; fly(k, 30, 2.8, (0,-.1,z+1.5)); sg('१७८० मिमी', BLUE, k, b, .5, .24, .56, 2.9, 30, a+.25)
# ------------------------------------------------------------------ 6: piping
def prs(a, b):
    for i, z in enumerate((14, 24, 34, 43)): L = 30-z*.42; y = 4.5+(CREST-z)*2.6+2; e = arrow((y+L, z), (-1, 0), L, 1.5, BLUE, a+.1+i*.09, x=-2.0); pulse(e, a+.8, b, .09, 1.4, i)
def s16(a, b): t = (a, b); sect(); section(t, loose=.6); prs(a, b); HZ(9000); k = [(a, (-168,30,48), (0,14,32)), (b, (-150,26,44), (0,12,31))]; fly(k, 25); sg('लाखो टन पाणी', BLUE, k, b, .5, .26, .60, 120, 25, a+.1)
def s17(a, b): t = (a, b); sect(); sag = lambda y, q: 7.5*ss_np(q, a+.1, b-.2)*np.exp(-((y+4)/24)**2); section(t, level=43.5, sag=sag, loose=1.0); HZ(9000); k = [(a, (-118,-22,44), (0,-2,34)), (b, (-106,-18,42), (0,-2,33))]; fly(k, 25); e = arrow((-4, 47), (0,-1), 16, 1.5, RED, a+.3, x=-2.0); sg('माती खचली', RED, k, b, .5, .26, .52, 84, 25, a+.1)
def cavf(a, b, h=8.0, y0=128, y1=-112): return lambda y, q: h*np.clip((y-(y0+(y1-y0)*np.clip((q-a)/(b-a), 0, 1)))/38, 0, 1)**.6*(1+.45*nz(np.asarray(y)*1., np.asarray(y)*0, 22, 4, 3))
def outfl(t, h=6.0):   # brown water shooting out of the foot of the dam
    sheet([(-104,CUL[1]+3),(-116,6.2),(-126,3.2),(-150,1.9),(-190,1.7)], 0, 12, t, 15, 1.4, amp=.9, tint='#d3b88f', c='#6f4f30', body=.42, stretch=3); chop_drops((3,-118,6), (0,-9,4), t, 260, .34, 3, 9.8, 1.2, (1.5,3,2.5), (3,3,1), '#a07a50')
def s18(a, b): t = (a, b); sect(); section(t, level=43.5, sag=lambda y, q: 7.5*np.exp(-((y+4)/24)**2), loose=.8, cav=cavf(a-.2, b-.5)); HZ(9000); cam_ = [(a, (-108,26,30), (0,22,20)), (b, (-104,-44,27), (0,-46,18))]; fly(cam_, 25); sg('पाण्याची वाट', BLUE, cam_, (a+b)/2+.3, .5, .25, .56, 80, 25, a+.25)
SEA = lambda t: quad(-400, 400, 9, 900, .035, waterm(t, c='#2c6f7c', c2='#5a9b9c', chop=.35), 'sea')
def beach(): day(rot=120, sun=(36, 300), e=5)
def s19(a, b): t = (a, b); beach(); SEA(t); castle(t, hole=lambda q: .25+.75*ss_np(q, a+.5, b-.4)); HZ(4000); k = [(a, (-.62,-1.45,.50), (0,0,.19)), (b, (-.30,-1.12,.33), (0,0,.16))]; fly(k, 36, 5.6, (0,-.12,.15)); sg('खालून छिद्र', AMBER, k, b, .5, .24, .50, 1.0, 36, a+1.1)
def s20(a, b): t = (a, b); beach(); C.scene['fc'] = 1; SEA(t); castle(t, a+.25, a+1.35, hole=lambda q: 1.0); HZ(4000); [dust((x,-.08,.06), a+.55+i*.12, .16, 7, '#c9a272', 1.3, i+3, .35, .25) for i, x in enumerate((-.14,.05,.18))]; k = [(a, (-.34,-1.22,.38), (0,0,.17)), (b, (-.22,-1.12,.42), (0,0,.13))]; fly(k, 36, 5.6, (0,-.12,.15))
def s21(a, b): t = (a, b); sect(); section(t, level=43.5, sag=lambda y, q: (7.5+1.5*ss_np(q, a, b))*np.exp(-((y+4)/26)**2), loose=.8, cav=cavf(a-9, a-5, 9.5)); HZ(9000); fly([(a, (-130,-10,34), (0,-6,16)), (b, (-122,-10,32), (0,-6,14))], 24)
# ------------------------------------------------------------------ 7: till dawn
def s22(a, b):
    t = (a, b); hdri('gold', 35, .30, (9, 75), 1.3, '#ffc49a', 3); fg = lambda: fog(3500, '#6f7690', .75, 30, .9); ground(wet=.7, forest_=.8, far=True, bush=False); lake(t, 52.3, chop=1.2, y0=3, c='#4d5350', c2='#6c6a5c'); z = CREST; mudroad(); bagwall(-40, 46, 3.4, z, 8, 3, lambda x: 8); squad(-6, n=8, seed=1); [lantern((x,3.5,z+1.15), 50) for x in range(-20, 30, 6)]; truck((-20,-1.6,z), 0.0, .6); fg(); k = [(a, (13,-7.5,z+4.2), (-1,1.5,z+.8)), (b, (9,-8.0,z+3.4), (-3,1.5,z+.9))]; fly(k, 24, 8); sg('रात्रभर लढा', AMBER, k, a+1, .5, .25, .54, 7.5, 24, a+.2)
def s23(a, b): t = (a, b); gold(rot=20, sun=(22, 70), e=5.2); city(t, wet=.4); flood(t, -5.0, c='#6b5f45', c2='#8f8260', chop=.9, foam=.05); arch_bridge(0); temple((120,-60,0)); HZ(5200, '#dcc8b0', .9); k = [(a, (-170,-210,84), (44,20,4)), (b, (-140,-184,74), (50,26,6))]; fly(k, 26); sg('हजारो जीव वाचले', GREEN, k, b, .5, .25, .70, 110, 26, a+.5)
# ------------------------------------------------------------------ 8: seven in the morning
def s24(a, b): t = (a, b); storm(); ground(wet=.6, sag=None, notch=bcut(b+.15, b+2.2)); lake(t, 50.5, y0=3, **MUD); HZ(5200); k = [(a, (-270,-380,150), (20,-10,24)), (b, (-235,-345,136), (26,-16,24))]; fly(k, 26); sg([('१२ जुलै १९६१',1.0,RED),('सकाळी ७',.8,WHITE)], RED, k, b, .5, .25, .62, 200, 26, a+.05)
def s25(a, b): t = (a, b); storm(); T_ = (a-.55, a+1.9); ground(wet=.6, notch=bcut(*T_, (5, 105))); lake(t, 50.5, y0=34, **MUD); bwater(t, *T_, W=(5, 105), fast=120, zl=50.5); chop_drops((BX0,-60,26), (0,-26,12), t, 700, 1.1, 5, 9.8, 1.8, (16,9,7), (26,20,8), '#c9ae86'); mist((BX0-60,BX0+60), (-130,-50), (10,34), t, 16, (18,34), .22, '#cdbb9f', (0,-9,6), 2, 2.0); HZ(5200); fly([(a, (-178,-268,104), (30,-36,24)), (b, (-146,-242,90), (30,-50,20))], 25)
# ------------------------------------------------------------------ 9: Khadakwasla
def s26(a, b): t = (a, b); storm(); T_ = (a-2.9, a+.6); r = np.random.default_rng(8); q_ = np.stack([r.uniform(-40, 330, 520), r.uniform(-470, -170, 520)], 1); h_ = th(q_[:, 0], q_[:, 1]); grove(np.c_[q_, h_-.3], r.uniform(.6, 1.3, 520), 'xt', 5, 8000, 9); ground(wet=.6, notch=bcut(*T_, (5, 105))); lake(t, 48.5, y0=34, **MUD); bwater(t, *T_, yend=-1000, W=(5, 105), fast=118, zl=48.5); mist((BX0-70,BX0+70), (-160,-50), (8,30), t, 14, (18,34), .22, '#cdbb9f', (0,-9,6), 2, 2.0); HZ(5200); fly([(a, (205,-400,78), (24,-90,18)), (b, (188,-420,72), (22,-130,14))], 25)
def khadA(t, lev, c=None, over=True, cut=None, trees_=1.0, **k):
    kground(trees_=trees_); kwall(cut); lake(t, lev, y0=26.5 if over else -2, c='#6e5a40' if over else '#5b6450', c2='#8d7654' if over else '#84866a', chop=1.4)
def s27(a, b): t = (a, b); storm(k=.85, e=4.6); khadA(t, KF, over=False); quad(-500, 500, -2500, -20, 1.7, waterm(t, c='#6a6348', c2='#8a8260', flow=(0,-2)), 'rv'); HZ(5000); k = [(a, (330,-330,135), (-20,20,12)), (b, (280,-290,118), (-20,20,14))]; fly(k, 25); sg([('खडकवासला',1.0,BLUE),('८२ वर्षं जुनं',.72,WHITE)], BLUE, k, b, .5, .25, .60, 170, 25, a+.2)
def s28(a, b): t = (a, b); storm(k=.85, e=4.6); khadA(t, KF, over=False, trees_=.6); quad(-500, 500, -2500, -20, 1.7, waterm(t, c='#6a6348', c2='#8a8260', flow=(0,-2)), 'rv'); HZ(5000); k = [(a, (72,-66,11), (0,0,19)), (b, (60,-62,10), (-6,0,19))]; fly(k, 24); sg('दगडी भिंत', AMBER, k, b, .5, .25, .48, 44, 24, a+.1)
def s29(a, b):   # the wave climbs over the wall
    t = (a, b); storm(sun=(34, 85)); khadA(t, 34.0); kstrip(OVER, -330, 340, t); kflood(t); mist((-120,160), (-46,-22), (6,20), t, 22, (12,24), .24, '#d3c3a8', (0,-4,4), 3, 2.2); HZ(4000); k = [(a, (190,-215,74), (0,-6,18)), (b, (140,-170,56), (-6,-6,20))]; fly(k, 25); sg('३ मीटर वरून', RED, k, b, .5, .24, .60, 110, 25, tm(9,'तीन')-.1)
def s30(a, b): t = (a, b); storm(sun=(34, 85)); khadA(t, 34.0, trees_=.5); kstrip(OVER, -330, 340, t, dx=.7, ds=.5); kflood(t); chop_drops((0,-26,8), (0,-5,9), t, 500, .5, 5, 9.8, 1.6, (3,3,3), (60,4,2), '#d8c6a6'); mist((-60,70), (-44,-24), (6,16), t, 22, (9,18), .22, '#d3c3a8', (0,-4,4), 3, 2.2); HZ(4000); k = [(a, (66,-92,24), (-4,0,20)), (b, (40,-84,20), (-12,0,20))]; fly(k, 24); sg('४ तास', AMBER, k, a+1, .5, .24, .40, 60, 24, a+.1)
def s31(a, b):
    t = (a, b); storm(); T0_, T1_ = a+.35, b+.5
    def cz(x, q): k = np.clip((q-T0_)/(T1_-T0_), 0, 1); w = 8+62*k**.8; d = 1-(1-min(1, k*2.4))**2; return 34.5-(30*d if k > 0 else 0)+np.maximum(0, np.abs(x+8)-w)*2.6
    khadA(t, 33.6, cut=cz); d_ = lambda U, S, q: np.maximum(0, np.interp(S, _Ls, _Lz)-np.maximum(5, cz(U, q)+1.5)); P = np.array(OVER); _Ls = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; _Lz = P[:, 1]; kstrip(OVER, -330, 340, t, gap=lambda U, S, q: d_(U, S, q)*np.clip((S-1)/25, 0, 1)**1.6); kflood(t, 7, amp=2.2)
    o = chop_drops((-8,-14,22), (0,-15,5), (a+.35, b), 90, 1.5, 7, 9.8, 2.6, (6,5,4), (20,4,6), rock=stonem()); chop_drops((-8,-28,16), (0,-20,10), t, 700, .8, 8, 9.8, 1.8, (9,6,5), (30,6,6), '#cdb48c'); mist((-70,60), (-70,-24), (6,26), t, 22, (14,26), .25, '#cdbb9f', (0,-8,5), 3, 2.0); HZ(4000); k = [(a, (118,-176,62), (-8,-8,18)), (b, (96,-160,54), (-8,-16,16))]; fly(k, 25); sg('दुपारी २', RED, k, b, .5, .24, .44, 100, 25, tm(9,'दुपारी')-.1)
# ------------------------------------------------------------------ 10: Pune
def s32(a, b):
    t = (a, b); storm(); city(t, wet=.9); z0 = -1.0; o = quad(-6000, 6000, -6000, 6000, .2, waterm(t, c='#6b5236', c2='#8f7450', chop=1.5, flow=(.2,-6), foam=.05), 'fl'); a_, b_ = np.arange(-70, 71, .9), np.arange(-130, 131, .9); X, Y = np.meshgrid(a_, b_); q_ = vsub(gridm('rf', X, Y, X*0+.3, foamm(t, 9, tint='#dcc8a4', c='#765738', stretch=2.8, body=.36, edge=False)), np.stack([X, -Y], -1), al=np.clip((70-np.abs(X))/14, 0, 1)*np.clip((130-np.abs(Y))/20, 0, 1)); arch_bridge(0, broken=(4,5))
    on_frame(lambda q: setco(q_, np.stack([X, Y, .35+(nsamp(X, -Y-9*(q-a), 110)+.4*nsamp(X*1.3, -Y-10*(q-a), 52))*.50+.9*np.exp(-((Y-7)/4)**2)], -1))); chop_drops((0,6,1.4), (0,-4,4), t, 420, .28, 5, 9.8, 1.0, (2,2,1.6), (44,1.5,.4), '#dcc8a4'); HZ(6000, '#aeb8bd'); k = [(a, (-74,-96,38), (14,10,0)), (b, (-60,-82,31), (18,14,0))]; fly(k, 25); sg('पुणे', RED, k, a+1, .5, .24, .30, 52, 25, a+.1)
def s33(a, b): t = (a, b); storm(k=1.5, e=3.0); tz = [(a-.1, .55), (b+.1, 1.75)]; lane(t, tz); area((0,-14,14), 2600, '#fff0dc', 8, (0,6,2)); floats(t, tz, [(-1.2,-3),(.8,-1.0),(1.9,2.5),(-.4,5),(.9,9),(-1.7,12),(-1.5,1.2),(1.7,-4.5)]); HZ(420, '#b3b9b6', .8); k = [(a, (.5,-9.5,3.6), (-.2,10,3.0)), (b, (.1,-7.6,3.9), (-.2,12,3.2))]; fly(k, 23); sg('जुन्या पेठा', AMBER, k, b, .5, .24, .46, 7, 23, a+.1)
def s34(a, b): t = (a, b); storm(); city(t, wet=.9); flood(t, tz=[(a, 3.0), (b, 3.8)], chop=1.2, foam=0); arch_bridge(0, broken=(3,4,5)); temple((120,-60,0)); HZ(6000, '#aeb8bd'); k = [(a, (-60,-190,66), (110,20,0)), (b, (-34,-165,56), (118,24,0))]; fly(k, 26); sg('पाण्याखाली', RED, k, b, .5, .25, .50, 110, 26, a+.1)
# ------------------------------------------------------------------ 11: what changed
def s35(a, b): t = (a, b); day(); ground(grassy=.85); lake(t, 47, c='#2f6672', c2='#5b9690'); HZ(9000); k = [(a, (-330,-380,160), (20,10,16)), (b, (-240,-330,128), (24,10,20))]; fly(k, 26); sg([('धरण सुरक्षेचे',1.0,WHITE),('नवे नियम',1.1,GREEN)], GREEN, k, a+1.5, .5, .25, .60, 190, 26, tm(11,'धरण')-.15)
def s36(a, b):
    t = (a, b); gold(rot=60, sun=(30, 120), e=5); a_ = np.arange(-120, 121, 1.5); X, Y = np.meshgrid(a_, a_); gridm('gr', X, Y, nz(X, Y, 30, 4, 3)*.25, pbrm('leafy_grass', 6, '#c3c88a', .9, .7, .06, .85, 1.7)); [nissen((-22+i*9.5+(j % 2)*3,-4+j*17,0), .05*((i+j) % 3-1), i+j*2) for i in range(6) for j in range(3)]; [colony_block((x,52+(i % 2)*16,0), 0, c, 4, 4) for i, (x, c) in enumerate(((-34,'#d9c79c'),(0,'#d6b78c'),(34,'#cfd0b8')))]; r = np.random.default_rng(4); P = np.stack([r.uniform(-110, 110, 90), r.uniform(-30, 115, 90), np.zeros(90)], 1); k_ = ((np.abs(P[:, 1] % 17-4.5) < 2.2)&(P[:, 1] < 48))|(P[:, 1] > 100)|(np.abs(P[:, 0]) > 62); grove(P[k_], r.uniform(.5, .9, k_.sum()), 'ct', 4, 8000)
    [jawan('m_walk_neutral_01', p, y, w, i*11, i, None, walk=None) for i, (p, y, w) in enumerate(())]; HZ(2600, '#dccbb0'); k = [(a, (-30,-38,15), (2,24,3.5)), (b, (-16,-34,12), (6,26,4))]; fly(k, 24); sg([('गोखलेनगर',1.0,AMBER),('लोकमान्यनगर',1.0,AMBER)], AMBER, k, a+1.5, .5, .25, .56, 26, 24, a+.2)
def s37(a, b): t = (a, b); day(rot=80); modern(t); HZ(3400, '#c0cdd6'); k = [(a, (-230,-280,150), (30,40,8)), (b, (-190,-240,128), (36,48,10))]; fly(k, 26); sg('आजचं पुणे', GREEN, k, b, .5, .25, .48, 150, 26, a+.1)
# ------------------------------------------------------------------ 12: the chain
def pin(lon, lat, tx, col, t, w=20, h=9, cam_=(-108,-140,285)): x, y = mpos(lon, lat); z = mz(lon, lat); cyl('pn', (x,y,z), (x,y,z+h), .32, glow(col, 1.2), None, 12, 0); d = (-120, -136); sign([(tx,1.0,col)], w, (x,y,z+h+2.6), math.atan2(d[0], -d[1]), col, t=t, pitch=-math.atan2(cam_[2], 200))
def s38(a, b): t = (a, b); day(rot=120, sun=(34, 300), e=4.6, col='#ffe9c8'); mapset(t); quad(-4000, 4000, -4000, 4000, -1.6, pbrm('leafy_grass', 60, '#b9b58c', .95, .3, None, .8, 1.7), 'far'); rivline(a+.2, b-.1, 1.5, '#ff4a2a'); pin(73.6133, 18.378, 'पानशेत', AMBER, a+.1, 40); pin(73.768, 18.4425, 'खडकवासला', BLUE, a+.8, 52); pin(73.852, 18.517, 'पुणे', RED, a+1.5, 30); fog(900, '#b7c9d6', .8, 200, .92); k = [(a, (-118,-142,262), (6,-4,0)), (b, (-94,-122,236), (22,8,0))]; fly(k, 25)
def s39(a, b): t = (a, b); day(rot=150, sun=(40, 300), e=5); dominoes(a+.25, t); HZ(500, '#cfd6d8'); fly([(a, (-3.4,-15.0,4.4), (1.6,0,1.2)), (b, (-1.6,-14.0,4.0), (2.2,0,1.0))], 25, 8)
# ------------------------------------------------------------------ 13: your story
def s40(a, b):
    t = (a, b); gold(rot=70, sun=(34, 205), e=5.5); g = house(40, w=11, d=9, fl=2); fm = plaster('#cdb98f', 1.0, 2.55); [setattr(s_, 'material', fm) for o in g.children_recursive if o.type == 'MESH' for s_ in o.material_slots if s_.material and s_.material.name.startswith('plas')]; h2 = house(44, w=9, d=9, fl=2); h2.location = (10.4,0,0); h3 = house(47, w=9, d=9, fl=3); h3.location = (-10.4,0,0); box('gr', (80,40,.2), (0,-8,-.1), pbrm('brown_mud_03', 5, '#cdb597', .9, .6, .05, .6, 1.5), None, 0); tl = simple('#b3281e', .6, name='mred'); box('mk', (4.2,.03,.07), (-2.2,-.06,2.55), tl, None, 0); sign([('पूर पातळी १९६१',1.0,WHITE)], 3.4, (-2.2,-.14,3.12), 0, RED, bg='#8e1c14'); [lantern((x,-.5,.56), 12) for x in (1.6,)]; HZ(900, '#e2cdb0', .8); k = [(a, (-.5,-10.0,2.3), (-.7,0,2.6)), (b, (-1.5,-8.6,2.3), (-1.2,0,2.6))]; fly(k, 24, 5.6, (-1.2,0,2.4))
def cover_(a, b): t = (a, b); storm(); T_ = (a-1.3, a+.9); ground(wet=.6, notch=bcut(*T_, (5, 105))); lake(t, 50.5, y0=34, **MUD); bwater(t, *T_, W=(5, 105), fast=140, zl=50.5); chop_drops((BX0,-60,26), (0,-26,12), t, 700, 1.1, 5, 9.8, 1.8, (16,9,7), (26,20,8), '#c9ae86'); HZ(5200); fly([(a, (-205,-320,128), (14,-26,40)), (b, (-205,-320,128), (14,-26,40))], 23)
# ------------------------------------------------------------------ run
def clear_lens(a, b, r=16.0):
    """no foliage closer than r metres to the camera path; instances no frame can see are removed"""
    s = C.scene; P = []; M = []; cd = s.camera.data; ty = 18/cd.lens*1.10; tx = ty*9/16*1.08+.03
    for f in np.linspace(F(a), F(b), 14): s.frame_set(int(f)); w = s.camera.matrix_world; P.append(tuple(w.translation)); M.append(np.array(w.inverted()))
    s.frame_set(1); P = np.array(P); m = np.concatenate([P, (P[1:]+P[:-1])/2]); tot = [0, 0]
    for o in list(D().objects):
        if o.type != 'MESH' or 'sc' not in o.data.attributes or not o.modifiers: continue
        me = o.data; n = len(me.vertices); v = np.empty(n*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); A = {}
        for k, t in (('sc', np.float32), ('rz', np.float32), ('ix', np.int32)): q = np.empty(n, t); me.attributes[k].data.foreach_get('value', q); A[k] = q
        c = v+np.array([0,0,4.5])*A['sc'][:, None]; d = np.min([np.linalg.norm(c-p, axis=1) for p in m], 0); see = np.zeros(n, bool)
        for w in M: q = c@w[:3, :3].T+w[:3, 3]; z = -q[:, 2]; see |= (z > -12)&(np.abs(q[:, 0]) < np.maximum(z, 0)*tx+18)&(np.abs(q[:, 1]) < np.maximum(z, 0)*ty+18)
        k = np.nonzero((d >= r*np.clip(A['sc']*1.3, .35, 1.4))&see)[0]; tot[0] += n; tot[1] += len(k); nm = D().meshes.new(me.name+'c'); nm.vertices.add(len(k)); nm.vertices.foreach_set('co', v[k].ravel())
        for q, t in (('sc', 'FLOAT'), ('rz', 'FLOAT'), ('ix', 'INT')): nm.attributes.new(q, t, 'POINT').data.foreach_set('value', A[q][k])
        o.data = nm
    print('plants', tot, flush=True)
def make(name):
    reset(); trees.MATS = MATS; UPD.clear(); SG.clear(); a, b = CUTS[name]; T0[0] = a; pe.T0[0] = a; globals()[name](a, b); setup(bounces=4); s = C.scene; c = s.cycles; c.denoising_prefilter = 'FAST'; c.denoising_quality = 'BALANCED'; c.adaptive_min_samples = 3; c.diffuse_bounces = 2 if name in ('s12','s33','s39','s40') else 1; s.frame_start = 1
    for o in D().objects:
        if o.name.startswith(('sign','sb','se','pic')): o.visible_shadow = False
    s.camera.data.clip_end = 20000; clear_lens(a, b); hook()
    if s.get('fc'): face_cam()
    c.transparent_max_bounces = 64 if s.get('fc') else 12; return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True); s.view_layers[0].use_pass_vector = mode != 'still'
    if mode == 'still':
        w, h, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n
        for i, x in enumerate(sys.argv[4].split(',')): t = a+(b-a)*float(x[1:]) if x[0] == '%' else float(x); t1 = time.time(); s.frame_set(int(round(F(t)))); s.render.filepath = out.replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True); print(f'  {name} {t:.2f} {time.time()-t1:.1f}s', flush=True)
    else:
        w, h, n = [int(x) for x in sys.argv[4:7]] if len(sys.argv) > 6 else (720, 1280, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True; im = s.render.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'DWAA' if name in FAST else 'ZIP'; W = sys.argv[7:]; s.frame_step = int(W[2]) if len(W) > 2 else (1 if name in FAST else 2); s.frame_start = int(W[0]) if W else 1; s.frame_end = int(W[1]) if W else int(math.ceil((b-a)*30))+2
        s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)

"""one function per shot. scenes.py <shot> still out.png t[,t..] [w h spp] | render outdir w h spp [f0 f1 step]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets2 import *
import json, inspect
ME = os.path.dirname(os.path.abspath(__file__)); S_ = json.load(open(ME+'/shots.json')); CUTS = S_['cuts']; WD = json.load(open(ME+'/../public/words.json'))
def tm(l, p, k=0): return [a for w, a, e, i in WD if i+1 == l and w.strip("'").startswith(p)][k]
FAST = {'s02','s06','s15','s16','s17','s32','s33','s34','s37','s39','s40','s24','s25','s27','s31'}      # every frame rendered
DAY = dict(rot=200, k=1.0, sun=(44, 150), e=4.6); HZ = lambda L=5600: fog(L, '#b9cbdb', .9)
def day(**k): d = dict(DAY); d.update(k); hdri('day', **d)
def gold(): hdri('gold', 150, 1.7, (27, 128), 5.2, '#ffdcb0')
def dark(): hdri('day', 0, .12, e=0)
def tv(a, b, pyl=True, st=True, bridge_=True, cars_=16, seed=3, v=26, port=True, detail=True, clear=None):
    valley(); [portal(s, y) for y in (-YC, YC) for s in (-1, 1) if port]
    if bridge_: [bridge(y, st, pyl, None, detail) for y in (-YC, YC)]
    if cars_: traffic(cars_, seed, a, b, v=v, clear=clear)
def tvcars(n, a, b, seed=2, W0=0, x=(0, 160), v=24, lamp=.4, kinds=('suv','hatch','sedan')):
    q = np.random.default_rng(seed); LN = (-7.9,-4.1,-.3,3.6); used = []
    for i in range(n):
        L = i % 4; x0 = x[0]+(x[1]-x[0])*(i+q.uniform(.1,.9))/n; roll(car(COL[q.integers(0, 8)], kinds[q.integers(0, 3)], lamp=lamp), [(a-.2, (x0-v*.2, LN[L], 0)), (b+.2, (x0+v*(b-a+.2), LN[L], 0))])
# ------------------------------------------------------------------ 1: a straight line on the map
DM_ = (PUN-MUM)/np.linalg.norm(PUN-MUM); NM = np.array([-DM_[1], DM_[0]]); YM = math.atan2(-DM_[0], DM_[1])      # map looks from Mumbai to Pune
C0 = (tuple(np.r_[MUM-DM_*19+NM*2.5, 23.0]), tuple(np.r_[MUM+DM_*19+NM*1.0, 0.0]))      # first camera = last camera of the reel
def mapbase(): hdri('day', 200, .95, (36, 60), 4.6, ang=1.2); box('far', (5000,5000,.02), (0,0,-.12), simple('#6d8a96', .9, name='farp'), None, 0)
def s01(a, b):
    mapbase(); mapset(); fog(420, '#b9cbdb', .85); pin(MUM, .15, 'मुंबई', None, AMBER, 1.0, YM); pin(PUN, 1.9, 'पुणे', tm(1,'पुणे')-.12, AMBER, 2.7, YM); t0, t1, t2 = tm(1,'सरळ')-.1, tm(1,'मारा')+.15, tm(1,'झालं')-.05; mapline([MUM, PUN], .85, (AMBER, 3.0), t0, t1, lift=.40)
    mapline([MUM, PUN], 2.2, ('#26282b', .0), t2, t2+.55, lift=.58, name='road'); [mapline([MUM+q, PUN+q], .15, ('#f4f2ea', .5), t2+.08, t2+.65, lift=.64, name='edge') for q in (NM*.92, -NM*.92, NM*0)]
    cam([(0, *C0), (1.0, tuple(np.array(C0[0])+[.6,-.3,-.7]), C0[1]), (b, tuple(np.array(C0[0])+[2.6,-1.4,-1.8]), tuple(np.array(C0[1])+[5,-2.7,0]))], 27, 11)
def s41(a, b):   # ends exactly on frame 1 of the reel
    mapbase(); mapset(); fog(420, '#b9cbdb', .85); pin(MUM, .15, 'मुंबई', None, AMBER, 1.0, YM); cam([(a, tuple(np.array(C0[0])+[20,-11,-9]), tuple(np.array(C0[1])+[14,-7.6,1])), (b, *C0)], 27, 11)
def s02(a, b):   # cars at 100
    day(); highway(); q = np.random.default_rng(4)
    for i, (x, l, v, k, c) in enumerate(((8,0,31,'suv',0),(-5,1,33,'sedan',3),(26,-1,29,'hatch',1),(48,1,30,'suv',6),(70,0,28,'sedan',4),(100,-1,28,'hatch',2),(-34,0,36,'suv',5))): roll(car(COL[c % 8], k), [(a-.1, (x, 10.5+l*3.9, 0)), (b+.1, (x+v*(b-a+.2), 10.5+l*3.9, 0))])
    for i in range(5): roll(car(COL[i+2], ('suv','sedan')[i % 2]), [(a-.1, (150+i*34, -10.5+(i % 3-1)*3.9, 0), PI), (b+.1, (150+i*34-30*(b-a+.2), -10.5+(i % 3-1)*3.9, 0), PI)])
    t = tm(1,'शंभरच्या')-.1; v = 30; g = sign([('१००',1.0,WHITE),('किमी/तास',.42,AMBER)], 7.0, (92,20.4,8.6), -PI/2+.12, AMBER, t=t); cyl('po', (92.2,20.4,0), (92.2,20.4,6), .12, simple('#8b9299', .4, .8, name='pole')); HZ(4200); cam([(a, (-16,14.2,3.4), (40,10.5,2.4)), (b, (44,13.4,2.6), (100,11.5,3.4))], 24, 5.6, [(a, 26), (b, 24)])
def s03(a, b):   # the Sahyadri stands up in the way
    mapbase(); t = tm(2,'मध्येच')-.1; mapset(flat=[(t, 0), (t+.9, 1)], step=.11); fog(420, '#b9cbdb', .85); e = (KHO-MUM)/np.linalg.norm(KHO-MUM); nn = np.array([-e[1], e[0]]); X = KHO-e*1.0; mapline([MUM, X], 1.5, ('#26282b', 0), lift=.62, k=.5, name='road'); [mapline([MUM+q, X+q], .11, ('#f4f2ea', .5), lift=.67, k=.5, name='edge') for q in (nn*.62, -nn*.62, nn*0)]; yw = math.atan2(-e[0], e[1]); q = KHO+e*3; sign([('सह्याद्री',1.0,WHITE)], 8.0, (q[0],q[1],8.0), yw, RED, t=tm(2,'सह्याद्रीचा')-.05); P = lambda d, z, s_=0: tuple(np.r_[KHO+e*d+nn*s_, z]); cam([(a, P(-27, 6.8, 2.2), P(0, 2.0)), (b, P(-18, 4.4, 1.6), P(2, 3.9))], 27, 11)
# ------------------------------------------------------------------ 2: the old ghat
def gcars(a, b, L, side=2.6, rev=False, v=6): 
    for i, (s0, k, c) in enumerate(L):
        e = truck(('#b5551f','#1f5f97','#7a2320')[c % 3], ('#e9e4d6','#d8a11f','#e4e7ea')[c % 3]) if k == 't' else car(COL[c % 8], k); along(GP, (-v if rev else v), e, a-.2, b+.2, s0, -side if rev else side, .52 if k == 't' else .34, rev)
GA = lambda x, y: float(GL_*np.argmin(np.hypot(GP[:,0]-x, GP[:,1]-y))/(len(GP)-1))
def s04(a, b):   # hairpins from the air
    day(); ghat(); s0 = GA(-100,-34); gcars(a, b, [(s0+i*17, ('t','suv','t','hatch','t','sedan','t')[i % 7], i) for i in range(9)], v=5); gcars(a, b, [(GA(100,-90)+i*30, ('suv','t','sedan','hatch')[i % 4], i+1) for i in range(5)], v=9, rev=True); gcars(a, b, [(GA(20,34)+i*24, ('t','hatch','suv')[i % 3], i+2) for i in range(6)], v=5)
    sign([('जुना खंडाळा घाट',1.0,WHITE)], 64, (-70,70,108), -.32, RED, t=tm(2,'जुन्या')-.1); HZ(4200); cam([(a, (-176,-205,98), (-104,0,44)), (b, (-150,-178,112), (-88,18,50))], 27, 11)
def s05(a, b):   # tight bend, overloaded truck
    day(sun=(44, 190)); ghat('#b4c47c', gr=5); turf((-150,-15), 24, 150000); k = GA(-146,-8); T = truck('#b5551f', '#d8a11f'); along(GP, 7.0, T, a-.2, b+.3, k-13, 2.2, .52); gcars(a, b, [(k-27,'suv',0),(k-36,'hatch',1),(k-45,'sedan',3)], v=6.6); gcars(a, b, [(k+34,'suv',2)], v=8, rev=True); p = np.array([-146,-8,45.0]); HZ(3600); cam([(a, (-163,-20,48.5), (-137,-14,46.2)), (b, (-161,-22,49.2), (-138,-6,46.6))], 24, 5.6)
def s06(a, b):   # monsoon rockfall
    hdri('storm', 40, .85, (60, 170), .7, '#dfe7ee', 8); ghat(season='#6f8f3c', wet=.75); i = int(np.argmin(np.hypot(GP[:,0]-60, GP[:,1]-36))); p = GP[i]; q = np.random.default_rng(5); t0 = a+.15
    for j in range(46):
        s = float(q.choice([.35,.5,.7,1.1,1.7], p=[.3,.3,.2,.13,.07])); o = boulders([(0,0,0)], [s], rockm('#7d6452', '#4a3a30'), 20+j)[0]; o.data = o.data.copy(); x0 = p[0]+q.uniform(-9, 9); y0 = p[1]+q.uniform(10, 17); z0 = p[2]+q.uniform(11, 22); td = t0+q.uniform(-.5, .9); y1 = p[1]+q.uniform(-4.5, 5); x1 = x0+q.uniform(-2, 2); zf = p[2]+s*.45
        P_ = [(0,(x0,y0,z0)), (.5,((x0*.6+x1*.4),(y0*.55+y1*.45),p[2]+(z0-p[2])*.42)), (.85,(x1,y1+1.0,zf)), (1.0,(x1,y1+.4,zf+s*.8)), (1.15,(x1,y1,zf)), (6,(x1,y1,zf))]
        for u, c in P_: o.location = c; o.keyframe_insert('location', frame=F(td+u)); o.rotation_euler = tuple(np.array([5,3,2])*min(u, 1.15)*(.5+j % 3*.4)); o.keyframe_insert('rotation_euler', frame=F(td+u))
        linear(o)
    [dust((p[0]+x,p[1]+2,p[2]+.3), t0+.5+i_*.15, 4.5, 5, '#8d7a68', 2.0, 3+i_, .5, .5) for i_, x in enumerate((-5,0,5))]; c = car(COL[0], 'suv'); along(GP, 0.001, c, a-.2, b+.2, GA(60,36)-15, 2.4); face_cam_later(); fog(700, '#8f9aa3', .8); cam([(a, (p[0]-27,p[1]-2.6,p[2]+3.4), (p[0]+2,p[1]+3,p[2]+4.2)), (b, (p[0]-25.5,p[1]-2.2,p[2]+3.0), (p[0]+2,p[1]+2,p[2]+3.0))], 25, 5.6)
def face_cam_later(): C.scene['fc'] = 1
def dial(t0, t1, w=4.0, loc=(0,0,0), yaw=0, v0=100, v1=40):
    """speedometer: black bevelled round board with a red needle"""
    def dr(d, Fn, im):
        W = im.size[0]; c = W/2
        for i in range(0, 13):
            v = i*10; a_ = math.radians(220-260*v/120); r0, r1 = W*.44, W*(.36 if v % 20 == 0 else .40); d.line([(c+r0*math.cos(a_), c-r0*math.sin(a_)), (c+r1*math.cos(a_), c-r1*math.sin(a_))], fill='#ffffff' if v > 40 else '#ff5a4a', width=12 if v % 20 == 0 else 6)
            if v % 20 == 0: d.text((c+W*.285*math.cos(a_), c-W*.285*math.sin(a_)), str(v).translate(str.maketrans('0123456789','०१२३४५६७८९')), font=Fn(92), fill='#fff', anchor='mm')
        d.text((c, W*.80), 'किमी/तास', font=Fn(64), fill=AMBER, anchor='mm')
    e = empty('dial', loc, None, (0,0,yaw)); revolve('db', [(.001,.12),(w*.5,.12),(w*.53,.06),(w*.53,-.08),(w*.505,-.13),(w*.49,-.10),(.001,-.10)], simple(BLACK, .25, coat=.7, name='dialb'), e, 72); revolve('dr', [(w*.505,-.14),(w*.53,-.10),(w*.545,-.02),(w*.53,.02)], glow(RED, .9), e, 72); pic(paint('dial', (1024,1024), dr), w*.98, w*.98, (0,-.115,0), (PI/2,0,0), e, 1.0, .4); n = empty('nd', (0,-.17,0), e); prism('nl', [(-w*.05,-w*.012),(w*.40,-w*.003),(w*.40,w*.003),(-w*.05,w*.012)], -.02, .02, glow(RED, 2.4), n, .006); revolve('nc', [(.001,-.05),(w*.045,-.03),(w*.045,.03),(.001,.03)], simple('#c9ccd0', .2, 1, name='chr2'), n, 32); an = lambda v: -math.radians(220-260*v/120); keys(n, 'rotation_euler', [(t0-1, (0,an(v0),0)), (t0, (0,an(v0),0)), (t1, (0,an(v1),0)), (t1+.12, (0,an(v1+4),0)), (t1+.24, (0,an(v1),0))]); return e
def s07(a, b):   # 100 becomes 40: queue behind the truck
    day(sun=(46, 215)); ghat('#b4c47c', gr=5); k = GA(20,-41); gcars(a, b, [(k+22,'t',0),(k+36,'t',1),(k+51,'t',2),(k+11,'suv',0),(k+3,'sedan',3),(k-6,'hatch',1)], v=3.4); gcars(a, b, [(k+70,'suv',6)], v=9, rev=True); i = int(np.argmin(np.hypot(GP[:,0]-20, GP[:,1]+41))); p = GP[i]; turf((p[0]+8,p[1]-4), 26, 150000); t = tm(2,'थेट'); dial(t-.1, tm(2,'चाळीसवर')+.25, 5.0, (p[0]-3,p[1]-4.0,p[2]+8.4), PI/2-.15); HZ(3600); cam([(a, (p[0]+21,p[1]-5.2,p[2]+5.6), (p[0]-14,p[1]-1.0,p[2]+4.2)), (b, (p[0]+18,p[1]-5.2,p[2]+5.0), (p[0]-14,p[1]-1.0,p[2]+4.4))], 25, 8)
# ------------------------------------------------------------------ 3: straight through
def longsec(t0, t1, X=130, top=88, L1=None, hz=lambda x: 0, seed=3, sc=1.0, cars_=False):
    """hill cut lengthwise at y = 0; the bore eats its way from left to right between t0 and t1"""
    xs = np.linspace(-X*1.45, X*1.45, 180); prof = np.interp(np.abs(xs), [0, X*.25, X*.55, X*.86, X*.98, X*1.02, X*1.45], [top, top*.94, top*.70, top*.32, 9, -1.4, -2.2]); st = 15; q = prof+nz(xs, xs*0, 40, 4, seed)*7*(np.abs(xs) < X*.95); f = q/st-np.floor(q/st); q = np.where(np.abs(xs) < X*.97, (np.floor(q/st)+np.where(f < .55, f*.4, .22+(f-.55)*1.733))*st, prof); R = rockface('long', 24); H = 8.4; n = len(xs); i0, i1 = np.argmax(np.abs(xs) < X), n-1-np.argmax(np.abs(xs[::-1]) < X)
    facepoly('up', [(xs[i0]-.1,H)]+[(x, max(z, H+.2)) for x, z in zip(xs[i0:i1+1], q[i0:i1+1])]+[(xs[i1]+.1,H)], [], R); facepoly('lo', [(-X*1.45,-400),(X*1.45,-400),(X*1.45,-1.6),(-X*1.45,-1.6)], [], R); yy = np.concatenate([np.linspace(0, 160, 81), np.linspace(168, 420, 32)]); A, B = np.meshgrid(xs, yy); Z = np.interp(A, xs, q)*(1-.25*np.clip(B/160, 0, 1))+nz(A, B, 34, 5, seed+1)*7*np.clip(B/12, 0, 1)*(np.abs(A) < X*.96); Z = np.where((np.abs(A) > X*.99)&(B < 14), -1.7, Z); gridm('ht', A, B, Z, terrain_mat(cl=24, gr=20)); r = np.random.default_rng(6); nn = 9000; x, y = r.uniform(-X*1.4, X*1.4, nn), r.uniform(1.5, 300, nn); z = map_coordinates(Z, [np.interp(y, yy, np.arange(len(yy))), (x-xs[0])/(xs[1]-xs[0])], order=1); z2 = map_coordinates(Z, [np.interp(y, yy, np.arange(len(yy))), (x+2-xs[0])/(xs[1]-xs[0])], order=1); k = (np.abs(z2-z) < 2.0)&~((np.abs(x) > X*.9)&(y < 20)); forest(np.stack([x, y, z-.2], 1)[k], r.uniform(.35, .75, k.sum()), 'lfo', leaves=900)
    cn = concrete('#cfccc3', 6, 1.2); ar = [(y_, z_) for y_, z_ in arch(8.5, 3.0, H, 24) if y_ >= -.01]; ar = [(0.0, H)]+[p for p in ar if p[0] > .01]; tube_yz('hf', ar, -X, X, cn, None, nx=40); box('rd', (X*2.9,18,.4), (0,9,-.2), asphaltm(5, .8), None, 0); box('rf', (X*2.9,1.2,1.3), (0,.55,-1.0), concrete('#a9a69e', 5, 1.0), None, .05); [box('li', (2.2,.3,.12), (x,1.2,H-.35), glow('#fff3d8', 14), None, 0) for x in np.arange(-X+3, X, 8)]
    for x in np.arange(-X+10, X, 26): o = area((x,3.0,H-.8), 1500, '#fff1d6', 8, (x,3.0,0))
    for d in (0, 7): V = [(x_, 3+d*.6+u, .012) for x_ in np.arange(-X*1.4, X*1.4, 9) for u in (-.1,.1)]
    def pf():
        n_ = N('plug'); c, h = rock_nodes(n_, 24); g = n_.add('NewGeometry'); s = n_.add('SeparateXYZ'); n_.l.new(g.outputs['Position'], s.inputs[0]); v = n_.add('Value')
        for t, x in ((t0, -X-3), (t1, X+3)): v.outputs[0].default_value = x; v.outputs[0].keyframe_insert('default_value', frame=F(t))
        for fc in fcurves(n_.t): [setattr(k_, 'interpolation', 'LINEAR') for k_ in fc.keyframe_points]
        wob = n_.math('MULTIPLY', n_.math('SUBTRACT', n_.noise(.5, 4, .6, g.outputs['Position']), .5), 7.0); n_.p(Base_Color=c, Roughness=.9, Alpha=n_.math('GREATER_THAN', n_.math('ADD', s.outputs[0], wob), v.outputs[0])); n_.bump(h, .9, .5); n_.m['fog'] = 1; return n_.m
    pm = pf(); V = [(-X,0,-1.6),(X,0,-1.6),(X,0,H+.02),(-X,0,H+.02)]; mesh('plug', V, [(0,1,2,3)], pm, None, False)
    return lambda t: -X-3+(2*X+6)*np.clip((t-t0)/(t1-t0), 0, 1)
def s08(a, b):   # why climb at all
    day(sun=(42, 160)); t0 = b-.55; longsec(b+1, b+9); backdrop(-10); k = sign([('?',1.0,RED)], 26, (0,-14,118), 0, RED, t=tm(3,'कशाला')-.1, pad=(.6,.1)); HZ(4200); cam([(a, (-34,-250,62), (-6,0,30)), (b, (-22,-225,46), (-10,0,24))], 27, 11)
def s09(a, b):   # the bore cuts through from side to side
    day(sun=(42, 160)); t1 = tm(3,'खणा')+.1; px = longsec(a+.05, t1, cars_=False); backdrop(-10); r = np.random.default_rng(3)
    for t in np.arange(a+.1, t1, .16): x = px(t); dust((x,-1.5,2.0), t, 4.2, 3, '#b59a80', 1.1, int(t*50) % 97, .5, .3)
    j = jumbo(); [ (setattr(j, 'location', (px(t)-11, 3.6, 0)), j.keyframe_insert('location', frame=F(t))) for t in (a, a+.05, t1, b) ]; linear(j); face_cam_later(); HZ(4200); cam([(a, (-98,-52,11), (-110,0,4.5)), (a+(b-a)*.5, (0,-58,12), (4,0,5)), (b, (92,-66,15), (104,0,7))], 25, 11)
def jumbo(loc=(0,0,0)):
    """drill rig: carrier, cab, three booms, nose +x"""
    e = empty('jum', loc); Y = simple('#e2a414', .35, coat=.5, name='jy', bump=.05); K = simple('#1b1d20', .55, name='jk'); S = simple('#9aa2a8', .3, .9, name='js'); box('ch', (9.5,2.5,1.1), (-2.2,0,1.25), Y, e, .12); box('en', (3.4,2.4,1.5), (-5.2,0,2.4), Y, e, .15); box('cb', (2.2,2.0,1.9), (.6,0,2.6), Y, e, .15); box('gw', (2.0,2.04,.9), (.75,0,2.9), simple('#101820', .05, coat=1, name='dglj'), e, .05); box('rf', (3.0,2.7,.14), (.7,0,3.95), Y, e, .05)
    for x in (-5.2,-1.6,1.4):
        for s in (-1,1): revolve('wh', [(.001,-.22),(.40,-.25),(.72,-.24),(.80,-.12),(.80,.12),(.72,.24),(.40,.25),(.001,.22)], K, e, 32, (x,s*1.35,.80))
    for y, z, ty, tz in ((-.9,2.0,-2.6,3.0),(0,2.6,0,6.2),(.9,2.0,2.6,3.0)): cyl('bm', (2.0,y,z), (6.2,ty*.8,tz), .20, Y, e, 18, .02); cyl('hy', (2.2,y,z-.35), (4.6,ty*.5,(z+tz)/2-.35), .09, S, e, 14, .01); box('fd', (5.6,.26,.30), (8.0,ty,tz+.1), K, e, .03); cyl('dr', (6.0,ty,tz+.35), (11.2,ty,tz+.35), .055, S, e, 12, 0)
    for s in (-1,1): revolve('ll', [(.001,-.05),(.16,0),(.001,.05)], glow('#fff6e0', 30), e, 16, (1.9,s*.8,3.75), (0,0,PI/2))
    bake(e); return e
# ------------------------------------------------------------------ 4: the valley opens
def s10(a, b):   # out of the first tunnel, into nothing
    day(rot=160, sun=(44,170)); valley(); [portal(s, y) for y in (-YC, YC) for s in (-1, 1)]; t = tm(4,'डोंगरच')-.15; stub(); [area((x,YC,8.6), 5200, '#fbf6ea', 9, (x,YC,0)) for x in range(-460, -350, 18)]; sign([('१.७ किमी',1.0,WHITE)], 10.5, (-353,YC,6.0), -PI/2, AMBER, t=tm(4,'दीड')-.1, out=t-.25); HZ(); cam([(a, (-465,YC-1,3.4), (-300,YC,3.2)), (t, (-385,YC-1,3.4), (-250,YC,1.5)), (b, (-340,YC-1,4.6), (-120,YC-8,-18))], 23, 8, [(a, 60), (b, 100)])
def stub(x1=-306):
    """road that ends in the air, rebar sticking out"""
    for y in (-YC, YC): deck(-XP, x1, y); m = simple('#6b4630', .7, .5, name='reb'); q = np.random.default_rng(3); [cyl('rb', (x1-.2,y+u,z), (x1+q.uniform(.9,2.4),y+u+q.uniform(-.2,.2),z+q.uniform(-.5,.2)), .035, m, None, 6, 0) for u in np.linspace(-12.6, 12.6, 40) for z in (-.3,-.5)]; box('br', (.5,DW-1.6,.9), (x1-1.2,y,.45), simple('#e24a2a', .5, name='barr'), None, .04)
def s11(a, b):   # Tiger Valley; the road hangs in the air
    day(rot=160, sun=(44,200)); valley(); [portal(s, y) for y in (-YC, YC) for s in (-1, 1)]; stub(); sign([('टायगर व्हॅली',1.0,WHITE)], 118, (10,60,40), -1.05, SKY, t=tm(4,'टायगर')-.1, out=tm(4,'रस्ता')-.6); t = tm(4,'रस्ता')-.1; HZ(); cam([(a, (-352,-150,72), (-60,40,-45)), (t, (-322,-128,34), (-150,20,-30)), (b, (-262,-92,10), (-318,-8,-3))], 27, 11)
def wipe_road(P, w, col, t0, t1, es=2.0):
    P = np.array(P, float); T, Nn = frame(P); n = len(P); V = np.empty((2*n, 3)); V[0::2] = P+Nn*w/2; V[1::2] = P-Nn*w/2; o = mesh('wr', V, [(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)], None, None, True, uv=[c for i in range(n-1) for c in ((i/(n-1),0),((i+1)/(n-1),0),((i+1)/(n-1),1),(i/(n-1),1))]); o['uvok'] = 1; o.visible_shadow = False; m = N('wrm'); s = m.add('SeparateXYZ'); m.l.new(m.coord('UV'), s.inputs[0]); v = m.add('Value')
    for t, x in ((t0, 0), (t1, 1.001)): v.outputs[0].default_value = x; v.outputs[0].keyframe_insert('default_value', frame=F(t))
    ed = m.math('GREATER_THAN', m.math('ABSOLUTE', m.math('SUBTRACT', s.outputs[1], .5)), .36); m.p(Base_Color=m.mix(ed, srgb('#2b2d30'), srgb(col)), Emission_Color=srgb(col), Emission_Strength=m.math('MULTIPLY', ed, es), Roughness=.6, Alpha=m.math('LESS_THAN', s.outputs[0], v.outputs[0])); m.m['fog'] = 1; o.data.materials.append(quiet(m.m)); return o
def s12(a, b):   # down and up again: the same ghat
    day(rot=160, sun=(48,200)); valley(); [portal(s, y) for y in (-YC, YC) for s in (-1, 1)]; stub(); K = [(-306,10)]
    for i, x in enumerate(np.linspace(-292, -60, 8)): K.append((x, (-130 if i % 2 == 0 else 40)))
    K.append((0,-50))
    for i, x in enumerate(np.linspace(60, 292, 8)): K.append((x, (40 if i % 2 == 0 else -130)))
    K.append((318,-20)); P, _ = smooth_path([(x, y, 0) for x, y in K], 1400); z = np.maximum.reduce([vh(P[:,0]+dx, P[:,1]+dy) for dx in (-6,0,6) for dy in (-6,0,6)]); P[:, 2] = gaussian_filter(z, 6)+7.5; wipe_road(P, 13, RED, a+.1, tm(4,'तोच')-.05, 2.2); sign([('पुन्हा तोच घाट!',1.0,WHITE)], 150, (0,70,30), 0, RED, t=tm(4,'पुन्हा')-.1); HZ(); cam([(a, (-60,-520,170), (-30,0,-48)), (b, (0,-500,215), (0,0,-46))], 22, 11)
# ------------------------------------------------------------------ 5: the bridge goes up
def rise(o, t, d=1.5, dz=-196): keys(o, 'location', [(t-9, (o.location[0],o.location[1],dz)), (t, (o.location[0],o.location[1],dz)), (t+d, tuple(o.location))])
def s13(a, b):   # two pairs of towers rise out of the valley
    day(rot=160, sun=(44,150)); valley(); [portal(s, y) for y in (-YC, YC) for s in (-1, 1)]; stub(); t = tm(5,'दोन्ही')-.45; tq = tm(5,'लहान')-.35; cp = concrete('#8f979c', 8, .9)
    for i, x in enumerate(np.linspace(-250, 250, 11)):
        for y in (-YC, YC): z = float(vh(np.array([x]), np.array([y]))[0]); o = box('sp', (5,9,-z), (x,y,z/2), cp, None, .3); z0 = z*1.5-6; keys(o, 'location', [(a-9, (x,y,z0)), (tq+i*.03, (x,y,z0)), (tq+.55+i*.03, (x,y,z/2)), (t-.45, (x,y,z/2)), (t+.10, (x,y,z0))])
    for i, (x, y) in enumerate(((-PX,-YC),(-PX,YC),(PX,-YC),(PX,YC))): p = pylon(x, y); rise(p, t+i*.10, 1.35); [dust((x+q*14,y-10,ZB+6), t+.1+i*.1, 15, 4, '#b79f86', 2.2, i*7+q+5, .45, .5) for q in (-1,1)]
    face_cam_later(); HZ(); cam([(a, (-270,-385,-10), (-40,0,-40)), (b, (-250,-400,40), (-30,0,-18))], 24, 11)
def apartment(loc, h=182, w=34, d=26):
    """sixty floors"""
    e = empty('apt', loc); m = wall('#d9d2c4', .12, (4.2, h/60), '#33424f', .8); box('b1', (w,d,h), (0,0,h/2), m, e, 0); [box('b2', (w*.30,d+5,h-3), (s*w*.27,0,(h-3)/2), m, e, 0) for s in (-1,1)]; sl = simple('#efeae0', .7, name='slab'); [box('sl', (w*.34,d+8.2,.35), (s*w*.27,0,i*h/60), sl, e, 0) for i in range(1, 60) for s in (-1,1)]; box('rt', (w+1.5,d+6,1.6), (0,0,h), sl, e, 0); box('lm', (10,10,7), (0,0,h+3), sl, e, 0); bake(e); return e
def s14(a, b):   # as tall as sixty storeys, 182 m
    day(rot=160, sun=(44,165)); valley(); [portal(s, y) for y in (-YC, YC) for s in (-1, 1)]; stub(); [pylon(x, y) for x in (-PX, PX) for y in (-YC, YC)]; ap = apartment((-PX-58,-YC-34,ZB-4)); t = a+.02; keys(ap, 'scale', [(t-.03, (1,1,.001)), (t, (1,1,.001)), (t+.75, (1,1,1))]); g = tm(5,'१८२')-.55; e = empty('ga', (-PX+34,-YC-22,ZB)); m = glow(AMBER, 2.6); cyl('gl', (0,0,0), (0,0,182), .7, m, e, 12); [box('tk', (9 if i in (0, 13) else 4,.9,.9), (0,0,i*14), m, e, 0) for i in range(14)]; keys(e, 'scale', [(g-.03, (1,1,.001)), (g, (1,1,.001)), (g+.7, (1,1,1))]); sign([('६० मजले',1.0,WHITE)], 46, (-PX-58,-YC-56,ZB+202), -.35, WHITE, t=tm(5,'मजली')-.05); sign([('१८२ मीटर',1.0,AMBER)], 58, (-PX+40,-YC-26,ZB+204), -.35, AMBER, t=tm(5,'१८२')+.05); HZ(); cam([(a, (-284,-350,-40), (-168,-20,-16)), (b, (-262,-352,-22), (-156,-20,2))], 26, 11)
def s15(a, b):   # stays shoot out, deck pieces hang from them
    day(rot=160, sun=(44,150)); valley(); [portal(s, y) for y in (-YC, YC) for s in (-1, 1)]; t0 = tm(5,'केबल्स')-.35; t1 = tm(5,'टांगा')-.05
    for y in (-YC, YC):
        e = empty('br', (0,0,0)); [pylon(x, y, e) for x in (-PX, PX)]; [pier(s*x, y, e) for s in (-1,1) for x in (284, 322)]; deck(-XP, -282, y, e); deck(282, XP, y, e); [deck(s*PX-13, s*PX+13, y, e) for s in (-1,1)]
        for i in range(15):
            t = t0+(t1-t0)*i/15
            for s in (-1, 1):
                c = stays(s*PX, y, e, only=(i,)); vis(c, [(a-9, False), (t, True)])
                for sx in (-1, 1):
                    p0, p1 = (13+(i-.001)*(9.3 if sx == -s else 8.1), 13+(i+1)*(9.3 if sx == -s else 8.1)); xa, xb = sorted((s*PX+sx*p0, s*PX+sx*p1)); xa, xb = max(xa, -282), min(xb, 282)
                    if sx == -s: xa, xb = (max(xa, 0), xb) if s > 0 else (xa, min(xb, 0))
                    if xb-xa < .5: continue
                    d = deck(xa, xb, y, e, kerbs=True, name='seg'); bake(d); vis(d, [(a-9, False), (t-.02, True)]); keys(d, 'location', [(t-.03, (0,0,-34)), (t+.42, (0,0,0))])
    g = t1-.35; sign([('६५० मीटर',1.0,AMBER)], 92, (0,-66,34), -.30, AMBER, t=tm(5,'६५०')-.05); HZ(); cam([(a, (-245,-285,62), (-100,0,8)), (b, (-235,-420,96), (-20,0,-8))], 24, 11)
def s16(a, b):   # hero
    day(rot=160, sun=(40,140)); tv(a, b, cars_=22); HZ(); cam([(a, (-392,-150,96), (-60,6,10)), (b, (-352,-205,74), (-50,4,8))], 30, 11)
# ------------------------------------------------------------------ 6: the big hill
def s17(a, b):   # over the deck towards the twin portals
    day(rot=160, sun=(44,190)); tv(a, b, cars_=14, v=24); HZ(); cam([(a, (150,-4,38), (344,0,12)), (b, (232,0,26), (350,0,13))], 26, 11)
def s18(a, b):   # nine kilometres
    day(sun=(42, 160)); t1 = tm(6,'लागतो')+.05; px = longsec(a+.05, t1, 175, 118, seed=8); backdrop(-10)
    for t in np.arange(a+.1, t1, .2): dust((px(t),-1.5,2.0), t, 5, 3, '#b59a80', 1.1, int(t*50) % 97, .5, .3)
    m = glow(AMBER, 2.6); e = empty('dm', (-175,-6,-13)); cyl('dl', (0,0,0), (350,0,0), .55, m, e, 10); [box('de', (1.1,1.1,9), (x,0,0), m, e, 0) for x in (0, 350)]; keys(e, 'scale', [(a, (.001,1,1)), (t1, (1,1,1))]); sign([('९ किमी',1.0,AMBER)], 62, (0,-12,-34), 0, AMBER, t=tm(6,'नऊ')-.05); face_cam_later(); HZ(4200); cam([(a, (-90,-300,60), (-50,0,14)), (b, (0,-430,80), (0,0,8))], 24, 11)
def s19(a, b):   # two lanes, one breakdown, everything stops
    dark(); W, H = 5.4, 6.6; tunnel(-60, 190, 1.0, False, W, H, 2.4, True, True); t = tm(6,'एक')-.1; bc = car('#8f1a16', 'hatch', (7.5,-2.2,0), PI, .1); q = np.random.default_rng(2)
    am = N('haz'); am.p(Base_Color=srgb('#ff9a1a'), Emission_Color=srgb('#ff8a10')); s = am.b.inputs['Emission Strength']
    for i, tt in enumerate(np.arange(a, b+.4, .36)): s.default_value = 26 if i % 2 == 0 else .2; s.keyframe_insert('default_value', frame=F(tt)); s.default_value = 26 if i % 2 == 0 else .2; s.keyframe_insert('default_value', frame=F(tt+.33))
    am = quiet(am.m); [ell_h((7.5+x,-2.2+y,.70), .11, am) for x in (-1.80,1.80) for y in (-.72,.72)]; [sm for sm in ()]; smoke([(5.6,-2.2,1.2),(5.7,-2.1,1.4),(5.8,-2.3,1.6),(5.6,-2.2,1.9)], a-.8, b+.5, '#d8d6d2', .55, (.9,1.5), (.1,0,.55), 2.2, 4)
    x = 13.5
    for i in range(22):
        l = -2.2 if i % 2 == 0 else 2.2; k = ('suv','hatch','sedan')[q.integers(0, 3)]; v = car(COL[q.integers(0, 8)], k, lamp=1.0); x0 = x+(1.2 if i % 2 else 0); st = 16+i*3; roll(v, [(a-.5, (x0+st*1.0, l, 0), PI), (t+.9+i*.05, (x0, l, 0), PI)]) if i < 14 else roll(v, [(a-.5, (x0+st, l, 0), PI), (t+1.4+i*.05, (x0, l, 0), PI)]); x += 6.4 if i % 2 else 0
    prism('tri', [(-.32,0),(.32,0),(0,.55)], -.02, .02, glow('#ff2a1a', 1.5), None, .02, (3.4,-1.7,.05), (0,0,PI/2)); face_cam_later(); fog(260, '#8a8478', .35); cam([(a, (-1.2,-.4,2.3), (10,-.9,1.4)), (b, (-6.0,.2,3.7), (26,.1,1.2))], 23, 5.6)
def ell_h(loc, r, m): o = revolve('hz', [(.001,-r),(r*.8,-r*.5),(r,0),(r*.8,r*.5),(.001,r)], m, None, 14, loc); return o
def pluck(xo, t0, t1, rad=15):
    """rock in front of a bore that opens from the centre outwards"""
    n = N('plk'); c, h = rock_nodes(n, 26); g = n.add('NewGeometry'); d = n.add('VectorMath', operation='DISTANCE'); n.l.new(g.outputs['Position'], d.inputs[0]); d.inputs[1].default_value = (xo,0,3.2); v = n.add('Value')
    for t, x in ((t0, -1), (t1, rad)): v.outputs[0].default_value = x; v.outputs[0].keyframe_insert('default_value', frame=F(t))
    w = n.math('MULTIPLY', n.math('SUBTRACT', n.noise(.7, 4, .6, g.outputs['Position']), .5), 5.0); n.p(Base_Color=c, Roughness=.9, Alpha=n.math('GREATER_THAN', n.math('ADD', d.outputs['Value'], w), v.outputs[0])); n.bump(h, .9, .5); A = off(arch(), 3.0); n.m['fog'] = 1; o = facepoly('pk', [(xo+x, z) for x, z in A]+[(xo+A[-1][0],-2.6),(xo+A[0][0],-2.6)], [], n.m, -.55); o.visible_shadow = False
def dimx(x0, x1, z, y, lab, t, col=AMBER, w=15):
    e = empty('dx', (x0,y,z)); m = glow(col, 2.6); cyl('l', (0,0,0), (x1-x0,0,0), .16, m, e, 10); [box('q', (.32,.32,2.4), (x,0,0), m, e, 0) for x in (0, x1-x0)]; keys(e, 'scale', [(t-.03, (.001,.001,.001)), (t, (.001,1,1)), (t+.4, (1,1,1))]); vis(e.children[0], [(-9+t, False), (t, True)]); sign([(lab,1.0,col)], w, ((x0+x1)/2,y-1,z-4.4), 0, col, t=t+.2)
def s20(a, b):   # one, two, 23 m each
    day(sun=(44, 160)); cutblock(lake=True); [bore(s*TX_, t=(a,b), seed=4+s) for s in (-1,1)]; backdrop(); t = tm(7,'एक')-.2; t2 = tm(7,'दोन')-.1; pluck(-TX_, t, t+.6); pluck(TX_, t2, t2+.6); [dust((x,-2,4), tt+.1, 8, 6, '#a08a78', 1.8, 5, .5, .4) for x, tt in ((-TX_, t), (TX_, t2))]; g = tm(7,'प्रत्येकी')+.1; [dimx(s*TX_-11.6, s*TX_+11.6, -4.5, -1.5, '२३ मीटर', tm(7,'२३')-.15+(.12 if s > 0 else 0), AMBER, 17) for s in (-1,1)]; face_cam_later(); HZ(); cam([(a, (-6,-104,18), (-4,0,10)), (b, (3,-108,9), (0,0,3))], 26, 11)
def lanebar(y, t, col, lab, x=24, w=3.6):
    e = empty('lb', (0,y,.02)); m = pmat(('lane', col), lambda: quiet((lambda n: (n.p(Base_Color=srgb(col), Emission_Color=srgb(col), Emission_Strength=.10, Alpha=.20, Roughness=.5), n.m)[1])(N('lane')))); mesh('l', [(2,-w/2,0),(140,-w/2,0),(140,w/2,0),(2,w/2,0)], [(0,1,2,3)], m, e, False); keys(e, 'scale', [(t-.03, (.001,1,1)), (t, (.001,1,1)), (t+.35, (1,1,1))])
    sign([(lab, 1.0, col)], 2.6 if len(lab) < 3 else 4.3, (x,y,2.3 if len(lab) < 3 else 5.7), -PI/2, col, t=t+.12)
def s21(a, b):   # four lanes and an emergency lane
    dark(); tunnel(-20, 330, t=(a,b)); t = tm(7,'चार')-.35; [lanebar(y, t+i*.13, AMBER, l) for i, (y, l) in enumerate(((3.6,'१'),(-.3,'२'),(-4.1,'३'),(-7.9,'४')))]; lanebar(7.7, tm(7,'इमर्जन्सी')-.1, RED, 'इमर्जन्सी', 30, 4.0); tvcars(7, a, b, 5, x=(70, 220), v=20); cam([(a, (-10,-.5,6.0), (40,-.3,1.6)), (b, (-4,-.2,5.2), (40,-.1,2.0))], 22, 8)
def s22(a, b):   # among the widest anywhere
    dark(); tunnel(-40, 360, t=(a,b)); tvcars(16, a, b, 8, x=(4, 240), v=27); sign([('जगातल्या सर्वात रुंद',.62,WHITE),('बोगद्यांपैकी एक',.62,AMBER)], 13.0, (84,-.5,5.6), -PI/2, AMBER, t=tm(7,'सर्वात')-.1); cam([(a, (-14,6.5,1.5), (40,-3,3.4)), (b, (32,3.0,2.1), (100,-1,3.4))], 21, 5.6, [(a, 26), (b, 34)])
# ------------------------------------------------------------------ 8: a lake on its head
def s23(a, b):   # skim the lake, sink below it
    day(sun=(40, 160)); cutblock(); [bore(s*TX_, t=(a,b), seed=6+s) for s in (-1,1)]; backdrop(); t = tm(8,'डोक्यावर'); sign([('लोणावळा तलाव',1.0,SKY)], 40, (0,-3,63), 0, SKY, t=tm(8,'लोणावळ्याचा')-.1); HZ(); cam([(a, (-4,-52,57.5), (0,60,48)), (a+(t-a)*.55, (-3,-72,55), (0,30,46)), (t+.35, (0,-128,34), (0,0,29)), (b, (2,-136,33), (0,0,29))], 27, 11)
def CLR(): return pmat(('clr',), lambda: quiet((lambda n: (n.p(Base_Color=srgb('#c4d8de'), Roughness=.03, Coat_Weight=.9, Specular_IOR_Level=.8, Emission_Color=srgb('#b9d6de'), Emission_Strength=.10, Alpha=.8), n.m)[1])(N('clr'))))
def leak(a, b, pts, n=16, r=.011, floor=0.0):
    """water dripping from the crown: thin streaks that fall with gravity (longer as they speed up) and a small splash below"""
    q = np.random.default_rng(5); th = np.linspace(0, 2*PI, 7)[:-1]; zz = (-1, -.8, -.35, .3, .8, 1); rr = (.05, .75, 1, .7, .3, .03); V = [(rr[k]*math.cos(t), rr[k]*math.sin(t), zz[k]) for k in range(6) for t in th]; Q = [(k*6+m, k*6+(m+1) % 6, (k+1)*6+(m+1) % 6, (k+1)*6+m) for k in range(5) for m in range(6)]
    base = mesh('drip', V, Q, CLR(), None, True); base.location = (0,0,-90)
    for x, y, z in pts:
        T = math.sqrt(2*(z-floor)/9.8)
        for k in range(n):
            o = base.copy(); C.collection.objects.link(o); per = T*q.uniform(1.0, 1.25); ph = (k+q.uniform(-.3, .3))/n*per; dx, dy = q.normal(0, .10, 2)*(1 if k % 3 else 2.2); rk = r*q.uniform(.7, 1.5)
            for f in range(int(F(a))-1, int(F(b))+3):
                t = ((f/30+ph) % per); v = 9.8*t; L = .05+v*.022; zc = z-4.9*t*t; hid = t > T; o.location = (x+dx*(.5+.5*t/T), y+dy*(.5+.5*t/T), -90 if hid else max(floor+L, zc)); o.scale = (rk, rk, L*1.25); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        spray((x, y, floor+.02), a-.5, b+.1, 40, 14, (0,0,1.5), .55, 9.8, .3, .012, None, int(x*7), CLR(), spread=.12)
def s24(a, b):   # water finds a way in
    dark(); tunnel(-10, 220, .8, wet=.72, t=(a,b)); t = tm(8,'गळती')-1.1; A = arch(); pts = [(8,2.4,9.2),(13,-4.2,8.6),(17,6.2,7.9),(22,-.5,9.4),(28,-7.6,7.0),(34,3.0,9.1)]; leak(max(a, t)+.0, b, pts, 34, .019); D_ = lambda: 0
    wetp = pmat(('stain',), lambda: (lambda n: (n.p(Base_Color=srgb('#2f3a3c'), Roughness=.10, Coat_Weight=.6, Alpha=n.math('MULTIPLY', n.ramp(n.noise(.9, 5, .7, n.coord('Object')), .46, .60), .55)), n.m)[1])(N('stain'))); strip([(y*.996, z*.996) for y, z in A[4:-4]], 4, 40, wetp, None, 8, 'stn'); tvcars(3, a, b, 7, x=(46, 90), v=9); cam([(a, (-4,-1.5,2.0), (18,0,7.0)), (b, (1.5,-.8,1.8), (22,0,5.0))], 22, 4, [(a, 17), (b, 15)])
def s25(a, b):   # swimming pool
    dark(); tunnel(-30, 220, .9, t=(a,b), fans=True); n = N('pool'); q = n.add('Mapping'); n.l.new(n.add('TexCoord').outputs['Object'], q.inputs[0])
    for tt, v in ((a-1, (0,0,0)), (b+1, (1.1,.5,.8))): q.inputs['Location'].default_value = v; q.inputs['Location'].keyframe_insert('default_value', frame=F(tt))
    w1 = n.noise(.55, 4, .55, q.outputs[0]); w2 = n.noise(2.1, 3, .55, q.outputs[0]); n.p(Base_Color=srgb('#0c5566'), Roughness=.05, Specular_IOR_Level=.6, Emission_Color=srgb('#0a4a5a'), Emission_Strength=.06); n.bump(n.math('ADD', w1, n.math('MULTIPLY', w2, .4)), .55, .30); W = box('wt', (260,23.4,.4), (95,0,0), quiet(n.m), None, 0); keys(W, 'location', [(a, (95,0,.5)), (a+(b-a)*.45, (95,0,2.0)), (b, (95,0,2.25))]); r = np.random.default_rng(3)
    lv = lambda t: float(np.interp(t, [a, a+(b-a)*.45, b], [.7, 2.2, 2.45]))
    for i, (x, y, yaw) in enumerate(((11,-4,.5),(17,3.6,2.4),(25,-1.5,-.7),(33,6,1.0),(38,-7,2.9))):
        e, _ = car(COL[(i*3) % 8], ('suv','sedan','hatch')[i % 3])
        for t in np.arange(a-.1, b+.2, .2): e.location = (x+.25*math.sin(t*.9+i),y,lv(t)-.98+.10*math.sin(t*2.1+i*1.7)); e.rotation_euler = (.06*math.sin(t*1.7+i),.10*math.sin(t*1.5+i*2)+.05,yaw+.05*math.sin(t+i)); e.keyframe_insert('location', frame=F(t)); e.keyframe_insert('rotation_euler', frame=F(t))
    g = empty('ring', (0,0,0)); rw, rr = simple('#f2f0ea', .3, coat=.4, name='rw'), simple('#d8321e', .3, coat=.4, name='rr'); nseg = 48; [mesh('tr', [((.62+.19*math.cos(v))*math.cos(u),(.62+.19*math.cos(v))*math.sin(u),.19*math.sin(v)) for u in np.linspace(k*PI/4, (k+1)*PI/4, 9) for v in np.linspace(0, 2*PI, 20)], [(i*20+j,i*20+j+1,(i+1)*20+j+1,(i+1)*20+j) for i in range(8) for j in range(19)], (rr, rw)[k % 2], g, True, angle=80) for k in range(8)]
    for t in np.arange(a-.1, b+.2, .2): g.location = (6.6,1.2,lv(t)+.06+.05*math.sin(t*2.4)); g.rotation_euler = (.08*math.sin(t*2),.1*math.sin(t*1.8),t*.3); g.keyframe_insert('location', frame=F(t)); g.keyframe_insert('rotation_euler', frame=F(t))
    leak(a-1, b, [(13,-1,9.3),(22,5,8.4),(28,-6,7.8)], 22, .018, floor=2.1); cam([(a, (0,-1.5,4.0), (18,0,2.4)), (b, (1.4,-.8,4.2), (18,0,2.7))], 22, 5.6, [(a, 14), (b, 13)])
# ------------------------------------------------------------------ 9: layers
def lit_layers(): hdri('day', 200, .55, (50, 205), 2.2); area((-5,-12,9), 5200, '#fff2de', 5, (7,8,6)); area((0,14,5), 2600, '#fff0d8', 4, (8,14,6)); box('fl', (40,90,1), (0,25,-.55), asphaltm(5, .7), None, 0)
LAY = [('rock','बेसाल्ट दगड','#e6c98c'),('shot','शॉटक्रीट','#cfd3d6'),('fleece','ड्रेनेज फ्लीस',WHITE),('memb','मेंब्रेन',SKY),('lin','काँक्रीट अस्तर',AMBER)]
def s26(a, b):   # layer after layer
    lit_layers(); O = layers(step=3.0); q0 = tm(9,'अनेक')-.25; T = [a-.5, q0, q0+.33, q0+.66, q0+1.0]
    for (k, l, c), t, i in zip(LAY, T, range(5)):
        if i: o = O[k]; keys(o, 'location', [(t-.03, (0,26,0)), (t+.42, (0,0,0))]); vis(o, [(a-9, False), (t-.02, True)])
        a_ = (2.6, 1.75, 1.12, .98, 0)[i]; ang = math.radians((38, 44, 52, 62, 74)[i]); R_ = 11.6+a_-1.0; sign([(l,1.0,c)], 2.3+i*.42, (R_*math.cos(ang)-1.0, i*3.0-.7, 3.2+(0,0,-1.7,.2,-1.9)[i]+(R_-5.2)*math.sin(ang)*1.02+(.3)), -.42, c, t=(tm(9,'बेसाल्ट')-.1 if i == 0 else t+.18))
    vis(O['rebar'].children[0] if O['rebar'].children else O['rebar'], [(a-9, False), (T[4]-.1, True)]); cam([(a, (-5.0,-13.5,3.4), (7.0,6,6.6)), (b, (-2.6,-12.0,3.8), (7.4,6,7.2))], 23, 8, [(a, 17), (b, 16)])
def s27(a, b):   # seepage runs behind the sheet into the side drain
    hdri('day', 200, .5, (50, 205), 1.6); R = rockface('close2', 7); W = 3.2; box('bw', (14,.3,24), (-5,9.2,6), panelm(), None, 0)
    # section through the foot of the wall, x to the right = into the rock
    foot = lambda d, z0=-1.2, z1=9: [(d+.05*math.sin(z*1.3), z) for z in np.linspace(z0, z1, 24)]
    def slab_(x0, x1, y0, m, z0=-1.2, z1=9): V = foot(x0, z0, z1)+foot(x1, z0, z1)[::-1]; return prism('sl', V, y0, 9, m, None, .02, angle=40)
    prism('rk', [(2.4,-14),(9,-14),(9,9),(2.4,9)], 0, 9, R, None, .03); slab_(1.85, 2.42, -.10, pbrm('rough_concrete', 2.0, '#8f8d88', 1, 1.0, .10, .2, .85)); slab_(1.70, 1.87, -.18, pbrm('rough_concrete', .7, '#f3f2ec', 1, .35, .01, .1, 1.35, .95)); slab_(1.58, 1.71, -.26, membm()); slab_(.55, 1.58, -.34, concrete('#d2d0c8', 3, 1.3)); prism('fl', [(-7,-1.6),(.56,-1.6),(.56,-.35),(-7,-.35)], -.34, 9, concrete('#bdbab0', 3, 1.2), None, .03); prism('rdd', [(-7,-.36),(.2,-.36),(.2,-.12),(-7,-.12)], -.36, 9, asphaltm(2, .7), None, .02); prism('ft', [(-9,-14),(2.42,-14),(2.42,-1.2),(1.9,-1.2),(1.9,-1.6),(-7,-1.6)], -.05, 9, R, None, .03)
    G = simple('#e9ecec', .3, coat=.3, name='pvc'); revolve('pi', [(.40,-1.0),(.50,-1.0),(.50,9),(.40,9),(.40,-1.0)], G, None, 48, (1.12,0,-2.05)); wm = water('#1577a8', '#3aa9d6', .05, 2.0, (a, b), .5); q = [(1.12+.40*math.cos(t), -2.05+.40*math.sin(t)) for t in np.linspace(PI+.25, 2*PI-.25, 16)]; prism('wt', q, -1.02, 8.5, wm, None, 0)
    drops([(2.3,-.32,8.4),(1.80,-.34,7.4),(1.79,-.34,4),(1.80,-.34,.5),(1.78,-.34,-1.0),(1.45,-.4,-1.6),(1.2,-.5,-2.0)], a-1, b+.5, 26, .075, 3.4, 2, .035); [drops([(4.6+i*.6,-.12,7.6-i*2.6),(3.2,-.14,6.4-i*2.4),(2.3,-.2,5.7-i*2.3),(1.8,-.34,5.0-i*2.2)], a-1, b+.5, 7, .06, 2.0, 5+i, .06) for i in range(3)]; spray((1.12,-1.05,-2.25), a-.8, b, 40, 9, (0,-1.1,-.1), .16, 9.8, .7, .045, None, 4, spread=.09)
    sign([('मेंब्रेन',1.0,SKY)], 2.3, (-1.3,-1.0,5.0), .05, SKY, t=a+.15); cyl('ld', (-.2,-.8,5.0), (1.6,-.32,4.6), .03, glow(SKY, 2)); t = tm(9,'चॅनेल्समधून')-.1; sign([('साइड ड्रेन',1.0,GREEN)], 2.3, (-.75,-1.4,-2.1), .05, GREEN, t=t); sign([('झिरपणारं पाणी',1.0,WHITE)], 3.3, (3.6,-.9,8.3), -.05, SKY, t=tm(9,'झिरपणारं')-.1); area((-3,-9,6), 1500, '#fff2de', 4, (1.5,0,2)); cam([(a, (.3,-12.8,4.6), (1.1,0,4.2)), (tm(9,'बाजूच्या'), (.3,-12.0,3.4), (1.1,0,3.0)), (b, (.1,-9.8,.6), (.9,0,.4))], 24, 8)
def s28(a, b):   # concept: the sheet itself
    lit_layers(); O = layers(step=3.0); r = np.random.default_rng(4); V, Fc = ico(3); P = []
    A = off(arch(11.6,3.2,9.6,60), .98)
    for i in range(260): u = r.uniform(.52, .97); k = int(u*59); p, q = np.array(A[k]), np.array(A[k+1] if k < 59 else A[k]); y = r.uniform(9.1, 11.6); s = r.uniform(.03, .085); P.append((p[0]*.998, y, p[1]*.998, s))
    P = np.array(P); merged('bd', V, Fc, TRS(P[:, :3], P[:, 3:4]*np.array([1,1,1.25])), drop_mat()); cam([(a, (-1.2,-1.8,4.4), (8.4,10.8,7.0)), (b, (.6,.4,4.6), (8.8,10.8,7.0))], 25, 4, [(a, 14.5), (b, 12.5)])
def s29(a, b):   # lake above, dry below
    day(sun=(40, 160)); cutblock(); [bore(s*TX_, t=(a,b), seed=16+s, v=24) for s in (-1,1)]; backdrop(); sign([('आत एक थेंबही नाही',1.0,WHITE)], 38, (0,-4,21), 0, GREEN, t=tm(9,'थेंबही')-.3); HZ(); cam([(a, (10,-140,44), (0,0,27)), (b, (-6,-112,24), (0,0,14))], 27, 11)
# ------------------------------------------------------------------ 10: smoke and fire
def pts_(n, x, y, z, seed): q = np.random.default_rng(seed); return np.stack([q.uniform(*x, n), q.uniform(*y, n), q.uniform(*z, n)], 1)
def s30(a, b):   # exhaust fills the tube
    dark(); tunnel(-20, 260, .85, fans=False, t=(a,b)); tvcars(18, a, b, 12, x=(8, 150), v=3.0, lamp=1.0); t = tm(10,'धूर')-1.6; smoke(pts_(100, (7, 80), (-10, 10), (1.2, 8.2), 3), a-.3, b+3.5, '#5f574c', .95, (6, 12), (.5,0,.15), 1.5, 5, (.36, .1)); smoke(pts_(26, (6, 24), (-9, 9), (.6, 3.0), 9), a-.3, b+2, '#5e574e', .55, (3, 6), (.3,0,.5), 1.9, 6, (.5, .1)); face_cam_later(); fog(48, '#6b6358', .34); cam([(a, (-4,-1,2.6), (40,-1,3.4)), (b, (-1,-.8,2.4), (40,-1,3.8))], 22, 5.6)
def s31(a, b):   # one car on fire
    dark(); tunnel(-20, 260, .55, fans=False, t=(a,b)); e, _ = car('#8d9296', 'sedan', (13,-1.5,0), .25); fire((14.2,-1.2,.85), 2.3, (a,b), 9, 3); fire((12.4,-1.6,1.35), 1.6, (a,b), 5, 8); smoke(pts_(40, (12, 16), (-3, 1), (2.6, 4.2), 4), a-1.2, b+1.5, '#1c1a19', .85, (2.2, 4.2), (1.3,0,1.9), 2.6, 7, (.15, .2)); smoke(pts_(30, (14, 60), (-10, 10), (6.5, 9.0), 5), a-1, b+3, '#262321', .8, (6, 10), (1.5,0,0), 1.4, 8, (.3, .1)); tvcars(5, a, b, 3, x=(40, 80), v=.0001, lamp=1.0); face_cam_later(); C.scene['fz'] = 1; fog(150, '#3a332d', .25); cam([(a, (-1,1.8,1.6), (14,-1.0,2.8)), (b, (1.6,1.4,1.5), (14,-1.0,2.6))], 24, 4, [(a, 15), (b, 12.5)])
# ------------------------------------------------------------------ 11: fans and cross-passages
def s32(a, b):   # giant fans in a row
    dark(); r = tunnel(-10, 330, t=(a,b)); tvcars(8, a, b, 21, x=(20, 160), v=24); cam([(a, (3.5,-4.6,3.2), (17,-.6,7.8)), (b, (7.0,-3.9,4.4), (19,-.6,7.7))], 24, 4, [(a, 12.5), (b, 9.5)])
def flow(a, b, n=26, x=(0, 150), v=26, seed=3, zz=(3.5, 8.0), col=SKY):
    """thin light streaks showing the air stream"""
    q = np.random.default_rng(seed); m = pmat(('flow', col), lambda: quiet((lambda n_: (n_.p(Base_Color=srgb(col), Emission_Color=srgb(col), Emission_Strength=2.4, Alpha=.75), n_.m)[1])(N('flow'))))
    for i in range(n):
        y, z = q.uniform(-8, 8), q.uniform(*zz); L = q.uniform(5, 10); x0 = q.uniform(*x); o = mesh('fw', [(0,-.04,0),(L,-.04,0),(L,.04,0),(0,.04,0),(0,0,-.04),(L,0,-.04),(L,0,.04),(0,0,.04)], [(0,1,2,3),(4,5,6,7)], m, None, False); o.visible_shadow = False; o2 = mesh('ah', [(L+1.4,0,0)]+[(L-.1,.24*math.cos(k*PI/4),.24*math.sin(k*PI/4)) for k in range(8)], [(0,1+k,1+(k+1)%8) for k in range(8)], m, o, False); keys(o, 'location', [(a-.2, (x0-v*.2,y,z)), (b+.2, (x0+v*(b-a+.2),y,z))], True)
def s33(a, b):   # smoke pushed one way
    dark(); tunnel(-20, 320, t=(a,b)); tvcars(9, a, b, 23, x=(14, 150), v=20); P = pts_(80, (-40, 90), (-10, 10), (1.5, 8.6), 6); smoke(P, a-.6, b+.6, '#6f675c', .8, (5, 10), (19,0,0), 1.2, 9, (.05, .25)); flow(a, b, 34, (4, 90), 13, 3, (3.4, 6.6)); face_cam_later(); cam([(a, (-5,-3.4,2.2), (30,0,5.4)), (b, (-2,-3.0,2.0), (30,0,5.2))], 22, 5.6)
def s34(a, b):   # concept
    dark(); tunnel(-20, 360, t=(a,b)); tvcars(12, a, b, 25, x=(10, 190), v=24); flow(a, b, 40, (2, 90), 14, 8, (3.6, 6.8)); cam([(a, (-8,4.2,3.4), (40,-.6,4.8)), (b, (6,2.6,3.6), (60,-.4,4.8))], 22, 8)
def s35(a, b):   # from above: two bores, linked
    day(sun=(54, 160), e=3.4); P = (-70, 0, 70); plan(300, P, (a,b), (8,8), 18); T = [tm(11,'जोडणारे')-.25+i*.22 for i in range(3)]
    for p, t in zip(P, T): c = box('cv', (6.4,17.4,1.0), (p,0,5.6), rockface('plan', 22), None, .1); keys(c, 'location', [(t, (p,0,5.75)), (t+.5, (p,0,22))]); vis(c, [(a-9, True), (t+.5, False)])
    sign([('क्रॉस-पॅसेज',1.0,GREEN)], 25, (0,2,17), -.36, GREEN, t=tm(11,'म्हणजेच')-.05); HZ(); cam([(a, (-46,-84,128), (-2,-2,0)), (b, (-26,-62,96), (0,0,0))], 28, 11)
def s36(a, b):   # walk across to the safe side
    dark(); m = concrete('#d6d5ce', 4, 1.35); g = pbrm('asphalt_04', 4, '#b9c8bd', 1, .25, .015, .4, 1.0); W, H = 2.4, 3.0; A = [(-W,0),(-W,H)]+[(W*math.cos(t), H+1.5*math.sin(t)) for t in np.linspace(PI, 0, 18)]+[(W,H),(W,0)]; ringxz('ps', A, off(A, .5), 0, 16, m); box('fl', (2*W,25,.2), (0,3.5,-.1), g, None, 0); [box('fo', (12,16,.2), (s*(W+6),-8,-.1), g, None, 0) for s in (-1,1)]; box('wf', (40,.4,14), (0,.0,0), m, None, 0).hide_render = True
    facepoly('w0', [(-14,-.2),(14,-.2),(14,12),(-14,12)], [A], panelm(), -.02); facepoly('w1', [(-14,-.2),(14,-.2),(14,12),(-14,12)], [A], panelm(), 16.02); G = glow('#38ffa0', 5); [strip_y(x, z, -.1, -.02, G) for x, z in ()]; [box('gf', (.12,.10,H), (s*(W+.12),-.08,H/2), G, None, 0) for s in (-1,1)]; tube('gt', [(W*1.05*math.cos(t),-.08,H+1.55*math.sin(t)) for t in np.linspace(0, PI, 15)], .06, G); e = exit_sign((0,-.25,5.35), 0, None, 2.4); e.rotation_euler = (PI/2,0,0)
    box('r2', (60,24,.2), (0,28,-.1), pbrm('asphalt_04', 6, '#d6d4ce', 1, .25, .015, .25, 1.05), None, 0); box('b2', (60,.4,12), (0,40,6), panelm(), None, 0); area((0,27,8), 5200, '#f4fff8', 9, (0,27,0)); area((0,8,4.1), 420, '#d9ffe9', 3, (0,8,0)); area((0,-7,6.5), 900, '#ffdcb8', 5, (0,0,1)); [box('lb', (.2,1.4,.06), (0,2+i*3.6,H+1.38), glow('#eafff2', 12), None, 0) for i in range(4)]; c = car(COL[0], 'suv', (7.5,30,0), PI); smoke(pts_(12, (-6, 6), (-6, -2), (3.5, 7), 3), a-1, b+2, '#5a524a', .5, (3, 5), (.8,0,.1), 1.3, 5, (.2, .2))
    for i, (w, cl, x, y0) in enumerate((('v07','m_walk_neutral_01',-.9,.6),('w21','f_walk_neutral_01',.75,2.6),('v10','m_walk_neutral_02',-.5,5.2),('w23','f_walk_neutral_02',.9,-1.6))): p, _, _ = people.person(w, cl, (x,y0,0), PI, F(a)-20-i*7, i*6); keys(p, 'location', [(a-.1, (x,y0,0)), (b+.1, (x,y0+1.45*(b-a+.2),0))], True)
    sign([('सुरक्षित बोगदा',1.0,GREEN)], 4.4, (0,24,5.0), 0, GREEN, t=tm(11,'सुरक्षित')-.1); face_cam_later(); cam([(a, (-1.0,-7.4,2.2), (0,8,2.3)), (b, (-.3,-3.2,2.0), (0,10,2.3))], 24, 4, [(a, 10), (b, 9)])
def strip_y(*a): return None
# ------------------------------------------------------------------ 12: the payoff
def hero_car(a, b, x0, y, v, col='#8f1a16', kind='suv'): c = car(col, kind); roll(c, [(a-.2, (x0-v*.2,y,0)), (b+.2, (x0+v*(b-a+.2),y,0))]); return c
def s37(a, b):   # no hill, no bends, no ghat
    gold(); tv(a, b, cars_=22, seed=9, v=27, clear=(-262, -186)); v = 28; hero_car(a, b, -210, YC-1.9, v); fog(7000, '#dccbbb', .7); T = b-a; cam([(a, (-226,YC-7.0,2.6), (-196,YC-1.0,3.8)), (b, (-226+v*T,YC-8.2,4.2), (-196+v*T,YC-.5,6.0))], 23, 5.6)
def s38(a, b):   # old way and new way on the real ground
    mapbase(); mapset(2.6, .09); fog(150, '#b9cbdb', .85); K = [ll(*p) for p in ((18.800,73.325),(18.785,73.345),(18.772,73.352),(18.768,73.368),(18.757,73.362),(18.752,73.378),(18.760,73.390),(18.748,73.398),(18.742,73.412),(18.735,73.422),(18.722,73.436),(18.712,73.452),(18.700,73.462))]; P, _ = smooth_path(K, 500); t = tm(12,'सहा')-.15; mapline(P, .30, (RED, 1.8), a-.3, a+.5, 2.6, .30, sm=9); mapline([K[0], K[-1]], .42, (GREEN, 2.2), a+.45, t+.15, 2.6, .55, sm=60); m = (K[0]+K[-1])/2; sign([('जुना घाट',1.0,WHITE)], 3.9, (m[0]-.9,m[1]+3.4,4.2), -PI/4, RED, t=a+.1); sign([('६ किमी कमी',1.0,GREEN)], 4.6, (m[0]+2.6,m[1]-1.0,4.4), -PI/4, GREEN, t=t); cam([(a, (m[0]-11.4,m[1]-12.4,18.5), (m[0]+.3,m[1]+.4,.6)), (b, (m[0]-10,m[1]-11,16.5), (m[0]+.2,m[1]+.3,.8))], 26, 11)
def s39(a, b):   # 100 again, 25 minutes saved
    gold(); tv(a, b, cars_=24, seed=5, v=26, clear=(-190, -72)); v = 27.8; hero_car(a, b, -120, YC-1.9, v, '#e9ebec'); hero_car(a, b, -98, YC+3.8, v*.94, '#1d3c66', 'sedan'); T = b-a; t = tm(12,'पंचवीस')-.12; g = sign([('२५',1.55,AMBER),('मिनिटं वाचली',.52,WHITE)], 8.6, (-120+v*(t-a)+24,YC-1.9,9.6), -PI/2, AMBER, t=t); z = tuple(g.location); keys(g, 'location', [(t-.1, (z[0]-v*.1,z[1],z[2])), (b+.2, (z[0]+v*(b+.2-t),z[1],z[2]))], True); fog(7000, '#dccbbb', .7); cam([(a, (-134,YC-5.0,3.2), (-104,YC-1.2,4.4)), (b, (-131+v*T,YC-3.6,2.8), (-104+v*T,YC-1.6,5.6))], 23, 5.6)
    linear(C.scene.camera)
def s40(a, b):   # the whole thing once more
    gold(); tv(a, b, cars_=24, seed=11); fog(8500, '#dccbbb', .7); t = tm(13,'Missing')-.1; cam([(a, (-330,-230,60), (-40,0,4)), (b, (-420,-420,190), (0,0,-10))], 28, 11)
def clear_lens(a, b, r=17.0):
    """no foliage closer than r metres to the camera path; trees that no frame can see are removed (they only cost sync time)"""
    s = C.scene; P = []; M = []; cd = s.camera.data; ty = cd.sensor_width/2/cd.lens*1.14; tx = ty*9/16*1.10+.03      # portrait: the sensor width is the long side
    for f in np.linspace(F(a), F(b), 14): s.frame_set(int(f)); w = s.camera.matrix_world; P.append(tuple(w.translation)); M.append(np.array(w.inverted()))
    s.frame_set(1); P = np.array(P); m = np.concatenate([P, (P[1:]+P[:-1])/2]); tot = [0, 0]
    for o in list(D().objects):
        if o.type != 'MESH' or 'sc' not in o.data.attributes or not o.modifiers: continue
        me = o.data; n = len(me.vertices); v = np.empty(n*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); A = {}
        for k, t in (('sc', np.float32), ('rz', np.float32), ('ix', np.int32)): q = np.empty(n, t); me.attributes[k].data.foreach_get('value', q); A[k] = q
        if o.name.startswith('hed') or A['sc'].max() < .2: continue
        c = v+np.array([0,0,4.5])*A['sc'][:, None]; d = np.min([np.linalg.norm(c-p, axis=1) for p in m], 0); see = np.zeros(n, bool)
        for w in M: q = c@w[:3, :3].T+w[:3, 3]; z = -q[:, 2]; see |= (z > -12)&(np.abs(q[:, 0]) < np.maximum(z, 0)*tx+22)&(np.abs(q[:, 1]) < np.maximum(z, 0)*ty+22)
        k = np.nonzero((d >= r)&see)[0]; tot[0] += n; tot[1] += len(k); nm = D().meshes.new(me.name+'c'); nm.vertices.add(len(k)); nm.vertices.foreach_set('co', v[k].ravel())
        for q, t in (('sc', 'FLOAT'), ('rz', 'FLOAT'), ('ix', 'INT')): nm.attributes.new(q, t, 'POINT').data.foreach_set('value', A[q][k])
        o.data = nm
    print('trees', tot, flush=True)
TUN = {'s10','s19','s21','s22','s24','s25','s26','s28','s30','s31','s32','s33','s34','s36'}
def make(name):
    reset(); a, b = CUTS[name]; T0[0] = a; pe.T0[0] = a; globals()[name](a, b); setup(bounces=4); s = C.scene; s.cycles.denoising_prefilter = 'FAST'; s.cycles.denoising_quality = 'BALANCED'; s.cycles.adaptive_min_samples = 3; s.cycles.diffuse_bounces = 1 if name not in TUN else 2; s.frame_start = 1
    clear_lens(a, b)
    if s.get('fc'): face_cam()
    if s.get('fz'): facez()
    s.cycles.transparent_max_bounces = 200 if s.get('fc') else 16; return a, b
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

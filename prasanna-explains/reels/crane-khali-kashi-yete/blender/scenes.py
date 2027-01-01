"""one function per shot. scenes.py <shot> still out.png t[,t..] [w h spp] | render outdir w h spp [f0 f1 step]"""
import sys, os, time, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from look import *
import pe
ME_ = os.path.dirname(os.path.abspath(__file__)); S_ = json.load(open(ME_+'/shots.json')); CUTS = S_['cuts']; WD = json.load(open(ME_+'/../public/words.json'))
def tm(l, p, k=0): return [a for w, a, e, i in WD if i+1 == l and w.strip("'").startswith(p)][k]
FAST = {'s06','s11','s20','s23'}      # every frame rendered: things switch on and off
V3 = lambda *p: Vector(p)
# ------------------------------------------------------------------ helpers
def fly(ks, lens=26, f=16, focus=None):
    o = cam(ks, lens, f, focus); o.data.clip_end = 40000; o.data.clip_start = .05
    for fc in fcurves(o):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR' if len(ks) == 2 else k.interpolation
    return o
def SS(tx, u, v, w, dist, t, col=AMBER, at=None, out=None, sub=None, tc=WHITE, turn=.10):
    """board placed by where it is seen: centre at u, v (0..1 of the picture, from the top left), w = share of the picture width, at `dist` metres. it stands in the world afterwards. `at` = pop time"""
    C.scene.frame_set(int(round(F(t)))); c = C.scene.camera; M = c.matrix_world.copy(); hh = .5*36/c.data.lens; hw = hh*720/1280; p = M @ Vector(((2*u-1)*hw*dist, (1-2*v)*hh*dist, -dist)); e = sign([(tx,1.0,tc)]+([(sub, .62, col)] if sub else []), w*2*hw*dist, (0,0,0), 0, col); e.rotation_mode = 'QUATERNION'; e.location = p; e.rotation_quaternion = M.to_quaternion() @ Euler((-PI/2, 0, 0)).to_quaternion() @ Euler((0, 0, turn)).to_quaternion()
    for o in e.children_recursive: o.visible_shadow = False
    if at is not None: pop(e, at, s=1); POPS.append((at, at+.36))
    if out is not None: gone(e, out); POPS.append((out, out+.2))
    return e
from mathutils import Euler
POPS = []
def lin(o, path, ks, idx=None): keys(o, path, ks, True, idx)
def site_base(a, b, **k): sunny(**k)
def done_tower(a, b, cars=True, low=(), park=(), **k): sunny(**k); tower(); garden(); return city((a, b), cars=cars, low=low, park=park)
SOUTH = ((0,-1),(1,-1),(1,-2),(0,-2),(1,-3),(2,-2),(2,-3),(-1,-1),(-1,-2))
def crane_at(z, yaw=0, tro=30, hook=18, **k):
    R = tower_crane(**k); R['root'].location = (0,0,z); R['slew'].rotation_euler[2] = math.radians(yaw); R['trolley'].location[0] = tro; hookto(R, hook); return R
def spin(R, ks): lin(R['slew'], 'rotation_euler', [(t, math.radians(v)) for t, v in ks], 2)
def onoff(o, t, on):
    """switch an object (and its children) on or off at time t"""
    for q in [o]+list(o.children_recursive): q.hide_render = on; q.keyframe_insert('hide_render', frame=F(t)-1); q.hide_render = not on; q.keyframe_insert('hide_render', frame=F(t))
def rebarm(): return pbrm('rusty_metal_sheet', .8, '#8a5a40', .8)
def phm(name, loc=(0,0,0), rot=(0,0,0), s=1.0, parent=None):
    """scanned CC0 model"""
    b4 = set(D().objects); d = PH+name+'/'; g = [x for x in os.listdir(d) if x.endswith('.gltf')][0]; bpy.ops.import_scene.gltf(filepath=d+g); e = empty('ph_'+name, loc, parent, rot); e.scale = (s,)*3
    for o in set(D().objects)-b4-{e}:
        if o.parent is None: o.parent = e
    return e
def topping(stuff=True, seed=1, curb=True):
    """deck under construction: slab, orange edge rail, column cages, stacks, formwork. z = 0 is the deck"""
    g = Geo(); q = np.random.default_rng(seed); c = cgrey(); E_ = offset(HP, .55); holed(g, E_, [shaft()]+[rect(2.7, 3.2, x, y) for x, y in LIFTS], -.24, 0, c); edge_rail(g, offset(HP, .35), 0); rb = rebarm(); ply = pbrm('plywood', 2.2, '#c39a63', .8)
    for x, y in COLS:
        a = np.array([(sx*.32, sy*.32) for sx in (-1, 0, 1) for sy in (-1, 0, 1) if sx or sy]); n = len(a); g.cyls(np.c_[x+a[:,0], y+a[:,1], np.zeros(n)], np.c_[x+a[:,0]+q.uniform(-.03,.03,n), y+a[:,1]+q.uniform(-.03,.03,n), np.full(n, 1.25)], .016, rb, 6)
        for z in np.arange(.2, 1.1, .22): P = np.array([(x-.34,y-.34,z),(x+.34,y-.34,z),(x+.34,y+.34,z),(x-.34,y+.34,z)]); g.cyls(P, np.roll(P, -1, 0), .008, rb, 5)
    for s in (-1, 1) if curb else (): bx(g, (0, s*2.05, .35), (4.1,.28,1.1), cgrey2()); bx(g, (s*2.05, 0, .35), (.28,3.8,1.1), cgrey2())
    if stuff:
        for x, y, r in ((-12,-7,0), (11,8,.2), (12.5,-6,1.4)):
            u, o = (math.cos(r), math.sin(r)), (-math.sin(r), math.cos(r)); [g.obox((x+q.uniform(-.03,.03), y+q.uniform(-.03,.03)), u, o, -1.22, 1.22, -.61, .61, .12+i*.022, .138+i*.022, ply) for i in range(30)]; [g.obox((x,y), u, o, w-.06, w+.06, -.6, .6, 0, .12, ply) for w in (-1, 0, 1)]
        for x, y, L_ in ((-7.5,8.5,9), (6,-9.5,10)): n = 60; yy = y+q.normal(0, .22, n); zz = .12+np.abs(q.normal(0, .09, n)); g.cyls(np.c_[np.full(n, x-L_/2)+q.uniform(-.15,.15,n), yy, zz], np.c_[np.full(n, x+L_/2), yy+q.uniform(-.06,.06,n), zz], .014, rb, 5); [g.obox((x+w,y), X_, Y_, -.06, .06, -.7, .7, 0, .1, ply) for w in (-3.5, 0, 3.5)]
        for i in range(7): x = 7+i*1.25; [g.cyls([A(x, y, 0)], [A(x, y, 2.3)], .03, galv(), 8) for y in (2.5, 4.0)]; g.cyls([A(x,2.5,2.2)], [A(x,4.0,2.2)], .025, galv(), 8)
        g.obox((10.8,3.25), X_, Y_, -4.3, 4.3, -1.1, 1.1, 2.3, 2.36, ply); bx(g, (-13.2,6,1.3), (2.6,5.6,2.6), pbrm('box_profile_metal_sheet', 2.0, '#2f6aa3', .9))
    return obj(g, 'topping')
def rawbase(n0=2):
    """first storeys from street level (no lobby cladding yet): returns list of floors from the ground"""
    f0 = frame_floor(); O = []
    for i in range(n0): o = link(f0.copy()); o.location = (0,0,.2+i*FH); O.append(o)
    D().objects.remove(f0, do_unlink=True); return O
def yard():
    """things on the building plot"""
    g = Geo(); q = np.random.default_rng(3); cb = [pbrm('box_profile_metal_sheet', 2.0, c, .9) for c in ('#2f6aa3', '#d8d4c8', '#b8562c')]
    for i, (x, y) in enumerate(((-34,-31),(-27.5,-31),(-34,-27.8))): g.obox((x,y), X_, Y_, -3, 3, -1.22, 1.22, .3, 2.9, cb[i]); [g.obox((x+w,y-1.24), X_, Y_, -.45, .45, -.02, .02, 1.3, 2.2, cglass()) for w in (-1.6, 1.4)]
    for x, y, L_ in ((30,-25,12), (30,-22.5,12), (-32,10,11)): n = 90; yy = y+q.normal(0, .35, n); zz = .35+np.abs(q.normal(0, .12, n)); g.cyls(np.c_[np.full(n, x-L_/2), yy, zz], np.c_[np.full(n, x+L_/2), yy, zz], .018, rebarm(), 5); [g.obox((x+w,y), X_, Y_, -.1, .1, -.9, .9, .18, .32, cgrey()) for w in (-4, 0, 4)]
    obj(g, 'yard')
    for x, y, r, h, m in ((33,22,5.5,2.6,pbrm('gravelly_sand', 2.5, '#b89a70', .9)), (-33,24,4.6,2.2,pbrm('gravelly_sand', 2.0, '#8f8b84', 1))):
        a, k = np.meshgrid(np.linspace(0, 2*PI, 48), np.linspace(0, 1, 16)); X = x+np.cos(a)*k*r; Y = y+np.sin(a)*k*r; Z = .15+h*(1-k)**1.15*(1+.22*nz(X, Y, 1.6, 4, 2))-.05*k; gridm('heap', X, Y, Z, m)
    import hyva; r = hyva.build(dust=.7); r['root'].location = (25,-33.5,.2); r['root'].rotation_euler[2] = 0
def sling(parent, z, pts, m=None):
    g = Geo(); g.cyls([A(0,0,z)]*len(pts), [A(*p) for p in pts], .014, m or ropem(), 6); return obj(g, 'sling', parent)
def boomlot(c=REDC, s=1.0, n=4, L_=6.0):
    """taken-apart small crane tied as one load: lattice pieces, mast and winch"""
    g = Geo(); m = cpaint(c, .4)
    for i in range(n): lat4(g, (-L_/2, (i % 2-.5)*.95*s, (i//2)*.95*s), (L_/2, (i % 2-.5)*.95*s, (i//2)*.95*s), .8*s, .8*s, m, .08*s, .75*s)
    winch(g, L_*.18, 0, (n//2)*.95*s-.35*s, .8*s, m); [g.obox((x,0), X_, Y_, -.03, .03, -1.0*s, 1.0*s, -.46*s, -.40*s, steelm()) for x in (-L_*.3, L_*.3)]; return obj(g, 'lot')
def jibpiece(R, k=2):
    o = link(R['jib'][k].copy()); return o
def helmet(c, loc, rz=0, parent=None, tilt=(0,0)):
    """site helmet, 29 cm long"""
    e = empty('helm', loc, parent, (tilt[0], tilt[1], rz)); m = simple(c, .28, coat=.55, name='helm', bump=.04); n, k = 56, 18; V, Fc = [], []
    for j in range(k+1):
        t = j/k*PI/2
        for i in range(n):
            a = 2*PI*i/n; rib = .004*max(0, 1-abs(math.sin(a))*7)*(1 if j < k-2 else .4) if True else 0; r = math.cos(t); V.append(((.142+rib)*r*math.cos(a), (.108+rib)*r*math.sin(a), .128*math.sin(t)+rib*math.sin(t)*1.6+.02))
    for j in range(k):
        for i in range(n): Fc.append((j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i))
    mesh('shellh', V, Fc, m, e, True, angle=60); V, Fc = [], []
    for z, ex in ((.022, 0), (.014, 1), (.008, 1), (.014, 0)):
        for i in range(n): a = 2*PI*i/n; w = .012+.045*max(0, math.cos(a))**2; V.append(((.140+ex*w)*math.cos(a), (.106+ex*(w*.55+.006))*math.sin(a), z-ex*.006*max(0, math.cos(a))))
    for j in range(4):
        for i in range(n): Fc.append((j*n+i, ((j+1) % 4)*n+i, ((j+1) % 4)*n+(i+1) % n, j*n+(i+1) % n))
    mesh('brim', V, Fc, m, e, True, angle=40); return e
def dismantle_pose(yaw=200): return crane_at(ROOF, yaw, 9, 9, free=12, below=21)
def redder(yaw=2.4, ang=62, **k): d = derrick(ang=ang, boom=22, mast=7, **k); d['root'].location = (10,-2.5,ROOF); d['slew'].rotation_euler[2] = yaw; return d
def bluder(loc=(-9,-7), yaw=.4, ang=58): d = derrick(BLU, 13.5, 4.2, .62, ang); d['root'].location = (*loc, ROOF); d['slew'].rotation_euler[2] = yaw; return d
def hole_cover():
    g = Geo(); ply = pbrm('plywood', 2.2, '#c39a63', .8); [g.obox((0,y), X_, Y_, -2.0, 2.0, 0, .98, ROOF+.40, ROOF+.44, ply) for y in np.arange(-2, 1.9, 1.0)]; return obj(g, 'cover')
# ------------------------------------------------------------------ 1 hook
def s01(a, b):
    R = (done_tower(a, b), crane_at(ROOF, -35))[1]; spin(R, [(a, -38), (b, -33)]); fly([(a, (66,-98,234), (3,0,189)), (b, (78,-80,229), (3,0,191))], 27); HZ(); SS('५० मजले', .27, .44, .36, 78, (a+b)/2, AMBER, tm(1,'पन्नास')-.05)
def s02(a, b):
    done_tower(a, b); R = crane_at(ROOF, 62, 24, 30); spin(R, [(a, 60), (b, 64)]); fly([(a, (9,-19,ROOF+62), (4,-9,0)), (b, (11,-22,ROOF+54), (4.5,-10,0))], 21); HZ(); SS('खाली कशी?', .40, .30, .46, 26, b, RED, tm(1,'खाली')-.05)
def s03(a, b):
    done_tower(a, b); R = crane_at(ROOF, -60); fly([(a, (44,-50,2.0), (0,0,96)), (b, (41,-47,4.5), (0,0,102))], 15); HZ(); SS('वर गेली कशी?', .40, .36, .50, 30, b, AMBER, tm(2,'वर')-.05)
# ------------------------------------------------------------------ 3 how it goes up
def early(a, b, nf=2, below=6.0):
    sunny(); sitehoard(); O = rawbase(nf); T = topping(); T.location = (0,0,.2+nf*FH); city((a, b)); return O, T
def s04(a, b):
    early(a, b); yard(); R = crane_at(.2+2*FH, -30, 22, 16, below=6); spin(R, [(a, -36), (b, -20)]); fly([(a, (62,-76,66), (0,2,15)), (b, (44,-66,52), (0,1,15))], 27); HZ(); SS('मधोमध', .27, .40, .34, 48, b, AMBER, tm(3,'मधोमध')-.05)
def s05(a, b):
    early(a, b); z = .2+2*FH; R = crane_at(z, 30, 24, 16, below=6); fly([(a, (6.4,-8.6,z+8.6), (0,0,z+.4)), (b, (4.9,-6.6,z+7.2), (0,0,z))], 24, 11); HZ(); SS('लिफ्टचा शाफ्ट', .36, .70, .50, 6.2, b, AMBER, tm(3,'लिफ्टच्या')+.05)
def s06(a, b):
    sunny(); sitehoard(); yard(); O = rawbase(7); T = topping(); R = crane_at(.2+2*FH, -40, 20, 9, below=6); n0 = 2; ts = [a+.10+i*.22 for i in range(5)]
    for i, t in enumerate(ts): onoff(O[n0+i], t, True)
    T.location = (0,0,.2+n0*FH); [(setattr(T, 'location', (0,0,.2+(n0+i)*FH)), T.keyframe_insert('location', frame=F(t)-1), setattr(T, 'location', (0,0,.2+(n0+i+1)*FH)), T.keyframe_insert('location', frame=F(t))) for i, t in enumerate(ts)]; spin(R, [(a, -60), (b, 10)]); city((a, b)); fly([(a, (48,-62,26), (0,0,19)), (b, (44,-58,30), (0,0,21))], 24); HZ()
Z_ = 96.0      # a floor in the middle of the building
def climbdeck(pins=True):
    T = topping(curb=False); T.location = (0,0,Z_); c = collar(pins=pins); c.location = (0,0,Z_); R = crane_at(Z_, 0, 20, 10, below=12, free=27); return T, c, R
def s07(a, b):
    sunny(); T, c, R = climbdeck(); city((a, b), cars=False); J = [jack() for _ in range(2)]
    for (j, r), s in zip(J, (-1, 1)): j.location = (s*1.55, 0, Z_+.42); lin(r, 'location', [(a, (0,0,0)), (a+.25, (0,0,.02)), (b, (0,0,.62))])
    lin(R['lift'], 'location', [(a, (0,0,0)), (a+.25, (0,0,.02)), (b, (0,0,.62))]); fly([(a, (3.9,-5.6,Z_+2.3), (.45,0,Z_+1.75)), (b, (3.3,-5.1,Z_+2.6), (.5,0,Z_+1.95))], 31, 6.3); HZ(); SS('हायड्रॉलिक जॅक', .36, .30, .56, 3.6, b, SKY, tm(3,'हायड्रॉलिक')-.05)
def s08(a, b):
    """cut through the building: the whole crane goes up"""
    sunny(); g = Geo(); P = [(-19,0),(-1.85,0),(-1.85,1.85),(1.85,1.85),(1.85,0),(19,0),(19,14),(-19,14)]; cut = rawc('#c9c2b2', 2.4); ply = pbrm('plywood', 2.2, '#c39a63', .8)
    for i in range(-5, 3):
        z = Z_+i*FH; holed(g, P, [], z-.26, z, cut); [g.obox((x,y), X_, Y_, -.4, .4, -.4, .4, z, z+(FH-.26 if i < 2 else 1.0), cgrey()) for x in (-17,-10,10,17) for y in (1.0, 8, 13)]
        if i < 2: [g.obox((x,0), X_, Y_, -.16, .16, 0, 4.6, z, z+FH-.26, cut) for x in (-2.05, 2.05)]; g.obox((0,4.6), X_, Y_, -7.6, 7.6, -.16, .16, z, z+FH-.26, cgrey2()); g.obox((0,2.0), X_, Y_, -1.89, 1.89, 0, .2, z, z+FH-.26, cgrey2())
    edge_rail(g, [(-19,.1),(-2.3,.1)], Z_+2*FH); edge_rail(g, [(2.3,.1),(19,.1)], Z_+2*FH); obj(g, 'cutaway')
    for i in (-3, 0): c = collar(); c.location = (0,0,Z_+i*FH)
    R = crane_at(Z_+2*FH, 20, 22, 12, below=21, free=18); lin(R['lift'], 'location', [(a, (0,0,-3.4)), (a+.2, (0,0,-3.3)), (b-.1, (0,0,.3))]); J = [jack() for _ in range(2)]
    for (j, r), s in zip(J, (-1, 1)): j.location = (s*1.55, -.2, Z_-3*FH+.42); lin(r, 'location', [(a, (0,0,0)), (b, (0,0,1.2))])
    city((a, b), cars=False); fly([(a, (9,-33,Z_+3), (.4,2,Z_+2)), (b, (4,-31,Z_+5), (.4,2,Z_+4))], 28); HZ(); SS('अख्खी क्रेन वर', .29, .24, .42, 24, b, GREEN, tm(3,'ढकलून')-.05)
def s09(a, b):
    sunny(); T, c, R = climbdeck(False); city((a, b), cars=False); t = tm(3,'लॉक')
    for x in (-1, 1):
        for y in (-1, 1): p = empty('pin', (x*.62,0,0), None); cyl('pinb', (x*1.55,y*.55,Z_+.54), (x*.80,y*.55,Z_+.54), .062, alum('#c9cdd0', .2, .95), p, 32, .01); cyl('pinh', (x*1.66,y*.55,Z_+.54), (x*1.55,y*.55,Z_+.54), .10, cpaint('#3ddc7a', .1), p, 6, .008); lin(p, 'location', [(t-.50, (x*.62,0,0)), (t-.04, (0,0,0))])
    fly([(a, (3.6,-2.9,Z_+1.35), (1.05,-.5,Z_+.62)), (b, (3.2,-2.5,Z_+1.25), (1.1,-.5,Z_+.6))], 33, 5.6); HZ(); SS('लॉक', .28, .24, .28, 2.3, b, GREEN, t-.04)
def s10(a, b):
    sunny(); tower(14, 9, False); sitehoard(); T = topping(); z = Z0+14*FH; T.location = (0,0,z); city((a, b)); R = crane_at(z, -62, 23, 20); lin(R['slew'], 'rotation_euler', [(a, math.radians(-66)), (b, math.radians(-58))], 2); hookto(R, 20, a-.1); hookto(R, 15, b+.1); [linear(o) for o in [R['hook']]+R['falls']]
    g = Geo(); q = np.random.default_rng(2); n = 70; yy, zz = q.normal(0, .17, n), -3.4+np.abs(q.normal(0, .15, n)); g.cyls(np.c_[np.full(n, -5), yy, zz], np.c_[np.full(n, 5), yy, zz], .018, rebarm(), 5); obj(g, 'load', R['hook']); sling(R['hook'], -1.5, [(-3.2,0,-3.3), (3.2,0,-3.3)]); fly([(a, (31,-38,z+5), (9,-13,z+10.5)), (b, (29,-39,z+6), (9,-13,z+12))], 25); HZ()
def s11(a, b):
    sunny(); sitehoard(); t0, t1 = a+.05, tm(4,'जाते.')+.10; n0 = 10; Fr, Cl = tower(NF, NF, False); T = topping(False); n = lambda t: n0+(NF-n0)*np.clip((t-t0)/(t1-t0), 0, 1)
    R = crane_at(0, -30, 26, 22, fine=False); last = -1; net = netting(-3.0*FH, 1.2)
    for o in Fr+Cl: o.hide_render = True; o.keyframe_insert('hide_render', frame=0)
    for f in range(1, int((b-a)*30)+4):
        k = int(n(a+(f-1)/30))
        if k != last:
            for o, m in ((Fr, k), (Cl, k-4)):
                for i in range(max(0, (last if o is Fr else last-4) if last >= 0 else 0), max(0, m)): o[i].hide_render = False; o[i].keyframe_insert('hide_render', frame=f)
            for o in (T, net):
                if last >= 0: o.keyframe_insert('location', frame=f-1)
                o.location = (0,0,Z0+k*FH); o.keyframe_insert('location', frame=f)
            kz = Z0+(k//3)*3*FH
            if last >= 0: R['root'].keyframe_insert('location', frame=f-1)
            R['root'].location = (0,0,kz); R['root'].keyframe_insert('location', frame=f); last = k
    spin(R, [(a, -60), (b, 200)]); city((a, b), low=SOUTH); fly([(a, (104,-180,84), (0,0,76)), (b, (128,-165,150), (0,0,116))], 25); HZ()
def s12(a, b):
    done_tower(a, b); R = crane_at(ROOF, 20); spin(R, [(a, 14), (b, 20)]); fly([(a, (-64,-84,ROOF+52), (2,0,ROOF+10)), (b, (-44,-62,ROOF+36), (3,0,ROOF+13))], 27); HZ(); SS('काम संपलं', .70, .34, .36, 50, (a+tm(4,'थेट'))/2, GREEN, tm(4,'काम')-.05, tm(4,'थेट')-.1); SS('अडकली!', .68, .36, .38, 38, b, RED, tm(4,'अडकते')-.12)
# ------------------------------------------------------------------ 5 the problem
def s13(a, b):
    done_tower(a, b, cars=False); R = crane_at(ROOF, 150, 30, 12); fly([(a, (7.4,-8.2,ROOF+13.5), (0,0,ROOF)), (b, (5.8,-6.6,ROOF+10.5), (0,0,ROOF))], 24); HZ(); SS('अरुंद शाफ्ट', .36, .68, .46, 8.8, b, AMBER, tm(5,'अरुंद')-.05)
def s14(a, b):
    done_tower(a, b); R = crane_at(ROOF, 52, 30, 14); spin(R, [(a, 50), (b, 56)]); fly([(a, (30,-46,ROOF+92), (9,11,ROOF+20)), (b, (26,-40,ROOF+84), (9,12,ROOF+20))], 25); HZ(); SS('लांब हात', .34, .24, .40, 64, b, RED, tm(5,'लांब')-.05)
def s15(a, b):
    done_tower(a, b, low=SOUTH[2:], park=SOUTH[:2]); R = crane_at(ROOF, 160); M = mobile_crane(54, 76, c2='#f07c1a'); M['root'].location = (38,-27,.2); M['root'].rotation_euler[2] = PI/2+.15; fly([(a, (112,-178,40), (10,0,96)), (b, (98,-176,46), (10,0,97))], 21.5); HZ(); SS('पोहोचत नाही', .72, .50, .44, 130, b, RED, tm(5,'पोहोचत')-.05)
def s16(a, b):
    done_tower(a, b); R = crane_at(ROOF, 195, 30, 12); import heli as H; h = H.heli((20,-26,ROOF+36), 2.5, t=(a, b), blur=.55); lin(h['e'], 'location', [(a, (39,-28,ROOF+36)), (b, (34,-25,ROOF+34))]); h['at'].rotation_euler = (.03,.05,0); g = Geo(); g.cyls([A(0,0,.6)], [A(0,0,-6.2)], .035, ropem(), 6); obj(g, 'hl', h['e']); hk = hookblock(h['e'], '#d9a514', .8); hk.location = (0,0,-6.2)
    fly([(a, (46,-66,ROOF+33), (23,-12,ROOF+27)), (b, (42,-62,ROOF+32), (22,-12,ROOF+27))], 23); HZ(); SS('वजन जास्त!', .68, .56, .44, 30, b, RED, tm(5,'वजन')-.05)
# ------------------------------------------------------------------ 6 the trick
def s17(a, b):
    done_tower(a, b); R = crane_at(ROOF, -20); fly([(a, (30,-44,ROOF+9), (1,0,ROOF+15)), (b, (18,-48,ROOF+11), (1,0,ROOF+16))], 23); HZ(); SS('कमाल शक्कल', .46, .55, .44, 26, b, GREEN, tm(6,'कमाल')-.05)
def flatbed(loc, rz=0):
    import hyva; r = hyva.build(dust=.5, bodyc='#8a8f93')
    for o in [r['bed']]+list(r['bed'].children_recursive)+list(r['ramA' if 'ramA' in r else 'ram'].children_recursive)+list(r['gate'].children_recursive if hasattr(r.get('gate'), 'children_recursive') else []): o.hide_render = True
    e = r['root']; e.location = loc; e.rotation_euler[2] = rz; bpy.context.view_layer.update(); return r
def s18(a, b):
    """street side of the plot: load of red parts leaves the lorry"""
    done_tower(a, b, cars=False, low=SOUTH); r = flatbed((25,-36,.2)); bb = [r['root'].matrix_world.inverted() @ o.matrix_world @ Vector(c) for o in r['bed'].children_recursive if o.type == 'MESH' for c in o.bound_box]; x0, x1 = min(v.x for v in bb), max(v.x for v in bb); zt = min(v.z for v in bb)+.25; print('bed', x0, x1, zt); g = Geo(); ply = pbrm('plywood', 2.2, '#9a7546', .8); g.obox((0,0), X_, Y_, x0, x1, -1.25, 1.25, zt, zt+.14, ply); g.obox((0,0), X_, Y_, x0, x1, -1.25, -1.2, zt+.14, zt+.32, cpaint(REDC)); g.obox((0,0), X_, Y_, x0, x1, 1.2, 1.25, zt+.14, zt+.32, cpaint(REDC)); obj(g, 'flat', r['root']); mx = (x0+x1)/2
    e = empty('ld', (25+mx,-36,.2+zt+.75)); o = boomlot(L_=5.2); o.parent = e; h = hookblock(e, '#d9a514', .9); h.location = (0,0,5.6); sling(e, 4.4, [(-1.8,-.5,1.4),(1.8,-.5,1.4),(-1.8,.5,1.4),(1.8,.5,1.4)]); g = Geo(); g.cyls([A(-.1,0,5.6),A(.1,0,5.6)], [A(-.1,0,190),A(.1,0,190)], .016, ropem(), 6); obj(g, 'rp', e); z = e.location[2]; lin(e, 'location', [(a, z), (a+.35, z+.05), (b, z+2.3)], 2)
    fly([(a, (41,-51,2.1), (25+mx,-36,4.1)), (b, (38.5,-52,2.6), (25+mx,-36,5.0))], 27, 12); HZ(); SS('छोट्या क्रेनचे भाग', .40, .24, .58, 10, b, RED, tm(6,'ही')-.05)
def s19(a, b):
    done_tower(a, b); R = crane_at(ROOF, -52, 27, 20); z = lambda d: d; hookto(R, 52, a); hookto(R, 17, b); [linear(o) for o in [R['hook']]+R['falls']]; o = boomlot(L_=6); o.parent = R['hook']; o.location = (0,0,-5.2); o.rotation_euler[2] = .5; sling(R['hook'], -1.3, [(-1.6,-1.0,-3.9),(2.0,0,-3.9),(-2.0,0,-3.9),(1.6,1.0,-3.9)]); fly([(a, (35,-33,ROOF+14), (13,-17,ROOF-12)), (b, (37,-30,ROOF+10), (13,-16,ROOF+6))], 25); HZ(); SS('स्वतःच वर आणते', .36, .30, .52, 20, b, GREEN, tm(6,'भाग')-.05)
def s20(a, b):
    done_tower(a, b, cars=False); R = crane_at(ROOF, 215, 24, 10); d = redder(2.0, 50); ts = [a+.10, a+.45, a+.85, a+1.25]
    def drop(o, t, h=3.5): z = o.location[2]; onoff(o, t, True); keys(o, 'location', [(t, z+h), (t+.30, z)], False, 2)
    drop(d['base'], ts[0], 2); m = [o for o in d['slew'].children if o.name.startswith('dmast')][0]; drop(m, ts[1]); drop(d['boom'], ts[2], 4)
    for o in [d['lr'], d['hook']]+d['falls']: onoff(o, ts[3], True)
    helmet('#f0b41c', (2.6,-12.6,ROOF), .8); helmet('#eceae4', (3.05,-12.3,ROOF), 2.2); phm('metal_toolbox', (3.7,-12.2,ROOF), (0,0,.4), 1.0); fly([(a, (1.6,-15.3,ROOF+1.35), (6.6,-2,ROOF+5.0)), (b, (2.3,-15.5,ROOF+1.5), (6.9,-2,ROOF+5.6))], 18, 11); HZ(); SS('छोटी क्रेन', .30, .27, .40, 13, b, RED, tm(6,'छोटी')-.05)
# ------------------------------------------------------------------ 7 piece by piece
def half_taken(yaw=200, left=2):
    R = dismantle_pose(yaw); [onh(o) for o in R['jib'][left:]+[R['ties'], R['trolley'], R['rope']]]; return R
def onh(o):
    for q in [o]+list(o.children_recursive): q.hide_render = True
def jibload(R, parent, z=-3.6, rot=0.0, L_=10.0):
    o = jibpiece(R, 2); o.parent = parent; 
    for q in [o]: q.hide_render = False
    o.location = (-2.5*JL*1.0, 0, z-1.55-1.0); e = empty('jl', (0,0,0), parent, (0,0,rot)); o.parent = e; sling(e, -1.1, [(-3.4,-.6,z-.95),(-3.4,.6,z-.95),(3.4,-.6,z-.95),(3.4,.6,z-.95)]); return e
def s21(a, b):
    done_tower(a, b); R = half_taken(24, 2); d = redder(-.55, 58); dhook(d, 1.6); jl = jibload(R, d['hook'], -2.3, .35); lin(d['slew'], 'rotation_euler', [(a, -.40), (b, -.72)], 2); fly([(a, (8,-44,ROOF+12), (12,0,ROOF+11)), (b, (2,-44,ROOF+14), (13,0,ROOF+12))], 21); HZ(); SS('एकेक तुकडा', .30, .25, .42, 24, b, RED, tm(7,'एकेक')-.05)
def s22(a, b):
    done_tower(a, b); R = half_taken(24, 2); d = redder(-1.05, 25); dhook(d, 5, a); dhook(d, 22, b+.1); [linear(o) for o in [d['hook']]+d['falls']]; jibload(R, d['hook'], -2.3, 1.05); fly([(a, (31,-35,ROOF+17), (18,-20,ROOF-5)), (b, (32,-36,ROOF+12), (18.5,-20,ROOF-15))], 21); HZ(); SS('खाली रस्त्यावर', .34, .575, .46, 26, b, SKY, tm(7,'खाली')-.05)
def s23(a, b):
    done_tower(a, b); R = half_taken(200, 2); d = redder(2.3, 66); dhook(d, 5); Q = R['jib'][1::-1]+[R['cab']]+R['cw'][::1]+[R['cjib'], R['head'], R['turn'], R['ring']]+R['mast'][::-1]; vis_ = [o for o in Q]; M_ = [o for o in R['mast'] if o.location[2] >= -3]; Q = R['jib'][1::-1]+[R['cab']]+R['cw'][:2]+R['cw'][2:]+[R['cjib'], R['head'], R['turn'], R['ring']]+M_[::-1]; t0, t1 = tm(7,'काही')+.1, tm(7,'गायब')+.35
    for o, t in zip(Q, np.linspace(t0, t1, len(Q))): onoff(o, t, False)
    for o in R['mast']:
        if o not in M_: onoff(o, t1, False)
    lin(d['slew'], 'rotation_euler', [(a, 2.4)]+[(a+.3+i*.42, 2.4+(-1.5 if i % 2 else .25)) for i in range(9)], 2); city_t = None; fly([(a, (-30,-50,ROOF+22), (2,0,ROOF+9)), (b, (6,-50,ROOF+17), (3,0,ROOF+7.5))], 24); HZ(); SS('गायब!', .30, .36, .30, 34, b, GREEN, tm(7,'गायब')+.05)
# ------------------------------------------------------------------ 8 the chain
def s24(a, b):
    done_tower(a, b); hole_cover(); d = redder(2.2, 58); dhook(d, 9); fly([(a, (54,-60,ROOF+44), (2,0,ROOF+4)), (b, (38,-48,ROOF+30), (3,0,ROOF+6))], 27); HZ(); SS('ही पण अडकली!', .36, .36, .52, 34, b, RED, tm(8,'अडकली')-.3)
def s25(a, b):
    done_tower(a, b); hole_cover(); d = redder(-1.05, 25); t1 = tm(8,'घेते'); dhook(d, 34, a); dhook(d, 3.5, t1+.25); [linear(o) for o in [d['hook']]+d['falls']]; o = boomlot(BLU, .85, 4, 5.4); o.parent = d['hook']; o.location = (0,0,-4.0); o.rotation_euler[2] = 1.05; sling(d['hook'], -1.0, [(-1.3,-.4,-3.1),(1.3,-.4,-3.1),(-1.3,.4,-3.1),(1.3,.4,-3.1)]); fly([(a, (41,-41,ROOF+12), (16,-16,ROOF-5)), (b, (38,-44,ROOF+10), (15,-14,ROOF+5))], 31); HZ(); SS('अजून हलकी क्रेन', .36, .25, .54, 24, b, SKY, tm(8,'हलकी')-.05)
def s26(a, b):
    done_tower(a, b); hole_cover(); d = redder(2.2, 60); [onh(o) for o in [d['boom'], d['lr'], d['hook']]+d['falls']]; B_ = bluder((-5,-6.5), -.35, 60); dhook(B_, 1.3); g = Geo(); lat4(g, (-4,0,-3.4), (4,0,-3.4), .78, .78, cpaint(REDC, .4), .075, .85); e = obj(g, 'rb', B_['hook']); e.rotation_euler[2] = .4; e.scale = (1.7,)*3; e.location[2] = 1.9; sling(B_['hook'], -.8, [(-3.6,0,-3.3),(3.6,0,-3.3)]); lin(B_['slew'], 'rotation_euler', [(a, -2.35), (b, -2.75)], 2); fly([(a, (-7,-37,ROOF+7.5), (-4,-4,ROOF+6.5)), (b, (-2,-37,ROOF+8), (-4,-5,ROOF+7.5))], 23); HZ(); SS('तिचेही तुकडे', .68, .25, .46, 22, b, SKY, tm(8,'तुकडे')-.05)
# ------------------------------------------------------------------ 9 the last one
def s27(a, b):
    done_tower(a, b); hole_cover(); P = handcrane(); P['root'].location = (3,-6,ROOF); P['root'].rotation_euler[2] = -.5; m = tm(9,'उरलेली'); fly([(a, (46,-58,ROOF+40), (2,-3,ROOF+1)), (a+(b-a)*.62, (10.2,-14.8,ROOF+4.6), (2.9,-5.4,ROOF+1.3)), (b, (8.0,-13.6,ROOF+3.4), (3.0,-5.6,ROOF+1.35))], 27); HZ(); SS('इतकी छोटी!', .34, .27, .46, 6.2, b, GREEN, tm(9,'इतकी')-.05)
def s28(a, b):
    done_tower(a, b, cars=False); P = handcrane(); P['root'].location = (3,-6,ROOF); P['root'].rotation_euler[2] = -.5; cx, cy = 3.9, -8.2
    for i, (c, x, y, r) in enumerate((('#f0b41c',-.62,-.10,.9), ('#f4f3ee',-.22,-.34,2.2), ('#e0582a',.22,-.30,1.2), ('#2a66b0',.60,-.02,2.6))): helmet(c, (cx+x, cy+y, ROOF), r)
    phm('combination_wrench', (cx-.15,cy-.72,ROOF+.01), (0,0,.5), 1.3); phm('adjustable_wrench', (cx+.25,cy-.78,ROOF+.01), (0,0,-.7), 1.3); phm('garden_gloves_01', (cx-.62,cy-.62,ROOF+.01), (0,0,1.0), 1.0); phm('metal_toolbox', (cx+1.05,cy+.45,ROOF), (0,0,-.5), 1.0); lin(P['arm'], 'location', [(a+.4, (0,0,0)), (b, (.05,0,.28))]); lin(P['arm'], 'rotation_euler', [(a+.4, 0), (b, .22)], 2); [onh(P[k]) for k in ('rope', 'hook')]
    fly([(a, (cx+.2,cy-2.15,ROOF+.95), (cx,cy+.25,ROOF+.52)), (b, (cx-.15,cy-2.05,ROOF+.85), (cx-.05,cy+.25,ROOF+.55))], 25, 6.3, ); HZ(); SS('चार कामगार', .68, .30, .46, 2.0, b, AMBER, tm(9,'चार')-.05)
def brushed(c='#d3d6d7'):
    def f(): n = N('brush'); o = n.coord('Object', (90,90,1.2)); a = n.noise(3, 4, .6, o); n.p(Base_Color=n.mix(a, srgb(c), srgb('#b3b7b9')), Metallic=.55, Roughness=n.math('ADD', .22, n.math('MULTIPLY', a, .16))); n.bump(a, .06, .002); return n.m
    return pmat(('brush', c), f)
def liftset(open_=1.0):
    """service lift landing: painted wall, steel frame, two-leaf door, car with padded walls. opening 1.5 m wide at x = 0, wall face at y = 0, car behind (+y). returns door leaves"""
    w = C.scene.world; g = Geo(); wl = pbrm('rectangular_facade_tiles_02', 1.8, '#ece4d2', .8); ce = simple('#eee9dd', .8, name='ceil', bump=.06); st, dk = brushed(), darkm(); fl = pbrm('granite_tile', 1.6, '#d8d0c2', .8); W_, H_ = .78, 2.15
    g.obox((0,0), X_, Y_, -5, -W_-.16, 0, .25, 0, 3.0, wl); g.obox((0,0), X_, Y_, W_+.16, 5, 0, .25, 0, 3.0, wl); g.obox((0,0), X_, Y_, -W_-.16, W_+.16, 0, .25, H_+.16, 3.0, wl); [g.obox((0,0), X_, Y_, *sorted((s*W_, s*(W_+.16))), -.03, .25, 0, H_+.16, st) for s in (-1, 1)]; g.obox((0,0), X_, Y_, -W_, W_, -.03, .25, H_, H_+.16, st); g.obox((0,0), X_, Y_, -5, 5, -6, .0, -.1, 0, fl); g.obox((0,0), X_, Y_, -5, 5, -.02, 0, 0, .12, pbrm('granite_tile', 1.0, '#6a635a', .8)); g.obox((0,0), X_, Y_, -5, 5, -6, .25, 3.0, 3.1, ce); g.obox((0,0), X_, Y_, -W_, W_, 0, .32, -.02, .0, st); [g.obox((0,0), X_, Y_, *sorted((s*5, s*5.2)), -6, .25, 0, 3, wl) for s in (-1, 1)]
    mt = pbrm('metal_plate', 1.2, '#9a9da0', .7); g.obox((0,0), X_, Y_, -1.15, 1.15, .30, 2.6, -.05, 0, mt); pad = simple('#8c8a80', .8, name='pad', bump=.3); g.obox((0,0), X_, Y_, -1.15, 1.15, 2.6, 2.66, 0, 2.5, st); [g.obox((0,0), X_, Y_, *sorted((s*1.15, s*1.21)), .30, 2.66, 0, 2.5, st) for s in (-1, 1)]; g.obox((0,0), X_, Y_, -1.15, 1.15, .3, 2.66, 2.5, 2.56, wpaint('#d9dad6')); [g.obox((0,0), X_, Y_, x-.35, x+.35, 1.0, 1.5, 2.47, 2.5, quiet(emis('#fff6e6', 9))) for x in (-.5, .5)]; [g.cyls([A(-1.0,2.52,z)], [A(1.0,2.52,z)], .02, st, 12) for z in (.5, .95)]; [g.obox((0,0), X_, Y_, *sorted((s*1.13, s*1.15)), .4, 2.5, z, z+.16, pbrm('plywood', 1.5, '#b88f5a', .8)) for s in (-1, 1) for z in (.25, .75)]
    obj(g, 'landing', bev=.004); L = []
    for s in (-1, 1): e = empty('leaf', (0,0,0)); g = Geo(); g.obox((0,0), X_, Y_, *sorted((s*.005, s*(W_+.02))), .12, .17, .01, H_, st); g.obox((0,0), X_, Y_, *sorted((s*.005, s*.02)), .115, .12, .01, H_, dk); obj(g, 'leafm', e); e.location[0] = s*W_*open_; L.append(e)
    def dr(d, Fn, im): d.rectangle([0,0,500,200], fill='#0a0c0e'); d.text((250,104), '50 ▼', font=Fn(150), fill='#ff5a3c', anchor='mm')
    area((0,-2.2,2.95), 330, '#fff3de', 2.4, (0,-1.6,0)); area((0,1.4,2.44), 130, '#fff4e2', .9, (0,1.4,0)); area((-3.5,-3.5,2.4), 200, '#dbe9ff', 1.5, (0,0,1)); return L
def display(tx, loc, w=.42, rot=(PI/2,0,0)):
    def dr(d, Fn, im): d.rectangle([0,0,640,260], fill='#090b0d'); d.text((320,140), tx, font=Fn(190), fill='#ff6a45', anchor='mm')
    return pic(paint('disp_'+hashlib.md5(tx.encode()).hexdigest()[:6], (640,260), dr), w, w*260/640, loc, rot, None, 2.2, .3, False, 'disp')
def indoor(): hdri('day', rot=0, k=.9, sun=(40, 200), e=0)
def s29(a, b):
    indoor(); liftset(1); display('५०', (0,-.035,2.24)); g = Geo(); m = cpaint(GRN, .5); P = handcrane(); e = P['root']; [onh(P[k]) for k in ('rope', 'hook', 'base', 'arm')]; e.location = (.62,2.15,-.1); e.rotation_euler = (-.16,0,0)
    P2 = handcrane(); [onh(P2[k]) for k in ('rope', 'hook', 'base', 'winch', 'post')]; P2['root'].location = (-.55,1.75,2.25); P2['root'].rotation_euler = (0,PI/2+.05,.5); P3 = handcrane(); [onh(P3[k]) for k in ('rope', 'hook', 'arm', 'post', 'winch')]; P3['root'].location = (.10,1.25,0); P3['root'].scale = (.62,)*3; phm('metal_toolbox', (-.62,.95,0), (0,0,.3), 1.1); helmet('#f0b41c', (.68,.78,0), 2.4); hk = empty('htk', (0,0,0)); phm('hand_truck', (0,0,0), (0,0,0), 1.0, hk).location = (0,0,0); hk.location = (1.55,-.45,0); hk.rotation_euler[2] = -.5
    fly([(a, (.75,-3.6,1.55), (0,.9,1.12)), (b, (.35,-2.9,1.5), (0,1.1,1.10))], 24, 8); SS('सर्व्हिस लिफ्ट', .50, .235, .50, 2.2, b, AMBER, tm(9,'सर्व्हिस')-.05)
def s30(a, b):
    """button panel: ground floor lights up"""
    indoor(); g = Geo(); st = brushed(); g.obox((0,0), X_, Y_, -.60, .60, 0, .03, -.9, .9, brushed('#c3c8ca')); g.obox((0,0), X_, Y_, -.135, .135, -.008, 0, -.34, .36, st); obj(g, 'panel', bev=.003); bpy.context.view_layer.update(); tp = tm(9,'बटण')+.02
    def btn(tx, x, z, on=False):
        e = empty('bt', (x,0,z)); revolve('rg', [(.033,-.012),(.036,-.0165),(.040,-.0165),(.042,-.008),(.033,-.008)], alum('#d5d8da', .2, .95), e, 48); cyl('fc', (0,-.009,0), (0,-.0155,0), .0325, simple('#eceff0', .25, .2, coat=.3, name='btf'), e, 48, .002)
        def dr(d, Fn, im): d.text((128,136), tx, font=Fn(150), fill='#17191c', anchor='mm')
        pic(paint('btn_'+hashlib.md5(tx.encode()).hexdigest()[:6], (256,256), dr), .046, .046, (0,-.0158,0), (PI/2,0,0), e, 0, .4); return e
    for i, tx in enumerate(('५०','४९','४८','४७','३','२','१')): btn(tx, (-.062, .062)[i % 2], .225-.095*(i//2))
    G = btn('G', .062, -.06); G.name = 'G'
    # lit ring
    m = quiet(emis('#3ddc7a', .0)); r_ = revolve('lit', [(.0335,-.0166),(.0335,-.0175),(.0405,-.0175),(.0405,-.0166)], m, G, 64); em = next(x for x in m.node_tree.nodes if x.type in ('EMISSION', 'BSDF_PRINCIPLED')); sk = em.inputs['Strength'] if em.type == 'EMISSION' else em.inputs['Emission Strength']
    for t, v in ((tp-.04, 0), (tp, 7)): sk.default_value = v; sk.keyframe_insert('default_value', frame=F(t))
    lin(G, 'location', [(tp-.16, 0), (tp-.03, .006), (tp+.14, .006), (tp+.30, 0)], 1); display('५०', (0,-.0095,.305), .17)
    def dr(d, Fn, im): d.text((500,80), 'ग्राउंड फ्लोर', font=Fn(110), fill='#2a2d30', anchor='mm')
    pic(paint('gfl', (1000,160), dr), .15, .024, (.0,-.0092,-.135), (PI/2,0,0), None, 0, .5); [cyl('scr', (x,-.0078,z), (x,-.0105,z), .0055, steelm(), None, 16, .001) for x in (-.122,.122) for z in (-.327,.347)]; area((-.7,-.9,.9), 34, '#fff3e0', .5, (0,0,0)); area((.9,-.7,.2), 14, '#cfe4ff', .5, (0,0,0))
    fly([(a, (.10,-.80,.10), (.012,0,.05)), (b, (.085,-.50,.0), (.048,0,-.035))], 34, 7.1, [(a, .80), (b, .50)])
def s31(a, b):
    indoor(); L = liftset(1); d0 = display('५०', (0,-.035,2.24)); d1 = display('४९', (0,-.035,2.24)); d2 = display('४८', (0,-.035,2.24)); [onoff(d0, a+.35, False), onoff(d1, a+.35, True), onoff(d1, a+.62, False), onoff(d2, a+.62, True)]; P3 = handcrane(); [onh(P3[k]) for k in ('rope', 'hook', 'arm', 'post', 'winch')]; P3['root'].location = (.10,1.25,0); P3['root'].scale = (.62,)*3; phm('metal_toolbox', (-.62,.95,0), (0,0,.3), 1.1); [lin(e, 'location', [(a-.1, s*.55), (a+.42, 0)], 0) for e, s in zip(L, (-1, 1))]; fly([(a, (.5,-2.7,1.5), (0,0,1.32)), (b, (.3,-2.5,1.5), (0,0,1.36))], 24, 8); SS('ग्राउंड फ्लोर', .50, .56, .50, 1.9, b, GREEN, a+.1)
# ------------------------------------------------------------------ 10 end
def skyline(a, b, n=5, seed=4, **k):
    c = done_tower(a, b, **k); crane_at(ROOF, -40); i = np.where((c['I'] < c['nt']) & (np.hypot(c['P'][:,0], c['P'][:,1]) > 90))[0]; return c, i
def s32(a, b):
    c, ix = skyline(a, b); cp, tg = A(95,-150,ROOF+30), A(-25,60,ROOF-25); d = (tg-cp)/np.linalg.norm(tg-cp); k = 0
    for i in ix[np.argsort(np.hypot(c['P'][ix,0]-cp[0], c['P'][ix,1]-cp[1]))]:
        v = A(*c['P'][i][:2], 0)-A(cp[0], cp[1], 0); q = np.linalg.norm(v); o = c['M'][c['I'][i]]; h = o.dimensions.z*c['S'][i]
        if 170 < q < 620 and (v[:2]/q)@(d[:2]/np.linalg.norm(d[:2])) > .965 and h > 85: R = tower_crane(fine=False, ropes=False, below=3, free=21, name='T'); R['root'].location = (*c['P'][i][:2], h-4); R['slew'].rotation_euler[2] = k*1.9+.4; k += 1
        if k >= 5: break
    print('cranes', k); fly([(a, tuple(cp), tuple(tg)), (b, (70,-150,ROOF+36), (-28,60,ROOF-22))], 25); HZ(); SS('क्रेन दिसली?', .66, .24, .46, 90, b, AMBER, tm(10,'क्रेन')-.05)
def s33(a, b):
    done_tower(a, b); R = crane_at(ROOF, -62, 20, 12); z = ROOF+27; spin(R, [(a, -64), (b, -60)]); fly([(a, (17,-15,z+4.5), (1.0,-1,z+3.0)), (b, (15,-16,z+5.2), (1.0,-1,z+3.2))], 24, 14); HZ()
def s34(a, b):
    c, ix = skyline(a, b, low=SOUTH); fly([(a, (-120,-250,150), (0,0,140)), (b, (-88,-236,166), (2,0,142))], 25); HZ(); SS('सगळ्यात उंच?', .30, .26, .46, 150, b, AMBER, tm(11,'सगळ्यात')-.05)
def s35(a, b):
    R = (done_tower(a, b), crane_at(ROOF, -35))[1]; spin(R, [(a, -40), (b, -30)]); fly([(a, (82,-92,234), (3,0,192)), (b, (70,-104,238), (3,0,192))], 25); HZ()
# ------------------------------------------------------------------ run
def make(name):
    reset(); a, b = CUTS[name]; T0[0] = a; pe.T0[0] = a; globals()[name](a, b); setup(bounces=4); s = C.scene; c = s.cycles; c.denoising_prefilter = 'FAST'; c.denoising_quality = 'BALANCED'; c.adaptive_min_samples = 3; s.frame_start = 1; return a, b
def campath(out, n):
    """exact camera rotation of every frame -> cam.json; grade.py turns the sky with it"""
    s = C.scene; c = s.camera; k = [o for o in D().objects if o != c and o.type in ('MESH', 'CURVE', 'POINTCLOUD', 'VOLUME') and not o.hide_viewport]
    for o in k: o.hide_viewport = True
    R = []
    for f in range(1, n+2): s.frame_set(f); R.append([list(v) for v in c.matrix_world.to_3x3().normalized()])
    for o in k: o.hide_viewport = False
    vf = c.data.view_frame(scene=s); json.dump(dict(f=.5/max(abs(v[1]/v[2]) for v in vf), R=R), open(f'{out}/cam.json', 'w')); s.frame_set(1)
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), flush=True)
    if mode == 'still':
        w, h, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 6); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'
        for i, x in enumerate(sys.argv[4].split(',')): t = a+(b-a)*float(x[1:]) if x[0] == '%' else float(x); t1 = time.time(); s.frame_set(int(round(F(t)))); p = out.replace('.png', f'_{i}.png'); s.render.filepath = os.path.abspath(p)+'.exr'; bpy.ops.render.render(write_still=True); grade_still(os.path.abspath(p)+'.exr', p, name); print(f'  {name} {t:.2f} {time.time()-t1:.1f}s', flush=True)
    else:
        w, h, n = [int(x) for x in sys.argv[4:7]]; s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True; im = s.render.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception: pass
        N_ = round(b*30)-round(a*30); im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'DWAA' if name in FAST else 'ZIP'; W = sys.argv[7:]; s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); campath(out, N_+1)
        if W: runs = [(int(W[0]), int(W[1]), int(W[2]) if len(W) > 2 else 1)]
        elif name in FAST: runs = [(1, N_, 1)]
        else:       # every second frame, plus every frame while a board pops in or out
            runs = [(1, N_+1, 2)]+[(max(2, int(F(p))//2*2-2), min(N_, int(F(q))+2), 2) for p, q in POPS if F(p) < N_]
        for s.frame_start, s.frame_end, s.frame_step in runs: bpy.ops.render.render(animation=True)
        print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)

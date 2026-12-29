"""40 shots of the taja-dairy reel. usage: python3 scenes.py <shot> still <out.png> <sec,sec..> [w h spp] | python3 scenes.py <shot> render <outdir> [w h spp] [f0 f1 [step]]
Times are absolute voiceover seconds. Shots in FAST are rendered at every frame, the rest at every 2nd (grade.py rebuilds the in-betweens). Every set is full size: no table-top models."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
from env import note_sheet, stack, bundle
CUTS = {k: tuple(v) for k, v in json.load(open(HERE+'/shots.json'))['cuts'].items()}; FAST = {'s01', 's03', 's04', 's07', 's08', 's12', 's13', 's14', 's18', 's25', 's31', 's32', 's36'}; T0 = 0
OWN, DEL, FRM = 'v08', 'w02', 'kaka2'
def F(t): return (t-T0)*30+1
def linear(o): J.linear(o)
def pop(o, t, d=.2, s=1.0): J.popin(o, F(t), d*30, s)
def drop(o, t, h=.5, d=.20):
    x, y, z = o.location; f = F(t); s0 = tuple(o.scale)
    for q in range(6): u = q/5; o.location = (x, y, z+h*(1-u*u)); o.keyframe_insert('location', frame=f-d*30*(1-u))
    linear(o)
    for ff, v in ((f-d*30-1, 0), (f-d*30, 1)): o.scale = tuple(a*v for a in s0); o.keyframe_insert('scale', frame=ff)
def slide(o, keys): key(o, 'location', [(F(t), p) for t, p in keys])
def spin(o, keys): key(o, 'rotation_euler', [(F(t), (0,0,r)) for t, r in keys])
def cam(a, b, p0, t0, p1, t1, lens=35, f=8, focus=None): camera([(F(a), p0, t0), (F(b), p1, t1)], lens, f, focus or (Vector(p1)-Vector(t1)).length)
def carry(who, clip, loc, rot, start, nf, phase=0, speed=1.0, z=.93, full=True):
    """avatar walking with a crate in both hands"""
    X, Y, Z = .422, .324, .17; e, a, o = walk(who, clip, loc, rot, start, nf, phase, speed) if nf else P(who, clip, loc, rot, start, 0); cr, B = grip(e, a, rot, start, (0, -.15-Y/2, z), (X, Y, Z)); c = crate(tuple(B), 0, cr, (4,3), full); return e, a, cr
def held(e, a, rot, f, off, size, up=.02, back=.0, spread=.012, tilt=0):
    """empty between both hands (bottom centre of the carried thing)"""
    cr, B = grip(e, a, rot, f, off, size, spread, back, up); return empty('hb', tuple(B), cr, (tilt,0,0))
def smile(a, k=1.0):
    """light smile: moves mouth corners, cheeks and brows (bone space, cm) on top of the clip"""
    for n, (out, up, back) in {'MouthCorner': (.42,.50,.22), 'Cheek': (.10,.32,.0), 'MouthBottom': (.12,.10,.06), 'InnerEyebrow': (.10,.18,0), 'OuterEyebrow': (0,.10,0), 'EyeBlinkBottom': (0,.07,0)}.items():
        for sd, sg in (('L', 1), ('R', -1)):
            b = a.pose.bones.get(f'Bip01 {sd}{n}')
            if b: b.location = b.location+b.bone.matrix_local.to_3x3().inverted()@Vector((-back*k, sg*out*k, up*k))
_P = P
def P(*q, **k): r = _P(*q, **k); smile(r[1]); return r
# ------------------------------------------------------------------ hook: milk crown on the farm
def s01(a, b):
    sky(**SUNNY); farm(F(a), F(b), trough=True); farmtable((0,-2.2,0)); bottle((0,-2.2,.92), .0); splash('crown', (0,-2.2,.921), F(a)-7); light('AREA', (-.8,-3.6,1.7), 9, '#fff3df', .8, (0,-2.2,1.0)); cam(a, b, (.16,-3.10,1.12), (0,-2.2,1.075), (-.10,-2.92,1.09), (0,-2.2,1.072), 40, 11, .8)
def stall(seed=0):
    """road-side loose milk seller: bamboo rail with knotted bags, drums"""
    plane('pv', -40, 40, -20, 3.2, 0, textured('dirt_color.jpg', None, .5, .9, '#d9c3a0', .5, 'FLAT', .8) if False else env.soil_mat(0, .10)); plane('rd', -60, 60, 3.2, 10, .01, asphalt()); plane('gr', -100, 100, 10, 200, 0, GRASS()); W = WOOD('#b78a4e', 1.2, .7)
    for x in (-1.0,1.0): cyl('bp', (x,0,0), (x,0,2.0), .035, W, None, 12)
    cyl('br', (-1.15,0,1.72), (1.15,0,1.72), .028, W, None, 12); B = []
    for i, x in enumerate((-.72,-.36,0,.36,.72)): h = empty('hk', (x,-.045,1.66)); tube('hook', [(0,.045,.085),(0,.0,.09),(0,-.03,.06),(0,0,.0)], .004, STEEL(), h, 3); m = milkbag((0,0,-.02), .7*i, 1.15, h, i % 3); B.append(h)
    dm = simple('#2f6fb5', .4, coat=.2, name='drum'); [revolve('dr', [(.001,0),(.24,0),(.26,.02),(.26,.62),(.22,.70),(.12,.72),(.12,.77),(.001,.78)], dm, None, 40, (x,y,0), axis='Z', angle=40) for x, y in ((-.95,.75),(-.35,.9))]; box('tb', (1.2,.6,.05), (.65,.8,.72), W, None, .01); [box('tl', (.05,.05,.7), (.65+sx*.55,.8+sy*.25,.35), W, None, .005) for sx in (-1,1) for sy in (-1,1)]; [milkbag((.25+i*.27,.75,.955), i, .95, None, i % 3) for i in range(4)]
    [env.tree(k, (x,y,0), h) for k, x, y, h in (('neem1',-7,14,8),('mango1',5.5,15,7.5),('mango2',-1,22,9))]; env.house((-3.2,16,0), 0, '#e0b98a', 6, 4, 3); return B
def s02(a, b):
    sky(**SUNNY); B = stall()
    for i, h in enumerate(B):
        for f in range(int(F(a)), int(F(b))+3, 2): h.rotation_euler = (.05*math.sin(f*.16+i), .09*math.sin(f*.13+i*1.3), 0); h.keyframe_insert('rotation_euler', frame=f)
    cam(a, b, (-.60,-1.75,1.45), (-.10,0,1.42), (.35,-1.30,1.47), (.05,0,1.46), 32)
def s03(a, b):   # the bag falls and bursts
    sky(**SUNNY); stall(); t1 = 5.12; m = milkbag((0,-.75,.24), .4, 1.15, None, 1); f1 = F(t1); m.location.z = 1.5
    for q in range(8): u = q/7; m.location.z = .235+1.25*(1-u*u); m.keyframe_insert('location', frame=f1-11*(1-u))
    linear(m); [(setattr(m, 'scale', (v,)*3), m.keyframe_insert('scale', frame=f)) for f, v in ((f1-1,1.15),(f1,1.15),(f1+1,.001))]; splash('burst', (0,-.75,.004), f1, None, 1.55); t = prism('rag', [(0,0),(.12,.03),(.16,.10),(.05,.13),(-.06,.08)], -.002, .002, simple('#eceae0', .15, coat=1, name='plt'), None, .001, (.02,-.78,.016), (PI/2,0,.4)); key(t, 'scale', [(f1-1,(0,0,0)),(f1+2,(1,1,1))]); cam(a, b, (.10,-2.15,.62), (0,-.7,.30), (-.06,-1.95,.50), (0,-.72,.14), 30)
def s04(a, b):
    sky(**SUNNY); farm(F(a), F(b)); farmtable((0,-2.2,0)); o = bottle((0,-2.2,.92), 0); spin(o, [(a, -1.5), (a+.75, .05), (b, .12)]); cam(a, b, (-.26,-2.86,1.10), (0,-2.2,1.045), (.02,-2.72,1.08), (0,-2.2,1.04), 33, 9, .55); light('AREA', (-.8,-3.2,1.6), 6, '#fff3df', .7, (0,-2.2,1.0))
def s05(a, b):   # straight from the farm
    sky(**SUNNY); farm(F(a), F(b)); hay((-5.2,1.2,0), .9); e, k, _ = P(FRM, 'm_idle_neutral_01', (.80,1.55,0), .35, F(a), 10); look(k, .35, .05, -.25); [can((x,y,0), r, 1, l) for x, y, r, l in ((.05,1.25,.2,True),(-.42,1.55,1.0,True),(-.18,.92,.4,False))]; crate((1.75,1.0,0), -.2, None, (4,3), True, seed=2); light('AREA', (-2,-3,3), 90, '#fff0da', 2, (.6,1.6,1)); cam(a, b, (-1.7,-2.9,1.40), (.15,2.0,1.35), (-.5,-1.9,1.38), (.25,2.0,1.30), 28)
def s06(a, b):
    sky(**SUNNY); society(3); cam(a, b, (-3.5,-13,1.7), (-1.0,14,13.6), (1.5,-11,2.6), (.3,14,14.2), 19, 11)
def s07(a, b):   # the name
    sky(**SUNNY); signwall(); e, L, dr, (x, y1) = logo3d((0,-.03,2.15), 1.0); [pop(q, 12.40+i*.17, .24) for i, q in enumerate(L)]; dr.location = (x,y1,.09); dr.scale = (0,0,0); [setattr(o, 'hide_render', False) for o in ()]; plant((-1.6,-.5,0), 1.3); plant((1.65,-.5,0), 1.2); farmtable((0,-.55,0), .62, 1.2) if False else None; [crate((.35*0+s*.0,-.55,i*.195), .05*i, None, (4,3), i == 2, seed=i) for i in range(3) for s in (1,)]; cam(a, b, (-1.0,-3.7,1.45), (0,0,1.78), (.12,-3.1,1.55), (0,0,1.86), 28)
def s08(a, b):   # the anusvara is a drop of milk
    sky(**SUNNY); signwall(); e, L, dr, (x, y1) = logo3d((0,-.03,2.15), 1.0); t1 = 15.85; f1 = F(t1)
    for q in range(12): u = q/11; dr.location = (x, y1+1.9*(1-u*u), .10); dr.keyframe_insert('location', frame=f1-24*(1-u))
    linear(dr); [(setattr(dr, 'scale', s), dr.keyframe_insert('scale', frame=f1+f)) for f, s in ((-24,(.92,1.12,.92)),(-1,(.90,1.16,.90)),(2,(1.30,.72,1.2)),(6,(.88,1.16,.9)),(10,(1.08,.93,1.05)),(15,(1,1,1)))]
    r = np.random.default_rng(3)
    for i in range(26):   # tiny droplets thrown off at contact
        an = r.uniform(0, 6.28); v = r.uniform(.35,1.0); o = _bead(e, r.uniform(.006,.019))
        s0 = tuple(o.scale)
        for f in range(0, 19, 2): t = f/30; o.location = (x+.06*math.cos(an)+v*math.cos(an)*t, y1-.02+.05*math.sin(an)+(v*math.sin(an)+.55)*t-4.2*t*t, .12+r.uniform(.0,.02)+.5*v*t); o.keyframe_insert('location', frame=f1+f)
        for f, k in ((-1,0),(0,1),(12,1),(18,0)): o.scale = tuple(q*k for q in s0); o.keyframe_insert('scale', frame=f1+f)
    camera([(F(a), (.02,-2.35,2.10), (.05,0,2.24)), (F(14.9), (.22,-1.75,2.36), (x-.06,0,2.62)), (F(15.9), (.20,-1.55,2.42), (x-.08,0,2.60)), (F(b), (-.02,-2.30,2.18), (.05,0,2.30))], 32, 11, 1.8)
def _bead(e, r_):
    k = ('bead',)
    if k not in MESHC or MESHC[k].name not in D().meshes: o = revolve('bd', [(max(.0005, math.cos(t)), math.sin(t)) for t in np.linspace(-PI/2, PI/2, 12)], MILK(), None, 20, axis='Z', angle=180); MESHC[k] = o.data; D().objects.remove(o)
    o = link(D().objects.new('bd', MESHC[k]), e); o.scale = (r_,)*3; return o
def s09(a, b):   # short name, instant trust
    sky(**MORN); landing(1, (-1.45,), x0=0); plant((-1.25,-.32,0), 1.0); e, k, _ = P('w21', 'f_idle_neutral_01', (0,-.62,0), 0, F(a), 20); q = held(e, k, 0, F(a), (0,-.36,1.06), (.085,.085,.22)); bottle((0,0,0), 0, q); look(k, 0, .03); light('AREA', (-1.4,-2.6,2.2), 26, '#fff0da', 1.2, (0,-.6,1.3)); cam(a, b, (.55,-2.5,1.42), (0,-.6,1.28), (.22,-1.95,1.40), (0,-.6,1.29), 34, 8, 1.6)
def s10(a, b):   # costly main-road shop
    sky(**SUNNY); mainroad(); t = label('भाडं फार जास्त', .30, (0,-.20,1.75), (PI/2,0,0), '#ffffff', None, bg=RED, pad=(.5,.25)); pop(t, 21.75, .22); cam(a, b, (-3.4,-10.2,1.5), (-.5,0,2.7), (.2,-7.4,1.6), (0,0,2.45), 24)
def s11(a, b):   # only a small chiller and clean crates
    sky(**ROOM); dairy((6,0)); camera([(F(a), (-.90,-1.55,1.35), (-1.12,1.8,1.12)), (F(24.25), (-.55,-1.35,1.32), (-.98,1.8,1.05)), (F(25.1), (.55,-1.30,1.25), (1.35,1.7,.62)), (F(b), (.72,-.95,1.18), (1.42,1.7,.60))], 27, 9, 2.8)
def s12(a, b):   # packing before seven
    sky(**MORN); dairy((5,40), stacks=True); steeltable((0,.45,0)); r = np.random.default_rng(2)
    for i in range(7):
        x = -.60+i*.20; bottle((x,.34,.86), r.uniform(-.1,.1), None, capped=i < 1); 
        if i: c = cap((x,.34,.86+.2035), 0, None, cap_png()); drop(c, 25.86+i*.24, .16, .16)
    [bottle((-.70+i*.15,.62,.86), 0) for i in range(10)]; cam(a, b, (-.95,-1.0,1.38), (-.28,.45,1.12), (.35,-.85,1.32), (.16,.45,1.10), 28)
def s13(a, b):   # at the door
    sky(**MORN); xs, H = landing(2, (0,), 3.2, .4); e, k, cr = carry(DEL, 'm_walk_neutral_01', (-2.2,-1.15,0), PI/2, F(a), F(b)-F(a)); bottle((1.55,-.55,0), 0); bottle((1.72,-.50,0), .3); light('AREA', (-.5,-2.3,2.7), 30, '#fff0da', 1.6, (-1,-1,1)); cam(a, b, (.6,-4.2,1.40), (-1.0,-.8,1.14), (1.0,-3.4,1.36), (-.05,-.8,1.10), 28)
# ------------------------------------------------------------------ products
def shopcounter(): sky(**ROOM); kitchen()
def s14(a, b):   # milk alone leaves little
    sky(**ROOM); dairy((8,0)); steeltable((0,.45,0)); bottle((-.13,.32,.86), 0); r = np.random.default_rng(1); N_ = []
    for i in range(9): o = note_sheet(None, .035); u = i/8-.5; o.location = (.06+u*.20, .185-.10*u*u, .8625+i*.0013); o.rotation_euler = (0,0,PI/2-u*1.0); N_.append(o)
    for i, o in enumerate(N_[:0:-1]):
        t = 31.95+i*.17; p = Vector(o.location); f0 = F(t); r0 = o.rotation_euler.z
        for q in range(0, 21, 2): u = q/20; o.location = p+Vector((u*u*1.1, -.05*u, .30*math.sin(u*2.2)+.1*u)); o.rotation_euler = (u*2.2, u*1.7, r0+u*1.5); o.keyframe_insert('location', frame=f0+q); o.keyframe_insert('rotation_euler', frame=f0+q)
        linear(o); o.scale = (1,1,1); o.keyframe_insert('scale', frame=f0+17); o.scale = (.001,)*3; o.keyframe_insert('scale', frame=f0+20)
    [crate((.40+0*i,.62,.86+i*0), .1, None, (4,3), True) for i in range(1)]; cam(a, b, (-.30,-.44,1.36), (-.03,.27,.935), (.02,-.34,1.33), (.0,.26,.925), 31, 9, .78)
def s15(a, b):   # thick matka dahi
    shopcounter(); m = matka((0,-.02,.88), .4); drop(m, 34.55, .22, .22); matka((-.27,.10,.88), 1.2, .92); matka((.26,.13,.88), 2.2, .92); sp = empty('sp', (0,0,0)); tube('sh', [(.10,-.02,.17),(.045,-.012,.10),(.012,-.006,.040)], .0042, STEEL(), sp, 4); b_ = revolve('sb', [(.001,-.006),(.014,-.004),(.021,.004),(.022,.005),(.014,-.002),(.001,-.004)], STEEL(), sp, 28, (0,0,.030), axis='Z'); lumpy('sd', .019, .036, dahi_mat(), sp, .004, 28, 4); sp.location = (-.02,-.03,1.03); slide(sp, [(35.2,(.10,-.10,1.36)),(35.65,(-.018,-.035,1.005)),(36.0,(.0,-.05,1.06)),(b,(.02,-.07,1.12))]); cam(a, b, (-.32,-.70,1.36), (0,0,.965), (.06,-.60,1.32), (0,0,.985), 33, 9, .72)
def s16(a, b):
    shopcounter(); paneer((0,-.03,.88), .15, 1.15); bottle((-.24,.16,.88), .2); ghee((.22,.17,.88), -.2); cam(a, b, (.32,-.56,1.24), (0,0,.915), (.10,-.50,1.20), (0,0,.915), 34, 9, .6)
def s17(a, b):
    shopcounter(); o = ghee((0,-.05,.88), .0, 1.1); spin(o, [(a, -.8), (b, .05)]); ghee((-.16,.09,.88), .2, 1.05); ghee((.17,.10,.88), -.2, 1.05); bw = STEEL(); revolve('gb', [(.001,0),(.028,0),(.042,.024),(.045,.033),(.041,.030),(.026,.006),(.001,.005)], bw, None, 48, (.14,-.13,.88), axis='Z', angle=60); revolve('gm', [(.001,.024),(.0385,.024)], mat('gm', lambda: (lambda n: (n.p(Base_Color=srgb('#e8a81a'), Roughness=.06, Coat_Weight=1, Emission_Color=srgb('#e89a10'), Emission_Strength=.12), n.m)[1])(N('gm'))), None, 40, (.14,-.13,.88), axis='Z'); cam(a, b, (-.26,-.52,1.08), (.02,0,.935), (.02,-.46,1.07), (.02,0,.94), 34, 9, .52)
# ------------------------------------------------------------------ twist: the printed cap
def s18(a, b):
    sky(**ROOM); dairy((6,0)); steeltable((0,.45,0)); bottle((0,.30,.86), 0, None, cap_png(stage=0)); [bottle((x,.62,.86), .1) for x in (-.3,-.15,.15,.3)]; camera([(F(a), (-.30,-.30,1.06), (0,.30,.985)), (F(b), (-.03,.12,1.36), (0,.300,1.07))], 33, 8, .42)
def s19(a, b):   # laser prints time
    sky(**ROOM); dairy((6,0)); steeltable((0,.45,0)); bottle((0,.30,.86), 0, None, cap_png(stage=0)); [bottle((x,.42,.86), .1) for x in (-.13,.13)]; r = .0262; z = .86+.2035+.0170
    for k, (st, t) in enumerate(((1,41.05),(2,41.75))):   # each printing stage is a disc that appears
        n = 48; o = mesh('ps', [(r*math.cos(2*PI*i/n), r*math.sin(2*PI*i/n), 0) for i in range(n)], [tuple(range(n))], pic(cap_png(stage=st), .5), None, False, uv=[(0,0)]*n, loc=(0,.30,z+.0002*(k+1)))
        for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; o.data.uv_layers[0].data[l.index].uv = (.5+.5*c.x/r, .5+.5*c.y/r)
        key(o, 'scale', [(F(t)+7,(0,0,0)),(F(t)+8,(1,1,1))]); [setattr(kp, 'interpolation', 'CONSTANT') for fc in J.fcurves(o) for kp in fc.keyframe_points]
        ln = box('lz', (.040,.0007,.0004), (0,.30,z+.0010), emis('#ff3b2a', 7), None, 0); y0, y1 = ((.313,.309),(.309,.296))[k]; slide(ln, [(t-.02,(0,y0,z+.0010)),(t+.27,(0,y1,z+.0010))]); key(ln, 'scale', [(F(t)-2,(0,0,0)),(F(t)-1,(1,1,1)),(F(t)+8,(1,1,1)),(F(t)+9,(0,0,0))])
    hd = empty('ph', (0,.425,1.150), None, (-.55,0,0)); box('b', (.070,.050,.075), (0,.01,.04), simple('#2b3036', .35, .3, name='prn'), hd, .008); box('n', (.044,.012,.014), (0,-.006,-.002), STEEL(), hd, .002); box('l', (.05,.004,.01), (0,-.016,.05), emis('#38e07a', 3), hd, .001); cyl('arm', (0,.03,.05), (.0,.35,.10), .014, STEEL(), hd, 16)
    camera([(F(a), (-.030,.150,1.300), (0,.306,1.079)), (F(b), (.014,.185,1.285), (0,.303,1.078))], 40, 11, .24)
def s20(a, b):   # every village on its own caps
    sky(**ROOM); dairy((6,0)); steeltable((0,.45,0)); V_ = [('वडगाव','पहाटे ४:४५'),('शिरसगाव','पहाटे ४:३०'),('पिंपळगाव','पहाटे ४:५०'),('नांदगाव','पहाटे ४:३५')]; C_ = [cap_png(t=t, v=v) for v, t in V_]; c = crate((0,.42,.86), 0, None, (4,3), True, caps=C_, seed=4)
    for o in c.children: 
        if o.name.startswith('bottle'): o.rotation_euler.z *= .4
    camera([(F(a), (-.09,.22,1.44), (-.05,.42,1.07)), (F(b), (.04,.26,1.37), (.025,.425,1.07))], 31, 11, .38)
def tumbler(loc, lvl=.085):
    revolve('tg', [(.001,0),(.030,0),(.036,.115),(.0345,.115),(.029,.008),(.001,.008)], glass('#eef6f6', .12), None, 56, loc, axis='Z', angle=50); revolve('tm', [(.001,.009),(.0285,.009),(.0285+.0055*lvl/.107,lvl),(.001,lvl)], MILK(), None, 48, loc, axis='Z', angle=50)
def s21(a, b):   # purity strip with the first order
    shopcounter(); tumbler((0,-.04,.88)); bottle((-.115,.05,.88), .15); K_ = png('strip_key', stripkey); paper(K_, .105, .15, (.108,-.055,.8815), (0,0,-.08)); st = empty('st', (0,0,0)); box('s', (.0085,.0012,.115), (0,0,.0575), simple('#fbfaf4', .6, name='strp'), st, .0002); pad = box('p', (.0085,.0018,.016), (0,0,.012), None, st, .0002)
    m = N('pad'); m.p(Base_Color=srgb('#f2d23c'), Roughness=.6); s_ = m.b.inputs['Base Color']; pad.data.materials.append(m.m)
    for t, c in ((46.75,'#f2d23c'),(47.2,'#3fae52')): s_.default_value = srgb(c); s_.keyframe_insert('default_value', frame=F(t))
    st.rotation_euler = (0,.16,0); slide(st, [(45.3,(.010,-.045,1.15)),(45.85,(.004,-.04,.945)),(46.25,(.004,-.04,.945)),(46.65,(.012,-.085,1.025)),(b,(.012,-.09,1.03))]); fr = label('फ्री', .034, (-.115,-.003,1.005), (PI/2,0,.0), '#ffffff', None, bg=RED, pad=(.5,.2)); pop(fr, 47.32, .18); tk = tick((.146,-.030,.8835), None, .26); pop(tk, 47.1, .2, 1); cam(a, b, (-.20,-.60,1.17), (.01,-.02,.965), (.04,-.50,1.15), (.012,-.04,.965), 34, 11, .52)
def stripkey():
    im = Image.new('RGB', (840, 1200), '#fdfbf4'); d = ImageDraw.Draw(im); d.rectangle([0,0,840,190], fill=GRN); d.text((420,98), 'दूध तपासा', font=Ft(104,700), fill='#ffffff', anchor='mm')
    for i, (c, s) in enumerate((('#3fae52','शुद्ध'),('#e8b530','पाणी आहे'),('#d3522a','भेसळ'))): y = 330+i*240; d.rounded_rectangle([70,y-75,270,y+75], 20, fill=c); d.text((320, y), s, font=Ft(104, 700), fill='#2b2d31', anchor='lm')
    d.text((420, 1085), 'पहिल्या ऑर्डरसोबत मोफत', font=Ft(62, 600), fill='#5a5a52', anchor='mm'); return im
# ------------------------------------------------------------------ society talks
def homeset(): sky(**ROOM); home(); sunroom(); light('AREA', (-1.2,-3.2,2.6), 40, '#fff2de', 2.4, (0,0,1))
def dtable(loc=(0,-.6,0), w=1.3, d=.8, z=.76):
    e = empty('dt', loc); m = WOOD('#eab676', 1.3, .32); box('t', (w,d,.04), (0,0,z-.02), m, e, .010); [box('l', (.06,.06,z-.04), (sx*(w/2-.08),sy*(d/2-.08),(z-.04)/2), m, e, .006) for sx in (-1,1) for sy in (-1,1)]; return e
def s22(a, b):   # she photographs the bottle herself
    homeset(); dtable((0,-1.1,0)); bottle((0,-1.18,.76), .0); matka((.30,-1.02,.76), 0, .9); e, k, _ = P('w22', 'f_idle_neutral_01', (-.02,-.32,0), 0, F(a), 10); smile(k, .5); p0 = held(e, k, 0, F(a), (0,-.40,1.20), (.080,.010,.16), .06); p = empty('ph', (0,0,.08), p0, (.42,0,0)); box('b', (.078,.010,.160), (0,0,0), simple('#1b1d21', .25, .8, name='phb'), p, .006); [cyl('ln', (.022,-.004,.058-i*.020), (.022,-.0075,.058-i*.020), .0075, simple('#0b0c0e', .05, coat=1, name='phl'), p, 20, .001) for i in range(3)]; look(k, 0, .38); fl = box('fl', (.006,.001,.006), (.002,-.0056,.055), emis('#ffffff', 60), p, 0); key(fl, 'scale', [(F(49.45)-1,(0,0,0)),(F(49.45),(5,1,5)),(F(49.45)+2,(5,1,5)),(F(49.45)+4,(0,0,0))]); cam(a, b, (.70,-2.75,1.32), (.02,-.8,1.08), (.30,-2.35,1.28), (0,-.8,1.06), 32, 8, 1.7)
def chat_png():
    W, H = 1080, 2220; im = Image.new('RGB', (W, H), '#ece6da'); d = ImageDraw.Draw(im); d.rectangle([0,0,W,250], fill='#1c6b4a'); d.ellipse([50,100,170,220], fill='#ffe2a6'); d.text((110,162), 'सो', font=Ft(64,700), fill=DGR, anchor='mm'); d.text((205,140), 'आपली सोसायटी', font=Ft(66,700), fill='#ffffff', anchor='lm'); d.text((205,205), '१०० सदस्य', font=Ft(40,500), fill='#cfe8d8', anchor='lm')
    d.rounded_rectangle([50,310,880,1290], 36, fill='#ffffff'); d.text((90,362), 'स्नेहा, १०३', font=Ft(46,700), fill='#a8244e', anchor='lm'); p = os.path.join(UI, 'chat_photo.png'); q = Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (770, 770), '#caa'); q = q.resize((770, 770)); im.paste(q, (80, 405)); d.text((90,1228), 'दूध एकदम ताजं! वेळ पण छापलीय', font=Ft(50,600), fill='#26282c', anchor='lm')
    y = 1340
    for n, s, c, l in (('मीनल, २०४','मलाही हवंय!','#1f6fae',560),('अजय, ३०१','उद्यापासून आम्हालाही','#b36b00',740),('कविता, १०२','पनीर पण मस्त आहे','#1f7a45',690)): d.rounded_rectangle([50,y,50+l,y+190], 34, fill='#ffffff'); d.text((90,y+55), n, font=Ft(42,700), fill=c, anchor='lm'); d.text((90,y+128), s, font=Ft(54,600), fill='#26282c', anchor='lm'); y += 220
    return im
def s23(a, b):
    homeset(); dtable((0,-1.1,0)); e, mp = phone((0,-1.18,.95), (-.18,0,0), png('chat', chat_png), None, .165, 1.0, 1.4); bottle((-.24,-.95,.76), .1); revolve('st', [(.001,0),(.05,0),(.05,.012),(.001,.014)], simple('#d9d2c2', .5, name='std'), None, 32, (0,-1.16,.76), axis='Z'); cam(a, b, (.06,-1.78,1.03), (0,-1.18,.965), (-.02,-1.62,1.00), (0,-1.18,.955), 32, 9, .5)
def s24(a, b):   # free marketing
    sky(**SUNNY); society(1); L = []; G_ = simple('#5b6166', .5, .5, name='pole'); [cyl('pl', (x,4.4,0), (x,4.4,2.2), .07, G_, None, 14) for x in (-1.5,1.5)]; box('hd', (4.2,.14,2.3), (0,4.4,3.2), simple('#f7f4ea', .5, name='hoard'), None, .02); label('मार्केटिंग खर्च', .42, (0,4.32,3.78), (PI/2,0,0), '#2b2d31'); z = label('₹०', 1.05, (0,4.315,2.88), (PI/2,0,0), GRN); pop(z, 52.25, .24); w = [P(k, c, (x,y,0), r, F(a), off) for k, c, x, y, r, off in (('w23','f_gestic_talk_neutral_01',-1.15,2.2,.7,5),('w24','f_gestic_listen_accept_01',.1,2.0,-.55,12),('v17','m_gestic_listen_accept_01',1.25,2.4,-.6,4))]; cam(a, b, (-1.0,-3.6,1.4), (0,4,2.55), (.1,-2.8,1.45), (0,4,2.6), 25)
# ------------------------------------------------------------------ repeat orders
def s25(a, b):   # prepaid monthly pass
    sky(**MORN); landing(1, (0,), x0=.75); box('sh', (.62,.20,.03), (-.30,-.10,1.06), WOOD('#8a5733', 1.6, .4), None, .005); bottle((-.50,-.10,1.075), .1); bottle((-.40,-.11,1.075), -.2); p = empty('ps', (-.17,-.115,1.155), None, (-.12,0,.0)); box('c', (.252,.003,.162), (0,.003,0), simple('#e9e2cf', .6, name='pcd'), p, .0008); c = card(png('pass0', lambda: Image.open(pass_png(0))), .25, .1607, (0,0,0), (PI/2,0,0), p, rough=.4)
    for i in range(30):   # days get ticked off
        cx = (70+(i % 10)*126+56)/1400-.5; cy = .5-(300+(i//10)*138+57)/900; o = box('tk', (.0195,.0012,.0195), (cx*.25,-.0012,cy*.1607), simple('#2f9e58', .5, name='tkd'), p, .004); pop(o, 54.45+i*.028, .12)
    p.scale = (1.0,)*3; pop(p, 53.35, .24); cam(a, b, (-.48,-.88,1.24), (-.24,-.1,1.15), (-.14,-.72,1.20), (-.18,-.1,1.155), 32, 9, .62)
def s26(a, b):   # Sunday add-on
    homeset(); dtable((0,-1.1,0)); cd_ = png('sunday', sundaypng); cc = empty('cal', (-.30,-.93,.76), None, (0,0,.12)); box('b', (.20,.012,.25), (0,0,.128), simple('#c0392b', .5, name='calb'), cc, .003, rot=(-.10,0,0)); card(cd_, .19, .235, (0,-.0185,.128), (PI/2-.10,0,0), cc, rough=.7); bottle((-.10,-1.05,.76), .05); q = paneer((.13,-1.20,.76), .2, .95); drop(q, 57.02, .20, .20); s_ = shrikhand((-.13,-1.29,.76), 0, .95); drop(s_, 57.95, .20, .20); f = label('+ ॲड-ऑन', .034, (.02,-1.40,.785), (PI/2-.35,0,0), DGR, None, bg=YEL, pad=(.5,.25)); pop(f, 58.28, .2); cam(a, b, (-.30,-2.08,1.24), (-.06,-1.1,.85), (.10,-1.94,1.20), (-.01,-1.12,.845), 31, 9, .95)
def sundaypng():
    im = Image.new('RGB', (800, 990), '#fbf7ec'); d = ImageDraw.Draw(im); d.rectangle([0,0,800,240], fill='#c0392b'); d.text((400,128), 'रविवार', font=Ft(170,700), fill='#ffffff', anchor='mm'); d.text((400,560), '७', font=Ft(420,700), fill='#c0392b', anchor='mm'); d.text((400,880), 'खास दिवस', font=Ft(92,600), fill='#4a4a44', anchor='mm'); return im
# ------------------------------------------------------------------ the numbers
FAM = [('w21','f_idle_neutral_01'),('v14','m_idle_neutral_01'),('w22','f_gestic_listen_accept_01'),('v17','m_idle_neutral_03'),('w23','f_gestic_talk_neutral_01'),('kaka2','m_idle_neutral_01'),('w24','f_idle_neutral_01'),('v10','m_gestic_listen_relaxed_01'),('sachin','m_idle_neutral_03'),('v07','m_idle_neutral_01')]
def s27(a, b):   # 100 fixed families
    sky(**SUNNY); society(1, trees=True); X = [(-1.75,3.7),(-.95,3.9),(-.15,3.6),(.62,3.9),(1.45,3.7),(-1.45,4.8),(-.55,4.9),(.25,4.9),(1.05,4.8),(1.95,4.7)]; [P(w, c, (x,y,.10), -.10*x, F(a), 7*i) for i, ((w, c), (x, y)) in enumerate(zip(FAM, X))]; cam(a, b, (.4,-1.0,1.40), (0,4.2,1.45), (.0,-4.4,1.7), (0,8,4.8), 25)
def s28(a, b):   # all four on the table
    homeset(); dtable((0,-1.1,0)); T_ = [(bottle((-.20,-1.05,.76), .05), 61.95), (matka((-.02,-1.02,.76), .3), 62.55), (paneer((.10,-1.27,.76), .2, .95), 63.25), (ghee((.19,-1.02,.76), -.1, 1.05), 63.98)]; [drop(o, t, .22, .20) for o, t in T_]; e = P('w21', 'f_idle_neutral_01', (-.62,-.15,0), .25, F(a), 5); k = P('v14', 'm_idle_neutral_01', (.55,-.12,0), -.25, F(a), 9); look(e[1], .25, .35, -.1); look(k[1], -.25, .35, .1); cam(a, b, (-.20,-2.70,1.36), (0,-1.0,.98), (.10,-2.34,1.32), (0,-1.0,.96), 30, 8, 1.45)
def s29(a, b):   # monthly bill
    homeset(); dtable((0,-1.1,0)); im = sheet('महिन्याचं बिल', [('दूध',''),('मटका दही',''),('पनीर',''),('तूप','')], foot=('एकूण','₹२,५००')); base = sheet('महिन्याचं बिल', [('दूध',''),('मटका दही',''),('पनीर',''),('तूप','')]); paper(base, .21, .28, (-.03,-1.20,.7605), (0,0,.05)); f = label('एकूण  ₹२,५००', .027, (-.030,-1.306,.7650), (.02,0,.05), '#14532f', None, bg='#e3f1e4', pad=(.8,.5)); pop(f, 66.95, .2); [pop(tick((.050,-1.125-i*.0369,.7625), None, .26, rot=(0,0,.05)), 65.0+i*.35, .16) for i in range(4)]
    bottle((-.24,-1.02,.76), .1); matka((.23,-.98,.76), .2, .85); ghee((.215,-1.20,.76), -.2); cyl('pen', (.115,-1.37,.767), (.175,-1.25,.767), .0045, simple('#1d3f73', .3, coat=.5, name='pen'), None, 16); [drop((lambda o: (setattr(o, 'location', (.20+.006*i,-1.36+.004*i,.7625+.0015*i)), setattr(o, 'rotation_euler', (0,0,.3+.08*i)), o)[2])(note_sheet(None, .06)), 67.2+i*.12, .15, .12) for i in range(5)]; cam(a, b, (-.12,-1.86,1.30), (.0,-1.16,.77), (.04,-1.66,1.26), (.0,-1.19,.765), 32, 9, .68)
def s30(a, b):   # 2.5 lakh a month: five bundles of 500s
    sky(**ROOM); dairy((11,0)); steeltable((0,.45,0)); [drop(bundle((-.17+(i % 3)*.17+(.085 if i > 2 else 0),.27,.861+(.0225 if i > 2 else 0)), PI/2*0+.03*(i-2)), 70.15+i*.16, .18, .14) for i in range(5)]; crate((-.42,.62,.86), .05, None, (4,3), True); ghee((.36,.50,.86)); ghee((.47,.55,.86)); matka((.38,.33,.86) if False else (.27,.58,.86), .2, .9); e, k, _ = P(OWN, 'm_idle_neutral_01', (.05,1.35,0), 0, F(a), 8); look(k, 0, .30); cam(a, b, (-.42,-.78,1.36), (.0,.45,1.06), (.10,-.62,1.30), (0,.42,1.03), 28, 8, 1.0)
# ------------------------------------------------------------------ what it has to pay for
def s31(a, b):   # buying milk from the farmer
    sky(**SUNNY); farm(F(a), F(b)); [can((x,y,0), r) for x, y, r in ((-.55,1.1,0),(-.95,1.4,.5),(-.20,.85,.9))]; f = P(FRM, 'm_gestic_listen_accept_01', (.95,1.35,0), -1.05, F(a), 20); o = P(OWN, 'm_gestic_talk_relaxed_01', (-.05,1.75,0), .95, F(a), 30); J.fly((lambda n: (setattr(n, 'scale', (1.2,)*3), n)[1])(bundle((0,0,0))), ((.25,1.50,1.00),(.5,1.42,1.28),(.74,1.33,.86)), F(a)+4, F(a)+26, (0,.4,.6), hide=False); light('AREA', (-1.5,-3,2.6), 80, '#fff0da', 2, (.4,1.5,1.2)); cam(a, b, (-.4,-2.4,1.42), (.35,1.6,1.12), (.05,-1.9,1.40), (.38,1.6,1.12), 30)
def bill_png(t, v, col, ic):
    im = Image.new('RGB', (760, 1000), '#fdfbf4'); d = ImageDraw.Draw(im); d.rectangle([0,0,760,200], fill=col); d.text((380,104), t, font=Ft(112,700), fill='#ffffff', anchor='mm'); [d.rounded_rectangle([70,270+i*95,70+w,300+i*95], 14, fill='#d9d3c2') for i, w in enumerate((560,480,600,420))]; d.rounded_rectangle([60,690,700,900], 24, fill='#f3ead0'); d.text((380,800), v, font=Ft(110,700), fill='#2b2d31', anchor='mm'); return im
def s32(a, b):   # rent + light bill on the dairy wall
    sky(**ROOM); dairy((10,0), chl=True, stacks=False); y = 2.225; bd = box('bd', (1.05,.03,.95), (.55,y,1.42), WOOD('#a9713f', 1.5, .5), None, .006); box('cb', (.97,.012,.87), (.55,y-.018,1.42), mat('cork', lambda: (lambda n, v: (n.p(Base_Color=n.mix(n.ramp(n.noise(110, 4, .7, v), .4, .65), srgb('#c08c54'), srgb('#8f5f34')), Roughness=.95), n.bump(n.noise(110, 4, .7, v), .4, .003), n.m)[2])(*(lambda n: (n, n.coord('Object')))(N('cork')))), None, 0)
    for i, (t, col, tt, x) in enumerate((('भाडं','#8a4b2a',72.95,.32),('लाईट बिल','#1d5f9e',73.55,.78))): e = empty('bl', (x,y-.030,1.42), None, (0,(-.04,.05)[i],0)); card(png('bill%d' % i, lambda: bill_png(t, 'दर महिना', col, '')), .36, .474, (0,0,0), (PI/2,0,0), e, rough=.8); _b = blob((x,y-.045,1.652), .010, simple('#d3322a', .3, coat=.5, name='pin')); pop(e, tt, .18)
    e = empty('mt', (-.28,y,1.52)); box('m', (.20,.10,.30), (0,-.05,0), simple('#e6e4dc', .4, name='mtr'), e, .012); box('w', (.13,.01,.075), (0,-.102,.055), simple('#0d1a12', .1, coat=1, emit='#4be08a', es=.5, name='mtw'), e, .003); label('०४८२', .042, (0,-.109,.055), (PI/2,0,0), '#b6ffd0', e, emit=1.5); tube('wr', [(0,-.05,-.14),(0,-.05,-.4),(-.05,-.03,-.9)], .008, BLK(), e); cam(a, b, (-.10,-.10,1.42), (.33,2.2,1.44), (.42,.32,1.45), (.44,2.2,1.44), 30, 8, 2.0)
def s33(a, b):   # packing
    sky(**ROOM); dairy((6,10)); steeltable((0,.45,0)); r = np.random.default_rng(3); crate((-.36,.45,.86), .05, None, (4,3), True); [bottle((.08+i*.10,.60,.86), 0, None, capped=False, fill=0) for i in range(5)]; tr = empty('tr', (.22,.32,.86)); box('b', (.34,.24,.012), (0,0,.006), simple('#2b6cb0', .4, name='tray'), tr, .003); [box('s', s, p, simple('#2b6cb0', .4, name='tray'), tr, .003) for s, p in (((.34,.010,.06),(0,.12,.03)),((.34,.010,.06),(0,-.12,.03)),((.010,.24,.06),(.17,0,.03)),((.010,.24,.06),(-.17,0,.03)))]
    for i in range(26): c = cap((r.uniform(-.13,.13), r.uniform(-.085,.085), .013+.016*(i//13)), 0, tr, cap_png()); c.rotation_euler = (r.uniform(-.25,.25), r.uniform(-.25,.25), r.uniform(0,6))
    cam(a, b, (.36,-.42,1.36), (.02,.42,.94), (.12,-.36,1.33), (-.02,.44,.94), 29, 9, .95)
def s34(a, b):   # delivery staff salary
    sky(**SUNNY); society(1); e, hubs, cargo, bd = tempo((1.0,4.7,.10), PI, 0, '#f7f4ea', 'ताजं'); [crate((-1.35+i*.46+.0,j*.36-.18,.62), 0, bd, (4,3), True, seed=i) for i in range(3) for j in range(2)]
    d_ = P(DEL, 'm_gestic_listen_accept_01', (-.62,2.35,0), .80, F(a), 12); o = P(OWN, 'm_gestic_talk_relaxed_01', (.62,2.45,0), -.75, F(a), 40); en = empty('en', (0,0,0)); box('ev', (.22,.006,.11), (0,0,0), simple('#e7c98b', .7, name='env'), en, .002); label('पगार', .052, (0,-.0045,0), (PI/2,0,0), '#5a2f10', en); en.rotation_euler = (-.2,0,.1); slide(en, [(75.75,(.30,2.02,1.12)),(76.45,(-.36,2.08,.88)),(b,(-.36,2.08,.88))]); pop(en, 75.6, .2, 1.25); cam(a, b, (.9,-1.6,1.45), (.0,2.6,1.42), (.05,-.95,1.42), (0,2.6,1.38), 29)
CR = [('v07','m_idle_neutral_01'),('w23','f_gestic_talk_neutral_01'),('v10','m_gestic_talk_relaxed_01'),('sachin','m_idle_neutral_03'),('w24','f_idle_neutral_01'),('v17','m_cell_phone_talk_01'),('kaka2','m_idle_neutral_01'),('w22','f_gestic_listen_neutral_01'),('v14','m_gestic_shrug_01'),('w21','f_idle_angry_01'),('v20','m_idle_neutral_01'),('v08','m_idle_angry_01')]
def s35(a, b):   # not the big crowd
    sky(**SUNNY); mainroad(); r = np.random.default_rng(6)
    for i, (w, c) in enumerate(CR): x = -2.6+(i % 6)*1.02+r.uniform(-.15,.15); y = (-1.35 if i < 6 else -2.45)+r.uniform(-.2,.2); P(w, c, (x,y,0), PI+r.uniform(-.7,.7) if i % 3 else r.uniform(-.8,.8), F(a), int(r.integers(5,60)))
    cam(a, b, (-1.6,-6.6,1.70), (0,-1.0,2.0), (.6,-7.6,1.9), (0,-.8,2.3), 26)
def s36(a, b):   # the same doors every day
    sky(**MORN); xs, H = landing(3, (-1.4,), 1.75, 0); 
    for i, (x, w) in enumerate(zip(xs, ('w22','w23','w21'))):
        e, k, _ = P(w, 'f_idle_neutral_01', (x,-.60,0), (.12,0,-.12)[i], F(a), 14*i+5); q = held(e, k, (.12,0,-.12)[i], F(a), (0,-.36,1.06), (.085,.085,.22)); bottle((0,0,0), 0, q); look(k, (.12,0,-.12)[i], .04)
    light('AREA', (-1.0,-3.6,2.4), 45, '#fff0da', 2, (0,-.6,1.2)); cam(a, b, (-2.15,-3.5,1.42), (-1.75,-.5,1.24), (2.05,-3.5,1.42), (1.75,-.5,1.24), 27)
# ------------------------------------------------------------------ the plan
def desk():
    homeset(); dtable((0,-1.1,0), 1.5, .9)
def cover():
    im = Image.new('RGB', (1080, 1440), GRN); d = ImageDraw.Draw(im); d.rectangle([48,48,1032,1392], outline='#ffe9a8', width=6); draw_logo(im, 540, 640, 420); d.text((540, 850), 'पूर्ण ब्रँड प्लॅन', font=Ft(116, 700), fill='#ffffff', anchor='mm'); d.text((540, 960), 'डेअरी ब्रँड', font=Ft(70, 600), fill='#ffe9a8', anchor='mm'); return im
def s37(a, b):
    desk(); e = empty('bk', (0,-1.20,.76), None, (0,0,.06)); box('pg', (.222,.300,.020), (.003,0,.012), simple('#f4f0e4', .8, name='pgs'), e, .002); box('bc', (.232,.312,.003), (0,0,.0015), simple(DGR, .4, name='bcv'), e, .001); h = empty('hg', (-.116,0,.0235), e); box('fc', (.232,.312,.003), (.116,0,0), simple(DGR, .4, name='bcv'), h, .001); card(png('cover', cover), .230, .309, (.116,0,.0017), (0,0,0), h, rough=.32); [cyl('rg', (-.116,y,.004), (-.116,y,.026), .004, BRASS(), e, 12) for y in (-.09,0,.09)]
    drop(e, 83.45, .20, .22); bottle((-.24,-.98,.76), .1); plant((.50,-.86,.76), .28); cyl('pen', (.165,-1.30,.767), (.195,-1.12,.767), .005, simple('#1d1f24', .3, coat=.5, name='pen2'), None, 16); cam(a, b, (-.18,-1.92,1.32), (0,-1.15,.78), (.04,-1.72,1.29), (0,-1.18,.775), 33, 9, .72)
def s38(a, b):   # product list, packing, pass, first month's cost
    desk(); S_ = [sheet('प्रॉडक्ट लिस्ट', [('म्हशीचं दूध','१ लि.'),('मटका दही','५०० ग्रॅ.'),('मऊ पनीर','२०० ग्रॅ.'),('साजूक तूप','२५० मिली'),('श्रीखंड','रविवारी')]), sheet('पॅकिंग', [('काचेची बाटली',''),('प्रिंट असलेलं झाकण',''),('मातीचं मटकं',''),('टेस्ट स्ट्रीप','')], '#1d5f9e'), pass_png(9), sheet('पहिल्या महिन्याचा खर्च', [('चिलर',''),('बाटल्या + क्रेट्स',''),('दूध खरेदी',''),('डिलिव्हरी','')], '#8a4b2a')]
    for s, p, r_, t, w, h in ((S_[0],(-.125,-1.00),.04,85.55,.21,.28),(S_[1],(.115,-1.01),-.05,86.35,.21,.28),(S_[2],(-.118,-1.245),.03,87.15,.23,.148),(S_[3],(.120,-1.265),-.03,88.35,.21,.28)): o = empty('sh', (*p,.7605+.0012*(t > 86)+.0014*(t > 87)+.0014*(t > 88)), None, (0,0,r_)); paper(s, w, h, (0,0,0), (0,0,0), o); drop(o, t, .16, .20)
    bottle((-.33,-.86,.76), .1); camera([(F(a), (-.10,-1.66,1.44), (-.06,-1.12,.76)), (F(b), (.03,-1.64,1.40), (-.01,-1.15,.76))], 31, 11, .84)
def bio_png():
    W, H = 1080, 2220; im = Image.new('RGB', (W, H), '#ffffff'); d = ImageDraw.Draw(im); d.text((540,130), 'Tarun Udyojak', font=Ft(66,700), fill='#1c1d20', anchor='mm'); d.ellipse([60,230,360,530], fill=NVY); d.ellipse([46,216,374,544], outline=YEL, width=10); d.text((210,392), 'TU', font=Ft(140,700), fill='#ffffff', anchor='mm')
    for i, s in enumerate(('पोस्ट','फॉलोअर्स','फॉलोइंग')): d.rounded_rectangle([450+i*205,320,570+i*205,366], 12, fill='#d9dce0'); d.text((510+i*205,425), s, font=Ft(42,500), fill='#5b5f66', anchor='mm')
    d.text((60,620), 'बिझनेस आयडियाज, सोप्या मराठीत', font=Ft(56,600), fill='#33363b', anchor='lm'); d.rounded_rectangle([60,690,1020,850], 34, fill='#e8f0fb', outline='#2f6fd0', width=5); d.text((540,772), 'ताजं : पूर्ण ब्रँड प्लॅन', font=Ft(70,700), fill='#1d4fa8', anchor='mm'); d.rounded_rectangle([60,890,1020,1010], 26, fill='#2f7df0'); d.text((540,953), 'फॉलो करा', font=Ft(62,700), fill='#ffffff', anchor='mm'); cs = (GRN,'#c9773f',YEL,'#1d5f9e','#a8244e','#5aa06a','#8a4b3a','#2b6cb0','#d9b083')
    for i in range(9): x, y = 12+(i % 3)*356, 1070+(i//3)*376; d.rounded_rectangle([x,y,x+344,y+364], 10, fill=cs[i]); d.polygon([(x+140,y+130),(x+140,y+234),(x+226,y+182)], fill='#ffffff')
    return im
def s39(a, b):   # link in bio
    desk(); q = empty('pq', (0,-1.18,.955), None, (0,0,0)); e, mp = phone((0,0,0), (-.16,0,0), png('bio', bio_png), q, .175, 1.0, 1.4); revolve('st', [(.001,0),(.055,0),(.055,.012),(.001,.014)], simple('#d9d2c2', .5, name='std'), None, 32, (0,-1.16,.76), axis='Z'); bottle((-.235,-1.0,.76), .1); [paper(sheet('पॅकिंग', [('काचेची बाटली',''),('प्रिंट असलेलं झाकण',''),('मातीचं मटकं',''),('टेस्ट स्ट्रीप','')], '#1d5f9e'), .21, .28, (.27,-1.05,.7605), (0,0,-.3))]
    w = .175; hh = w*2.06*.955; zc = (.5-772/2220)*hh; rg = empty('rg', (0,-.0165*w/.30-.0012,zc), e); R = revolve('rr', [(.012,0),(.0145,.0006),(.017,0)], emis('#2f7df0', 1.6), rg, 40, axis='Y'); 
    for t in (91.35, 91.75): [(setattr(rg, 'scale', (v,)*3), rg.keyframe_insert('scale', frame=F(t)+f)) for f, v in ((-1,0),(0,.4),(5,1.25),(9,1.6),(10,0))]
    camera([(F(a), (.12,-1.92,1.05), (0,-1.18,.965)), (F(91.2), (.02,-1.70,1.01), (0,-1.18,.965)), (F(b), (-.02,-1.62,1.02), (0,-1.18,.985))], 31, 9, .5)
def s40(a, b):   # end plate
    sky(**{**MORN, 'elev': 26}); farm(F(a), F(b)); farmtable((0,-2.2,0), .92, 2.0); bottle((-.24,-2.22,.92), .15); crate((.24,-2.12,.92), -.06, None, (4,3), True); matka((-.05,-2.12,.92), .3, .95) if False else None; ghee((-.08,-2.26,.92), .0, 1.0); light('AREA', (-.8,-3.9,1.8), 14, '#fff0da', .9, (0,-2.2,1.0)); cam(a, b, (-.26,-3.62,1.26), (.03,-2.1,1.30), (.10,-3.40,1.30), (.03,-2.1,1.34), 28, 9, 1.4)
# ------------------------------------------------------------------ driver
def make(name):
    global T0
    a, b = CUTS[name]; T0 = a; J.T0 = a; reset(); bpy.app.handlers.frame_change_pre.clear(); setup(); globals()[name](a, b); return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True)
    if mode == 'still':
        w, h, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 12); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n
        for i, t in enumerate(float(x) for x in sys.argv[4].split(',')): t1 = time.time(); s.frame_set(int(round(F(t)))); s.render.filepath = out.replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True); print(f'  {t} {time.time()-t1:.1f}s', flush=True)
    else:
        w, h, n = [int(x) for x in sys.argv[4:7]] if len(sys.argv) > 6 else (720, 1280, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True; vl.pass_alpha_threshold = .5 if name in ('s10', 's11', 's35') else 0; im = s.render.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'ZIP'; W = sys.argv[7:]
        s.frame_step = int(W[2]) if len(W) > 2 else (1 if name in FAST else 2); s.frame_start = int(W[0]) if W else 1; s.frame_end = int(W[1]) if W else int(math.ceil((b-a)*30))+1
        s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)

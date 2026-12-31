"""small props: rpm dial, one-way clutch, bicycle, hand, pinwheel"""
from place import *
CHR = lambda: metal('#d6dade', .16)
def yaw_to(loc, c): return math.atan2(c[0]-loc[0], -(c[1]-loc[1]))
def sg(tx, loc, c, w, col=WHITE, t=None, out=None, pitch=0.0, sub=None, yo=0.0, yaw=None): return sign([(tx, 1.0, WHITE)]+([(sub, .62, col)] if sub else []), w, loc, (yaw_to(loc, c) if yaw is None else yaw)+yo, col, t=t, out=out, pitch=pitch)
def dial(ks, w=2.4, loc=(0,0,0), yaw=0, col=RED, parent=None):
    """rotor speed, 0-600 turns a minute; ks = [(t, value)]"""
    def dr(d, Fn, im):
        W = im.size[0]; c = W/2
        for i in range(13):
            v = i*50; a_ = math.radians(220-260*v/600); r0, r1 = W*.44, W*(.36 if i % 2 == 0 else .40); g = 350 <= v <= 450; d.line([(c+r0*math.cos(a_), c-r0*math.sin(a_)), (c+r1*math.cos(a_), c-r1*math.sin(a_))], fill='#3ddc7a' if g else '#ffffff', width=14 if i % 2 == 0 else 7)
            if i % 2 == 0: d.text((c+W*.285*math.cos(a_), c-W*.285*math.sin(a_)), str(v).translate(str.maketrans('0123456789','०१२३४५६७८९')), font=Fn(82), fill='#fff', anchor='mm')
        d.text((c, W*.815), 'पंख्याचा वेग', font=Fn(66), fill=AMBER, anchor='mm'); d.text((c, W*.895), 'फेरे / मिनिट', font=Fn(46), fill='#fff', anchor='mm')
    e = empty('dial', loc, parent, (0,0,yaw)); revolve('db', [(.001,.12),(w*.5,.12),(w*.53,.06),(w*.53,-.08),(w*.505,-.13),(w*.49,-.10),(.001,-.10)], simple(BLACK, .25, coat=.7, name='dialb'), e, 72); revolve('dr', [(w*.505,-.14),(w*.53,-.10),(w*.545,-.02),(w*.53,.02)], glow(col, .9), e, 72); pic(paint('rpm4', (1024,1024), dr), w*.98, w*.98, (0,-.115,0), (PI/2,0,0), e, 1.0, .4)
    n = empty('nd', (0,-.17,0), e); prism('nl', [(-w*.05,-w*.012),(w*.40,-w*.003),(w*.40,w*.003),(-w*.05,w*.012)], -.02, .02, glow(RED, 2.4), n, .006); revolve('nc', [(.001,-.05),(w*.045,-.03),(w*.045,.03),(.001,.03)], CHR(), n, 32); keys(n, 'rotation_euler', [(t, (0, -math.radians(220-260*v/600), 0)) for t, v in ks]); return e
# ------------------------------------------------------------------ one-way (freewheel) clutch, seen from above: engine shaft inside, rotor outside
def clutch(loc, t0, t1, rp_in, rp_out, s=1.0, yaw=0.0):
    e = empty('cl', loc, None, (0,0,yaw)); e.scale = (s,)*3; ST, AM, DK, BU = metal('#b4bac1', .24), coat(AMBER, .28), metal('#41464d', .36), coat('#2f7fc4', .28); I, O, R_ = empty('ci', (0,0,0), e), empty('co', (0,0,0), e), empty('cr', (0,0,0), e)
    # engine: cast block with fins, bolts and a shaft
    en = empty('en', (0,0,-1.55), e); G = metal('#7d838a', .42); revolve('eb', [(.001,-.75),(.60,-.75),(.66,-.70),(.66,.42),(.58,.50),(.34,.56),(.30,.72),(.001,.72)], G, en, 56, axis='Z'); [revolve('ef', [(.66,-.60+i*.14),(.78,-.585+i*.14),(.78,-.545+i*.14),(.66,-.53+i*.14)], DK, en, 56, axis='Z') for i in range(7)]; [revolve('eb2', [(.001,.05),(.04,.045),(.045,0),(.001,0)], ST, en, 6, (.48*math.cos(a),.48*math.sin(a),.52), axis='Z', angle=20) for a in np.linspace(0, 2*PI, 9)[:-1]]; tube('ep', [(.72,.1,-.3),(1.0,.1,-.25),(1.12,.1,0),(1.12,.1,.5)], .10, metal('#7a5a48', .4), en, 5)
    # inner race with wedge pockets, painted marks
    revolve('is', [(.20,-1.0),(.20,-.30),(.42,-.26),(.44,-.22),(.44,.20),(.42,.24),(.20,.24),(.17,.30),(.001,.30)], BU, I, 72, axis='Z'); [box('im', (.24,.055,.02), (.30*math.cos(a),.30*math.sin(a),.245), simple('#ffffff', .4, name='wm'), I, .004, (0,0,a)) for a in np.linspace(0, 2*PI, 5)[:-1]]; [box('ik', (.03,.06,.42), (.435*math.cos(a),.435*math.sin(a),-.02), DK, I, .008, (0,0,a)) for a in np.linspace(0, 2*PI, 13)[:-1]]
    # rollers
    for a in np.linspace(0, 2*PI, 13)[:-1]+.26: revolve('ro', [(.001,-.20),(.075,-.20),(.088,-.185),(.088,.205),(.075,.22),(.001,.22)], CHR(), R_, 24, (.535*math.cos(a),.535*math.sin(a),0), axis='Z')
    # outer race with three blade roots
    revolve('or', [(.63,-.24),(.88,-.24),(.91,-.21),(.91,.21),(.88,.24),(.63,.24),(.625,.0),(.63,-.24)], AM, O, 72, axis='Z')
    for i in range(3):
        a = empty('oa', (0,0,0), O, (0,0,i*2*PI/3)); box('ob', (.34,.36,.22), (1.03,0,0), DK, a, .03); [cyl('oc', (1.06,q,-.14), (1.06,q,.14), .035, ST, a, 16) for q in (-.1,.1)]; blade_seg(a, 1.14, 1.92, .46, BLD(), twist=8, steps=4, th=.13); blade_seg(a, 1.92, 2.08, .46, AM, twist=8, th=.13)
        for k in (-.35, 0, .35): revolve('ot', [(.001,.03),(.035,.025),(.04,0),(.001,0)], ST, a, 6, (.77*math.cos(k),.77*math.sin(k),.24), axis='Z', angle=20)
    tt = np.arange(t0-.1, t1+.2, 1/15); y = [0., 0.]
    for t in tt:
        I.rotation_euler[2], O.rotation_euler[2] = y; R_.rotation_euler[2] = y[1] if rp_in(t) > .02 else (y[0]+y[1])/2 if False else R_.rotation_euler[2]
        if rp_in(t) > .02: R_.rotation_euler[2] = y[0]
        for o in (I, O, R_): o.keyframe_insert('rotation_euler', frame=F(t))
        y[0] += rp_in(t+1/30)*2*PI/15; y[1] += rp_out(t+1/30)*2*PI/15
    [linear(o) for o in (I, O, R_)]; bake(e); return e
# ------------------------------------------------------------------ bicycle on its stand, nose +x
def bicycle(loc, yaw, t, spin=1.1, pedal=None):
    e = empty('cy', loc, None, (0,0,yaw)); FR, BK, CH = coat('#1f6aa8', .22, .7), simple('#17181a', .8, name='tyre', bump=.3), CHR(); T = lambda a, b, r, m=None: cyl('ft', a, b, r, m or FR, e, 18, .002); RW, FW, BB = (-.46,0,.35), (.58,0,.35), (-.02,0,.29); ST, HT, HB = (-.17,0,.80), (.42,0,.84), (.46,0,.66)
    T(BB, ST, .017); T(ST, HT, .014); T(BB, HB, .019); T(HT, HB, .019); [T((RW[0],s*.055,RW[2]), (ST[0]+.03,s*.02,ST[2]-.06), .008) for s in (1,-1)]; [T((RW[0],s*.055,RW[2]), (BB[0],s*.035,BB[2]), .010) for s in (1,-1)]; [tube('fk', [(HB[0],s*.03,HB[2]-.02),(HB[0]+.05,s*.055,.52),(FW[0],s*.055,FW[2])], .011, FR, e) for s in (1,-1)]
    T(ST, (-.20,0,.93), .012, CH); mesh_ = box('sd', (.26,.15,.055), (-.20,0,.95), simple('#2a1d16', .5, name='sad'), e, .025, taper=(.9,.7)); T(HT, (.40,0,.98), .012, CH); tube('hb', [(.34,-.28,.98),(.40,-.20,1.0),(.42,0,.98),(.40,.20,1.0),(.34,.28,.98)], .012, CH, e); [cyl('gp', (.31,s*.33,.965), (.36,s*.24,.99), .017, BK, e, 14) for s in (1,-1)]
    for c, k in ((RW, spin), (FW, 0)):
        w = empty('wh', c, e); 
        a = np.linspace(0, 2*PI, 20)[:-1]; pr = [(.325+.022*math.sin(q), .019*math.cos(q)) for q in a]; revolve('ty', pr+[pr[0]], BK, w, 72, angle=60); revolve('rm', [(.300,-.013),(.310,-.014),(.310,.014),(.300,.013),(.300,-.013)], CH, w, 72); revolve('hb_', [(.001,-.05),(.02,-.05),(.03,-.04),(.018,-.03),(.018,.03),(.03,.04),(.02,.05),(.001,.05)], CH, w, 28)
        for i in range(32): q = 2*PI*i/32; q2 = q+(.45 if i % 4 < 2 else -.45); y = .035*(1 if i % 2 else -1); cyl('spk', (.028*math.cos(q2),y,.028*math.sin(q2)), (.303*math.cos(q),0,.303*math.sin(q)), .0014, CH, w, 6, 0)
        box('rfl', (.012,.012,.05), (.18,.012,0), glow('#ff7a1a', 1.2), w, .003); box('vl', (.05,.006,.006), (-.28,0,0), CH, w, 0)
        if k: keys(w, 'rotation_euler', [(t[0]-.1, (0,0,0)), (t[1]+.1, (0, 2*PI*k*(t[1]-t[0]+.2), 0))], True)
    # drive on the right side (-y): chainring, cranks and pedals stand still
    y = -.062
    def cog(r, n, c, m, p, w=.004): pts = [((r+(.007 if i % 2 else 0))*math.cos(PI*i/n), (r+(.007 if i % 2 else 0))*math.sin(PI*i/n)) for i in range(2*n)]; return prism('cg', pts, -w, w, m, p, .001, c)
    K = empty('crk', BB, e); cog(.088, 40, (0,y,0), CH, K); revolve('cgh', [(.001,-.02),(.03,-.02),(.03,.02),(.001,.02)], metal('#3a3e44'), K, 24, (0,y,0)); cog(.038, 18, (RW[0],y,RW[2]), CH, e, .006)
    for s, q in ((-1, 0.0), (1, PI)): ex = .17*math.cos(q); ez = .17*math.sin(q); cyl('ck', (0,s*.075,0), (ex,s*.085,ez), .011, CH, K, 14); box('pd', (.10,.085,.026), (ex,s*.135,ez), simple('#1d1f22', .55, name='pdl'), K, .006); box('pr', (.012,.05,.016), (ex+.052,s*.135,ez), glow('#ff9a1a', 1.0), K, .002)
    a0 = math.atan2(RW[2]-BB[2], RW[0]-BB[0]); [cyl('ch', (RW[0],y,RW[2]+s*.040), (BB[0],y,BB[2]+s*.090), .0045, metal('#5a5f66', .3), e, 8, 0) for s in (1,-1)]
    if pedal: keys(K, 'rotation_euler', pedal)
    [cyl('std', (RW[0]+.05,s*.07,.33), (RW[0]-.03,s*.16,.0), .009, CH, e, 12) for s in (1,-1)]; [tube('fnd', [(c[0]+.375*math.cos(q),0,c[2]+.375*math.sin(q)) for q in np.linspace(a, b, 14)], .013, FR, e) for c, a, b in ((RW, .9, 3.0), (FW, .75, 2.6))]; bake(e); return e
# ------------------------------------------------------------------ hand and forearm along +x, palm down, thumb towards +y
def hand(parent, skin='#9c6847'):
    e = empty('hnd', (0,0,0), parent); P = []
    def cap(a, b, r0, r1): P.append((np.array(a, float), np.array(b, float), r0, r1))
    cap((-.30,0,0), (.0,0,.0), .041, .029)
    for i, (y, L, z) in enumerate(((.034,.098,0), (.011,.112,.003), (-.012,.102,.001), (-.034,.080,-.004))): cap((.0,y*.55,0), (.088,y,z), .021, .015); m = .088+L*.5; cap((.088,y,z), (m,y*1.08,z+.002), .0125, .0112); cap((m,y*1.08,z+.002), (.088+L,y*1.14,z-.006), .0110, .0088)
    cap((.02,.02,-.004), (.055,.058,-.010), .022, .015); cap((.055,.058,-.010), (.098,.078,-.010), .0135, .0105)
    cap((.03,.02,0), (.08,.02,.0), .018, .016); cap((.03,-.02,0), (.08,-.02,.0), .018, .015)
    V, Fc = [], []; bv, bf = ico(3)
    for a, b, r0, r1 in P:
        for u in np.linspace(0, 1, 9): k = len(V); V += [tuple(a+(b-a)*u+v*(r0+(r1-r0)*u)) for v in bv]; Fc += [tuple(i+k for i in f) for f in bf]
    def sk(): n = N('skin'); o = n.coord('Object'); a = n.noise(14, 5, .6, o); b = n.noise(160, 3, .6, o); n.p(Base_Color=n.mix(n.ramp(a, .35, .7), srgb(skin), srgb('#7d4f34')), Roughness=.52, Specular_IOR_Level=.4); n.bump(b, .22, .0016); return n.m
    o = mesh('hd', V, Fc, pmat(('skin', skin), sk), e, True); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .0036; r.use_smooth_shade = True; s_ = o.modifiers.new('s', 'SMOOTH'); s_.factor = .5; s_.iterations = 7
    cl = pmat(('sleeve',), lambda: (lambda n: (n.p(Base_Color=n.mix(n.ramp(n.noise(9, 4, .6, n.coord()), .4, .6), srgb('#d9dfe6'), srgb('#c2cad4')), Roughness=.85), n.bump(n.noise(26, 4, .6, n.coord('Object', (.5,1,1))), .5, .012), n.m)[2])(N('sleeve'))); revolve('slv', [(.050,-.16),(.056,-.165),(.060,-.22),(.066,-.34),(.074,-.62),(.001,-.62)], cl, e, 40, (0,0,0), (0,0,-PI/2)); revolve('cuf', [(.049,-.15),(.058,-.15),(.060,-.19),(.057,-.20)], cl, e, 40, (0,0,0), (0,0,-PI/2)); revolve('wt', [(.036,-.075),(.042,-.07),(.042,-.045),(.036,-.04)], simple('#22252a', .4, .3, name='strap'), e, 32, (0,0,0), (0,0,-PI/2)); revolve('wf', [(.001,.0),(.020,0),(.022,-.004),(.022,-.012),(.001,-.012)], CHR(), e, 28, (-.058,0,.048), axis='Z'); return e
def pinwheel(loc, yaw, t, rps=1.6, s=1.0):
    e = empty('pw', loc, None, (0,0,yaw)); e.scale = (s,)*3; w = empty('pwr', (0,0,0), e); cols = (AMBER, '#e2521f', '#2f7fc4', '#3aa866')
    for i in range(8):
        a = empty('pa', (0,0,0), w, (0,i*PI/4,0)); m = simple(cols[i % 4], .55, name='paper%d' % (i % 4), coat=.2); n = 10; V, Fc = [], []
        for j in range(n+1):
            u = j/n; r = .5*u; V += [(r, -.02-.0*u, 0), (r*.80+.02, -.02-.13*math.sin(u*PI*.75), .24*u**.9)]
        for j in range(n): Fc.append((2*j, 2*j+2, 2*j+3, 2*j+1))
        o = mesh('pp', V, Fc, m, a, True); k = o.modifiers.new('so', 'SOLIDIFY'); k.thickness = .004
    revolve('pc', [(.001,-.10),(.035,-.09),(.045,-.05),(.035,-.02),(.001,-.02)], CHR(), w, 28); cyl('ps', (0,.03,.0), (0,.03,-1.9), .018, coat('#e8e2d2', .5), e, 16); cyl('pn', (0,-.05,0), (0,.05,0), .010, CHR(), e, 12); keys(w, 'rotation_euler', [(t[0]-.1, (0,0,0)), (t[1]+.1, (0, 2*PI*rps*(t[1]-t[0]+.2), 0))], True); return e

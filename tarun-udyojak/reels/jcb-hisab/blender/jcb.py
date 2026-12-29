"""Procedural JCB 3DX backhoe loader (metres). +x = front (loader), rear axle at x=0, ground z=0. Returns rig dict."""
from lib import *
def tyre(name, R, w, rimR, lugs, parent, loc, rubber, rim, hub, agri=True, side=1):
    hubE = empty(name, loc, parent); h = w/2
    prof = [(rimR, -h*.72), (rimR+.03, -h*.86), ((R+rimR)/2, -h), (R*.93, -h*.96), (R*.965, -h*.8), (R*.975, 0), (R*.965, h*.8), (R*.93, h*.96), ((R+rimR)/2, h), (rimR+.03, h*.86), (rimR, h*.72)]
    revolve(name+'_t', prof, rubber, hubE, 64)
    # chevron lugs
    v, f = [], []
    def lug(a0, sgn):
        ns = 5; th = .045 if agri else .02; wd = .055*R/.72 if agri else .03; base = len(v)
        for i in range(ns+1):
            u = i/ns; y = sgn*(h*.04 + (h*1.0)*u); a = a0 + (.30 if agri else .12)*u/ (R/.72)
            rb = R*.955 if u < .8 else R*.955-(u-.8)*R*.42; rt = rb + th*(1 if u < .8 else .9)
            dw = wd/2/R*(1+.25*u)
            for (r, da) in ((rb, -dw*1.25), (rt, -dw), (rt, dw), (rb, dw*1.25)):
                v.append((r*math.cos(a+da), y, r*math.sin(a+da)))
        for i in range(ns):
            b = base+i*4
            for k in range(4): f.append((b+k, b+(k+1) % 4, b+4+(k+1) % 4, b+4+k))
        f.append((base, base+1, base+2, base+3)); e = base+ns*4; f.append((e, e+1, e+2, e+3))
    for i in range(lugs):
        lug(2*math.pi*i/lugs, 1); lug(2*math.pi*(i+.5)/lugs, -1)
    mesh(name+'_l', v, f, rubber, hubE, True, .006, 1, angle=40)
    # sidewall rings + rim dish
    for s in (1, -1):
        revolve(name+'_r', [(rimR+.05, s*h*.90), (rimR+.075, s*h*.945), (rimR+.10, s*h*.955)], rubber, hubE, 48)
    s = side
    dish = [(rimR+.012, s*h*.80), (rimR+.02, s*h*.74), (rimR-.02, s*h*.70), (rimR-.04, s*h*.30), (rimR*.80, s*h*.18), (rimR*.62, s*h*.34), (rimR*.36, s*h*.36), (rimR*.34, s*h*.60), (0.001, s*h*.62)]
    revolve(name+'_rim', dish, rim, hubE, 48)
    revolve(name+'_rimi', [(rimR+.012, -s*h*.80), (rimR-.02, -s*h*.70), (rimR-.04, s*h*.2)], rim, hubE, 48)
    n = 8 if agri else 6
    for i in range(n):
        a = 2*math.pi*i/n; r = rimR*.49; cyl(name+'_b', (r*math.cos(a), s*h*.33, r*math.sin(a)), (r*math.cos(a), s*h*.47, r*math.sin(a)), .016 if agri else .011, hub, hubE, 6, 0)
    for i in range(6 if agri else 0):
        a = 2*math.pi*(i+.5)/6; r = rimR*.80; cyl(name+'_h', (r*math.cos(a), s*h*.195, r*math.sin(a)), (r*math.cos(a), s*h*.215, r*math.sin(a)), .035, simple('#0b0b0b', .8), hubE, 14, 0)
    return hubE
def ram(name, a, pa, b, pb, L, r, barrel, rod, parent=None):
    """hydraulic cylinder between local point a on pa and b on pb (tracks both ends live)"""
    A = empty(name+'A', a, pa); B = empty(name+'B', b, pb)
    At = empty(name+'At', a, pa); Bt = empty(name+'Bt', b, pb)
    for o, t in ((A, Bt), (B, At)):
        c = o.constraints.new('DAMPED_TRACK'); c.target = t; c.track_axis = 'TRACK_Z'
    cyl(name+'_brl', (0,0,-.02), (0,0,L), r, barrel, A, 20, .006); cyl(name+'_cap', (0,0,L-.03), (0,0,L+.03), r*1.15, barrel, A, 20, .006)
    cyl(name+'_rod', (0,0,0), (0,0,L*1.02), r*.5, rod, B, 16, 0)
    for o in (A, B): cyl(name+'_eye', (0,-r*1.1,0), (0,r*1.1,0), r*1.0, barrel, o, 16, .005)
    tube(name+'_hose', [(r*1.1,0,.06), (r*1.7,0,.12), (r*1.7,0,L*.6), (r*1.1,0,L*.85)], .012, simple('#0c0c0c', .5), A, 2)
    return A, B
def build(dust=.6, plate='MH 12 JC 3400', operator=True, lights=0.0, garland=False, baked=True):
    Y = dusty('#fcb000', .32, dust, coat=.35, name='jcbY'); K = dusty('#121314', .5, dust*.9, coat=0, name='jcbK'); KP = dusty('#1c1d1f', .62, dust*.5, coat=0, name='jcbKP')
    RB = dusty('#141414', .85, min(1, dust*1.35), coat=0, top=1.6, name='rub'); RIM = dusty('#d9d6cc', .42, dust*.9, coat=.1, name='rim')
    ST = dusty('#6b6a68', .38, dust*.9, metal=.9, coat=0, name='steel'); WR2 = dusty('#8d8a84', .42, dust*1.1, metal=.8, coat=0, top=3, name='worn2'); WR = simple('#b9b6b0', .28, 1.0, name='worn', bump=.1); CH = simple('#e8e8ea', .08, 1.0, name='chrome'); GL = glass('#bcd2d0', .10)
    BLK = simple('#070707', .45, name='decal'); YD = simple('#f5b200', .4, name='decalY')
    HL = emis('#fff1cf', 6*lights) if lights else simple('#e9edf0', .08, .2, name='lens', coat=1); AMB = simple('#ff7a00', .2, coat=1, emit='#ff6a00', es=.6); RED = simple('#b50d0d', .2, coat=1, emit='#ff1500', es=.3+lights)
    root = empty('JCB'); rig = {'root': root}
    B = empty('body', (0,0,0), root); rig['body'] = B
    # --- chassis
    for s in (1, -1):
        box('rail', (3.7,.10,.26), (.85, s*.36, .72), K, B, .02)
        box('step', (.42,.24,.03), (.62, s*.86, .52), K, B, .006); box('step2', (.38,.20,.03), (.62, s*.84, .80), K, B, .006)
        for x in (.44,.80): box('steph', (.03,.03,.5), (x, s*.93, .74), K, B, .006)
    box('gear', (1.3,.6,.42), (.9,0,.62), KP, B, .05); box('sump', (.9,.5,.3), (1.9,0,.62), KP, B, .05)
    box('raxle', (.34,1.5,.30), (0,0,.72), K, B, .06); cyl('raxle2', (0,-.62,.72), (0,.62,.72), .2, K, B, 24, .02)
    box('faxle', (.20,1.30,.16), (2.17,0,.46), K, B, .03); box('fpiv', (.4,.3,.22), (2.17,0,.60), K, B, .03)
    box('tankL', (.72,.30,.40), (1.10,.66,.70), K, B, .05); box('battR', (.62,.30,.36), (1.10,-.66,.70), K, B, .04)
    cyl('cap', (1.25,.66,.90), (1.25,.66,.95), .05, simple('#c02020', .4), B, 18, .008)
    # --- hood
    hp = [(.90,.93),(2.70,.90),(2.80,1.00),(2.775,1.36),(2.66,1.49),(2.2,1.56),(.90,1.70)]
    prism('hood', hp, -.40, .40, Y, B, .055, seg=4)
    for s in (1, -1):
        prism('hside', [(1.35,1.02),(2.55,1.00),(2.52,1.30),(1.35,1.38)], s*.395, s*.412, KP, B, .008)
        for i in range(9): box('slat', (1.05,.014,.012), (1.94, s*.416, 1.05+i*.032), K, B, .003, rot=(.5*s,0,-.0))
        text('JCB', .20, (1.10, s*.4035, 1.20), (math.pi/2,0,0 if s < 0 else math.pi), BLK, B, shear=.22)
        tube('hrail', [(1.0,s*.38,1.75),(1.05,s*.36,1.80),(2.0,s*.36,1.66),(2.05,s*.38,1.60)], .012, K, B)
    prism('hfront', [(2.785,.98),(2.815,1.0),(2.795,1.36),(2.765,1.36)], -.33, .33, KP, B, .01)
    for i in range(8): box('fslat', (.02,.60,.014), (2.815-.003*i, 0, 1.05+i*.036), K, B, .003)
    text('JCB', .11, (2.735,0,1.438), (math.pi/2-.72,0,math.pi/2), BLK, B, shear=.22, ext=.004)
    for s in (1, -1):
        box('hlb', (.06,.17,.13), (2.80, s*.42, 1.16), K, B, .02); box('hl', (.02,.14,.10), (2.834, s*.42, 1.16), HL, B, .008); box('ind', (.05,.07,.06), (2.80, s*.42, 1.27), AMB, B, .012)
    box('bumper', (.16,.86,.30), (2.78,0,.76), K, B, .03); box('plateF', (.012,.50,.12), (2.868,0,.76), simple('#f4c21a', .5), B, .004); text(plate, .074, (2.877,0,.76), (math.pi/2,0,math.pi/2), BLK, B, fn='Poppins-Bold.ttf')
    cyl('exh', (1.55,-.28,1.55), (1.55,-.28,2.25), .042, KP, B, 20, .004); cyl('exh1', (1.55,-.28,1.60), (1.55,-.28,2.0), .075, K, B, 24, .012); tube('exh2', [(1.55,-.28,2.24),(1.53,-.28,2.33),(1.46,-.28,2.40)], .042, CH, B, 4)
    rig['exhaust'] = empty('exhP', (1.44,-.28,2.42), B)
    cyl('snork', (1.55,.28,1.55), (1.55,.28,1.98), .05, K, B, 20, .004); revolve('snorkc', [(.001,2.08),(.06,2.06),(.095,2.02),(.095,1.96),(.05,1.95)], K, B, 24, (1.55,.28,0), axis='Z')
    # --- cab
    zb, zt = 1.00, 2.74; w0, w1 = .70, .66
    def pil(x0, x1, s, z0=zb, z1=zt, t=.075, m=K): 
        o = tube('pil', [(x0, s*w0, z0), ((x0*.5+x1*.5), s*(w0*.5+w1*.5)+s*.012, (z0+z1)/2), (x1, s*w1, z1)], t/2, m, B, 3); return o
    for s in (1, -1):
        pil(.86,.70,s); pil(-.72,-.66,s); pil(.02,-.02,s, t=.06)
        prism('sill', [(-.72,.92),(.88,.92),(.88,1.16),(.10,1.16),(-.02,1.52),(-.72,1.52)], s*.67, s*.725, Y, B, .015)
        mesh('gsF', [(.06,s*.69,1.17),(.84,s*.69,1.17),(.70,s*.672,2.70),(.02,s*.672,2.70)], [(0,1,2,3)], GL, B, False); mesh('gsR', [(-.69,s*.69,1.53),(-.03,s*.69,1.53),(-.05,s*.672,2.70),(-.64,s*.672,2.70)], [(0,1,2,3)], GL, B, False)
        tube('dfr', [(.08,s*.70,1.19),(.82,s*.70,1.19),(.68,s*.675,2.66),(.04,s*.675,2.66)], .014, KP, B, 2, False, True)
        box('dh', (.15,.03,.035), (.16, s*.735, 1.40), K, B, .01); tube('grab', [(.90,s*.72,1.25),(.95,s*.80,1.32),(.88,s*.80,1.95),(.80,s*.70,2.05)], .014, YD, B)
        # mirrors
        tube('mir', [(.78,s*.68,2.45),(.92,s*.86,2.45),(.94,s*.93,2.30)], .012, K, B); box('mirb', (.05,.17,.27), (.95,s*.95,2.15), K, B, .02); box('mirg', (.006,.145,.24), (.922,s*.95,2.15), CH, B, .003)
        # roof work lights
        for x, d in ((.80,1),(-.80,-1)):
            box('rl', (.08,.17,.11), (x+.03*d, s*.50, 2.70+.02), K, B, .02); box('rlg', (.012,.145,.088), (x+.075*d, s*.50, 2.72), HL, B, .005)
        text('3DX', .15, (-.40, s*.7275, 1.36), (math.pi/2,0,0 if s < 0 else math.pi), BLK, B, shear=.22)
        text('JCB', .10, (-.40, s*.7275, 1.22), (math.pi/2,0,0 if s < 0 else math.pi), BLK, B, shear=.22)
        # rear fender
        pts = [(.86*math.cos(a), .72+.84*math.sin(a)) for a in np.linspace(math.radians(18), math.radians(168), 22)]
        shell('fend', pts, s*.60, s*1.04, .03, K, B, .006); 
        prism('fendi', [(p[0], p[1]) for p in pts]+[(-.72,1.0),(.6,1.0)], s*.60, s*.63, K, B, 0)
        box('tl', (.03,.14,.07), (-.86, s*.90, 1.10), RED, B, .01)
    for y0, y1, x0, x1, n in ((-.66,.66,.86,.70,'wsF'), (-.66,.66,-.72,-.66,'wsR')):
        z0 = 1.68 if n == 'wsF' else 1.45; xx = x0+(x1-x0)*(z0-zb)/(zt-zb)
        mesh(n, [(xx,y0,z0),(xx,y1,z0),(x1,y1*.97,2.70),(x1,y0*.97,2.70)], [(0,1,2,3)], GL, B, False)
        tube(n+'f', [(xx,y0,z0),(xx,y1,z0),(x1,y1*.97,2.70),(x1,y0*.97,2.70)], .018, K, B, 2, False, True)
    prism('dashp', [(.62,1.0),(.86,1.0),(.80,1.70),(.66,1.66),(.60,1.45)], -.64, .64, KP, B, .02); box('floor', (1.55,1.34,.05), (.08,0,1.0), KP, B, .01)
    prism('rearp', [(-.74,.98),(-.68,.98),(-.68,1.45),(-.72,1.45)], -.66, .66, Y, B, .01)
    prism('roof', [(-.84,2.72),(-.86,2.80),(-.74,2.875),(.72,2.885),(.86,2.80),(.84,2.72)], -.74, .74, Y, B, .045, seg=4); box('roofu', (1.5,1.34,.06), (0,0,2.71), KP, B, .02)
    text('JCB', .20, (.858,0,2.79), (math.pi/2-.15,0,math.pi/2), BLK, B, shear=.22, spacing=1.05) if False else None
    cyl('beac0', (-.2,.45,2.87), (-.2,.45,2.91), .07, K, B, 20, .006); revolve('beac', [(.06,2.91),(.06,3.0),(.045,3.03),(.001,3.04)], AMB, B, 24, (-.2,.45,0), axis='Z')
    # interior
    box('seat', (.48,.50,.13), (-.12,0,1.42), simple('#1a1a1c', .8), B, .05, seg=4); box('seatb', (.12,.48,.62), (-.40,0,1.78), simple('#1a1a1c', .8), B, .05, rot=(0,-.12,0), seg=4); box('seatp', (.34,.34,.36), (-.12,0,1.18), KP, B, .03)
    cyl('stc', (.66,0,1.35), (.45,0,1.78), .03, KP, B); sw = empty('steer', (.44,0,1.80), B, (0,-.45,0)); rig['steer'] = sw
    tube('stw', [(.19*math.cos(a), .19*math.sin(a), 0) for a in np.linspace(0, 2*math.pi, 17)[:-1]], .016, simple('#0d0d0d', .5), sw, 3, True, True)
    for a in (0, 2.1, 4.2): cyl('sp', (0,0,0), (.18*math.cos(a), .18*math.sin(a), 0), .010, simple('#0d0d0d', .5), sw, 8, 0)
    for i, y in enumerate((-.42,-.34,.38)): cyl('lev', (.42,y,1.12), (.36,y,1.66), .010, CH, B, 8, 0); revolve('knob', [(.001,-.025),(.022,-.015),(.026,.005),(.018,.022),(.001,.028)], simple('#101010', .35), B, 16, (.36,y,1.68), axis='Z')
    # --- wheels
    rig['wheels'] = []
    for s in (1, -1):
        rig['wheels'].append((tyre('RW%d' % s, .72, .43, .37, 20, root, (0, s*.83, .72), RB, RIM, ST, True, s), .72))
        rig['wheels'].append((tyre('FW%d' % s, .46, .27, .23, 18, root, (2.17, s*.80, .46), RB, RIM, ST, False, s), .46))
    # --- loader
    P0 = (1.06, 0, 1.52); L = empty('loader', P0, B); rig['loader'] = L
    for s in (1, -1):
        prism('tower', [(.92,.85),(1.24,.85),(1.16,1.60),(.98,1.60)], s*.47, s*.50, K, B, .01); prism('tower', [(.92,.85),(1.24,.85),(1.16,1.60),(.98,1.60)], s*.62, s*.65, K, B, .01)
        arm = [(-.08,-.07),(-.08,.08),(1.15,.05),(1.62,-.12),(2.16,-1.02),(2.16,-1.20),(2.02,-1.22),(1.36,-.28),(1.05,-.16)]
        prism('arm', arm, s*.51, s*.61, Y, L, .014)
        cyl('ap', (0,s*.45,0), (0,s*.67,0), .045, ST, L); cyl('ap2', (2.09,s*.48,-1.12), (2.09,s*.66,-1.12), .045, ST, L)
        text('JCB', .15, (.66, s*.6125, -.03), (math.pi/2,.02 if s < 0 else -.02,0 if s < 0 else math.pi), BLK, L, shear=.22)
    cyl('xb', (1.72,-.55,-.52), (1.72,.55,-.52), .075, Y, L, 24, .01)
    BK = empty('bucket', (2.09,0,-1.12), L); rig['bucket'] = BK
    c = [(.10,.72),(.06,.50),(.03,.25),(.04,.02),(.10,-.14),(.24,-.225),(.45,-.25),(1.00,-.27)]
    shell('bshell', c, -1.13, 1.13, .03, Y, BK, .005); shell('bin', [(p[0]+.012+(.02 if i<4 else 0), p[1]+(.018 if i>=4 else 0)) for i, p in enumerate(c)], -1.11, 1.11, .012, WR2, BK, 0); shell('blip', [(.88,-.285),(1.10,-.29)], -1.15, 1.15, .035, WR, BK, .004); shell('btop', [(.10,.72),(.24,.76)], -1.13, 1.13, .035, Y, BK, .005)
    for s in (1, -1):
        prism('bside', c+[(1.02,-.24),(.80,.10),(.30,.70)], s*1.11, s*1.14, Y, BK, .005)
        for y in (.47,.63): prism('blug', [(-.10,-.08),(.03,-.10),(.02,.36),(-.05,.34)], s*y, s*(y+.025), K, BK, .005)
    for i in range(8): prism('tooth', [(1.02,-.305),(1.24,-.29),(1.02,-.255)], -1.02+i*.285, -.95+i*.285, WR, BK, .005)
    for i in range(4): box('rib', (.03,.05,.6), (.02, -.75+i*.5, .25), Y, BK, .008)
    for s in (1, -1):
        ram('lift%d' % s, (1.30, s*.56, .90), B, (1.18, s*.56, -.10), L, .60, .045, K, CH)
        ram('tilt%d' % s, (1.02, s*.56, .12), L, (.02, s*.56, .33), BK, .75, .04, K, CH)
    # --- rear frame + stabilisers
    box('rf', (.14,2.10,.16), (-1.00,0,.62), K, B, .02); box('rf2', (.14,2.10,.14), (-1.00,0,1.12), K, B, .02)
    for s in (1, -1):
        box('stt', (.17,.17,.98), (-1.00, s*1.02, .90), K, B, .02); box('ststripe', (.175,.175,.22), (-1.00, s*1.02, 1.24), Y, B, .02)
        st = empty('stab', (-1.00, s*1.02, .42), B); rig.setdefault('stab', []).append(st)
        box('sti', (.12,.12,.80), (0,0,.18), ST, st, .012); box('stp', (.36,.34,.05), (0,0,-.24), K, st, .015); box('stn', (.14,.14,.1), (0,0,-.18), K, st, .015)
    box('plateR', (.012,.42,.10), (-1.08,-.62,1.12), simple('#f4c21a', .5), B, .004); text(plate, .06, (-1.088,-.62,1.12), (math.pi/2,0,-math.pi/2), BLK, B, fn='Poppins-Bold.ttf')
    # --- backhoe (local +x points backwards)
    SL = empty('slew', (-1.12,0,.62), B, (0,0,math.pi)); rig['slew'] = SL
    cyl('kp', (.10,0,-.12), (.10,0,.70), .09, K, SL, 24, .01); box('kb', (.30,.44,.10), (.04,0,-.10), K, SL, .02); box('kt', (.30,.44,.10), (.04,0,.60), K, SL, .02)
    for s in (1, -1): prism('kpl', [(.05,-.16),(.42,-.10),(.44,.12),(.20,.68),(.05,.68)], s*.17, s*.20, Y, SL, .012)
    BM = empty('boom', (.32,0,.04), SL); rig['boom'] = BM
    bp = [(-.10,-.09),(-.10,.09),(.55,.26),(1.25,.30),(2.1,.20),(2.72,.09),(2.76,-.05),(2.66,-.10),(1.9,-.02),(1.2,.05),(.5,-.02)]
    prism('boomL', bp, -.13, .13, Y, BM, .016)
    for s in (1, -1): text('JCB', .25, (1.45, s*.1325, .155), (math.pi/2, .10 if s < 0 else -.10, 0 if s < 0 else math.pi), BLK, BM, shear=.22)
    for x, z in ((0,0),(2.66,0)): cyl('bpin', (x,-.20,z), (x,.20,z), .05, ST, BM)
    for y in (-.05,0,.05): tube('bh', [(.05,y,.14),(.6,y,.30),(1.25,y,.335),(2.1,y,.235),(2.62,y,.16)], .013, simple('#0c0c0c', .5), BM, 2)
    DP = empty('dipper', (2.66,0,0), BM); rig['dipper'] = DP
    dp = [(-.46,-.02),(-.44,.10),(-.10,.18),(.35,.16),(1.55,.075),(1.62,0),(1.55,-.065),(.3,-.10),(-.05,-.10)]
    prism('dipL', dp, -.10, .10, Y, DP, .014)
    cyl('dpin', (0,-.17,0), (0,.17,0), .055, ST, DP); 
    for s in (1, -1): prism('dpl', [(-.10,-.13),(.14,-.12),(.10,.13),(-.10,.13)], s*.105, s*.13, K, DP, .008)
    text('3DX', .10, (.75,-.1015,.03), (math.pi/2,.03,0), BLK, DP, shear=.22); text('3DX', .10, (.75,.1015,.03), (math.pi/2,-.03,math.pi), BLK, DP, shear=.22)
    BB = empty('bbucket', (1.55,0,0), DP); rig['bbucket'] = BB
    q = [(-.02,.20),(.16,.30),(.38,.24),(.56,.06),(.60,-.16),(.50,-.36),(.30,-.48),(.10,-.52)]
    shell('bbs', q, -.30, .30, .025, K, BB, .004)
    for s in (1, -1):
        prism('bbsd', q+[(.02,-.44),(-.02,-.10)], s*.29, s*.315, K, BB, .004); prism('bbl', [(-.06,-.06),(.08,-.08),(.18,.30),(-.02,.26)], s*.07, s*.095, K, BB, .005)
    shell('bbe', [(.22,-.50),(.02,-.535)], -.31, .31, .03, WR, BB, .004)
    for i in range(5): prism('bbt', [(.06,-.555),(.06,-.51),(-.14,-.565)], -.275+i*.12, -.225+i*.12, WR, BB, .004)
    ram('boomR', (.40,0,-.04), SL, (1.22,0,.02), BM, .55, .055, K, CH) if False else None
    ram('boomR', (.22,0,.60), SL, (1.05,0,.30), BM, .50, .05, K, CH)
    ram('dipR', (1.10,0,.40), BM, (-.40,0,.05), DP, .85, .05, K, CH)
    ram('bktR', (-.06,0,.24), DP, (.05,0,.25), BB, .95, .045, K, CH)
    pose(rig, **TRAVEL)
    if operator: rig['seatpos'] = empty('seatpos', (-.08,0,1.0), B)
    if baked: bake(root)
    return rig
TRAVEL = dict(arm=9, bucket=20, slew=0, boom=72, dipper=-128, bb=-22, stab=0)
DIG = dict(arm=0, bucket=0, slew=0, boom=24, dipper=-95, bb=45, stab=.22)
REACH = dict(boom=20, dipper=-70, bb=62); CROWD = dict(boom=20, dipper=-117, bb=34); LIFT = dict(boom=56, dipper=-128, bb=-14); DUMP = dict(boom=50, dipper=-82, bb=118)
def dig(r, f, k=1.0, side=62, parts=None):
    """one dig-lift-slew-dump-return cycle starting at frame f; k = duration scale (1 = 4 s). returns frame marks"""
    t = lambda s: f+s*30*k
    pose(r, t(0), slew=0, **REACH); pose(r, t(1.05), slew=0, **CROWD); pose(r, t(1.75), slew=0, **LIFT); pose(r, t(2.45), slew=side, **LIFT); pose(r, t(2.95), slew=side, **DUMP); pose(r, t(3.2), slew=side, **DUMP); pose(r, t(4), slew=0, **REACH)
    if parts:
        for o in parts:
            for tt, s in ((0, .01), (.35, .05), (1.05, 1), (2.5, 1), (2.85, .01), (4, .01)): o.scale = (s*o['s0'],)*3; o.keyframe_insert('scale', frame=t(tt))
    return dict(dump=t(2.6), full=t(1.05), lift=t(1.75))
def pose(r, f=None, arm=None, bucket=None, slew=None, boom=None, dipper=None, bb=None, stab=None):
    """angles in degrees, up/curl positive; stab = metres dropped"""
    def rot(o, ax, v):
        o.rotation_euler[ax] = v
        if f is not None: o.keyframe_insert('rotation_euler', index=ax, frame=f)
    R = math.radians
    if arm is not None: rot(r['loader'], 1, -R(arm))
    if bucket is not None: rot(r['bucket'], 1, -R(bucket))
    if slew is not None: rot(r['slew'], 2, math.pi+R(slew))
    if boom is not None: rot(r['boom'], 1, -R(boom))
    if dipper is not None: rot(r['dipper'], 1, -R(dipper))
    if bb is not None: rot(r['bbucket'], 1, -R(bb))
    if stab is not None:
        for s in r['stab']:
            s.location[2] = .50-stab
            if f is not None: s.keyframe_insert('location', index=2, frame=f)
def drive(r, f0, x0, f1, x1, heading=0, y=0):
    """roll the machine along its heading with wheels turning"""
    d = Vector((math.cos(heading), math.sin(heading), 0)); r['root'].rotation_euler[2] = heading
    for f, x in ((f0, x0), (f1, x1)):
        r['root'].location = d*x + Vector((-math.sin(heading)*y, math.cos(heading)*y, 0)); r['root'].keyframe_insert('location', frame=f)
        for w, R in r['wheels']: w.rotation_euler[1] = x/R; w.keyframe_insert('rotation_euler', index=1, frame=f)
    for o in [r['root']]+[w for w, _ in r['wheels']]: linear(o)

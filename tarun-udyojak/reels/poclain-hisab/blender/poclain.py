"""Tracked excavator ("poclain", 20-ton class) modelled in code, real metres. +x = front, ground z=0, slew axis at x=y=0. No maker's badge: the only name on it is Pratiksha.
build() -> rig dict: root, swing, boom, arm, bucket (empties), soil (load in the bucket). reach() poses it by bucket pin position, cycle() plays one dig-lift-slew-dump-return."""
import sys, os
_KB = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(_KB+'/../../villa-hisab/blender'))
import villa; from villa import *
from pprops import people
HERE = _KB; UI = os.path.abspath(_KB+'/../ui'); os.makedirs(UI, exist_ok=True)
YEL, TL, INK_ = '#ff9d00', '#0a8f98', '#083f49'; NAME, FIRM = 'प्रतिक्षा', 'प्रतिक्षा अर्थमूव्हर्स'
BL, AL, BP, ZS = 5.50, 2.90, (.42, 0, .72), 1.06          # boom, stick, boom foot in the slewing frame, slew ring height
def plan(name, pts, z0, z1, m, parent, bev=.03, seg=3): return prism(name, [(x, -y) for x, y in pts], z0, z1, m, parent, bev, rot=(PI/2,0,0), seg=seg)      # (x, y) outline extruded upwards
def ram(name, a, pa, b, pb, L, r, barrel, rod):
    """hydraulic cylinder between a on pa and b on pb, tracks live"""
    A, B, At, Bt = empty(name+'A', a, pa), empty(name+'B', b, pb), empty(name+'At', a, pa), empty(name+'Bt', b, pb)
    for o, t in ((A, Bt), (B, At)): c = o.constraints.new('DAMPED_TRACK'); c.target = t; c.track_axis = 'TRACK_Z'
    cyl('rb', (0,0,-.03), (0,0,L), r, barrel, A, 28, .008); cyl('rc', (0,0,L-.05), (0,0,L+.05), r*1.16, barrel, A, 28, .008); cyl('rr', (0,0,0), (0,0,L*1.0), r*.56, rod, B, 20, 0); [cyl('re', (0,-r*1.25,0), (0,r*1.25,0), r*1.05, barrel, o, 24, .006) for o in (A, B)]; tube('rh', [(r*1.0,0,.10),(r*1.5,0,.2),(r*1.5,0,L*.7),(r*1.05,0,L*.9)], .017, simple('#0c0c0c', .5), A, 3)
def track(parent, s, M):
    """one crawler: frame, sprocket, idler, rollers and 46 grouser shoes"""
    e = empty('trk', (0, s*1.10, 0), parent); K, Y, ST = M['K'], M['Y'], M['ST']; R, X, zc = .40, 1.62, .47; Lp = 4*X+2*PI*R; n = 46
    prism('fr', [(-1.45,.28),(1.45,.28),(1.60,.42),(1.45,.66),(-1.45,.66),(-1.60,.42)], -.17, .17, Y, e, .03); box('frp', (1.9,.36,.10), (0,0,.40), K, e, .02); [box('frs', (.16,.40,.24), (x,0,.70), Y, e, .02) for x in (-.6,.6)]
    for x, sp in ((-X, 1), (X, 0)):
        revolve('wd', [(.001,-.13),(.12,-.13),(.14,-.09),(.27,-.07),(.31,-.11),(R-.04,-.11),(R-.04,.11),(.31,.11),(.27,.07),(.14,.09),(.12,.13),(.001,.13)], Y if sp else K, e, 44, (x,0,zc)); [cyl('bt', (x+.20*math.cos(a),-.10,zc+.20*math.sin(a)), (x+.20*math.cos(a),.10,zc+.20*math.sin(a)), .022, ST, e, 8, 0) for a in np.linspace(0, 2*PI, 13)[:-1]]
        if sp: [box('th', (.10,.07,.09), (x+(R-.02)*math.cos(a),0,zc+(R-.02)*math.sin(a)), ST, e, .012, rot=(0,-a,0)) for a in np.linspace(0, 2*PI, 14)[:-1]]
    [cyl('rl', (x,-.16,.17), (x,.16,.17), .10, K, e, 22, .012) for x in np.linspace(-1.15, 1.15, 7)]; [cyl('rl', (x,-.13,.78), (x,.13,.78), .07, K, e, 20, .01) for x in (-.6,.6)]
    def at(q):
        q %= Lp
        if q < 2*X: return -X+q, zc-R, 0
        q -= 2*X
        if q < PI*R: a = q/R; return X+R*math.sin(a), zc-R*math.cos(a), a
        q -= PI*R
        if q < 2*X: x = X-q; return x, zc+R-.05*math.sin(PI*q/(2*X)), PI
        q -= 2*X; a = q/R; return -X-R*math.sin(a), zc+R*math.cos(a), PI+a
    for i in range(n):
        x, z, a = at((i+.5)*Lp/n); g = empty('sh', (x,0,z), e, (0,-a,0)); w = Lp/n-.012; box('sp', (w,.60,.028), (0,0,-.022), ST, g, .005, seg=1); [box('sg', (.018,.60,.040), (dx*w,0,-.052), ST, g, .004, seg=1) for dx in (-.42,-.05,.32)]; [box('sl', (w*1.04,.045,.075), (0,y,.02), K, g, .01, seg=1) for y in (-.09,.09)]
        for o in list(g.children): o.parent = e; o.matrix_local = g.matrix_basis @ o.matrix_basis
        D().objects.remove(g)
    return e
def build(loc=(0,0,0), rot=0, slew=0, dust=.22, operator=True, col=YEL, beacon=False, baked=True, name=True):
    Y = dusty(col, .28, dust, coat=.35, name='pcY', top=2.0, dcol='#a8683c'); K = dusty('#1b2126', .5, dust*1.6, coat=.1, name='pcK', dcol='#a8683c'); ST = dusty('#5f6266', .42, dust*2.6, metal=.75, coat=0, name='pcS', top=1.6, dcol='#a8683c'); T = dusty(TL, .30, dust*.8, coat=.6, name='pcT', dcol='#a8683c'); W = simple('#fff8e8', .4, coat=.3, name='pcW'); WR = simple('#c4c3be', .28, 1.0, name='pcwr', bump=.1); CH = simple('#eef0f2', .08, 1.0, name='pcch'); G = glass('#a9d3d6', .16); SE = simple('#22272c', .8, name='pcse'); RB = simple('#0d0f10', .6, name='pcrb'); HL = simple('#fff7dc', .1, coat=1, emit='#fff2c8', es=.8, name='pchl')
    M = dict(Y=Y, K=K, ST=ST); root = empty('POC', loc, None, (0,0,rot)); r = dict(root=root)
    for s in (1,-1): track(root, s, M)
    prism('xf', [(-.75,.50),(.75,.50),(.60,.92),(-.60,.92)], -.96, .96, K, root, .04); cyl('sr', (0,0,.88), (0,0,ZS+.02), .66, ST, root, 60, .02)
    S = r['swing'] = empty('swing', (0,0,ZS), root, (0,0,slew))
    # --- slewing platform, engine house, rounded counterweight
    box('dk', (4.0,2.62,.20), (-.52,0,.12), K, S, .04); cw = [(-1.72,-1.33),(-2.10,-1.33)]+[(-2.10-.62*math.cos(a), 1.33*math.sin(a)) for a in np.linspace(-1.12, 1.12, 17)]+[(-2.10,1.33),(-1.72,1.33)]
    plan('cw', cw, .10, 1.22, Y, S, .09, 5); plan('cwt', [(x*1.003 if x < -2 else x, y*1.003) for x, y in cw], .52, .66, T, S, .01, 2)
    plan('eh', [(-1.74,-1.28),(-1.74,1.28),(-.52,1.28),(-.52,.42),(.10,.42),(.10,-.32),(-.35,-.32),(-.35,-1.28)], .22, 1.30, Y, S, .06, 4); plan('ehh', [(-1.72,-.95),(-1.72,.95),(-.72,.95),(-.72,-.95)], 1.28, 1.50, Y, S, .08, 4)
    for s in (1,-1):
        y = s*1.285; box('dr', (1.02,.016,.72), (-1.12,y,.72), Y, S, .012); [box('lv', (.62,.02,.022), (-1.16,y+s*.012,.50+i*.052), K, S, .004, rot=(.5*s,0,0)) for i in range(5)]; box('hd', (.10,.03,.03), (-.74,y+s*.016,.98), K, S, .008)
    plan('tb', [(-.33,-1.28),(-.33,-.40),(1.30,-.40),(1.30,-1.28)], .22, .92, Y, S, .06, 4); box('tbs', (1.10,.014,.16), (.48,-1.287,.60), T, S, .003); cyl('fc', (.95,-.9,.92), (.95,-.9,.98), .07, simple('#1b1c1e', .4), S, 24, .01); [box('st', (.34,.26,.04), (1.42,-.84+0*i,.28+i*.30), K, S, .008) for i in range(2)]
    cyl('ex', (-1.30,-.55,1.48), (-1.30,-.55,1.98), .062, K, S, 24, .008); tube('ex2', [(-1.30,-.55,1.96),(-1.32,-.55,2.06),(-1.42,-.55,2.12)], .055, CH, S, 4); r['exhaust'] = empty('exh', (-1.45,-.55,2.14), S)
    [tube('gr', [(x0,y0,z0),(x0,y0,z0+.55),(x1,y1,z0+.55),(x1,y1,z0)], .018, K, S, 3, False) for x0, y0, x1, y1, z0 in ((-.32,-1.22,1.25,-1.22,.92),(-1.70,-1.18,-.75,-1.18,1.28),(-1.70,1.18,-.75,1.18,1.28))]
    # --- cab, left side (+y): rounded steel frame, big glass, roof
    y0, y1, zb, zt = .45, 1.36, .22, 1.98; ym = (y0+y1)/2; pr = [(-.42,zb),(1.32,zb),(1.40,.72),(1.18,1.84),(1.04,zt),(-.30,zt),(-.42,1.80)]
    prism('cbl', [(-.42,zb),(1.32,zb),(1.40,.72),(.52,.72),(.46,.98),(-.42,.98)], y0, y1, Y, S, .03); prism('cbs', [(-.40,.62),(1.38,.62),(1.40,.72),(-.40,.72)], y1-.01, y1+.012, T, S, .003)
    for y in (y0+.03, y1-.03): tube('cf', [(-.38,y,.96),(-.38,y,1.84),(-.30,y,zt-.06),(1.03,y,zt-.06),(1.16,y,1.80),(1.365,y,.74)], .045, K, S, 4, False); cyl('cp', (.42,y,.72), (.42,y,zt-.05), .035, K, S, 16)
    for z, x in ((.74,1.36),(1.90,1.09)): cyl('ch', (x,y0,z), (x,y1,z), .035, K, S, 16)
    plan('rf', [(-.42,y0-.02),(1.12,y0-.02),(1.20,ym),(1.12,y1+.02),(-.42,y1+.02)], zt-.05, zt+.07, W, S, .04, 4)
    gl = lambda q: mesh('gl', q, [(0,1,2,3)], G, S, False); gl([(1.355,y0+.05,.78),(1.355,y1-.05,.78),(1.10,y1-.05,1.88),(1.10,y0+.05,1.88)]); [gl([(a,y,z0),(b,y,z0),(c,y,1.90),(a,y,1.90)]) for y in (y0+.02,y1-.02) for a, b, c, z0 in ((-.34,.40,.40,1.0),(.46,1.34,1.10,.76))]; gl([(-.385,y0+.05,1.0),(-.385,y1-.05,1.0),(-.385,y1-.05,1.88),(-.385,y0+.05,1.88)])
    box('dh', (.14,.03,.035), (.56,y1+.02,.86), K, S, .01); tube('gb', [(1.42,y1+.01,.80),(1.44,y1+.07,.90),(1.30,y1+.07,1.45),(1.24,y1+.01,1.52)], .016, K, S, 3); tube('ma', [(1.14,y1,1.75),(1.36,y1+.16,1.78),(1.38,y1+.20,1.62)], .014, K, S, 3); box('mr', (.05,.20,.32), (1.38,y1+.21,1.46), K, S, .02); box('mg', (.006,.17,.28), (1.352,y1+.21,1.46), CH, S, .002)
    box('se', (.50,.50,.14), (.16,ym,.86), SE, S, .05, seg=4); box('sb', (.13,.48,.66), (-.12,ym,1.20), SE, S, .05, rot=(0,-.14,0), seg=4); box('sf', (.42,.42,.55), (.16,ym,.50), RB, S, .02); [box('cn', (.52,.13,.10), (.24,ym+s*.34,.98), RB, S, .03, seg=3) for s in (1,-1)]; [(cyl('jy', (.42,ym+s*.34,1.0), (.44,ym+s*.34,1.20), .016, RB, S, 12), ell('jk', (.445,ym+s*.34,1.22), (.03,.03,.045), RB, S, 14)) for s in (1,-1)]
    for x, y in ((1.06,y0+.18),(1.06,y1-.18)): box('wl', (.09,.18,.12), (x+.02,y,zt+.13), K, S, .02); box('wlg', (.012,.15,.09), (x+.07,y,zt+.13), HL, S, .004)
    cyl('bc0', (.1,ym,zt+.07), (.1,ym,zt+.10), .075, K, S, 24, .005); revolve('bc', [(.062,0),(.062,.10),(.045,.13),(.001,.14)], simple('#ff7a00', .15, coat=1, emit='#ff6a00', es=2.2, name='pcbc'), S, 28, (.1,ym,zt+.10), axis='Z')
    if name:
        label(NAME, .50, (-2.728,0,.90), (PI/2,0,-PI/2), INK_, S) if False else None; o = label(NAME, .40, (0,0,0), (PI/2,0,-PI/2), INK_, S); o.location = (-2.735,0,.93)
        for s in (1,-1): label(NAME, .27, (-1.93,s*1.337,.92), (PI/2,0,0 if s < 0 else PI), INK_, S)
        label(NAME, .30, (.48,-1.300,.40), (PI/2,0,0), INK_, S); label('२००', .17, (.0,y1+.014,.46), (PI/2,0,PI), INK_, S)
    # --- boom, stick, bucket
    for y in (-.36,.36): prism('bf', [(.0,.10),(.95,.10),(.62,.86),(.28,.90)], y-.035, y+.035, Y, S, .012)
    cyl('bfp', (*BP[:1],-.42,BP[2]), (*BP[:1],.42,BP[2]), .075, ST, S, 28); B = r['boom'] = empty('boom', BP, S)
    bt = [(-.13,.13),(.5,.55),(1.55,1.10),(2.35,1.36),(2.75,1.37),(3.4,1.22),(4.5,.70),(5.42,.17),(5.60,.02)]; bb = [(5.52,-.15),(4.45,.17),(3.3,.63),(2.7,.76),(2.35,.74),(1.7,.52),(.8,.10),(.12,-.17),(-.10,-.12)]
    prism('bm', bt+bb, -.235, .235, Y, B, .030, seg=3); [prism('bmp', [(2.0,.92),(2.7,1.12),(3.0,.96),(2.6,.84)], s*.235, s*.265, Y, B, .01) for s in (1,-1)]; [cyl('bp', (x,-.30,z), (x,.30,z), .075, ST, B, 28) for x, z in ((0,0),(BL,0),(2.35,.98))]; prism('bl', [(2.2,1.25),(2.55,1.25),(2.50,1.60),(2.36,1.62)], -.10, .10, Y, B, .02)
    for s in (1,-1):
        a = math.atan2(1.05-.66, 3.55-4.75); g = empty('bn', (4.02,s*.2385,.705), B, (0,.478,0)); label('PRATIKSHA', .30, (0,0,0), (PI/2,0,0 if s < 0 else PI), INK_, g) if name else None; g = empty('bn2', (1.18,s*.2385,.60), B, (0,-.52,0)); label(NAME, .30, (0,0,0), (PI/2,0,0 if s < 0 else PI), INK_, g) if name else None
        ram('br%d' % s, (.98,s*.42,.22), S, (2.35,s*.36,.98), B, 1.55, .088, K, CH); tube('hs', [(.3,s*.12,.50),(1.5,s*.12,1.14),(2.4,s*.14,1.42),(3.4,s*.14,1.27),(4.6,s*.14,.70),(5.3,s*.14,.30)], .026, RB, B, 3)
    A = r['arm'] = empty('arm', (BL,0,0), B); ap = [(-.92,.20),(-.80,.40),(-.10,.37),(.5,.31),(2.55,.15),(2.98,.10),(3.0,-.08),(2.85,-.13),(.6,-.19),(.1,-.22),(-.35,-.10),(-.85,.05)]
    prism('am', ap, -.17, .17, Y, A, .024, seg=3); [prism('ap', [(-.26,-.24),(.26,-.22),(.18,.26),(-.18,.28)], s*.17, s*.215, Y, A, .01) for s in (1,-1)]; [cyl('app', (x,-w,z), (x,w,z), .06, ST, A, 24) for x, z, w in ((0,0,.30),(AL,0,.30),(-.82,.24,.22))]; g = empty('an', (1.35,0,.045), A, (0,.045,0)); [label(NAME, .24, (0,s*.1735,0), (PI/2,0,0 if s < 0 else PI), INK_, g) for s in (1,-1) if name]
    ram('ar', (2.44,0,1.52), B, (-.82,0,.24), A, 1.72, .092, K, CH)
    H = r['bucket'] = empty('bucket', (AL,0,0), A); k = 1.95; q = [(x*k, z*k) for x, z in ((-.02,.20),(.16,.30),(.38,.24),(.53,.08),(.58,-.12),(.52,-.32),(.34,-.46),(.10,-.52))]; w = .56
    shell('bk', q, -w, w, .04, T, H, .006); [(prism('bs', q+[(.02*k,-.42*k),(-.03*k,-.10*k)], s*(w-.02), s*(w+.025), T, H, .006), prism('be', [(-.16,-.12),(.14,-.14),(.36,.58),(.05,.62),(-.12,.40)], s*.20, s*.25, Y, H, .01)) for s in (1,-1)]; shell('bl', [(.42,-.99),(.05,-1.045)], -w-.03, w+.03, .055, WR, H, .008); [prism('bt', [(.10,-1.085),(.10,-1.005),(-.27,-1.075)], y-.055, y+.055, WR, H, .01) for y in np.linspace(-.48, .48, 5)]
    ram('kr', (-.10,0,.52), A, (2.42,0,.52), A, 1.35, .072, K, CH) if False else ram('kr', (.05,0,.50), A, (.02,0,.44), H, 1.55, .075, K, CH); L = empty('lk', (2.46,0,.02), A); t = empty('lkt', (.02,0,.44), H); c = L.constraints.new('DAMPED_TRACK'); c.target = t; c.track_axis = 'TRACK_Z'; [box('lkb', (.10,.035,.62), (0,s*.215,.28), Y, L, .012) for s in (1,-1)]
    r['soilm'] = pbr('soil', .5, .95, 1.0, mul='#ffd2a8'); r['op'] = None
    if baked: bake(root)
    sl = env.pile((0,0,0), .50, .34, 3, r['soilm'], n=40); sl.parent = H; sl.location = (.12,0,-.36); sl.rotation_euler = (0,-PI/2,0); sl.scale = (.92,1.08,1.0); r['soil'] = sl; r['fill'] = box('fill', (.80,1.06,.90), (.50,0,-.32), r['soilm'], H, .12, seg=3); load(r, False)
    if operator: e, arm, _ = people.person('operator', 'm_sit_chair_idle_neutral_01', (0,0,0), PI/2, 1, 20); e.parent = S; e.location = (-.08,ym,.42); e['rider'] = 1; r['op'] = e
    reach(r); return r
def load(r, on, f=None):
    for o in (r['soil'], r['fill']):
        s0 = o.get('s0') or tuple(o.scale); o['s0'] = s0; o.scale = tuple(x*(1 if on else .0001) for x in s0)
        if f is not None: o.keyframe_insert('scale', frame=f); [setattr(k, 'interpolation', 'CONSTANT') for fc in fcurves(o) for k in fc.keyframe_points if fc.data_path == 'scale']
def reach(r, x=6.0, z=1.7, b=-20, slew=None, f=None):
    """bucket pin at distance x from the slew axis and height z; b = bucket angle in degrees (0 opens towards the machine, -90 opens up, 90 opens down)"""
    dx, dz = x-BP[0], z-BP[2]-ZS; d = min(math.hypot(dx, dz), BL+AL-.02); a = math.atan2(dz, dx); A1 = math.acos(max(-1, min(1, (BL*BL+d*d-AL*AL)/(2*BL*d)))); th = a+A1; q = math.acos(max(-1, min(1, (BL*BL+AL*AL-d*d)/(2*BL*AL)))); ps = q-PI
    for o, v in ((r['boom'], -th), (r['arm'], -ps), (r['bucket'], -(math.radians(b)-th-ps))):
        o.rotation_euler[1] = v
        if f is not None: o.keyframe_insert('rotation_euler', index=1, frame=f)
    if slew is not None:
        r['swing'].rotation_euler[2] = math.radians(slew)
        if f is not None: r['swing'].keyframe_insert('rotation_euler', index=2, frame=f)
def play(r, K, step=2):
    """K = [(frame, x, z, bucket, slew)...]: eased path through the poses, sampled so the bucket follows a clean curve"""
    ff = np.array([k[0] for k in K], float); V = np.array([k[1:] for k in K], float); s = lambda u: u*u*(3-2*u)
    for f in np.arange(ff[0], ff[-1]+step, step):
        i = min(max(int(np.searchsorted(ff, f, 'right'))-1, 0), len(K)-2); u = s(min(1, max(0, (f-ff[i])/(ff[i+1]-ff[i])))); v = V[i]*(1-u)+V[i+1]*u; reach(r, *v, f=float(f))
    [linear(r[k]) for k in ('boom','arm','bucket','swing')]
def cycle(r, f0, n, a0=0, a1=70, floor=0.0, dump=(5.9, 4.3)):
    """one dig-lift-slew-dump-return in n frames from f0; a0 / a1 = slew when digging / dumping. returns the frame of the dump"""
    t = lambda u: f0+n*u; play(r, [(t(0),7.3,1.35+floor,48,a0),(t(.10),7.1,.98+floor,40,a0),(t(.30),4.7,.90+floor,0,a0),(t(.40),4.5,1.25+floor,-68,a0),(t(.55),5.0,3.6,-80,a0+(a1-a0)*.35),(t(.68),dump[0],dump[1],-72,a1),(t(.80),dump[0]+.15,dump[1]+.1,62,a1),(t(1.0),7.3,1.35+floor,48,a0)]); load(r, False, f0); load(r, True, t(.32)); load(r, False, t(.755)); return t(.745)

"""one function per shot. scenes.py <shot> still out.png t[,t..] [w h spp] | render outdir w h spp [f0 f1 step]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
import json
ME = os.path.dirname(os.path.abspath(__file__)); S_ = json.load(open(ME+'/shots.json')); CUTS = S_['cuts']; END = S_['dur']; WD = json.load(open(ME+'/../public/words.json'))
def tm(l, p, k=0): return [a for w, a, e, i in WD if i+1 == l and w.strip("'").startswith(p)][k]
FAST = {'s08','s19','s21','s22','s23','s24','s25','s26','s28','s37','s38','s43','s44','s02','s09','s11','s16','s17','s27','s31','s32','s33','s34','s36','s41','s42'}      # every frame rendered
def clean():
    """see-through surfaces without noise: emission + tinted transparency instead of random alpha"""
    for m in D().materials:
        k = {'disc': .9, 'puff': .95, 'air': .5, 'sect': .55}.get(m.name.split('.')[0])
        if k is None or m.get('cln'): continue
        t = m.node_tree; L = t.links; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); out = next(x for x in t.nodes if x.type == 'OUTPUT_MATERIAL'); al = b.inputs['Alpha']; bc = b.inputs['Base Color']; es = b.inputs['Emission Strength'].default_value
        inv = t.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; tr = t.nodes.new('ShaderNodeBsdfTransparent'); L.new(inv.outputs[0], tr.inputs[0]); em = t.nodes.new('ShaderNodeEmission'); mu = t.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = k+es; ad = t.nodes.new('ShaderNodeAddShader')
        for q in (inv.inputs[1], mu.inputs[0]): L.new(al.links[0].from_socket, q) if al.links else setattr(q, 'default_value', al.default_value)
        L.new(bc.links[0].from_socket, em.inputs[0]) if bc.links else setattr(em.inputs[0], 'default_value', bc.default_value); L.new(mu.outputs[0], em.inputs[1]); L.new(em.outputs[0], ad.inputs[0]); L.new(tr.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], out.inputs[0]); m['cln'] = 1; m.cycles.emission_sampling = 'NONE'; m['fog'] = 1
def HZ(L=5200): clean(); fog(L, '#b9cbdb', .9)
def day(**k): d = dict(rot=200, k=1.0, sun=(44, 150), e=4.6); d.update(k); hdri('day', **d)
def puffs(): C.scene['fc'] = 1
V3 = lambda *a: np.array(a, float)
CUR = ['']; ZOOM = dict(s03=.9, s04=.78, s05=.90, s06=.90, s09=.86, s11=.90, s13=.86, s14=.88, s15=.88, s16=.84, s17=.90, s20=.86, s23=.82, s28=.84, s29=.80, s30=.86, s32=.86, s33=.90, s34=.88, s36=.80, s38=.90, s39=.93, s43=.92, s47=.80)
def cam(ks, *a): k = ZOOM.get(CUR[0], 1); return pe.cam([(x[0], tuple(V3(*x[2])+(V3(*x[1])-V3(*x[2]))*k), *x[2:]) for x in ks], *a)
def ap(trees=1.0, **k): day(**k); field(trees)
BGP = (19, 25)
def bgplane(p=BGP, yaw=0.0, lights=.4): r = aircraft(lights=lights); r['root'].location = (*p, 0); r['root'].rotation_euler[2] = yaw; return r
BLUE = SKY_
# ------------------------------------------------------------------ 1-7: an empty pipe with a fire in it
C0 = ((-5.4,-5.0,2.75), (.55,.25,2.15))
def rig(a=CUT, big=False): R = root(); stand(R, big); return R
def s01(a, b): ap(); bgplane(); R = rig(); pipe(R); bake(R); HZ(); cam([(a, *C0), (b, (-4.7,-4.75,2.65), (.4,.1,2.15))], 25, 5.6)
def s02(a, b):   # look into the mouth: mist, then a match
    ap(); bgplane(); R = rig(); pipe(R); t = tm(1,'काडी')-.12; t2 = tm(1,'लावा')+.18; fuelspray(R, np.linspace(0, 2*PI, 6)[:-1], a+.02, b, 4, .22, -.95); [cyl('fz', (-1.05,.22*math.cos(q),.22*math.sin(q)), (-.90,.22*math.cos(q),.22*math.sin(q)), .024, metal('#d9b45a', .25), R, 14) for q in np.linspace(0, 2*PI, 6)[:-1]]; cut('fr', [(-1.03,.235),(-1.0,.235),(-1.0,.205),(-1.03,.205)], metal('#b87840', .3), R, FULL, 60); tube('fpp', [(-1.02,.0,-.22),(-1.02,0,-.7)], .02, metal('#b87840', .3), R)
    match([(a, (-2.6,-1.35,1.6)), (t, (-2.5,-1.2,1.7)), (t2, (-1.72,-.18,2.02)), (b+.2, (-1.75,-.22,2.02))], a); jet(R, -.80, 2.0, .20, .56, (a, b), 5, .9, FIRE, [(a, 0), (t2-.04, 0), (t2+.16, 1)], 3, 3.0); l = light('POINT', (-.4,0,AX), 60, '#ff9a40', .3); keys(l.data, 'energy', [(a, 0), (t2-.04, 0), (t2+.14, 90)]); HZ(); cam([(a, (-4.3,-1.75,2.65), (-1.0,0,2.12)), (b, (-3.75,-1.35,2.55), (-1.0,0,2.12))], 28, 4)
def s03(a, b): ap(); bgplane(); R = rig(); pipe(R); jet(R, 1.0, 3.6, .54, .40, (a, b), 4.2, .85, FIRE, None, 3, 4.5); jet(R, -.7, 1.7, .25, .55, (a, b), 4, .8, FIRE, None, 2, 3.0); sg('जेट इंजिन तयार?', (.2,-.2,3.42), (-4.6,-5.2,2.6), 3.0, AMBER, tm(1,'जेट')-.1); HZ(); cam([(a, (-4.3,-5.5,2.4), (.75,0,2.45)), (b, (-4.0,-5.3,2.3), (.75,0,2.5))], 24, 5.6)
def s04(a, b):   # the tiny pipe and the huge aircraft
    ap(); r = bgplane((16.5,10), .10); R = rig(); pipe(R); jet(R, 1.0, 3.4, .54, .40, (a, b), 4, .85, FIRE, None, 3, 4.5); c = (-12.5,-12.5,1.9); sg('१०० टन', (6.6,7.6,8.6), c, 6.6, RED, tm(1,'शंभर')-.1); HZ(); cam([(a, (-10.4,-10.6,1.7), (2.2,3.0,3.9)), (b, c, (3.4,3.4,4.3))], 25, 8)
def burn(R, a, b, both=True, k=4.4):
    M = jet(R, .05, 3.3, .20, .50, (a, b), k, .85, FIRE, None, 3, 3.6); e = empty('bk', (0,0,0), R, (0,0,PI)); jet(e, -.05, 3.3, .20, .50, (a, b), k, .85, FIRE, None, 3, 3.6) if both else None; return M
def s05(a, b):   # cut open: fire runs out of both mouths
    ap(); R = rig(); pipe(R, CUT); burn(R, a, b); t = tm(2,'दोन्ही')-.15; Y = glow(AMBER, 1.6)
    for s in (1, -1): arrow([(s*1.9,-.75,AX-.1),(s*2.75,-.75,AX-.1)], Y, .075, None, t+(.18 if s > 0 else 0), t+.45+(.18 if s > 0 else 0))
    c = (-1.4,-8.8,3.3); sg('गरम हवा', (0,-.3,3.50), c, 2.1, RED, tm(2,'गरम')-.1); HZ(); cam([(a, (-2.6,-7.4,3.2), (0,0,2.2)), (b, c, (0,0,2.25))], 25, 5.6)
def s06(a, b):   # two equal pushes: nothing left over
    ap(); R = rig(); pipe(R, CUT); burn(R, a, b); Y = glow(AMBER, 1.6); [arrow([(s*1.9,-.75,AX-.1),(s*2.75,-.75,AX-.1)], Y, .075) for s in (1, -1)]; c = (-.9,-8.6,3.5); sg('धक्का = ०', (0,-.4,3.62), c, 2.9, RED, tm(2,'धक्का')-.12); HZ(); cam([(a, (-1.4,-8.8,3.3), (0,0,2.25)), (b, c, (0,0,2.35))], 25, 5.6)
def s07(a, b):   # the nose wheel and a tape
    ap(); r = bgplane((0,14)); tape((-12.08,13.62,0), 1.0); c = (-14.2,10.7,1.05); sg('० इंच', (-11.86,13.2,.95), c, .98, RED, tm(2,'इंचभरही')-.1); HZ(); cam([(a, (-14.5,10.4,1.15), (-12.15,14,.85)), (b, c, (-12.1,14,.88))], 26, 4)
# ------------------------------------------------------------------ 8-12: compressor
def s08(a, b):   # one fan slides into the front mouth and pulls air
    ap(); bgplane(); R = rig(); pipe(R); t0, t1 = tm(3,'पंखा')-.35, tm(3,'बसवा')+.12; S = comp(R, 1, False); mo, sp = S[0]; k = empty('sc', (-1.40,0,0), R); mo.parent = k; mo.location = (1.50,0,0); k.scale = (1,1,1)
    keys(k, 'location', [(a, (-3.3,-.5,.55)), (t0, (-3.0,-.3,.35)), (t1-.1, (-1.62,0,0)), (t1, (-1.56,0,0))]); turn(sp, a, b, ramp((a,.1),(t1,.1),(t1+.8,1.3))); [cyl('sp', (-1.52,.05*math.cos(q),.05*math.sin(q)), (-1.52,.60*math.cos(q),.60*math.sin(q)), .02, DARK(), R, 12) for q in np.linspace(.4, 2*PI+.4, 4)[:-1]]
    if True: wind(ann(34, .1, 1.05, -4.0, 3, jx=.5)+[0,0,AX], lambda p: (3.2, -.55*p[1]*1.35, -.55*(p[2]-AX)*1.35), tm(3,'जो')-.1, b, .55, .013, .62, COLD(2.0)); HZ(); cam([(a, (-5.9,-2.6,2.7), (-1.3,0,2.12)), (b, (-5.5,-2.2,2.6), (-1.1,0,2.12))], 26, 5.6)
def balls(R, P, t0, t1, r=.02, m=None):
    """P(i, t) -> position, scale of ball i"""
    V, Fc = ico(2); O = []; me = None
    for i in range(P[0]):
        o = merged('air', V, Fc, TRS([(0,0,0)], [[r,r,r]]), m or COLD(1.3,.95), R) if me is None else link(D().objects.new('air', me), R); me = o.data; o['nobake'] = 1; o.visible_shadow = False
        for t in np.arange(t0-.05, t1+.1, 1/30): p, s = P[1](i, t); o.location = p; o.scale = (s,)*3; o.keyframe_insert('location', frame=F(t)); o.keyframe_insert('scale', frame=F(t))
        linear(o)
def flow(n, t0, life, press=1.0, x0=-2.6, x1=1.7, seed=4, a=(60,300)):
    """air balls that follow the shrinking channel; speed falls and they crowd together as the pressure rises"""
    q = np.random.default_rng(seed); g = np.radians(q.uniform(*a, n)); f = q.uniform(.12, .88, n); ph = np.arange(n)/n+q.uniform(0, .02, n); XS = np.linspace(0, 1, 60); d = np.interp(XS, [0,.2,.62,1], [1, 1, 1-.62*press, 1-.62*press]); C_ = np.concatenate([[0], np.cumsum((d[1:]+d[:-1])/2)]); C_ /= C_[-1]
    def P(i, t): u = (ph[i]+(t-t0)/life) % 1; x = x0+(x1-x0)*float(np.interp(u, XS, C_)); r0, r1 = (Rh(x)+.03, Ri(x)-.03) if -1.78 < x < -.05 else (.37,.49) if x >= -.05 and x1 < 1 else (.08+.12*(x+2.6)/.82, .60+.45*(-1.78-x)/.82); r = r0+(r1-r0)*f[i]; an = g[i]+(.5*max(0, x+1.5) if press else 0); k = min(1, u*12, (1-u)*12); return (x, r*math.cos(an), r*math.sin(an)), max(.001, k)
    return n, P
def s09(a, b):   # one fan: the air stays thin
    ap(); R = rig(); pipe(R, CUT); mo, sp = comp(R, 1, False)[0]; mo.location = (.0,0,0); mo.scale = (1,1.10,1.10); turn(sp, a, b, .55); balls(R, flow(60, a, 2.2, .0, -2.6, 2.4), a, b, .030); c = (-3.0,-5.6,3.3); gauge([(a, .06), (a+.7, .06), (tm(3,'दाबली')+.1, .16), (b, .15)], 'दाब', 1.15, (.15,-.5,3.62), yaw_to((.15,-.5,3.62), c), t=a+.15); HZ(); cam([(a, (-3.5,-5.4,3.2), (-.1,0,2.35)), (b, c, (0,0,2.40))], 25, 5.6)
def s10(a, b):   # smaller and smaller wheels, one behind the other
    ap(); R = rig(); case(R); S = comp(R); T = np.linspace(tm(3,'एकामागोमाग')-.25, tm(3,'पंखे',0) if False else tm(3,'अनेक')+.35, 6)
    for i, (mo, sp) in enumerate(S):
        turn(sp, a, b, .32, i*.13)
        if i: t = T[i-1]; keys(mo, 'location', [(a, (-.2,-1.5-.2*i,2.4)), (t-.02, (-.1,-1.0,1.9)), (t+.24, (0,-.05,.10)), (t+.32, (0,0,0))]); vis(mo, [(a-1, False), (t-.02, True)]) if i else None
    HZ(); cam([(a, (-4.4,-3.9,3.7), (-.85,0,2.25)), (b, (-3.5,-4.1,3.8), (-.75,0,2.2))], 25, 5.6)
def eng(R, a, b, rps=.45, cb=True, tb=True, sh=True, nz=False, vanes=True, psi=0.0):
    case(R); S = comp(R, 7, vanes); [turn(sp, a, b, rps, i*.13+psi) for i, (mo, sp) in enumerate(S)]; E = dict(S=S)
    if sh: E['sh'] = shaft(R); turn(E['sh'], a, b, rps, psi)
    if cb: E['cb'], E['A'] = comb(R)
    if tb: tvanes(R); E['T'] = turb(R); turn(E['T'][1], a, b, rps, psi)
    if nz: E['nz'] = nozzle(R)
    return E
def hotair(R, a, b, on=None, nz=False, k=3.0, fire=True, A=None, n=26):
    """fire in the burner and hot streaks through the turbine and out of the back"""
    if fire: flames(R, np.radians(np.linspace(CUT[0]+10, CUT[1]-10, 14)) if A is None else A, (a, b), on)
    if not nz: jet(R, 1.30, 2.4, .50, .46, (a, b), k, .60, HOT, on, 3, 4.6)
    else: jet(R, 1.95, 3.2, .36, .30, (a, b), k*1.25, .75, HOT, on, 3, 7.0)
    q = np.random.default_rng(8)
    for i in range(n):
        g = math.radians(q.uniform(110, 225)); f = q.uniform(.2, .85); P = [(x, (Rh(x)+(Ri(x)-Rh(x))*f)*math.cos(g+tw), (Rh(x)+(Ri(x)-Rh(x))*f)*math.sin(g+tw)) for x, tw in ((.25,0),(.70,0),(.82,.10),(.95,-.05),(1.18,.02),(1.40,0))]+[(2.6 if nz else 2.2, (.30 if nz else .45)*math.cos(g), (.30 if nz else .45)*math.sin(g))]; path(P, HOTA(2.6), R, a+q.uniform(-1, 0), b, .009, .14, 2, .75, i)
def s11(a, b):   # squeezed air
    ap(); R = rig(); eng(R, a, b, .5, tb=False, sh=False, cb=False); balls(R, flow(190, a, 2.6, 1.0, -2.4, .5, 4, (85,235)), a, b, .021, COLD(1.5,.95)); c = (-3.1,-4.4,3.5); p = (-.15,-.6,3.42); gauge([(a, .12), (a+.4, .15), (tm(3,'वाढवतील')+.1, .93), (b, .90)], 'दाब', 1.05, p, yaw_to(p, c)); HZ(); cam([(a, (-3.6,-3.7,3.2), (-.75,0,2.35)), (b, c, (-.6,0,2.45))], 25, 5.6)
def s12(a, b): ap(); R = rig(); eng(R, a, b, .5, tb=False, sh=False, cb=False); HZ(); cam([(a, (-3.6,-2.9,3.35), (-.75,-.05,2.10)), (b, (-3.3,-2.8,3.35), (-.7,-.05,2.08))], 27, 4)
# ------------------------------------------------------------------ 13-15: who turns them?
def s13(a, b): ap(); R = rig(); f = ramp((a,.35),(tm(4,'फिरवणार')-.4,.30),(tm(4,'फिरवणार')+.3,0)); case(R); [turn(sp, a, b, f, i*.13) for i, (mo, sp) in enumerate(comp(R))]; c = (-3.6,-4.6,3.3); sg('कोण फिरवणार?', (-.3,-.3,3.52), c, 2.9, RED, tm(4,'फिरवणार')-.15); HZ(); cam([(a, (-3.9,-4.0,3.3), (-.6,0,2.2)), (b, c, (-.4,0,2.45))], 25, 5.6)
def loadplane(a, b, drop=True):
    ap(); r = bgplane((6,24)); g = r['g']; t0, t1 = tm(4,'वेगळी')-.1, tm(4,'दुसरं')-.1; B = battery(g); e = empty('e2', (0,0,0), g); n = empty('e2n', (0,0,0), e); revolve('nac2', [(.86,.02),(.92,-.06),(1.03,.02),(1.14,.45),(1.17,1.2),(1.10,2.3),(.93,3.2),(.84,3.1),(.86,2.0),(.84,.9),(.86,.02)], coat('#e8b02c', .25, .7), n, 56, rot=(0,0,-PI/2), angle=60); revolve('co2', [(.62,2.6),(.60,3.6),(.40,4.32),(.001,3.3)], DARK(), n, 40, rot=(0,0,-PI/2)); revolve('dk2', [(.86,.5),(.001,.4)], DARK(), n, 40, rot=(0,0,-PI/2)); stage('fb2', .38, .2, .85, 18, .2, metal('#59636f', .24), n, 24, 58, .06, .06); [box('sad', (.3,2.0,.5), (x,0,-1.15), coat('#39434d', .4), n, .04) for x in (.9, 2.4)]
    zb, ze = 1.92, 3.20
    if drop: keys(B, 'location', [(t0-.1, (12.0,0,24)), (t0+.42, (12.0,0,zb-.06)), (t0+.52, (12.0,0,zb+.05)), (t0+.62, (12.0,0,zb))]); keys(e, 'location', [(t1-.1, (17.2,0,26)), (t1+.42, (17.2,0,ze-.06)), (t1+.52, (17.2,0,ze+.05)), (t1+.62, (17.2,0,ze))])
    else: B.location = (12.0,0,zb); e.location = (17.2,0,ze)
    return r, t0, t1
def s14(a, b): r, t0, t1 = loadplane(a, b); g = r['g']; z = 3.55; keys(g, 'location', [(a, (-17.6,0,z)), (t0+.42, (-17.6,0,z)), (t0+.50, (-17.6,0,z-.16)), (t0+.75, (-17.6,0,z-.08)), (t1+.42, (-17.6,0,z-.08)), (t1+.50, (-17.6,0,z-.26)), (t1+.75, (-17.6,0,z-.16))]); c = (-13.5,1.8,3.6); sg('दुसरं इंजिन', (3.9,20,11.3), c, 5.6, AMBER, t1+.45); HZ(); cam([(a, (-13.0,3.0,3.4), (.5,23,4.6)), (b, c, (1.0,23,5.4))], 25, 8)
def s15(a, b):   # too heavy: it sinks on its wheels
    r, *_ = loadplane(a, b, False); g = r['g']; t = tm(4,'वजनानेच')-.1; keys(g, 'location', [(a, (-17.6,0,3.39)), (t, (-17.6,0,3.39)), (t+.16, (-17.6,0,2.95)), (t+.34, (-17.6,0,3.08)), (t+.5, (-17.6,0,3.0))]); keys(g, 'rotation_euler', [(a, (0,0,0)), (t, (0,0,0)), (t+.25, (0,-.045,0)), (b, (0,-.045,0))]); [dust((6+.2*i,20.2+s*3.8*0,.05), t+.12, 1.3, 5, '#c9b89e', 1.4, 5+i, .35, .3) for i, s in enumerate((-1, 1))]; puffs(); c = (-12.6,3.4,2.5); sg('खूप जड!', (-1.6,19,9.6), c, 6.2, RED, t+.05); HZ(); cam([(a, (-12.0,3.6,2.4), (1.0,23,4.4)), (b, c, (1.0,23,4.6))], 25, 8)
# ------------------------------------------------------------------ 16-18: burner
def s16(a, b):
    ap(); R = rig(); E = eng(R, a, b, .5, tb=False, sh=False); balls(R, flow(90, a, 2.4, 1.0, -1.2, .62, 4, (95,215)), a, b, .015, COLD(1.5,.95)); fuelspray(R, [q for q in E['A'] if math.radians(100) < q % (2*PI) or q > 0][0:8] if False else [q for q in E['A'] if -.6 < math.cos(q-2.5)], tm(5,'इंधन')-.35, b+.2); HZ(); cam([(a, (-1.9,-2.7,3.7), (.05,-.2,2.35)), (b, (-1.15,-2.15,3.45), (.18,-.2,2.35))], 28, 4)
def s17(a, b):
    ap(); R = rig(); E = eng(R, a, b, .5, tb=False, sh=False); t = tm(5,'आग')-.02; A = [q for q in E['A'] if -.6 < math.cos(q-2.5)]; fuelspray(R, A, a-.2, t+.1); hotair(R, a, b, [(a-.1, 0), (t, 0), (t+.14, 1)], A=E['A'], n=0); l = light('POINT', (.35,-.3,AX+.3), 20, '#ff9a40', .2); keys(l.data, 'energy', [(a, 0), (t, 0), (t+.12, 26)]); HZ(); cam([(a, (-1.15,-2.15,3.45), (.18,-.2,2.35)), (b, (-1.05,-2.2,3.45), (.22,-.2,2.33))], 28, 4)
def s18(a, b): ap(); R = rig(); E = eng(R, a, b, .5, tb=False, sh=False); hotair(R, a, b, A=E['A'], n=0); HZ(); cam([(a, (-1.5,-3.0,3.45), (.25,-.1,2.02)), (b, (-1.3,-2.8,3.40), (.28,-.1,2.02))], 28, 4)
# ------------------------------------------------------------------ 19-24: turbine and shaft
def s19(a, b):   # the wheel drops into the hot stream
    ap(); R = rig(); case(R); S = comp(R); f = .06; [turn(sp, a, b, .06, i*.13) for i, (mo, sp) in enumerate(S)]; c_, A = comb(R); mo, sp = turb(R); tvanes(R); t = tm(5,'पंख्याचं')-.05; t1 = tm(5,'ठेवा')+.05; keys(mo, 'location', [(a, (.85,-1.3,1.65)), (t-.35, (.75,-1.1,1.45)), (t1-.12, (.02,-.04,.08)), (t1, (0,0,0))]); turn(sp, a, b, ramp((a,.10),(t1,.10),(t1+.4,.6))); hotair(R, a, b, A=A, n=22); HZ(); cam([(a, (3.9,-4.3,3.5), (.7,0,2.25)), (t, (3.6,-4.3,3.7), (.8,-.1,2.55)), (b, (3.0,-3.6,3.5), (.85,0,2.25))], 25, 5.6)
def s20(a, b):   # the shaft slides through and joins both
    ap(); R = rig(); case(R); t0, t1 = tm(5,'दांड्याने')-.35, tm(5,'जोडा')-.1; f = ramp((a,0),(t1,0),(t1+.4,.45)); S = comp(R); [turn(sp, a, b, f, i*.13) for i, (mo, sp) in enumerate(S)]; comb(R); tvanes(R); mo, sp = turb(R); turn(sp, a, b, f); h = shaft(R); keys(h, 'location', [(a, (3.0,0,0)), (t0, (2.7,0,0)), (t1-.1, (.05,0,0)), (t1, (0,0,0))]); turn(h, a, b, f); HZ(); cam([(a, (3.3,-4.9,3.9), (.7,0,2.2)), (b, (.4,-5.6,4.1), (-.15,0,2.15))], 25, 5.6)
def s21(a, b): ap(); R = rig(); E = eng(R, a, b, .6); hotair(R, a, b, A=E['A'], n=34); HZ(); cam([(a, (2.7,-2.4,3.35), (.75,-.05,2.22)), (b, (2.3,-2.6,3.35), (.75,-.05,2.25))], 28, 4)
def s22(a, b): ap(); R = rig(); E = eng(R, a, b, .6); hotair(R, a, b, A=E['A'], n=12); HZ(); cam([(a, (2.0,-3.0,3.6), (.8,-.05,2.2)), (b, (-2.2,-3.5,3.7), (-.7,-.05,2.2))], 26, 4)
def s23(a, b):   # the loop that feeds itself
    ap(); R = rig(); E = eng(R, a, b, .6); hotair(R, a, b, A=E['A'], n=14); c = (-1.2,-7.4,3.9); Y, B_ = glow(AMBER, 1.6), glow(SKY_, 1.4); q = lambda x0, x1, h: [(x0+(x1-x0)*u, -1.3, AX+(.95 if h > 0 else -.95)+h*math.sin(PI*u)) for u in np.linspace(0, 1, 24)]
    arrow(q(-.9,.95,.55), B_, .06, None, a+.1, a+.6); arrow(q(.95,-.9,-.42), Y, .06, None, a+.7, a+1.2); HZ(); cam([(a, (-1.6,-7.0,3.7), (0,0,2.2)), (b, c, (0,0,2.2))], 25, 5.6)
def s24(a, b): ap(); R = rig(); E = eng(R, a, b, .6); hotair(R, a, b, A=E['A'], n=26, k=2.2); HZ(); cam([(a, (3.0,-2.9,3.3), (.85,-.05,2.02)), (b, (2.8,-2.7,3.25), (.88,-.05,2.02))], 28, 4)
# ------------------------------------------------------------------ 25-28: too hot
def s25(a, b): ap(); R = rig(); E = eng(R, a, b, .12); hotair(R, a, b, A=E['A'], n=20); HZ(); cam([(a, (2.2,-1.9,3.05), (.85,-.10,2.28)), (b, (1.9,-1.55,2.95), (.88,-.15,2.32))], 30, 2.8)
def s26(a, b): ap(); R = rig(); E = eng(R, a, b, .5); hotair(R, a, b, A=E['A'], n=26, k=3.6); c = (2.0,-4.3,3.5); sg('सुमारे १५००°', (.78,-.5,3.42), c, 2.1, RED, tm(6,'पंधराशे')-.1); HZ(); cam([(a, (2.5,-3.9,3.3), (.7,0,2.35)), (b, c, (.6,0,2.45))], 26, 4)
def molten(): return pmat(('molt',), lambda: quiet((lambda n: (n.p(Base_Color=srgb('#ff8a20'), Roughness=.25, Emission_Color=n.mix(n.ramp(n.noise(5, 4, .6, n.coord()), .35, .65), srgb('#ff5a0c'), srgb('#ffc24a')), Emission_Strength=3.2), n.m)[1])(N('molt'))))
def s27(a, b):   # a steel bar melts away
    ap(); e = empty('bar', (0,0,0)); K = DARK(); box('tr', (1.7,.9,.10), (0,0,.95), K, e, .03); [box('trs', (1.7,.05,.14), (0,s*.43,1.03), K, e, .015) for s in (1, -1)]; [box('trs', (.05,.9,.14), (s*.83,0,1.03), K, e, .015) for s in (1, -1)]; [cyl('lg', (x,y,0), (x,y,.92), .045, K, e, 14) for x in (-.7,.7) for y in (-.35,.35)]; box('ml', (1.6,.80,.03), (0,0,1.04), molten(), e, .01); [cyl('hk', (x,0,2.62), (x,0,7), .03, K, e, 14) for x in (-.62,.62)]
    n = 60; X = np.linspace(-.85, .85, n); g = lambda k: [(x, -k*.52*math.exp(-(x/.26)**2), .125*(1-.80*k*math.exp(-((abs(x)-.20)/.11)**2)-.15*k*math.exp(-(x/.3)**2))) for x in X]
    def ms(k): V = []; [V.extend([(x, r*math.cos(q), dz+r*math.sin(q)) for q in np.linspace(0, 2*PI, 21)[:-1]]) for x, dz, r in g(k)]; return V
    Fc = [(i*20+j, i*20+(j+1) % 20, (i+1)*20+(j+1) % 20, (i+1)*20+j) for i in range(n-1) for j in range(20)]+[tuple(range(20)), tuple(range((n-1)*20, n*20))]
    def hm(): N_ = N('hbar'); o = N_.add('TexCoord').outputs['Object']; s = N_.add('SeparateXYZ'); N_.l.new(o, s.inputs[0]); d = N_.math('ABSOLUTE', s.outputs[0]); r = N_.add('ValToRGB'); q = r.color_ramp.elements; q[0].position, q[1].position = .10, .72; q[0].color, q[1].color = srgb('#ffc04a'), (0,0,0,1); w = q.new(.32); w.color = srgb('#f04a10'); w = q.new(.52); w.color = srgb('#5a0c04'); N_.set(r.inputs[0], d); N_.p(Base_Color=srgb('#8d9298'), Metallic=.9, Roughness=.35, Emission_Color=r.outputs[0], Emission_Strength=3.4); return quiet(N_.m)
    o = mesh('bar', ms(0), Fc, hm(), None, True, angle=70); o.location = (0,0,2.55); o.shape_key_add(name='b'); k = o.shape_key_add(name='m'); [setattr(k.data[i], 'co', v) for i, v in enumerate(ms(1))]
    for t, v in ((a-.1, .25), (b+.1, 1.0)): k.value = v; k.keyframe_insert('value', frame=F(t))
    V, Fd = ico(2); q = np.random.default_rng(3)
    for i in range(9):
        d = merged('dr', V, Fd, TRS([(0,0,0)], [[.034,.034,.055]]), molten()); d.visible_shadow = False; x = q.uniform(-.10, .10); t = a-.2+i*.18
        for u in np.linspace(0, 1, 7): d.location = (x, q.uniform(-.0, .0), 2.30-.12*i/9-.5*9.8*(u*.46)**2); d.keyframe_insert('location', frame=F(t+u*.46))
        vis(d, [(t-9, False), (t, True), (t+.47, False)])
    light('POINT', (0,-.5,1.5), 25, '#ff8a30', .3); HZ(); cam([(a, (-1.6,-4.0,2.6), (0,0,1.95)), (b, (-1.3,-3.7,2.5), (0,0,1.92))], 27, 4)
def plinth(): e = empty('pl', (0,0,0)); box('p1', (1.7,1.25,.16), (0,0,.08), coat(AMBER, .35, .3), e, .03); box('p2', (1.25,.95,.10), (0,0,.20), DARK(), e, .02); [box('p3', (.17,.80,.30), (s*.47,0,.36), DARK(), e, .02) for s in (1, -1)]; bake(e)
def gasflow(a, b, n=5, off=(.10,.20), k=2.4, zs=(.25,.6,.95,1.3,1.62), seed=2, life=.9):
    q = np.random.default_rng(seed); E = empty('gf', (0,0,0))
    for z in zs:
        for s in (1, -1):
            for o in off: path(flowline(s, z+q.uniform(-.1,.1), o+q.uniform(-.02,.03)), HOTA(k), E, a+q.uniform(-1, 0), b, .013, .24, 4, life, seed)
def s28(a, b):   # it should go soft like butter
    ap(); plinth(); hm = pmat(('hotb',), lambda: quiet((lambda n: (n.p(Base_Color=srgb('#b98a62'), Metallic=.85, Roughness=.34, Coat_Weight=.3, Emission_Color=n.mix(n.ramp(n.noise(2.2, 4, .6, n.coord()), .35, .7), srgb('#e8420c'), srgb('#ffa030')), Emission_Strength=.24), n.m)[1])(N('hotb')))); e, HP = tblade(None, m=hm); t0, t1 = tm(6,'लोण्यासारखी')-.5, b+.05; o = next(x for x in e.children if x.name.startswith('tbs')); cap = next(x for x in e.children if x.name.startswith('tcap')); H_ = 1.75
    def droop(p, k): x, y, z = p; s = z/H_; w = 1+k*.55*math.exp(-(s/.22)**2)+k*.10*math.sin(s*9+x*5); th = k*1.55*s**1.7; r = z*(1-.34*k*s); return (x*w+k*1.02*s**2.0*(1-.18*k), y*w-k*.38*s**2+k*.03*math.sin(s*14), max(.0, r*math.cos(th*.62)-.30*k*s*s))
    for m_ in (o, cap):
        co = [tuple(v.co) for v in m_.data.vertices]; m_.shape_key_add(name='b')
        for j, k in enumerate((.35, .7, 1.0)): sk = m_.shape_key_add(name='k%d' % j); [setattr(sk.data[i], 'co', droop(c, k)) for i, c in enumerate(co)]
        T = np.linspace(t0, t1, 4)
        for j in range(3):
            for i, t in enumerate(T): sk = m_.data.shape_keys.key_blocks['k%d' % j]; sk.value = 1.0 if i == j+1 else 0.0; sk.keyframe_insert('value', frame=F(t))
        [[setattr(p, 'interpolation', 'LINEAR') for p in fc.keyframe_points] for fc in fcurves(m_.data.shape_keys)]
    V = [(0,0,0)]+[((.62+.10*math.sin(3*q+1)+.06*math.sin(7*q))*math.cos(q), (.46+.07*math.sin(4*q))*math.sin(q), 0) for q in np.linspace(0, 2*PI, 61)[:-1]]; pd = revolve('pud', [(.001,.03),(.50,.028),(.62,.018),(.66,0),(.001,0)], hm, None, 48, (0,0,.625), axis='Z'); keys(pd, 'scale', [(a, (.01,.01,.01)), (t0+.3, (.5,.5,.6)), (t1, (1.15,.92,1.6))]); gasflow(a, b, k=2.2); c = (-2.6,-5.6,2.3); sg('लोण्यासारखी!', (0,-.2,2.92), c, 2.3, RED, tm(6,'लोण्यासारखी')-.1); HZ(); cam([(a, (-2.4,-4.5,2.3), (.1,0,1.45)), (b, c, (.25,0,1.62))], 27, 4)
# ------------------------------------------------------------------ 29-34: cooling
def s29(a, b): ap(); plinth(); t = tm(7,'आतून')-.15; tblade(None, hollow=(t, t+.75)); c = (-1.75,-2.9,4.25); HZ(); cam([(a, (-2.5,-4.6,3.0), (0,0,1.5)), (t+.1, (-1.9,-3.1,4.1), (0,0,1.75)), (b, c, (0,0,1.80))], 28, 4)
def s30(a, b): ap(); plinth(); t = tm(7,'बारीक')-.2; tblade(None, hollow=True, holes=[t, t+.22, t+.22, t+.40, t+.40, t+.58, t+.58]); HZ(); cam([(a, (-2.3,-3.1,3.1), (0,0,1.60)), (b, (-2.5,-2.4,2.6), (0,0,1.52))], 28, 4)
def coolpath(q, end=1): c, s = math.cos(q), math.sin(q); P = [(-.62,.44),(-.38,.44),(-.24,.33),(-.12,.25),(.10,.24),(.62,.24),(.80,.25),(.87,.33),(.90,.44),(.90,.52)]; return [(x, r*c, r*s) for x, r in P]
def s31(a, b):   # a little cold air is led past the fire to the wheel
    ap(); R = rig(); E = eng(R, a, b, .4); flames(R, E['A'], (a, b), None, 3.0); [path(coolpath(math.radians(q)), COLD(2.8,.95), R, a+i*.07, b, .017, .20, 9, 1.35, i) for i, q in enumerate((108, 128, 148, 168, 188, 206))]; c = (-.3,-3.3,3.85); sg('थंड हवा', (.05,-.45,3.32), c, 1.35, SKY_, tm(7,'थोडी')-.15); HZ(); cam([(a, (-1.5,-3.2,3.8), (-.1,-.05,2.36)), (b, c, (.25,-.05,2.36))], 27, 4)
def tw(x, y, q): return x*math.cos(q)-y*math.sin(q), x*math.sin(q)+y*math.cos(q)
def s32(a, b):   # x-ray: cold air rises from the root through the hollow blade
    ap(); plinth(); tblade(None, hollow=True, holes=True, m=seeth('#ffa860', .20, .66, 1.0), ghost=True); E = empty('in', (0,0,0))
    for (x, y) in ((-.27,-.02), (-.02,.02), (.20,-.03)): [path([(x*.5-.9+dx, y-.5, .30), (x*.5-.3+dx, y-.2, .34), (*tw(x+dx, y+dy, .28), .62), (*tw(x+dx, y+dy, .14), 1.5), (x+dx, y+dy, 2.34)], COLD(3.2,.95), E, a+dx*9, b, .020, .20, 7, 1.0, 1) for dx, dy in ((-.03,.01),(.03,-.015))]
    HZ(); cam([(a, (-2.5,-3.6,3.3), (0,0,1.40)), (b, (-2.2,-3.5,3.4), (0,0,1.42))], 27, 4)
def film(HP, a, b, on=None, k=2.4, n=2):
    E = empty('fm', (0,0,0)); q = np.random.default_rng(5)
    for r, p, d in HP:
        z = p[2]; side = 1 if r % 2 else -1; u0 = (0, .07, .07, .30, .30, .58, .58)[r]
        for s in ((1, -1) if r == 0 else (side,)): P = flowline(s, z, .022, lead=0, trail=.35, u0=u0+.001); path([tuple(np.array([p[0], p[1], z+.62]))]+P, COLD(k,.9), E, a+q.uniform(-1, 0), b, .0075, .11, n, .62, 1)
    return E
def skin(a, b, on=None):
    m = seeth(); Z = np.linspace(0, 1.75, 12); V = [(*p, z+.62) for z in Z for p in sect(z/1.75, .055)]; o = mesh('skn', V, [(i*K_+j, i*K_+(j+1) % K_, (i+1)*K_+(j+1) % K_, (i+1)*K_+j) for i in range(11) for j in range(K_)], m, None, True, angle=80); o.visible_shadow = False
    if on: gas_on(m, on)
def s33(a, b):   # out of the holes, round the blade: a cold shield
    ap(); plinth(); e, HP = tblade(None, hollow=True, holes=True); t = tm(7,'थंड',1)-.1; film(HP, a, b); skin(a, b, [(a, 0), (t, 0), (t+.6, 1)]); gasflow(a, b, off=(.17,.28), k=2.6); c = (-3.3,-4.2,2.7); sg('कवच', (0,-.2,2.98), (-3.3,-4.2,2.7), 1.35, SKY_, tm(7,'संरक्षक')-.05); HZ(); cam([(a, (-2.3,-2.5,2.6), (0,0,1.50)), (t, (-2.7,-3.4,2.6), (0,0,1.55)), (b, c, (.05,0,1.72))], 27, 4)
def s34(a, b): ap(); plinth(); e, HP = tblade(None, hollow=True, holes=True); film(HP, a, b); skin(a, b); gasflow(a, b, off=(.17,.28), k=2.6); HZ(); cam([(a, (-2.6,-3.4,2.8), (0,0,1.32)), (b, (-2.3,-3.5,2.8), (0,0,1.32))], 27, 4)
# ------------------------------------------------------------------ 35-38: nozzle
def s35(a, b):   # the mouth narrows, the jet shoots out
    ap(); R = rig(); E = eng(R, a, b, .5); t = tm(8,'निमुळतं')-.1; nz = nozzle(R, r1=.60); o = next(x for x in nz.children if x.name.startswith('nz') and not x.name.startswith('nzc')); B = nozzle(R, r1=.40, plug=False)
    P = [x for x in nz.children if x.name.startswith('nz')]; Q_ = [x for x in B.children]
    for p, q in zip(P, Q_): p.shape_key_add(name='b'); k = p.shape_key_add(name='n'); [setattr(k.data[i], 'co', v.co) for i, v in enumerate(q.data.vertices)]; [(setattr(k, 'value', v), k.keyframe_insert('value', frame=F(tt))) for tt, v in ((a, 0), (t, 0), (t+.75, 1))]
    [D().objects.remove(x, do_unlink=True) for x in Q_]; flames(R, E['A'], (a, b)); t2 = tm(8,'अजून')-.1; jet(R, 1.95, 1.7, .52, .50, (a, b), 2.6, .55, HOT, [(a, 1), (t, 1), (t2, 0)], 3, 3.6); jet(R, 1.95, 4.2, .37, .30, (a, b), 4.4, .85, HOT, [(a, 0), (t+.2, 0), (t2+.35, 1)], 3, 8.0); arrow([(2.35,-.95,AX+.05),(4.0,-.95,AX+.05)], glow(AMBER, 1.6), .08, None, t2+.1, t2+.7); HZ(); cam([(a, (4.4,-3.6,3.0), (1.5,0,2.15)), (t+.6, (4.9,-4.2,3.1), (1.8,0,2.2)), (b, (5.6,-5.4,3.2), (2.2,0,2.25))], 25, 5.6)
def s36(a, b):   # take-off
    ap(); r = aircraft(); t = b-a; keys(r['root'], 'location', [(a-.2, (34,RY,.0)), (a+.15, (16,RY,.3)), (b+.2, (-46,RY,15))]); linear(r['root']); r['root'].rotation_euler = (0,.19,0); keys(r['root'], 'rotation_euler', [(a-.2, (0,.12,0)), (a+.4, (0,.21,0)), (b+.2, (0,.23,0))]); [spin(r, a, b, 5)]
    for s in (1, -1): e = empty('jn', (-17.6+16.2,s*5.75,1.53), r['root']); jet(e, .3, 7, .5, .7, (a, b), 1.2, .22, HOT, None, 2, 8)
    HZ(); cam([(a, (-22,17,2.2), (14,RY,5.5)), (b, (-22,17,2.4), (-36,RY,14))], 24, 8)
def s37(a, b):   # the thin hot jet drinks fuel
    ap(); R = rig(); E = eng(R, a, b, .5, nz=True); hotair(R, a, b, A=E['A'], nz=True, n=10, k=3.4); c = (4.6,-5.6,3.3); p = (.35,-.7,3.72); gauge([(a, .95), (tm(8,'प्रचंड')-.2, .88), (tm(8,'पिते')+.15, .10), (b, .08)], 'इंधन', 1.35, p, yaw_to(p, c), RED, marks=('रिकामं', 'भरलं'), zones=((0,.25,'#ff6154'), (.25,.6,'#ffb21a'), (.6,1,'#5df09a')), t=a+.1); HZ(); cam([(a, (4.9,-5.2,3.1), (1.3,0,2.35)), (b, c, (1.1,0,2.45))], 25, 5.6)
def waves(R, x0, t0, t1, col=RED, r0=.45, r1=2.6, n=5, every=.32, life=1.0, op=.8, v=1.8):
    for i in range(int((t1-t0)/every)+1):
        t = t0+i*every; m = N('gas'); m.n.remove(m.b); vl = m.add('Value'); em = m.add('Emission'); m.set(em.inputs[0], srgb(col)); m.set(em.inputs[1], m.math('MULTIPLY', vl.outputs[0], 1.6)); tr = m.add('BsdfTransparent'); m.l.new(m.math('SUBTRACT', 1.0, vl.outputs[0]), tr.inputs[0]); ad = m.add('AddShader'); m.l.new(em.outputs[0], ad.inputs[0]); m.l.new(tr.outputs[0], ad.inputs[1]); m.l.new(ad.outputs[0], m.out.inputs[0]); m.m['cln'] = 1; m.m['fog'] = 1; quiet(m.m)
        o = revolve('wv', [(.965,-.02),(1.0,-.05),(1.035,-.02),(1.0,.03),(.965,-.02)], m.m, R, 72, rot=(0,0,-PI/2)); o['nobake'] = 1; o.visible_shadow = False
        for u in (0, 1): s = r0+(r1-r0)*u; o.location = (x0+v*u,0,0); o.scale = (s,s,s); o.keyframe_insert('location', frame=F(t+u*life)); o.keyframe_insert('scale', frame=F(t+u*life))
        for u, k in ((0, 0), (.12, op), (.6, op*.6), (1, 0)): vl.outputs[0].default_value = k; vl.outputs[0].keyframe_insert('default_value', frame=F(t+u*life))
        linear(o); vis(o, [(t-20, False), (t, True), (t+life, False)])
def s38(a, b): ap(); R = rig(); E = eng(R, a, b, .5, nz=True); hotair(R, a, b, A=E['A'], nz=True, n=8, k=3.4); waves(R, 2.1, a-.7, b+.2); c = (5.4,-6.2,3.2); sg('अफाट आवाज', (1.15,-.6,3.86), c, 2.6, RED, tm(8,'अफाट')-.1); HZ(); cam([(a, (5.1,-5.8,3.1), (1.5,0,2.45)), (b, c, (1.6,0,2.5))], 25, 5.6)
# ------------------------------------------------------------------ 39-45: turbofan
def bigrig(a, b, rps=.4, nac=CUT, fanrps=None, og=True):
    R = root(); stand(R, True); E = eng(R, a, b, rps, nz=True); mo, sp = fan(R); turn(sp, a, b, fanrps or rps); E['F'] = (mo, sp); shaft(R, -2.10, -1.5, .062); E['N'] = nacelle(R, nac) if nac else None; ogv(R, nac) if og and nac else None; return R, E
def s39(a, b):   # a giant fan on the same shaft, right at the front
    ap(); R = root(); stand(R, True); t0, t1 = tm(9,'महाकाय')-.3, tm(9,'जोडा')+.05; f = ramp((a,.0),(t1,.0),(t1+.4,.3)); case(R); [turn(sp, a, b, f, i*.13) for i, (mo, sp) in enumerate(comp(R))]; comb(R); tvanes(R); mo, sp = turb(R); turn(sp, a, b, f); nozzle(R); h = shaft(R, -2.30, 1.06); turn(h, a, b, f); mo, sp = fan(R); turn(sp, a, b, f); keys(mo, 'location', [(a, (-2.6,-1.2,3.2)), (t0, (-2.2,-.9,2.5)), (t1-.12, (-.06,0,.02)), (t1, (0,0,0))]); HZ(); cam([(a, (-4.6,-5.2,3.1), (-.9,0,2.2)), (t0, (-6.3,-6.6,3.2), (-1.2,0,2.6)), (b, (-6.9,-5.4,2.9), (-1.2,0,2.25))], 25, 5.6)
def s40(a, b):   # the cover slides on
    ap(); R, E = bigrig(a, b, .3); t = tm(9,'कव्हर')-.35; keys(E['N'], 'location', [(a, (-3.4,0,0)), (t, (-3.0,0,0)), (t+.62, (.03,0,0)), (t+.72, (0,0,0))]); HZ(); cam([(a, (-7.6,-6.8,3.3), (-1.7,0,2.3)), (b, (-6.6,-6.9,3.5), (-1.2,0,2.25))], 25, 5.6)
def bypass(R, a, b, n=46, k=2.4, t0=None, ang=(95,235), life=1.0, w=.014):
    q = np.random.default_rng(6)
    for i in range(n): g = math.radians(q.uniform(*ang)); r = q.uniform(.86, 1.36); path([(-4.1, r*1.12*math.cos(g), r*1.12*math.sin(g)), (-3.1, r*math.cos(g), r*math.sin(g)), (-2.3, r*math.cos(g), r*math.sin(g)), (-1.2, r*math.cos(g+.12), r*math.sin(g+.12)), (0, r*.97*math.cos(g+.12), r*.97*math.sin(g+.12)), (2.9, r*.90*math.cos(g+.12), r*.90*math.sin(g+.12))], COLD(k,.9), R, (t0 or a)+q.uniform(-1, 0)*(t0 is None)+q.uniform(0,.3), b, w, .26, 3, life, i)
def s41(a, b): ap(); R, E = bigrig(a, b, .5); wind(ann(60, .2, 1.75, -5.4, 3, jx=.6)+[0,0,AX], lambda p: (3.4, -.30*p[1], -.30*(p[2]-AX)), a, b, .7, .016, .72, COLD(2.2)); flames(R, E['A'], (a, b), None, 4); t = tm(9,'आतल्या')-.3; bypass(R, a, b, 34); HZ(); cam([(a, (-8.0,-4.4,3.2), (-2.0,0,2.2)), (t, (-6.6,-5.6,3.7), (-1.5,0,2.2)), (b, (-5.4,-5.9,4.0), (-1.1,0,2.2))], 25, 5.6)
def s42(a, b): ap(); R, E = bigrig(a, b, .5); flames(R, E['A'], (a, b), None, 4); jet(R, 1.95, 2.2, .36, .30, (a, b), 2.6, .6, HOT, None, 3, 5); bypass(R, a, b, 60, 2.8); HZ(); cam([(a, (-3.6,-6.2,4.2), (-.7,0,2.25)), (b, (-1.8,-6.6,4.2), (-.2,0,2.25))], 25, 5.6)
def s43(a, b):   # 80 / 20
    ap(); R, E = bigrig(a, b, .45); flames(R, E['A'], (a, b), None, 4); jet(R, 1.95, 2.0, .36, .30, (a, b), 2.6, .6, HOT, None, 3, 5); bypass(R, a, b, 34, 2.0); c = (4.4,-8.2,4.4); t0, t1 = tm(9,'ऐंशी')-.15, tm(9,'आगीतून',1)-.1 if False else tm(9,'नाही')-.35; Bl = glow('#4fb8ff', 1.5)
    [arrow([(.35,-1.12,AX+z),(3.3,-1.12,AX+z)], Bl, .17, None, t0, t0+.6) for z in (.62,)]; arrow([(2.0,-1.0,AX-.42),(3.1,-1.0,AX-.42)], glow('#ff7a20', 1.6), .06, None, t1, t1+.45); sg('थंड हवा ८०%', (1.2,-1.2,4.62), c, 3.3, SKY_, t0+.15); sg('आग २०%', (3.0,-1.0,1.18), c, 1.75, '#ff7a20', t1+.15); HZ(); cam([(a, (3.0,-8.0,4.5), (.4,0,2.45)), (b, c, (.75,0,2.62))], 25, 8)
def s44(a, b):   # quieter, and more fuel left
    ap(); R, E = bigrig(a, b, .45); flames(R, E['A'], (a, b), None, 4); jet(R, 1.95, 1.8, .36, .30, (a, b), 2.4, .55, HOT, None, 3, 5); bypass(R, a, b, 30, 2.0); c = (-3.4,-8.6,4.0); p1, p2 = (-1.55,-1.7,4.62), (.95,-1.7,4.62); t = tm(9,'इंधनही')-.15; gauge([(a, .92), (a+.35, .90), (a+1.1, .25)], 'आवाज', 1.55, p1, yaw_to(p1, c), SKY_, t=a+.05); gauge([(t, .10), (t+.35, .12), (t+1.0, .82)], 'इंधन', 1.55, p2, yaw_to(p2, c), GREEN, marks=('रिकामं', 'भरलं'), zones=((0,.25,'#ff6154'), (.25,.6,'#ffb21a'), (.6,1,'#5df09a')), t=t); HZ(); cam([(a, (-3.9,-8.4,3.9), (-.4,0,2.75)), (b, c, (-.3,0,2.8))], 25, 8)
def s45(a, b): ap(); bgplane((21,27)); R, E = bigrig(a, b, .45, FULL); jet(R, 1.95, 1.8, .36, .30, (a, b), 2.2, .5, HOT, None, 3, 5); HZ(); cam([(a, (-7.6,-3.7,2.7), (-1.6,0,1.92)), (b, (-7.2,-4.2,2.8), (-1.5,0,1.92))], 25, 5.6)
# ------------------------------------------------------------------ 46-49: payoff and loop
def sky_(a, b, v, z=0.0):
    """cruise over a sea of clouds that runs back under the aircraft"""
    day(sun=(38, 205), e=4.2); r = aircraft(False, lights=.5); [spin(r, a, b, 2.2)]; g = np.arange(-9000, 9001, 40.0); X, Y = np.meshgrid(g, g); h = (1-np.abs(nz(X, Y, 620, 5, 3)))*150+(1-np.abs(nz(X, Y, 210, 5, 7)))*62+nz(X, Y, 2600, 3, 5)*130; Z = h*1.7-760
    def f(): n = N('deck'); q = n.noise(.006, 6, .55, n.coord('Object')); n.p(Base_Color=n.mix(n.ramp(q, .36, .62), srgb('#b4c2d3'), srgb('#eaeef3')), Roughness=1, Specular_IOR_Level=0, Emission_Color=srgb('#cfdcec'), Emission_Strength=.04); n.bump(q, .5, 30); return n.m
    e = empty('dk', (0,0,0)); o = gridm('deck', X, Y, Z, pmat(('deck',), f)) or D().objects['deck']; o.parent = e; keys(e, 'location', [(a-.2, (0,0,0)), (b+.2, (v*(b-a+.4),0,0))], True); return r, V3(0, 0, 0)
def s46(a, b): r, o = sky_(a, b, 90); HZ(5200); cam([(a, o+V3(-12.5,-11.5,.6), o+V3(-4.6,-5.0,-1.6)), (b, o+V3(-13.6,-13.5,1.6), o+V3(-3.6,-3.6,-1.1))], 27, 8)
def s47(a, b): r, o = sky_(a, b, 170); c = o+V3(-27,-31,10); sg('९०० किमी/तास', tuple(o+V3(-1.0,-2,9.4)), c, 17.0, AMBER, tm(10,'नऊशे')-.1); HZ(5200); cam([(a, o+V3(-30,-27,8), o+V3(-1,0,1.6)), (b, c, o+V3(-1.0,0,2.4))], 24, 11)
def s48(a, b): ap(); bgplane((21,27)); R, E = bigrig(a, b, .4); flames(R, E['A'], (a, b), None, 4); jet(R, 1.95, 1.8, .36, .30, (a, b), 2.2, .5, HOT, None, 3, 5); HZ(); cam([(a, (-6.2,-7.0,3.6), (-.7,0,2.3)), (b, (-7.2,-6.3,3.3), (-.9,0,2.3))], 25, 5.6)
def s49(a, b):   # ends on the first frame: back to the plain pipe
    ap(); bgplane(); R = rig(); pipe(R); bake(R); HZ(); cam([(a, (-6.6,-4.4,2.9), (.6,.3,2.15)), (b-.25, *C0), (b+.2, *C0)], 25, 5.6)
TUN = set()
def clear_lens(a, b, r=17.0):
    """no foliage closer than r metres to the camera path; trees that no frame can see are removed (they only cost sync time)"""
    s = C.scene; P = []; M = []; cd = s.camera.data; ty = cd.sensor_height/2/cd.lens*1.14; tx = ty*9/16*1.10+.03
    for f in np.linspace(F(a), F(b), 14): s.frame_set(int(f)); w = s.camera.matrix_world; P.append(tuple(w.translation)); M.append(np.array(w.inverted()))
    s.frame_set(1); P = np.array(P); m = np.concatenate([P, (P[1:]+P[:-1])/2])
    for o in list(D().objects):
        if o.type != 'MESH' or 'sc' not in o.data.attributes or not o.modifiers: continue
        me = o.data; n = len(me.vertices); v = np.empty(n*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); A = {}
        for k, t in (('sc', np.float32), ('rz', np.float32), ('ix', np.int32)): q = np.empty(n, t); me.attributes[k].data.foreach_get('value', q); A[k] = q
        if o.name.startswith('hed') or A['sc'].max() < .2: continue
        c = v+np.array([0,0,4.5])*A['sc'][:, None]; d = np.min([np.linalg.norm(c-p, axis=1) for p in m], 0); see = np.zeros(n, bool)
        for w in M: q = c@w[:3, :3].T+w[:3, 3]; z = -q[:, 2]; see |= (z > -12)&(np.abs(q[:, 0]) < np.maximum(z, 0)*tx+22)&(np.abs(q[:, 1]) < np.maximum(z, 0)*ty+22)
        k = np.nonzero((d >= r)&see)[0]; nm = D().meshes.new(me.name+'c'); nm.vertices.add(len(k)); nm.vertices.foreach_set('co', v[k].ravel())
        for q, t in (('sc', 'FLOAT'), ('rz', 'FLOAT'), ('ix', 'INT')): nm.attributes.new(q, t, 'POINT').data.foreach_set('value', A[q][k])
        o.data = nm
def make(name):
    reset(); a, b = CUTS[name]; T0[0] = a; pe.T0[0] = a; CUR[0] = name; globals()[name](a, b); setup(bounces=4); s = C.scene; s.cycles.denoising_prefilter = 'FAST'; s.cycles.denoising_quality = 'BALANCED'; s.cycles.adaptive_min_samples = 3; s.cycles.diffuse_bounces = 1 if name not in TUN else 2; s.frame_start = 1
    clear_lens(a, b)
    if s.get('fc'): face_cam()
    s.cycles.transparent_max_bounces = 200 if s.get('fc') else 16; return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True); s.view_layers[0].use_pass_vector = mode != 'still'
    if mode == 'still':
        w, h, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n
        for i, x in enumerate(sys.argv[4].split(',')): t = a+(b-a)*float(x[1:]) if x[0] == '%' else float(x); t1 = time.time(); s.frame_set(int(round(F(t)))); s.render.filepath = out.replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True); print(f'  {name} {t:.2f} {time.time()-t1:.1f}s', flush=True)
    else:
        w, h, n = [int(x) for x in sys.argv[4:7]] if len(sys.argv) > 6 else (720, 1280, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True; vl.pass_alpha_threshold = .82; im = s.render.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'DWAA' if name in FAST else 'ZIP'; W = sys.argv[7:]; s.frame_step = int(W[2]) if len(W) > 2 else (1 if name in FAST else 2); s.frame_start = int(W[0]) if W else 1; s.frame_end = int(W[1]) if W else int(math.ceil((b-a)*30))+2
        s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)

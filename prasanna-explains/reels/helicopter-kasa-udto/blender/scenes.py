"""one function per shot. scenes.py <shot> still out.png t[,t..] [w h spp] | render outdir w h spp [f0 f1 step]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
import json
ME = os.path.dirname(os.path.abspath(__file__)); S_ = json.load(open(ME+'/shots.json')); CUTS = S_['cuts']; END = S_['dur']; WD = json.load(open(ME+'/../public/words.json'))
def tm(l, p, k=0): return [a for w, a, e, i in WD if i+1 == l and w.strip("'").startswith(p)][k]
FAST = {'s01','s02','s18','s23','s38','s39','s41','s44','s06','s07','s09','s16','s17','s29','s34','s37'}      # every frame rendered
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
# ------------------------------------------------------------------ 1: a fan on the roof
C0 = ((9.6,-12.6,3.6), (-.9,0,2.9)); LIFT0 = 2.9
def s01(a, b):
    day(); pads(grass=((7,-12),9,90000)); h = heli(rot=False, tail=False, t=(a, b)); d = empty('drop', (0,0,LIFT0), h['b0']); t0, t1 = tm(1,'मोठा'), tm(1,'बसवा')+.28; keys(d, 'location', [(0, (0,0,LIFT0)), (t0, (0,0,LIFT0-.15)), (t1-.10, (0,0,-.03)), (t1+.05, (0,0,.03)), (t1+.16, (0,0,0))])
    rotor(d, a-.1, b+.15, ramp((0,.12), (tm(1,'तो')-.1,.12), (b+.1,1.5)), psi0=-.12*.1*2*PI, step=1/30); HZ(); cam([(0, *C0), (t0, (9.3,-12.2,3.5), (-.8,0,2.9)), (b, (8.0,-10.6,2.9), (-.5,0,2.6))], 26, 5.6)
def s02(a, b):
    day(); pads(grass=((9,-9),9,90000)); heli(tail=False, t=(a, b), blur=.75, rps=1.0); HZ(); cam([(a, (8.4,-4.6,1.15), (0,0,2.35)), (b, (8.0,-7.4,1.0), (-.3,0,2.45))], 23, 5.6)
def s03(a, b):   # air goes down, the cabin goes up
    day(); pads(grass=((7,-12),8,60000)); h = heli(tail=False, t=(a, b), blur=.75, rps=1.0, coll=ramp((a,1),(a+1,9))); t1, t2 = tm(2,'केबिन')-.15, tm(2,'उचललं')+.3; keys(h['e'], 'location', [(a, (0,0,0)), (t1, (0,0,0)), (t2, (0,0,2.1)), (b, (0,0,2.5))])
    wind(ring_pts(46, 1.3, 5.0, 3.3, 3), (0,0,-7.5), a+.1, b, 1.0, .02, .42); tt = tm(2,'जोरात')-.15; [arrow([(x,y,3.0),(x,y,.55)], AIR(2.0, .9), .10, None, tt+i*.08, tt+.55+i*.08) for i, (x, y) in enumerate(((2.9,-2.7),(-2.7,-2.9),(3.4,2.3)))]; [dust((3.8*math.cos(q),3.8*math.sin(q),.05), a+.6+i*.42, 1.6, 4, '#c9b89e', 1.8, 5+i, .30, .25) for i, q in enumerate(np.linspace(-2.6, 3.4, 9))]; puffs(); HZ()
    cam([(a, (9.8,-9.4,1.9), (-.2,0,2.0)), (b, (10.6,-10.0,2.3), (-.2,0,3.5))], 24, 5.6)
def topview(a, b, body_yaw, rel, **k):
    day(sun=(52,160)); pads(); h = heli((0,0,2), tail=False, t=(a, b), blur=0, rps=rel, **k); keys(h['e'], 'rotation_euler', [(t, (0,0,body_yaw(t))) for t in np.arange(a-.1, b+.2, 1/15)], True); return h
def s04(a, b):   # the fan turns one way
    topview(a, b, lambda t: PI/2+.35, .34); t = tm(2,'पंखा',1)-.1; arrow(arc((0,0,5.6), 6.0, 22, 158), glow(AMBER, 1.3), .16, None, t, t+.8); HZ(); c = (0,-3.6,22.8); sg('पंखा', (0,7.4,5.8), c, 3.2, AMBER, t+.25, pitch=-1.15); cam([(a, (0,-4.6,21.0), (0,-.6,4)), (b, c, (0,-.8,4))], 24, 8)
def s05(a, b):   # the body answers the other way
    t = tm(2,'खालची')-.05; y = lambda q: PI/2+.35-2*PI*(.30*max(0, q-t)**2/(1.0+.55*max(0, q-t))); topview(a, b, y, lambda q: .34+(y(q-.03)-y(q+.03))/.06/(2*PI)); arrow(arc((0,0,5.6), 6.0, 22, 158), glow(AMBER, 1.3), .16); arrow(arc((0,0,5.6), 6.0, -22, -158), glow(RED, 1.5), .16, None, t+.25, t+1.05); HZ(); c = (0,-3.6,22.8); sg('पंखा', (0,7.4,5.8), c, 3.2, AMBER, pitch=-1.15); sg('बॉडी', (0,-4.6,5.8), c, 3.0, RED, t+.3, pitch=-1.15, yaw=0); cam([(a, c, (0,-.8,4)), (b, (0,-3.4,22.4), (0,-.8,4))], 24, 8)
def s06(a, b):
    day(); pads(grass=((7,-12),8,60000)); h = heli((0,0,1.9), tail=False, t=(a, b), blur=.75, rps=1.2); w = .52; keys(h['e'], 'rotation_euler', [(t, (0,0,-1.6-2*PI*w*(t-a))) for t in np.arange(a-.1, b+.2, 1/15)], True); keys(h['at'], 'rotation_euler', [(t, (.07*math.sin(2*PI*w*(t-a)*1.5),.06,0)) for t in np.arange(a-.1, b+.2, .1)], True); arrow(arc((0,0,1.35), 4.6, 60, -230), glow(RED, 1.4), .11, None, a+.05, a+.9); HZ(); cam([(a, (10.8,-10.0,3.3), (0,0,2.9)), (b, (10.2,-9.0,2.4), (0,0,3.0))], 23, 5.6)
# ------------------------------------------------------------------ 2: tail rotor
def s07(a, b):
    day(sun=(44, 60)); pads(grass=((-9,12),10,90000)); h = heli(tail=False, t=(a, b), blur=0, rps=.02, psi0=.5); t0, t1 = tm(3,'छोटा')-.1, tm(3,'बसवा')+.12; m = empty('mv', (0,0,0), h['H']); R = tailr(m); bake(m); keys(m, 'location', [(a, (.3,2.1,.95)), (t0, (.3,1.9,.9)), (t1-.08, (0,-.02,0)), (t1+.06, (0,.03,0)), (t1+.16, (0,0,0))]); keys(R, 'rotation_euler', [(t, (0, 2*PI*(.25*(t-a)+1.6*max(0, t-t1-.1)**2), 0)) for t in np.arange(a-.1, b+.2, 1/30)], True)
    HZ(); c = (-9.6,4.6,3.0); sg('छोटा पंखा', (-5.75,.6,3.75), c, 1.45, AMBER, t0+.2); cam([(a, (-10.2,5.3,3.3), (-5.9,.5,2.35)), (b, c, (-6.2,.4,2.2))], 32, 4)
def s08(a, b):   # it blows sideways and holds the body
    day(sun=(48, 60)); pads(); h = heli((0,0,1.2), t=(a, b), blur=.6, tblur=.75, rps=1.0); t1 = tm(3,'उलटं')-.1; y = lambda t: .75*(1-sm_((t-a)/(t1+.35-a))); keys(h['e'], 'rotation_euler', [(t, (0,0,y(t))) for t in np.arange(a-.1, b+.2, 1/15)], True); q = np.random.default_rng(3); r = .75*np.sqrt(q.uniform(.05, 1, 24)); g = q.uniform(0, 2*PI, 24); wind(np.stack([-6.55+r*np.cos(g), np.full(24, .55), 2.14+r*np.sin(g)], 1), (0,8.0,0), a, b, .8, .018, .38, None, h['b0'], 4); arrow([(-6.55,.75,2.14),(-6.55,3.3,2.14)], AIR(2.2, .9), .10, h['b0'], tm(3,'हवा')-.15, tm(3,'हवा')+.45)
    t2 = tm(3,'रोखून')-.15; HZ(); c = (-11.5,7.6,8.6); sg('हवा', (-6.0,3.9,3.5), c, 1.5, SKY, tm(3,'हवा')+.1); sg('बॉडी स्थिर', (1.0,0,5.6), c, 3.1, GREEN, t2, pitch=-.3); cam([(a, (-12.4,8.4,8.2), (-2.6,.6,2.6)), (b, c, (-2.8,.5,2.6))], 24, 5.6)
def s09(a, b):
    day(sun=(44, 60)); pads(grass=((-8,9),9,60000)); heli((0,0,1.2), t=(a, b), blur=.6, tblur=0, trps=1.3, rps=1.0); HZ(); cam([(a, (-8.5,3.3,2.9), (-6.0,.1,2.75)), (b, (-8.2,3.0,3.0), (-6.1,.1,2.8))], 32, 4)
# ------------------------------------------------------------------ 3: up and down?
P0 = V3(-420, 0, 40)
def fly(t, p=P0, yaw=-.6, trees=1.0, **k):
    day(); land(trees); k.setdefault('blur', .75); h = heli(tuple(p), yaw, t=t, **k); return h
def bobs(h, a, b, z0, amp=.10, hz=.45): keys(h['e'], 'location', [(t, (P0[0],P0[1],z0+amp*math.sin(2*PI*hz*(t-a)))) for t in np.arange(a-.1, b+.2, .1)], True); keys(h['at'], 'rotation_euler', [(t, (.02*math.sin(2.3*(t-a)),.025*math.sin(1.7*(t-a)+1),0)) for t in np.arange(a-.1, b+.2, .1)], True)
def s10(a, b): h = fly((a, b)); bobs(h, a, b, 40); HZ(3600); cam([(a, P0+[12.0,-9.0,3.6], P0+[0,0,.9]), (b, P0+[9.6,-9.8,2.4], P0+[0,0,1.0])], 26, 8)
def s11(a, b):
    h = fly((a, b)); bobs(h, a, b, 40, .06); t0, t1 = tm(4,'वर')-.1, tm(4,'खाली')-.1; c = P0+[12.4,-11.6,3.0]; r = V3(.68,.73,0); arrow([P0+r*3.6+[0,0,4.2], P0+r*3.6+[0,0,7.4]], glow(GREEN, 1.2), .15, None, t0, t0+.4); arrow([P0-r*3.6+[0,0,.2], P0-r*3.6+[0,0,-3.0]], glow(AMBER, 1.2), .15, None, t1, t1+.4); sg('वर?', P0+r*.6+[0,0,6.6], c, 2.9, GREEN, t0+.1); sg('खाली?', P0-r*.4+[0,0,-1.6], c, 3.2, AMBER, t1+.1); HZ(3600); cam([(a, P0+[11.4,-10.8,2.8], P0+[0,0,1.6]), (b, c, P0+[0,0,1.6])], 25, 8)
def s12(a, b):   # changing the speed
    day(); pads(trees=0); t = tm(4,'वेग')-.1; v = ramp((a,390), (t,390), (t+.7,290), (t+1.4,455), (b,440)); h = heli(t=(a, b), blur=0, rps=lambda q: v(q)/390*.42); c = (5.6,-8.4,5.4); dial([(q, v(q)) for q in np.arange(a-.1, b+.2, .1)], 2.7, (.5,-1.6,6.2), yaw_to((.5,-1.6), c)); HZ(); cam([(a, (6.2,-9.2,5.0), (.1,-.6,4.4)), (b, c, (.2,-.7,4.6))], 28, 5.6)
def s13(a, b):   # one heavy blade
    day(); pads(trees=0); h = heli(t=(a, b), blur=0, rps=.02, psi0=-.62, cone=-1.0); d = V3(math.cos(-.60), math.sin(-.60), 0); n = V3(-d[1], d[0], 0); t = tm(4,'जड')-.1; c = d*7.3-n*1.7+[0,0,3.95]; sg('जड पातं', d*2.6+[0,0,4.6], c, 1.5, RED, t); arrow([d*4.3+[0,0,3.15], d*4.3+[0,0,2.62]], glow(RED, 1.5), .07, None, t+.3, t+.8); HZ(); cam([(a, d*7.0-n*2.2+[0,0,4.4], d*2.2+[0,0,3.35]), (b, c, d*2.2+[0,0,3.3])], 27, 4)
def s14(a, b):
    day(); pads(trees=0); h = heli(t=(a, b), blur=0, rps=.42); c = (4.4,-6.8,5.0); p = (.3,-1.8,5.62); dial([(a-.1,392),(a+.4,388),(a+.8,392),(b,390)], 2.5, p, yaw_to(p, c), GREEN); sg('वेग कायम', (.35,-2.0,3.80), c, 2.1, GREEN, tm(5,'कायम')-.12); HZ(); cam([(a, (4.9,-7.6,4.9), (.2,-1.2,4.45)), (b, c, (.2,-1.3,4.5))], 30, 5.6)
def hubshot(a, b, ks, lens=36, f=4, body_=True, grass=None, **k):
    day(); pads(trees=0); h = heli(t=(a, b), blur=0, **k); HZ(); cam(ks, lens, f); return h
def s15(a, b):   # every blade, the same angle, at once
    t0, t1 = tm(5,'कोन')-.05, tm(5,'तिरपा')+.35; h = hubshot(a, b, [(a, (2.5,-2.5,3.85), (0,0,3.12)), (b, (2.3,-2.0,3.65), (0,0,3.10))], 26, 4, rps=.13, psi0=.25, coll=ramp((a,0),(t0,0),(t1,17)), cone=0); c = (2.3,-2.0,3.65); [arrow([(x,y,2.72),(x,y,3.12)], glow(AMBER, 1.6), .022, None, t0, t0+.5) for x, y in ((.40,-.55),(.62,.12))]; sg('सगळी एकसाथ', (0,.1,4.25), c, 1.35, AMBER, tm(5,'एकाच')-.1)
YL = 12.6      # keep left: driving +x, the left lane of the left carriageway
def road(a, b, v=22.0):
    from sets2 import highway
    day(sun=(46, 60)); highway(X=420, trees=True); k = car('#8f1a16', 'suv', loc=(0,0,0)); roll(k, [(a-.2, (60-v*.2,YL,0)), (b+.3, (60+v*(b-a+.3),YL,0))]); return k
def handcar(a, b, k, up):
    """arm out of the left window, thumb forward"""
    g = empty('arm', (0,0,0), k[0]); hand(g); g.scale = (1.12,-1.12,1.12)
    for t in np.arange(a-.1, b+.2, 1/30): u = up(t); j = .02*math.sin(31*t)*(.4+u); g.rotation_euler = (-.62*u+j, -.34*u-.02+j*.5, PI/2); g.location = (.20,1.27,1.17+.05*u); [g.keyframe_insert(x, frame=F(t)) for x in ('rotation_euler', 'location')]
    linear(g); return g
def chase(a, b, p0, t0, p1, t1, v=22.0): return [(t, V3(60+v*(t-a),YL,0)+np.array(p), V3(60+v*(t-a),YL,0)+np.array(q)) for t, p, q in ((a, p0, t0), (b, p1, t1))]
def s16(a, b):
    k = road(a, b); handcar(a, b, k, lambda t: 0.0); roll(car(COL[0], 'hatch'), [(a-.2, (38,8.2,0)), (b+.2, (38+21*(b-a+.4),8.2,0))]); HZ(3600); K = chase(a, b, (5.6,3.6,1.9), (-.2,.5,.85), (3.0,2.9,1.55), (.0,1.0,1.0)); o = cam(K, 27, 4); linear(o); linear(o.data)
def s17(a, b):   # tilt the hand: the wind lifts it
    k = road(a, b); t0, t1 = tm(5,'वाकवला')-.1, tm(5,'वर')-.05; u = ramp((a,0),(t0,.0),(t0+.35,.45),(t1,.55),(t1+.5,1.25)); g = handcar(a, b, k, u); q = np.random.default_rng(2); wind(np.stack([q.uniform(.9, 1.5, 18), q.uniform(1.15, 1.75, 18), q.uniform(.95, 1.32, 18)], 1), (-6.5,0,.0), a, b, .30, .0035, .30, None, k[0], 3)
    e = empty('ua', (0,0,0), k[0]); arrow([(.20,1.78,1.12),(.20,1.78,1.52)], glow(AMBER, 1.6), .018, e, t1, t1+.35); HZ(3600); K = chase(a, b, (1.62,1.95,1.50), (.10,1.40,1.12), (1.50,2.05,1.36), (.10,1.42,1.16)); o = cam(K, 33, 4); linear(o); linear(o.data)
def s18(a, b):
    day(); pads(grass=((8,-12),8,50000)); t0, t1 = tm(5,'वर',1)-.35, tm(5,'खाली')-.55; h = heli(t=(a, b), blur=.75, rps=1.0); keys(h['e'], 'location', [(a, (0,0,2.2)), (t0, (0,0,2.4)), (t0+.85, (0,0,5.6)), (t1, (0,0,5.7)), (b+.1, (0,0,2.0))]); c = (11.8,-13.4,3.4); r = V3(.75,.66,0)
    e = arrow([tuple(r*4.7+[0,0,3.0]), tuple(r*4.7+[0,0,7.2])], glow(GREEN, 1.2), .16, None, t0, t0+.4); vis(e, [(t1-.05, False)]); arrow([tuple(-r*4.7+[0,0,7.4]), tuple(-r*4.7+[0,0,3.2])], glow(AMBER, 1.2), .16, None, t1, t1+.4); s1 = sg('कोन जास्त', (0,0,11.7), c, 3.7, GREEN, a+.1, t1-.1); sg('कोन कमी', (0,0,11.7), c, 3.4, AMBER, t1+.02); HZ(); cam([(a, (9.9,-11.3,3.0), (0,0,5.0)), (b, (10.2,-11.6,3.1), (0,0,5.1))], 24, 8)
def s19(a, b): hubshot(a, b, [(a, (2.5,-1.9,3.5), (0,0,2.72)), (b, (2.4,-2.2,3.55), (0,0,2.74))], 34, 4, rps=.12, psi0=1.84, coll=lambda t: 9+9*math.sin(2*PI*.75*(t-a)-1.2), cone=0)
# ------------------------------------------------------------------ 4: forward?
def s20(a, b):   # only a lift
    day(sun=(44, 200)); pads(); z = ramp((a,2.0),(a+1.2,6.4),(a+1.5,6.4),(a+2.7,2.6),(b+.2,5.0)); h = heli((0,0,2), -PI/2, t=(a, b), blur=.75, rps=1.0); keys(h['e'], 'location', [(t, (0,0,z(t))) for t in np.arange(a-.1, b+.2, .1)], True); m = glow(AMBER, .9); ST = metal('#8a929a', .3)
    for s in (1, -1): box('rl', (.22,.22,13.6), (s*5.75,1.2,6.8), ST, None, .03); box('rg', (.05,.05,13.6), (s*5.62,1.06,6.8), m, None, 0)
    for i in range(1, 5): box('fl', (11.3,.12,.10), (0,1.3,3.2*i), ST, None, .02); [box('ft', (.7,.10,.08), (s*5.2,1.2,3.2*i), m, None, .01) for s in (1, -1)]
    c = (3.2,-19.5,3.6); sg('फक्त वर-खाली', (0,.9,11.9), c, 5.4, AMBER, tm(6,'लिफ्ट')-.1); HZ(); cam([(a, (4.0,-17.6,3.2), (0,0,5.8)), (b, (2.9,-17.6,3.4), (0,0,5.8))], 24, 8)
def s21(a, b):
    day(sun=(52, 160)); land(); p = P0; h = heli(tuple(p), PI/2, t=(a, b), blur=.75, rps=1.0); g = glow(RED, 1.3); z = V3(0,0,4.4); c = p+[0,-5.0,27]
    for w, tx, u, v, sz in (('पुढे','पुढे?',(0,6.3,0),(0,9.0,0),2.7), ('मागे','मागे?',(0,-8.0,0),(0,-10.2,0),2.8), ('बाजूला','बाजूला?',(5.6,1.2,0),(7.2,1.2,0),3.2)):
        t = tm(6, w)-.12; arrow([p+z+np.array(u), p+z+np.array(v)], g, .2, None, t, t+.3); q = V3(*v); sg(tx, p+z+(q+[0,1.6,0] if v[1] > 5 else q+[0,-1.9,0] if v[1] < 0 else V3(5.2,4.0,0)), c, sz, RED, t+.05, pitch=-1.2, yaw=0)
    arrow([p+z+[-5.6,1.2,0], p+z+[-7.2,1.2,0]], g, .2, None, tm(6,'बाजूला')-.1, tm(6,'बाजूला')+.25); HZ(3600); cam([(a, p+[0,-5.6,25], p+[0,-1.4,3]), (b, c, p+[0,-1.2,3])], 24, 8)
def s22(a, b):   # two plates under the fan
    t0, t1, t2 = tm(7,'दोन')-.45, tm(7,'चकत्या')-.2, tm(7,'लावा')-.1; c = (2.2,-1.9,3.72); h = hubshot(a, b, [(a, (3.4,-3.3,4.3), (0,0,3.25)), (t0, (2.7,-2.4,3.95), (0,0,3.12)), (b, c, (0,0,3.10))], 30, 4, rps=.10, psi0=.35, cone=0, drop=(t0, t1, t2))
    sg('जुगाड', (0,0,4.0), (2.7,-2.4,3.95), 1.3, AMBER, tm(7,'जुगाड')-.12, t0-.1)
def s23(a, b):
    c = (2.1,-1.75,3.42); hubshot(a, b, [(a, (2.25,-1.9,3.5), (0,0,3.12)), (b, c, (0,0,3.10))], 32, 4, rps=.33, psi0=.35, cone=0); sg('खालची स्थिर', (.10,-.10,3.94), c, .98, SKY, tm(7,'खालची')-.05, tm(7,'वरची')-.2); sg('वरची फिरते', (.10,-.10,3.94), c, .94, AMBER, tm(7,'वरची')-.02); u = tm(7,'फिरणारी')-.3; arrow(arc((0,0,2.99), .56, -170, 20, 0), glow(AMBER, 1.6), .016, None, u, u+.6)
def s24(a, b):
    t = tm(7,'झुकवली')-.25; hubshot(a, b, [(a, (.5,-2.9,3.35), (0,0,3.12)), (b, (.3,-2.7,3.2), (0,0,3.10))], 34, 4, rps=.10, psi0=-.87, cone=0, tilt=ramp((a,0),(t,0),(t+.6,15)), flap=0); arrow([(.62,-.50,3.18),(.62,-.50,2.76)], glow(AMBER, 1.7), .024, None, t, t+.45); sg('झुकवली', (0,-.1,3.88), (.3,-2.7,3.2), .76, AMBER, t+.1)
def sector(a0, a1, r, col, z, op=.34, r0=.9):
    m = pmat(('sect', col, op), lambda: quiet((lambda n: (n.p(Base_Color=srgb(col), Roughness=.6, Emission_Color=srgb(col), Emission_Strength=.55, Alpha=op), n.m)[1])(N('sect')))); V = []; n = 48
    for q in np.linspace(math.radians(a0), math.radians(a1), n): V += [(r0*math.cos(q), r0*math.sin(q), z), (r*math.cos(q), r*math.sin(q), z)]
    o = mesh('sect', V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n-1)], m, None, False); o.visible_shadow = False; return o
def s25(a, b):   # more on one side, less on the other
    day(sun=(50, 95)); pads(); h = heli((0,0,0), PI/2, t=(a, b), blur=0, rps=.22, psi0=.3, coll=9, tilt=14, flap=0, cone=1); t0, t1 = tm(7,'जास्त')-.35, tm(7,'दुसऱ्या')-.1; c = (0,-10.5,12.6); L = sector(92, 268, 5.6, GREEN, HUB+.02); R = sector(-88, 88, 5.6, AMBER, HUB+.02); pop(L, t0, s=1); pop(R, t1, s=1)      # the nose points up the screen: azimuth 90 of the machine = left
    sg('जास्त कोन', (-2.9,6.9,4.2), c, 3.3, GREEN, t0+.1, pitch=-.7); sg('कमी कोन', (2.8,6.9,4.2), c, 3.1, AMBER, t1+.1, pitch=-.7); HZ(); cam([(a, (0,-9.6,13.4), (0,-.7,3)), (b, c, (0,-.8,3))], 24, 8)
def s26(a, b):   # the whole disc leans
    day(); pads(grass=((2,-12),9,50000)); t = tm(7,'चकतीच')-.35; h = heli((0,0,1.0), t=(a, b), blur=.8, rps=1.0, tilt=ramp((a,0),(t,0),(t+1.1,10)), flap=ramp((a,0),(t,0),(t+1.1,11))); d = sector(0, 360, 5.35, AMBER, .10, .42, .5); d.parent = h['R']['dk']; pop(d, tm(7,'अख्खी')-.1, s=1); arrow(arc((0,0,0), 1, 0, 1), glow(AMBER), .001) if False else None
    arrow([(4.9,-.6,5.9),(5.8,-.6,5.1),(6.1,-.6,4.0)], glow(AMBER, 1.5), .11, None, t+.2, t+.8); HZ(); cam([(a, (1.8,-17.2,4.6), (.1,0,3.7)), (b, (2.8,-17.0,4.4), (.5,0,3.7))], 24, 5.6)
def s27(a, b):
    day(); land(); v = ramp((a,1.0),(b,17)); x = 0.0; h = heli(tuple(P0), 0, t=(a, b), blur=.75, rps=1.0, tilt=8, flap=6); K, X = [], {}
    for t in np.arange(a-.1, b+.2, .1): K.append((t, tuple(P0+[x,0,0]))); X[round(t, 2)] = x; x += v(t)*.1
    keys(h['e'], 'location', K, True); keys(h['at'], 'rotation_euler', [(a, (0,.03,0)), (a+.8, (0,.17,0)), (b, (0,.14,0))]); e = arrow([(3.9,0,2.0),(7.2,0,2.0)], glow(GREEN, 1.3), .15, h['e'], a+.15, a+.6); HZ(3600); cam([(a, P0+[10,-15,4.4], P0+[1.0,0,1.2]), (b, P0+[23,-16,3.4], P0+[18.8,0,1.2])], 25, 8)
def s28(a, b): hubshot(a, b, [(a, (1.35,-1.75,3.30), (0,0,2.63)), (b, (1.6,-1.5,3.28), (0,0,2.64))], 30, 4, rps=.12, psi0=1.64, cone=0, coll=3, tilt=lambda t: 12, dirn=0, flap=0)
def s29(a, b): hubshot(a, b, [(a, (3.2,-2.4,4.15), (0,0,2.75)), (b, (3.4,-1.9,4.0), (0,0,2.75))], 30, 4, rps=.30, psi0=.75, cone=0, coll=5, tilt=15, flap=0)
# ------------------------------------------------------------------ 5: engine failure
def s30(a, b):
    h = fly((a, b)); bobs(h, a, b, 40, .08); c = P0+[13.5,-12.5,17]; sg('१,००० फूट', P0+[0,0,6.4], c, 4.3, RED, tm(8,'हजार')-.1); HZ(3600); cam([(a, P0+[12,-11,13], P0+[0,0,1.4]), (b, c, P0+[0,0,1.0])], 25, 8)
def smoke_(P, t0, t1, **k): from tunnels import smoke as S; S(P, t0, t1, **k); puffs()
def s31(a, b):
    h = fly((a, b), tblur=0, trps=.5, blur=.55, rps=ramp((a,1.0),(b,.3))); t = tm(8,'इंजिनच')-.2; p = P0+V3(math.cos(-.6)*-2.9, math.sin(-.6)*-2.9, 2.7); q = np.random.default_rng(1); d = V3(-math.cos(-.6), -math.sin(-.6), 1.1)
    from tunnels import smoke
    for i in range(11): o = p+d*.15+q.normal(0, .05, 3); smoke([o], a-.5+i*.2, a+.75+i*.2, '#1c1b1b', 1.0, (.8,1.2), tuple(d*1.9), 3.0, 10+i)
    puffs(); c = P0+[-7.2,-4.6,5.6]; sg('इंजिन बंद', P0+[-1.0,.4,5.0], c, 2.4, RED, t); HZ(3600); cam([(a, P0+[-7.8,-5.2,5.0], P0+[-1.7,.7,3.1]), (b, c, P0+[-1.6,.7,3.3])], 27, 4)
def s32(a, b):   # like a stone?
    h = fly((a, b), blur=0, tblur=0, trps=.2, rps=.10); G = 7.5; T = np.arange(a-.1, b+.2, .1); z = lambda t: -.5*G*max(0, t-a)**2-3*(t-a); keys(h['e'], 'location', [(t, tuple(P0+[0,0,z(t)])) for t in T], True); keys(h['at'], 'rotation_euler', [(a, (0,.05,0)), (b, (.16,.30,0))]); o = boulders([(0,0,0)], [1.0], rockm('#8d7763', '#3d312a', 2.2), 7)[0]; o.data = o.data.copy(); keys(o, 'location', [(t, tuple(P0+[-3.0,-5.4,z(t)+2.6])) for t in T], True); keys(o, 'rotation_euler', [(a, (0,0,0)), (b, (1.6,1.1,.4))], True)
    q = np.random.default_rng(4); w = empty('wv', tuple(P0), None); wind(np.stack([q.uniform(-7, 7, 34), q.uniform(-9, 5, 34), q.uniform(-34, 4, 34)], 1), (0,0,6), a, b, 1.6, .016, .5, AIR(1.0, .6), w, 5); HZ(3600); cam([(t, P0+[9.5,-14.5,z(t)*.93+12.0], P0+[.3,-1.0,z(t)+1.4]) for t in np.linspace(a, b, 6)], 25, 8)
CL = (0,0,4.4)
def cset(a, b, ri, ro, ks, lens=23): day(); pads(trees=0); e = clutch(CL, a, b, ri, ro); HZ(); cam(ks, lens, 5.6); return e
def s33(a, b):
    c = (2.4,-4.0,7.4); cset(a, b, lambda t: .22, lambda t: .22, [(a, (3.6,-5.4,8.2), (0,0,3.75)), (b, c, (0,0,3.75))]); sg('इंजिन', (.52,-.92,2.66), c, 1.25, SKY, tm(9,'इंजिन')-.1); sg('पंखा', (-1.05,-.05,5.0), c, .95, AMBER, tm(9,'पंख्यात')-.1, pitch=-.4); sg('फ्री-व्हील क्लच', (-.25,.8,6.15), c, 2.0, WHITE, tm(9,'फ्री')-.1, pitch=-.3)
def s34(a, b): day(sun=(46, 200)); pads(trees=0, grass=((0,12),8,60000)); bicycle((0,0,.0), 0, (a, b), 1.15); HZ(); cam([(a, (-1.05,-1.55,.80), (-.22,0,.42)), (b, (-.85,-1.42,.70), (-.24,0,.40))], 27, 4)
def s35(a, b):
    t = tm(9,'थांबताच')-.15; t2 = tm(9,'मोकळी')-.1; c = (2.2,-3.8,7.5); cset(a, b, ramp((a,.25),(t,.25),(t+.4,0)), lambda q: .30, [(a, (2.4,-4.0,7.4), (0,0,3.75)), (b, c, (0,0,3.75))]); sg('इंजिन थांबलं', (.52,-.92,2.66), c, 1.5, RED, t); sg('पाती मोकळी', (-.25,.8,6.1), c, 1.9, GREEN, t2, pitch=-.3); arrow(arc((0,0,4.80), 1.0, -160, 80), glow(GREEN, 1.6), .035, None, t2, t2+.6)
def down(a, b, v, h, ks, off=0): T = np.arange(a-.1, b+.2, .1); keys(h['e'], 'location', [(t, tuple(P0+[1.5*(t-a),0,off-v*(t-a)])) for t in T], True)
def s36(a, b):   # the air from below
    v = 5.0; h = fly((a, b), blur=.65, rps=1.0, cone=4); down(a, b, v, h, None); keys(h['at'], 'rotation_euler', [(a, (0,-.03,0)), (b, (0,-.05,0))]); wind(ring_pts(48, 1.0, 5.0, -3.6, 5), (0,0,9.5), a, b, 1.2, .022, .75, None, h['e']); [arrow([(x,y,-1.8),(x,y,2.5)], AIR(2.0, .9), .12, h['e'], a+.3+i*.1, a+.9+i*.1) for i, (x, y) in enumerate(((3.2,-2.4),(-3.3,-2.0),(1.2,3.4)))]; c = lambda t, p: P0+V3(*p)+[1.5*(t-a),0,-v*(t-a)]; sg('खालून हवा', (0,0,-3.0), (12,-14,-3), 3.3, SKY, tm(9,'खालून')-.1).parent = h['e']; HZ(3600); cam([(a, c(a, (12.5,-14.5,-3.0)), c(a, (0,0,1.2))), (b, c(b, (11.2,-13.6,-3.4)), c(b, (0,0,1.2)))], 25, 8)
def s37(a, b):   # a paper pinwheel does the same
    day(); pads(); heli((-3.4,10.5,1.2), .4, t=(a, b), blur=.7, rps=1.0); p = (0,0,2.25); pinwheel(p, .10, (a, b), 1.5, 1.35); q = np.random.default_rng(6); wind(np.stack([q.uniform(-.9, .9, 20), q.uniform(-1.6, -1.2, 20), q.uniform(1.6, 2.9, 20)], 1), (0,3.6,0), a, b, .3, .006, .5, None, None, 6); HZ(); cam([(a, (1.0,-3.2,2.0), (-.05,0,1.95)), (b, (.6,-2.9,2.05), (-.05,0,1.97))], 28, 4)
def s38(a, b):   # near the ground: change the angle
    day(); pads(grass=((7,-10),8,60000)); t = tm(9,'पात्यांचा')-.1; z = ramp((a-.3,8.4),(t,3.4),(b+.4,1.5)); h = heli(t=(a, b), blur=0, tblur=.7, rps=.45, psi0=.4, coll=ramp((a,1),(t,1),(t+.9,16)), cone=ramp((a,3),(t+.9,6)) if False else 4.0); keys(h['e'], 'location', [(q, (0,0,z(q))) for q in np.arange(a-.1, b+.2, .1)], True); keys(h['at'], 'rotation_euler', [(a, (0,-.03,0)), (t, (0,-.12,0)), (b+.2, (0,-.04,0))]); c = (7.4,-9.4,6.4); sg('कोन वाढवला', (0,0,7.9), c, 3.3, AMBER, t+.1); [dust((3.6*math.cos(q),3.6*math.sin(q),.05), t+.5+i*.22, 1.5, 3, '#c9b89e', 1.8, 5+i, .28, .25) for i, q in enumerate(np.linspace(-2.6, 3.2, 7))]; puffs(); HZ(); cam([(a, (8.4,-10.6,6.8), (0,0,7.2)), (t, (7.9,-10.0,6.5), (0,0,5.6)), (b, c, (0,0,4.9))], 25, 5.6)
def s39(a, b):
    day(); pads(grass=((7,-10),9,90000)); h = heli(t=(a, b), blur=.6, rps=.8); keys(h['e'], 'location', [(a-.1, (0,0,.75)), (a+.55, (0,0,.0)), (a+.7, (0,0,.03)), (a+.85, (0,0,0))]); keys(h['at'], 'rotation_euler', [(a, (0,-.035,0)), (a+.6, (0,0,0))]); [dust((2.8*math.cos(q),2.8*math.sin(q),.03), a+.35+i*.05, 1.3, 3, '#c9b89e', 1.6, 5+i, .30, .2) for i, q in enumerate(np.linspace(-2.6, 3.2, 8))]; puffs(); c = (8.4,-7.6,1.6); sg('सुरक्षित', (0,0,5.9), c, 2.8, GREEN, tm(9,'सुरक्षित')-.1); HZ(); cam([(a, (8.9,-8.2,1.7), (-.2,0,2.4)), (b, c, (-.2,0,2.5))], 24, 5.6)
def s40(a, b):
    v = 4.0; h = fly((a, b), blur=.7, rps=1.0, cone=4); down(a, b, v, h, None); wind(ring_pts(44, 1.0, 5.0, -3.6, 8), (0,0,9.5), a, b, 1.2, .022, .75, None, h['e']); c = lambda t, p: P0+V3(*p)+[1.5*(t-a),0,-v*(t-a)]; HZ(3600); cam([(a, c(a, (11.5,-10.5,2.6)), c(a, (0,0,-1.6))), (b, c(b, (11.0,-11.0,2.2)), c(b, (0,0,-1.6)))], 26, 8)
# ------------------------------------------------------------------ 6: all together, back to the first frame
def s41(a, b):
    day(); pads(grass=((8,-9),9,60000)); h = heli(t=(a, b), blur=.75, rps=1.0); keys(h['e'], 'location', [(a, (0,0,.0)), (a+.45, (0,0,.15)), (b, (0,0,6.8)), (b+.2, (0,0,7.2))]); [dust((3.4*math.cos(q),3.4*math.sin(q),.05), a+.1+i*.1, 1.5, 3, '#c9b89e', 1.8, 5+i, .28, .25) for i, q in enumerate(np.linspace(-2.6, 3.2, 8))]; puffs(); HZ(); cam([(a, (9.4,-8.2,1.2), (-.2,0,2.4)), (b, (10.0,-9.0,1.3), (-.2,0,6.6))], 23, 5.6)
def s42(a, b): h = fly((a, b)); bobs(h, a, b, 40, .03); HZ(3600); cam([(a, P0+[13.5,-9.5,1.6], P0+[0,0,1.1]), (b, P0+[13.2,-10,1.6], P0+[0,0,1.1])], 25, 8)
def s43(a, b):
    h = fly((a, b), tilt=5, flap=4); T = np.arange(a-.1, b+.2, .1); y = lambda t: -.6+1.9*sm_((t-a)/(b-a+.1)); x = P0.copy(); K = []
    for t in T: K.append((t, tuple(x))); x = x+V3(math.cos(y(t)), math.sin(y(t)), 0)*9*(.2+sm_((t-a)/.7))*.1
    keys(h['e'], 'location', K, True); keys(h['e'], 'rotation_euler', [(t, (0,0,y(t))) for t in T], True); keys(h['at'], 'rotation_euler', [(a, (0,.03,0)), (a+.6, (-.38,.10,0)), (b, (-.30,.10,0))]); HZ(3600); cam([(a, P0+[13.5,-10.5,7.5], P0+[0,0,1.2]), (b, P0+[16.5,-9.0,7.0], V3(*K[-3][1])+[0,0,1.0])], 26, 8)
def s44(a, b):
    day(); pads(grass=((8,-10),8,50000)); t1 = tm(10,'सुरक्षित')-.1; h = heli(t=(a, b), blur=.6, rps=.9, cone=4); z = ramp((a-.4,9.0),(t1-.5,1.6),(t1+.35,0)); keys(h['e'], 'location', [(q, (0,0,z(q))) for q in np.arange(a-.1, b+.2, .1)], True); keys(h['at'], 'rotation_euler', [(a, (0,-.03,0)), (t1-.5, (0,-.10,0)), (t1+.4, (0,0,0))]); wind(ring_pts(30, 1.0, 4.8, -1.5, 5), (0,0,7.0), a, t1-.3, 1.0, .02, .6, None, h['e']); c = (10.2,-9.6,2.3); sg('इंजिन बंद', (0,0,5.7), c, 3.4, RED, tm(10,'इंजिन')-.1, t1-.12).parent = h['e']; sg('सुरक्षित', (0,0,6.2), c, 3.4, GREEN, t1); [dust((2.8*math.cos(q),2.8*math.sin(q),.03), t1+.1+i*.04, 1.3, 3, '#c9b89e', 1.6, 5+i, .30, .2) for i, q in enumerate(np.linspace(-2.6, 3.2, 8))]; puffs(); HZ(); cam([(a, (11.4,-10.8,2.6), (0,0,6.8)), (t1, c, (-.1,0,3.3)), (b, (10.0,-9.4,2.2), (-.1,0,3.2))], 23, 5.6)
def s45(a, b): day(); pads(grass=((9,-9),9,90000)); heli(t=(a, b), blur=0, tblur=0, trps=.35, rps=ramp((a,.42),(b,.16))); HZ(); cam([(a, (7.6,-5.6,1.5), (-.2,0,2.6)), (b, (8.8,-8.6,2.2), (-.5,0,2.7))], 24, 5.6)
def s46(a, b):   # ends on the first frame
    day(); pads(grass=((7,-12),9,90000)); h = heli(rot=False, tail=False, t=(a, b)); t0 = a+.10; d = empty('drop', (0,0,0), h['b0']); keys(d, 'location', [(a-.1, (0,0,0)), (t0, (0,0,0)), (t0+.95, (0,0,LIFT0+.06)), (b-.25, (0,0,LIFT0)), (b+.2, (0,0,LIFT0))]); rotor(d, a-.1, b+.15, .12, psi0=-.12*(b-a+.1)*2*PI, step=1/30); HZ(); cam([(a, (9.0,-11.4,3.0), (-.6,0,2.7)), (b-.3, *C0), (b+.2, *C0)], 26, 5.6)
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
    reset(); a, b = CUTS[name]; T0[0] = a; pe.T0[0] = a; globals()[name](a, b); setup(bounces=4); s = C.scene; s.cycles.denoising_prefilter = 'FAST'; s.cycles.denoising_quality = 'BALANCED'; s.cycles.adaptive_min_samples = 3; s.cycles.diffuse_bounces = 1 if name not in TUN else 2; s.frame_start = 1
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

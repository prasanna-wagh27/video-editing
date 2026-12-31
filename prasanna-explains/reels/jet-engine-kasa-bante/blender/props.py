"""signs, gauges and everyday things"""
from engine import *
from tunnels import smoke
SKY_ = '#7ad3ff'
CHR = lambda: metal('#d8dbdf', .15)
def yaw_to(loc, c): return math.atan2(c[0]-loc[0], -(c[1]-loc[1]))
def sg(tx, loc, c, w, col=WHITE, t=None, out=None, pitch=0.0, sub=None, yo=0.0, yaw=None): return sign([(tx, 1.0, WHITE)]+([(sub, .62, col)] if sub else []), w, loc, (yaw_to(loc, c) if yaw is None else yaw)+yo, col, t=t, out=out, pitch=pitch)
def gauge(ks, title, w=.8, loc=(0,0,0), yaw=0.0, col=AMBER, parent=None, marks=('कमी', 'जास्त'), zones=((0,.33,'#7ad3ff'), (.33,.7,'#ffb21a'), (.7,1,'#ff6154')), t=None):
    """round gauge without numbers; ks = [(t, 0..1)]"""
    def dr(d, Fn, im):
        W = im.size[0]; c = W/2; an = lambda v: 220-260*v
        for a, b, k in zones: d.arc((W*.07,W*.07,W*.93,W*.93), -an(a), -an(b), fill=k, width=int(W*.05))
        for i in range(11): a_ = math.radians(an(i/10)); d.line([(c+W*.36*math.cos(a_), c-W*.36*math.sin(a_)), (c+W*(.30 if i % 5 == 0 else .325)*math.cos(a_), c-W*(.30 if i % 5 == 0 else .325)*math.sin(a_))], fill='#fff', width=12 if i % 5 == 0 else 6)
        d.text((W*.22, W*.84), marks[0], font=Fn(66), fill='#fff', anchor='mm'); d.text((W*.78, W*.84), marks[1], font=Fn(66), fill='#fff', anchor='mm'); d.text((c, W*.70), title, font=Fn(112), fill=AMBER, anchor='mm')
    e = empty('dial', loc, parent, (0,0,yaw)); revolve('db', [(.001,.12*w),(w*.5,.12*w),(w*.53,.06*w),(w*.53,-.05*w),(w*.505,-.08*w),(w*.49,-.06*w),(.001,-.06*w)], simple(BLACK, .25, coat=.7, name='dialb'), e, 72); revolve('dr', [(w*.505,-.085*w),(w*.53,-.06*w),(w*.545,-.01*w),(w*.53,.01*w)], glow(col, .9), e, 72); pic(paint('gg_'+hashlib.md5(repr((title, marks, zones)).encode()).hexdigest()[:8], (1024,1024), dr), w*.98, w*.98, (0,-.066*w,0), (PI/2,0,0), e, 1.0, .4)
    n = empty('nd', (0,-.10*w,0), e); prism('nl', [(-w*.05,-w*.014),(w*.36,-w*.004),(w*.36,w*.004),(-w*.05,w*.014)], -.02*w, .02*w, glow(WHITE, 1.2), n, .004*w); revolve('nc', [(.001,-.035*w),(w*.05,-.025*w),(w*.05,.02*w),(.001,.02*w)], CHR(), n, 32); keys(n, 'rotation_euler', [(q, (0, -math.radians(220-260*v), 0)) for q, v in ks])
    if t is not None: pop(e, t, s=1)
    return e
def match(ks, lit, parent=None, t1=1e3):
    """burning match held on a long stick; ks = [(t, tip position)], stick comes from below front"""
    e = empty('mtc', ks[0][1], parent, (.55,0,-.25)); box('ms', (.018,.018,.62), (0,0,-.33), textured_wood(), e, .002); revolve('mh', [(.001,.028),(.014,.022),(.019,.004),(.017,-.018),(.001,-.028)], simple('#7a1c14', .8, name='mhd'), e, 16, axis='Z'); f = gasm(31, ('#fff3c0','#ffb030','#ff6a10'), 7, (1.2,2), 3.0, (ks[0][0], ks[-1][0]), .95, False); fe = empty('mf', (0,0,-.01), e, (-.55,-PI/2,0)); gas(fe, [(0,.006),(.03,.026),(.07,.028),(.12,.014),(.17,.001)], f, 14); gas_on(f, [(lit-.1, 0), (lit, 0), (lit+.12, 1)]); keys(e, 'location', ks); l = light('POINT', (0,0,.08), 12, '#ffae50', .05, parent=e); keys(l.data, 'energy', [(lit-.05, 0), (lit+.1, 12)]); return e
def textured_wood(): return pmat(('mwood',), lambda: (lambda n: (n.p(Base_Color=n.mix(n.noise(9, 5, .7, n.coord('Object', (6,6,.8))), srgb('#d8b27a'), srgb('#a87a44')), Roughness=.7), n.m)[1])(N('mwood')))
def battery(parent, s=(5.2,3.0,2.6)):
    e = empty('bat', (0,0,0), parent); a, b, c = s; box('bb', (a,b,c*.74), (0,0,c*.37), coat('#1d2126', .35, .4), e, .12); box('bt', (a*.985,b*.98,c*.2), (0,0,c*.84), coat('#d23b2a', .3, .5), e, .10); [box('br', (.10,b*1.01,c*.60), (x,0,c*.37), simple('#0f1114', .6, name='bkk'), e, .02) for x in np.linspace(-a*.42, a*.42, 9)]
    for x, k in ((-a*.30, '#c8ccd1'), (a*.30, '#d9a23a')): revolve('tm', [(.001,.42),(.24,.42),(.28,.38),(.28,0),(.42,0),(.42,-.08),(.001,-.08)], metal(k, .25), e, 32, (x,0,c*.95+.06), axis='Z')
    def dr(d, Fn, im): W, H = im.size; d.rounded_rectangle((8,8,W-8,H-8), 60, fill='#ffb21a'); d.text((W/2, H*.56), 'बॅटरी', font=Fn(300), fill='#15171a', anchor='mm'); d.text((W*.07, H*.5), '–', font=Fn(200), fill='#15171a', anchor='mm'); d.text((W*.93, H*.5), '+', font=Fn(200), fill='#15171a', anchor='mm')
    pic(paint('batl3', (1500,480), dr), a*.74, a*.74*.32, (0,-b*.505-.03,c*.36), (PI/2,0,0), e, .5, .4); return e
def tape(loc, L=1.0, parent=None):
    """steel tape lying on the ground along x, from loc"""
    def dr(d, Fn, im):
        W, H = im.size; d.rectangle((0,0,W,H), fill='#ffd22e')
        for i in range(0, 81): x = W*i/80; d.line([(x,0),(x,H*(.55 if i % 10 == 0 else .38 if i % 5 == 0 else .24))], fill='#14161a', width=9 if i % 10 == 0 else 5)
        for i in range(1, 8): d.text((W*i/8+38, H*.72), '०१२३४५६७८'[i], font=Fn(H*.42), fill='#14161a', anchor='mm')
    e = empty('tpe', loc, parent); box('tb', (L,.16,.008), (L/2,0,.012), simple('#ffd22e', .4, name='tpb'), e, .001); pic(paint('tape2', (3000,480), dr), L, .16, (L/2,0,.0175), (0,0,0), e, .35, .35, False); box('tc', (.30,.13,.30), (L+.14,0,.15), coat('#20242a', .35, .4), e, .05); revolve('tcl', [(.001,-.075),(.09,-.075),(.09,-.06),(.001,-.06)], coat(AMBER, .3), e, 32, (L+.14,0,.16)); return e
# ------------------------------------------------------------------ one turbine blade, large (z = up, hot gas comes along +x)
_u = (1-np.cos(np.linspace(0, PI, 26)))/2
def sect(s=0.0, off=0.0, c=.86):
    """airfoil outline at height share s, pushed outwards by off (negative = inwards); (2n-2, 2)"""
    u = _u; t = 5*(.2969*np.sqrt(u)-.126*u-.3516*u**2+.2843*u**3-.1036*u**4)*.27; cam_ = .62*u*(1-u); up = np.stack([u, cam_+t], 1); lo = np.stack([u, cam_-t*.92], 1); P = np.concatenate([up, lo[-2:0:-1]]); P = (P-[.42,.12])*c*(1-.10*s); d = np.roll(P, -1, 0)-np.roll(P, 1, 0); n = np.stack([-d[:, 1], d[:, 0]], 1); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-9; P = P+n*off; w = math.radians(-16-16*s); R = np.array([[math.cos(w), -math.sin(w)], [math.sin(w), math.cos(w)]]); return P@R.T
K_ = len(sect())
def tblade(parent, H=1.75, hollow=None, holes=None, z0=.62, melt=None, m=None, ghost=False):
    """hollow = (t0, t1): the solid blade gets its channels then (True: already hollow); holes = [t per row] or True"""
    e = empty('tbl', (0,0,z0), parent); M = m or metal('#c9a27c', .40); Z = np.linspace(0, H, 22); V = [(*p, z) for z in Z for p in sect(z/H)]; Fc = [(i*K_+j, i*K_+(j+1) % K_, (i+1)*K_+(j+1) % K_, (i+1)*K_+j) for i in range(len(Z)-1) for j in range(K_)]; o = mesh('tbs', V, Fc, M, e, True, angle=60); o['nobake'] = 1; b = len(V)
    I = sect(1, -.052); ok = [j for j in range(K_)]; u = np.concatenate([_u, _u[-2:0:-1]]); lim = u < .86
    # top: ring + ribs, dark inside
    T = sect(1.0); red = CAP_(); W_ = [tuple(p)+(H,) for p in T]
    idx = [j for j in range(K_) if u[j] < .90]; a = [j for j in range(26) if u[j] < .88]; lo = [j for j in range(26, K_) if u[j] < .88]; inner = [I[j] for j in a]+[I[j] for j in lo]
    if hollow is None: mesh('tcap', [(*p, H) for p in T], [tuple(range(K_))], red, e, False)
    else:
        from mathutils.geometry import tessellate_polygon
        # three channels, cut by two ribs
        def chan(lo_, hi_, I=I): up = [j for j in range(26) if lo_ <= u[j] <= hi_]; dn = [j for j in range(26, K_) if lo_ <= u[j] <= hi_]; return [I[j] for j in up]+[I[j] for j in dn]
        CR = ((.03,.24), (.31,.52), (.60,.84)); CH_ = [chan(*q) for q in CR]; Db = .9 if not ghost else H-.02; CB = [chan(*q, I=sect(1-Db/H, -.052)) for q in CR]; Lp = [[Vector((*p, 0)) for p in T]]+[[Vector((*p, 0)) for p in c] for c in CH_]; P = [p for l in Lp for p in l]; mesh('tcap', [(p.x, p.y, H) for p in P], tessellate_polygon(Lp), red, e, False); dk = simple('#3a2a22', .7, .3, name='chn') if not ghost else seeth('#4fb8ff', .16, .60)
        for i, c in enumerate(CH_):
            n = len(c); D_ = .9 if not ghost else H-.02; q = mesh('chn', [(*p, H) for p in c]+[(*p, H-D_) for p in CB[i]], [(j, (j+1) % n, n+(j+1) % n, n+j) for j in range(n)]+[tuple(range(n, 2*n))], dk, e, False)
            if hollow is not True: lid = mesh('lid', [(*p, 0) for p in c], [tuple(range(n))], red, e, False); lid['nobake'] = 1; t = hollow[0]+(hollow[1]-hollow[0])*i/3; keys(lid, 'location', [(t-.1, (0,0,H+.002)), (t, (0,0,H+.002)), (t+.45, (0,0,H-D_+.02))])
        e['CH'] = 1
    HP = []
    for r, (uu, side) in enumerate(((0,0), (.07,1), (.07,-1), (.30,1), (.30,-1), (.58,1), (.58,-1))):
        for k, z in enumerate(np.linspace(.14, H-.14, 13)):
            z = z+(.045 if r % 2 else 0); s = z/H; S = sect(s); Q = sect(s, .01); j = int(np.argmin(np.abs(_u-uu))); j = j if side >= 0 else K_-j; p, d = S[j % K_], (Q[j % K_]-S[j % K_])/.01; HP.append((r, np.array([*p, z]), np.array([*d, 0])))
    if holes is not None:
        dk = simple('#120c08', .7, name='hole')
        for r, p, d in HP:
            h = cyl('hol', tuple(p-d*.012), tuple(p+d*.004), .0165, dk, e, 12, 0); h['nobake'] = 1
            if holes is not True: pop(h, holes[r]+(p[2]/H)*.22, .2, 1)
    # platform and root
    M = metal('#c9a27c', .40) if ghost else M; box('plt', (1.12,.86,.10), (0,0,-.05), M, e, .025); [box('rt', (w,.70,.13), (0,0,-.165-.13*i), M, e, .04) for i, w in enumerate((.62,.44,.50,.32))]; return e, HP
def flowline(side, z, off, H=1.75, z0=.62, lead=1.1, trail=1.2, u0=0.0):
    """3D points of gas passing the blade on one side at distance off"""
    s = min(1, z/H); S = sect(s, off); j = list(range(26)) if side > 0 else [0]+list(range(K_-1, 25, -1))+[25]; P = [(*S[i], z+z0) for i in j if _u[i if i < 26 else K_-i] >= u0]
    if u0 == 0 and lead: P = [(S[0][0]-lead, S[0][1]*.6, z+z0), (S[0][0]-lead*.5, S[0][1]*.8, z+z0)]+P
    e = np.array(P[-1]); return P+[tuple(e+np.array([trail*.5, -.24*trail, 0])), tuple(e+np.array([trail, -.42*trail, 0]))]
def seeth(col='#66c8ff', lo=.10, hi=.67, k=1.15, name='on'):
    """x-ray shell: clear in the middle, bright at the edges; no random alpha"""
    n = N('skn'); n.n.remove(n.b); lw = n.add('LayerWeight'); lw.inputs[0].default_value = .45; vl = n.add('Value'); vl.name = 'on'; vl.outputs[0].default_value = 1.0; al = n.math('MULTIPLY', vl.outputs[0], n.math('ADD', lo, n.math('MULTIPLY', lw.outputs[1], hi))); em = n.add('Emission'); n.set(em.inputs[0], srgb(col)); n.set(em.inputs[1], n.math('MULTIPLY', al, k)); tr = n.add('BsdfTransparent'); n.l.new(n.math('SUBTRACT', 1.0, al), tr.inputs[0]); ad = n.add('AddShader'); n.l.new(em.outputs[0], ad.inputs[0]); n.l.new(tr.outputs[0], ad.inputs[1]); n.l.new(ad.outputs[0], n.out.inputs[0]); n.m['cln'] = 1; n.m['fog'] = 1; return quiet(n.m)

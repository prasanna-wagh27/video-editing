"""cars from the petrol-pump reel (tarun-udyojak), usable without its sets"""
from lib import *
PI = math.pi
CHROME = lambda: simple('#c9ccd0', .16, 1.0, name='chr'); BLACK = lambda r=.5: simple('#101214', r, name='blk%s' % r); DGL = lambda: simple('#0c1216', .04, coat=1, spec=.8, name='dgl')
def loft(name, secs, fn, mats, parent=None, sub=2):
    """secs: [(x, [(y,z) half ring bottom centre -> top centre])]; mirrored. fn(ix, ir, x, y, z) -> material index of a quad"""
    V, F, M = [], [], []; n = len(secs[0][1]); full = 2*n-2
    for x, p in secs: V += [(x, y, z) for y, z in p]+[(x, -y, z) for y, z in reversed(p[1:-1])]
    k = len(secs)
    for i in range(k-1):
        for j in range(full):
            a, b = i*full+j, i*full+(j+1) % full; q = (a, b, b+full, a+full); F.append(q); c = sum((Vector(V[t]) for t in q), Vector())/4; r = j if j < n-1 else full-1-j; M.append(fn(i, r, c.x, c.y, c.z))
    F += [tuple(range(full)), tuple(range(k*full-1, (k-1)*full-1, -1))]; M += [fn(0, -1, secs[0][0], 0, 0), fn(k-2, -1, secs[-1][0], 0, 0)]
    me = D().meshes.new(name); me.from_pydata(V, [], F); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', M); me.polygons.foreach_set('use_smooth', [True]*len(F)); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = link(D().objects.new(name, me), parent)
    if sub: m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = sub
    return o
def itp(x, tab): xs = [t[0] for t in tab]; return float(np.interp(x, xs, [t[1] for t in tab]))
def ell(name, loc, r, m, parent, seg=24, rot=(0,0,0)):
    o = revolve(name, [(.001,-1)]+[(math.cos(t), math.sin(t)) for t in np.linspace(-1.35, 1.35, 11)]+[(.001,1)], m, parent, seg, loc, rot, axis='Z', angle=80); o.scale = r; return o
def wheel(parent, x, y, R, w, side, rim='#b9bdc1'):
    h = empty('wh', (x,y,R), parent); TY = simple('#151515', .85, name='ty'); RM = simple(rim, .28, .85, name='rm'+rim); hw = w/2; rr = R*.68
    revolve('t', [(rr,-hw*.8),(rr+.02,-hw*.95),(R*.90,-hw),(R*.985,-hw*.72),(R,0),(R*.985,hw*.72),(R*.90,hw),(rr+.02,hw*.95),(rr,hw*.8)], TY, h, 48); revolve('r', [(rr,-hw*.8),(rr-.012,-hw*.70),(rr-.02,0),(rr-.012,hw*.70),(rr,hw*.8)], RM, h, 48); revolve('bk', [(.001,-side*hw*.05),(rr,-side*hw*.05)], simple('#1b1c1e', .7, name='rbk'), h, 32)
    for i in range(5):
        a = i*2*PI/5; c, s = math.cos(a), math.sin(a); box('sp', (rr*.98,.022,.052), (c*rr*.5,side*hw*.55,s*rr*.5), RM, h, .008, rot=(0,-a,0))
    revolve('hb', [(.001,0),(.055,0),(.05,side*.03),(.001,side*.035)], RM, h, 20, (0,side*hw*.55,0)); return h
def car(loc=(0,0,0), rot=0, col='#e9ebec', kind='hatch', plate='MH 12 KR 4071', lamp=0.0, baked=True):
    """nose along +x. returns (empty, wheel hubs)"""
    e = empty('car', loc, None, (0,0,rot)); b = empty('cb', (0,0,0), e); P_ = simple(col, .22, coat=1, name='cp'+col); GL = DGL(); K = BLACK(.55); suv = kind == 'suv'; sed = kind == 'sedan'
    L = {'hatch':1.86,'suv':2.12,'sedan':2.16}[kind]; up = .16 if suv else 0; W = .90 if suv else .845; Rw = .345 if suv else .295; ax = (L-.66, -(L-.68)); hb = {'hatch':.0,'suv':.06,'sedan':.0}[kind]
    zt = [(-L,.80),(-L+.05,.93),(-L+.22,.985 if not sed else .96),(-.4,.955),(.62,.93),(.95,.90),(L-.55,.835),(L-.25,.755),(L-.08,.665),(L,.56)]
    wt = [(-L,.70),(-L+.08,.80),(-L+.35,.95),(-.9,1.0),(.8,1.0),(L-.5,.965),(L-.22,.88),(L-.07,.76),(L,.62)]; zb = [(-L,.36),(-L+.10,.27),(-L+.4,.20),(L-.45,.20),(L-.12,.235),(L,.33)]
    xs = [-L,-L+.04,-L+.14,-L+.32,-L+.6,-1.0,-.6,-.2,.2,.62,.95,L-.66,L-.42,L-.24,L-.11,L-.035,L]; S = []
    for x in xs: w = W*itp(x, wt); t = itp(x, zt)+up+hb*(x > .7); z0 = itp(x, zb)+up*.75; m = (t-z0); S.append((x, [(0,z0),(w*.60,z0),(w*.93,z0+.015),(w*.985,z0+m*.16),(w,z0+m*.40),(w*.998,z0+m*.62),(w*.965,t-.085),(w*.915,t-.018),(w*.80,t+.008),(w*.42,t+.024),(0,t+.028)]))
    bd = loft('body', S, lambda i, r, x, y, z: 1 if 0 <= r <= 2 else 0, (P_, K), b, 2)
    for x in ax:   # wheel arches
        c = cyl('cut', (x,-1.4,Rw+.015), (x,1.4,Rw+.015), Rw+.065, K, None, 40, 0); c.hide_render = True; c.hide_viewport = False; m = bd.modifiers.new('w', 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; c['cut'] = 1; c['nobake'] = 1; c.parent = b
        for s in (-1, 1): shell('al', [(x+(Rw+.066)*math.cos(t), Rw+.015+(Rw+.066)*math.sin(t)) for t in np.linspace(-.25, PI+.25, 20)], s*(W-.32), s*(W*.985), .012, K, b, 0)
    r1 = {'hatch':-L+.10,'suv':-L+.08,'sedan':-1.42}[kind]; H = 1.50+(.26 if suv else 0)-(.03 if sed else 0); b0 = .90+up
    top = [(r1,b0+.03),(r1+.10,b0+.19),(r1+(.30 if not sed else .55),H-.07),(r1+(.62 if not sed else .95),H),(-.25,H+.012),(.10,H-.015),(.34,H-.10),(1.02,b0+.02)] if not suv else [(r1,b0+.05),(r1+.06,b0+.30),(r1+.17,H-.06),(r1+.45,H),(-.1,H+.01),(.22,H-.02),(.44,H-.12),(1.02,b0+.05)]
    S = []; xs = sorted({r1, r1+.05, r1+.12, r1+.22, r1+.36, r1+.55, r1+.85, -.62, -.36, -.30, 0, .16, .34, .55, .76, .92, 1.02})
    for x in xs: t = max(itp(x, top), b0+.02); f = (t-b0)/(H-b0); wb = W*.925*(1-.05*max(0,-x-.9)); wr = wb-.175*f; S.append((x, [(0,b0-.06),(wb*.9,b0-.06),(wb,b0-.02),(wb-.01,b0+.03*f),(wb-.095*f,b0+(t-b0)*.52),(wr+.012,t-.085*f),(wr-.030*f,t-.022*f),(wr-.10*f,t),(wr*.45,t+.022*f),(0,t+.028*f)]))
    def gm(i, r, x, y, z):
        if r < 0 or r <= 2: return 0
        if 3 <= r <= 4:
            if x < r1+.16 or x > .80: return 0
            return 2 if abs(x+.33) < .05 or (abs(x-(r1+.72)) < .07 and not suv and not sed) or (suv and abs(x+1.12) < .06) else 1
        if r >= 7 and (x > .25 or x < r1+(.45 if not sed else .72)): return 1
        return 0
    loft('gh', S, gm, (P_, GL, K), b, 2)
    LH = simple('#eef3f6', .06, coat=1, emit='#fff3d8', es=.35+9*lamp, name='hl%.1f' % lamp); LT = simple('#a50f0c', .12, coat=1, emit='#ff1a0a', es=.5+4*lamp, name='tl%.1f' % lamp); nx = L-.17
    for s in (-1, 1):
        ell('hl', (nx+.022,s*W*.715,.668+up*1.15), (.20,.150,.078), LH, b, rot=(0,.28,s*-.42)); ell('hlb', (nx-.012,s*W*.70,.660+up*1.15), (.205,.152,.088), K, b, rot=(0,.28,s*-.42)); ell('fg', (L-.10,s*W*.62,.40+up), (.05,.06,.04), LH, b)
        ell('tl', (-L+.10,s*W*.80,.86+up*(1.2)), (.11,.10,.16 if not suv else .22), LT, b, rot=(0,0,s*.35)); ell('mr', (.80,s*(W+.085),1.01+up), (.075,.105,.070), P_, b); box('ms', (.05,.12,.03), (.80,s*(W-.02),.975+up), K, b, .01)
        for x in (.80,-.30,-1.12 if not sed else -1.2): tube('dl', [(x+.02,s*W*1.0,.36+up),(x+.0,s*W*1.004,.60+up),(x-.01,s*W*.985,.86+up*1.0)], .0045, K, b, 2)
        for x in (-.10,-.92): box('dh', (.17,.022,.026), (x,s*(W*.992),.80+up), CHROME() if sed or suv else P_, b, .010)
        box('sk', (2*(L-1.05),.03,.07), (0,s*W*.985,.285+up*.8), K, b, .012)
        if suv: tube('rr', [(-1.35,s*.60,H+.045),(-1.2,s*.60,H+.075),(.0,s*.60,H+.075),(.15,s*.60,H+.03)], .014, CHROME(), b)
    ell('gr', (L-.045,0,.56+up), (.045,W*.48,.055), K, b); ell('gl', (L-.03,0,.365+up), (.055,W*.55,.085), K, b); tube('gc', [(L-.02,-W*.42,.60+up),(L+.006,0,.605+up),(L-.02,W*.42,.60+up)], .008, CHROME(), b)
    for x, r in ((L+.018,PI/2),(-L-.018,-PI/2)): box('np', (.012,.46,.105), (x,0,.445+up if x > 0 else .60+up), simple('#f2f1ec', .5, name='npw'), b, .004); label(plate, .075, (x+math.copysign(.008, x),0,.445+up if x > 0 else .60+up), (PI/2,0,r), '#111111', b, fn='Anek-700.ttf')
    hubs = [wheel(e, x, s*(W-.10), Rw, .20, s) for x in ax for s in (-1, 1)]
    if baked: bake(e); [D().objects.remove(o) for o in list(D().objects) if o.get('cut')]
    return e, hubs

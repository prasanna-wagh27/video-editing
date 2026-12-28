"""PBR surfaces made in code. Every set starts as ONE tileable height field; colour, normal, roughness and ambient occlusion are all derived from it.
maps are written once to assets/pbr/<key>_{height,color,normal,rough,ao}.png (not committed: they rebuild in seconds).  LOOK=flat env var = plain colours, no maps."""
import sys, os, hashlib, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../jcb-hisab/blender'))
from lib import *
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets/pbr'); FLAT = os.environ.get('LOOK') == 'flat'; S = 1024
# ------------------------------------------------------------------ height building blocks (all tile)
def nz(seed, beta=2.0, lo=1, hi=512, ax=1.0, ay=1.0):
    """power-law noise 0..1; lo/hi = band in cycles per tile, ax/ay stretch it"""
    f = np.fft.fftfreq(S)*S; X, Y = np.meshgrid(f*ax, f*ay); k = np.hypot(X, Y); a = np.where((k >= lo) & (k <= hi), np.maximum(k, 1e-6)**(-beta/2), 0); y = np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(S, S)))*a).real; return np.clip(y/(y.std()+1e-9)/6+.5, 0, 1)
def cells(n, seed):
    """periodic voronoi: distance to nearest and second nearest point (in cell sizes) and cell id"""
    p = np.random.default_rng(seed).uniform(0, S, (n, 2)); y, x = np.mgrid[0:S, 0:S]; d, i = cKDTree(p, boxsize=S).query(np.stack([x.ravel(), y.ravel()], 1), k=2, workers=2); c = S/np.sqrt(n); return d[:, 0].reshape(S, S)/c, d[:, 1].reshape(S, S)/c, i[:, 0].reshape(S, S)
def scratches(n, seed, L=(40, 300), ang=None, spread=3.14, w=1):
    import cv2
    r = np.random.default_rng(seed); im = np.zeros((S, S), np.uint8)
    for _ in range(n):
        x, y = r.uniform(0, S, 2); a = (ang or 0)+r.uniform(-spread, spread); l = r.uniform(*L); dx, dy = np.cos(a)*l, np.sin(a)*l; v = int(r.uniform(60, 255))
        for ox in (-S, 0, S):
            for oy in (-S, 0, S): cv2.line(im, (int(x+ox), int(y+oy)), (int(x+dx+ox), int(y+dy+oy)), v, w, cv2.LINE_AA)
    return im/255.
sm = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); C3 = lambda h: np.array(srgb(h)[:3]); lerp = lambda a, b, t: a+(b-a)*t[..., None]; G = lambda x, s: gaussian_filter(x, s, mode='wrap')
# ------------------------------------------------------------------ height -> maps
def write(key, H, depth, size, col, rough, ao_k=1.0):
    """H 0..1, depth = metres between 0 and 1, size = metres per tile; col(H, ao) -> linear rgb, rough(H, ao) -> 0..1"""
    from PIL import Image
    os.makedirs(OUT, exist_ok=True); px = size/S; h = H*depth; gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*px); gy = -(np.roll(h, -1, 0)-np.roll(h, 1, 0))/(2*px); n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    o = sum(np.clip(G(h, s)-h, 0, None)/(s*px)*w for s, w in ((2, .5), (6, .9), (18, 1.2), (50, 1.2))); ao = np.exp(-o*1.6*ao_k); c = np.clip(col(H, ao), 0, 1); c = np.where(c <= .0031308, c*12.92, 1.055*c**(1/2.4)-.055); q = lambda a: (np.clip(a, 0, 1)*255+.5).astype(np.uint8)
    for nm, a in (('height', H), ('color', c), ('normal', n*.5+.5), ('rough', rough(H, ao)), ('ao', ao)): t = f'{OUT}/{key}_{nm}.{os.getpid()}.tmp.png'; Image.fromarray(q(a)).save(t, compress_level=1); os.replace(t, f'{OUT}/{key}_{nm}.png')   # atomic: several renders may start together
# ------------------------------------------------------------------ the surfaces: each returns H, depth, size, col, rough
def paint(c, wear=.35, seed=1):
    """machine paint: orange peel, dents, chips down to primer and bare steel"""
    peel = nz(seed, .6, 60, 200); dent = nz(seed+1, 2.6, 2, 14); chip = nz(seed+2, 1.8, 5, 260); th = .955-.13*wear; ch = sm(chip, th, th+.03); core = sm(chip, th+.045, th+.07); scr = scratches(int(110*wear), seed+3, (30, 220)); b = C3(c)
    H = np.clip(.62+.05*(peel-.5)+.30*(dent-.5)-.34*ch-.18*core-.12*scr, 0, 1); fade = nz(seed+4, 2.2, 1, 9)
    def col(H, ao): o = lerp(b*.90, np.clip(b*1.08+.01, 0, 1), fade); o = lerp(o, b*.5+.12, scr*.5); o = lerp(o, C3('#5c4a40'), ch); return lerp(o, C3('#7a4a2c'), core)
    return H, .0016, 1.1, col, lambda H, ao: .30+.10*(fade-.5)+.35*ch+.12*core+.18*scr+.15*(1-ao)
def steel(c='#8a8a88', rust=.35, seed=11, ang=None, dark='#5b3a26'):
    """bare plate polished by the load: long scratches, dents, rust sitting in the low spots"""
    d = nz(seed, 2.4, 2, 26); g = nz(seed+1, 1.0, 40, 400); s1 = scratches(900, seed+2, (60, 420), ang, .22 if ang is not None else 3.14); H = np.clip(.60+.55*(d-.5)+.10*(g-.5)-.16*s1, 0, 1); b = C3(c); r = sm(G(H, 4), .66-.0, .36)*sm(nz(seed+3, 1.7, 3, 200), .52-.30*rust, .78-.30*rust)
    return H, .004, 1.6, lambda H, ao: lerp(lerp(b*.75, b*1.15, nz(seed+4, 1.6, 3, 200)), C3(dark), r)*(1-.0*ao[..., None]), lambda H, ao: .30+.45*r+.12*s1+.10*(g-.5)
def cast(c='#17181a', seed=21):
    """chassis black: sand-cast grain with oil-dirt in the pits"""
    g = nz(seed, .9, 30, 420); b = nz(seed+1, 2.2, 3, 30); H = np.clip(.5+.42*(g-.5)+.5*(b-.5), 0, 1); k = C3(c); return H, .0022, .8, lambda H, ao: lerp(C3('#3a2f26'), k*1.15, sm(H, .25, .55)), lambda H, ao: .78-.28*sm(H, .35, .7)
def rubber(seed=31):
    g = nz(seed, .7, 60, 480); b = nz(seed+1, 1.8, 5, 60); cr = scratches(260, seed+2, (10, 60)); H = np.clip(.6+.35*(g-.5)+.3*(b-.5)-.25*cr, 0, 1); return H, .0018, .6, lambda H, ao: lerp(C3('#4b4037'), C3('#1b1b1c'), sm(H, .30, .56)), lambda H, ao: .92-.20*sm(H, .45, .75)
def checker(c='#a3a5a6', seed=41):
    """checker plate: raised lozenges alternating at 45 degrees, worn bright on top"""
    y, x = np.mgrid[0:S, 0:S]/S*8; H = np.zeros((S, S))
    for ox, oy, a in ((0, 0, .785), (.5, .5, -.785)):
        u = (x+ox) % 1-.5; v = (y+oy) % 1-.5; p = u*np.cos(a)+v*np.sin(a); q = -u*np.sin(a)+v*np.cos(a); H = np.maximum(H, sm(1-np.sqrt((p/.40)**2+(q/.115)**2), 0, .35))
    g = nz(seed, 1.2, 10, 300); H = np.clip(.12+.75*H+.12*(g-.5), 0, 1); b = C3(c); return H, .0035, .34, lambda H, ao: lerp(C3('#54473c'), b, sm(H, .10, .62)), lambda H, ao: .72-.42*sm(H, .2, .85)
def mesh_(seed=51):
    """expanded-metal grille"""
    y, x = np.mgrid[0:S, 0:S]/S*12; y = y*2; r = np.floor(y); u = (x+.5*(r % 2)) % 1-.5; v = y % 1-.5; d = np.maximum(np.abs(u)*1.0+np.abs(v)*.5, np.abs(v)); H = sm(d, .30, .40); return H, .010, .30, lambda H, ao: lerp(C3('#020202'), C3('#33363a'), H), lambda H, ao: .85-.45*H
def soil(c='#94674a', c2='#6b4630', seed=61, peb=.32):
    """murum road: packed fines, crumbs and half-buried pebbles"""
    f = nz(seed, 1.9, 2, 400); d, d2, i = cells(1500, seed); r = np.random.default_rng(seed); on = (r.uniform(size=1500) < peb*.55)[i]; R = r.uniform(.22, .50, 1500)[i]; p = np.where(on, np.sqrt(np.clip(1-(d/R)**2, 0, 1)), 0); e, e2, j = cells(16000, seed+1); q = np.where((r.uniform(size=16000) < .45)[j], np.sqrt(np.clip(1-(e/.42)**2, 0, 1)), 0)
    H = np.clip(.18+.50*f+.34*p+.09*q, 0, 1); hue = r.uniform(size=1500)[i]; g = nz(seed+4, 1.4, 4, 300)
    def col(H, ao): o = lerp(C3(c2), C3(c), sm(f*.7+g*.3, .30, .70)); o = lerp(o, o*1.25+.02, q*.5); return lerp(o, lerp(C3('#7b6452'), C3('#a99683'), hue), sm(p, .15, .5)*.85)
    return H, .034, 2.6, col, lambda H, ao: np.clip(.96-.16*sm(p, .2, .7)-.05*q, 0, 1)
def gravel(c='#8c8a86', seed=71, n=1300, size=1.3):
    """crushed aggregate: three layers of faceted stones"""
    H = np.zeros((S, S)); T = np.zeros((S, S)); r = np.random.default_rng(seed)
    for k, (m, z) in enumerate(((n//3, .0), (n//2, .16), (n, .30))):
        d, d2, i = cells(m, seed+k); y, x = np.mgrid[0:S, 0:S]; ti = r.uniform(-1, 1, (m, 2))[i]; e = sm(d2-d, .02, .30); top = z+.42*e*(.65+.35*r.uniform(size=m)[i])+.05*e*np.sin(ti[..., 0]*9+x*ti[..., 0]*.05+y*ti[..., 1]*.05); u = top*(r.uniform(size=m) < (.8 if k else 1.))[i]; t = r.uniform(size=m)[i]; T = np.where(u > H, t, T); H = np.maximum(H, u)
    H = np.clip(H+.06*(nz(seed+9, 1.0, 40, 400)-.5), 0, 1); b = C3(c); return H, .045, size, lambda H, ao: lerp(b*.55, b*1.35, T)*(.45+.55*sm(H, .1, .5))[..., None], lambda H, ao: .92-.14*T
def stone(c='#a29e97', seed=81):
    f = nz(seed, 2.2, 2, 300); d, d2, i = cells(60, seed); r = np.random.default_rng(seed).uniform(size=60)[i]; H = np.clip(.3+.5*f+.25*r*sm(d2-d, 0, .12), 0, 1); b = C3(c); return H, .012, .6, lambda H, ao: lerp(b*.7, b*1.25, nz(seed+2, 1.2, 4, 400)), lambda H, ao: .93-.1*H
def asphalt(seed=91):
    d, d2, i = cells(9000, seed); r = np.random.default_rng(seed); s = sm(d2-d, .03, .35)*(.5+.5*r.uniform(size=9000)[i]); w = nz(seed+1, 2.4, 1, 12); ck = nz(seed+2, 1.6, 3, 90); cr = 1-sm(np.abs(ck-.5), .0, .006)*1.0; cr = cr*sm(w, .55, .75); t = r.uniform(size=9000)[i]
    H = np.clip(.35+.35*s+.2*(w-.5)-.30*cr, 0, 1); return H, .008, 2.4, lambda H, ao: lerp(C3('#2a2927'), lerp(C3('#4a4845'), C3('#77736d'), t), s*.75)*(1-.6*cr[..., None])*(.85+.3*w[..., None]), lambda H, ao: .92-.18*s
def concrete(c='#a7a29a', seed=101):
    f = nz(seed, 2.0, 2, 420); d, d2, i = cells(500, seed); pit = np.where((np.random.default_rng(seed).uniform(size=500) < .35)[i], np.clip(1-(d/.12)**2, 0, 1), 0); st = nz(seed+1, 2.2, 1, 30, 1.0, .25); H = np.clip(.65+.35*(f-.5)-.5*pit, 0, 1); b = C3(c); return H, .005, 1.8, lambda H, ao: lerp(b*.72, b*1.12, f)*(.80+.35*st[..., None]), lambda H, ao: .90-.12*f
def wood(c='#a9713f', c2='#5f3a1e', seed=111):
    """planed timber along u: growth rings, pores, a few knots"""
    y, x = np.mgrid[0:S, 0:S]/S; w = nz(seed, 2.2, 1, 60, 9.0, 1.0); ring = .5+.5*np.sin(2*np.pi*(y*11+(w-.5)*2.6)); ring = ring**1.6; fib = nz(seed+1, 1.0, 20, 420, 22, 1.0); por = sm(nz(seed+2, .8, 40, 460, 16, 1.0), .70, .78); H = np.clip(.62+.22*(ring-.5)+.22*(fib-.5)-.35*por, 0, 1); return H, .0016, .9, lambda H, ao: lerp(C3(c2), C3(c), np.clip(.22+ring*.34+(fib-.5)*.9+.2, 0, 1))*(1-.45*por[..., None]), lambda H, ao: .42+.25*(1-ring)*.6+.25*por
def paper(c='#f1ead6', seed=121):
    f = nz(seed, 1.2, 10, 420); w = nz(seed+1, 2.8, 1, 8); H = np.clip(.5+.35*(f-.5)+.4*(w-.5), 0, 1); b = C3(c); return H, .0007, .5, lambda H, ao: lerp(b*.90, b*1.03, f*.5+w*.5), lambda H, ao: .86+.06*f
def cloth(c='#a3201c', seed=131):
    """woven cover"""
    y, x = np.mgrid[0:S, 0:S]/S*96*np.pi; a, b_ = np.abs(np.sin(x)), np.abs(np.sin(y)); k = (np.floor(x/np.pi)+np.floor(y/np.pi)) % 2; H = np.clip(np.where(k > 0, a*(.6+.4*b_), b_*(.6+.4*a))*.8+.2*(nz(seed, 1.4, 4, 200)-.3), 0, 1); b = C3(c); return H, .0010, .16, lambda H, ao: lerp(b*.45, b*1.1, H), lambda H, ao: .95-.15*H
KINDS = dict(paint=paint, steel=steel, cast=cast, rubber=rubber, checker=checker, mesh=mesh_, soil=soil, gravel=gravel, stone=stone, asphalt=asphalt, concrete=concrete, wood=wood, paper=paper, cloth=cloth)
def maps(kind, *a, **k):
    key = kind+'_'+hashlib.md5(repr((a, sorted(k.items()))).encode()).hexdigest()[:8]
    if not os.path.exists(f'{OUT}/{key}_ao.png'): H, dep, size, c, r = KINDS[kind](*a, **k); write(key, H, dep, size, c, r)
    sz = f'{OUT}/{key}.size'
    if not os.path.exists(sz): open(sz+str(os.getpid()), 'w').write(str(KINDS[kind](*a, **k)[2])); os.replace(sz+str(os.getpid()), sz)
    return key, float(open(sz).read())
FLATC = dict(steel='#8a8a88', cast='#17181a', rubber='#1b1b1c', checker='#a3a5a6', mesh='#0c0d0e', soil='#94674a', gravel='#8c8a86', stone='#8f8c87', asphalt='#4a4845', concrete='#a7a29a', wood='#a9713f', paper='#f1ead6', cloth='#a3201c')
# ------------------------------------------------------------------ height maps -> Cycles material (UVs in metres / tile size come from uvbox)
def P(kind, *a, metal=0.0, coat=0.0, dust=0.0, top=2.4, dcol='#9a7250', nstr=1.0, ao=1.0, spec=.5, scale=1.0, extra=None, post=None, **k):
    """the one entry point: P('paint', '#1f6fb5', dust=.5)"""
    def f():
        if FLAT: n = N(kind); n.p(Base_Color=srgb(a[0] if a else k.get('c', FLATC.get(kind, '#888888'))), Roughness=.6); return n.m   # stage 1: shape only
        key, size = maps(kind, *a, **k); n = N(kind); uv = n.coord('UV'); T = lambda s, c=False: n.tex(f'{OUT}/{key}_{s}.png', uv, c).outputs[0]
        A = T('ao'); c = n.mix(ao, T('color', True), A, 'MULTIPLY'); r = T('rough'); m = metal
        if extra: c, r = extra(n, c, r)
        if dust:   # road dust: thicker low on the machine, on upward faces and in the recesses the AO map marks
            g = n.add('NewGeometry'); s = n.add('SeparateXYZ'); n.l.new(g.outputs['Position'], s.inputs[0]); z = n.add('SeparateXYZ'); n.l.new(g.outputs['Normal'], z.inputs[0]); o = n.coord('Object'); n1 = n.noise(1.7, 6, .65, o); n2 = n.noise(24, 4, .7, o)
            low = n.math('SUBTRACT', 1.0, n.math('DIVIDE', s.outputs[2], top), True); d = n.math('ADD', n.math('MULTIPLY', low, n.math('ADD', n1, .25)), n.math('MULTIPLY', n.math('MAXIMUM', z.outputs[2], 0.0), .34)); d = n.math('ADD', d, n.math('MULTIPLY', n.math('SUBTRACT', 1.0, A), .5)); d = n.math('MULTIPLY', d, n.math('ADD', n.math('MULTIPLY', n2, .9), .45)); d = n.math('MULTIPLY', n.ramp(d, .18, .80), dust, True)
            c = n.mix(d, c, srgb(dcol)); r = n.math('ADD', r, n.math('MULTIPLY', d, .5), True); m = n.math('MULTIPLY', metal, n.math('SUBTRACT', 1.0, d)) if metal else 0.0
        n.p(Base_Color=c, Roughness=r, Metallic=m, Coat_Weight=coat, Coat_Roughness=.10, Specular_IOR_Level=spec, Normal=n.nmap(T('normal'), nstr)); n.m['pbr'] = size*scale
        if post: post(n)
        return n.m
    return mat(('P', kind, a, metal, coat, dust, top, dcol, nstr, ao, spec, scale, extra and extra.__name__, post and post.__name__, tuple(sorted(k.items()))), f)
def uvbox():
    """metre-true UVs for every mesh that carries a P() material: each face is projected along its dominant axis, so tangents (and the normal maps) are correct"""
    done = set()
    for o in list(D().objects):
        if o.type != 'MESH' or o.data.name in done or o.get('uvok'): continue
        me = o.data; done.add(me.name); sz = np.array([(m.get('pbr', 0) if m else 0) for m in me.materials] or [0.0], np.float32)
        if not sz.any() or not len(me.polygons): continue
        np_, nl = len(me.polygons), len(me.loops); q = np.empty(np_*3, np.float32); me.polygons.foreach_get('normal', q); ax = np.abs(q.reshape(-1, 3)).argmax(1); mi = np.empty(np_, np.int32); me.polygons.foreach_get('material_index', mi); lt = np.empty(np_, np.int32); me.polygons.foreach_get('loop_total', lt); ls = np.empty(np_, np.int32); me.polygons.foreach_get('loop_start', ls)
        pl = np.empty(nl, np.int32); pl[np.concatenate([np.arange(a, a+b) for a, b in zip(ls, lt)]) if (np.diff(ls) != lt[:-1]).any() else np.arange(nl)] = np.repeat(np.arange(np_), lt); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', co); p = co.reshape(-1, 3)[vi]*(np.abs(np.array(o.scale, np.float32)) if me.users == 1 else 1); a = ax[pl]; s = sz[np.clip(mi, 0, len(sz)-1)][pl]
        uv = np.where((a == 0)[:, None], p[:, [1, 2]], np.where((a == 1)[:, None], p[:, [0, 2]], p[:, [0, 1]])); L = me.uv_layers.active or me.uv_layers.new(); old = np.empty(nl*2, np.float32); L.data.foreach_get('uv', old); old = old.reshape(-1, 2); L.data.foreach_set('uv', np.where((s > 0)[:, None], uv/np.maximum(s, 1e-6)[:, None], old).astype(np.float32).ravel())
if __name__ == '__main__':   # contact sheet: height, colour, normal, roughness, ao for every surface
    from PIL import Image
    import time; rows = []
    for k, a in (('paint', ('#1f6fb5',)), ('steel', ()), ('cast', ()), ('rubber', ()), ('checker', ()), ('mesh', ()), ('soil', ()), ('gravel', ()), ('stone', ()), ('asphalt', ()), ('concrete', ()), ('wood', ()), ('paper', ()), ('cloth', ())):
        t = time.time(); key, s = maps(k, *a); rows.append(np.concatenate([np.array(Image.open(f'{OUT}/{key}_{m}.png').convert('RGB').resize((200, 200), Image.LANCZOS)) for m in ('height', 'color', 'normal', 'rough', 'ao')], 1)); print(k, round(time.time()-t, 1), 's')
    n = len(rows)//2; Image.fromarray(np.concatenate([np.concatenate(rows[:n], 0), np.concatenate(rows[n:], 0)], 1)).save(sys.argv[1])

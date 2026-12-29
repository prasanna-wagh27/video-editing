"""Props of the vadapav-brand reel 'Chatka': vada, pav, chilli, butter paper, chilli-logo, desk box, bag, oil kadhai, the 100 sq ft glass counter, scooter, clock, stamps.
Table-top props in metres; the counter is modelled at real size (3.05 m wide) and scaled where it is a miniature."""
import kit; from kit import *
from mathutils import noise as MN_
A8, HB, HS = 'Anek-800.ttf', 'Hind-Bold.ttf', 'Hind-SemiBold.ttf'
GREEN, LEAF, RED, INK = '#3f9b2f', '#2c7a24', '#c4261b', '#3a0c10'
def cream(): return pcoat(CREAM)
# ------------------------------------------------------------------ food
def _crust():
    def f():
        n = N('crust'); v = n.coord(); a = n.noise(38, 6, .62, v); b = n.noise(210, 4, .7, v); g = n.add('NewGeometry'); pt = n.ramp(g.outputs['Pointiness'], .44, .56)
        c = n.mix(n.ramp(a, .32, .68), srgb('#9c3f04'), srgb('#e8920c')); c = n.mix(n.math('MULTIPLY', n.ramp(b, .5, .8), .35), c, srgb('#ffbe2e')); c = n.mix(n.math('MULTIPLY', n.math('SUBTRACT', 1.0, pt), .35), c, srgb('#7a2f06'))
        n.p(Base_Color=c, Roughness=n.math('ADD', .30, n.math('MULTIPLY', a, .22)), Coat_Weight=.10, Coat_Roughness=.35); n.bump(n.math('ADD', n.math('MULTIPLY', a, .8), n.math('MULTIPLY', b, .7)), 1.0, .0022); return n.m
    return mat(('crust',), f)
MESH = {}
def _vmesh(seed, R=.031, sq=.80, cut=False):
    """craggy fried sphere: gram-flour skin with ridges, drips and loose boondi"""
    r = np.random.default_rng(seed); nu, nv = 110, 60; V = []
    for j in range(nv+1):
        p = PI*j/nv
        for i in range(nu):
            t = 2*PI*i/nu; d = Vector((math.sin(p)*math.cos(t), math.sin(p)*math.sin(t), -math.cos(p))); q = d*3.0+Vector((seed*3.1, 0, 0)); h = .070*MN_.noise(d*1.7+Vector((seed, 1, 0)))+.085*abs(MN_.noise(q*1.5))+.045*abs(MN_.noise(q*3.6))+.022*MN_.noise(q*8.5)
            V.append((d.x*R*(1+h), d.y*R*(1+h), d.z*R*sq*(1+h)))
    Fc = [(j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+(i+1) % nu, (j+1)*nu+i) for j in range(nv) for i in range(nu)]; V = np.array(V); m = 230; bv, bf = _blob_(.0017, .0012, .0009, 7, 5); d = r.normal(size=(m, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); P = d*np.array([R, R, R*sq])*1.045
    V2, F2 = kit._merge(bv, bf, kit._mats(kit._basis(d, r.uniform(0, 6.28, m), np.full(m, .3), r), P, r.uniform(.25, 1, m)**2*1.35+.3)); return np.concatenate([V, V2]), np.concatenate([np.array(Fc), F2+len(V)])
_blob_ = kit._blob
def vada(loc=(0,0,0), parent=None, seed=1, s=1.0, rot=(0,0,0)):
    k = 'vada%d' % (seed % 5)
    if k not in MESH or MESH[k] not in [m.name for m in D().meshes]: V, Fc = _vmesh(seed % 5+1); o = kit._obj(k, V, Fc, _crust(), parent); MESH[k] = o.data.name
    else: o = link(D().objects.new(k, D().meshes[MESH[k]]), parent)
    o.location = loc; o.scale = (s,)*3; o.rotation_euler = (rot[0], rot[1], rot[2]+seed*1.3); return o
def _bread(top=True):
    def f():
        n = N('pavtop' if top else 'pavbot'); v = n.coord(); s = n.add('SeparateXYZ'); n.l.new(v, s.inputs[0]); a = n.noise(26, 5, .6, v); b = n.noise(190, 4, .7, v); z = n.math('ADD', s.outputs[2], n.math('MULTIPLY', n.math('SUBTRACT', a, .5), .012))
        side = srgb('#efcb8c'); br = n.mix(a, srgb('#a8520f'), srgb('#cf7d24')); c = n.mix(n.ramp(z, .003, .017) if top else n.math('SUBTRACT', 1.0, n.ramp(z, .000, .006)), side, br); c = n.mix(n.math('MULTIPLY', n.ramp(z, .020, .034), .55 if top else 0), c, srgb('#7a340a'))
        n.p(Base_Color=c, Roughness=n.math('SUBTRACT', .62, n.math('MULTIPLY', n.ramp(z, .008, .025), .22)) if top else .7, Coat_Weight=.22 if top else 0, Coat_Roughness=.3); n.bump(n.math('ADD', n.math('MULTIPLY', a, .5), n.math('MULTIPLY', b, .35)), .35, .0012); return n.m
    return mat(('bread', top), f)
def _crumb():
    def f(): n = N('crumb'); v = n.coord(); a = n.noise(120, 5, .75, v); n.p(Base_Color=n.mix(a, srgb('#f1d9a8'), srgb('#fff3d6')), Roughness=.85); n.bump(n.ramp(a, .35, .65), .8, .0015); return n.m
    return mat(('crumb',), f)
def roll(top, h, L=.088, W=.080, parent=None, loc=(0,0,0), rot=(0,0,0), seed=1):
    """half a ladi pav: squircle footprint, soft dome (top) or rounded base"""
    e = empty('pav', loc, parent, rot); nu, nv = 64, 18; V = []
    sq = lambda t, a, b, p=3.2: (a*math.copysign(abs(math.cos(t))**(2/p), math.cos(t)), b*math.copysign(abs(math.sin(t))**(2/p), math.sin(t)))
    for j in range(nv+1):
        u = j/nv; q = u*PI/2; rr, z = (math.cos(q)**.52 if j < nv else 0, h*math.sin(q)**.92) if top else (max(0, 1-(1-u)**5*.16) if u < .55 else 1, h*u)
        if not top and j == 0: rr = .0
        if not top and j == 1: rr = .84; z = 0
        for i in range(nu): t = 2*PI*i/nu; x, y = sq(t, L/2*rr, W/2*rr); w = 1+.018*MN_.noise(Vector((math.cos(t)*1.6+seed*2, math.sin(t)*1.6, u*1.4))); V.append((x*w, y*w, z*w))
    mesh('r', V, [(j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+(i+1) % nu, (j+1)*nu+i) for j in range(nv) for i in range(nu)], _bread(top), e, True, angle=180)
    zc = -.0002 if top else h+.0002; C_ = [(0,0,zc)]+[(*sq(2*PI*i/nu, L/2*.985, W/2*.985), zc) for i in range(nu)]; mesh('c', C_, [(0, 1+i, 1+(i+1) % nu) for i in range(nu)], _crumb(), e, False); return e
def _goo(c1, c2, name, r=.25, grain=0):
    def f(): n = N(name); v = n.coord(); a = n.noise(160, 4, .6, v); n.p(Base_Color=n.mix(n.ramp(a, .35, .65), srgb(c1), srgb(c2)), Roughness=r, Coat_Weight=.5 if r < .5 else 0, Coat_Roughness=.15); n.bump(a, .4 if grain else .2, .0012); return n.m
    return mat(('goo', name), f)
CHUT = lambda: _goo('#2f7a1c', '#5cab2c', 'chutney'); LAL = lambda: _goo('#a81c08', '#e0461a', 'lalchutney', .85, 1); BUTTER = lambda: _goo('#ffdf6a', '#ffeb9a', 'butter', .12); TAM = lambda: _goo('#4a1608', '#7a2a10', 'tamarind', .12)
def smear(m, R=.040, z=.0, parent=None, seed=1, drip=.6, h=.0045, squish=.92):
    """sauce layer with drips running over the edge"""
    r = np.random.default_rng(seed); nu = 72; lobes = np.interp(np.arange(nu), np.linspace(0, nu, 15), np.append(q := r.uniform(0, 1, 14), q[0]))**2.2; V = [(0,0,z+h)]
    for k, (f, zz) in enumerate(((.5, h), (.86, h*.9), (1.0, h*.35), (1.02, -h*.5))):
        for i in range(nu): t = 2*PI*i/nu; d = lobes[i]*drip; V.append((R*f*(1+.06*d)*math.cos(t), R*squish*f*(1+.06*d)*math.sin(t), z+zz-(.016*d if k == 3 else .003*d if k == 2 else 0)))
    Fc = [(0, 1+i, 1+(i+1) % nu) for i in range(nu)]; Fc3 = [(1+k*nu+i, 1+k*nu+(i+1) % nu, 1+(k+1)*nu+(i+1) % nu, 1+(k+1)*nu+i) for k in range(3) for i in range(nu)]; return mesh('smear', V, Fc+Fc3, m, parent, True, angle=180)
def crumbs(n, R, z, m, parent=None, seed=1, s=.0011, H=.004, rin=0):
    """loose dry chutney / garlic bits"""
    r = np.random.default_rng(seed); q = np.sqrt(r.uniform((rin/R)**2, 1, n))*R; t = r.uniform(0, 6.28, n); P = np.stack([q*np.cos(t), q*np.sin(t), z+r.uniform(0, 1, n)**2*H], 1); bv, bf = _blob_(s, s*.8, s*.7, 6, 4); nr = r.normal(size=(n, 3)); nr /= np.linalg.norm(nr, axis=1, keepdims=True); V, Fc = kit._merge(bv, bf, kit._mats(kit._basis(nr, r.uniform(0, 6.28, n), np.full(n, .3), r), P, r.uniform(.5, 1.9, n))); return kit._obj('cr', V, Fc, m, parent)
def chilli(loc=(0,0,0), parent=None, L=.075, rot=(0,0,0), bend=.18, col=None, fried=False, r=None, seed=1):
    """green chilli hanging down local -Z from the stem at the origin"""
    e = empty('chl', loc, parent, rot); r = r or L*.092; n, k = 26, 18; V = []; ax = lambda u: Vector((bend*L*(u**2)*.9, 0, -L*u)); prof = lambda u: r*(min(1, (u+.02)/.10)**.5)*(1-max(0, u-.25)/.78)**.62
    for i in range(n+1):
        u = i/n; c = ax(u)
        for j in range(k): t = 2*PI*j/k; w = 1+(.10*MN_.noise(Vector((u*7+seed, math.cos(t), math.sin(t)))) if fried else .03*math.sin(u*14)); V.append((c.x+prof(u)*w*math.cos(t), c.y+prof(u)*w*math.sin(t), c.z))
    def f():
        q = N('chlm'+str(col)+str(fried)); v = q.coord(); a = q.noise(40 if fried else 14, 4, .6, v); c1, c2 = (('#c4261b','#e8472a') if col == 'red' else ('#2c7d1f','#58b033')); c = q.mix(a, srgb(c1), srgb(c2)); c = q.mix(q.math('MULTIPLY', q.ramp(q.noise(60, 4, .7, v), .52, .62), .75), c, srgb('#e8d9a0')) if fried else c
        q.p(Base_Color=c, Roughness=.34 if fried else .16, Coat_Weight=.8, Coat_Roughness=.10)
        if fried: q.bump(a, .5, .002)
        return q.m
    mesh('b', V, [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(n) for j in range(k)]+[tuple(range(k))], mat(('chl', col, fried), f), e, True, angle=180)
    g = simple('#6f9a34', .5, name='stem'); revolve('cp', [(.0001,.10*r*2),(r*.9,.05*r),(r*1.06,-.5*r),(r*.9,-.35*r)], g, e, 14, axis='Z', angle=180); tube('st', [(0,0,0),(-L*.02,0,L*.06),(-L*.06,0,L*.13)], r*.24, g, e, 2); return e
def vadapav(loc=(0,0,0), parent=None, rot=0, seed=1, s=1.0, garlic=False, chil=True, open_=0.0, parts=False):
    """the hero. open_ tips the lid back. returns empty (and its parts)"""
    e = empty('vp', loc, parent, (0,0,rot)); e.scale = (s,)*3; b = roll(False, .020, parent=e, seed=seed); g = empty('mid', (0,0,.0205), e); smear(TAM(), .0385, .0, g, seed+4, .35, .003); smear(CHUT(), .0375, .0022, g, seed, .85)
    v = vada((0,-.002,.0245), e, seed, 1.12); v.location.z = .0205+.025; t = empty('lidp', (0,.036,.0525), e, (.0,0,0)); u = roll(True, .038, parent=t, loc=(0,-.036,0), seed=seed+1); lm = smear(LAL(), .036, -.004, u, seed+2, .55, .003)
    crumbs(130, .043, .0225, LAL(), e, seed, H=.006, rin=.032)
    if garlic: smear(BUTTER(), .032, .0355, u, seed+7, 1.0, .0035, .9); crumbs(60, .026, .0385, simple('#f7e3a8', .5, name='garl'), u, seed, .0016, .002); crumbs(50, .030, .0375, simple('#3f8f2a', .5, name='cori'), u, seed+1, .0015, .002)
    t.rotation_euler = (-.06-open_,0,0)
    if chil: chilli((.058,-.020,.006), e, .070, (0,1.45,-.9), .16, fried=True, seed=seed)
    return (e, dict(bot=b, mid=g, vada=v, lid=t, top=u)) if parts else e
# ------------------------------------------------------------------ the mark: चटक + a green chilli as the last stroke
def _head(fn=A8):
    """shirorekha thickness and letter height of the font, as a share of its size"""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(f'{FD}/{fn}', 400); im = Image.new('L', (900, 900)); ImageDraw.Draw(im).text((100, 200), 'ट', font=f, fill=255); a = np.array(im) > 128; ys, xs = np.where(a); col = a[ys.min():, xs.min()+3]; return int(np.argmin(col))/400, (ys.max()-ys.min()+1)/400
def chil2d(d, x, y, L, w, c='#3f9b2f', hi='#7ccf4e', stem='#6f9a34'):
    """2D chilli hanging from (x, y)"""
    n = 40; ax = lambda u: (x+.20*L*u**2.0, y+L*u); hw = lambda u: w/2*(min(1, (u+.03)/.10)**.5)*(1-max(0, u-.22)/.80)**.62; l = [(ax(i/n)[0]-hw(i/n), ax(i/n)[1]) for i in range(n+1)]; r = [(ax(i/n)[0]+hw(i/n), ax(i/n)[1]) for i in range(n+1)]
    d.line([(x, y+2), (x-.05*L, y-.10*L), (x-.13*L, y-.17*L)], fill=stem, width=max(3, int(w*.26)), joint='curve'); d.polygon(l+r[::-1], fill=c); d.line([(ax(u)[0]-hw(u)*.42, ax(u)[1]) for u in np.linspace(.10, .62, 14)], fill=hi, width=max(2, int(w*.16)), joint='curve'); d.pieslice([x-w*.56, y-w*.36, x+w*.56, y+w*.50], 180, 360, fill=stem)
def logo2d(d, Fn, x, y, s, col=CREAM):
    """draws the mark with its left edge at x and the head line's top at y; s = font size. returns the right edge"""
    f = Fn(s, A8); b = d.textbbox((0, 0), 'चटक', font=f, anchor='ls'); d.text((x-b[0], y-b[1]), 'चटक', font=f, fill=col, anchor='ls'); th, hh = HEAD; x1 = x+b[2]-b[0]; cx = x1+s*.165; d.rectangle([x1-3, y, cx+s*.17, y+th*s-1], fill=col); chil2d(d, cx, y+th*s*.9, s*hh*.98, s*.20); return cx+s*.17
def logow(d, Fn, s): b = d.textbbox((0, 0), 'चटक', font=Fn(s, A8), anchor='ls'); return b[2]-b[0]+s*.335
HEAD = _head()
def logo_c(d, Fn, cx, y, s, col=CREAM): logo2d(d, Fn, int(cx-logow(d, Fn, s)/2), y, s, col)
def logo_png(name='logo', col=CREAM): return paint_png(name, (1000, 640), lambda d, Fn, im: logo_c(d, Fn, 500, 130, 520, col))
def logo3d(loc=(0,0,0), parent=None, h=.10, rot=(0,0,0), m=None, ext=None):
    """extruded, bevelled mark in local XY facing +Z, centred. returns empty, letters, head line, chilli"""
    e = empty('logo', loc, parent, rot); m = m or simple(CREAM, .28, coat=.6, name='logom'); L = []; x = 0; ext = ext or h*.075; th, hh = HEAD
    for g in 'चटक': o = ftext(g, 1.0, (0,0,0), (0,0,0), m, e, A8, 'LEFT', 0, 0); L.append(o)
    C.view_layer.update(); bb = [[(min(c[i] for c in o.bound_box), max(c[i] for c in o.bound_box)) for i in (0,1)] for o in L]; k = h/(bb[1][1][1]-bb[1][1][0]); T = th/hh*h
    for o, b in zip(L, bb): o.data.size = k; o.data.extrude = ext; o.data.bevel_depth = h*.012; o.data.bevel_resolution = 2; o.location = (x-b[0][0]*k, h/2-b[1][1]*k, 0); x += (b[0][1]-b[0][0])*k-h*.012
    s = h/hh; x1 = x+s*.335; bar = box('bar', (x1-x+h*.10,T,ext*2+h*.02), ((x+x1)/2-h*.05,h/2-T/2,0), m, e, h*.012); c = chilli((x+s*.165,h/2-T*.92,ext*.6), e, h*.92, (-PI/2,0,0), .20, r=s*.102); W = x1
    for o in L+[bar, c]: o.location.x -= W/2
    e['w'] = W; return e, L, bar, c
def tu(d, Fn, xy, s, col, anchor='mm'): d.text(xy, 'Tarun Udyojak', font=Fn(s, HB), fill=col, anchor=anchor)
def tag(parent, loc, rot=(PI/2,0,0), w=.06, col='#fff1d6', name='tuc'):
    """small printed Tarun Udyojak"""
    return decal(paint_png(name+col[1:], (900, 130), lambda d, Fn, im: tu(d, Fn, (450, 66), 118, col)), w, w*.1444, loc, rot, parent, .5)[0]
def sign(loc=(0,0,0), parent=None, w=1.5, h=.5, rot=(0,0,0), glow=0):
    """red board, brass frame, 3D mark"""
    e = empty('sign', loc, parent, rot); box('b', (w,h,.036), (0,0,-.018), simple(RED, .35, coat=.4, name='sgb'), e, .008)
    for a in ((w+.03,.022,.05,0,h/2),(w+.03,.022,.05,0,-h/2),(.022,h+.03,.05,w/2,0),(.022,h+.03,.05,-w/2,0)): box('fr', a[:3], (a[3],a[4],-.012), brass(), e, .004)
    g = simple(CREAM, .35, coat=.4, name='sgl', emit='#ffe6c0' if glow else None, es=glow or 1); l = logo3d((0,h*.03,.012), e, h*.60, m=g); return e, l
# ------------------------------------------------------------------ butter paper, stamps, packing
LV = [('सौम्य', 1, '#3f8f2a'), ('झणझणीत', 2, '#d9720c'), ('रडवणारा', 3, '#c4261b')]
def stamp_png(i, full=False):
    t, n, c = LV[i]
    def f(d, Fn, im):
        from PIL import Image
        d.rounded_rectangle([14, 14, 985, 585], 90, outline=c, width=26); d.rounded_rectangle([54, 54, 945, 545], 60, outline=c, width=8); s = 250 if i != 1 else 215; d.text((500, 385), t, font=Fn(s, A8), fill=c, anchor='mm'); [chil2d(d, 500+(j-(n-1)/2)*130, 118, 125, 44, c, c, c) for j in range(n)]
        r = np.random.default_rng(i); a = np.array(im); q = np.kron(r.uniform(size=(100, 167)), np.ones((6, 6)))[:600, :1000]; from PIL import ImageFilter; q = np.array(Image.fromarray((q*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.6)))/255.; a[..., 3] = (a[..., 3]*np.clip((q-.20)*9, .0, 1)).astype(np.uint8); im.paste(Image.fromarray(a), (0, 0))
    return paint_png('lv%d' % i, (1000, 600), f)
def _bpaper(d, Fn, im):
    W, H = im.size; d.rectangle([0, 0, W, H], fill='#f6ead0')
    for j in range(7):
        for i in range(5): x = 40+i*330+(165 if j % 2 else 0); y = 60+j*215; (logo2d(d, Fn, x, y, 92, '#e3a08c') if (i+j) % 2 == 0 else tu(d, Fn, (x+100, y+40), 40, '#d9bd8c'))
def paper(loc=(0,0,0), parent=None, s=.17, rot=0, curl=0.0, seed=1, plain=False):
    """waxed butter paper; curl 0 = lies flat with soft creases, 1 = cradle with raised corners"""
    r = np.random.default_rng(seed); n = 44; V, UV_, Fc = [], [], []; cr = [(r.uniform(0, PI), r.uniform(-.4, .4), r.uniform(.0006, .0016)*(1 if curl else .30)) for _ in range(9)]
    for j in range(n+1):
        for i in range(n+1):
            x, y = i/n*2-1, j/n*2-1; q = max(abs(x), abs(y)); z = sum(a*abs(math.sin((x*math.cos(t)+y*math.sin(t)-o)*3.1)) for t, o, a in cr)*(.35+q); z += curl*s*(.55*max(0, q-.52)**1.5*1.9+.35*max(0, abs(x)*abs(y)-.36)); z += (.0035 if curl else .0015)*MN_.noise(Vector((x*2+seed, y*2, 0)))*(q**2)*(1+4*curl); k = 1-.30*curl*max(0, q-.5); V.append((x*s/2*k, y*s/2*k, max(z, 0)+.0008))
    for j in range(n):
        for i in range(n): a = j*(n+1)+i; Fc.append((a, a+1, a+n+2, a+n+1)); UV_ += [(u/n, v/n) for u, v in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))]
    p = paint_png('bpaper', (1500, 1500), _bpaper)
    def f(): q = N('bpap'); t = q.tex(p, q.coord('UV')); g = q.add('NewGeometry'); q.p(Base_Color=q.mix(g.outputs['Backfacing'], t.outputs[0], srgb('#f0e0bf')), Roughness=.38, Coat_Weight=.35, Coat_Roughness=.2); q.bump(q.noise(9, 5, .6, q.coord('UV')), .35, .003); return q.m
    me = D().meshes.new('bp'); me.from_pydata(V, [], Fc); me.uv_layers.new().data.foreach_set('uv', np.array(UV_, np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True]*len(Fc)); me.materials.append(pcoat('#f6ead0', .4) if plain else mat(('bpap',), f)); o = link(D().objects.new('bp', me), parent); o.location = loc; o.rotation_euler = (0,0,rot); return o
def stamper(loc=(0,0,0), parent=None, col=RED, s=1.0):
    """rubber stamp, rubber face at z=0"""
    e = empty('stmp', loc, parent); e.scale = (s,)*3; w = walnut('#8a4a22', 6); box('r', (.078,.048,.004), (0,0,.002), simple(col, .6, name='rub'+col), e, .001); box('b', (.084,.054,.014), (0,0,.011), w, e, .003); revolve('h', [(.001,.018),(.019,.018),(.015,.026),(.009,.040),(.010,.055),(.018,.070),(.020,.082),(.015,.093),(.001,.097)], simple('#7d1a12', .25, coat=.8, name='sth'), e, 40, axis='Z'); revolve('g', [(.0095,.040),(.0115,.043),(.0095,.046)], brass(), e, 40, axis='Z'); return e
def _boxlid(d, Fn, im): W, H = im.size; d.rectangle([0,0,W,H], fill=CREAM); logo_c(d, Fn, W*.33, int(H*.24), int(H*.52), RED); d.text((W*.76, H*.34), 'डेस्क बॉक्स', font=Fn(int(H*.20), A8), fill=INK, anchor='mm'); d.text((W*.76, H*.54), '३ वडापाव', font=Fn(int(H*.15), HB), fill='#4f7a2a', anchor='mm'); tu(d, Fn, (W*.76, H*.75), int(H*.12), RED)
def _boxfront(d, Fn, im): W, H = im.size; logo_c(d, Fn, W*.17, int(H*.22), int(H*.66)); tu(d, Fn, (W*.66, H*.53), int(H*.46), '#ffd98a')
def deskbox(loc=(0,0,0), parent=None, rot=0, s=1.0, lid=1.9, food=True):
    """red three-piece box; lid = opening angle. returns empty, lid"""
    e = empty('dbox', loc, parent, (0,0,rot)); e.scale = (s,)*3; L, W, H, t = .312, .108, .046, .0025; r = simple(RED, .45, coat=.25, name='dbr'); c = pcoat(CREAM, .6); box('b', (L,W,t), (0,0,t/2), r, e, .0008)
    for a, l in (((L,t,H),(0,-W/2,H/2)), ((L,t,H),(0,W/2,H/2)), ((t,W,H),(-L/2,0,H/2)), ((t,W,H),(L/2,0,H/2))): box('w', a, l, r, e, .0008)
    [box('dv', (t,W-.004,H*.72), (x,0,H*.36), c, e, .0006) for x in (-L/6,L/6)]; [box('in', (.100,W-.006,.001), (x,0,t+.001), c, e, 0) for x in (-L/3,0,L/3)]; decal(paint_png('boxfront', (1800,260), _boxfront), L*.96, L*.96*.1444, (0,-W/2-t/2-.0004,H/2), (PI/2,0,0), e, .45)
    ld = empty('lid', (0,W/2,H), e, (-lid,0,0)); box('l', (L+.004,W+.004,t), (0,-W/2,t/2), r, ld, .0008); box('lf', (L+.004,t,.016), (0,-W-.002,-.007), r, ld, .0008); P = paint_png('boxlid', (1800,600), _boxlid); decal(P, L*.96, L*.32, (0,-W/2,-.0008), (PI,0,0), ld, .5); decal(P, L*.96, L*.32, (0,-W/2,t+.0006), (0,0,0), ld, .5)
    if food: [vadapav((x,0,.004), e, .1*(i-1), i+1, .92, garlic=(i == 1), chil=False) for i, x in enumerate((-L/3,0,L/3))]
    return e, ld
def _bagf(d, Fn, im):
    W, H = im.size; logo_c(d, Fn, W/2, 90, 330, RED); d.line([(120, 420), (W-120, 420)], fill=RED, width=8); d.text((W/2, 560), 'तेल कालचं नाही,', font=Fn(132, HB), fill=INK, anchor='mm'); d.text((W/2, 760), 'आजचं आहे!', font=Fn(205, A8), fill=RED, anchor='mm'); d.line([(120, 890), (W-120, 890)], fill=RED, width=8); tu(d, Fn, (W/2, 975), 84, '#4f7a2a')
def bag(loc=(0,0,0), parent=None, rot=0, s=1.0, wipe=None):
    """paper carry bag with the oil line"""
    e = empty('bag', loc, parent, (0,0,rot)); e.scale = (s,)*3; k = kraft('#d9ab72'); W, Dp, H = .20, .10, .26; V = []
    for z, f in ((0, 1), (H*.5, 1.015), (H, 1.0)):
        for x, y in ((-1,-1),(0,-1.0),(1,-1),(1,0),(1,1),(0,1.0),(-1,1),(-1,0)): V.append((x*W/2*f*(.985 if y == 0 and z > .1 else 1), y*Dp/2*f, z))
    mesh('b', V, [(i*8+j, i*8+(j+1) % 8, (i+1)*8+(j+1) % 8, (i+1)*8+j) for i in range(2) for j in range(8)]+[tuple(range(8))], k, e, False, .002); box('lp', (W-.006,Dp-.006,.002), (0,0,H-.030), simple('#5a3a1e', .9, name='bgin'), e, 0)
    for y in (-Dp/2-.001, Dp/2+.001): tube('h', [(-.040,y,H-.020),(-.038,y,H+.030),(-.020,y,H+.062),(.020,y,H+.062),(.038,y,H+.030),(.040,y,H-.020)], .0028, kraft('#b9834a'), e, 3)
    decal(paint_png('bagf', (1000,1060), _bagf), .184, .195, (0,-Dp/2*1.016-.0016,H*.49), (PI/2,0,0), e, .7, wipe=wipe, axis=1, soft=.05); return e
def oilcan(loc=(0,0,0), parent=None, rot=0, s=1.0):
    e = empty('can', loc, parent, (0,0,rot)); e.scale = (s,)*3; R, H = .055, .17; revolve('b', [(.001,0),(R-.002,0),(R,.003),(R,H*.32),(R+.0015,H*.33),(R,H*.34),(R,H*.66),(R+.0015,H*.67),(R,H*.68),(R,H-.003),(R-.002,H),(R-.006,H-.002),(.001,H-.002)], simple(MARI, .28, .25, coat=.6, name='canm'), e, 80, axis='Z', angle=40); cyl('n', (.026,0,H-.002), (.026,0,H+.022), .012, steel(), e, 28); cyl('c', (.026,0,H+.018), (.026,0,H+.032), .015, simple(RED, .3, coat=.6, name='cap'), e, 28); tube('hd', [(-.040,0,H),(-.040,0,H+.022),(-.010,0,H+.026),(.004,0,H+.020),(.004,0,H)], .004, steel(), e)
    def f(d, Fn, im): W, H_ = im.size; d.rounded_rectangle([0,0,W-1,H_-1], 40, fill=CREAM); d.text((W/2, 150), 'ताजं तेल', font=Fn(190, A8), fill=RED, anchor='mm'); d.text((W/2, 330), 'रोज नवं', font=Fn(120, HB), fill='#4f7a2a', anchor='mm'); tu(d, Fn, (W/2, 460), 78, INK)
    decal(paint_png('oilcan', (900,540), f), .095, .057, (0,0,H*.50), (PI/2,0,0), e, .45, curve=R+.0008); return e
def mug(loc=(0,0,0), parent=None, rot=0, s=1.0, col='#f4efe4'):
    e = empty('mug', loc, parent, (0,0,rot)); e.scale = (s,)*3; m = simple(col, .18, coat=.8, name='mug'); R = .038; revolve('b', [(.001,.002),(R-.004,0),(R,.004),(R,.088),(R-.0015,.090),(R-.003,.088),(R-.003,.010),(.001,.008)], m, e, 64, axis='Z', angle=50); tube('h', [(R-.002,0,.072),(R+.022,0,.070),(R+.028,0,.045),(R+.018,0,.022),(R-.002,0,.020)], .005, m, e, 4); revolve('ch', [(.001,.078),(R-.003,.078)], simple('#a8662e', .2, coat=.6, name='chai'), e, 48, axis='Z')
    def f(d, Fn, im): d.text((400, 130), 'Tarun', font=Fn(190, A8), fill=RED, anchor='mm'); d.text((400, 320), 'Udyojak', font=Fn(190, A8), fill=INK, anchor='mm')
    decal(paint_png('mug', (800,440), f), .056, .031, (0,0,.046), (PI/2,0,0), e, .3, curve=R+.0006); return e
# ------------------------------------------------------------------ frying
def _oil(t):
    def f():
        n = N('oil'); v = n.coord(); z = n.add('Value'); [setattr(z.outputs[0], 'default_value', x) or z.outputs[0].keyframe_insert('default_value', frame=F(tt)) for tt, x in ((t[0], 0), (t[1], (t[1]-t[0])*.10))]; m = n.add('VectorMath'); n.set(m.inputs[0], v); c = n.add('CombineXYZ'); n.l.new(z.outputs[0], c.inputs[2]); n.l.new(c.outputs[0], m.inputs[1]); q = n.noise(34, 3, .55, m.outputs[0]); a = n.noise(9, 3, .5, m.outputs[0]); n.p(Base_Color=n.mix(a, srgb('#c26a00'), srgb('#f09a08')), Metallic=.72, Roughness=.10, Coat_Weight=.22, Coat_Roughness=.04); n.p(Emission_Color=srgb('#ff8a00'), Emission_Strength=.06); n.bump(q, .55, .004); return n.m
    return mat(('oil',), f)
def oilkadhai(loc=(0,0,0), parent=None, R=.22, t=(0, 3), n=6, seed=1, vs=1.15, bubbles=1.0):
    """brass kadhai with clear golden oil, vadas bobbing, rings of bubbles. returns empty, vadas"""
    e = empty('okad', loc, parent); kadhai((0,0,0), e, R, fill=False); z = R*.36; ro = R*math.sin(math.acos(max(-1, 1-z/(R*.52)))) if z < R*.52 else R; revolve('oil', [(.0001,z),(ro*.5,z),(ro*.985,z+.001)], _oil(t), e, 96, axis='Z', angle=180); r = np.random.default_rng(seed); out = []; foam = simple('#ffe9a8', .08, coat=1.0, name='foam')
    for i in range(n):
        q = 2*PI*i/max(1, n-1)+.3; rad = 0 if i == 0 else ro*.60; p = (rad*math.cos(q), rad*math.sin(q)); v = vada((*p, z+.004), e, seed+i, vs); out.append(v); ph = r.uniform(0, 6)
        for k in range(int((t[1]-t[0])*8)+2): tt = t[0]+k/8; v.location = (p[0], p[1], z+.004+.0025*math.sin(tt*7+ph)); v.rotation_euler = (.12*math.sin(tt*4+ph), .10*math.cos(tt*5+ph), v.rotation_euler[2]); v.keyframe_insert('location', frame=F(tt)); v.keyframe_insert('rotation_euler', frame=F(tt))
        for s_ in range(3):   # three sets that swell and burst out of phase
            m = int(46*bubbles); a = r.uniform(0, 6.28, m); d_ = .031*vs*(1.0+r.exponential(.12, m)); P = np.stack([p[0]+d_*np.cos(a), p[1]+d_*np.sin(a), np.full(m, z+.0005)], 1); bv, bf = _blob_(.0024, .0024, .0020, 8, 5); V, Fc = kit._merge(bv, bf, kit._mats(np.repeat(np.eye(3)[None], m, 0), P-np.array([*p, z]), r.uniform(.35, 1.5, m))); o = kit._obj('bub', V, Fc, foam, e); o.location = (*p, z)
            for k in range(int((t[1]-t[0])*10)+2): tt = t[0]+k/10; g = .86+.18*math.sin(tt*11+s_*2.1+ph); o.scale = (g, g, .6+.6*abs(math.sin(tt*9+s_*2.1+ph))); o.rotation_euler = (0,0,.25*math.sin(tt*3+s_)); o.keyframe_insert('scale', frame=F(tt)); o.keyframe_insert('rotation_euler', frame=F(tt))
    return e, out
def jhara(parent=None, loc=(0,0,0), rot=(0,0,0)):
    """slotted fryer spoon"""
    e = empty('jh', loc, parent, rot); S = steel(.18); revolve('p', [(.001,0),(.050,.004),(.066,.012),(.067,.015),(.049,.007),(.001,.003)], S, e, 48, axis='Z'); cyl('h', (.060,0,.014), (.30,0,.16), .006, S, e, 14); cyl('h2', (.25,0,.1296), (.40,0,.221), .011, walnut('#7a4a2b', 4), e, 18); [cyl('o', (.026*math.cos(q),.026*math.sin(q),.0015), (.026*math.cos(q),.026*math.sin(q),.0075), .006, simple('#1a1208', .8, name='hole'), e, 12) for q in np.linspace(0, 2*PI, 6, endpoint=False)]; return e
# ------------------------------------------------------------------ the 100 sq ft glass counter
def _board(d, Fn, im):
    W, H = im.size; d.rounded_rectangle([0,0,W-1,H-1], 40, fill='#143524'); d.rounded_rectangle([22,22,W-23,H-23], 30, outline=MARI, width=9); d.text((W/2, H*.25), 'तेल आजच', font=Fn(int(H*.32), A8), fill='#ffd23f', anchor='mm'); d.text((W/2, H*.56), 'बदललं आहे', font=Fn(int(H*.26), A8), fill=CREAM, anchor='mm'); d.line([(W*.10,H*.73),(W*.90,H*.73)], fill='#4f8f66', width=6); tu(d, Fn, (W/2, H*.84), int(H*.105), '#bfe0c4')
def oilboard(loc=(0,0,0), parent=None, w=1.15, rot=(PI/2,0,0)):
    e = empty('obd', loc, parent, rot); h = w*.60; box('b', (w,h,.030), (0,0,-.016), walnut('#6a3a1e', 1.6), e, .006); decal(paint_png('oilboard', (1500,900), _board), w*.955, h*.93, (0,0,.0008), (0,0,0), e, .5, emit=.12); return e
def awning(parent, W, y0, z0, y1, z1, n=13):
    for i in range(n):
        x0, x1 = -W/2+W*i/n, -W/2+W*(i+1)/n; m = simple(RED, .6, name='awr') if i % 2 == 0 else pcoat(CREAM, .6); V = [(x0,y0,z0),(x1,y0,z0),(x1,(y0+y1)/2,(z0+z1)/2-.03),(x0,(y0+y1)/2,(z0+z1)/2-.03),(x1,y1,z1),(x0,y1,z1)]; mesh('aw', V, [(0,1,2,3),(3,2,4,5)], m, parent, False); c = (x0+x1)/2; r = (x1-x0)/2; q = 10; mesh('sc', [(x0,y1,z1),(x1,y1,z1)]+[(c+r*math.cos(PI*j/q), y1-.002, z1-.06-r*.75*math.sin(PI*j/q)) for j in range(q+1)], [(0,)+tuple(range(q+2, 1, -1))+(1,)], m, parent, False)
def counter(parent=None, t=(0, 3), lamps=1.0, glassy=True, food=True, hero=True):
    """real size 3.05 m wide, front towards -y. returns dict"""
    e = parent or empty('counter'); W, Dp, H = 3.05, 1.9, 2.72; wd = walnut(); br = brass(); G = dict(root=e)
    box('ct', (W,.60,1.0), (0,-.55,.50), tiles(), e, .006); box('tp', (W+.10,.72,.05), (0,-.56,1.025), walnut('#7a4a2b', 1.6), e, .010); box('kick', (W-.02,.54,.08), (0,-.56,.04), simple('#1a0a0a', .6, name='kick'), e, .003); box('ed', (W+.104,.014,.020), (0,-.922,1.025), br, e, .003); box('bk', (W,.05,H), (0,.95,H/2), boards(), e, 0)
    for s in (-1, 1): box('sd', (.05,Dp-.35,H), (s*W/2,.20,H/2), simple('#1c5a3c', .5, coat=.2, name='cside'), e, .006); box('post', (.07,.07,H), (s*W/2,-.84,H/2), wd, e, .008); wm_plate((s*(W/2+.028),.12,1.62), (PI/2,0,s*PI/2), e, 1.10); wm_plate((s*(W/2-.028),.15,1.50), (PI/2,0,-s*PI/2), e, .95)
    box('rf', (W+.30,2.1,.10), (0,.02,H+.05), wd, e, .012); awning(e, W+.34, -.98, H+.06, -1.62, H-.26); s_, l = sign((0,-1.02,H+.52), e, 2.25, .78, (PI/2,0,0)); G.update(sign=s_, logo=l); [cyl('sp', (x,-.96,H+.05), (x,-.96,H+.55), .02, br, e, 10) for x in (-.9,.9)]
    if glassy:   # open glass front: three panes in brass
        for i in range(3): w3 = (W-.12)/3; p = box('gl', (w3-.02,.010,.52), (-W/2+.06+w3*(i+.5),-.885,1.31), glass('#e2f2ea', .16), e, .002); p.visible_shadow = False; G.setdefault('glass', []).append(p)
        G['rails'] = [box('gr', (.022,.022,.56), (-W/2+.06+(W-.12)/3*i,-.885,1.32), br, e, .003) for i in range(4)]+[box('gt', (W-.10,.022,.018), (0,-.885,1.578), br, e, .003)]
    for z, m in ((1.45, 0), (1.80, 1)):
        for x0, w_ in ((-.93, 1.05),):
            box('sh', (w_,.24,.035), (x0,.80,z), wd, e, .005)
            for i in range(6):
                x = x0-w_/2+.10+i*(w_-.20)/5
                if m == 0: [roll(True, .038*1.5, .088*1.5, .080*1.5, e, (x,.78,z+.018+.05*j), seed=i+j) for j in range(1+(i % 2))]
                else: revolve('jar', [(.001,0),(.055,0),(.060,.02),(.060,.13),(.045,.15),(.045,.165),(.001,.165)], simple((RED, '#3f8f2a', '#e89a18', '#8a4a1a')[i % 4], .25, coat=.8, name='jar%d' % (i % 4)), e, 24, (x,.78,z+.018), axis='Z'); revolve('jl', [(.001,.03),(.048,.03),(.050,0)], br, e, 24, (x,.78,z+.180), axis='Z')
    G['board'] = oilboard((.55,.915,1.78), e, 1.20); G['lamps'] = [lampshade((x,-.45,2.02), e, H-2.02, lamps) for x in (-1.15,1.25)]
    if food:
        stove((.55,-.48,1.05), e, .60, t=t); G['kad'] = oilkadhai((.55,-.48,1.155), e, .21, t, 6, vs=1.25, bubbles=.6)[0]
        box('tr', (.62,.34,.018), (-.55,-.60,1.06), steel(.2), e, .004); [vada((-.80+.10*i,-.72+.11*j,1.105), e, i+j*3, 1.35) for i in range(6) for j in range(3)]; [vada((-.75+.10*i,-.66+.11*j,1.165), e, i+j*2+1, 1.35) for i in range(5) for j in range(2)]
        for i in range(3): vadapav((-1.32+.0*i,-.76+.16*i,1.05), e, .1*i, i+1, 1.45, garlic=i == 1, chil=False)
    decal(paint_png('front', (2000,300), lambda d, Fn, im: (tu(d, Fn, (1000,150), 210, CREAM))), 1.45, .2175, (0,-.8535,.60), (PI/2,0,0), e, .4); return G
# ------------------------------------------------------------------ desk, office, street
def clock(loc=(0,0,0), parent=None, R=.10, h=(3.0, 3.5), t=(0, 1), rot=(PI/2,0,0)):
    """wall clock whose hands sweep from h[0] to h[1] o'clock"""
    e = empty('clk', loc, parent, rot); k = R/.21
    def f(d, Fn, im): c = 600; d.ellipse([4,4,1195,1195], fill=CREAM); [d.text((c+455*math.sin(i*PI/6), c-455*math.cos(i*PI/6)+8), str(i).translate(str.maketrans('0123456789','०१२३४५६७८९')), font=Fn(140, A8), fill=INK if i not in (3,4) else RED, anchor='mm') for i in range(1,13)]; [d.line([(c+585*math.sin(i*PI/30), c-585*math.cos(i*PI/30)), (c+(543 if i % 5 == 0 else 562)*math.sin(i*PI/30), c-(543 if i % 5 == 0 else 562)*math.cos(i*PI/30))], fill=INK, width=12 if i % 5 == 0 else 5) for i in range(60)]; logo_c(d, Fn, 600, 330, 120, RED); tu(d, Fn, (600,830), 62, '#4f7a2a')
    revolve('r', [(R-.004*k,.0),(R+.004*k,.030*k),(R+.022*k,.034*k),(R+.030*k,.015*k),(R+.028*k,-.03*k),(.001,-.03*k),(.001,-.002*k),(R-.004*k,-.002*k)], simple(RED, .25, coat=.8, name='clkr'), e, 96, axis='Z', angle=40); decal(paint_png('clock', (1200,1200), f), R*2, R*2, (0,0,.001*k), (0,0,0), e, .45); hh, mm = empty('hh', (0,0,.008*k), e), empty('mm', (0,0,.013*k), e); hh.scale = mm.scale = (k,)*3; m = simple(INK, .4, coat=.4, name='hand'); box('h', (.018,.112,.004), (0,.040,0), m, hh, .001); box('m', (.012,.168,.004), (0,.064,0), simple(RED, .4, coat=.4, name='handr'), mm, .001); revolve('hb', [(.001,.022*k),(.014*k,.021*k),(.016*k,.004*k)], brass(), e, 28, axis='Z')
    for q in range(13): u = q/12; s = u*u*(3-2*u); x = h[0]+(h[1]-h[0])*s; hh.rotation_euler = (0,0,-x*PI/6); mm.rotation_euler = (0,0,-x*2*PI); hh.keyframe_insert('rotation_euler', frame=F(t[0]+(t[1]-t[0])*u)); mm.keyframe_insert('rotation_euler', frame=F(t[0]+(t[1]-t[0])*u))
    return e
def laptop(loc, rot=0, parent=None, scr=None):
    e = empty('lap', loc, parent, (0,0,rot)); g = simple('#a9adb5', .32, .9, name='alu'); box('b', (.32,.22,.012), (0,0,.006), g, e, .004); [box('k', (.017,.015,.003), (-.13+i*.0217,-.025+.022*j,.0135), simple('#202228', .6, name='keys'), e, .001) for i in range(13) for j in range(4)]; box('tp', (.09,.045,.001), (0,-.075,.0124), simple('#8f939b', .3, .9, name='alu2'), e, .0005); s = empty('ls', (0,.108,.012), e, (-.25,0,0)); box('s', (.32,.008,.21), (0,0,.105), g, s, .003); box('sc', (.306,.001,.196), (0,-.0043,.107), simple('#08080a', .1, coat=1, name='lsb'), s, 0)
    def f(d, Fn, im): d.rectangle([0,0,1500,950], fill='#143524'); logo_c(d, Fn, 750, 190, 420); tu(d, Fn, (750,740), 120, '#ffd23f')
    decal(scr or paint_png('lapscr', (1500,950), f), .294, .186, (0,-.0052,.107), (PI/2,0,0), s, .3, emit=.9); return e
def lanyard(loc, rot=0, parent=None):
    e = empty('ly', loc, parent, (0,0,rot))
    def f(d, Fn, im): d.rounded_rectangle([0,0,419,599], 34, fill='#f7f3ea'); d.rectangle([0,0,420,150], fill='#1c5a3c'); d.text((210,80), 'ऑफिस', font=Fn(92,A8), fill=CREAM, anchor='mm'); d.ellipse([140,190,280,330], fill='#c9b08a'); d.pieslice([100,320,320,560], 180, 360, fill=RED); tu(d, Fn, (210,520), 52, INK)
    box('c', (.056,.082,.003), (0,0,.0025), simple('#e8e8ee', .3, coat=.6, name='idc'), e, .001); decal(paint_png('idcard', (420,600), f), .054, .077, (0,0,.0045), (0,0,0), e); tube('st', [(0,.045,.004),(.03,.09,.005),(.10,.12,.004),(.13,.06,.004),(.09,.0,.004),(.12,-.06,.004)], .0028, simple(RED, .7, name='lyst'), e, 3); return e
def tower(loc, parent=None, w=.16, d=.13, h=.42, c='#3f7f86', seed=1, name=None, k=1.0):
    """office block with lit windows, bevelled slabs"""
    e = empty('twr', loc, parent); e.scale = (k,)*3; r = np.random.default_rng(seed); box('g', (w,d,h), (0,0,h/2), simple(c, .16, .25, coat=.8, name='tw'+c), e, .004); nf = int(h/.042); [box('sl', (w+.008,d+.008,.005), (0,0,.010+j*(h-.012)/nf), pcoat('#efe6d6', .6), e, .001) for j in range(nf+1)]; nw = max(3, int(w/.034)); lit = emis('#ffd48a', 1.7)
    for j in range(nf):
        for i in range(nw):
            if r.uniform() < .45: box('w', (w/nw*.62,.003,.022), (-w/2+w*(i+.5)/nw,-d/2-.001,.012+(j+.52)*(h-.012)/nf), lit, e, .0006)
    if name: box('nb', (w*.96,.010,.050), (0,-d/2+.01,h+.032), simple(INK, .4, coat=.4, name='nb'), e, .003); decal(note('tn_'+name[0], [(name[1], 150 if len(name[1]) < 9 else 118)], (900,240), font=A8), w*.92, w*.92*.2667, (0,-d/2+.0040,h+.032), (PI/2,0,0), e, .4, emit=.3)
    return e
def scooter(loc=(0,0,0), parent=None, rot=0, s=1.0, label='चटका'):
    """toy delivery scooter driving towards +x. returns empty, wheels"""
    e = empty('sco', loc, parent, (0,0,rot)); e.scale = (s,)*3; R = simple(RED, .22, .15, coat=1.0, name='scr'); K = simple('#17181b', .5, name='rubk'); S = steel(.2); C_ = pcoat(CREAM, .35); Wh = []
    for x in (-.062, .070): w = empty('wh', (x,0,.022), e); revolve('ty', [(.013,-.007),(.019,-.008),(.022,-.004),(.022,.004),(.019,.008),(.013,.007)], K, w, 40); revolve('hb', [(.001,-.006),(.013,-.005),(.013,.005),(.001,.006)], S, w, 28); [box('sp', (.022,.0125,.003), (0,0,0), brass(), w, .0005, (0,q,0)) for q in (0, PI/2)]; Wh.append(w)
    prism('bd', [(-.092,.030),(-.088,.058),(-.060,.070),(-.020,.066),(-.006,.050),(-.004,.026),(-.030,.020),(-.050,.040),(-.074,.040)], -.018, .018, R, e, .006); box('fl', (.075,.036,.008), (.018,0,.024), R, e, .003); prism('sh', [(.046,.022),(.052,.022),(.066,.080),(.060,.084)], -.022, .022, R, e, .004); prism('fd', [(.048,.036),(.060,.050),(.080,.050),(.094,.036),(.080,.044),(.060,.044)], -.010, .010, R, e, .003); cyl('fk', (.070,0,.022), (.058,0,.100), .004, S, e, 12); cyl('hb', (.056,-.034,.104), (.056,.034,.104), .0035, S, e, 12); [cyl('gp', (.056,y*.026,.104), (.056,y*.038,.104), .0050, K, e, 12) for y in (-1,1)]; box('hd', (.018,.030,.020), (.062,0,.100), R, e, .006); o = kit._orb((.073,0,.100), .0075, '#fff0c0', 9); o.parent = e
    box('st', (.060,.030,.012), (-.036,0,.074), simple('#3a1a10', .5, coat=.2, name='seat'), e, .005); b = empty('bx', (-.080,0,.080), e); box('b', (.066,.062,.062), (0,0,.032), R, b, .005); box('bl', (.069,.065,.010), (0,0,.066), C_, b, .003)
    def f(d, Fn, im): logo_c(d, Fn, 400, 90, 330); tu(d, Fn, (400,470), 96, '#ffd98a')
    for y, q in ((-1, 0), (1, PI)): decal(paint_png('scbox', (800,600), f), .062, .0465, (0,y*.0314,.034), (PI/2,0,q), b, .4)
    return e, Wh
def smoke(loc, t, parent=None, n=5): pass
def cart(parent=None, c='#8f8a80', price=True):
    """plain street handcart, about 1.5 m wide, with its 15 rupee board"""
    e = parent or empty('cart'); wd = walnut('#7a5a3a', 1.6); bl = simple(c, .7, name='cartb'+c); box('b', (1.5,.80,.07), (0,0,.86), wd, e, .006); [box('s', (1.5,.02,.26), (0,y,.70), bl, e, .004) for y in (-.39,.39)]; [box('s', (.02,.78,.26), (x,0,.70), bl, e, .004) for x in (-.74,.74)]
    for x in (-.52,.52):
        for y in (-.43,.43): revolve('wh', [(.27,-.02),(.30,-.02),(.30,.02),(.27,.02),(.27,-.02)], iron(), e, 36, (x,y,.30)); [cyl('sp', (x,y,.30), (x+.27*math.cos(a), y, .30+.27*math.sin(a)), .010, iron(), e, 8) for a in np.linspace(0, 2*PI, 8, endpoint=False)]
    for x in (-.70,.70):
        for y in (-.36,.36): box('p', (.035,.035,1.15), (x,y,1.45), wd, e, .003)
    n = 48; V = [(-.95+1.9*i/n, y, 2.04+(.10 if y < 0 else 0)+.018*math.sin(i*1.25)) for i in range(n+1) for y in (-.62,.58)]; mesh('rf', V, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)], simple('#9aa3a8', .45, .7, name='tin'), e, True); revolve('pt', [(.001,0),(.20,0),(.26,.12),(.265,.125),(.001,.10)], simple('#4a4a4c', .4, .6, name='ptd'), e, 28, (-.25,.05,.895), axis='Z'); [vada((.18+.13*i,-.12+.14*j,.94), e, i+j, 1.5) for i in range(3) for j in range(2)]
    if price: box('pb', (1.10,.02,.46), (0,-.52,1.82), pcoat('#e9dcc0', .7), e, .006); decal(paint_png('rs15', (1100,460), lambda d, Fn, im: d.text((550,238), 'वडापाव ₹१५', font=Fn(190,A8), fill='#5a5148', anchor='mm')), 1.06, .443, (0,-.5315,1.82), (PI/2,0,0), e, .6)
    return e
def books(loc, rot=0, parent=None, n=4):
    e = empty('bks', loc, parent, (0,0,rot)); z = 0; T = ('Tarun Udyojak','मार्केटिंग','अकाउंट्स','Tarun Udyojak')
    for i in range(n): h = (.026,.034,.022,.030)[i % 4]; c = (RED,'#1c5a3c','#e39a1d','#7a4a8a')[i % 4]; L = .21-.012*(i % 3); o = empty('bk', (0,0,z), e, (0,0,(.0,.12,-.08,.05)[i % 4])); box('p', (L-.006,.142,h-.007), (0,.002,h/2), pcoat('#f4ead2', .8), o, .001); [box('c', (L,.150,.0035), (0,0,q), simple(c, .5, coat=.2, name='bkc'+c), o, .001) for q in (.002, h-.002)]; box('sp', (L,.004,h), (0,-.075,h/2), simple(c, .5, coat=.2, name='bkc'+c), o, .0015); decal(note('spine%d' % i, [(T[i], 84, CREAM)], (900, 110)), .150, .0183, (0,-.0775,h/2), (PI/2,0,0), o); z += h
    return e
def cardbox(name, wh, fn, loc=(0,0,0), rot=(0,0,0), parent=None, w=.2, th=.006, col=CREAM, emit=0, rough=.5):
    """printed rounded slab (sign, tag, card) in local XY facing +Z"""
    e = empty('cb', loc, parent, rot); h = w*wh[1]/wh[0]; box('b', (w,h,th), (0,0,-th/2), simple(col, .45, coat=.2, name='cb'+col), e, min(.004, th*.4)); decal(paint_png(name, wh, fn), w*.985, h*.985, (0,0,.0006), (0,0,0), e, rough, emit=emit); return e

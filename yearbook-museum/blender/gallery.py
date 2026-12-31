"""every shot inside the museum"""
from worlds import *
import museum as M
ORDER = [('cake','Birthday'),('deodar','Himachal'),('snow','Manali'),('boat','Himachal'),('rapids','Himachal'),('golden','Amritsar'),('temple','Ganpatipule'),('kayak','Konkan'),('wheel','Random moments'),('roses','Roses'),('lights','Random moments'),('wedding','February')]
SIDE = [(i//2, -1 if i % 2 else 1, n, t, '2026') for i, (n, t) in enumerate(ORDER)]
def dark(c='#141a30', k=.35): w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = srgb(c); b.inputs[1].default_value = k
def full(bays=6): L = M.hall(bays, SIDE[:bays*2], 'hug', ('Our Year', '2026')); [M.rope((s*2.75, y, 0), (s*2.75, y+1.7, 0)) for s in (-1, 1) for y in (6.0, 15.2)]; return L
def glide():
    T = DUR[0]; dark(); L = full(); M.bench(4.5*M.BAY); camk([(0, (0, -.6, 2.0), (0, 14, 3.0)), (T, (0, 9.5, 1.75), (0, L, 3.0))], 24, 5.6, focus=[(0, 8), (T, 10)], e=lambda x: 1-(1-np.clip(x, 0, 1))**1.7)
def push(name):
    """fly into one photo until it fills the screen"""
    T = DUR[0]; dark(); k = [n for n, _ in ORDER].index(name); s = 1 if k % 2 == 0 else -1; a = max(0, k-2); a -= a % 2; sub = [(i-1, sd, n, t, u) for i, sd, n, t, u in [(j//2-a//2+1, -1 if j % 2 else 1, *ORDER[j], '2026') for j in range(a, min(len(ORDER), a+6))]]; M.hall(3, sub, None); b = (k-a)//2; y = (b+.5)*M.BAY; h = 1.45 if name in ('wheel',) else 1.95; ln = 28; end = .93*h*ln/36
    M.rope((s*2.75, y-1.0 if name != 'boat' else y-1.0, -.0), (s*2.75, y+1.0, 0)) if False else None
    X = s*(M.HW-.03); y1 = y+(s*.13 if name == 'wheel' else 0); camk([(0, (X-s*4.6, y-2.6, 1.95), (X-s*.4, y+.25, 2.6)), (T*.45, (X-s*2.9, y-.9, 2.45), (X, y+.02, 2.74)), (T, (X-s*end, y1, 2.75), (X, y1, 2.75))], ln, 3.2, e=lin)
for _n in ('cake', 'deodar', 'snow', 'boat', 'rapids', 'golden', 'temple', 'kayak', 'wheel', 'wedding'): globals()['p_'+_n] = (lambda n: lambda: push(n))(_n)
# ------------------------------------------------------------------ the doors
def doors():
    T = DUR[0]; dark('#1b2444', .5); L = full(4); g = gold('#e0ac4c', .2); st = plain('#e6dcc8', .6); wood = scan('herringbone_parquet', 1.4, '#6a3420', .4, .35, coat=.4, val=.9); y0 = -1.6; W, H_ = 1.55, 4.7
    for s in (-1, 1): box((7, .5, 9), (s*(W+3.5), y0, 4.5), st, 0)
    box((2*W, .5, 9-H_), (0, y0, H_+(9-H_)/2), st, 0); box((14, 8, .1), (0, y0-4.2, -.06), scan('marble_01', 3, '#cbbfae', 0, .14, coat=.5), 0); box((3.2, 9, .02), (0, y0-4.3, .0), scan('velour_velvet', .8, '#7a1420', .5, .8, sat=0, val=2.4), 0); [box((.05, 9, .024), (s*1.45, y0-4.3, .0), g, 0) for s in (-1, 1)]
    sweep('case', [(0,.25),(.0,.36),(.06,.42),(.16,.42),(.22,.36),(.3,.38),(.36,.34),(.38,.25)], [(lambda u, w, p=p: (p[0]*(W+u), y0-w, p[1] if p[1] < 1 else H_+u)) for p in ((-1,0),(-1,H_),(1,H_),(1,0))], st); sweep('caseg', [(0,.42),(.012,.435),(.03,.42)], [(lambda u, w, p=p: (p[0]*(W+.1+u), y0-w, p[1] if p[1] < 1 else H_+.1+u)) for p in ((-1,0),(-1,H_),(1,H_),(1,0))], g)
    for s in (-1, 1):   # columns
        x = s*2.75; box((1.0, 1.0, .35), (x, y0-1.0, .17), st, .03); sweep('col', [((.36+.018*math.cos(a*20))*math.cos(a), (.36+.018*math.cos(a*20))*math.sin(a)) for a in np.linspace(0, 2*PI, 161)], [(lambda u, w, z=z, k=k: (x+u*k, y0-1.0+w*k, z)) for z, k in ((.55,1.0),(2.2,.99),(5.6,.86))], st); lathe([(0,.35),(.48,.35),(.5,.42),(.42,.48),(.44,.54),(.37,.58),(0,.58)], (x,y0-1.0,0), st); lathe([(.32,5.55),(.36,5.6),(.34,5.66),(.40,5.75),(.52,5.92),(0,5.95)], (x,y0-1.0,0), g); box((1.05,1.05,.14), (x,y0-1.0,6.0), st, .02)
    box((8, 1.5, .7), (0, y0-.75, 6.42), st, .03); box((8.3, 1.8, .16), (0, y0-.85, 6.85), st, .03); box((8, 1.52, .04), (0, y0-.76, 6.72), g, .01); mesh('ped', [(-4.1,y0-1.6,6.93),(4.1,y0-1.6,6.93),(0,y0-1.6,8.5),(-4.1,y0,6.93),(4.1,y0,6.93),(0,y0,8.5)], [(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2),(0,3,4,1)], st)
    lit = plain('#ffd98a', .3, 0, 1.3); text('Prasanna & Pratiksha', .70, (0, y0-1.54, 6.42), (PI/2,0,0), lit, 'GreatVibes', .02); box((7.2, .03, .60), (0, y0-1.505, 6.41), plain('#173a31', .6), .01); text('THE MUSEUM OF US', .21, (0, y0-.46, H_+.62), (PI/2,0,0), plain('#6a4216', .4, .4), 'Cormorant-600', .008, 1.25)
    gh = giftheart(.34, (0, y0-1.75, 7.45)); bake(gh, 'rotation_euler', lambda t: np.array([0, 0, .35*math.sin(t*1.8)]), 2)
    op = lambda t: float(ease((t-1.5)/3.0))*math.radians(104)
    for s in (-1, 1):
        e = link(D.objects.new('hinge', None)); e.location = (s*W, y0+.05, 0); P = [box((W-.01, .11, H_-.02), (-s*W/2, 0, H_/2), wood, .008)]
        for z, h in ((.75, .95), (2.25, 1.55), (3.85, 1.15)):
            for sd in (-1, 1): P.append(sweep('pan', [(0,0),(.0,.035),(.04,.045),(.07,.02),(.10,.03),(.12,0)], [(lambda u, w, a=a, b=b, sd=sd: (-s*W/2+a*(.56-u), sd*(.055+w), z+b*(h/2-u))) for a, b in ((-1,-1),(1,-1),(1,1),(-1,1))], g, True))
        P.append(curve_obj([(-s*(W-.12), -.10, 1.7), (-s*(W-.12), -.16, 1.75), (-s*(W-.12), -.16, 2.55), (-s*(W-.12), -.10, 2.6)], .022, g))
        for o in P: o.parent = e
        bake(e, 'rotation_euler', lambda t, s=s: np.array([0, 0, -s*op(t)]))
    for s in (-1, 1):   # lanterns and trees
        x = s*1.98+s*.0; lathe([(0,.0),(.09,.04),(.10,.08),(0,.08)], (x, y0-.42, 2.55), g, 6); lathe([(.085,.08),(.12,.42),(0,.42)], (x, y0-.42, 2.55), glow('#ffd79a', 9), 6); lathe([(.14,.42),(.06,.54),(.02,.64),(0,.66)], (x, y0-.42, 2.55), g, 6); L_ = D.lights.new('p', 'POINT'); L_.energy = 45; L_.color = srgb('#ffc27a')[:3]; L_.shadow_soft_size = .1; l = link(D.objects.new('p', L_)); l.location = (x, y0-.75, 2.8)
        box((.62,.62,.6), (s*2.15, y0-2.6, .3), plain('#24433a', .5), .03); r = R_(4+s); V, F = ico(1, 1); Q = r.normal(0, 1, (1500, 3)); Q /= np.linalg.norm(Q, axis=1)[:, None]; lv = [(0,0,0),(.5,.5,.1),(0,1.2,0),(-.5,.5,.1)]; many('box', lv, [(0,1,2,3)], [TRS((s*2.15+q[0]*.42, y0-2.6+q[1]*.42, 1.02+q[2]*.46), .085, np.array(Vector(q).to_track_quat('Z','Y').to_matrix() @ Matrix.Rotation(r.uniform(0,6),3,'Z') @ Matrix.Rotation(.6,3,'X'))) for q in Q], leafy('#2f5a24', '#5f8a34'), False); k = mesh('in', V, F, plain('#1d3318', .9)); k.location = (s*2.15, y0-2.6, 1.02); k.scale = (.40,.40,.44)
    area((0, y0-6, 7.5), (0, y0, 5.5), 260, 3, '#ffe0b8'); area((0, y0-1.5, 5.4), (0, y0-.4, 6.6), 26, 2.0, '#ffd9a0'); area((0, .6, 3.5), (0, y0-5, .5), 160, 2.0, '#ffdfae')
    r = R_(8); dots([(r.uniform(-60,60), 70, r.uniform(20,90)) for _ in range(200)], .14, '#dfe8ff', 3)
    camk([(0, (0, y0-10.2, 1.15), (0, y0, 5.0)), (T*.55, (0, y0-7.2, 1.45), (0, y0+.5, 3.7)), (T, (0, y0+.2, 1.9), (0, 10, 2.7))], 25, 6, focus=[(0, 9), (T*.6, 7), (T, 9)], e=lin)
# ------------------------------------------------------------------ living frames on one long wall
def wall(x0, x1, z1, m='#2f4f48'):
    silk = scan('velour_velvet', 1.2, m, .5, .75, sat=0, val=2.2); box((x1-x0, .1, z1+1), ((x0+x1)/2, .055, z1/2-.5), silk, 0)
def clips():
    T = DUR[0]; dark('#fff0dc', .55); wall(-6, 20, 7); cream = plain('#efe5d3', .55); g = gold(); box((26, .14, .5), (7, 0, .05), cream, .02); box((26, .08, .05), (7, -.05, .42), g, .01); sweep('cor', [(0,5.6),(.05,5.65),(.08,5.8),(.2,5.9),(.35,6.0),(.4,6.1),(0,6.1)], [(lambda u, w, x=x: (x, -u, w)) for x in (-6, 20)], cream)
    C = [('car','zip'), ('sunset','river'), ('pass','peaks'), ('cup','maggi'), ('bridge','boat'), ('resto','icecream'), ('food','pizza')]; x = .7   # in the order it happened
    for a, b in C:
        for n, z in ((a, 4.15), (b, 1.85)): frame(n, .98 if n in ('van', 'sunset') else 1.62, (x, 0, z), 0, .72, .06, lamp=False, plate=False)
        x += 1.72
    for i in range(6): area((i*2.4-.5, -3.2, 5.6), (i*2.4, 0, 2.7), 60, 1.2, '#ffe9cc')
    box((26, 5, .1), (7, -2.4, -.25), scan('marble_01', 3.2, '#efe6d8', 0, .1, coat=.6, val=1.2), 0)
    camk([(0, (-.2, -3.4, 2.7), (.9, 0, 3.0)), (T, (10.9, -3.4, 3.1), (11.5, 0, 3.0))], 26, 5.6, focus=[(0, 3.4), (T, 3.4)], e=lin)
# ------------------------------------------------------------------ the last wall
def final():
    T = DUR[0]; dark('#fff0dc', .5); wall(-12, 12, 26); g = gold(); P = ['cake','deodar','snow','rabbit','lamp','icecream','snowselfie','temple','kayak','dance','roses','wedding','saree','wheel','lights','pizza','hands','salon','queue','escalator','lift','daisies','ropes','hug']; Z = [17.2, 15.1, 13.0, 10.9, 4.7, 2.6, .5]
    big = ['wedding','lift','wheel','daisies','snow','lamp','icecream','deodar','rabbit','maggi','bridge','rapids','golden','temple','kayak','dance','cake','lights','hug','roses','saree','salon','queue','escalator','hands','pizza','ropes','van']   # in the order it happened, undated ones last
    for i, n in enumerate(big): frame(n, {'wheel': 1.08, 'van': .85}.get(n, 1.52), ((i % 4-1.5)*1.98, 0, Z[i//4]), 0, .62, .05, lamp=False, plate=False)
    sweep('panel', [(0,0),(0,.05),(.03,.07),(.07,.05),(.1,.06),(.12,0)], [(lambda u, w, a=a, b=b: (a*(3.86-u), -w, 7.8+b*(1.86-u))) for a, b in ((-1,-1),(1,-1),(1,1),(-1,1))], g, True)
    def lit(t0):
        N = Nodes('lit'); N.set(Base_Color=srgb('#ffd98a'), Roughness=.35, Emission_Color=srgb('#ffd98a')); b = N.b.inputs['Emission Strength']; a = N.b.inputs['Alpha']
        for f in range(0, int(T*30)+5, 2): v = float(ease((f/30-t0)/.9)); b.default_value = 1.0*v; a.default_value = v; b.keyframe_insert('default_value', frame=f+1); a.keyframe_insert('default_value', frame=f+1)
        return N.m
    text('Prasanna & Pratiksha', .82, (0, -.05, 9.02), (PI/2,0,0), lit(1.6), 'GreatVibes', .015); text('Every place was beautiful.', .52, (0, -.05, 8.12), (PI/2,0,0), lit(3.0), 'Cormorant-600', .01); text('You were my favourite view.', .52, (0, -.05, 7.50), (PI/2,0,0), lit(4.4), 'Cormorant-600', .01)
    gh = giftheart(.40, (0, -.42, 6.55)); 
    def beat(t): k = float(ease((t-5.4)/.5)); q = (t % 1.2074)/1.2074; return np.array([1, 1, 1])*max(1e-3, k*(1+.10*math.exp(-((q-.08)/.06)**2)+.06*math.exp(-((q-.30)/.07)**2)))
    bake(gh, 'scale', beat); bake(gh, 'rotation_euler', lambda t: np.array([0, 0, .30*math.sin(t*1.7)]), 2)
    pv, pf, _ = petal(.13, .055, .4, 6, 5); r = R_(3)
    for i in range(110): o = mesh('rose', pv, pf, plain(('#c8102e', '#e0325a', '#a80d24')[i % 3], .55), smooth=True); y = -r.uniform(.5, 9); x, z, p, v = r.uniform(-4, 4), r.uniform(4, 24), r.uniform(0, 9), r.uniform(.9, 1.5); bake(o, 'location', lambda t: np.array([x+.35*math.sin(t*1.2+p), y, z-v*t]), 5); bake(o, 'rotation_euler', lambda t: np.array([t*1.7+p, p+t*.6, t*1.2]), 5)
    for z in (1.5, 5.5, 9.5, 13.5, 17): area((0, -7, z+2), (0, 0, z), 420, 5, '#ffe9cf')
    camk([(0, (-1.5, -2.6, 17.2), (-1.2, 0, 16.6)), (1.4, (-.2, -4.2, 13.4), (0, 0, 13.0)), (3.6, (0, -10.2, 8.6), (0, 0, 8.4)), (T-1.5, (0, -13.7, 8.7), (0, 0, 8.7)), (T, (0, -13.9, 8.7), (0, 0, 8.7))], 27, 8)
def x_heart():
    dark('#fff0dc', .5); wall(-3, 3, 4); giftheart(.8, (0, -1, 1.5)); area((-2, -4, 4), (0, -1, 1.5), 200, 2); camk([(0, (.5, -4.2, 1.7), (0, -1, 1.45)), (1, (.5, -4.2, 1.7), (0, -1, 1.45))], 40, 8)

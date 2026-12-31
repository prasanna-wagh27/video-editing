"""the gallery: marble hall, green silk walls, coffered vault with skylight, photos in gold frames"""
from kit import *
HW, H, BAY = 4.0, 4.9, 4.6
def hall(bays=8, side=(), hero=None, title=None):
    L = bays*BAY; cream = plain('#efe5d3', .55); marble = scan('marble_01', 3.2, '#efe6d8', 0, .1, coat=.6, val=1.25); dark = scan('marble_01', 2.2, '#2e3a34', 0, .1, coat=.6, val=1.1)
    silk = scan('velour_velvet', 1.2, '#2f4f48', .5, .75, sat=0, val=2.2); g = gold()
    box((HW*2+2, L+4, .2), (0, L/2, -.1), marble, 0)
    for s in (-1, 1): box((.35, L, .012), (s*(HW-.75), L/2, .002), dark, 0); box((.03, L, .014), (s*(HW-.99), L/2, .003), g, 0)
    for i in range(bays+1): box((HW*2-1.96, .28, .012), (0, i*BAY, .002), dark, 0)
    for i in range(bays): box((.95, .95, .012), (0, (i+.5)*BAY, .002), dark, 0, (0,0,PI/4)); box((.6, .6, .014), (0, (i+.5)*BAY, .003), marble, 0, (0,0,PI/4))
    for s in (-1, 1):
        yz = lambda prof, m, y0=-1, y1=None: sweep('mould', prof, [(lambda u, w, y=y: (s*(HW-u), y, w)) for y in (y0, y1 or L)], m)
        box((.2, L+2, H), (s*(HW+.1), L/2, H/2), silk, 0)
        yz([(0,0),(.09,0),(.09,.34),(.07,.38),(.05,.4),(.05,.44),(.0,.46)], cream); yz([(0,.98),(.05,1.0),(.07,1.03),(.05,1.07),(0,1.09)], cream); box((.03, L+2, .54), (s*(HW-.01), L/2, .72), cream, 0)
        yz([(0,H-.55),(.05,H-.52),(.05,H-.42),(.12,H-.36),(.14,H-.28),(.26,H-.2),(.36,H-.1),(.4,H-.06),(.4,H+.02),(0,H+.02)], cream); yz([(.052,H-.49),(.066,H-.47),(.052,H-.45)], g); yz([(.4,H-.05),(.415,H-.03),(.4,H-.01)], g)
        for i in range(bays+1):
            y = i*BAY; box((.22, .5, H-.95), (s*(HW-.11), y, .46+(H-.95)/2), cream, .015); box((.3, .62, .46), (s*(HW-.15), y, .23), cream, .02)
            [box((.02, .035, H-1.75), (s*(HW-.23), y+d, 2.55), cream, .008) for d in (-.13, 0, .13)]
            for z, w, t in ((H-.62, .62, .1), (H-.76, .56, .06), (H-.84, .54, .03)): box((.3, w, t), (s*(HW-.13), y, z), g if t < .05 else cream, .015)
        for i in range(bays):   # dado panels
            y = (i+.5)*BAY; sweep('dado', [(0,0),(.018,.01),(.018,.03),(0,.04)], [(lambda u, w, a=a, b=b: (s*(HW-.025-u), y+a*(1.65-w), .72+b*(.18-w))) for a, b in ((-1,-1),(1,-1),(1,1),(-1,1))], g, True)
    # barrel vault with ribs and a skylight slot
    R = HW-.38; a0, a1 = 0, PI; op = .30
    for lo, hi in ((0, PI/2-op), (PI/2+op, PI)):
        A = np.linspace(lo, hi, 26); sweep('vault', [(0, -1), (0, L+1)], [(lambda u, y, a=a: (R*math.cos(a), y, H+R*.82*math.sin(a))) for a in A], cream)
        for q in np.linspace(lo, hi, 5)[1:]: sweep('rail', [(0,-.07),(.07,-.06),(.07,.06),(0,.07)], [(lambda u, w, y=y, q=q: ((R-u)*math.cos(q+w/R), y, H+(R-u)*.82*math.sin(q+w/R))) for y in (-1, L+1)], cream)
        for i in range(bays*2+1): sweep('rib', [(0,-.11 if i % 2 == 0 else -.06),(.1,-.09 if i % 2 == 0 else -.05),(.1,.09 if i % 2 == 0 else .05),(0,.11 if i % 2 == 0 else .06)], [(lambda u, w, a=a, i=i: ((R-u)*math.cos(a), i*BAY/2+w, H+(R-u)*.82*math.sin(a))) for a in A], cream)
        for i in range(bays*2):
            for j in range(4): c = np.linspace(lo, hi, 5); q = (c[j]+c[j+1])/2; r = R-.03; o = lathe([(0,.05),(.04,.045),(.06,.02),(.13,.03),(.16,.0)], (r*math.cos(q), (i+.5)*BAY/2, H+r*.82*math.sin(q)), g, 14, 'rosette'); o.rotation_euler = Vector((-math.cos(q), 0, -math.sin(q))).to_track_quat('Z','Y').to_euler()
    zt = H+R*.82*math.sin(PI/2-op); wt = R*math.sin(op); box((wt*2+.2, L+2, .02), (0, L/2, zt+.5), plain('#dcebff', .5, emit=2.6), 0); [box((.06, L+2, .5), (s*(wt+.03), L/2, zt+.25), cream, 0) for s in (-1, 1)]
    for i in range(bays*4+1): box((wt*2, .05, .06), (0, i*BAY/4, zt+.02), g, .01)
    box((.05, L+2, .06), (0, L/2, zt+.02), g, .01)
    for i in range(bays): area((0, (i+.5)*BAY, zt-.05), (0, (i+.5)*BAY, 0), 150, wt*2, '#fff0dd', BAY*.9)
    # end wall
    box((HW*2+1, .2, 9), (0, L+.1, 4.5), silk, 0); box((HW*2, .05, 1.0), (0, L-.02, .5), cream, 0)
    sweep('arch', [(-.0,0),(.0,.1),(.05,.13),(.12,.13),(.17,.09),(.22,.12),(.3,.1),(.32,0)], [(lambda u, w, p=p, n=n: (p[0]+n[0]*u, L-w, p[1]+n[1]*u)) for p, n in [((-2.3,1.0),(-1,0)),((-2.3,4.4),(-1,0))]+[((-2.3*math.cos(t),4.4+2.3*math.sin(t)),(-math.cos(t),math.sin(t))) for t in np.linspace(0,PI,40)[1:-1]]+[((2.3,4.4),(1,0)),((2.3,1.0),(1,0))]], cream)
    if hero: frame(hero, 2.6, (0, L-.01, 2.85), 0, 1.35, .12, lamp=False); area((0, L-3.2, 5.6), (0, L, 2.9), 160, 1.0, '#ffe6c4')
    lit = plain('#ffd98a', .3, .0, .9)
    if title: text(title[0], .8, (0, L-.05, 5.42), (PI/2,0,0), lit, 'GreatVibes', .02); text(title[1], .34, (0, L-.05, 4.86), (PI/2,0,0), lit, 'Cormorant-600', .012, 1.3)
    for i, s, nm, t, sub in side: 
        d = D.images.load(f'{PHOTOS}/{nm}.jpg', check_existing=True).size; frame(nm, 1.95 if d[1] > d[0] else 1.45, (s*(HW-.01), (i+.5)*BAY, 2.75), -s*PI/2, 1.0, title=t, sub=sub)
    return L
def rope(a, b):
    g = gold('#d8b066', .18); red = scan('velour_velvet', .5, '#8a1220', .5, .7, sat=0, val=2.4)
    for p in (a, b): lathe([(0,.0),(.16,.0),(.16,.02),(.13,.035),(.05,.05),(.028,.08),(.024,.86),(.045,.88),(.045,.92),(.025,.94),(.05,.99),(.03,1.03),(0,1.04)], p, g)
    a, b = Vector(a)+Vector((0,0,.9)), Vector(b)+Vector((0,0,.9)); c = D.curves.new('r', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .02; c.bevel_resolution = 4; s = c.splines.new('POLY'); s.points.add(24)
    for i in range(25): t = i/24; p = a.lerp(b, t); s.points[i].co = (p.x, p.y, p.z-.3*4*t*(1-t), 1)
    c.materials.append(red); link(D.objects.new('rope', c))
def bench(y):
    lea = scan('velour_velvet', .8, '#7a1420', .5, .6, sat=0, val=2.4); box((.62, 1.7, .16), (0, y, .43), lea, .06); box((.6, 1.68, .07), (0, y, .32), gold('#b9893c', .3), .012); [lathe([(0,0),(.03,0),(.04,.06),(.025,.1),(.04,.24),(.05,.29),(0,.29)], (a*.22, y+b*.7, 0), gold('#b9893c', .3), 20) for a in (-1,1) for b in (-1,1)]

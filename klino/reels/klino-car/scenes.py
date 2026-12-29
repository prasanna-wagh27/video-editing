"""Klino reel in the 'car format' (3D story world + step chips + counters + word-box subtitles).
Every cue is in VO seconds, looked up from timing.json with at(sentence, word).
"""
import sys, os, json, math, random
REEL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(REEL, '..', '..', 'style3d')); sys.path.insert(0, os.path.join(REEL, '..', '..', 'style'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from gl3d import *
from world import *
import ui as U
from engine import chunk_words

TIM = json.load(open(os.path.join(REEL, 'timing.json'))); WORDS = TIM['words']
def at(k, sub=None, which='s'):
    for w in WORDS:
        if w['sent'] == k and (sub is None or sub in w['w']): return w[which]
    raise KeyError((k, sub))
VO_END = TIM['t1']; END = 69.8; FPS = 30

R = Renderer(); Wd = World(R); P = Wd.people

# ---------- backgrounds ----------
def grad(top, bot):
    y = np.linspace(0, 1, 1920)[:, None, None]; return (np.array(top)*(1-y)+np.array(bot)*y).repeat(1080, 1).astype('u1')
def sky_bg():
    im = Image.fromarray(grad((122, 170, 226), (222, 234, 246))).convert('RGBA'); L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    rng = random.Random(3)
    for k in range(7):
        cx, cy = rng.randint(-100, 1180), rng.randint(60, 620)
        for j in range(5): r = rng.randint(50, 110); d.ellipse((cx+j*60-r, cy-r*0.6, cx+j*60+r, cy+r*0.6), fill=(255, 255, 255, 150))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(18))); return np.array(im.convert('RGB'))
BG_SKY = sky_bg(); BG_IN = grad((236, 226, 206), (220, 210, 190))
def end_bg():
    y = np.linspace(0, 1, 1920)[:, None]; x = np.linspace(0, 1, 1080)[None, :]
    v = np.sqrt((x-0.5)**2+(y-0.45)**2); a = np.clip(1-v*1.3, 0, 1)[..., None]
    return (np.array([20, 22, 26])*(1-a)+np.array([44, 48, 54])*a).astype('u1')
BG_END = end_bg()
PARTS = [(random.Random(i).uniform(0, 1080), random.Random(i+99).uniform(0, 1920), random.Random(i+7).uniform(2, 5), random.Random(i+3).uniform(8, 30)) for i in range(70)]

def cam(t, keys):
    if t <= keys[0][0]: k = keys[0]; return k[1], k[2], k[3]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            p = U.ease_io((t-a[0])/(b[0]-a[0]))
            return tuple(np.array(a[1])+(np.array(b[1])-np.array(a[1]))*p), tuple(np.array(a[2])+(np.array(b[2])-np.array(a[2]))*p), a[3]+(b[3]-a[3])*p
    k = keys[-1]; return k[1], k[2], k[3]

def draw3d(items, eye, tgt, fov, light, env, bg, blur=0):
    a, VP = R.render(items, eye, tgt, fov=fov, light=light, env=env)
    im = Image.fromarray(composite(bg, a)).convert('RGBA')
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im, VP

def person_items(p, path, t, scale=1.0, wave=0.0, idle_heading=None):
    x, z, h, mv, ph = walk_path(path, t)
    if h is None: h = idle_heading if idle_heading is not None else heading_of(path, t)
    return p.items(x, z, h, ph, mv, scale=scale, wave=wave), (x, z)

def head_pt(xz, y=2.1): return (xz[0], y, xz[1])

def steam(base, VP, t, a=1.0, pt=(-0.35, 1.2, -1.3), scale=1.0):
    q = project(VP, pt)
    if not q: return
    L = Image.new('RGBA', (460, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for k, ox in enumerate((-50, 0, 50)):
        pts = [(230+ox*scale+math.sin(t*2.2+j/9+k*2)*22*scale, 600-j*9*scale) for j in range(0, 55)]
        d.line(pts, fill=(255, 255, 255, int(90*a)), width=int(16*scale), joint='curve')
    L = L.filter(ImageFilter.GaussianBlur(10))
    base.alpha_composite(L, (int(q[0]-230), int(q[1]-600)))

def ripple(base, x, y, t, t0, dur=0.45):
    if not (t0 <= t <= t0+dur): return
    p = (t-t0)/dur; r = 18+50*p
    L = Image.new('RGBA', (240, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.ellipse((120-r, 120-r, 120+r, 120+r), outline=(255, 255, 255, int(230*(1-p))), width=8)
    d.ellipse((120-22, 120-22, 120+22, 120+22), fill=(255, 255, 255, int(160*(1-p))))
    base.alpha_composite(L, (int(x-120), int(y-120)))

def sub_chip(base, t, t0, label, style='yellow', t1=None, check=False, cross=False, y=1566):
    a, sc, dy = U.anim(t, t0, t1, kind='up')
    U.place(base, U.chip_at(label, style, 30, check, cross), 540, y+dy, a, sc)

def top(base, t, t0, label, num=None, t1=None, style='dark'):
    a, sc, dy = U.anim(t, t0, t1, din=0.3, kind='drop')
    U.place(base, U.top_chip(label, num, style), 0, dy, a)

# ---------- shots ----------
CUP = (-0.35, 1.08, -1.3)
BARISTA = [(0, 0.2, -2.5)]

# ----- hook (0-7.85 s): overhead dive onto latte art, ₹5 coin drop, spinning stamp card, rain of money -----
SFX = []   # (time, kind) sound cues, mixed under the VO by main.py
def shot_dive(t):
    p = U.ease_out(U.clamp(t/0.95)); a = 1.25-1.45*p; r = 0.10+0.30*p; h = 0.62-0.42*p
    eye = (CUP[0]+math.sin(a)*r, CUP[1]+0.12+h, CUP[2]+math.cos(a)*r); tgt = (CUP[0], 1.17, CUP[2])
    base, VP = draw3d(Wd.interior(standee=0), eye, tgt, 40-6*p, dict(INTERIOR_LIGHT, radius=1.2, center=CUP), INTERIOR_ENV, BG_IN)
    steam(base, VP, t, 1.0, (-0.35, 1.19, -1.3), 1.4)
    top(base, t, 0, 'कॅफे मालकांसाठी', None, None, 'green')
    return base

COIN = (-0.17, -1.13); COIN_T0, COIN_LAND = at(1, 'फक्त')-0.12, at(1, '५')
def coin_M(t):
    x, z = COIN; y0 = 1.08+0.0045
    if t < COIN_T0: return None
    if t < COIN_LAND:
        q = (t-COIN_T0)/(COIN_LAND-COIN_T0); y = 1.95-(1.95-y0)*q*q
        return chain(T(x, y, z), Rx((t-COIN_T0)*16), Rz((t-COIN_T0)*5))
    u = t-COIN_LAND; y = y0+max(0.0, 0.05*math.sin(u/0.2*math.pi)) if u < 0.2 else y0
    tilt = 0.32*math.exp(-u*3.2)*abs(math.sin(u*22)); spin = u*9
    return chain(T(x, y+0.04*math.sin(tilt), z), Ry(spin), Rx(tilt))
def coin_items(M):
    return [I(Wd.coin, M, gloss=1.0, tint=(1, 1, 1)), I(Wd.coinface, chain(M, T(0, 0.0047, 0), Rx(-math.pi/2)), tex=Wd.t_coin, gloss=1.0, shadow=False),
            I(Wd.coinface, chain(M, T(0, -0.0047, 0), Rx(math.pi/2)), tex=Wd.t_coin, gloss=1.0, shadow=False)]
def flash(base, VP, pt, t, t0, dur=0.45, col=(255, 214, 90)):
    if not (t0 <= t <= t0+dur): return
    q = project(VP, pt)
    if not q: return
    p = (t-t0)/dur; L = Image.new('RGBA', (900, 900), (0, 0, 0, 0)); d = ImageDraw.Draw(L); r = 60+330*U.ease_out(p)
    d.ellipse((450-r, 450-r*0.45, 450+r, 450+r*0.45), outline=col+(int(230*(1-p)),), width=12)
    for k in range(10):
        ang = k*math.pi/5+0.3; rr = 80+260*U.ease_out(p)
        x, y = 450+math.cos(ang)*rr, 450+math.sin(ang)*rr*0.6; sz = 10*(1-p)+2
        d.ellipse((x-sz, y-sz, x+sz, y+sz), fill=col+(int(255*(1-p)),))
    base.alpha_composite(L, (int(q[0]-450), int(q[1]-450)))
def shot_coin(t):
    eye, tgt, fov = cam(t, [(0.95, (0.12, 1.24, -0.62), (-0.24, 1.13, -1.2), 38), (3.1, (-0.02, 1.2, -0.7), (-0.22, 1.11, -1.18), 34)])
    M = coin_M(t); ex = coin_items(M) if M is not None else []
    base, VP = draw3d(Wd.interior(standee=0, extra=ex), eye, tgt, fov, dict(INTERIOR_LIGHT, radius=1.2, center=(-0.2, 1.1, -1.25)), INTERIOR_ENV, BG_IN)
    steam(base, VP, t, 1.0, (-0.35, 1.19, -1.3), 1.0)
    top(base, t, 0, 'कॅफे मालकांसाठी', None, COIN_LAND-0.1, 'green')
    flash(base, VP, (COIN[0], 1.09, COIN[1]), t, COIN_LAND)
    U.counter(base, t, COIN_LAND-0.05, '₹5', 'रोजचा खर्च', 470, 'green', bump=COIN_LAND)
    return base

CARD_TEX = R.texture(U.stamp_card_img(4, 0, 1, 900, 540)); CARD_FACE = R.mesh(quad_arr(0.36, 0.216)); CARD_POS = (-0.3, 1.45, -1.2)
CARD_SLAB = R.mesh(Builder().add(rbox(0.36, 0.006, 0.216, 0.025), (24, 150, 70)).array())
CARD_T0 = at(1, 'हा')+0.05
def card_items(t):
    if t < CARD_T0: return []
    p = U.clamp((t-CARD_T0)/0.75); sc = U.ease_back(p, 1.4) if p < 1 else 1.0
    spin = (1-U.ease_out(p))*math.pi*4; bob = math.sin(t*2.0)*0.02; sway = math.sin(t*1.3)*0.18
    B = chain(T(CARD_POS[0], CARD_POS[1]+bob, CARD_POS[2]), Ry(spin+sway), Rx(-0.12), S(max(sc*1.35, 0.001)))
    return [I(CARD_SLAB, chain(B, Rx(math.pi/2)), gloss=0.6), I(CARD_FACE, chain(B, T(0, 0, 0.004)), tex=CARD_TEX, gloss=0.5),
            I(CARD_FACE, chain(B, T(0, 0, -0.004), Ry(math.pi)), tex=CARD_TEX, gloss=0.5)]
def sparkles(base, VP, pt, t, t0, n=14, rad=260):
    q = project(VP, pt)
    if not q or t < t0: return
    d = ImageDraw.Draw(base, 'RGBA'); rng = random.Random(5)
    for k in range(n):
        ph = rng.uniform(0, 6.28); sp = rng.uniform(0.6, 1.4); rr = rad*rng.uniform(0.6, 1.1)
        a = ph+(t-t0)*sp; x, y = q[0]+math.cos(a)*rr, q[1]+math.sin(a)*rr*0.7; tw = 0.5+0.5*math.sin(t*6+ph*3)
        sz = 4+7*tw; al = int(220*tw*U.clamp((t-t0)/0.4))
        d.polygon([(x, y-sz*2), (x+sz*0.5, y), (x, y+sz*2), (x-sz*0.5, y)], fill=(255, 236, 150, al))
        d.polygon([(x-sz*2, y), (x, y+sz*0.5), (x+sz*2, y), (x, y-sz*0.5)], fill=(255, 236, 150, al))
def shot_card(t):
    eye, tgt, fov = cam(t, [(3.1, (0.25, 1.5, -0.05), (-0.28, 1.38, -1.2), 40), (4.45, (0.08, 1.52, -0.15), (-0.3, 1.42, -1.2), 37)])
    M = coin_M(t)
    base, VP = draw3d(Wd.interior(standee=0, extra=card_items(t)+coin_items(M)), eye, tgt, fov, dict(INTERIOR_LIGHT, radius=2.0, center=(-0.3, 1.2, -1.3)), INTERIOR_ENV, BG_IN)
    sparkles(base, VP, CARD_POS, t, CARD_T0+0.3)
    flash(base, VP, CARD_POS, t, CARD_T0+0.5, 0.5, (90, 230, 140))
    sub_chip(base, t, at(1, 'टूल')-0.05, 'Digital Stamp Card', 'green', check=True)
    return base

rng_ = random.Random(21); RAIN = []
for k in range(90):
    t0 = 4.5+rng_.uniform(0, 2.4); kind = 'note' if k % 3 == 0 else 'coin'
    x = rng_.uniform(-1.9, 1.7); z = rng_.uniform(-1.5, -1.15) if x > 0.6 else rng_.uniform(-1.85, -1.15)
    if abs(x-CUP[0]) < 0.14 and abs(z-CUP[2]) < 0.14: x += 0.3
    RAIN.append((t0, kind, x, z, rng_.uniform(0, 6.28), rng_.uniform(0, 0.006)))
RAIN_LANDS = sorted(t0+0.55 for t0, *_ in RAIN)
def rain_items(t):
    out = []
    for t0, kind, x, z, rot, dy in RAIN:
        if t < t0: continue
        q = U.clamp((t-t0)/0.55); yl = 1.08+(0.0045 if kind == 'coin' else 0.002)+dy; y = 2.7-(2.7-yl)*q*q
        if kind == 'coin':
            tilt = (1-q)*(t-t0)*14
            M = chain(T(x, y+0.003, z), Ry(rot), Rx(tilt), S(1.6)); out += coin_items(M)
        else:
            fl = (1-q); M = chain(T(x+math.sin((t-t0)*7+rot)*0.08*fl, y, z), Ry(rot+(t-t0)*3*fl), Rx(-math.pi/2+math.sin((t-t0)*9)*0.9*fl), Rz(math.sin((t-t0)*6)*0.5*fl), S(1.7))
            out.append(I(Wd.note, M, tex=Wd.t_note, gloss=0.1))
    return out
def shot_rain(t):
    eye, tgt, fov = cam(t, [(4.45, (0.25, 1.55, 0.25), (-0.3, 1.3, -1.3), 42), (5.6, (0.6, 1.7, 1.2), (-0.1, 1.3, -1.5), 44), (7.85, (1.25, 1.9, 2.8), (0.05, 1.38, -1.65), 46)])
    its = Wd.interior(standee=0, extra=card_items(t)+coin_items(coin_M(t))+rain_items(t)+Wd.barista.items(0.25, -2.5, 0.0, t*0.7, 0.0))
    base, VP = draw3d(its, eye, tgt, fov, INTERIOR_LIGHT, INTERIOR_ENV, BG_IN)
    sparkles(base, VP, CARD_POS, t, 4.0)
    t15 = at(1, '१५')-0.1; t20 = at(1, '२०')
    if t < t20:
        v = int(round(15000*U.ease_out(U.clamp((t-t15)/0.4))/500)*500)
        U.counter(base, t, t15, f'+₹{v:,}', 'महिन्याला एक्स्ट्रा फायदा', 470, 'green')
    else:
        U.counter(base, t, t20-0.3, '+₹15–20K', 'महिन्याला एक्स्ट्रा फायदा', 470, 'green', bump=t20)
    return base

def cars(t, sched):
    out = []
    for ci, (t0, lane, d) in enumerate(sched):
        x = -26*d+(t-t0)*8.5*d
        if abs(x) < 30: out += Wd.cars[ci % 3].items(x, lane, math.pi/2*d, abs(t-t0)*8.5)
    return out
P1_C = [(7.85, -7.0, -2.4), (9.6, 0.5, -2.4), (10.3, 1.0, -4.4), (11.3, 1.0, -4.4), (11.9, 0.8, -2.6), (13.2, -5.2, -2.0)]
P2_C = [(7.85, 9.5, -2.1), (10.2, 1.5, -2.3), (10.8, 1.0, -4.4), (11.9, 1.0, -4.4), (12.4, 1.3, -2.7), (13.2, 6.0, -2.2)]
P3_C = [(7.85, -12, 4.0), (13.2, 12, 4.4)]   # passer-by on the far pavement edge (road side)
def shot_customers(t):
    eye, tgt, fov = cam(t, [(7.85, (-1.6, 1.9, 9.2), (0.5, 1.9, -3.0), 46), (13.15, (0.6, 1.9, 8.3), (0.5, 1.9, -3.0), 46)])
    i1, p1 = person_items(P[0], P1_C, t); i2, p2 = person_items(P[1], P2_C, t)
    base, VP = draw3d(Wd.exterior(extra=i1+i2+cars(t, [(7.94, 1.3, 1)])), eye, tgt, fov, EXTERIOR_LIGHT, EXTERIOR_ENV, BG_SKY)
    top(base, t, 7.95, 'रोज नवीन कस्टमर्स')
    q = project(VP, (1.0, 3.0, -3.7))
    if q:
        a, sc, dy = U.anim(t, at(2, 'कॉफी')-0.1, at(2, 'बिल')-0.2); U.place(base, U.chip_at('कॉफी', 'white', 30, check=True), q[0], q[1]+dy, a, sc)
    q = project(VP, head_pt(p1))
    if q:
        a, sc, dy = U.anim(t, at(2, 'बिल')-0.1, at(2, 'जातात')+0.2); U.place(base, U.chip_at('बिल ₹140', 'yellow', 28), q[0], q[1]+dy, a, sc)
    return base

P1_D = [(13.1, -0.6, -2.0), (15.9, -6.8, -1.7)]
def shot_return_rate(t):
    eye, tgt, fov = cam(t, [(13.1, (3.4, 1.25, 1.8), (-3.5, 1.4, -2.4), 44), (15.9, (2.6, 1.2, 1.4), (-4.5, 1.4, -2.2), 42)])
    i1, p1 = person_items(P[0], P1_D, t)
    base, VP = draw3d(Wd.exterior(extra=i1), eye, tgt, fov, EXTERIOR_LIGHT, EXTERIOR_ENV, BG_SKY)
    t0 = at(3, 'किती')-0.15; n = 0 if t < at(3, 'पुन्हा') else min(3, 1+int((t-at(3, 'पुन्हा'))/0.22))
    bumps = [at(3, 'पुन्हा')+k*0.22 for k in range(3)]; bump = max([b for b in bumps if b <= t], default=None)
    U.counter(base, t, t0, str(n), 'पुन्हा येणारे कस्टमर्स', 470, 'dark', bump=bump)
    sub_chip(base, t, at(4, 'खूप')-0.05, 'खूप कमी', 'amber')
    return base

CUST_E = [(15.85, 0.0, -0.55), (18.62, 0.0, -0.55), (19.0, 0.5, 0.2), (20.5, 3.6, 2.4)]
def shot_review_ask(t):
    eye, tgt, fov = cam(t, [(15.85, (-2.7, 1.7, 1.5), (0.0, 1.4, -1.5), 44), (20.45, (-2.3, 1.65, 1.15), (0.1, 1.4, -1.5), 43)])
    ic, pc = person_items(P[2], CUST_E, t, idle_heading=math.pi)
    wave = U.clamp((t-at(5, 'Google'))/0.3)*U.clamp((at(5, 'तर')+0.2-t)/0.3)
    its = Wd.interior(standee=0, extra=Wd.barista.items(0.0, -2.45, 0.0, t*0.7, 0.0, wave=wave)+ic)
    base, VP = draw3d(its, eye, tgt, fov, INTERIOR_LIGHT, INTERIOR_ENV, BG_IN)
    top(base, t, 15.95, 'रिव्ह्यू मागितला तर?')
    q = project(VP, (0.0, 1.98, -2.45))
    if q:
        a, sc, dy = U.anim(t, at(5, 'Google')-0.2, at(5, 'हो')-0.1); U.place(base, U.bubble('Google Review द्याल?'), q[0], q[1]+dy, a, sc)
    q = project(VP, head_pt(pc, 2.0))
    if q:
        a, sc, dy = U.anim(t, at(5, 'हो')-0.15, at(5, 'बाहेर')+0.1); U.place(base, U.bubble('हो, देतो!'), q[0], q[1]+dy, a, sc)
    a, sc, dy = U.anim(t, at(5, 'पडताच')-0.1, kind='drop'); U.place(base, U.review_card(0), 220, 330+dy, a, sc)
    sub_chip(base, t, at(5, 'विसरतात')-0.05, 'विसरले', 'amber')
    return base

STANDEE_POP = at(6, 'Klino')-0.3
def standee_scale(t):
    if t < STANDEE_POP: return 0.0
    return max(0.001, U.ease_back(U.clamp((t-STANDEE_POP)/0.5), 2.2))
def shot_klino(t):
    eye, tgt, fov = cam(t, [(20.45, (1.7, 2.15, 2.5), (-0.6, 1.3, -1.4), 46), (21.4, (0.2, 1.85, 1.2), (-1.0, 1.3, -1.4), 44),
                            (22.5, (-0.7, 1.6, 0.25), (-1.3, 1.3, -1.4), 41), (24.6, (-0.95, 1.5, -0.35), (-1.3, 1.22, -1.42), 39)])
    its = Wd.interior(standee=standee_scale(t), extra=Wd.barista.items(0.25, -2.5, 0.0, t*0.7, 0.0))
    base, VP = draw3d(its, eye, tgt, fov, dict(INTERIOR_LIGHT, radius=3.2, center=(-0.8, 1.1, -1.5)), INTERIOR_ENV, BG_IN)
    top(base, t, 20.55, 'इथेच कामाला येतो Klino', None, at(7, 'काऊंटरवर')-0.2, 'green')
    top(base, t, at(7, 'काऊंटरवर'), 'काऊंटरवर फक्त एक QR', 1)
    if STANDEE_POP <= t <= STANDEE_POP+0.6:   # sparkle ring
        q = project(VP, (-1.3, 1.35, -1.4))
        if q:
            p = (t-STANDEE_POP)/0.6; L = Image.new('RGBA', (700, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(L); r = 80+250*p
            d.ellipse((350-r, 350-r, 350+r, 350+r), outline=(31, 181, 81, int(220*(1-p))), width=10)
            base.alpha_composite(L, (int(q[0]-350), int(q[1]-350)))
    return base

PHX, PHY = 450, 390
def phone_at(base, t, t0, t1, key, fn, x=PHX, y=PHY):
    if t < t0: return
    p = U.ease_out(U.clamp((t-t0)/0.45)); yy = y+(1-p)*1300
    if t > t1: yy += U.ease_io(U.clamp((t-t1)/0.35))*1400
    U.place(base, U.phone(fn, key), x, yy)
def shot_scan(t):
    eye, tgt, fov = cam(t, [(24.6, (-0.95, 1.5, -0.35), (-1.3, 1.22, -1.42), 39), (30.6, (-0.8, 1.47, -0.5), (-1.3, 1.21, -1.42), 39)])
    base, VP = draw3d(Wd.interior(standee=1.0), eye, tgt, fov, dict(INTERIOR_LIGHT, radius=2.2, center=(-1.1, 1.1, -1.4)), INTERIOR_ENV, BG_IN)
    top(base, t, 0, 'काऊंटरवर फक्त एक QR', 1)
    tf = at(8, 'की'); tc = at(8, 'Digital')-0.1
    if t < tf: key, fn = 'scan0', (lambda im, d: U.scr_scan(im, d, 0))
    elif t < tc: key, fn = 'scan1', (lambda im, d: U.scr_scan(im, d, 1))
    else: key, fn = 'card1', (lambda im, d: U.scr_card(im, d, 1))
    phone_at(base, t, at(8, 'कस्टमरने')-0.1, 30.35, key, fn)
    sub_chip(base, t, at(8, 'App')-0.1, 'App डाऊनलोड नको', 'dark', at(8, 'Digital')-0.2, check=True)
    sub_chip(base, t, at(8, 'सुरू')-0.1, 'स्टॅम्प कार्ड सुरू', 'green', 30.4, check=True)
    return base

def shot_stamps(t):
    eye, tgt, fov = cam(t, [(30.6, (0.4, 1.65, 1.0), (0.0, 1.3, -1.6), 44), (33.4, (0.1, 1.6, 0.8), (0.0, 1.3, -1.6), 44)])
    base, VP = draw3d(Wd.interior(standee=1.0, extra=Wd.barista.items(0.25, -2.5, 0.0, t*0.7, 0.0)), eye, tgt, fov, INTERIOR_LIGHT, INTERIOR_ENV, BG_IN, blur=9)
    top(base, t, 30.62, 'प्रत्येक व्हिजिटला स्टॅम्प', 2)
    ts = at(9, 'स्टॅम्प')-0.1; n = 0 if t < ts else min(9, 1+int((t-ts)/0.115)); tg = at(9, 'ऑफर')-0.1
    glow = int(round(U.clamp((t-tg)/0.3)*5)) if t >= tg else 0
    a, sc, dy = U.anim(t, 30.62, kind='pop'); bump = 1.0
    if t >= ts: bump = 1+0.015*math.sin((t-ts)*55)*math.exp(-max(0, t-ts-1.0)*4)
    U.place(base, U.stamp_card(n, glow), 90, 640+dy, a, sc*bump)
    sub_chip(base, t, tg, '१०वी कॉफी फ्री', 'yellow')
    return base

P1_I = [(33.4, -4.6, -2.2), (35.5, 0.6, -2.4), (36.25, 1.0, -3.7)]
def shot_regular(t):
    i1, p1 = person_items(P[0], P1_I, t)
    eye, tgt, fov = cam(t, [(33.4, (-3.0, 1.8, 4.6), (-2.6, 1.3, -2.6), 44), (36.2, (1.4, 1.8, 4.4), (0.8, 1.35, -2.8), 44)])
    base, VP = draw3d(Wd.exterior(extra=i1), eye, tgt, fov, EXTERIOR_LIGHT, EXTERIOR_ENV, BG_SKY)
    top(base, t, 0, 'प्रत्येक व्हिजिटला स्टॅम्प', 2)
    q = project(VP, head_pt(p1, 2.15))
    if q:
        a, sc, dy = U.anim(t, at(10, 'वन-टाईम')-0.15, at(10, 'Regular')-0.15); U.place(base, U.chip_at('वन-टाईम कस्टमर', 'grey', 28), q[0], q[1]+dy, a, sc)
        a, sc, dy = U.anim(t, at(10, 'Regular')-0.1); U.place(base, U.chip_at('Regular', 'green', 30, check=True), q[0], q[1]+dy, a, sc)
    return base

STREAM = []
for i in range(7):
    ts = 36.0+i*0.78; side = -1 if i % 2 == 0 else 1; z = -2.0-0.25*(i % 3)
    STREAM.append((P[i % len(P)], [(ts, side*8.5, z), (ts+2.1, 1.0+side*0.3, -2.6), (ts+2.6, 1.0, -4.4)], ts+2.45))
def shot_growth(t):
    eye, tgt, fov = cam(t, [(36.2, (-3.6, 5.0, 11.6), (0.5, 3.0, -3.0), 42), (42.0, (2.6, 4.6, 11.2), (0.5, 3.0, -3.0), 42)])
    its = []
    for p, path, te in STREAM: its += person_items(p, path, t)[0]
    base, VP = draw3d(Wd.exterior(extra=its+cars(t, [(35.4, 4.6, 1), (37.2, 1.3, -1), (39.6, 4.6, 1)])), eye, tgt, fov, dict(EXTERIOR_LIGHT, radius=14), EXTERIOR_ENV, BG_SKY)
    q = project(VP, (1.0, 4.6, -3.6))
    for p, path, te in STREAM:
        if q and te <= t <= te+1.1:
            a, sc, dy = U.anim(t, te, te+0.75); U.place(base, U.chip_at('पुन्हा आले', 'green', 26, check=True), q[0], q[1]-60*U.clamp((t-te)/1.1)+dy, a, sc)
    t0 = at(11, 'महिन्याला')-0.1; p = U.ease_out(U.clamp((t-t0-0.2)/2.8)); n = int(round(4+69*p))
    U.counter(base, t, t0, str(n), 'पुन्हा येणारे कस्टमर्स', 470, 'green')
    sub_chip(base, t, at(11, '१५')-0.1, '+₹15–20K महिना', 'green')
    return base

def shot_reviews(t):
    eye, tgt, fov = cam(t, [(42.0, (0.6, 2.5, 6.4), (0.0, 3.1, -3.9), 44), (45.1, (-0.5, 2.7, 5.4), (0.0, 3.1, -3.9), 44)])
    base, VP = draw3d(Wd.exterior(), eye, tgt, fov, EXTERIOR_LIGHT, EXTERIOR_ENV, BG_SKY)
    top(base, t, 42.05, '5-Star Google Reviews', 3)
    t0 = at(12, '5-Star')-0.2
    for k in range(5):
        q = project(VP, (-1.6+k*0.8, 5.1+0.12*math.sin(t*3+k), -3.9))
        if q:
            a, sc, dy = U.anim(t, t0+k*0.09, kind='pop', din=0.4); U.place(base, U.star_sprite(), q[0], q[1], a, sc)
    sub_chip(base, t, at(12, 'Google')-0.1, 'नवीन 5-Star रिव्ह्यू', 'white')
    return base

TAPS = [at(13, 'आवडलेल्या')+0.3, at(13, 'गोष्टींवर')+0.15, at(13, 'टॅप')]
TYPE0, TYPE1 = at(13, 'सेकंदांत')-0.05, at(13, 'करतं')+0.3; POST = at(13, 'पोस्ट')
RPX, RPY = 305, 385
CHIP_C = [(143, 202), (327, 202), (143, 257)]
def shot_ai_review(t):
    eye, tgt, fov = cam(t, [(45.1, (4.0, 1.4, 2.2), (2.7, 0.95, 0.6), 42), (52.2, (3.7, 1.35, 2.0), (2.7, 0.95, 0.6), 42)])
    its = Wd.interior(standee=1.0, extra=[I(Wd.cup, T(2.75, 0.78, 0.62), gloss=0.7)], sitters=False)
    base, VP = draw3d(its, eye, tgt, fov, dict(INTERIOR_LIGHT, radius=3.5, center=(2.0, 0.8, 0)), INTERIOR_ENV, BG_IN, blur=8)
    top(base, t, 0, '5-Star Google Reviews', 3)
    taps = sum(1 for x in TAPS if t >= x); words = int(U.clamp((t-TYPE0)/(TYPE1-TYPE0))*len(U.REVIEW)); posted = int(t >= POST+0.15)
    phone_at(base, t, 45.15, 52.0, ('rev', taps, words, posted), lambda im, d: U.scr_review(im, d, taps, words, posted), RPX, RPY)
    for x, (cx, cy) in zip(TAPS, CHIP_C): ripple(base, RPX+cx, RPY+cy, t, x)
    ripple(base, RPX+235, RPY+603, t, POST)
    return base

def shot_no_fake(t):
    eye, tgt, fov = cam(t, [(52.2, (4.6, 2.3, 7.2), (0.0, 1.9, -3.5), 44), (54.3, (3.4, 2.1, 7.6), (0.0, 1.9, -3.5), 44)])
    base, VP = draw3d(Wd.exterior(), eye, tgt, fov, EXTERIOR_LIGHT, EXTERIOR_ENV, BG_SKY)
    top(base, t, 52.25, 'कस्टमर स्वतः पोस्ट करतो', 3)
    n = (1 if t >= at(14, 'फेक')-0.15 else 0)+(1 if t >= at(14, 'स्पॅम')-0.15 else 0)
    if n: a, sc, dy = U.anim(t, at(14, 'फेक')-0.15, kind='pop'); U.place(base, U.rows_card(n), 220, 560, a, sc)
    return base

def shot_safe(t):
    eye, tgt, fov = cam(t, [(54.3, (-1.2, 2.4, 7.2), (0.0, 2.6, -3.9), 44), (57.45, (0.6, 2.6, 6.4), (0.0, 2.6, -3.9), 44)])
    base, VP = draw3d(Wd.exterior(), eye, tgt, fov, EXTERIOR_LIGHT, EXTERIOR_ENV, BG_SKY)
    top(base, t, 54.35, 'Google प्रोफाइल सुरक्षित', 3)
    a, sc, dy = U.anim(t, at(15, 'प्रोफाइल')-0.2, kind='pop', din=0.45); U.place(base, U.shield(), 540, 820+math.sin(t*2.4)*8, a, sc)
    sub_chip(base, t, at(15, 'रिस्कच')-0.1, 'बॅनची रिस्क नाही', 'green', check=True)
    return base

def shot_price(t):
    ang = 0.45-0.9*U.ease_io(U.clamp((t-57.45)/4.45))
    eye = (CUP[0]+math.sin(ang)*0.55, 1.32, CUP[2]+math.cos(ang)*0.55); tgt = (CUP[0], 1.15, CUP[2])
    base, VP = draw3d(Wd.interior(standee=1.0), eye, tgt, 38, dict(INTERIOR_LIGHT, radius=1.8, center=CUP), INTERIOR_ENV, BG_IN)
    steam(base, VP, t, 1.0, (-0.35, 1.19, -1.3), 1.0)
    t0 = at(16, '१५००')-0.2; p = U.ease_out(U.clamp((t-t0)/0.6)); v = int(round(1500*p/10)*10)
    U.counter(base, t, at(16, 'वर्षाला')-0.1, f'₹{v:,}', 'वर्षाला', 470, 'green', t1=at(16, 'दिवसाचे')-0.25)
    U.counter(base, t, at(16, 'दिवसाचे')-0.1, '₹5', 'दिवसाला', 470, 'green', bump=at(16, '५'))
    return base

def shot_cta(t):
    base = Image.fromarray(BG_END).convert('RGBA'); d = ImageDraw.Draw(base, 'RGBA')
    for (x, y, r, sp) in PARTS:
        yy = (y-t*sp) % 1920; tw = 0.5+0.5*math.sin(t*1.7+x)
        d.ellipse((x-r, yy-r, x+r, yy+r), fill=(255, 220, 160, int(40+60*tw)))
    tk = at(18, 'Klino')
    a, sc, dy = U.anim(t, 61.95, kind='pop'); bump = 1+0.1*math.exp(-max(0, t-tk)*7)*math.sin(max(0, t-tk)*28) if t >= tk else 1
    U.place(base, U.comment_pill('KLINO'), 540, 330, a, sc*bump*1.2)
    a, sc, dy = U.anim(t, 62.1, at(19, 'आम्ही')-0.2, kind='fade'); U.place(base, U.text_spr('Digital Stamp Card + Google Reviews', '500', 36, (220, 224, 230)), 540, 450, a)
    a, sc, dy = U.anim(t, at(19, 'आम्ही'), kind='fade'); U.place(base, U.text_spr('सगळी माहिती DM मध्ये', '600', 42, (220, 224, 230)), 540, 452, a)
    n = min(10, 1+int(max(0, t-62.3)/0.28)); glow = 5 if n >= 10 else 0
    a, sc, dy = U.anim(t, 62.0, kind='up', din=0.5)
    U.place(base, U.stamp_card(n, glow), 90, 640+dy+math.sin(t*1.6)*10, a, sc)
    return base

def shot_end(t):
    base = Image.new('RGBA', (1080, 1920), (243, 241, 236, 255)); d = ImageDraw.Draw(base)
    d.ellipse((-300, 1560, 1380, 2900), fill=(232, 228, 218))
    a, sc, dy = U.anim(t, 67.6, kind='pop')
    U.place(base, U.logo_spr(200), 370, 800+dy, a, sc)
    U.place(base, U.text_spr('Klino', '700', 130, (11, 22, 38)), 640, 790+dy, a)
    a2, _, dy2 = U.anim(t, 67.85, kind='up')
    U.place(base, U.text_spr('कस्टमर्स परत येतात. रिव्ह्यूज वाढतात.', '600', 46, (18, 120, 58)), 540, 980+dy2, a2)
    a3, sc3, dy3 = U.anim(t, 68.1, kind='pop'); U.place(base, U.comment_pill('KLINO', dark=True), 540, 1150, a3, sc3*1.05)
    U.place(base, U.text_spr('klino.in', '500', 36, (120, 126, 134)), 540, 1270, a3)
    return base

SHOTS = [(0.0, 0.95, shot_dive), (0.95, 3.1, shot_coin), (3.1, 4.45, shot_card), (4.45, 7.85, shot_rain), (7.85, 13.15, shot_customers), (13.15, 15.85, shot_return_rate),
         (15.85, 20.45, shot_review_ask), (20.45, 24.6, shot_klino), (24.6, 30.6, shot_scan), (30.6, 33.4, shot_stamps),
         (33.4, 36.2, shot_regular), (36.2, 42.0, shot_growth), (42.0, 45.1, shot_reviews), (45.1, 52.2, shot_ai_review),
         (52.2, 54.3, shot_no_fake), (54.3, 57.45, shot_safe), (57.45, 61.9, shot_price), (61.9, 67.55, shot_cta), (67.55, END+1, shot_end)]

# ---------- subtitles ----------
CHUNKS = chunk_words(WORDS); SUBS = []
for ci, c in enumerate(CHUNKS):
    show = c[0]['s']-0.05; nxt = CHUNKS[ci+1][0]['s']-0.05 if ci+1 < len(CHUNKS) else 67.55
    hide = min(nxt, c[-1]['e']+0.6) if nxt-c[-1]['e'] > 0.9 else nxt
    SUBS.append((show, min(hide, 67.55), c, tuple(w['w'] for w in c)))

CUTS = [a for a, b, fn in SHOTS][1:]
WHIP_SKIP = {67.55}
def whip(img, k, direction=1):
    """Horizontal motion smear for the first frames after a cut (k: 1 -> 0)."""
    a = np.asarray(img).astype('f4'); acc = np.zeros_like(a); n = 9; step = int(10*k)+1
    for i in range(n):
        acc += np.roll(a, (i-n//2)*step*direction+int(60*k*direction), axis=1)
    return Image.fromarray((acc/n).astype('u1'))
def frame(t):
    for a, b, fn in SHOTS:
        if a <= t < b: base = fn(t); break
    for ci, c in enumerate(CUTS):
        if c not in WHIP_SKIP and c <= t < c+0.14:
            base = whip(base, 1-(t-c)/0.14, 1 if ci % 2 == 0 else -1); break
    if t < 67.55: U.place(base, U.watermark(), 0, 0)
    for show, hide, c, tokens in SUBS:
        if show <= t < hide:
            act = -1
            for i, w in enumerate(c):
                if w['s'] <= t: act = i
            U.place(base, U.sub_sprite(tokens, act), 0, U.SUBY)
    return base.convert('RGB')

# ---------- sound cues (quiet, under the VO) ----------
def sfx_events():
    ev = [(c-0.12, 'whoosh') for c in CUTS if c not in WHIP_SKIP]
    ev += [(COIN_LAND, 'clink'), (COIN_LAND+0.2, 'tick'), (CARD_T0+0.05, 'whoosh'), (CARD_T0+0.5, 'ding')]
    ev += [(x, 'clink') for x in RAIN_LANDS[::6]]
    ev += [(at(1, '२०'), 'pop'), (at(3, 'पुन्हा'), 'pop'), (at(4, 'खूप'), 'pop'), (at(5, 'Google')-0.2, 'pop'), (at(5, 'हो')-0.15, 'pop'),
           (at(5, 'पडताच')-0.1, 'pop'), (STANDEE_POP, 'whoosh'), (STANDEE_POP+0.25, 'ding'), (at(7, 'काऊंटरवर'), 'pop'),
           (at(8, 'कस्टमरने')-0.1, 'whoosh'), (at(8, 'की'), 'ding'), (at(8, 'App')-0.1, 'pop'), (at(8, 'Digital')-0.1, 'pop'),
           (30.62, 'pop'), (at(9, 'ऑफर')-0.1, 'ding'), (at(10, 'Regular')-0.1, 'ding'), (at(12, '5-Star')-0.2, 'pop')]
    ts = at(9, 'स्टॅम्प')-0.1; ev += [(ts+k*0.115, 'tick') for k in range(9)]
    ev += [(te, 'tick') for p, path, te in STREAM]
    ev += [(x, 'tick') for x in TAPS] + [(POST, 'ding'), (45.15, 'whoosh')]
    ev += [(at(14, 'फेक')-0.15, 'pop'), (at(14, 'स्पॅम')-0.15, 'pop'), (at(15, 'प्रोफाइल')-0.2, 'ding'), (at(16, 'दिवसाचे')-0.1, 'pop')]
    ev += [(61.95, 'pop'), (at(18, 'Klino'), 'pop'), (67.6, 'ding')] + [(62.3+k*0.28, 'tick') for k in range(9)]
    return sorted(ev)

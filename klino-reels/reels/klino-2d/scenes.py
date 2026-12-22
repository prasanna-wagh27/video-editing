"""Klino reel v3: 2D illustration style (style C). Every cue is in VO seconds via at(sentence, word)."""
import sys, os, json, math, random, subprocess
REEL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(REEL, '..', '..', 'style2d')); sys.path.insert(0, os.path.join(REEL, '..', '..', 'style3d')); sys.path.insert(0, os.path.join(REEL, '..', '..', 'style'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from chars2d import *
import ui as U
from engine import chunk_words

TIM = json.load(open(os.path.join(REEL, 'timing.json'))); WORDS = TIM['words']
def at(k, sub=None, which='s'):
    for w in WORDS:
        if w['sent'] == k and (sub is None or sub in w['w']): return w[which]
    raise KeyError((k, sub))
END = 69.8; FPS = 30

# ---- voice loudness per frame (for talking mouths) ----
def _env():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(REEL, 'public', 'vo.mp3'), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, 'f4'); hop = 16000//60; n = len(v)//hop
    r = np.sqrt((v[:n*hop].reshape(n, hop)**2).mean(1)); r = r/np.percentile(r, 95); return np.clip(r, 0, 1.2)
ENV = _env()
def loud(t): i = int(t*60); return float(ENV[i]) if 0 <= i < len(ENV) else 0.0
def talk(t, t0, t1):
    if not (t0 <= t <= t1): return 0.0
    return clamp(loud(t)*1.1)*(0.55+0.45*abs(math.sin(t*23)))

SURF = skia.Surface(W, H)
def begin(bg=(0, 0, 0)):
    cv = SURF.getCanvas(); cv.resetMatrix(); cv.clear(C(bg)); return cv
def snap():
    arr = SURF.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
    return Image.fromarray(np.ascontiguousarray(arr)).convert('RGBA')

def top(base, t, t0, label, num=None, t1=None, style='dark'):
    a, sc, dy = U.anim(t, t0, t1, din=0.3, kind='drop'); U.place(base, U.top_chip(label, num, style), 0, dy, a)
def sub_chip(base, t, t0, label, style='yellow', t1=None, check=False, y=1566):
    a, sc, dy = U.anim(t, t0, t1, kind='up'); U.place(base, U.chip_at(label, style, 30, check), 540, y+dy, a, sc)
def chip_world(base, cam, t, x, y, t0, label, style, t1=None, check=False, size=28):
    sx, sy = cam.to_screen(x, y); a, sc, dy = U.anim(t, t0, t1, kind='pop'); U.place(base, U.chip_at(label, style, size, check), sx, sy+dy, a, sc)

# ================= hook =================
def table_bg(cv):
    cv.drawRect(skia.Rect(-1500, -1500, 2600, 3500), paint((246, 240, 230)))
    rng = random.Random(4)
    for k in range(26):
        x = rng.uniform(-700, 1700); y = rng.uniform(-600, 2500)
        curve(cv, ['M', (x, y), 'Q', (x+150, y+rng.uniform(-60, 60)), (x+300, y+rng.uniform(-80, 80))], (222, 214, 204), 3)
    rrect(cv, -1500, 1560, 2600, 1600, 0, (236, 226, 212), None)
CUPC = (540, 1070)
def latte_steam(cv, t, a=1.0):
    for k in range(3):
        ph = t*1.6+k*2.1; r = 60+k*55
        p = skia.Path(); p.addArc(skia.Rect(CUPC[0]-r, CUPC[1]-r, CUPC[0]+r, CUPC[1]+r), (ph*57) % 360, 110)
        cv.drawPath(p, paint((255, 255, 255), 120*a, True, 14))

def shot_dive(t):
    cv = begin(); p = eo(t/0.95)
    cam = Cam(CUPC[0], 1000+(CUPC[1]-1000)*(1-p), 0.62+0.38*p, -28*(1-p)); cv.save(); cam.apply(cv)
    table_bg(cv); cup_top(cv, CUPC[0], CUPC[1], 1.0, t*14); latte_steam(cv, t)
    cv.restore(); base = snap()
    top(base, t, -0.3, 'कॅफे मालकांसाठी', None, None, 'green')
    return base

COINP = (810, 1330); COIN_T0, COIN_LAND = at(1, 'फक्त')-0.15, at(1, '५')
def coin_state(t):
    if t < COIN_T0: return None
    if t < COIN_LAND:
        q = (t-COIN_T0)/(COIN_LAND-COIN_T0); y = -250+(COINP[1]+250)*q*q
        return COINP[0]-60*(1-q), y, (t-COIN_T0)*18, 1.0, 1.0, 0.0, True
    u = t-COIN_LAND; sx, sy = squash(t, COIN_LAND, 0.4, 0.4)
    hop = max(0.0, math.sin(min(u, 0.35)/0.35*math.pi))*60 if u < 0.35 else 0
    spin = math.exp(-u*2.5)*math.sin(u*16)*1.3
    return COINP[0], COINP[1]-hop, spin, sx, sy, clamp(u/0.3), False
def draw_coin(cv, st):
    x, y, spin, sx, sy, tilt, falling = st
    if falling: motion_lines(cv, x, y-110, 260, 4, (190, 160, 120), 140, 5, 28)
    oval(cv, x+10, y+60, 80, 18, (0, 0, 0), None, 0, 40)
    coin(cv, x, y, 92, spin, sx, sy, tilt*0.6)
def shot_coin(t):
    cv = begin(); p = eio((t-0.95)/2.1)
    cam = Cam(540+90*p, 1000+90*p, 1.0+0.1*p); cv.save(); cam.apply(cv)
    table_bg(cv); cup_top(cv, CUPC[0], CUPC[1], 1.0, 13+t*6); latte_steam(cv, t, 0.8)
    st = coin_state(t)
    if st: draw_coin(cv, st)
    burst(cv, COINP[0], COINP[1], t, COIN_LAND, 0.5, BRASS, 70, 260)
    cv.restore(); base = snap()
    top(base, t, -1, 'कॅफे मालकांसाठी', None, COIN_LAND-0.1, 'green')
    U.counter(base, t, COIN_LAND-0.05, '₹5', 'रोजचा खर्च', 470, 'green', bump=COIN_LAND)
    return base

# interior helpers
def interior_scene(cv, t, bar_pose=None, cust_pose=None, cust_phone=False, cust_x=300, cust_y=980, props=True, extra_counter=None, cust_alpha=1.0, bar_x=640):
    interior_back(cv, t)
    if bar_pose is not None: barista(cv, bar_x, 660, bar_pose, t)
    counter_front(cv)
    if props:
        cup_side(cv, 860, COUNTER_Y-90, 0.9); steam(cv, 860, COUNTER_Y-150, t, 0.7, (255, 255, 255), 150); pastry_stand(cv)
    if extra_counter: extra_counter(cv)
    if cust_pose is not None:
        if cust_alpha < 0.999: cv.saveLayer(None, skia.Paint(Alphaf=clamp(cust_alpha)))
        customer(cv, cust_x, cust_y, cust_pose, t, phone=cust_phone)
        if cust_alpha < 0.999: cv.restore()
def bar_idle(t, **k):
    P = Pose(blink=blink_amt(t, 1), armL=(100, -25), armR=(80, 25), bob=math.sin(t*2.2)*3, smile=1.0); P.__dict__.update(k); return P

@__import__('functools').lru_cache(None)
def blurred_interior():
    cv = begin(); interior_scene(cv, 1.0, bar_idle(1.0)); img = snap().filter(ImageFilter.GaussianBlur(9))
    a = np.array(img).astype('f4'); a[..., :3] *= 0.82; return sk_image(Image.fromarray(a.clip(0, 255).astype('u1')))

CARD_T0 = at(1, 'हा')
@__import__('functools').lru_cache(None)
def card_img(n=4, glow=0): return sk_image(U.stamp_card_img(n, glow, 1, 900, 540))
def shot_card(t):
    cv = begin(); draw_img(cv, blurred_interior(), 540, 960, 1.0+0.03*(t-3.1))
    u = t-CARD_T0; flip = (1-eo(u/0.8))*math.pi*3; sc = spring(t, CARD_T0, 12, 6)*0.95
    bob = math.sin(t*2.4)*12
    if u > 0:
        draw_img(cv, card_img(), 540, 900+bob, max(0.02, abs(math.cos(flip)))*sc, sc, rot=-4+4*math.sin(t*1.7))
    sparkles(cv, 540, 900, t, CARD_T0+0.3, 18, 430)
    burst(cv, 540, 900, t, CARD_T0+0.55, 0.6, (120, 240, 160), 200, 520, 14)
    base = snap()
    sub_chip(base, t, at(1, 'टूल')-0.05, 'Digital Stamp Card', 'green', check=True)
    return base

rng_ = random.Random(21); RAIN = []
for k in range(70):
    t0 = 4.5+rng_.uniform(0, 2.5); kind = 'note' if k % 3 == 0 else 'coin'
    x = rng_.uniform(-40, 1120); yl = COUNTER_Y-rng_.uniform(18, 46)
    if 470 < x < 650 and kind == 'coin': yl -= 0
    RAIN.append((t0, kind, x, yl, rng_.uniform(-40, 40), rng_.uniform(0, 6.3), rng_.uniform(0.75, 1.15)))
RAIN.sort(key=lambda r: r[3])
RAIN_LANDS = sorted(r[0]+0.6 for r in RAIN)
def draw_rain(cv, t):
    for t0, kind, x, yl, rot, ph, s in RAIN:
        if t < t0: continue
        q = clamp((t-t0)/0.6); y = -300+(yl+300)*q*q
        if kind == 'coin':
            if q < 1: coin(cv, x, y, 34*s, ph+(t-t0)*14, 1, 1, 0, label=False)
            else:
                sx, sy = squash(t, t0+0.6, 0.45, 0.3); coin(cv, x, yl, 34*s, 0, sx, sy, 1.0, label=False)
        else:
            if q < 1: note(cv, x+math.sin((t-t0)*6+ph)*40, y, rot+math.sin((t-t0)*5+ph)*35, math.cos((t-t0)*8+ph), s)
            else: note(cv, x, yl, rot*0.3, 0.35, s)
def shot_rain(t):
    cv = begin(); p = eio((t-4.45)/3.4)
    cam = Cam(540, 980, 1.28-0.28*p); cv.save(); cam.apply(cv)
    cheer = clamp((t-5.0)/0.3)*clamp((7.6-t)/0.3)
    P = bar_idle(t, smile=1.0, brow=0.8*cheer, mouth=0.35*cheer+0.15*cheer*abs(math.sin(t*9)), armL=(100-140*cheer, -25-30*cheer), armR=(80+140*cheer*-1, 25+30*cheer), gy=-0.6*cheer)
    interior_scene(cv, t, P)
    draw_img(cv, card_img(), 540, 520+math.sin(t*2.4)*12, 0.5*clamp(1-(t-4.45)/0.4), 0.5*clamp(1-(t-4.45)/0.4))
    draw_rain(cv, t)
    cv.restore(); base = snap()
    t15 = at(1, '१५')-0.1; t20 = at(1, '२०')
    if t < t20:
        v = int(round(15000*eo((t-t15)/0.4)/500)*500); U.counter(base, t, t15, f'+₹{v:,}', 'महिन्याला एक्स्ट्रा फायदा', 470, 'green')
    else: U.counter(base, t, t20-0.3, '+₹15–20K', 'महिन्याला एक्स्ट्रा फायदा', 470, 'green', bump=t20)
    return base

# ================= street =================
DOOR_X = 580; WALK_Y = 1420
def door_overlay(cv, amt):
    if amt <= 0: return
    rrect(cv, 520, 770, 640, 1060, 6, (60, 40, 30), None, 0, 200*amt)
def walker_at(cv, wk, path_pts, t, enter=None, exit_=None, cup=False, scale=0.95, wave=0.0):
    """enter=(t0,t1): fades into the door; exit_=(t0,t1): fades out of it."""
    x, d, mv, ph = walk(path_pts, t); a = 1.0; yy = WALK_Y; sc = scale
    for rng in (enter, exit_):
        if rng and rng[0] <= t <= rng[1]:
            u = (t-rng[0])/(rng[1]-rng[0]); u = u if rng is enter else 1-u
            a = 1-u; yy = WALK_Y-60*u; sc = scale*(1-0.12*u)
    if enter and t > enter[1]: return None
    if exit_ and t < exit_[0]: return None
    wk.draw(cv, x, yy, sc, d, ph, mv, t, cup=cup, alpha=a, wave=wave)
    return x, yy-sc*760
def shot_customers(t):
    cv = begin(); cam = cam_keys(t, [(7.85, 470, 980, 1.0), (13.15, 610, 980, 1.0)])
    street(cv, cam, t)
    cv.save(); cam.apply(cv)
    door_overlay(cv, max(clamp(1-abs(t-10.0)/0.5), clamp(1-abs(t-10.6)/0.5), clamp(1-abs(t-11.4)/0.5), clamp(1-abs(t-12.1)/0.5)))
    W0, W1 = WALKERS[0], WALKERS[1]
    h0 = walker_at(cv, W0, [(7.85, -350), (9.9, DOOR_X)], t, enter=(9.75, 10.2))
    h1 = walker_at(cv, W1, [(7.85, 1500), (10.5, DOOR_X+20)], t, enter=(10.35, 10.8))
    h0b = walker_at(cv, W0, [(11.2, DOOR_X), (13.3, -420)], t, exit_=(11.2, 11.6), cup=True)
    h1b = walker_at(cv, W1, [(11.9, DOOR_X+20), (13.3, 1500)], t, exit_=(11.9, 12.3), cup=True)
    sx = -400+(t-8.3)*900; scooter(cv, sx, 1640, 1, t)
    cv.restore(); base = snap()
    top(base, t, 7.95, 'रोज नवीन कस्टमर्स')
    chip_world(base, cam, t, DOOR_X, 700, at(2, 'कॉफी')-0.1, 'कॉफी', 'white', at(2, 'बिल')-0.2, check=True)
    if h0b: chip_world(base, cam, t, h0b[0], h0b[1], at(2, 'बिल')-0.1, 'बिल ₹140', 'yellow', at(2, 'जातात')+0.3)
    return base

def shot_return_rate(t):
    cv = begin(); cam = cam_keys(t, [(13.15, 380, 800, 1.08), (15.85, 60, 800, 1.08)])
    street(cv, cam, t); cv.save(); cam.apply(cv)
    walker_at(cv, WALKERS[0], [(13.15, 260), (15.9, -560)], t, cup=True)
    cv.restore(); base = snap()
    n = 0 if t < at(3, 'पुन्हा') else min(3, 1+int((t-at(3, 'पुन्हा'))/0.22))
    bump = max([at(3, 'पुन्हा')+k*0.22 for k in range(3) if at(3, 'पुन्हा')+k*0.22 <= t], default=None)
    U.counter(base, t, at(3, 'किती')-0.15, str(n), 'पुन्हा येणारे कस्टमर्स', 470, 'dark', bump=bump)
    sub_chip(base, t, at(4, 'खूप')-0.05, 'खूप कमी', 'amber')
    return base

# ================= review ask =================
T_ASK0, T_ASK1 = at(5, 'Google')-0.05, at(5, 'तर')+0.1
T_YES0, T_YES1 = at(5, 'हो')-0.05, at(5, 'म्हणतात')+0.2
T_LEAVE = at(5, 'आणि', 's') if False else at(5, 'बाहेर')-0.25
def shot_review_ask(t):
    cv = begin(); cam = cam_keys(t, [(15.85, 540, 960, 1.0), (20.45, 520, 980, 1.07)]); cv.save(); cam.apply(cv)
    sad = clamp((t-at(5, 'पडताच'))/0.3)
    gest = clamp((t-T_ASK0)/0.25)*clamp((T_ASK1+0.3-t)/0.3)
    bp = bar_idle(t, mouth=talk(t, T_ASK0, T_ASK1), smile=1.0-1.7*sad, brow=0.6*gest-0.2*sad, gx=-0.8, gy=0.4,
                  armR=(80-120*gest, 25-70*gest))
    lv = clamp((t-T_LEAVE)/1.1)
    cp = Pose(blink=blink_amt(t, 2), mouth=talk(t, T_YES0, T_YES1), smile=1.0, gx=0.7, gy=-0.3, armR=(110, -10), bob=math.sin(t*9)*8*lv, tilt=-6*lv, turn=-25*lv)
    interior_scene(cv, t, bp, cp, cust_x=300-700*eio(lv), cust_y=980+30*lv)
    cv.restore(); base = snap()
    top(base, t, 15.95, 'रिव्ह्यू मागितला तर?')
    a, sc, dy = U.anim(t, T_ASK0-0.1, T_YES0-0.1); U.place(base, U.bubble('Google Review द्याल?'), *cam.to_screen(800, 600), a, sc)
    a, sc, dy = U.anim(t, T_YES0-0.1, at(5, 'बाहेर')); U.place(base, U.bubble('हो, देतो!'), *cam.to_screen(330, 830), a, sc)
    a, sc, dy = U.anim(t, at(5, 'पडताच')-0.1, kind='drop'); U.place(base, U.review_card(0), 220, 330+dy, a, sc)
    sub_chip(base, t, at(5, 'विसरतात')-0.05, 'विसरले', 'amber')
    return base

# ================= Klino arrives =================
STAND_X = 300; STAND_T = at(6, 'Klino')-0.3
def stand_state(t):
    if t < STAND_T: return None
    q = clamp((t-STAND_T)/0.32); by = COUNTER_Y-30
    if q < 1: return by-900*(1-q*q), 1.0, 1.0
    sx, sy = squash(t, STAND_T+0.32, 0.3, 0.4); return by, sx, sy
def draw_standee(cv, t):
    st = stand_state(t)
    if not st: return
    by, sx, sy = st; cv.save(); cv.translate(STAND_X, by); cv.scale(sx, sy); standee(cv, 0, 0, 1.0); cv.restore()
def shot_klino(t):
    cv = begin(); cam = cam_keys(t, [(20.45, 540, 960, 1.0), (21.5, 470, 960, 1.12), (22.6, 340, 930, 1.6), (24.6, 330, 930, 1.75)]); cv.save(); cam.apply(cv)
    look = clamp((t-STAND_T-0.2)/0.3)
    bp = bar_idle(t, gx=-1.0*look, smile=1.0, brow=0.5*look, armL=(100+70*look, -25-10*look))
    interior_scene(cv, t, bp, extra_counter=lambda c: draw_standee(c, t))
    burst(cv, STAND_X, COUNTER_Y-240, t, STAND_T+0.32, 0.55, GREEN, 120, 380, 14)
    sparkles(cv, STAND_X, COUNTER_Y-240, t, STAND_T+0.4, 12, 260)
    cv.restore(); base = snap()
    top(base, t, 20.55, 'इथेच कामाला येतो Klino', None, at(7, 'काऊंटरवर')-0.2, 'green')
    top(base, t, at(7, 'काऊंटरवर'), 'काऊंटरवर फक्त एक QR', 1)
    return base

PHX, PHY = 470, 400
def phone_place(base, t, t0, t1, key, fn, x=PHX, y=PHY, tilt=-5):
    if t < t0: return
    p = eback(clamp((t-t0)/0.55), 1.2); yy = y+(1-p)*1400
    if t > t1: yy += eio(clamp((t-t1)/0.35))*1500
    img, ox, oy = U.phone(fn, key)
    r = tilt+math.sin(t*1.8)*1.2; rim = img.rotate(r, resample=Image.BICUBIC, expand=True)
    U.place(base, (rim, ox-(rim.width-img.width)//2, oy-(rim.height-img.height)//2), x, yy+math.sin(t*2.2)*6)
def shot_scan(t):
    cv = begin(); cam = cam_keys(t, [(24.6, 330, 930, 1.75), (30.6, 345, 945, 1.9)]); cv.save(); cam.apply(cv)
    interior_scene(cv, t, bar_idle(t, gx=-1.0), extra_counter=lambda c: draw_standee(c, 30.0))
    cv.restore(); base = snap()
    top(base, t, 0, 'काऊंटरवर फक्त एक QR', 1)
    tf = at(8, 'की'); tc = at(8, 'Digital')-0.1
    if t < tf: key, fn = 'scan0', (lambda im, d: U.scr_scan(im, d, 0))
    elif t < tc: key, fn = 'scan1', (lambda im, d: U.scr_scan(im, d, 1))
    else: key, fn = 'card1', (lambda im, d: U.scr_card(im, d, 1))
    phone_place(base, t, at(8, 'कस्टमरने')-0.1, 30.35, key, fn)
    if tf <= t <= tf+0.5:
        d = ImageDraw.Draw(base, 'RGBA'); p = (t-tf)/0.5; r = 80+300*p; cx, cy = PHX+235, PHY+330
        d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=(31, 181, 81, int(220*(1-p))), width=10)
    sub_chip(base, t, at(8, 'App')-0.1, 'App डाऊनलोड नको', 'dark', at(8, 'Digital')-0.2, check=True)
    sub_chip(base, t, at(8, 'सुरू')-0.1, 'स्टॅम्प कार्ड सुरू', 'green', 30.4, check=True)
    return base

# ================= stamps =================
ST0 = at(9, 'स्टॅम्प')-0.1; STEP = 0.12; TG = at(9, 'ऑफर')-0.1
CARDX, CARDY = 90, 700
def slot_xy(k): return CARDX+130+(k % 5)*160, CARDY+255+(k//5)*165
def stamp_tool(d, x, y, press):
    """Rubber stamp drawn with PIL at (x,y)=bottom centre; press 0..1 squashes it."""
    h = 1-0.18*press
    d.rounded_rectangle((x-46, y-30*h, x+46, y), 10, fill=(31, 181, 81), outline=(38, 28, 40), width=5)
    d.rounded_rectangle((x-30, y-80*h, x+30, y-28*h), 8, fill=(30, 34, 40), outline=(38, 28, 40), width=5)
    d.ellipse((x-40, y-150*h, x+40, y-78*h), fill=(214, 140, 76), outline=(38, 28, 40), width=5)
def shot_stamps(t):
    cv = begin(); draw_img(cv, blurred_interior(), 540, 960, 1.04); base = snap()
    top(base, t, 30.62, 'प्रत्येक व्हिजिटला स्टॅम्प', 2)
    n = 0 if t < ST0 else min(9, 1+int((t-ST0)/STEP)); glow = int(round(clamp((t-TG)/0.3)*5)) if t >= TG else 0
    a, sc, dy = U.anim(t, 30.62, kind='pop', din=0.45)
    U.place(base, U.stamp_card(n, glow), CARDX, CARDY+dy, a, sc)
    d = ImageDraw.Draw(base, 'RGBA')
    if ST0-0.4 <= t <= ST0+9*STEP+0.25:
        k = clamp((t-ST0)/STEP, -1, 8.999); i = int(math.floor(k)); f = k-i
        if t < ST0: x0, y0 = slot_xy(0); x, y = x0+200*(ST0-t), y0-260*(ST0-t)/0.4; press = 0
        else:
            x0, y0 = slot_xy(max(i, 0)); x1, y1 = slot_xy(min(i+1, 8))
            x = x0+(x1-x0)*eio(f); y = y0+(y1-y0)*eio(f)-math.sin(f*math.pi)*60; press = clamp(1-f*4)
        stamp_tool(d, x, y-60+press*30, press)
    for k in range(9):
        tk = ST0+k*STEP
        if tk <= t <= tk+0.3:
            p = (t-tk)/0.3; x, y = slot_xy(k); r = 60+60*p
            d.ellipse((x-r, y-r, x+r, y+r), outline=(255, 255, 255, int(220*(1-p))), width=6)
    sub_chip(base, t, TG, '१०वी कॉफी फ्री', 'yellow')
    return base

# ================= regular / growth =================
def shot_regular(t):
    W0 = WALKERS[0]; x, d_, mv, ph = walk([(33.4, -500), (35.9, DOOR_X)], t)
    cam = cam_keys(t, [(33.4, 80, 1000, 1.12), (35.9, 520, 1000, 1.12), (36.2, 540, 990, 1.12)])
    cv = begin(); street(cv, cam, t); cv.save(); cam.apply(cv)
    door_overlay(cv, clamp(1-abs(t-35.95)/0.4))
    hp = walker_at(cv, W0, [(33.4, -500), (35.9, DOOR_X)], t, enter=(35.95, 36.4), wave=0.0)
    cv.restore(); base = snap()
    top(base, t, 0, 'प्रत्येक व्हिजिटला स्टॅम्प', 2)
    if hp:
        chip_world(base, cam, t, hp[0], hp[1], at(10, 'वन-टाईम')-0.15, 'वन-टाईम कस्टमर', 'grey', at(10, 'Regular')-0.15)
        chip_world(base, cam, t, hp[0], hp[1], at(10, 'Regular')-0.1, 'Regular', 'green', check=True, size=32)
        tr = at(10, 'Regular')-0.1
        if tr <= t <= tr+1.2:
            sx, sy = cam.to_screen(hp[0], hp[1]); cv2 = SURF.getCanvas()
    return base
def shot_regular_full(t):
    base = shot_regular(t)
    tr = at(10, 'Regular')-0.1
    if tr <= t <= tr+1.3:
        x, _, _, _ = walk([(33.4, -500), (35.9, DOOR_X)], t)
        cam = cam_keys(t, [(33.4, 80, 1000, 1.12), (35.9, 520, 1000, 1.12), (36.2, 540, 990, 1.12)])
        sx, sy = cam.to_screen(x, WALK_Y-0.95*760)
        cv = begin((0, 0, 0)); cv.clear(skia.ColorTRANSPARENT); confetti(cv, sx, sy, t, tr, 1.3, 30); base.alpha_composite(snap())
    return base

STREAM = []
for i in range(7):
    ts = 36.0+i*0.75; side = -1 if i % 2 == 0 else 1
    STREAM.append((WALKERS_IDX := i % 6, [(ts, DOOR_X+side*1100), (ts+2.1, DOOR_X+side*30)], (ts+2.0, ts+2.45), ts+2.35))
def shot_growth(t):
    cam = cam_keys(t, [(36.2, 540, 840, 0.86), (42.0, 560, 820, 0.92)])
    cv = begin(); street(cv, cam, t); cv.save(); cam.apply(cv)
    door_overlay(cv, max([clamp(1-abs(t-e[0]-0.2)/0.4) for _, _, e, _ in STREAM]))
    for wi, pth, enter, te in STREAM: walker_at(cv, WALKERS[wi], pth, t, enter=enter)
    car(cv, -500+(t-37.6)*700, 1720, 1, (52, 92, 170))
    cv.restore(); base = snap()
    for wi, pth, enter, te in STREAM:
        if te <= t <= te+1.0:
            sx, sy = cam.to_screen(DOOR_X, 700-80*clamp((t-te)/1.0)); a, sc, dy = U.anim(t, te, te+0.7, kind='pop')
            U.place(base, U.chip_at('पुन्हा आले', 'green', 26, True), sx, sy, a, sc)
    t0 = at(11, 'महिन्याला')-0.1; p = eo(clamp((t-t0-0.2)/2.8)); n = int(round(4+69*p))
    U.counter(base, t, t0, str(n), 'पुन्हा येणारे कस्टमर्स', 470, 'green')
    sub_chip(base, t, at(11, '१५')-0.1, '+₹15–20K महिना', 'green')
    return base

def shot_reviews(t):
    cam = cam_keys(t, [(42.0, 540, 860, 1.2), (45.1, 540, 640, 1.55)])
    cv = begin(); street(cv, cam, t); cv.save(); cam.apply(cv)
    t0 = at(12, '5-Star')-0.2
    for k in range(5):
        s = spring(t, t0+k*0.09, 16, 5)
        if s > 0: star(cv, 300+k*120, 330+math.sin(t*3+k)*8, 46*s, rot=math.sin(t*2+k)*0.15)
    sparkles(cv, 540, 330, t, t0+0.3, 14, 330)
    cv.restore(); base = snap()
    top(base, t, 42.05, '5-Star Google Reviews', 3)
    sub_chip(base, t, at(12, 'Google')-0.1, 'नवीन 5-Star रिव्ह्यू', 'white')
    return base

TAPS = [at(13, 'आवडलेल्या')+0.3, at(13, 'गोष्टींवर')+0.15, at(13, 'टॅप')]
TYPE0, TYPE1 = at(13, 'सेकंदांत')-0.05, at(13, 'करतं')+0.3; POST = at(13, 'पोस्ट')
RPX, RPY = 545, 385; CHIP_C = [(143, 202), (327, 202), (143, 257)]
def ripple(base, x, y, t, t0, dur=0.45):
    if not (t0 <= t <= t0+dur): return
    p = (t-t0)/dur; r = 18+50*p; d = ImageDraw.Draw(base, 'RGBA')
    d.ellipse((x-r, y-r, x+r, y+r), outline=(255, 255, 255, int(230*(1-p))), width=8); d.ellipse((x-22, y-22, x+22, y+22), fill=(31, 181, 81, int(160*(1-p))))
def shot_ai_review(t):
    cam = cam_keys(t, [(45.1, 420, 1020, 1.12), (52.2, 400, 1040, 1.18)])
    nod = max([math.exp(-(t-x)*6)*math.sin((t-x)*18) for x in TAPS+[POST] if t >= x], default=0)
    happy = clamp((t-POST)/0.3)
    cp = Pose(blink=blink_amt(t, 2), smile=1.0, gx=1.0, gy=0.6, tilt=4*nod, armR=(100, -170), mouth=0.25*happy)
    cv = begin(); cv.save(); cam.apply(cv)
    interior_scene(cv, t, bar_idle(t), cp, cust_phone=False, cust_x=330, cust_y=1000)
    cv.restore(); base = snap()
    top(base, t, 0, '5-Star Google Reviews', 3)
    taps = sum(1 for x in TAPS if t >= x); words = int(clamp((t-TYPE0)/(TYPE1-TYPE0))*len(U.REVIEW)); posted = int(t >= POST+0.15)
    phone_place(base, t, 45.15, 52.0, ('rev', taps, words, posted), lambda im, d: U.scr_review(im, d, taps, words, posted), RPX, RPY, tilt=3)
    for x, (cx, cy) in zip(TAPS, CHIP_C): ripple(base, RPX+cx, RPY+cy, t, x)
    ripple(base, RPX+235, RPY+603, t, POST)
    if POST+0.15 <= t <= POST+1.4:
        cv = SURF.getCanvas(); cv.resetMatrix(); cv.clear(skia.ColorTRANSPARENT); confetti(cv, RPX+235, RPY+560, t, POST+0.15, 1.2, 34); base.alpha_composite(snap())
    return base

def shot_no_fake(t):
    cam = cam_keys(t, [(52.2, 600, 900, 1.05), (54.3, 520, 900, 1.1)])
    cv = begin(); street(cv, cam, t); base = snap()
    top(base, t, 52.25, 'कस्टमर स्वतः पोस्ट करतो', 3)
    n = (1 if t >= at(14, 'फेक')-0.15 else 0)+(1 if t >= at(14, 'स्पॅम')-0.15 else 0)
    if n:
        a, sc, dy = U.anim(t, at(14, 'फेक')-0.15, kind='pop'); bump = 1+0.06*math.exp(-max(0, t-at(14, 'स्पॅम')+0.15)*8)*math.sin(max(0, t-at(14, 'स्पॅम')+0.15)*30) if n == 2 else 1
        U.place(base, U.rows_card(n), 220, 560, a, sc*bump)
    return base

def shot_safe(t):
    cam = cam_keys(t, [(54.3, 540, 760, 1.25), (57.45, 540, 700, 1.38)])
    cv = begin(); street(cv, cam, t); cv.save(); cam.apply(cv)
    sparkles(cv, 540, 420, t, at(15, 'प्रोफाइल'), 16, 300, (180, 255, 200))
    cv.restore(); base = snap()
    top(base, t, 54.35, 'Google प्रोफाइल सुरक्षित', 3)
    a, sc, dy = U.anim(t, at(15, 'प्रोफाइल')-0.2, kind='pop', din=0.45); U.place(base, U.shield(), 540, 820+math.sin(t*2.4)*8, a, sc)
    sub_chip(base, t, at(15, 'रिस्कच')-0.1, 'बॅनची रिस्क नाही', 'green', check=True)
    return base

T5 = at(16, '५')
def shot_price(t):
    cv = begin(); cam = cam_keys(t, [(57.45, 540, 1060, 1.12, 8), (61.9, 570, 1090, 1.0, -4)]); cv.save(); cam.apply(cv)
    table_bg(cv); cup_top(cv, CUPC[0], CUPC[1], 1.0, t*10); latte_steam(cv, t, 0.8)
    if t >= T5-0.35:
        q = clamp((t-(T5-0.35))/0.35)
        if q < 1: coin(cv, COINP[0], -200+(COINP[1]+200)*q*q, 92, t*18); motion_lines(cv, COINP[0], -200+(COINP[1]+200)*q*q-110, 240, 4, (190, 160, 120), 140, 5)
        else:
            sx, sy = squash(t, T5, 0.4, 0.4); oval(cv, COINP[0]+10, COINP[1]+60, 80, 18, (0, 0, 0), None, 0, 40); coin(cv, COINP[0], COINP[1], 92, math.exp(-(t-T5)*2.5)*math.sin((t-T5)*16)*1.2, sx, sy, 0.6)
    burst(cv, COINP[0], COINP[1], t, T5, 0.5, BRASS, 70, 260)
    cv.restore(); base = snap()
    t0 = at(16, '१५००')-0.2; v = int(round(1500*eo((t-t0)/0.6)/10)*10)
    U.counter(base, t, at(16, 'वर्षाला')-0.1, f'₹{v:,}', 'वर्षाला', 470, 'green', t1=at(16, 'दिवसाचे')-0.25)
    U.counter(base, t, at(16, 'दिवसाचे')-0.1, '₹5', 'दिवसाला', 470, 'green', bump=T5)
    return base

# ================= CTA + end (flat cards) =================
def end_bg():
    y = np.linspace(0, 1, 1920)[:, None]; x = np.linspace(0, 1, 1080)[None, :]
    v = np.sqrt((x-0.5)**2+(y-0.45)**2); a = np.clip(1-v*1.3, 0, 1)[..., None]
    return (np.array([20, 70, 84])*(1-a)+np.array([34, 110, 124])*a).astype('u1')
BG_END = end_bg()
PARTS = [(random.Random(i).uniform(0, 1080), random.Random(i+99).uniform(0, 1920), random.Random(i+7).uniform(2, 5), random.Random(i+3).uniform(8, 30)) for i in range(70)]
def shot_cta(t):
    base = Image.fromarray(BG_END).convert('RGBA'); d = ImageDraw.Draw(base, 'RGBA')
    for (x, y, r, sp) in PARTS:
        yy = (y-t*sp) % 1920; tw = 0.5+0.5*math.sin(t*1.7+x); d.ellipse((x-r, yy-r, x+r, yy+r), fill=(255, 220, 160, int(40+60*tw)))
    tk = at(18, 'Klino')
    a, sc, dy = U.anim(t, 61.95, kind='pop'); bump = 1+0.1*math.exp(-max(0, t-tk)*7)*math.sin(max(0, t-tk)*28) if t >= tk else 1
    U.place(base, U.comment_pill('KLINO'), 540, 330, a, sc*bump*1.2)
    a, sc, dy = U.anim(t, 62.1, at(19, 'आम्ही')-0.2, kind='fade'); U.place(base, U.text_spr('Digital Stamp Card + Google Reviews', '500', 36, (220, 236, 240)), 540, 450, a)
    a, sc, dy = U.anim(t, at(19, 'आम्ही'), kind='fade'); U.place(base, U.text_spr('सगळी माहिती DM मध्ये', '600', 42, (220, 236, 240)), 540, 452, a)
    n = min(10, 1+int(max(0, t-62.3)/0.28)); glow = 5 if n >= 10 else 0
    a, sc, dy = U.anim(t, 62.0, kind='up', din=0.5); U.place(base, U.stamp_card(n, glow), 90, 640+dy+math.sin(t*1.6)*10, a, sc)
    if n >= 10:
        cv = SURF.getCanvas(); cv.resetMatrix(); cv.clear(skia.ColorTRANSPARENT); confetti(cv, 540, 900, t, 62.3+9*0.28, 1.4, 40); base.alpha_composite(snap())
    return base
def shot_end(t):
    base = Image.new('RGBA', (1080, 1920), (243, 241, 236, 255)); d = ImageDraw.Draw(base); d.ellipse((-300, 1560, 1380, 2900), fill=(232, 228, 218))
    a, sc, dy = U.anim(t, 67.6, kind='pop'); U.place(base, U.logo_spr(200), 370, 800+dy, a, sc); U.place(base, U.text_spr('Klino', '700', 130, (11, 22, 38)), 640, 790+dy, a)
    a2, _, dy2 = U.anim(t, 67.85, kind='up'); U.place(base, U.text_spr('कस्टमर्स परत येतात. रिव्ह्यूज वाढतात.', '600', 46, (18, 120, 58)), 540, 980+dy2, a2)
    a3, sc3, dy3 = U.anim(t, 68.1, kind='pop'); U.place(base, U.comment_pill('KLINO', dark=True), 540, 1150, a3, sc3*1.05); U.place(base, U.text_spr('klino.in', '500', 36, (120, 126, 134)), 540, 1270, a3)
    return base

WALKERS = [Walker(k) for k in range(6)]
SHOTS = [(0.0, 0.95, shot_dive), (0.95, 3.1, shot_coin), (3.1, 4.45, shot_card), (4.45, 7.85, shot_rain), (7.85, 13.15, shot_customers), (13.15, 15.85, shot_return_rate),
         (15.85, 20.45, shot_review_ask), (20.45, 24.6, shot_klino), (24.6, 30.6, shot_scan), (30.6, 33.4, shot_stamps), (33.4, 36.2, shot_regular_full), (36.2, 42.0, shot_growth),
         (42.0, 45.1, shot_reviews), (45.1, 52.2, shot_ai_review), (52.2, 54.3, shot_no_fake), (54.3, 57.45, shot_safe), (57.45, 61.9, shot_price), (61.9, 67.55, shot_cta), (67.55, END+1, shot_end)]

CHUNKS = chunk_words(WORDS); SUBS = []
for ci, c in enumerate(CHUNKS):
    show = c[0]['s']-0.05; nxt = CHUNKS[ci+1][0]['s']-0.05 if ci+1 < len(CHUNKS) else 67.55
    hide = min(nxt, c[-1]['e']+0.6) if nxt-c[-1]['e'] > 0.9 else nxt
    SUBS.append((show, min(hide, 67.55), c, tuple(w['w'] for w in c)))
CUTS = [a for a, b, fn in SHOTS][1:]; WHIP_SKIP = {67.55}
def whip(img, k, direction=1):
    a = np.asarray(img).astype('f4'); acc = np.zeros_like(a); n = 9; step = int(10*k)+1
    for i in range(n): acc += np.roll(a, (i-n//2)*step*direction+int(60*k*direction), axis=1)
    return Image.fromarray((acc/n).astype('u1'))
def frame(t):
    for a, b, fn in SHOTS:
        if a <= t < b: base = fn(t); break
    for ci, c in enumerate(CUTS):
        if c not in WHIP_SKIP and c <= t < c+0.14: base = whip(base, 1-(t-c)/0.14, 1 if ci % 2 == 0 else -1); break
    if t < 67.55: U.place(base, U.watermark(), 0, 0)
    for show, hide, c, tokens in SUBS:
        if show <= t < hide:
            act = -1
            for i, w in enumerate(c):
                if w['s'] <= t: act = i
            U.place(base, U.sub_sprite(tokens, act), 0, U.SUBY)
    return base.convert('RGB')

def sfx_events():
    ev = [(c-0.12, 'whoosh') for c in CUTS if c not in WHIP_SKIP]
    ev += [(COIN_LAND, 'clink'), (COIN_LAND+0.3, 'tick'), (CARD_T0+0.05, 'whoosh'), (CARD_T0+0.55, 'ding')]
    ev += [(x, 'clink') for x in RAIN_LANDS[::7]]
    ev += [(at(1, '२०'), 'pop'), (at(3, 'पुन्हा'), 'pop'), (at(4, 'खूप'), 'pop'), (T_ASK0-0.1, 'pop'), (T_YES0-0.1, 'pop'), (at(5, 'पडताच')-0.1, 'pop'),
           (STAND_T, 'whoosh'), (STAND_T+0.32, 'clink'), (STAND_T+0.35, 'ding'), (at(7, 'काऊंटरवर'), 'pop'), (at(8, 'कस्टमरने')-0.1, 'whoosh'), (at(8, 'की'), 'ding'),
           (at(8, 'App')-0.1, 'pop'), (at(8, 'सुरू')-0.1, 'pop'), (30.62, 'pop'), (TG, 'ding'), (at(10, 'Regular')-0.1, 'ding'), (at(12, '5-Star')-0.2, 'pop')]
    ev += [(ST0+k*STEP, 'tick') for k in range(9)]
    ev += [(te, 'tick') for _, _, _, te in STREAM]
    ev += [(x, 'tick') for x in TAPS] + [(POST, 'ding'), (45.15, 'whoosh')]
    ev += [(at(14, 'फेक')-0.15, 'pop'), (at(14, 'स्पॅम')-0.15, 'pop'), (at(15, 'प्रोफाइल')-0.2, 'ding'), (T5, 'clink'), (at(16, 'दिवसाचे')-0.1, 'pop')]
    ev += [(61.95, 'pop'), (at(18, 'Klino'), 'pop'), (67.6, 'ding')] + [(62.3+k*0.28, 'tick') for k in range(9)]
    return sorted(ev)

BLUR_BG = blurred_interior()

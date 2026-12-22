"""2D illustration kit for Klino reels (style C): flat vector look with ink outlines, drawn with skia.
World units are 1080x1920 frame pixels. A Camera maps world to screen (zoom + pan), with parallax per layer."""
import os, sys, math, random, functools
import numpy as np, skia
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'style'))
import render as K

W, H = 1080, 1920
INK = (38, 28, 40); LW = 5.0
TEAL = (30, 92, 112); TEAL_D = (22, 70, 88); TILE = (250, 250, 246); OAK = (222, 146, 78); OAK_D = (176, 104, 48)
BRASS = (248, 184, 46); MARBLE = (252, 250, 245); GREEN = (31, 181, 81); GREEN_D = (20, 130, 60); CHALK = (34, 38, 40)
CREAM = (248, 240, 224); SKY1 = (120, 186, 236); SKY2 = (214, 236, 250); ROAD = (84, 90, 100); WALK = (222, 218, 210)
GOLD = (252, 200, 60); GOLD_D = (176, 118, 20)
TF_B = skia.Typeface.MakeFromFile(K._inter('Bold')); TF_M = skia.Typeface.MakeFromFile(K._inter('Medium')); TF_K = skia.Typeface.MakeFromFile(K._inter('Black'))

def C(rgb, a=255): return skia.Color(int(rgb[0]), int(rgb[1]), int(rgb[2]), int(a))
def paint(rgb, a=255, stroke=False, w=LW, cap=True):
    p = skia.Paint(AntiAlias=True, Color=C(rgb, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeJoin(skia.Paint.kRound_Join)
        p.setStrokeCap(skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap)
    return p
def path(cmds):
    p = skia.Path(); it = iter(cmds)
    for c in it:
        if c == 'M': p.moveTo(*next(it))
        elif c == 'L': p.lineTo(*next(it))
        elif c == 'Q': p.quadTo(*next(it), *next(it))
        elif c == 'C': p.cubicTo(*next(it), *next(it), *next(it))
        elif c == 'Z': p.close()
    return p
def shape(cv, p, fill, ink=INK, w=LW, a=255):
    if fill is not None: cv.drawPath(p, paint(fill, a))
    if ink is not None and w > 0: cv.drawPath(p, paint(ink, a, True, w))
def rrect(cv, x0, y0, x1, y1, r, fill, ink=INK, w=LW, a=255):
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), r, r)); shape(cv, p, fill, ink, w, a)
def oval(cv, cx, cy, rx, ry, fill, ink=INK, w=LW, a=255):
    p = skia.Path(); p.addOval(skia.Rect(cx-abs(rx), cy-abs(ry), cx+abs(rx), cy+abs(ry))); shape(cv, p, fill, ink, w, a)
def line(cv, pts, col=INK, w=LW, a=255):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    cv.drawPath(p, paint(col, a, True, w))
def curve(cv, cmds, col=INK, w=LW, a=255): cv.drawPath(path(cmds), paint(col, a, True, w))
def limb(cv, pts, width, col, ink=INK, w=LW, a=255):
    """Thick rounded limb through points, with an ink outline."""
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    cv.drawPath(p, paint(ink, a, True, width+2*w)); cv.drawPath(p, paint(col, a, True, width))
def shade(c, k): return tuple(int(max(0, min(255, v*k))) for v in c)
def mix(a, b, t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def text(cv, s, x, y, size, col, tf=None, align='c', a=255):
    f = skia.Font(tf or TF_B, size); w = f.measureText(s)
    dx = {'c': -w/2, 'l': 0, 'r': -w}[align]; cv.drawString(s, x+dx, y, f, paint(col, a))

# ---------- easing ----------
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def eo(p): p = clamp(p); return 1-(1-p)**3
def eio(p): p = clamp(p); return p*p*(3-2*p)
def eback(p, s=1.8): p = clamp(p)-1; return 1+(s+1)*p**3+s*p**2
def spring(t, t0, k=14.0, damp=5.0):
    """0 before t0, then overshooting spring to 1."""
    if t < t0: return 0.0
    u = t-t0; return 1-math.exp(-damp*u)*math.cos(k*u)
def squash(t, t0, amt=0.35, dur=0.35):
    """(sx, sy) for a landing squash at t0."""
    if t < t0 or t > t0+dur: return 1.0, 1.0
    u = (t-t0)/dur; e = math.sin(u*math.pi*2.2)*math.exp(-u*4)*amt
    return 1+e, 1-e

# ---------- PIL <-> skia ----------
def sk_image(pil):
    arr = np.ascontiguousarray(np.array(pil.convert('RGBA')))
    return skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType)
SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
def draw_img(cv, img, x, y, sx=1.0, sy=None, rot=0.0, a=1.0, anchor=(0.5, 0.5)):
    sy = sx if sy is None else sy
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(sx, sy)
    w, h = img.width(), img.height()
    p = skia.Paint(AntiAlias=True); p.setAlphaf(clamp(a))
    cv.drawImageRect(img, skia.Rect(-w*anchor[0], -h*anchor[1], w*(1-anchor[0]), h*(1-anchor[1])), SAMP, p)
    cv.restore()
@functools.lru_cache(None)
def deva(txt, size, col=(255, 255, 255), weight='800'):
    """Devanagari text (shaped by Pillow RAQM) as a skia image."""
    f = ImageFont.truetype(K.F+f'mukta-{weight}.ttf', size*2, layout_engine=ImageFont.Layout.RAQM)
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); bb = d.textbbox((0, 0), txt, font=f)
    im = Image.new('RGBA', (bb[2]-bb[0]+20, bb[3]-bb[1]+20), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10-bb[0], 10-bb[1]), txt, font=f, fill=col)
    return sk_image(im.reduce(2))

# ---------- camera ----------
class Cam:
    def __init__(s, cx=540, cy=960, zoom=1.0, rot=0.0): s.cx, s.cy, s.zoom, s.rot = cx, cy, zoom, rot
    def apply(s, cv, par=1.0):
        z = 1+(s.zoom-1)*par; cx = 540+(s.cx-540)*par; cy = 960+(s.cy-960)*par
        cv.translate(540, 960); cv.rotate(s.rot*par); cv.scale(z, z); cv.translate(-cx, -cy)
    def to_screen(s, x, y):
        a = math.radians(s.rot); dx, dy = (x-s.cx)*s.zoom, (y-s.cy)*s.zoom
        return 540+dx*math.cos(a)-dy*math.sin(a), 960+dx*math.sin(a)+dy*math.cos(a)
def cam_keys(t, keys):
    """keys: [(t, cx, cy, zoom[, rot])] eased."""
    if t <= keys[0][0]: k = keys[0]
    elif t >= keys[-1][0]: k = keys[-1]
    else:
        for a, b in zip(keys, keys[1:]):
            if a[0] <= t <= b[0]:
                p = eio((t-a[0])/(b[0]-a[0])); v = [a[i]+(b[i]-a[i])*p for i in range(1, len(a))]; return Cam(*v)
    return Cam(*k[1:])

# ---------- effects ----------
def sparkles(cv, cx, cy, t, t0, n=14, rad=220, col=(255, 230, 120), seed=5):
    if t < t0: return
    rng = random.Random(seed); fade = clamp((t-t0)/0.3)
    for k in range(n):
        ph = rng.uniform(0, 6.28); sp = rng.uniform(0.5, 1.3); rr = rad*rng.uniform(0.55, 1.1)
        a = ph+(t-t0)*sp; x, y = cx+math.cos(a)*rr, cy+math.sin(a)*rr*0.75; tw = 0.5+0.5*math.sin(t*7+ph*3)
        s = (5+9*tw)
        p = path(['M', (x, y-s*2.2), 'Q', (x, y), (x+s*2.2, y), 'Q', (x, y), (x, y+s*2.2), 'Q', (x, y), (x-s*2.2, y), 'Q', (x, y), (x, y-s*2.2), 'Z'])
        cv.drawPath(p, paint(col, 255*tw*fade))
def burst(cv, cx, cy, t, t0, dur=0.5, col=(255, 214, 90), r0=60, r1=240, n=12, ring=True):
    if not (t0 <= t <= t0+dur): return
    p = (t-t0)/dur; e = eo(p); al = 255*(1-p)
    if ring: oval(cv, cx, cy, r0+(r1-r0)*e, (r0+(r1-r0)*e)*0.85, None, col, 10*(1-p)+2, al)
    for k in range(n):
        a = k*2*math.pi/n+0.2; r_a = r0*0.8+(r1*1.1-r0)*e; r_b = r_a+40*(1-p)+8
        line(cv, [(cx+math.cos(a)*r_a, cy+math.sin(a)*r_a), (cx+math.cos(a)*r_b, cy+math.sin(a)*r_b)], col, 9*(1-p)+2, al)
def confetti(cv, cx, cy, t, t0, dur=1.2, n=26, seed=9):
    if not (t0 <= t <= t0+dur): return
    rng = random.Random(seed); u = t-t0; fade = 1-clamp((u-dur*0.6)/(dur*0.4))
    cols = [GREEN, GOLD, (236, 90, 90), (90, 160, 240), (255, 255, 255)]
    for k in range(n):
        a = rng.uniform(-math.pi, 0); v = rng.uniform(300, 700); x = cx+math.cos(a)*v*u; y = cy+math.sin(a)*v*u+700*u*u
        cv.save(); cv.translate(x, y); cv.rotate(u*rng.uniform(200, 600)); rrect(cv, -9, -5, 9, 5, 2, rng.choice(cols), None, 0, 255*fade); cv.restore()
def motion_lines(cv, x, y, length, n=4, col=(255, 255, 255), a=200, w=6, gap=26, up=True):
    for k in range(n):
        xx = x+(k-(n-1)/2)*gap; L = length*(0.6+0.4*((k*37) % 7)/7)
        line(cv, [(xx, y-L if up else y+L), (xx, y)], col, w, a)
def steam(cv, cx, cy, t, s=1.0, col=(255, 255, 255), a=160):
    for k, ox in enumerate((-28, 0, 28)):
        pts = []
        for j in range(20):
            yy = cy-j*9*s-((t*40) % 9)*s; xx = cx+ox*s+math.sin(j/3+k*2+t*2.4)*12*s; pts.append((xx, yy))
        fade = a*(0.6+0.4*math.sin(t*2+k))
        line(cv, pts, col, 9*s, fade)

# ---------- props ----------
def cup_side(cv, cx, cy, s=1.0, coffee=(130, 76, 40)):
    oval(cv, cx, cy+48*s, 92*s, 20*s, (250, 250, 250))
    shape(cv, path(['M', (cx-62*s, cy-40*s), 'L', (cx+62*s, cy-40*s), 'C', (cx+60*s, cy+20*s), (cx+50*s, cy+44*s), (cx, cy+46*s), 'C', (cx-50*s, cy+44*s), (cx-60*s, cy+20*s), (cx-62*s, cy-40*s), 'Z']), (255, 255, 255))
    p = skia.Path(); p.addArc(skia.Rect(cx+40*s, cy-28*s, cx+96*s, cy+22*s), -90, 180)
    cv.drawPath(p, paint(INK, 255, True, 18*s+LW)); cv.drawPath(p, paint((255, 255, 255), 255, True, 18*s))
    cv.drawRect(skia.Rect(cx-58*s, cy-8*s, cx+58*s, cy+8*s), paint(GREEN))
    oval(cv, cx, cy-40*s, 62*s, 14*s, coffee); oval(cv, cx-6*s, cy-40*s, 26*s, 6*s, (246, 226, 196), None)
def cup_top(cv, cx, cy, s=1.0, rot=0.0):
    cv.save(); cv.translate(cx, cy); cv.rotate(rot); cv.scale(s, s)
    oval(cv, 18, 26, 330, 330, (0, 0, 0), None, 0, 40)
    oval(cv, 0, 0, 330, 330, (255, 255, 255)); oval(cv, 0, 0, 300, 300, (240, 238, 234), INK, 3)
    p = skia.Path(); p.addArc(skia.Rect(170, -90, 330, 90), -60, 120)
    cv.drawPath(p, paint(INK, 255, True, 58)); cv.drawPath(p, paint((255, 255, 255), 255, True, 48))
    oval(cv, 0, 0, 225, 225, (255, 255, 255)); cv.drawCircle(0, 0, 225, paint(GREEN, 255, True, 16)); oval(cv, 0, 0, 225, 225, None, INK, 5)
    oval(cv, 0, 0, 196, 196, (124, 70, 38)); oval(cv, 0, 0, 170, 170, (172, 112, 64), None)
    for k in range(6):
        y = 90-k*34; w = 120-k*14
        shape(cv, path(['M', (-w, y), 'Q', (0, y-w*0.9), (w, y), 'Q', (0, y-w*0.45), (-w, y), 'Z']), (250, 240, 222), None)
    shape(cv, path(['M', (-34, -118), 'C', (-60, -160), (-10, -176), (0, -146), 'C', (10, -176), (60, -160), (34, -118), 'L', (0, -88), 'Z']), (250, 240, 222), None)
    line(cv, [(0, -150), (0, 130)], (172, 112, 64), 7)
    oval(cv, 0, 0, 196, 196, None, INK, 5)
    cv.restore()
def coin(cv, cx, cy, r=92, spin=0.0, sx=1.0, sy=1.0, tilt=0.0, label=True):
    """spin: radians around vertical axis (width = |cos|); tilt squashes vertically to look flat on a table."""
    k = abs(math.cos(spin)); rx = r*max(k, 0.06)*sx; ry = r*sy*(1-tilt*0.55)
    edge = r*0.12*(1-k)+r*0.1*tilt
    oval(cv, cx+(r*0.12 if math.cos(spin) < 0 else 0)*(1-k), cy+edge, rx, ry, GOLD_D)
    oval(cv, cx, cy, rx, ry, GOLD); oval(cv, cx, cy, rx*0.8, ry*0.8, None, (196, 140, 30), 5)
    if label and k > 0.35:
        cv.save(); cv.translate(cx, cy); cv.scale(k*sx, sy*(1-tilt*0.55)); text(cv, '₹5', 0, r*0.28, r*0.72, (196, 136, 24), TF_K); cv.restore()
def note(cv, cx, cy, rot=0.0, flip=1.0, s=1.0):
    cv.save(); cv.translate(cx, cy); cv.rotate(rot); cv.scale(s, s*flip)
    rrect(cv, -70, -34, 70, 34, 6, (150, 204, 150), INK, 4); rrect(cv, -60, -24, 60, 24, 4, None, (90, 140, 100), 3)
    oval(cv, 34, 0, 18, 20, (186, 226, 186), None); text(cv, '₹', -24, 14, 40, (60, 110, 74), TF_K)
    cv.restore()
def star(cv, cx, cy, r, fill=(252, 196, 30), rot=0.0):
    pts = []
    for k in range(10):
        a = -math.pi/2+k*math.pi/5+rot; rr = r if k % 2 == 0 else r*0.46
        pts.append((cx+math.cos(a)*rr, cy+math.sin(a)*rr))
    p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; p.close(); shape(cv, p, fill)
@functools.lru_cache(None)
def qr_image(size=400):
    q = Image.new('RGBA', (K.S*size, K.S*size), (0, 0, 0, 0)); K.qr(ImageDraw.Draw(q), 20, 20, size*2-40, seed=11)
    return sk_image(q.resize((size, size), Image.LANCZOS))
@functools.lru_cache(None)
def logo_image(size=120):
    lg = Image.open(K.LOGO).convert('RGBA').resize((size, size), Image.LANCZOS)
    m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size-1, size-1), fill=255); lg.putalpha(m); return sk_image(lg)
def standee(cv, cx, by, s=1.0):
    """Klino QR standee standing on a counter at (cx, by=bottom)."""
    cv.save(); cv.translate(cx, by); cv.scale(s, s)
    rrect(cv, -130, -30, 130, 0, 10, (40, 44, 52))
    rrect(cv, -115, -420, 115, -24, 16, (40, 44, 52))
    rrect(cv, -100, -405, 100, -40, 8, (255, 255, 255), None)
    cv.drawRect(skia.Rect(-100, -405, 100, -330), paint(GREEN))
    draw_img(cv, logo_image(120), -66, -368, 0.42); text(cv, 'Klino', 10, -356, 34, (255, 255, 255))
    draw_img(cv, qr_image(400), 0, -215, 0.42)
    draw_img(cv, deva('स्कॅन करा', 30, INK), 0, -68, 1.0)
    cv.restore()

# ---------- scenes: cafe inside ----------
def menu_board(cv, x0=560, y0=160, x1=1010, y1=440):
    rrect(cv, x0, y0, x1, y1, 18, (40, 30, 24)); rrect(cv, x0+18, y0+18, x1-18, y1-18, 8, CHALK, None)
    text(cv, 'MENU', (x0+x1)/2, y0+76, 46, (250, 240, 220))
    for i, (a, b) in enumerate([('Espresso', '90'), ('Cappuccino', '140'), ('Cold Coffee', '160'), ('Masala Chai', '60')]):
        y = y0+126+i*38; text(cv, a, x0+44, y, 26, (236, 232, 220), TF_M, 'l'); text(cv, '₹'+b, x1-44, y, 26, BRASS, TF_M, 'r')
def interior_back(cv, t=0.0, lamps=True):
    cv.drawRect(skia.Rect(-700, -400, W+700, 1000), paint(TEAL))
    for x in range(-700, W+700, 90): cv.drawRect(skia.Rect(x, -400, x+6, 760), paint(TEAL_D, 120))
    menu_board(cv)
    rng = random.Random(3)
    for sy in (300, 470):
        rrect(cv, 30, sy, 470, sy+18, 6, OAK, INK, 4); x = 50
        while x < 440:
            w = rng.randint(46, 62); h = rng.randint(70, 110); col = rng.choice([(250, 246, 236), (226, 120, 70), (250, 200, 80), (120, 170, 120), (250, 250, 250)])
            rrect(cv, x, sy-h, x+w, sy, 10, col, INK, 4); rrect(cv, x-3, sy-h-14, x+w+3, sy-h+4, 5, (120, 80, 50), INK, 4)
            oval(cv, x+w*0.3, sy-h*0.6, w*0.08, h*0.2, (255, 255, 255), None, 0, 120); x += w+18
    # plant on the far left
    rrect(cv, -160, 820, -40, 1000, 14, (226, 110, 74))
    for k in range(7):
        a = -1.9+k*0.35; L = 170+((k*41) % 60)
        shape(cv, path(['M', (-100, 830), 'Q', (-100+math.cos(a)*L*0.6+20, 830+math.sin(a)*L*0.6-30), (-100+math.cos(a)*L, 830+math.sin(a)*L), 'Q', (-100+math.cos(a)*L*0.5-20, 830+math.sin(a)*L*0.5+10), (-100, 830), 'Z']), (70, 160, 90), INK, 4)
    cv.drawRect(skia.Rect(-700, 760, W+700, 1000), paint((214, 226, 228)))
    for r in range(8):
        y = 760+r*30; off = 40 if r % 2 else 0
        for c in range(-10, 23):
            x = c*80+off; rrect(cv, x+3, y+3, x+77, y+27, 6, TILE, None)
    line(cv, [(-700, 760), (W+700, 760)], INK, 5)
    if lamps:
        for lx in (230, 840):
            sw = math.sin(t*1.3+lx)*2.0
            glow = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((lx, 160), 320, [C((255, 230, 150), 110+20*math.sin(t*3+lx)), C((255, 230, 150), 0)]))
            cv.drawCircle(lx, 160, 320, glow)
            cv.save(); cv.rotate(sw, lx, -60) if False else None
            line(cv, [(lx, -400), (lx, 70)], INK, 4)
            shape(cv, path(['M', (lx-26, 70), 'L', (lx+26, 70), 'L', (lx+80, 150), 'L', (lx-80, 150), 'Z']), BRASS)
            oval(cv, lx, 156, 22, 12, (255, 248, 210), INK, 4); cv.restore()
    rrect(cv, -700, 1000, W+700, 1060, 0, (44, 50, 58))
    # espresso machine
    rrect(cv, 760, 880, 1040, 1060, 22, (214, 220, 226)); rrect(cv, 760, 870, 1040, 905, 14, (64, 70, 78))
    for gx in (840, 960):
        oval(cv, gx, 960, 26, 26, (160, 166, 174)); rrect(cv, gx-10, 975, gx+10, 1010, 4, (40, 40, 44)); line(cv, [(gx, 1010), (gx+60, 1010)], INK, 10)
    oval(cv, 900, 920, 18, 18, GREEN, INK, 4)
    steam(cv, 1000, 860, t, 0.7, (255, 255, 255), 110)
COUNTER_Y = 1180
def counter_front(cv, cy=COUNTER_Y):
    rrect(cv, -720, cy-40, W+720, cy+10, 12, MARBLE)
    cv.drawRect(skia.Rect(-700, cy+10, W+700, cy+40), paint(GREEN)); line(cv, [(-700, cy+40), (W+700, cy+40)], INK, 5)
    cv.drawRect(skia.Rect(-700, cy+40, W+700, H+400), paint(OAK))
    for x in range(-700, W+700, 70): line(cv, [(x, cy+46), (x, H+400)], OAK_D, 6)
def pastry_stand(cv, x=560, cy=COUNTER_Y):
    oval(cv, x, cy-60, 110, 18, (255, 255, 255)); rrect(cv, x-8, cy-60, x+8, cy-30, 4, (200, 200, 200), INK, 4)
    for px in (-70, -20, 30, 70): oval(cv, x+px, cy-82, 34, 22, (214, 140, 60))

# ---------- scenes: street outside ----------
GROUND = 1300
@functools.lru_cache(None)
def sign_text(): return deva('कॅफे', 92, (250, 240, 220))
def sky(cv, cam, t):
    cv.save(); cam.apply(cv, 0.15)
    g = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, -600), (0, 1200)], [C(SKY1), C(SKY2)]))
    cv.drawRect(skia.Rect(-1500, -1500, 2600, 2000), g)
    cv.restore()
    cv.save(); cam.apply(cv, 0.35)
    rng = random.Random(4)
    for k in range(7):
        x = (rng.uniform(-600, 1700)+t*14) % 2300-600; y = rng.uniform(-120, 380); s = rng.uniform(0.7, 1.3)
        for j, (dx, dy, r) in enumerate(((0, 0, 60), (55, -25, 70), (120, 0, 58), (60, 18, 64))):
            oval(cv, x+dx*s, y+dy*s, r*s, r*0.75*s, (255, 255, 255), None, 0, 235)
    cv.restore()
def tree(cv, x, y, s=1.0, t=0.0):
    sway = math.sin(t*1.4+x)*4
    rrect(cv, x-14*s, y-260*s, x+14*s, y, 8, (130, 86, 54))
    for dx, dy, r in ((-60, -300, 90), (50, -320, 95), (0, -380, 100), (-20, -260, 85), (60, -250, 80)):
        oval(cv, x+dx*s+sway, y+dy*s, r*s, r*s*0.9, (70, 160, 90))
    for dx, dy, r in ((-30, -340, 30), (40, -280, 26)): oval(cv, x+dx*s+sway, y+dy*s, r*s, r*s, (110, 196, 120), None)
def facade(cv, t=0.0):
    # neighbours
    rrect(cv, -800, 260, 150, GROUND, 0, (214, 118, 86))
    for r in range(3):
        for c in range(4): rrect(cv, -740+c*220, 360+r*270, -600+c*220, 520+r*270, 8, (250, 220, 170), INK, 4)
    rrect(cv, 930, 160, 1880, GROUND, 0, (120, 150, 184))
    for r in range(4):
        for c in range(4): rrect(cv, 990+c*220, 240+r*250, 1120+c*220, 390+r*250, 8, (220, 236, 250), INK, 4)
    # cafe body
    rrect(cv, 140, 380, 940, GROUND, 0, CREAM)
    rrect(cv, 120, 360, 960, 400, 6, TEAL)
    rrect(cv, 140, GROUND-70, 940, GROUND, 0, TEAL)
    # windows with warm interior and silhouettes
    for x0, x1 in ((175, 465), (695, 905)):
        rrect(cv, x0, 760, x1, 1160, 10, (252, 214, 150))
        for k in range(3): rrect(cv, x0+20, 800+k*90, x1-20, 812+k*90, 4, OAK, None)
        lx = (x0+x1)/2; oval(cv, lx, 790, 30, 14, BRASS, None)
        cv.drawRect(skia.Rect(x0, 760, x1, 1160), paint((255, 255, 255), 40))
        line(cv, [(x0+30, 1140), (x0+110, 780)], (255, 255, 255), 10, 90)
        rrect(cv, x0, 760, x1, 1160, 10, None, INK, 6); line(cv, [((x0+x1)/2, 760), ((x0+x1)/2, 1160)], INK, 5)
    # door
    rrect(cv, 500, 740, 660, GROUND, 8, TEAL); rrect(cv, 520, 770, 640, 1060, 6, (252, 214, 150)); rrect(cv, 520, 770, 640, 1060, 6, None, INK, 4)
    oval(cv, 625, 1120, 8, 8, BRASS, INK, 3)
    draw_img(cv, deva('खुले आहे', 26, (40, 30, 24), '700'), 580, 820, 1.0)
    # awning
    for k in range(12):
        x = 150+k*66.0; col = GREEN if k % 2 == 0 else (255, 255, 255)
        shape(cv, path(['M', (x, 640), 'L', (x+66, 640), 'L', (x+66, 720), 'Q', (x+33, 752), (x, 720), 'Z']), col, None)
    shape(cv, path(['M', (150, 640), 'L', (942, 640), 'L', (942, 720)] + sum([['Q', (942-33-k*66, 752), (942-66*(k+1), 720)] for k in range(12)], []) + ['Z']), None, INK, 5)
    line(cv, [(130, 640), (960, 640)], INK, 8)
    # sign
    rrect(cv, 230, 430, 850, 600, 16, (34, 40, 38)); rrect(cv, 244, 444, 836, 586, 10, None, BRASS, 4)
    draw_img(cv, sign_text(), 540, 500, 1.0); text(cv, 'C O F F E E   ·   S N A C K S', 540, 572, 22, BRASS, TF_M)
    # planters
    for x in (110, 970):
        rrect(cv, x-50, GROUND-120, x+50, GROUND, 10, (226, 110, 74))
        for k in range(5): oval(cv, x-35+k*18, GROUND-140-((k*29) % 40), 30, 34, (70, 160, 90))
def street(cv, cam, t, cars=()):
    sky(cv, cam, t)
    cv.save(); cam.apply(cv, 0.8)
    tree(cv, -380, GROUND, 1.2, t); tree(cv, 1500, GROUND, 1.25, t)
    cv.restore()
    cv.save(); cam.apply(cv)
    facade(cv, t)
    # sidewalk + road
    cv.drawRect(skia.Rect(-1500, GROUND, 2600, 1480), paint(WALK))
    for x in range(-1500, 2600, 160): line(cv, [(x, GROUND), (x-40, 1480)], shade(WALK, 0.9), 4)
    rrect(cv, -1500, 1470, 2600, 1500, 0, (196, 190, 182)); line(cv, [(-1500, 1500), (2600, 1500)], INK, 5)
    cv.drawRect(skia.Rect(-1500, 1500, 2600, 3000), paint(ROAD))
    for x in range(-1500, 2600, 260): rrect(cv, x, 1700, x+140, 1716, 4, (240, 240, 232), None)
    # lamp post + bench
    rrect(cv, -60, 700, -44, GROUND+20, 6, (44, 50, 58)); rrect(cv, -90, 690, -14, 716, 8, (44, 50, 58)); oval(cv, -52, 724, 18, 8, (255, 240, 180), None)
    rrect(cv, 990, GROUND-90, 1180, GROUND-70, 6, OAK); rrect(cv, 990, GROUND-150, 1180, GROUND-130, 6, OAK)
    for bx in (1000, 1170): rrect(cv, bx-4, GROUND-150, bx+6, GROUND, 3, (44, 50, 58), INK, 3)
    cv.restore()
def scooter(cv, x, y, d=1, t=0.0, col=(236, 84, 70), rider=None):
    cv.save(); cv.translate(x, y); cv.scale(d, 1)
    for wx in (-90, 90):
        oval(cv, wx, -40, 40, 40, (40, 40, 44)); oval(cv, wx, -40, 16, 16, (190, 194, 200))
    shape(cv, path(['M', (-130, -60), 'Q', (-130, -120), (-60, -120), 'L', (40, -120), 'L', (70, -80), 'L', (120, -80), 'L', (110, -40), 'L', (-120, -40), 'Z']), col)
    rrect(cv, 90, -210, 104, -80, 6, (60, 60, 66)); rrect(cv, 70, -214, 130, -200, 6, (60, 60, 66))
    oval(cv, 118, -150, 12, 10, (255, 236, 160))
    cv.restore()
def car(cv, x, y, d=1, col=(226, 70, 64)):
    cv.save(); cv.translate(x, y); cv.scale(d, 1)
    shape(cv, path(['M', (-250, -50), 'Q', (-250, -130), (-180, -140), 'L', (-110, -210), 'Q', (-60, -240), (40, -235), 'L', (110, -230), 'Q', (160, -225), (190, -150), 'L', (240, -140), 'Q', (262, -120), (258, -50), 'Z']), col)
    shape(cv, path(['M', (-100, -150), 'L', (-60, -205), 'L', (20, -210), 'L', (20, -150), 'Z']), (200, 230, 246))
    shape(cv, path(['M', (40, -150), 'L', (40, -210), 'L', (100, -205), 'L', (150, -150), 'Z']), (200, 230, 246))
    for wx in (-150, 150): oval(cv, wx, -45, 48, 48, (40, 40, 44)); oval(cv, wx, -45, 20, 20, (190, 194, 200))
    oval(cv, 240, -110, 14, 10, (255, 236, 160))
    cv.restore()

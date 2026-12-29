"""Low-poly 3D cafe world for the Klino car-format reels: interior (counter, espresso machine, cups,
QR standee, shelves, lamps) and exterior (street, cafe front with green awning, trees), plus walking people.
All sizes in metres. Interior counter front is at z=-1.1, counter top at y=1.08. Cafe door outside is at x=1.0, z=-4.
"""
import math, random, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from gl3d import *
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'style'))
import render as K   # Klino 2D kit: fonts, colours, logo, qr()

GREEN = (31, 181, 81); GREEN_D = (18, 120, 58); NAVY = (11, 22, 38); CREAM = (34, 92, 112)
WOOD = (214, 140, 76); WOOD_D = (150, 88, 44); MARBLE = (250, 248, 244); SAGE = (250, 250, 248)
BRASS = (246, 178, 40); TERRA = (226, 110, 74)

def I(m, M=None, **k):
    d = dict(m=m, M=np.eye(4) if M is None else M); d.update(k); return d

# ---------- textures ----------
def tex_planks():
    rng = random.Random(4); im = Image.new('RGB', (512, 512)); d = ImageDraw.Draw(im)
    for r in range(8):
        y0 = r*64; x = -rng.randint(0, 300)
        while x < 512:
            L = rng.randint(180, 320); b = rng.randint(-14, 14)
            c = (196+b, 150+b, 110+b)
            d.rectangle((x, y0, x+L, y0+63), fill=c)
            for k in range(6):
                yy = y0+rng.randint(4, 60); d.line((x+4, yy, x+L-4, yy+rng.randint(-2, 2)), fill=(c[0]-12, c[1]-12, c[2]-10), width=1)
            d.line((x, y0, x, y0+63), fill=(140, 100, 70), width=2); x += L
        d.line((0, y0, 512, y0), fill=(150, 108, 76), width=2)
    return im.filter(ImageFilter.GaussianBlur(0.6))

def tex_subway(w=512, h=256):
    im = Image.new('RGB', (w, h), (210, 226, 228)); d = ImageDraw.Draw(im); tw, th = 64, 32
    for r in range(h//th):
        off = (tw//2) if r % 2 else 0
        for c in range(-1, w//tw+1):
            x = c*tw+off; y = r*th; d.rounded_rectangle((x+2, y+2, x+tw-2, y+th-2), 6, fill=(252, 252, 250))
    return im

def tex_checker(n=512, k=8):
    im = Image.new('RGB', (n, n), (250, 248, 242)); d = ImageDraw.Draw(im); c = n//k
    for i in range(k):
        for j in range(k):
            if (i+j) % 2: d.rectangle((i*c, j*c, i*c+c, j*c+c), fill=(40, 46, 54))
    return im

def tex_slats(color=WOOD, n=14):
    im = Image.new('RGB', (512, 256), color); d = ImageDraw.Draw(im)
    for i in range(n):
        x = int(i*512/n); d.rectangle((x, 0, x+4, 256), fill=tuple(max(0, c-38) for c in color))
        d.rectangle((x+5, 0, x+9, 256), fill=tuple(min(255, c+14) for c in color))
    return im

def tex_concrete(base=(206, 204, 200), seed=2, size=512, lines=True):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (size//8, size//8)); im = Image.fromarray(((n-n.min())/(n.max()-n.min())*255).astype('u1')).resize((size, size), Image.BICUBIC)
    a = np.array(im).astype('f4')/255.0; a = a*0.08+0.96
    arr = np.clip(np.array(base)[None, None, :]*a[..., None] + rng.normal(0, 3, (size, size, 1)), 0, 255).astype('u1')
    im = Image.fromarray(arr)
    if lines:
        d = ImageDraw.Draw(im); d.line((0, 0, size, 0), fill=tuple(c-30 for c in base), width=3); d.line((0, 0, 0, size), fill=tuple(c-30 for c in base), width=3)
    return im

def tex_awning():
    im = Image.new('RGB', (512, 256), (250, 250, 246)); d = ImageDraw.Draw(im)
    for i in range(0, 512, 64): d.rectangle((i, 0, i+31, 256), fill=GREEN)
    # scalloped edge strip at the bottom
    for i in range(0, 512, 64): d.ellipse((i, 228, i+64, 290), fill=GREEN_D)
    return im

def tex_sign(w=1400, h=300):
    im = Image.new('RGBA', (w, h), (22, 30, 28, 255)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w-10, h-10), 26, outline=(212, 176, 110), width=6)
    f = K.ImageFont.truetype(K.F+'mukta-800.ttf', 190, layout_engine=K.RAQM)
    d.text((w/2, h*0.42), 'कॅफे', font=f, fill=(250, 240, 220), anchor='mm')
    f2 = K.ImageFont.truetype(K._inter('SemiBold'), 40)
    d.text((w/2, h*0.84), 'C O F F E E   ·   S N A C K S', font=f2, fill=(212, 176, 110), anchor='mm')
    return im

def tex_menu(w=900, h=520):
    im = Image.new('RGB', (w, h), (34, 38, 36)); d = ImageDraw.Draw(im)
    d.rectangle((8, 8, w-8, h-8), outline=(150, 110, 70), width=14)
    fb = K.ImageFont.truetype(K._inter('Bold'), 64); fm = K.ImageFont.truetype(K._inter('Medium'), 38)
    d.text((w/2, 80), 'MENU', font=fb, fill=(245, 240, 228), anchor='mm')
    items = [('Espresso', '90'), ('Cappuccino', '140'), ('Cold Coffee', '160'), ('Masala Chai', '60'), ('Sandwich', '120')]
    for i, (a, b) in enumerate(items):
        y = 160+i*66; d.text((70, y), a, font=fm, fill=(232, 228, 216), anchor='lm'); d.text((w-70, y), '₹'+b, font=fm, fill=(212, 176, 110), anchor='rm')
        d.line((70+d.textlength(a, font=fm)+16, y+8, w-70-d.textlength('₹'+b, font=fm)-16, y+8), fill=(90, 92, 88), width=2)
    return im

def tex_standee(w=640, h=900):
    """Klino QR standee face."""
    im = Image.new('RGBA', (w, h), (255, 255, 255, 255)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 170), fill=GREEN)
    lg = Image.open(K.LOGO).convert('RGBA').resize((120, 120), Image.LANCZOS)
    m = Image.new('L', lg.size, 0); ImageDraw.Draw(m).ellipse((1, 1, 119, 119), fill=255); lg.putalpha(m)
    lg2 = Image.new('RGBA', (128, 128), (255, 255, 255, 255)); mm = Image.new('L', (128, 128), 0); ImageDraw.Draw(mm).ellipse((0, 0, 127, 127), fill=255); lg2.putalpha(mm)
    im.alpha_composite(lg2, (36, 21)); im.alpha_composite(lg, (40, 25))
    d.text((186, 66), 'Klino', font=K.ImageFont.truetype(K._inter('Bold'), 70), fill=(255, 255, 255), anchor='lm')
    d.text((188, 124), 'DIGITAL STAMP CARD', font=K.ImageFont.truetype(K._inter('SemiBold'), 28), fill=(220, 255, 230), anchor='lm')
    # QR via the 2D kit (it draws at S=2 scale): draw on a temp image of the right size
    q = Image.new('RGBA', (K.S*500, K.S*500), (0, 0, 0, 0)); K.qr(ImageDraw.Draw(q), 20, 20, 460, seed=11)
    q = q.resize((500, 500), Image.LANCZOS); im.alpha_composite(q, ((w-500)//2, 205))
    f = K.ImageFont.truetype(K.F+'mukta-800.ttf', 64, layout_engine=K.RAQM)
    d.text((w/2, 770), 'स्कॅन करा', font=f, fill=NAVY, anchor='mm')
    f2 = K.ImageFont.truetype(K.F+'mukta-600.ttf', 36, layout_engine=K.RAQM)
    d.text((w/2, 842), 'प्रत्येक व्हिजिटला स्टॅम्प मिळवा', font=f2, fill=(80, 90, 100), anchor='mm')
    return im

def tex_latte(n=512):
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, n-1, n-1), fill=(120, 70, 38, 255))
    d.ellipse((n*0.08, n*0.08, n*0.92, n*0.92), fill=(170, 112, 66, 255))
    # rosetta: stacked crescents + heart top + stem
    for k in range(6):
        y = n*(0.70-k*0.085); w = n*(0.30-k*0.035)
        d.ellipse((n/2-w, y-w*0.55, n/2+w, y+w*0.55), fill=(248, 236, 218, 255))
        d.ellipse((n/2-w*0.86, y-w*0.62, n/2+w*0.86, y+w*0.35), fill=(170, 112, 66, 255))
    d.ellipse((n*0.39, n*0.20, n*0.61, n*0.36), fill=(248, 236, 218, 255))
    d.line((n/2, n*0.18, n/2, n*0.82), fill=(170, 112, 66, 255), width=int(n*0.018))
    return im.filter(ImageFilter.GaussianBlur(n*0.004))

def tex_coin(n=256):
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, n-1, n-1), fill=(236, 186, 64, 255)); d.ellipse((n*0.07, n*0.07, n*0.93, n*0.93), outline=(196, 142, 30, 255), width=int(n*0.04))
    f = K.ImageFont.truetype(K._inter('Black'), int(n*0.42))
    d.text((n/2+3, n/2+5), '₹5', font=f, fill=(176, 122, 20, 255), anchor='mm'); d.text((n/2, n/2), '₹5', font=f, fill=(255, 226, 130, 255), anchor='mm')
    return im

def tex_note(w=512, h=240):
    """Generic cash note (not a real currency design): green paper with a ₹ mark."""
    im = Image.new('RGBA', (w, h), (150, 196, 150, 255)); d = ImageDraw.Draw(im)
    d.rectangle((10, 10, w-10, h-10), outline=(80, 130, 90, 255), width=8)
    d.ellipse((w*0.62, h*0.18, w*0.9, h*0.82), fill=(176, 214, 176, 255))
    f = K.ImageFont.truetype(K._inter('Black'), 120); d.text((w*0.3, h/2), '₹', font=f, fill=(60, 110, 74, 255), anchor='mm')
    for k in range(4): d.line((w*0.5, h*(0.3+k*0.13), w*0.58, h*(0.3+k*0.13)), fill=(90, 140, 100, 255), width=6)
    return im

def tex_cupband():
    im = Image.new('RGB', (256, 64), (255, 255, 255)); d = ImageDraw.Draw(im); d.rectangle((0, 24, 256, 40), fill=GREEN); return im

def tex_window_glow():
    w, h = 256, 256; y = np.linspace(0, 1, h)[:, None]
    a = np.zeros((h, w, 3)); a[..., 0] = 70+80*y; a[..., 1] = 72+54*y; a[..., 2] = 78+28*y
    return Image.fromarray(a.astype('u1'))

# ---------- people ----------
SKIN = [(198, 140, 104), (168, 112, 80), (222, 172, 134), (140, 92, 64)]
class Person:
    def __init__(s, R, shirt, pants=(52, 58, 72), skin=None, hair=(34, 26, 22), seed=0, apron=False):
        rng = random.Random(seed); skin = skin or SKIN[rng.randrange(len(SKIN))]
        s.torso = R.mesh(Builder().add(capsule(0.19, 0.42, 16), shirt, S(1, 1, 0.78), flat=False)
                         .add(cyly(0.07, 0.12, 16), skin, T(0, 0.34, 0), flat=False).array()) if not apron else \
            R.mesh(Builder().add(capsule(0.19, 0.42, 16), shirt, S(1, 1, 0.78), flat=False)
                   .add(box(0.3, 0.5, 0.05), (40, 60, 52), T(0, -0.08, 0.15))
                   .add(cyly(0.07, 0.12, 16), skin, T(0, 0.34, 0), flat=False).array())
        s.head = R.mesh(Builder().add(sphere(0.125, 3), skin, S(1, 1.1, 1), flat=False)
                        .add(sphere(0.132, 3), hair, chain(T(0, 0.035, -0.02), S(1, 0.82, 1.0)), flat=False)
                        .add(sphere(0.016, 1), (20, 20, 24), T(-0.045, 0.0, 0.118), flat=False)
                        .add(sphere(0.016, 1), (20, 20, 24), T(0.045, 0.0, 0.118), flat=False).array())
        s.leg = R.mesh(Builder().add(capsule(0.075, 0.62, 12), pants, T(0, -0.38, 0), flat=False)
                       .add(box(0.13, 0.08, 0.24), (40, 40, 44), T(0, -0.8, 0.04)).array())
        s.arm = R.mesh(Builder().add(capsule(0.06, 0.48, 12), shirt, T(0, -0.3, 0), flat=False)
                       .add(sphere(0.06, 2), skin, T(0, -0.6, 0), flat=False).array())
    def items(s, x, z, heading, phase=0.0, moving=1.0, y=0.0, scale=1.0, wave=0.0, sit=0.0):
        """heading: angle around y (0 = facing +z). phase: walk cycle in radians."""
        B = chain(T(x, y, z), Ry(heading), S(scale))
        sw = math.sin(phase)*0.5*moving; bob = abs(math.sin(phase))*0.03*moving
        hip = 0.86+bob-0.36*sit; out = []
        out.append(I(s.torso, chain(B, T(0, hip+0.38, 0)), gloss=0.05))
        out.append(I(s.head, chain(B, T(0, hip+0.86, 0)), gloss=0.15))
        out.append(I(s.leg, chain(B, T(-0.1, hip, 0), Rx(sw-1.45*sit))))
        out.append(I(s.leg, chain(B, T(0.1, hip, 0), Rx(-sw-1.45*sit))))
        out.append(I(s.arm, chain(B, T(-0.25, hip+0.62, 0), Rx(-sw*0.8-0.9*sit), Rz(-0.08))))
        out.append(I(s.arm, chain(B, T(0.25, hip+0.62, 0), Rx(sw*0.8 - wave*2.6-0.9*sit), Rz(0.08+wave*0.3))))
        return out

class Car:
    def __init__(s, R, color):
        b = Builder()
        b.add(rbox(1.8, 0.55, 4.1, 0.25), color, T(0, 0.62, 0))
        b.add(rbox(1.56, 0.5, 2.1, 0.3), (40, 48, 58), T(0, 1.12, -0.2))
        b.add(box(1.5, 0.08, 1.95), color, T(0, 1.4, -0.2))
        for z in (1.95, -2.02): b.add(box(1.5, 0.12, 0.04), (250, 240, 200) if z > 0 else (220, 50, 50), T(0, 0.72, z))
        s.body = R.mesh(b.array())
        w = Builder(); w.add(cyl(0.33, 0.24, 24), (28, 28, 30), Ry(math.pi/2), flat=False).add(cyl(0.18, 0.26, 16), (190, 194, 200), Ry(math.pi/2), flat=False)
        s.wheel = R.mesh(w.array())
    def items(s, x, z, heading, dist=0.0):
        B = chain(T(x, 0, z), Ry(heading)); spin = dist/0.33; out = [I(s.body, B, gloss=0.8)]
        for wx in (-0.86, 0.86):
            for wz in (1.3, -1.3): out.append(I(s.wheel, chain(B, T(wx, 0.33, wz), Rx(spin))))
        return out

def walk_path(pts, t):
    """pts: list of (time, x, z). Returns x, z, heading, moving(0..1), phase."""
    if t <= pts[0][0]: return pts[0][1], pts[0][2], None, 0.0, 0.0
    if t >= pts[-1][0]: return pts[-1][1], pts[-1][2], None, 0.0, 0.0
    for (t0, x0, z0), (t1, x1, z1) in zip(pts, pts[1:]):
        if t0 <= t <= t1:
            p = (t-t0)/max(t1-t0, 1e-6); x = x0+(x1-x0)*p; z = z0+(z1-z0)*p
            dist = math.hypot(x1-x0, z1-z0)
            h = math.atan2(x1-x0, z1-z0) if dist > 1e-3 else None
            mv = 1.0 if dist > 1e-3 else 0.0
            # walk phase from distance travelled (stride ~1.3 m per cycle)
            return x, z, h, mv, (t*1.0)*2*math.pi*1.7
    return pts[-1][1], pts[-1][2], None, 0.0, 0.0

def heading_of(pts, t, default=0.0):
    best = default
    for (t0, x0, z0), (t1, x1, z1) in zip(pts, pts[1:]):
        if t0 <= t and math.hypot(x1-x0, z1-z0) > 1e-3: best = math.atan2(x1-x0, z1-z0)
    return best

# ---------- world ----------
class World:
    def __init__(s, R):
        s.R = R; r = random.Random(1)
        s.t_planks = R.texture(tex_checker(), repeat=True); s.t_subway = R.texture(tex_subway(), repeat=True)
        s.t_slats = R.texture(tex_slats(), repeat=True)
        s.t_conc = R.texture(tex_concrete((210, 208, 204)), repeat=True)
        s.t_road = R.texture(tex_concrete((96, 100, 108), seed=5, lines=False), repeat=True)
        s.t_side = R.texture(tex_concrete((214, 210, 202), seed=7), repeat=True)
        s.t_awn = R.texture(tex_awning(), repeat=True)
        s.t_sign = R.texture(tex_sign()); s.t_menu = R.texture(tex_menu()); s.t_stand = R.texture(tex_standee())
        s.t_glow = R.texture(tex_window_glow())
        q = lambda w, h, c=(255, 255, 255), rep=(1, 1): R.mesh(quad_arr(w, h, c, rep))

        # ===== interior static =====
        b = Builder()
        b.add(box(12, 0.1, 0.1), WOOD_D, T(0, 0.05, -3.55))
        b.add(box(12, 1.2, 0.06), (40, 46, 54), T(0, 0.6, -3.58))            # wainscot
        b.add(box(12, 0.05, 0.1), BRASS, T(0, 1.22, -3.55))  # brass rail
        b.add(box(12, 4.5, 0.1), CREAM, T(0, 2.25, -3.66))             # wall
        b.add(box(0.1, 4.5, 10), TERRA, T(-5.2, 2.25, 0.5))  # left wall
        b.add(box(0.1, 1.2, 10), (40, 46, 54), T(-5.12, 0.6, 0.5))
        # counter
        b.add(box(4.9, 1.02, 0.86), WOOD, T(0, 0.51, -1.55))
        for k in range(25): b.add(box(0.03, 0.9, 0.02), WOOD_D, T(-2.4+k*0.2, 0.5, -1.115))
        b.add(box(5.1, 0.07, 1.0), MARBLE, T(0, 1.045, -1.55))
        b.add(box(4.9, 0.08, 0.04), GREEN, T(0, 0.96, -1.11))          # green accent strip
        b.add(box(4.9, 0.08, 0.9), (60, 44, 32), T(0, 0.04, -1.5))      # kick plate
        # back counter + shelves
        b.add(box(5.4, 0.95, 0.6), (40, 46, 54), T(0, 0.475, -3.25))
        b.add(box(5.5, 0.06, 0.66), WOOD_D, T(0, 0.98, -3.25))
        for y in (1.95, 2.5):
            b.add(box(2.6, 0.05, 0.32), WOOD_D, T(-1.6, y, -3.45))
            for k in range(7):
                x = -2.75+k*0.38; hgt = r.uniform(0.18, 0.28)
                cc = r.choice([(240, 236, 228), (196, 120, 70), (90, 120, 96), (224, 190, 120), (250, 250, 250)])
                b.add(cyly(0.075, hgt, 20), cc, T(x, y+0.025+hgt/2, -3.42), flat=False)
                b.add(cyly(0.06, 0.03, 20), (90, 70, 50), T(x, y+0.04+hgt, -3.42), flat=False)
        # pendant lamps (cords + shades)
        for x in (-1.6, 0.0, 1.6):
            b.add(cyly(0.008, 1.2, 6), (30, 30, 30), T(x, 3.6, -1.55))
            b.add(cone(0.24, 0.26, 32), BRASS, T(x, 2.85, -1.55), flat=False)
        # plant left
        b.add(cyly(0.26, 0.5, 24), (226, 220, 210), T(-4.2, 0.25, -2.4), flat=False)
        for k in range(9):
            a = k*2.4; rr = 0.16+0.06*(k % 3)
            b.add(sphere(0.32, 1), (70+r.randint(-10, 10), 140+r.randint(-15, 15), 80), T(-4.2+math.cos(a)*rr, 0.85+k*0.12, -2.4+math.sin(a)*rr))
        # table + chairs foreground right
        b.add(cyly(0.42, 0.04, 32), MARBLE, T(2.7, 0.76, 0.7), flat=False)
        b.add(cyly(0.04, 0.74, 12), (40, 40, 44), T(2.7, 0.37, 0.7))
        b.add(cyly(0.24, 0.03, 24), (40, 40, 44), T(2.7, 0.015, 0.7))
        for cx, cz in ((2.0, 0.9), (3.4, 0.5)):
            b.add(cyly(0.2, 0.05, 24), WOOD, T(cx, 0.48, cz), flat=False)
            b.add(cyly(0.025, 0.46, 8), (40, 40, 44), T(cx, 0.23, cz))
        # espresso machine
        b.add(rbox(0.86, 0.46, 0.5, 0.06), (214, 218, 222), T(1.2, 1.31, -1.85))
        b.add(box(0.86, 0.06, 0.5), (60, 64, 70), T(1.2, 1.57, -1.85))
        b.add(box(0.7, 0.03, 0.22), (70, 74, 80), T(1.2, 1.1, -1.62))
        for gx in (1.0, 1.4):
            b.add(cyly(0.05, 0.08, 16), (150, 154, 160), T(gx, 1.24, -1.58), flat=False)
            b.add(box(0.035, 0.035, 0.22), (30, 30, 30), T(gx, 1.24, -1.45))
        b.add(cyly(0.11, 0.34, 24), (40, 42, 46), T(2.0, 1.25, -1.8), flat=False)  # grinder
        b.add(cone(0.12, 0.22, 24), (180, 150, 110), T(2.0, 1.53, -1.8), flat=False)
        # pastry stand
        b.add(cyly(0.24, 0.02, 32), (250, 250, 250), T(0.3, 1.2, -1.6), flat=False)
        b.add(cyly(0.02, 0.12, 8), (200, 200, 200), T(0.3, 1.14, -1.6))
        for k in range(5):
            a = k*1.25; b.add(sphere(0.055, 1), (196, 136, 70), chain(T(0.3+math.cos(a)*0.12, 1.24, -1.6+math.sin(a)*0.12), S(1.2, 0.7, 1)))
        # tablet POS
        b.add(box(0.06, 0.18, 0.04), (40, 40, 44), T(-2.1, 1.16, -1.88))
        b.add(box(0.36, 0.25, 0.02), (24, 24, 28), chain(T(-2.1, 1.32, -1.87), Rx(-0.35)))
        s.m_int = R.mesh(b.array())
        s.floor = R.mesh(quad_arr(16, 16, (255, 255, 255), (4, 4)))
        s.menu = q(1.7, 0.98); s.planks_M = chain(T(0, 0, -1), Rx(-math.pi/2))
        s.wallglow = q(4.6, 2.6, (255, 236, 200)); s.backsplash = q(5.4, 0.9, (255, 255, 255), (5.4/1.6, 1.0))
        s.bulb = R.mesh(Builder().add(sphere(0.07, 2), (255, 255, 255), flat=False).array())

        # hero cup (smooth, with saucer, coffee surface, green band)
        cb = Builder()
        cb.add(cyly(0.11, 0.012, 48), (250, 250, 250), T(0, 0.006, 0), flat=False)
        cb.add(cyly(0.065, 0.1, 48), (252, 252, 252), T(0, 0.062, 0), flat=False)
        cb.add(cyly(0.0665, 0.016, 48), GREEN, T(0, 0.07, 0), flat=False)
        cb.add(cyly(0.058, 0.004, 48), (98, 56, 32), T(0, 0.1135, 0), flat=False)
        cb.add(cyly(0.03, 0.004, 32), (200, 150, 104), T(-0.01, 0.1155, 0.005), flat=False)
        cb.add(torus(0.03, 0.009, 32, 12), (250, 250, 250), chain(T(0.083, 0.064, 0), S(1, 1.15, 1)), flat=False)
        s.cup = R.mesh(cb.array())
        sm = Builder(); sm.add(cyly(0.06, 0.11, 32), (245, 245, 245), T(0, 0.055, 0), flat=False).add(cyly(0.062, 0.02, 32), GREEN_D, T(0, 0.09, 0), flat=False)
        s.cup_small = R.mesh(sm.array())

        # Klino QR standee
        sb = Builder()
        sb.add(box(0.36, 0.03, 0.16), (30, 34, 40), T(0, 0.015, 0))
        sb.add(box(0.33, 0.47, 0.02), (30, 34, 40), chain(T(0, 0.25, -0.02), Rx(-0.2)))
        s.standee = R.mesh(sb.array()); s.standee_face = q(0.3, 0.42)

        # ===== exterior static =====
        e = Builder()
        # cafe building
        e.add(box(9.2, 4.6, 5), (244, 240, 232), T(0, 2.3, -6.5))
        e.add(box(9.4, 0.3, 5.2), (60, 66, 64), T(0, 4.75, -6.5))
        e.add(box(9.2, 0.5, 0.1), SAGE, T(0, 0.25, -3.98))
        # window frames + door
        for x0, x1 in ((-3.9, -0.6), (2.0, 3.9)):
            e.add(box(x1-x0+0.16, 0.12, 0.18), (34, 40, 38), T((x0+x1)/2, 0.6, -3.95))
            e.add(box(x1-x0+0.16, 0.12, 0.18), (34, 40, 38), T((x0+x1)/2, 3.0, -3.95))
            for xx in np.linspace(x0, x1, 3):
                e.add(box(0.12, 2.5, 0.18), (34, 40, 38), T(xx, 1.8, -3.95))
        e.add(box(1.5, 2.8, 0.2), (34, 40, 38), T(1.0, 1.4, -3.95))
        e.add(box(0.06, 0.5, 0.06), (212, 176, 110), T(0.5, 1.3, -3.82))
        # planters
        for x in (-4.3, 4.3):
            e.add(box(0.7, 0.6, 0.7), (60, 66, 64), T(x, 0.3+0.15, -3.4))
            for k in range(5): e.add(sphere(0.3, 1), (70, 150, 84), T(x+math.cos(k*1.3)*0.15, 0.95+k*0.08, -3.4+math.sin(k*1.3)*0.15))
        # neighbours
        e.add(box(8.6, 6.4, 5), (150, 168, 184), T(-9.1, 3.2, -6.6))
        e.add(box(8.6, 5.6, 5), (206, 140, 110), T(9.1, 2.8, -6.6))
        for bx, by0, cc in ((-9.1, 1.2, (96, 112, 130)), (9.1, 1.2, (150, 96, 74))):
            for rr_ in range(3):
                for cc_ in range(4):
                    e.add(box(1.2, 1.1, 0.1), cc, T(bx-2.7+cc_*1.8, by0+rr_*1.7, -4.05))
        # trees
        for tx, tz in ((-5.6, -2.0), (6.2, -2.2), (-14, -2.2)):
            e.add(cyly(0.12, 2.0, 10), (120, 84, 56), T(tx, 1.0, tz))
            for k in range(4): e.add(sphere(0.9-k*0.1, 1), (96+k*8, 168-k*6, 92), T(tx+math.cos(k*2.1)*0.3, 2.6+k*0.45, tz+math.sin(k*2.1)*0.3))
        # street lamp + bench
        e.add(cyly(0.06, 4.2, 10), (40, 44, 48), T(-2.0, 2.1, -1.3)); e.add(box(0.5, 0.12, 0.3), (40, 44, 48), T(-1.8, 4.2, -1.3))
        e.add(box(1.6, 0.08, 0.45), WOOD, T(3.2, 0.62, -3.3)); e.add(box(1.6, 0.4, 0.06), WOOD, T(3.2, 0.9, -3.52))
        for bx in (2.55, 3.85): e.add(box(0.06, 0.5, 0.4), (40, 44, 48), T(bx, 0.35, -3.3))
        # road dashes + kerb
        e.add(box(60, 0.16, 0.2), (180, 176, 170), T(0, 0.08, -0.95))
        for k in range(-12, 13): e.add(box(1.6, 0.012, 0.18), (236, 236, 230), T(k*3.4, 0.006, 3.0))
        s.m_ext = R.mesh(e.array())
        s.road = R.mesh(quad_arr(80, 30, (255, 255, 255), (16, 6)))
        s.side = R.mesh(quad_arr(80, 3.0, (255, 255, 255), (40, 1.5)))
        s.glass = R.mesh(Builder().add(box(3.3, 2.4, 0.04), (255, 255, 255)).add(box(1.9, 2.4, 0.04), (255, 255, 255), T(4.0, 0, 0)).array())
        s.awning = q(6.0, 1.2, (255, 255, 255), (2.2, 1)); s.sign = q(4.4, 0.94)
        # people
        s.people = [Person(R, (232, 96, 64), seed=1), Person(R, (64, 120, 210), seed=2, hair=(60, 40, 30)),
                    Person(R, (246, 196, 72), seed=3), Person(R, (150, 90, 170), seed=4), Person(R, (64, 160, 150), seed=5),
                    Person(R, (236, 236, 236), (40, 44, 56), seed=6)]
        s.barista = Person(R, (245, 245, 240), (40, 44, 52), seed=7, apron=True)
        s.sitters = [Person(R, (210, 120, 150), seed=8), Person(R, (90, 110, 140), seed=9, hair=(80, 50, 30))]
        s.cars = [Car(R, (214, 52, 48)), Car(R, (240, 240, 236)), Car(R, (52, 92, 170))]
        s.t_latte = R.texture(tex_latte()); s.latte = q(0.118, 0.118)
        s.t_coin = R.texture(tex_coin()); s.t_note = R.texture(tex_note())
        s.coin = R.mesh(Builder().add(cyly(0.045, 0.009, 40), (236, 186, 64), flat=False).array()); s.coinface = q(0.088, 0.088)
        s.note = q(0.16, 0.075)
        s.mug = R.mesh(Builder().add(cyly(0.045, 0.09, 24), (250, 250, 250), T(0, 0.045, 0), flat=False).array())

    # ---- item lists ----
    def interior(s, standee=0.0, cup=True, extra=(), sitters=True):
        it = [I(s.m_int, gloss=0.08),
              I(s.floor, s.planks_M, tex=s.t_planks, gloss=0.25),
              I(s.menu, T(1.4, 2.3, -3.6), tex=s.t_menu),
              I(s.wallglow, T(-1.6, 2.4, -3.605), alpha=0.10, shadow=False), I(s.backsplash, T(0, 1.45, -3.6), tex=s.t_subway, gloss=0.4)]
        for x in (-1.6, 0.0, 1.6): it.append(I(s.bulb, T(x, 2.72, -1.55), emis=(1.0, 0.92, 0.7), shadow=False))
        if cup:
            it.append(I(s.cup, T(-0.35, 1.08, -1.3), gloss=0.7))
            it.append(I(s.latte, chain(T(-0.35, 1.08+0.1158, -1.3), Rx(-math.pi/2), Rz(0.5)), tex=s.t_latte, gloss=0.4, shadow=False, no_outline=True))
        if sitters:
            it += s.sitters[0].items(2.0, 0.9, math.pi/2+0.28, 0, 0, sit=1.0)
            it += s.sitters[1].items(3.4, 0.5, -math.pi/2+0.28, 0, 0, sit=1.0)
            it.append(I(s.mug, T(2.5, 0.78, 0.75), gloss=0.5)); it.append(I(s.mug, T(2.95, 0.78, 0.6), gloss=0.5))
        for x in (1.0, 1.4): it.append(I(s.cup_small, T(x, 1.13, -1.62), gloss=0.5))
        if standee > 0:
            sc = standee
            B = chain(T(-1.3, 1.08, -1.38), Ry(0.12), S(sc))
            it.append(I(s.standee, B, gloss=0.3))
            it.append(I(s.standee_face, chain(B, T(0, 0.255, -0.006), Rx(-0.2), T(0, 0, 0.0)), tex=s.t_stand, gloss=0.15))
        it += list(extra)
        return it

    def exterior(s, extra=()):
        it = [I(s.m_ext, gloss=0.06),
              I(s.road, chain(T(0, 0, 14), Rx(-math.pi/2)), tex=s.t_road, gloss=0.05),
              I(s.side, chain(T(0, 0.15, -2.5), Rx(-math.pi/2)), tex=s.t_side),
              I(s.glass, T(-2.25, 1.8, -3.92), tex=s.t_glow, gloss=1.0, emis=(0.16, 0.12, 0.06)),
              I(s.awning, chain(T(0, 3.3, -3.45), Rx(-0.75)), tex=s.t_awn, gloss=0.05),
              I(s.sign, T(0, 3.95, -3.88), tex=s.t_sign, emis=(0.05, 0.05, 0.05))]
        it += list(extra)
        return it

INTERIOR_ENV = dict(sky=(0.78, 0.74, 0.68), gnd=(0.42, 0.36, 0.30), sun=(0.55, 0.50, 0.42), fogc=(0.9, 0.86, 0.8), fog0=12, fog1=40)
INTERIOR_LIGHT = dict(dir=(-0.45, 0.85, 0.55), center=(0, 1, -1.5), radius=5.5)
EXTERIOR_ENV = dict(sky=(0.66, 0.72, 0.80), gnd=(0.40, 0.38, 0.36), sun=(0.66, 0.62, 0.55), fogc=(0.80, 0.86, 0.94), fog0=18, fog1=70)
EXTERIOR_LIGHT = dict(dir=(-0.55, 0.8, 0.5), center=(0, 1, -2), radius=12)

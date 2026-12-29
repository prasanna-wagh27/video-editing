"""Style option C: flat 2D vector illustration with crisp ink outlines (skia). Counter scene + hook frame."""
import sys, os, math, random
RD = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RD, '..', '..', '..', 'style3d')); sys.path.insert(0, os.path.join(RD, '..', '..', '..', 'style'))
import numpy as np, skia
from PIL import Image
import ui as U

W, H = 1080, 1920
INK = (38, 28, 40); LW = 5.0
def C(rgb, a=255): return skia.Color(rgb[0], rgb[1], rgb[2], a)
def paint(rgb, a=255, stroke=False, w=LW):
    p = skia.Paint(AntiAlias=True, Color=C(rgb, a))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeJoin(skia.Paint.kRound_Join); p.setStrokeCap(skia.Paint.kRound_Cap)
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
def rrect(cv, x0, y0, x1, y1, r, fill, ink=INK, w=LW):
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)); shape(cv, p, fill, ink, w)
def oval(cv, cx, cy, rx, ry, fill, ink=INK, w=LW, a=255):
    p = skia.Path(); p.addOval(skia.Rect(cx-rx, cy-ry, cx+rx, cy+ry)); shape(cv, p, fill, ink, w, a)
def line(cv, pts, col=INK, w=LW, a=255):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    cv.drawPath(p, paint(col, a, True, w))
def curve(cv, cmds, col=INK, w=LW, a=255): cv.drawPath(path(cmds), paint(col, a, True, w))
def shade(c, k): return tuple(int(max(0, min(255, v*k))) for v in c)

TEAL = (30, 92, 112); TEAL_D = (22, 70, 88); TILE = (250, 250, 246); OAK = (222, 146, 78); OAK_D = (176, 104, 48)
BRASS = (248, 184, 46); MARBLE = (252, 250, 245); GREEN = (31, 181, 81); GREEN_D = (20, 130, 60); CHALK = (34, 38, 40)
SKIN1 = (204, 140, 98); SKIN2 = (240, 192, 152); HAIR1 = (30, 22, 18); HAIR2 = (98, 52, 30)

# ---------------- scenery ----------------
def wall_and_counter(cv, counter_y=1180):
    cv.drawRect(skia.Rect(0, 0, W, H), paint(TEAL))
    # subtle vertical paneling
    for x in range(0, W, 90): cv.drawRect(skia.Rect(x, 0, x+6, 760), paint(TEAL_D, 120))
    # menu board
    rrect(cv, 520, 170, 1010, 470, 18, (40, 30, 24)); rrect(cv, 540, 190, 990, 450, 8, CHALK, None)
    f = skia.Font(TF_B, 46)
    cv.drawString('MENU', 700, 250, f, paint((250, 240, 220)))
    fs = skia.Font(TF_M, 26)
    for i, (a, b) in enumerate([('Espresso', '90'), ('Cappuccino', '140'), ('Cold Coffee', '160'), ('Masala Chai', '60')]):
        y = 300+i*40; cv.drawString(a, 570, y, fs, paint((236, 232, 220))); cv.drawString('₹'+b, 900, y, fs, paint(BRASS))
    # shelves with jars (left)
    rng = random.Random(3)
    for sy in (300, 470):
        rrect(cv, 30, sy, 470, sy+18, 6, OAK, INK, 4)
        x = 50
        while x < 440:
            w = rng.randint(46, 62); h = rng.randint(70, 110); col = rng.choice([(250, 246, 236), (226, 120, 70), (250, 200, 80), (120, 170, 120), (250, 250, 250)])
            rrect(cv, x, sy-h, x+w, sy, 10, col, INK, 4); rrect(cv, x-3, sy-h-14, x+w+3, sy-h+4, 5, (120, 80, 50), INK, 4)
            oval(cv, x+w*0.3, sy-h*0.6, w*0.08, h*0.2, (255, 255, 255), None, 0, 120)
            x += w+18
    # subway tiles band
    cv.drawRect(skia.Rect(0, 760, W, 1000), paint((214, 226, 228)))
    for r in range(8):
        y = 760+r*30; off = 40 if r % 2 else 0
        for c in range(-1, 14):
            x = c*80+off; rrect(cv, x+3, y+3, x+77, y+27, 6, TILE, None)
    line(cv, [(0, 760), (W, 760)], INK, 5)
    # pendant lamps with glow
    for lx in (230, 840):
        glow = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((lx, 160), 300, [C((255, 230, 150), 120), C((255, 230, 150), 0)]))
        cv.drawCircle(lx, 160, 300, glow)
        line(cv, [(lx, 0), (lx, 70)], INK, 4)
        shape(cv, path(['M', (lx-26, 70), 'L', (lx+26, 70), 'L', (lx+80, 150), 'L', (lx-80, 150), 'Z']), BRASS)
        oval(cv, lx, 156, 22, 12, (255, 248, 210), INK, 4)
    # back counter
    rrect(cv, -10, 1000, W+10, 1060, 0, (44, 50, 58))
    # espresso machine
    rrect(cv, 760, 880, 1040, 1060, 22, (214, 220, 226)); rrect(cv, 760, 870, 1040, 905, 14, (64, 70, 78))
    for gx in (840, 960):
        oval(cv, gx, 960, 26, 26, (160, 166, 174)); rrect(cv, gx-10, 975, gx+10, 1010, 4, (40, 40, 44)); line(cv, [(gx, 1010), (gx+60, 1010)], INK, 10)
    oval(cv, 900, 920, 18, 18, GREEN, INK, 4)
    # front counter
    cy = counter_y
    rrect(cv, -20, cy-40, W+20, cy+10, 12, MARBLE)
    cv.drawRect(skia.Rect(0, cy+10, W, cy+40), paint(GREEN)); line(cv, [(0, cy+40), (W, cy+40)], INK, 5)
    cv.drawRect(skia.Rect(0, cy+40, W, H), paint(OAK))
    for x in range(0, W, 70): line(cv, [(x, cy+46), (x, H)], OAK_D, 6)
    return cy

def cup(cv, cx, cy, s=1.0, latte=False):
    oval(cv, cx, cy+48*s, 92*s, 20*s, (250, 250, 250))
    shape(cv, path(['M', (cx-62*s, cy-40*s), 'L', (cx+62*s, cy-40*s), 'C', (cx+60*s, cy+20*s), (cx+50*s, cy+44*s), (cx, cy+46*s), 'C', (cx-50*s, cy+44*s), (cx-60*s, cy+20*s), (cx-62*s, cy-40*s), 'Z']), (255, 255, 255))
    p = skia.Path(); p.addArc(skia.Rect(cx+40*s, cy-28*s, cx+96*s, cy+22*s), -90, 180); cv.drawPath(p, paint(INK, 255, True, 18*s+LW)); cv.drawPath(p, paint((255, 255, 255), 255, True, 18*s))
    cv.drawRect(skia.Rect(cx-58*s, cy-8*s, cx+58*s, cy+8*s), paint(GREEN))
    oval(cv, cx, cy-40*s, 62*s, 14*s, (130, 76, 40))
    oval(cv, cx-6*s, cy-40*s, 26*s, 6*s, (246, 226, 196), None)

def steam(cv, cx, cy, s=1.0, t=0.0):
    for k, ox in enumerate((-30, 0, 30)):
        pts = []
        for j in range(18):
            yy = cy-j*9*s; xx = cx+ox*s+math.sin(j/3+k+t)*12*s; pts.append((xx, yy))
        line(cv, pts, (255, 255, 255), 9*s, 150)

# ---------------- characters ----------------
def barista(cv, cx, cy):
    """cx,cy = head centre. Upper body, waving hand, holding nothing."""
    sk = SKIN1; sk_d = shade(sk, 0.82)
    # torso (white shirt) + apron
    shape(cv, path(['M', (cx-150, cy+520), 'L', (cx-140, cy+210), 'C', (cx-130, cy+150), (cx-80, cy+130), (cx-40, cy+125), 'L', (cx+40, cy+125), 'C', (cx+80, cy+130), (cx+130, cy+150), (cx+140, cy+210), 'L', (cx+150, cy+520), 'Z']), (252, 252, 248))
    shape(cv, path(['M', (cx-95, cy+520), 'L', (cx-90, cy+250), 'L', (cx-60, cy+230), 'L', (cx+60, cy+230), 'L', (cx+90, cy+250), 'L', (cx+95, cy+520), 'Z']), GREEN)
    line(cv, [(cx-60, cy+232), (cx-38, cy+128)], GREEN_D, 12); line(cv, [(cx+60, cy+232), (cx+38, cy+128)], GREEN_D, 12)
    rrect(cv, cx-40, cy+330, cx+40, cy+390, 10, GREEN_D, INK, 4)
    oval(cv, cx, cy+290, 22, 22, (255, 255, 255), INK, 4); line(cv, [(cx+6, cy+280), (cx-6, cy+290), (cx+6, cy+300)], GREEN, 5)
    # arms: left arm down, right arm waving
    shape(cv, path(['M', (cx-140, cy+200), 'C', (cx-200, cy+260), (cx-205, cy+360), (cx-190, cy+430), 'L', (cx-145, cy+430), 'C', (cx-150, cy+360), (cx-140, cy+290), (cx-120, cy+250), 'Z']), (252, 252, 248))
    shape(cv, path(['M', (cx+140, cy+200), 'C', (cx+200, cy+180), (cx+230, cy+100), (cx+240, cy+20), 'L', (cx+200, cy+10), 'C', (cx+195, cy+80), (cx+170, cy+140), (cx+125, cy+165), 'Z']), (252, 252, 248))
    shape(cv, path(['M', (cx+205, cy+15), 'C', (cx+200, cy-30), (cx+205, cy-60), (cx+215, cy-80), 'L', (cx+245, cy-70), 'C', (cx+245, cy-40), (cx+242, cy-10), (cx+240, cy+20), 'Z']), sk)
    # hand with fingers
    oval(cv, cx+232, cy-100, 34, 40, sk)
    for k in range(4): rrect(cv, cx+206+k*15, cy-165+abs(k-1.5)*8, cx+220+k*15, cy-110, 7, sk, INK, 4)
    rrect(cv, cx+190, cy-120, cx+212, cy-90, 9, sk, INK, 4)
    # neck
    shape(cv, path(['M', (cx-34, cy+70), 'L', (cx-36, cy+135), 'Q', (cx, cy+160), (cx+36, cy+135), 'L', (cx+34, cy+70), 'Z']), sk)
    shape(cv, path(['M', (cx-34, cy+90), 'Q', (cx, cy+115), (cx+34, cy+90), 'L', (cx+34, cy+70), 'L', (cx-34, cy+70), 'Z']), sk_d, None)
    shape(cv, path(['M', (cx-50, cy+128), 'Q', (cx, cy+170), (cx+50, cy+128), 'L', (cx+40, cy+120), 'Q', (cx, cy+150), (cx-40, cy+120), 'Z']), (236, 236, 232))
    head(cv, cx, cy, sk, HAIR1, 'quiff', beard=True)

def head(cv, cx, cy, sk, hair, style, beard=False, scale=1.0, turn=0.0, lashes=False, lip=None):
    s = scale; sk_d = shade(sk, 0.84); t = turn*s
    # ears
    for sx in (-1, 1):
        oval(cv, cx+sx*92*s+t*0.3, cy+10*s, 18*s, 28*s, sk)
        curve(cv, ['M', (cx+sx*96*s+t*0.3, cy-2*s), 'Q', (cx+sx*86*s+t*0.3, cy+10*s), (cx+sx*94*s+t*0.3, cy+24*s)], sk_d, 4)
    if style == 'long':
        for sx in (-1, 1):
            shape(cv, path(['M', (cx+sx*112*s, cy-30*s), 'C', (cx+sx*132*s, cy+110*s), (cx+sx*128*s, cy+220*s), (cx+sx*112*s, cy+270*s), 'Q', (cx+sx*80*s, cy+262*s), (cx+sx*58*s, cy+238*s),
                                 'C', (cx+sx*70*s, cy+170*s), (cx+sx*84*s, cy+90*s), (cx+sx*80*s, cy-10*s), 'Z']), hair)
    # face
    shape(cv, path(['M', (cx-88*s, cy-30*s), 'C', (cx-92*s, cy+50*s), (cx-60*s, cy+105*s), (cx+t, cy+112*s), 'C', (cx+60*s+t, cy+105*s), (cx+92*s, cy+50*s), (cx+88*s, cy-30*s), 'C', (cx+80*s, cy-105*s), (cx-80*s, cy-105*s), (cx-88*s, cy-30*s), 'Z']), sk)
    oval(cv, cx-50*s+t, cy+38*s, 16*s, 9*s, (240, 130, 120), None, 0, 90); oval(cv, cx+50*s+t, cy+38*s, 16*s, 9*s, (240, 130, 120), None, 0, 90)
    if beard:
        shape(cv, path(['M', (cx-86*s, cy+10*s), 'C', (cx-80*s, cy+90*s), (cx-40*s, cy+122*s), (cx+t, cy+124*s), 'C', (cx+40*s+t, cy+122*s), (cx+80*s, cy+90*s), (cx+86*s, cy+10*s), 'C', (cx+60*s, cy+60*s), (cx+30*s, cy+52*s), (cx+t, cy+60*s), 'C', (cx-30*s, cy+52*s), (cx-60*s, cy+60*s), (cx-86*s, cy+10*s), 'Z']), shade(hair, 1.2), INK, 4)
    # eyes
    for sx in (-1, 1):
        ex = cx+sx*36*s+t; ey = cy+2*s
        shape(cv, path(['M', (ex-22*s, ey), 'Q', (ex, ey-22*s), (ex+22*s, ey), 'Q', (ex, ey+16*s), (ex-22*s, ey), 'Z']), (255, 255, 255), INK, 3.5)
        oval(cv, ex+3*s, ey-1*s, 11*s, 12*s, (88, 52, 30), None); oval(cv, ex+3*s, ey-1*s, 6*s, 6.5*s, (16, 12, 12), None)
        oval(cv, ex+7*s, ey-6*s, 3.5*s, 3.5*s, (255, 255, 255), None)
        curve(cv, ['M', (ex-23*s, ey-1*s), 'Q', (ex, ey-24*s), (ex+23*s, ey-1*s)], INK, 5)
        if lashes: line(cv, [(ex+sx*20*s, ey-6*s), (ex+sx*30*s, ey-14*s)], INK, 4)
        curve(cv, ['M', (ex-24*s, ey-34*s), 'Q', (ex, ey-46*s), (ex+24*s, ey-36*s)], hair, 9*s)
    # nose + mouth
    curve(cv, ['M', (cx+2*s+t, cy+12*s), 'Q', (cx+14*s+t, cy+38*s), (cx-2*s+t, cy+44*s)], shade(sk, 0.7), 5)
    shape(cv, path(['M', (cx-30*s+t, cy+66*s), 'Q', (cx+t, cy+96*s), (cx+30*s+t, cy+66*s), 'Q', (cx+t, cy+74*s), (cx-30*s+t, cy+66*s), 'Z']), lip or (120, 40, 50), INK, 3.5)
    shape(cv, path(['M', (cx-24*s+t, cy+69*s), 'Q', (cx+t, cy+76*s), (cx+24*s+t, cy+69*s), 'L', (cx+20*s+t, cy+76*s), 'Q', (cx+t, cy+80*s), (cx-20*s+t, cy+76*s), 'Z']), (255, 255, 255), None)
    # hair top
    if style == 'quiff':
        shape(cv, path(['M', (cx-92*s, cy-10*s), 'C', (cx-110*s, cy-110*s), (cx-40*s, cy-150*s), (cx+20*s, cy-140*s), 'C', (cx+90*s, cy-150*s), (cx+120*s, cy-90*s), (cx+92*s, cy-10*s), 'C', (cx+80*s, cy-60*s), (cx+40*s, cy-70*s), (cx+10*s, cy-62*s), 'C', (cx-30*s, cy-80*s), (cx-70*s, cy-70*s), (cx-92*s, cy-10*s), 'Z']), hair)
        curve(cv, ['M', (cx-30*s, cy-120*s), 'Q', (cx+10*s, cy-135*s), (cx+50*s, cy-118*s)], shade(hair, 2.2), 5)
    elif style == 'long':
        shape(cv, path(['M', (cx-98*s, cy+10*s), 'C', (cx-112*s, cy-110*s), (cx-20*s, cy-150*s), (cx+30*s, cy-135*s), 'C', (cx+100*s, cy-120*s), (cx+118*s, cy-50*s), (cx+98*s, cy+20*s), 'C', (cx+86*s, cy-50*s), (cx+50*s, cy-92*s), (cx+5*s, cy-96*s), 'C', (cx-40*s, cy-80*s), (cx-78*s, cy-50*s), (cx-98*s, cy+10*s), 'Z']), hair)
        curve(cv, ['M', (cx-40*s, cy-110*s), 'Q', (cx+10*s, cy-128*s), (cx+60*s, cy-100*s)], shade(hair, 1.7), 6)

def customer(cv, cx, cy):
    """Woman in the foreground, 3/4 view, holding a phone. cx,cy = head centre."""
    sk = SKIN2; s = 1.15
    # body: yellow top
    shape(cv, path(['M', (cx-200, H+20), 'L', (cx-190, cy+300), 'C', (cx-180, cy+210), (cx-120, cy+175), (cx-60, cy+168), 'L', (cx+60, cy+168), 'C', (cx+120, cy+175), (cx+180, cy+210), (cx+190, cy+300), 'L', (cx+200, H+20), 'Z']), (252, 196, 52))
    shape(cv, path(['M', (cx-60, cy+168), 'Q', (cx, cy+230), (cx+60, cy+168)]), None, INK, 5)
    for k in range(3): curve(cv, ['M', (cx-150+k*120, cy+420), 'Q', (cx-130+k*120, cy+500), (cx-150+k*120, cy+600)], shade((252, 196, 52), 0.85), 6)
    # arm holding phone
    shape(cv, path(['M', (cx+150, cy+260), 'C', (cx+210, cy+360), (cx+210, cy+480), (cx+120, cy+540), 'L', (cx+80, cy+500), 'C', (cx+150, cy+450), (cx+150, cy+380), (cx+110, cy+300), 'Z']), (252, 196, 52))
    rrect(cv, cx+40, cy+400, cx+130, cy+560, 16, (30, 30, 36)); rrect(cv, cx+50, cy+412, cx+120, cy+548, 10, GREEN, None)
    oval(cv, cx+85, cy+470, 18, 18, (255, 255, 255), None)
    oval(cv, cx+90, cy+540, 40, 30, sk)
    # neck
    shape(cv, path(['M', (cx-40, cy+90), 'L', (cx-42, cy+175), 'Q', (cx, cy+200), (cx+42, cy+175), 'L', (cx+40, cy+90), 'Z']), sk)
    head(cv, cx, cy, sk, HAIR2, 'long', scale=s, turn=14, lashes=True, lip=(196, 70, 80))
    # earring
    oval(cv, cx-108*s, cy+48*s, 7, 7, BRASS, INK, 3)

import render as K
TF_B = skia.Typeface.MakeFromFile(K._inter('Bold')); TF_M = skia.Typeface.MakeFromFile(K._inter('Medium'))
def finish(cv, surf, overlays, name):
    arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
    img = Image.fromarray(np.ascontiguousarray(arr)).convert('RGBA')
    overlays(img)
    img.convert('RGB').save(os.path.join(RD, name), quality=92)

def counter_scene():
    surf = skia.Surface(W, H); cv = surf.getCanvas()
    cy = wall_and_counter(cv)
    barista(cv, 640, 660)
    # counter top items in front of barista
    rrect(cv, -20, cy-40, W+20, cy+10, 12, MARBLE)
    cv.drawRect(skia.Rect(0, cy+10, W, cy+40), paint(GREEN)); line(cv, [(0, cy+40), (W, cy+40)], INK, 5)
    cup(cv, 860, cy-90, 0.9); steam(cv, 860, cy-150, 0.8)
    # pastry stand
    oval(cv, 560, cy-60, 110, 18, (255, 255, 255)); rrect(cv, 552, cy-60, 568, cy-30, 4, (200, 200, 200), INK, 4)
    for k, px in enumerate((490, 540, 590, 630)): oval(cv, px, cy-82, 34, 22, (214, 140, 60))
    customer(cv, 300, 980)
    def ov(img):
        U.place(img, U.top_chip('रिव्ह्यू मागितला तर?'), 0, 0)
        U.place(img, U.bubble('Google Review द्याल?'), 640, 470)
        U.place(img, U.sub_sprite(('आणि', 'Google', 'Review', 'मागितला,'), 2), 0, U.SUBY)
        U.place(img, U.watermark(), 0, 0)
    finish(cv, surf, ov, 'style_C_counter.jpg')

def hook_scene():
    surf = skia.Surface(W, H); cv = surf.getCanvas()
    # marble counter top-down with soft vignette
    cv.drawRect(skia.Rect(0, 0, W, H), paint((246, 240, 230)))
    rng = random.Random(4)
    for k in range(14):
        x = rng.uniform(-100, W); y = rng.uniform(0, H); curve(cv, ['M', (x, y), 'Q', (x+150, y+rng.uniform(-60, 60)), (x+300, y+rng.uniform(-80, 80))], (222, 214, 204), 3)
    # big cup top-down: saucer, cup rim, latte art
    cx, cy = 540, 900
    oval(cv, cx+18, cy+26, 330, 330, (0, 0, 0), None, 0, 40)
    oval(cv, cx, cy, 330, 330, (255, 255, 255)); oval(cv, cx, cy, 300, 300, (240, 238, 234), INK, 3)
    p = skia.Path(); p.addArc(skia.Rect(cx+170, cy-90, cx+330, cy+90), -60, 120); cv.drawPath(p, paint(INK, 255, True, 58)); cv.drawPath(p, paint((255, 255, 255), 255, True, 48))
    oval(cv, cx, cy, 225, 225, (255, 255, 255)); oval(cv, cx, cy, 196, 196, (124, 70, 38)); oval(cv, cx, cy, 170, 170, (172, 112, 64), None)
    for k in range(6):
        y = cy+90-k*34; w = 120-k*14
        shape(cv, path(['M', (cx-w, y), 'Q', (cx, y-w*0.9), (cx+w, y), 'Q', (cx, y-w*0.45), (cx-w, y), 'Z']), (250, 240, 222), None)
    shape(cv, path(['M', (cx-34, cy-118), 'C', (cx-60, cy-160), (cx-10, cy-176), (cx, cy-146), 'C', (cx+10, cy-176), (cx+60, cy-160), (cx+34, cy-118), 'L', (cx, cy-88), 'Z']), (250, 240, 222), None)
    line(cv, [(cx, cy-150), (cx, cy+130)], (172, 112, 64), 7)
    oval(cv, cx, cy, 196, 196, None, INK, 5)
    # coin landing with motion lines + flash
    kx, ky = 830, 1250
    for k in range(4): line(cv, [(kx-45+k*30, ky-250-k*12), (kx-45+k*30, ky-150)], (180, 150, 110), 4, 150)
    for k in range(10):
        a = k*math.pi/5; line(cv, [(kx+math.cos(a)*120, ky+math.sin(a)*80), (kx+math.cos(a)*165, ky+math.sin(a)*110)], BRASS, 9)
    oval(cv, kx, ky+12, 96, 92, (176, 118, 20)); oval(cv, kx, ky, 96, 92, (252, 200, 60)); oval(cv, kx, ky, 74, 70, None, (196, 140, 30), 6)
    f = skia.Font(TF_B, 70)
    cv.drawString('₹5', kx-52, ky+25, f, paint((196, 136, 24)))
    # scattered coins
    for x, y in ((230, 1270), (370, 1350), (150, 600)): oval(cv, x, y+6, 52, 50, (176, 118, 20)); oval(cv, x, y, 52, 50, (252, 200, 60)); oval(cv, x, y, 38, 36, None, (196, 140, 30), 4)
    
    def ov(img):
        U.place(img, U.top_chip('कॅफे मालकांसाठी', None, 'green'), 0, 0)
        U.counter(img, 9, 0, '₹5', 'रोजचा खर्च', 470, 'green')
        U.place(img, U.sub_sprite(('फक्त', '५', 'रुपयांत,'), 1), 0, U.SUBY)
        U.place(img, U.watermark(), 0, 0)
    finish(cv, surf, ov, 'style_C_hook.jpg')

counter_scene(); hook_scene(); print('C done')

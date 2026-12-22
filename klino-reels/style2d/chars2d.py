"""Animated 2D characters for the Klino reels: front-view barista and customer (blink, gaze, talking mouth,
smile/sad, brows, head tilt, posable arms) and side-view walkers with a full walk cycle."""
import math, random
from kit2d import *

SKIN1 = (204, 140, 98); SKIN2 = (240, 192, 152); SKIN3 = (170, 112, 76); SKIN4 = (226, 170, 128)
HAIR1 = (30, 22, 18); HAIR2 = (98, 52, 30); HAIR3 = (60, 40, 30); HAIR4 = (140, 140, 140)

def blink_amt(t, seed=0, period=3.2):
    """0 open .. 1 closed; quick blink every ~period seconds, varied per character."""
    rng = random.Random(seed); off = rng.uniform(0, period); u = (t+off) % period
    if u < 0.14: return math.sin(u/0.14*math.pi)
    return 0.0

class Pose:
    def __init__(s, **k):
        s.blink = 0.0; s.mouth = 0.0; s.smile = 1.0; s.brow = 0.0; s.gx = 0.0; s.gy = 0.0; s.tilt = 0.0; s.turn = 0.0
        s.armL = (200.0, 20.0); s.armR = (160.0, -20.0); s.bob = 0.0; s.squash = 1.0
        s.__dict__.update(k)

# ---------------- front faces ----------------
def face(cv, cx, cy, sk, hair, style, P, beard=False, s=1.0, lashes=False, lip=(120, 40, 50), earring=False):
    sk_d = shade(sk, 0.84); t = P.turn*s
    cv.save(); cv.rotate(P.tilt, cx, cy+100*s)
    for sx in (-1, 1):
        oval(cv, cx+sx*92*s+t*0.3, cy+10*s, 18*s, 28*s, sk)
        curve(cv, ['M', (cx+sx*96*s+t*0.3, cy-2*s), 'Q', (cx+sx*86*s+t*0.3, cy+10*s), (cx+sx*94*s+t*0.3, cy+24*s)], sk_d, 4)
    if style == 'long':
        for sx in (-1, 1):
            sway = math.sin(P.bob*3+sx)*3*s
            shape(cv, path(['M', (cx+sx*112*s, cy-30*s), 'C', (cx+sx*132*s, cy+110*s), (cx+sx*128*s+sway, cy+220*s), (cx+sx*112*s+sway, cy+270*s), 'Q', (cx+sx*80*s+sway, cy+262*s), (cx+sx*58*s, cy+238*s),
                                 'C', (cx+sx*70*s, cy+170*s), (cx+sx*84*s, cy+90*s), (cx+sx*80*s, cy-10*s), 'Z']), hair)
    shape(cv, path(['M', (cx-88*s, cy-30*s), 'C', (cx-92*s, cy+50*s), (cx-60*s, cy+105*s), (cx+t, cy+112*s), 'C', (cx+60*s+t, cy+105*s), (cx+92*s, cy+50*s), (cx+88*s, cy-30*s), 'C', (cx+80*s, cy-105*s), (cx-80*s, cy-105*s), (cx-88*s, cy-30*s), 'Z']), sk)
    blush = 90+60*max(0, P.smile-0.5)
    oval(cv, cx-50*s+t, cy+38*s, 16*s, 9*s, (240, 130, 120), None, 0, blush); oval(cv, cx+50*s+t, cy+38*s, 16*s, 9*s, (240, 130, 120), None, 0, blush)
    if beard:
        shape(cv, path(['M', (cx-86*s, cy+10*s), 'C', (cx-80*s, cy+90*s), (cx-40*s, cy+122*s), (cx+t, cy+124*s+P.mouth*10*s), 'C', (cx+40*s+t, cy+122*s), (cx+80*s, cy+90*s), (cx+86*s, cy+10*s), 'C', (cx+60*s, cy+60*s), (cx+30*s, cy+52*s), (cx+t, cy+60*s), 'C', (cx-30*s, cy+52*s), (cx-60*s, cy+60*s), (cx-86*s, cy+10*s), 'Z']), shade(hair, 1.2), INK, 4)
    # eyes
    for sx in (-1, 1):
        ex = cx+sx*36*s+t; ey = cy+2*s
        shape(cv, path(['M', (ex-22*s, ey), 'Q', (ex, ey-22*s), (ex+22*s, ey), 'Q', (ex, ey+16*s), (ex-22*s, ey), 'Z']), (255, 255, 255), INK, 3.5)
        cv.save(); cv.clipPath(path(['M', (ex-22*s, ey), 'Q', (ex, ey-22*s), (ex+22*s, ey), 'Q', (ex, ey+16*s), (ex-22*s, ey), 'Z']), doAntiAlias=True)
        ix, iy = ex+(3+P.gx*8)*s, ey+(-1+P.gy*6)*s
        oval(cv, ix, iy, 11*s, 12*s, (88, 52, 30), None); oval(cv, ix, iy, 6*s, 6.5*s, (16, 12, 12), None); oval(cv, ix+4*s, iy-5*s, 3.5*s, 3.5*s, (255, 255, 255), None)
        if P.blink > 0.02:   # eyelid comes down
            lid = -12*s+28*s*P.blink
            cv.drawRect(skia.Rect(ex-26*s, ey-30*s, ex+26*s, ey+lid), paint(sk))
        cv.restore()
        if P.blink > 0.6: curve(cv, ['M', (ex-22*s, ey+2*s), 'Q', (ex, ey+8*s), (ex+22*s, ey+2*s)], INK, 4)
        else: curve(cv, ['M', (ex-23*s, ey-1*s), 'Q', (ex, ey-24*s), (ex+23*s, ey-1*s)], INK, 5)
        if lashes: line(cv, [(ex+sx*20*s, ey-6*s), (ex+sx*30*s, ey-14*s)], INK, 4)
        by = ey-38*s-P.brow*10*s; inner = (-9*s if P.smile < 0 else 0)
        curve(cv, ['M', (ex-24*s*sx*-1 if False else ex-24*s, by+(inner if sx > 0 else 4*s)), 'Q', (ex, by-10*s), (ex+24*s, by+(4*s if sx > 0 else inner))], hair, 9*s)
    curve(cv, ['M', (cx+2*s+t, cy+12*s), 'Q', (cx+14*s+t, cy+38*s), (cx-2*s+t, cy+44*s)], shade(sk, 0.7), 5)
    # mouth: smile amount + open amount (talking)
    m = clamp(P.mouth); sm = P.smile; mx = cx+t; my = cy+68*s
    wdt = (26+6*sm)*s; curl = 16*sm*s
    if m < 0.08:
        if sm >= 0.6:
            shape(cv, path(['M', (mx-wdt, my-2*s), 'Q', (mx, my+curl*1.8), (mx+wdt, my-2*s), 'Q', (mx, my+6*s), (mx-wdt, my-2*s), 'Z']), lip, INK, 3.5)
            shape(cv, path(['M', (mx-wdt*0.8, my+1*s), 'Q', (mx, my+8*s), (mx+wdt*0.8, my+1*s), 'L', (mx+wdt*0.7, my+7*s), 'Q', (mx, my+11*s), (mx-wdt*0.7, my+7*s), 'Z']), (255, 255, 255), None)
        else:
            curve(cv, ['M', (mx-wdt, my+4*s-curl*0.3), 'Q', (mx, my+curl+4*s), (mx+wdt, my+4*s-curl*0.3)], INK, 5)
    else:
        oh = (8+26*m)*s
        shape(cv, path(['M', (mx-wdt*0.9, my), 'Q', (mx, my-4*s+curl*0.5), (mx+wdt*0.9, my), 'Q', (mx, my+oh*1.6), (mx-wdt*0.9, my), 'Z']), (110, 30, 40), INK, 4)
        oval(cv, mx, my+oh*0.9, wdt*0.45, oh*0.3, (230, 110, 120), None)
        shape(cv, path(['M', (mx-wdt*0.75, my+1*s), 'Q', (mx, my+5*s), (mx+wdt*0.75, my+1*s), 'L', (mx+wdt*0.6, my+6*s), 'Q', (mx, my+8*s), (mx-wdt*0.6, my+6*s), 'Z']), (255, 255, 255), None)
    if style == 'quiff':
        shape(cv, path(['M', (cx-92*s, cy-10*s), 'C', (cx-110*s, cy-110*s), (cx-40*s, cy-150*s), (cx+20*s, cy-140*s), 'C', (cx+90*s, cy-150*s), (cx+120*s, cy-90*s), (cx+92*s, cy-10*s), 'C', (cx+80*s, cy-60*s), (cx+40*s, cy-70*s), (cx+10*s, cy-62*s), 'C', (cx-30*s, cy-80*s), (cx-70*s, cy-70*s), (cx-92*s, cy-10*s), 'Z']), hair)
        curve(cv, ['M', (cx-30*s, cy-120*s), 'Q', (cx+10*s, cy-135*s), (cx+50*s, cy-118*s)], shade(hair, 2.2), 5)
    elif style == 'long':
        shape(cv, path(['M', (cx-98*s, cy+10*s), 'C', (cx-112*s, cy-110*s), (cx-20*s, cy-150*s), (cx+30*s, cy-135*s), 'C', (cx+100*s, cy-120*s), (cx+118*s, cy-50*s), (cx+98*s, cy+20*s), 'C', (cx+86*s, cy-50*s), (cx+50*s, cy-92*s), (cx+5*s, cy-96*s), 'C', (cx-40*s, cy-80*s), (cx-78*s, cy-50*s), (cx-98*s, cy+10*s), 'Z']), hair)
        curve(cv, ['M', (cx-40*s, cy-110*s), 'Q', (cx+10*s, cy-128*s), (cx+60*s, cy-100*s)], shade(hair, 1.7), 6)
    if earring: oval(cv, cx-108*s, cy+48*s, 7*s, 7*s, BRASS, INK, 3)
    cv.restore()

def arm(cv, sx, sy, ang1, ang2, L1, L2, width, col, skin, hand=True, sleeve=0.6):
    """Two-segment arm from shoulder (sx,sy); angles in degrees (0 = right, 90 = down)."""
    a1 = math.radians(ang1); ex, ey = sx+math.cos(a1)*L1, sy+math.sin(a1)*L1
    a2 = math.radians(ang1+ang2); hx, hy = ex+math.cos(a2)*L2, ey+math.sin(a2)*L2
    mx, my = ex+(hx-ex)*sleeve, ey+(hy-ey)*sleeve
    limb(cv, [(ex, ey), (hx, hy)], width*0.82, skin)
    limb(cv, [(sx, sy), (ex, ey), (mx, my)], width, col)
    if hand: oval(cv, hx+math.cos(a2)*10, hy+math.sin(a2)*10, width*0.5, width*0.55, skin)
    return hx, hy

def barista(cv, cx, cy, P, t=0.0):
    """Front view, from the waist up behind a counter. cx,cy = head centre."""
    cy = cy+P.bob
    sk = SKIN1; sk_d = shade(sk, 0.82); shirt = (252, 252, 248)
    # back arm (left side of screen)
    arm(cv, cx-120, cy+190, P.armL[0], P.armL[1], 150, 140, 58, shirt, sk)
    shape(cv, path(['M', (cx-150, cy+560), 'L', (cx-140, cy+210), 'C', (cx-130, cy+150), (cx-80, cy+130), (cx-40, cy+125), 'L', (cx+40, cy+125), 'C', (cx+80, cy+130), (cx+130, cy+150), (cx+140, cy+210), 'L', (cx+150, cy+560), 'Z']), shirt)
    shape(cv, path(['M', (cx-95, cy+560), 'L', (cx-90, cy+250), 'L', (cx-60, cy+230), 'L', (cx+60, cy+230), 'L', (cx+90, cy+250), 'L', (cx+95, cy+560), 'Z']), GREEN)
    line(cv, [(cx-60, cy+232), (cx-38, cy+128)], GREEN_D, 12); line(cv, [(cx+60, cy+232), (cx+38, cy+128)], GREEN_D, 12)
    rrect(cv, cx-40, cy+330, cx+40, cy+390, 10, GREEN_D, INK, 4)
    draw_img(cv, logo_image(120), cx, cy+290, 0.38)
    shape(cv, path(['M', (cx-34, cy+70), 'L', (cx-36, cy+135), 'Q', (cx, cy+160), (cx+36, cy+135), 'L', (cx+34, cy+70), 'Z']), sk)
    shape(cv, path(['M', (cx-34, cy+90), 'Q', (cx, cy+115), (cx+34, cy+90), 'L', (cx+34, cy+70), 'L', (cx-34, cy+70), 'Z']), sk_d, None)
    shape(cv, path(['M', (cx-50, cy+128), 'Q', (cx, cy+170), (cx+50, cy+128), 'L', (cx+40, cy+120), 'Q', (cx, cy+150), (cx-40, cy+120), 'Z']), (236, 236, 232))
    face(cv, cx, cy, sk, HAIR1, 'quiff', P, beard=True)
    hx, hy = arm(cv, cx+120, cy+190, P.armR[0], P.armR[1], 150, 140, 58, shirt, sk)
    return hx, hy

def customer(cv, cx, cy, P, t=0.0, phone=False, top=(252, 196, 52)):
    """Woman, front view, foreground. cx,cy = head centre."""
    cy = cy+P.bob; sk = SKIN2; s = 1.15
    shape(cv, path(['M', (cx-200, H+400), 'L', (cx-190, cy+300), 'C', (cx-180, cy+210), (cx-120, cy+175), (cx-60, cy+168), 'L', (cx+60, cy+168), 'C', (cx+120, cy+175), (cx+180, cy+210), (cx+190, cy+300), 'L', (cx+200, H+400), 'Z']), top)
    shape(cv, path(['M', (cx-60, cy+168), 'Q', (cx, cy+230), (cx+60, cy+168)]), None, INK, 5)
    for k in range(3): curve(cv, ['M', (cx-150+k*120, cy+420), 'Q', (cx-130+k*120, cy+500), (cx-150+k*120, cy+600)], shade(top, 0.85), 6)
    shape(cv, path(['M', (cx-40, cy+90), 'L', (cx-42, cy+175), 'Q', (cx, cy+200), (cx+42, cy+175), 'L', (cx+40, cy+90), 'Z']), sk)
    face(cv, cx, cy, sk, HAIR2, 'long', P, s=s, lashes=True, lip=(196, 70, 80), earring=True)
    hx, hy = arm(cv, cx+165, cy+260, P.armR[0], P.armR[1], 170, 150, 62, top, sk)
    if phone:
        cv.save(); cv.translate(hx, hy-50); cv.rotate(-12)
        rrect(cv, -45, -80, 45, 80, 16, (30, 30, 36)); rrect(cv, -36, -68, 36, 68, 10, GREEN, None); oval(cv, 0, -10, 16, 16, (255, 255, 255), None)
        cv.restore(); oval(cv, hx, hy, 36, 30, sk)
    return hx, hy

# ---------------- side-view walkers ----------------
class Walker:
    STYLES = [
        dict(skin=SKIN2, hair=HAIR2, hstyle='long', top=(252, 196, 52), bottom=(52, 80, 150), shoe=(250, 250, 250)),   # main customer
        dict(skin=SKIN3, hair=HAIR1, hstyle='curly', top=(226, 84, 70), bottom=(40, 40, 46), shoe=(60, 40, 30), glasses=True),
        dict(skin=SKIN1, hair=HAIR3, hstyle='short', top=(70, 130, 210), bottom=(60, 64, 72), shoe=(250, 250, 250)),
        dict(skin=SKIN4, hair=HAIR1, hstyle='bun', top=(150, 90, 170), bottom=(236, 230, 214), shoe=(180, 60, 80)),
        dict(skin=SKIN1, hair=HAIR4, hstyle='short', top=(250, 250, 246), bottom=(220, 214, 200), shoe=(90, 70, 50), beard=True),
        dict(skin=SKIN3, hair=HAIR1, hstyle='short', top=(64, 160, 120), bottom=(40, 50, 70), shoe=(250, 250, 250)),
    ]
    def __init__(s, k): s.st = Walker.STYLES[k % len(Walker.STYLES)]; s.k = k
    def draw(s, cv, x, y, scale=1.0, face_dir=1, phase=0.0, moving=1.0, t=0.0, cup=False, alpha=1.0, wave=0.0, look=0.0):
        st = s.st
        if alpha < 0.999: cv.saveLayer(skia.Rect(x-400, y-900, x+400, y+100), skia.Paint(Alphaf=clamp(alpha)))
        cv.save(); cv.translate(x, y); cv.scale(face_dir*scale, scale)
        sw = math.sin(phase)*moving; bob = abs(math.cos(phase))*10*moving
        hip = (0, -330+bob*0.6); sh = (8, -560+bob*0.6)
        def leg(sign, front):
            a = sign*sw*28; ka = max(0, -sign*math.sin(phase+0.6))*40*moving
            a1 = math.radians(90-a); kx, ky = hip[0]+math.cos(a1)*170, hip[1]+math.sin(a1)*170
            a2 = math.radians(90-a+ka); fx, fy = kx+math.cos(a2)*160, ky+math.sin(a2)*160
            col = st['bottom'] if front else shade(st['bottom'], 0.85)
            limb(cv, [hip, (kx, ky), (fx, fy)], 56, col)
            shape(cv, path(['M', (fx-26, fy-18), 'L', (fx+38, fy-14), 'Q', (fx+62, fy-6), (fx+58, fy+12), 'L', (fx-30, fy+12), 'Z']), st['shoe'] if front else shade(st['shoe'], 0.85), INK, 4)
        def armf(sign, front):
            a = -sign*sw*32
            a1 = math.radians(90+a); ex, ey = sh[0]+math.cos(a1)*130, sh[1]+math.sin(a1)*130
            a2 = math.radians(90+a+25+(sign*sw*10)); hx, hy = ex+math.cos(a2)*120, ey+math.sin(a2)*120
            if wave and front: a1 = math.radians(-60); ex, ey = sh[0]+math.cos(a1)*130, sh[1]+math.sin(a1)*130; a2 = math.radians(-100+math.sin(t*14)*20); hx, hy = ex+math.cos(a2)*120, ey+math.sin(a2)*120
            col = st['top'] if front else shade(st['top'], 0.85)
            limb(cv, [(ex, ey), (hx, hy)], 34, st['skin'] if front else shade(st['skin'], 0.88))
            limb(cv, [sh, (ex, ey)], 46, col)
            oval(cv, hx, hy+6, 20, 22, st['skin'] if front else shade(st['skin'], 0.88))
            if cup and front:
                rrect(cv, hx-4, hy-56, hx+52, hy+8, 10, (255, 255, 255)); cv.drawRect(skia.Rect(hx-2, hy-32, hx+50, hy-20), paint(GREEN)); rrect(cv, hx-8, hy-66, hx+56, hy-52, 6, (60, 50, 44))
        leg(-1, False); armf(-1, False)
        # torso
        top = st['top']
        shape(cv, path(['M', (-58, -320+bob*0.6), 'C', (-70, -420), (-66, -540), (-30, -580+bob*0.6), 'L', (52, -580+bob*0.6), 'C', (76, -540), (72, -420), (62, -320+bob*0.6), 'Z']), top)
        rrect(cv, -60, -350+bob*0.6, 64, -300+bob*0.6, 14, st['bottom'])
        leg(1, True)
        # head (profile facing +x)
        hx, hy = 14, -660+bob*0.6; sk = st['skin']
        rrect(cv, -6, -600+bob*0.6, 30, -560+bob*0.6, 8, sk)
        hs = st['hstyle']
        if hs == 'long':
            shape(cv, path(['M', (hx-70, hy-30), 'C', (hx-110, hy+40), (hx-100, hy+130), (hx-60, hy+170), 'L', (hx-10, hy+140), 'C', (hx-30, hy+80), (hx-20, hy+20), (hx, hy-30), 'Z']), st['hair'])
        if hs == 'bun': oval(cv, hx-60, hy-50, 30, 30, st['hair'])
        shape(cv, path(['M', (hx-62, hy-10), 'C', (hx-66, hy-80), (hx+10, hy-96), (hx+50, hy-60), 'C', (hx+66, hy-40), (hx+66, hy-14), (hx+70, hy-2), 'L', (hx+88, hy+20), 'Q', (hx+90, hy+28), (hx+72, hy+30), 'C', (hx+74, hy+50), (hx+66, hy+70), (hx+40, hy+78), 'C', (hx+10, hy+84), (hx-40, hy+70), (hx-62, hy-10), 'Z']), sk)
        oval(cv, hx-14, hy+8, 14, 20, sk)
        # eye + brow + mouth
        oval(cv, hx+46, hy-2, 9, 11, (255, 255, 255), INK, 3); oval(cv, hx+50+look*2, hy-1, 5, 6, (20, 16, 16), None)
        curve(cv, ['M', (hx+34, hy-24), 'Q', (hx+48, hy-30), (hx+60, hy-24)], st['hair'], 7)
        curve(cv, ['M', (hx+50, hy+46), 'Q', (hx+62, hy+52), (hx+70, hy+44)], INK, 4)
        oval(cv, hx+40, hy+26, 12, 7, (240, 130, 120), None, 0, 100)
        if st.get('glasses'): oval(cv, hx+48, hy-1, 18, 15, None, INK, 4); line(cv, [(hx+30, hy-4), (hx-10, hy)], INK, 4)
        if st.get('beard'): shape(cv, path(['M', (hx-6, hy+40), 'Q', (hx+20, hy+92), (hx+70, hy+66), 'L', (hx+72, hy+42), 'Q', (hx+40, hy+58), (hx-6, hy+40), 'Z']), shade(st['hair'], 1.1), INK, 3)
        # hair caps
        if hs in ('short', 'bun', 'long'):
            shape(cv, path(['M', (hx-66, hy+10), 'C', (hx-76, hy-90), (hx+30, hy-110), (hx+66, hy-40), 'Q', (hx+30, hy-58), (hx+10, hy-40), 'Q', (hx-20, hy-20), (hx-36, hy+12), 'Z']), st['hair'])
        if hs == 'curly':
            for k in range(9):
                a = math.radians(150+k*22); oval(cv, hx-4+math.cos(a)*60, hy-12+math.sin(a)*58, 26, 26, st['hair'])
        armf(1, True)
        cv.restore()
        if alpha < 0.999: cv.restore()

def walk(path_pts, t):
    """path_pts: [(t, x)] piecewise linear along the pavement. Returns x, dir, moving, phase."""
    if t <= path_pts[0][0]: return path_pts[0][1], 1, 0.0, 0.0
    for (t0, x0), (t1, x1) in zip(path_pts, path_pts[1:]):
        if t0 <= t <= t1:
            p = (t-t0)/max(t1-t0, 1e-6); x = x0+(x1-x0)*p; d = 1 if x1 >= x0 else -1; mv = 1.0 if abs(x1-x0) > 1 else 0.0
            return x, d, mv, t*2*math.pi*1.6
    return path_pts[-1][1], 1, 0.0, 0.0

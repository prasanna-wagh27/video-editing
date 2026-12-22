"""Detailed cartoon humans for the car format (v3): shaped torso, real face (eye whites, iris, highlights,
brows, nose, lips, ears), hair styles, hands with thumbs, knees and elbows, shoes, aprons, glasses.
Origin at the feet, facing +z. ~1.72 m tall."""
import math
import numpy as np
import trimesh
from gl3d import *

def I(m, M, **k):
    d = dict(m=m, M=M); d.update(k); return d

def ell(r, sx, sy, sz, sub=3): return sphere(r, sub).apply_transform(S(sx, sy, sz))
def tube(pts, r, sec=10):
    """Chain of capsules through 3D points (for brows, lips, straps)."""
    parts = []
    for a, b in zip(pts, pts[1:]):
        a = np.array(a, float); b = np.array(b, float); v = b-a; L = np.linalg.norm(v)
        c = trimesh.creation.capsule(height=max(L, 1e-4), radius=r, count=[sec, sec])  # along z
        z = np.array([0, 0, 1.0]); ax = np.cross(z, v/L); s = np.linalg.norm(ax)
        R = np.eye(4)
        if s > 1e-6: R = trimesh.transformations.rotation_matrix(math.atan2(s, z @ (v/L)), ax/s)
        c.apply_transform(R); c.apply_translation((a+b)/2); parts.append(c)
    return trimesh.util.concatenate(parts)
def revolve_y(profile, sec=40):
    m = trimesh.creation.revolve(np.array(profile, float), sections=sec)
    return m.apply_transform(Rx(-math.pi/2))

def shade(c, k): return tuple(int(max(0, min(255, v*k))) for v in c)

class Human:
    def __init__(s, R, skin=(224, 172, 132), hair=(40, 28, 22), style='short', shirt=(230, 90, 60), pants=(44, 58, 92),
                 shoes=(240, 240, 240), apron=None, glasses=False, beard=False, collar=None, female=False):
        lip = shade(skin, 0.72); lip = (lip[0]+30, max(0, lip[1]-10), max(0, lip[2]-5))
        sw = 0.9 if female else 1.0
        # ----- torso (pelvis + chest + neck + collar + apron) -----
        b = Builder()
        prof = [(0, -0.02), (0.15*sw, -0.02), (0.165*sw, 0.06), (0.15*sw, 0.2), (0.165*sw, 0.33), (0.19*sw, 0.44), (0.2*sw, 0.5), (0.16*sw, 0.56), (0.07, 0.6), (0, 0.6)]
        b.add(revolve_y(prof).apply_transform(S(1, 1, 0.62)), shirt, T(0, 0.93, 0), flat=False)
        b.add(ell(0.16*sw, 1, 0.75, 0.7), pants, T(0, 0.93, 0), flat=False)                       # hips
        b.add(cyly(0.155*sw, 0.07, 32).apply_transform(S(1, 1, 0.66)), shade(pants, 0.7), T(0, 0.96, 0), flat=False)  # belt
        b.add(cyly(0.055, 0.09, 20), skin, T(0, 1.565, 0), flat=False)                              # neck
        b.add(torus(0.062, 0.016, 32, 10).apply_transform(Rx(math.pi/2)), collar or shade(shirt, 0.85), T(0, 1.515, 0.0), flat=False)
        for sx in (-1, 1): b.add(ell(0.07, 1, 0.75, 0.85), shirt, T(sx*0.17*sw, 1.43, 0), flat=False)  # shoulders
        if apron:
            b.add(box(0.32, 0.6, 0.02), apron, T(0, 1.07, 0.118))
            b.add(box(0.25, 0.22, 0.02), apron, T(0, 1.37, 0.112))
            for sx in (-1, 1): b.add(tube([(sx*0.11, 1.45, 0.11), (sx*0.06, 1.54, 0.05), (0, 1.6, -0.02)], 0.012), apron)
            b.add(box(0.12, 0.08, 0.012), shade(apron, 0.8), T(0, 1.0, 0.13))                    # pocket
        s.torso = R.mesh(b.array())
        # ----- head -----
        h = Builder(); hc = (0, 0, 0)
        h.add(ell(0.112, 0.92, 1.05, 1.0, 4), skin, flat=False)
        h.add(ell(0.075, 1.0, 0.7, 0.85, 3), skin, T(0, -0.055, 0.02), flat=False)                 # jaw / cheeks
        for sx in (-1, 1):
            h.add(ell(0.028, 0.45, 1, 0.75), skin, T(sx*0.102, -0.005, -0.005), flat=False)        # ears
            ex = sx*0.04
            h.add(ell(0.021, 1, 0.82, 0.55), (250, 250, 250), T(ex, 0.008, 0.094), flat=False)      # eye white
            h.add(sphere(0.0115, 3), (70, 44, 30), T(ex, 0.006, 0.104), flat=False)                 # iris
            h.add(sphere(0.006, 2), (12, 10, 10), T(ex, 0.006, 0.112), flat=False)                  # pupil
            h.add(sphere(0.0032, 2), (255, 255, 255), T(ex+0.004, 0.011, 0.115), flat=False)        # highlight
            h.add(tube([(ex-0.022*sx, 0.038, 0.1), (ex, 0.046, 0.106), (ex+0.022*sx, 0.042, 0.1)], 0.0055), shade(hair, 0.9))  # brow
            h.add(tube([(ex-0.02, 0.019, 0.104), (ex, 0.024, 0.107), (ex+0.02, 0.019, 0.104)], 0.0025), shade(skin, 0.55))     # upper lid line
        h.add(ell(0.017, 0.75, 1.1, 1.0), shade(skin, 0.95), T(0, -0.02, 0.108), flat=False)       # nose
        mouth = [(x, -0.058+(x*x)*14, 0.097+0.002*(1-abs(x)/0.03)) for x in np.linspace(-0.028, 0.028, 7)]
        h.add(tube(mouth, 0.0048), lip)
        if beard: h.add(ell(0.08, 1, 0.55, 0.75), shade(hair, 1.05), T(0, -0.075, 0.03), flat=False)
        if style == 'short':
            h.add(ell(0.119, 0.97, 0.86, 1.0, 4), hair, T(0, 0.028, -0.012), flat=False)
            h.add(ell(0.07, 1.25, 0.45, 0.85), hair, T(0.012, 0.072, 0.045), flat=False)            # quiff
        elif style == 'long':
            h.add(ell(0.12, 0.98, 0.86, 1.02, 4), hair, T(0, 0.035, -0.015), flat=False)
            h.add(capsule(0.1, 0.22, 16).apply_transform(S(1.15, 1, 0.55)), hair, T(0, -0.12, -0.06), flat=False)
            h.add(ell(0.05, 1.7, 0.55, 0.6), hair, T(-0.03, 0.08, 0.07), flat=False)              # fringe
        elif style == 'bun':
            h.add(ell(0.118, 0.97, 0.84, 1.0, 4), hair, T(0, 0.035, -0.016), flat=False)
            h.add(sphere(0.055, 3), hair, T(0, 0.11, -0.08), flat=False)
        elif style == 'curly':
            for k in range(14):
                a = k/14*2*math.pi; h.add(sphere(0.045, 2), hair, T(math.cos(a)*0.085, 0.06+0.03*math.sin(a*2), -0.02+math.sin(a)*0.07), flat=False)
            h.add(ell(0.115, 0.98, 0.82, 1.0), hair, T(0, 0.045, -0.02), flat=False)
        if glasses:
            for sx in (-1, 1): h.add(torus(0.024, 0.004, 24, 8), (30, 30, 34), T(sx*0.04, 0.008, 0.112), flat=False)
            h.add(tube([(-0.016, 0.012, 0.114), (0.016, 0.012, 0.114)], 0.003), (30, 30, 34))
        s.head = R.mesh(h.array())
        # ----- limbs -----
        s.thigh = R.mesh(Builder().add(capsule(0.072, 0.34, 16), pants, T(0, -0.2, 0), flat=False).array())
        sh = Builder().add(capsule(0.062, 0.34, 16), pants, T(0, -0.2, 0), flat=False)
        sh.add(rbox(0.11, 0.08, 0.25, 0.04), shoes, T(0, -0.43, 0.05)).add(box(0.115, 0.022, 0.26), shade(shoes, 0.6), T(0, -0.465, 0.05))
        s.shin = R.mesh(sh.array())
        s.uarm = R.mesh(Builder().add(capsule(0.056, 0.24, 16), shirt, T(0, -0.15, 0), flat=False).array())
        fa = Builder().add(capsule(0.045, 0.2, 16), skin, T(0, -0.12, 0), flat=False)
        fa.add(ell(0.045, 0.75, 1.1, 0.5), skin, T(0, -0.29, 0.005), flat=False)
        fa.add(capsule(0.014, 0.04, 8), skin, chain(T(0, -0.27, 0.03), Rx(0.6)), flat=False)
        s.farm = R.mesh(fa.array())
        s.female = female

    def items(s, x, z, heading, phase=0.0, moving=1.0, y=0.0, scale=1.0, wave=0.0, sit=0.0, look=0.0, arms_cross=0.0, nod=0.0):
        B = chain(T(x, y, z), Ry(heading), S(scale))
        sw = math.sin(phase)*0.55*moving; bob = abs(math.sin(phase))*0.025*moving
        hip = 0.93+bob-0.42*sit; out = []
        tor = chain(B, T(0, hip-0.93, 0))
        out.append(I(s.torso, tor, gloss=0.12))
        out.append(I(s.head, chain(tor, T(0, 1.715, 0.0), Ry(look), Rx(nod), S(1.14)), gloss=0.25))
        for side, k in ((-1, 1), (1, -1)):
            a = sw*k
            knee = (max(0.0, math.sin(phase+(0 if k > 0 else math.pi)))*0.9*moving) + 1.55*sit
            th = chain(tor, T(side*0.09, 0.9, 0), Rx(a-1.5*sit))
            out.append(I(s.thigh, th))
            out.append(I(s.shin, chain(th, T(0, -0.42, 0), Rx(knee))))
            arm = -a*0.8
            ua = chain(tor, T(side*0.215, 1.42, 0), Rz(side*0.1), Rx(arm-0.5*sit-0.9*arms_cross))
            if side == 1 and wave > 0: ua = chain(tor, T(0.215, 1.42, 0), Rz(0.1+wave*2.3), Rx(-0.2*wave))
            out.append(I(s.uarm, ua))
            elbow = -0.25-0.2*moving-0.8*sit-1.5*arms_cross
            if side == 1 and wave > 0: elbow = -0.6*wave+math.sin(wave*20)*0.0
            out.append(I(s.farm, chain(ua, T(0, -0.3, 0), Rx(elbow), Rz(-side*0.6*arms_cross))))
        return out

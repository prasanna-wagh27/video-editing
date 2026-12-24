"""Composites the app recording + captions into the final frames.
usage: render.py <scratch dir> frames|sheet out [t0 t1 | t t t ...]   (edit decisions live in edit.py)"""
import sys, os, json, subprocess, bisect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np
from edit import CLIPS, VIEWS, END, TOTAL
cv2.setNumThreads(1)
S, mode, out = sys.argv[1:4]; FPS = 30; W, H = 1080, 1920
TOP, BOT, CAPY = 130, 1690, 1722
Z0 = 0.932
rd = lambda p: cv2.imread(f'{S}/L/{p}', -1)
pre = lambda im: (im[..., :3].astype(np.float32) * (im[..., 3:] / 255.0).astype(np.float32), (im[..., 3] / 255.0).astype(np.float32))
PH, PA = pre(rd('phone.png')); MA = cv2.resize(rd('mask.png')[..., 0], (726, 1622), interpolation=cv2.INTER_AREA) / np.float32(255)
HEAD = pre(rd('head.png')); ENDL = [pre(rd(f'end{i}.png')) for i in range(5)]
BG = np.empty((H, W, 3), np.float32); BG[:] = (229, 235, 236)
yy = np.arange(H, dtype=np.float32)
FADE = (np.clip((yy - TOP + 20) / 22, 0, 1) * np.clip((BOT + 22 - yy) / 34, 0, 1))[:, None, None]
CAPS = json.load(open(f'{S}/caps.json'))   # [{a, b, words:[{w, t}]}] seconds
CA = [c['a'] for c in CAPS]
ease = lambda x: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(min(1, max(0, x)))
cap_in = cv2.VideoCapture(f'{S}/screen.mp4'); N = int(cap_in.get(7)); pos = [-1, None]
def src(i):
    i = int(min(N - 1, max(0, i)))
    if pos[0] != i:
        if pos[0] + 1 != i: cap_in.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, f = cap_in.read(); assert ok, i
        pos[0], pos[1] = i, f
    return pos[1]
CT = [c[0] for c in CLIPS]
def st(k, t): c = CLIPS[k]; return min(c[1] + (t - c[0]) * (c[3] if len(c) > 3 else 1), c[2])
def screen(t):
    k = max(0, bisect.bisect_right(CT, t + 1e-6) - 1); D = 0.2
    f = src(round(st(k, t) * FPS)); x = (t - CT[k]) / D
    if k and x < 1 and abs(st(k - 1, CT[k]) - CLIPS[k][1]) > 0.1:   # soft cut between two places in the recording
        f = f.copy(); g = src(round(st(k - 1, CT[k]) * FPS)); f = cv2.addWeighted(f, ease(x), g, 1 - ease(x), 0)
    return f
VT = [v[0] for v in VIEWS]
def view(t):   # -> scale, screen-y shown at the centre of the phone area
    def fix(v):
        z, y = (v[1], v[2]) if len(v) > 2 else (Z0, 811)
        half = (BOT - TOP - 14) / 2 / z
        return z, (811 if 829 <= half else min(max(y, -18 + half), 1640 - half))
    k = max(0, bisect.bisect_right(VT, t) - 1); a = fix(VIEWS[k])
    if k == 0: return a
    p = fix(VIEWS[k - 1]); e = ease((t - VT[k]) / 0.9)
    z = p[0] * (a[0] / p[0]) ** e
    return z, p[1] + (a[1] - p[1]) * e
cache = {}
def phone(z, y):
    key = (round(z, 5), round(y, 2))
    if cache.get('k') != key:
        cx, cy = W / 2, (TOP + BOT) / 2; M = lambda s, ox, oy: np.float32([[s, 0, cx + ox], [0, s, cy + oy]])
        m = M(z / 1.5, -441 * z, -(y + 78) * z)
        fl = dict(dsize=(W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR)
        rgb = cv2.warpAffine(PH, m, (W, H), flags=cv2.INTER_LINEAR); al = cv2.warpAffine(PA, m, (W, H), flags=cv2.INTER_LINEAR)
        ms = M(z, -363 * z, -y * z); ma = cv2.warpAffine(MA, ms, (W, H), flags=cv2.INTER_LINEAR)[..., None]
        cache.update(k=key, base=BG * (1 - al[..., None]) + rgb, ms=ms, ma=ma)
    return cache
capc = {}
def caption(t):
    i = bisect.bisect_right(CA, t) - 1
    if i < 0 or t >= CAPS[i]['b']: return None
    k = sum(w['t'] <= t + 0.03 for w in CAPS[i]['words']) - 1; k = max(k, 0)
    if capc.get('k') != (i, k): capc.update(k=(i, k), im=pre(rd(f'cap/{i}_{k}.png')))
    return capc['im']
def over(o, im, y, op=1.0):
    h = im[0].shape[0]; o[y:y + h] = o[y:y + h] * (1 - im[1][..., None] * op) + im[0] * op
def frame(t):
    e = ease((t - END[0]) / 0.6)
    if e < 1:
        c = phone(*view(t)); s = cv2.warpAffine(screen(t), c['ms'], (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        o = c['base'] * (1 - c['ma']) + s * c['ma']; o = BG + (o - BG) * FADE * (1 - e)
    else: o = BG.copy()
    over(o, HEAD, 0, 1 - e)
    for im, ti in zip(ENDL, END):
        op = ease((t - ti - 0.15) / 0.45)
        if op > 0: over(o, im, 0, op)
    c = caption(t)
    if c is not None: over(o, c, CAPY)
    return np.clip(o + 0.5, 0, 255).astype(np.uint8)
if mode == 'frames':
    a, b = int(sys.argv[4]), int(sys.argv[5])
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-threads', '1', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
    for f in range(a, b): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); sys.exit(p.wait())
ts = [float(x) for x in sys.argv[4:]]; tiles = []
for t in ts:
    im = frame(t); im = im if mode == 'full' else cv2.resize(im, (300, 533), interpolation=cv2.INTER_AREA)
    if mode != 'full': cv2.putText(im, f'{t:.1f}', (6, 50), 0, 0.6, (0, 0, 220), 2)
    tiles.append(im)
n = 8 if mode != 'full' else len(tiles)
while len(tiles) % n: tiles.append(np.full_like(tiles[0], 255))
cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i + n]) for i in range(0, len(tiles), n)]))

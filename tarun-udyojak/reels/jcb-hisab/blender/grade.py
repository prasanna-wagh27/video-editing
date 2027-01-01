"""EXR (every 2nd frame) -> full 30 fps graded 1080x1920 clip.
In-between frames are rebuilt from Cycles' exact motion vectors (forward splat from both neighbours, depth-weighted), or taken from render_extra.sh where motion is too fast for that, then bloom, AgX, rain, upscale, sharpen, grain.
usage: python3 grade.py <shot> <exr_dir> <out.mp4> | python3 grade.py <shot> <exr_dir> test <out.png> <local_frame>"""
import sys, os, glob, math, subprocess, numpy as np, cv2, OpenImageIO as oiio, PyOpenColorIO as ocio
cv2.setNumThreads(2)
CUTS = dict(s01=(0,3.28), s02=(3.28,6.15), s03=(6.15,10.24), s04=(10.24,15.25), s05=(15.25,18.16), s06=(18.16,20.78), s07=(20.78,23.66), s08=(23.66,26.03), s09=(26.03,31.1), s10=(31.1,34.58), s11=(34.58,37.2), s12=(37.2,40.78), s13=(40.78,45.14), s14=(45.14,48.66), s15=(48.66,52.67), s16=(52.67,55.02), s17=(55.02,58.4), s18=(58.4,61.04), s19=(61.04,67.7))
EXPO = dict(s14=.25, s15=.45, s12=.25, s18=.35, s19=.2, s17=.05); RAIN = {'s14': 1.0, 's15': .9}; TW, TH = 1080, 1920
VIG = .20; LOOK, SAT, PRE = 'AgX - Medium High Contrast', 1.10, 1.0
if os.environ.get('SHOTS'):   # other reels: json with cuts / expo / rain
    import json; _s = json.load(open(os.environ['SHOTS'])); CUTS = {k: tuple(v) for k, v in _s['cuts'].items()}; EXPO = _s.get('expo', {}); RAIN = _s.get('rain', {}); VIG = _s.get('vig', .20); LOOK = _s.get('look', LOOK); SAT = _s.get('sat', SAT); PRE = _s.get('pre', PRE)   # vignette strength, film look, saturation after and before the film curve
def read(p):
    i = oiio.ImageInput.open(p); d = {}
    k = 0
    while i.seek_subimage(k, 0):
        s = i.spec(); n = s.channelnames[0].split('.')[1]
        if n in ('Combined', 'Vector', 'Depth'): d[n] = i.read_image(k, 0, 0, s.nchannels, oiio.FLOAT).reshape(s.height, s.width, s.nchannels)
        k += 1
    i.close(); return d['Combined'][..., :3], d['Vector'], d['Depth'][..., 0]
def cam_flow(v, z):
    """motion of the static world: camera rotation terms + parallax terms / depth, fitted robustly to the static pixels"""
    sky = (v[..., 0] == 0) & (v[..., 1] == 0); H, W = z.shape; y, x = np.mgrid[0:H, 0:W].astype(np.float64); x = (x-W/2)/H; y = (y-H/2)/H; rot = np.stack([np.ones_like(x), x, y, x*x, x*y, y*y], -1); ys, xs = np.nonzero(~sky & (z < 4000))
    if len(ys) < 3000: return np.zeros_like(v), sky
    k = slice(None, None, max(1, len(ys)//12000)); ys, xs = ys[k], xs[k]; A = np.concatenate([rot[ys, xs], rot[ys, xs][:, :3]/z[ys, xs][:, None]], 1); V = v[ys, xs].astype(np.float64); w = np.ones(len(ys))
    for _ in range(12): C = np.linalg.lstsq(A*w[:, None], V*w[:, None], rcond=1e-6)[0]; e = np.linalg.norm(A@C-V, axis=1); w = 1/(1+(e/max(.05, np.median(e)*1.5))**2)
    return (rot@C[:6]+(rot[..., :3]@C[6:])*np.where(sky, 0, 1/z)[..., None]).astype(np.float32), sky
CAM = None; ROT = None      # exact camera rotation per frame (cam.json next to the EXRs); ROT = frame pair of the picture being warped
def sky_flow(v, z):
    """Cycles writes a zero vector for sky: give it the camera's rotation"""
    if CAM and ROT:      # known exactly, not guessed from the ground (moving water misled the guess)
        H, W = z.shape; f = CAM['f']*H; i, j = ROT; M = np.array(CAM['R'][j-1]).T @ np.array(CAM['R'][i-1]); y, x = np.mgrid[0:H, 0:W].astype(np.float64); d = np.stack([(x+.5-W/2)/f, -(y+.5-H/2)/f, -np.ones_like(x)], -1) @ M.T; sky = (v[..., 0] == 0) & (v[..., 1] == 0)
        m = np.stack([-d[..., 0]/d[..., 2]*f+W/2-.5-x, d[..., 1]/d[..., 2]*f+H/2-.5-y], -1).astype(np.float32); v = v.copy(); v[sky] = m[sky]; return v
    m, sky = cam_flow(v, z); v = v.copy(); v[sky] = m[sky]; return v
def near(v, z):
    """vectors on anti-aliased edges are a mix of two surfaces: replace them (and the depth) with the nearest clean foreground pixel in 5x5"""
    H, W = z.shape; k3 = np.ones((3, 3), np.uint8); v = sky_flow(v, z)
    k7 = np.ones((7, 7), np.uint8); st = sum(cv2.dilate(v[..., q], k7)-cv2.erode(v[..., q], k7) for q in (0, 1)) < .8; z = np.where(st, cv2.erode(z, k7), z).astype(np.float32)   # depth is dithered behind glass
    g = np.maximum(cv2.dilate(v[..., 0], k3)-cv2.erode(v[..., 0], k3), cv2.dilate(v[..., 1], k3)-cv2.erode(v[..., 1], k3)); bad = g > .6
    # smooth but fast deformation also has a gradient; only treat it as an edge when it is a step
    bad &= g > 3*cv2.blur(np.minimum(g, 4), (15, 15))*.5
    zg = np.where(bad, 1e9, z).astype(np.float32); zo = np.full_like(z, 1e9); vo = v.copy(); r = 2; zp = np.pad(zg, r, constant_values=1e9); vp = np.pad(v, ((r, r), (r, r), (0, 0)), mode='edge')
    for dy in range(-r, r+1):
        for dx in range(-r, r+1):
            zz = zp[r+dy:r+dy+H, r+dx:r+dx+W]; m = bad & (zz < zo*.995); zo[m] = zz[m]; vo[m] = vp[r+dy:r+dy+H, r+dx:r+dx+W][m]
    return vo, np.where(bad & (zo < 1e8), zo, z).astype(np.float32)
def flow_mid(v, z):
    """push vectors (neighbour -> middle frame) onto the middle frame with a z-buffer; returns flow, depth, coverage"""
    H, W = z.shape; y, x = np.mgrid[0:H, 0:W].astype(np.float32); X = x+v[..., 0]; Y = y+v[..., 1]; zb = np.full(H*W, 1e9, np.float32); L = []
    for dx in (0, 1):
        for dy in (0, 1):
            xi = np.floor(X).astype(np.int32)+dx; yi = np.floor(Y).astype(np.int32)+dy; w = (1-np.abs(X-xi))*(1-np.abs(Y-yi)); ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H) & (w > .08); L.append((yi[ok]*W+xi[ok], z[ok], v[ok], w[ok]))
    for q, zz, vv, w in L: np.minimum.at(zb, q, zz)
    wa = np.zeros(H*W); fx = np.zeros(H*W); fy = np.zeros(H*W)
    for q, zz, vv, w in L: k = zz <= zb[q]*1.012+.004; q = q[k]; w = w[k]; wa += np.bincount(q, w, H*W); fx += np.bincount(q, w*vv[k, 0], H*W); fy += np.bincount(q, w*vv[k, 1], H*W)
    c = wa > .05; f = np.stack([fx, fy], -1)/np.maximum(wa, 1e-9)[:, None]; return f.reshape(H, W, 2).astype(np.float32), zb.reshape(H, W), c.reshape(H, W)
SG = [-1, 1, 1, -1]   # sign convention of the Vector pass, measured on s05
def mid(A, B, k=None):
    """frame halfway between A and B. Vector pass: xy = offset from previous position, zw = offset to next (pixels, y up)"""
    H, W = A[2].shape; y, x = np.mgrid[0:H, 0:W].astype(np.float32); R = []
    global ROT; kf = k
    for F_, sx, sy, k in ((A, SG[0], SG[1], 2), (B, SG[2], SG[3], 0)):
        ROT = (kf-1 if k == 2 else kf+1, kf) if kf else None
        c = np.clip(F_[0], 0, 30); c = (c/(1+c)).astype(np.float32); v = np.stack([sx*F_[1][..., k], sy*F_[1][..., k+1]], -1).astype(np.float32); v, z = near(v, np.minimum(F_[2], 5000).astype(np.float32)); R.append([c, *flow_mid(v, z), cv2.erode(z, np.ones((5, 5)))])
    (ca, fa, za, oa, na), (cb, fb, zb, ob, nb) = R
    # a hole in one warp is background uncovered or covered by motion: take the flow of the other side there
    fA = np.where(oa[..., None], fa, np.where(ob[..., None], -fb, 0)); fB = np.where(ob[..., None], fb, np.where(oa[..., None], -fa, 0))
    m5 = lambda f: np.dstack([cv2.medianBlur(np.ascontiguousarray(f[..., q]).astype(np.float32), 5) for q in (0, 1)]); fA, fB = m5(fA), m5(fB)   # vectors seen through glass are noisy
    S_ = lambda c, f: cv2.remap(c, x-f[..., 0], y-f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    a, b = S_(ca, fA), S_(cb, fB); wA = oa.astype(np.float32); wB = ob.astype(np.float32)
    both = oa & ob; far = np.maximum(za, zb) > np.minimum(za, zb)*1.02+.01; wA[both & far & (za > zb)] = 0; wB[both & far & (zb > za)] = 0
    # same surface but different content (counters, moving shadows): averaging would show both, so take the later frame
    dif = cv2.GaussianBlur(np.abs(a-b).max(-1), (0, 0), 1.5); chg = cv2.dilate((dif > .07).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0; wA[chg & both & ~far] = 0
    # background samples that land on the soft fringe of a nearer object would leave a ghost outline: use the other frame there
    N_ = lambda z, f: cv2.remap(z, x-f[..., 0], y-f[..., 1], cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
    wA[N_(na, fA) < np.where(oa, za, zb)*.98-.01] *= .02; wB[N_(nb, fB) < np.where(ob, zb, za)*.98-.01] *= .02
    wA = cv2.GaussianBlur(wA, (0, 0), .5)+1e-3; wB = cv2.GaussianBlur(wB, (0, 0), .5)+1e-3
    o = np.clip((a*wA[..., None]+b*wB[..., None])/(wA+wB)[..., None], 0, .97)
    # re-soften silhouettes that move against their background (the z-buffered edge is hard)
    k3 = np.ones((3, 3), np.uint8); fm = np.where((oa & (~ob | (za <= zb)))[..., None], fA, -fB); g = sum(cv2.dilate(fm[..., q], k3)-cv2.erode(fm[..., q], k3) for q in (0, 1)); e = cv2.GaussianBlur((g > .8).astype(np.float32), (0, 0), .8)[..., None]; e = np.minimum(1, e*1.3)
    o = o*(1-e)+cv2.GaussianBlur(cv2.medianBlur(o, 3), (0, 0), .75)*e
    return o/(1-o)
def _cfg():
    """Blender's colour config, wherever pip put bpy"""
    import importlib.util; d = importlib.util.find_spec('bpy').origin
    while d != '/':
        d = os.path.dirname(d); h = glob.glob(d+'/datafiles/colormanagement/config.ocio')+glob.glob(d+'/[0-9]*/datafiles/colormanagement/config.ocio')
        if h: return h[0]
cfg = ocio.Config.CreateFromFile(_cfg())
def view(look='AgX - Medium High Contrast'):
    dv = ocio.DisplayViewTransform(src='Linear Rec.709', display='sRGB', view='AgX'); p = ocio.LegacyViewingPipeline(); p.setDisplayViewTransform(dv); p.setLooksOverrideEnabled(True); p.setLooksOverride(look); return p.getProcessor(cfg).getDefaultCPUProcessor()
CPU = view(LOOK)
R = np.random.default_rng(1); GR = [cv2.GaussianBlur(R.normal(0, 1, (TH, TW)).astype(np.float32), (0, 0), .7) for _ in range(6)]
yy, xx = np.mgrid[0:TH, 0:TW].astype(np.float32); VG = (1-VIG*np.clip((((xx/TW-.5)*1.25)**2+((yy/TH-.5)*1.05)**2)*2.1-.12, 0, 1))[..., None]
DROPS = np.random.default_rng(4).uniform(0, 1, (1500, 4))
def rain(im, f, amt):
    """three depth layers of falling streaks, drawn at output size, slightly slanted"""
    L = np.zeros((TH, TW), np.uint8)
    for k, (n, ln, sp, th, al) in enumerate(((900, 34, 62, 1, 62), (420, 74, 104, 1, 92), (90, 150, 176, 2, 78))):
        for d in DROPS[k*300:k*300+n]:
            y = (d[1]*(TH+400)+f*sp*(.85+.3*d[2])) % (TH+400)-200; x = (d[0]*(TW+300)-150-y*.09) % (TW+300)-150; cv2.line(L, (int(x), int(y)), (int(x-ln*.09), int(y+ln)), int(al*(.5+.5*d[3])), th, cv2.LINE_AA)
    a = cv2.GaussianBlur(L, (0, 0), .8).astype(np.float32)[..., None]/255*amt; im = im*(1-a*.75)+np.array([.80, .86, .92], np.float32)*a*.75
    fog = np.clip((yy/TH-.18)*1.1, 0, 1)*np.clip(1.05-yy/TH, 0, 1)*.16*amt; return im*(1-fog[..., None])+np.array([.56, .62, .67], np.float32)*fog[..., None]
def finish(c, shot, f):
    c = np.maximum(c, 0)*2**(.12+EXPO.get(shot, 0)); h, w = c.shape[:2]
    s = cv2.resize(np.clip(c-1.1, 0, 12), (w//2, h//2), interpolation=cv2.INTER_AREA); b = sum(cv2.GaussianBlur(s, (0, 0), g)*k for g, k in ((3, .10), (10, .06), (30, .035))); c = c+cv2.resize(b, (w, h), interpolation=cv2.INTER_LINEAR)
    if PRE != 1: y_ = c@np.array([.2126, .7152, .0722], np.float32); c = np.maximum(y_[..., None]+(c-y_[..., None])*PRE, 0)
    o = np.ascontiguousarray(c, np.float32); CPU.applyRGB(o); o = cv2.resize(np.clip(o, 0, 1), (TW, TH), interpolation=cv2.INTER_LANCZOS4)
    o = o+(o-cv2.GaussianBlur(o, (0, 0), 1.6))*.55; o = o+(o-cv2.GaussianBlur(o, (0, 0), 14))*.10
    l = o.mean(-1, keepdims=True); o = l+(o-l)*SAT
    if shot in RAIN: o = rain(o, f, RAIN[shot])
    o = o*VG+GR[f % 6][..., None]*.011*(1.1-np.clip(l, 0, 1)); return (np.clip(o, 0, 1)*255+.5).astype(np.uint8)
def main():
    shot, d, out = sys.argv[1:4]; a, b = CUTS[shot]; n = round(b*30)-round(a*30); P = lambda k: f'{d}/{shot}_{k:04d}.exr'
    
    global CAM
    if os.path.exists(f'{d}/cam.json'): import json; CAM = json.load(open(f'{d}/cam.json'))
    if out == 'test':
        i = int(sys.argv[5]); k = 1+i; im = read(P(k))[0] if i % 2 == 0 or os.path.exists(P(k)) else mid(read(P(k-1)), read(P(k+1)), k); cv2.imwrite(sys.argv[4], finish(im, shot, i)[..., ::-1]); return
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{TW}x{TH}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '9', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE); cur = None; cache = {}
    def get(k):
        if k not in cache:
            for q in [q for q in cache if q < k-2]: del cache[q]
            cache[k] = read(P(k))
        return cache[k]
    for i in range(n):
        k = 1+i; im = get(k)[0] if i % 2 == 0 or os.path.exists(P(k)) else mid(get(k-1), get(k+1), k); ff.stdin.write(finish(im, shot, i).tobytes())
    ff.stdin.close(); ff.wait(); print(shot, n, 'frames ->', out)
if __name__ == '__main__': main()

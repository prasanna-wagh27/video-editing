"""grade for this reel: same pipeline as jcb-hisab/blender/grade.py, with a richer and more contrasty finish. usage as there"""
import os, sys, cv2, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('SHOTS', H+'/shots.json'); sys.path.insert(0, H+'/../../../../tarun-udyojak/reels/jcb-hisab/blender')
H_ = H
import grade as G, OpenImageIO as oiio
_rain = G.rain; LEAD = {'s28': 36}
G.rain = lambda im, f, amt: _rain(im, f, amt*min(1, max(0, (f-LEAD.get('cur', 0))/12)))
def _f(c, shot, f):
    """grade.finish for frames that are already 1080x1920: same bloom and AgX, less sharpening"""
    c = np.maximum(c, 0)*2**(.12+G.EXPO.get(shot, 0)); h, w = c.shape[:2]; s = cv2.resize(np.clip(c-1.1, 0, 12), (w//2, h//2), interpolation=cv2.INTER_AREA); k = h/1280; b = sum(cv2.GaussianBlur(s, (0, 0), g*k)*q for g, q in ((3, .10), (10, .06), (30, .035))); c = c+cv2.resize(b, (w, h), interpolation=cv2.INTER_LINEAR)
    o = np.ascontiguousarray(c, np.float32); G.CPU.applyRGB(o); o = np.clip(o, 0, 1); o = o if (w, h) == (G.TW, G.TH) else cv2.resize(o, (G.TW, G.TH), interpolation=cv2.INTER_LANCZOS4); o = o+(o-cv2.GaussianBlur(o, (0, 0), 1.3))*.38; o = o+(o-cv2.GaussianBlur(o, (0, 0), 14))*.10; l = o.mean(-1, keepdims=True); o = l+(o-l)*1.10
    o = o*G.VG+G.GR[f % 6][..., None]*.008*(1.1-np.clip(l, 0, 1)); return (np.clip(o, 0, 1)*255+.5).astype(np.uint8)
def rd(p):
    i = oiio.ImageInput.open(p); s = i.spec(); a = i.read_image(0, 0, 0, 3, oiio.FLOAT).reshape(s.height, s.width, 3); i.close(); return a
def finish(c, shot, f):
    LEAD['cur'] = LEAD.get(shot, 0) if shot != 'cur' else 0
    o = _f(c, shot, f).astype(np.float32)/255; l = (o*[.3,.6,.1]).sum(-1, keepdims=True).astype(np.float32); o = l+(o-l)*1.15                       # colour
    k = .42; o = np.clip(o, 0, 1); o = o*(1-k)+k*(o*o*(3-2*o)); o = o*np.array([1.012, 1.0, .985], np.float32); return (np.clip(o, 0, 1)*255+.5).astype(np.uint8)
def lum(c): return (c/(1+c)).mean(-1).astype(np.float32)
def despeck(c):
    """remove single hot or black pixels left by the denoiser (glints on the steel)"""
    c = np.ascontiguousarray(c, np.float32); l = lum(c); m = cv2.medianBlur(l, 5); d = l-m; flat = cv2.blur(np.abs(m-cv2.blur(m, (9, 9))), (9, 9)) < .008+.02*m; hot = (d > .005+.045*m) & flat; few = cv2.boxFilter(hot.astype(np.float32), -1, (5, 5), normalize=False) <= 9; k = cv2.dilate((hot & few).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    g = np.dstack([cv2.medianBlur(c[..., q], 5) for q in range(3)]); return np.where(k[..., None], g, c)
_read = G.read
def read(p): c, v, z = _read(p); return despeck(c), v, z
G.read = read; _mid = G.mid
import json, re
_CM = {}; _SKY = []
def sky_rot(shot, k0, k1, H, W):
    """pixel offset of the sky from frame k0 to frame k1, exact from the camera rotation (cams.py); the sky is infinitely far, so only rotation counts"""
    if shot not in _CM: _CM[shot] = json.load(open(H_+f'/cams/{shot}.json'))
    a, b = _CM[shot][k0-1], _CM[shot][k1-1]; M = lambda r: np.array([[r[3]/r[4]*H, 0, W/2-.5], [0, -r[3]/r[4]*H, H/2-.5], [0, 0, 1]])@np.diag([1, 1, -1.])@np.array(r[:3]).T
    assert a[6] == 'VERTICAL'; Q = M(b)@np.linalg.inv(M(a)); y, x = np.mgrid[0:H, 0:W].astype(np.float64); p = np.stack([x, y, np.ones_like(x)], -1)@Q.T; return np.stack([p[..., 0]/p[..., 2]-x, p[..., 1]/p[..., 2]-y], -1).astype(np.float32)
_sf = G.sky_flow
def sky_flow(v, z):
    if not _SKY: return _sf(v, z)
    f = _SKY.pop(0); sky = (v[..., 0] == 0) & (v[..., 1] == 0) & (z > 4000); v = v.copy(); v[sky] = f[sky]; return v
G.sky_flow = sky_flow
CLOSE = {'s24'}
def calm(F_):
    """close-ups with a blurred background: one smooth camera flow, so blurred rims are not torn; things that really move keep their own vectors"""
    c, v, z = F_; v = np.ascontiguousarray(v, np.float32); s = np.dstack([cv2.GaussianBlur(cv2.medianBlur(np.ascontiguousarray(v[..., q]), 5), (0, 0), 12) for q in range(v.shape[2])]); m = np.abs(cv2.blur(v, (5, 5))-s).max(-1) > 3.0; m = cv2.dilate(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((17, 17), np.uint8)), np.ones((9, 9), np.uint8)) > 0
    return c, np.where(m[..., None], v, s), np.where(m, .5, 1.0).astype(np.float32)
def mid(A, B):
    """in-between frame; dots that exist in neither neighbour (blurred edges) are replaced by the local median"""
    if sys.argv[1] in CLOSE: A, B = calm(A), calm(B)
    o = np.ascontiguousarray(_mid(A, B), np.float32); f = lambda c: cv2.absdiff(lum(c), cv2.medianBlur(lum(np.ascontiguousarray(c, np.float32)), 5)); K = np.ones((9, 9), np.uint8); ref = np.maximum(cv2.dilate(f(A[0]), K), cv2.dilate(f(B[0]), K)); bad = f(o) > ref*1.0+.006; bad = cv2.dilate(bad.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    g = np.dstack([cv2.medianBlur(o[..., q], 5) for q in range(3)]); return np.where(bad[..., None], g, o)
G.mid = mid
G.finish = finish
SOFT = .43     # measured at 1080x1920: real frames are a little crisper than the calculated in-between ones: same softness, no shimmer
def main():
    import subprocess; shot, d, out = sys.argv[1:4]; a, b = G.CUTS[shot]; n = round(b*30)-round(a*30); P = lambda k: f'{d}/{shot}_{k:04d}.exr'; real = lambda k: os.path.exists(P(k)); allr = all(real(k) for k in range(1, n+1)); C_ = {}
    def get(k):
        if k not in C_:
            for q in [q for q in C_ if q < k-2]: del C_[q]
            C_[k] = G.read(P(k))
        return C_[k]
    def frame(i):
        k = 1+i
        if not real(k): h, w = get(k-1)[2].shape; _SKY[:] = [sky_rot(shot, k-1, k, h, w), sky_rot(shot, k+1, k, h, w)]
        im = get(k)[0] if real(k) else G.mid(get(k-1), get(k+1))
        if real(k) and not allr: im = cv2.GaussianBlur(np.ascontiguousarray(np.minimum(im, 30), np.float32), (0, 0), SOFT)
        return finish(im, shot, i)
    if out == 'test': cv2.imwrite(sys.argv[4], frame(int(sys.argv[5]))[..., ::-1]); return
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '11', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(n): ff.stdin.write(frame(i).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; print(shot, n, 'frames ->', out)
if __name__ == '__main__': main()

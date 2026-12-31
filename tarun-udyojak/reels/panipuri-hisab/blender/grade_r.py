"""grade for this reel: same pipeline as jcb-hisab/blender/grade.py, with a richer and more contrasty finish. usage as there"""
import os, sys, cv2, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('SHOTS', H+'/shots.json'); sys.path.insert(0, H+'/../../jcb-hisab/blender')
import grade as G, OpenImageIO as oiio
_rain = G.rain; LEAD = {'s28': 36}
G.rain = lambda im, f, amt: _rain(im, f, amt*min(1, max(0, (f-LEAD.get('cur', 0))/12)))
_f = G.finish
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
CLOSE = set('s03 s04 s05 s06 s07 s08 s10 s15 s16 s17 s18 s19 s24 s26 s29 s30 s31 s32 s33 s34 s39'.split())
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
if __name__ == '__main__': G.main()

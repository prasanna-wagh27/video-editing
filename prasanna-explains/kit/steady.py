"""repairs in-between frames of graded clips: python3 kit/steady.py <work> <shots...>   clips/ -> fixed/
Even frames are rendered, odd ones are calculated by grade.py. grade.py can guess the sky's movement wrongly, so clouds jump
every second frame. Here the sky's movement is measured on the picture; where both rendered neighbours, moved half way, agree with each other but the
odd frame does not, it takes their average. Things in front of the sky stay untouched. Odd frames that were rendered after all (scenes.py <shot> render <work>/exr/<shot> 720 1280 4 <first> <last> 2, first even) are graded and put in.
Needs SHOTS=<reel>/blender/shots.json. Leave out shots whose frames are all rendered (FAST in scenes.py)."""
import cv2, numpy as np, subprocess as sp, sys, os
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tarun-udyojak/reels/jcb-hisab/blender')); import grade as G
cv2.setNumThreads(1); W = sys.argv[1]; ramp = lambda v, a, b: np.clip((v-a)/(b-a), 0, 1)
def sky(a, b):
    """similarity transform of the sky (half size) from a to b, from faint features in the upper part of the frame"""
    n = int(a.shape[0]*.5); p = cv2.goodFeaturesToTrack(a[:n], 500, .004, 9, blockSize=9); M = np.float64([[1, 0, 0], [0, 1, 0]])
    if p is None or len(p) < 12: return M
    r, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(31, 31), maxLevel=3); k = st[:, 0] > 0
    if k.sum() < 12: return M
    T, _ = cv2.estimateAffinePartial2D(p[k], r[k], method=cv2.RANSAC, ransacReprojThreshold=.4); return M if T is None else T
def fix(s):
    c = cv2.VideoCapture(f'{W}/clips/{s}.mp4'); w, h = int(c.get(3)), int(c.get(4)); o = f'{W}/fixed/{s}.mp4';
    p = sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','30','-i','-','-c:v','libx264','-crf','9','-preset','veryfast','-threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',o], stdin=sp.PIPE)
    sw, sh = w//2, h//2; sm = lambda i: cv2.resize(i, (sw, sh), interpolation=cv2.INTER_AREA); cl = cv2.createCLAHE(4, (6, 10)); g8 = lambda i: cl.apply(cv2.GaussianBlur(cv2.cvtColor(i, 6), (0, 0), 1.2)); HZ = 1-ramp(np.arange(sh)/sh, .52, .60)[:, None].astype(np.float32); big = lambda i: cv2.resize(i, (w, h), interpolation=cv2.INTER_LINEAR); B = lambda d: cv2.blur(np.abs(d).max(-1), (9, 9)); st = []
    ok, a = c.read(); p.stdin.write(a.tobytes())
    i = -1
    while 1:
        ok, m = c.read(); i += 2
        if not ok: break
        ok, b = c.read(); e = f'{W}/exr/{s}/{s}_{i+1:04d}.exr'
        if ok and os.path.exists(e): p.stdin.write(G.finish(G.read(e)[0], s, i)[..., ::-1].tobytes()); p.stdin.write(b.tobytes()); a = b; continue
        if not ok: p.stdin.write(m.tobytes()); break
        A_ = sky(g8(sm(a)), g8(sm(b))); h2 = A_[:, 2]*.5*2; L = np.eye(2)+(A_[:, :2]-np.eye(2))/2; fwd = np.hstack([L, h2[:, None]]).astype(np.float32); inv = cv2.invertAffineTransform(np.vstack([A_[:, :2].T, A_[:, 2]*2]).T); Z = np.vstack([fwd, [0, 0, 1]]) @ np.vstack([inv, [0, 0, 1]])
        w_ = lambda i, M: cv2.warpAffine(i, M[:2].astype(np.float64), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); wa, wb = w_(a, fwd), w_(b, Z); q = cv2.addWeighted(wa, .5, wb, .5, 0)
        n = lambda i: cv2.GaussianBlur(sm(i).astype(np.float32), (0, 0), 1.5); na, nb, nq, nm = n(wa), n(wb), n(q), n(m); ag = 1-ramp(B(na-nb), 3, 7); ob = (np.minimum(na, nb)[..., 0]-nm[..., 0] > 28).astype(np.float32); ob = cv2.GaussianBlur(cv2.dilate(ob, np.ones((21, 21))), (0, 0), 3); k = ramp(B(nm-nq), 1.2, 3)*ag; k = cv2.GaussianBlur(cv2.dilate(k.astype(np.float32), np.ones((13, 13)))*ag, (0, 0), 3)*(1-ob)*HZ; k = big(k.astype(np.float32))[..., None]; st.append(float(k.mean()))
        p.stdin.write(np.clip(m*(1-k)+q*k+.5, 0, 255).astype(np.uint8).tobytes()); p.stdin.write(b.tobytes()); a = b
    p.stdin.close(); p.wait(); return s, np.mean(st or [0]), np.max(st or [0])
if __name__ == '__main__':
    os.makedirs(f'{W}/fixed', exist_ok=True)
    with ProcessPoolExecutor(4) as P:
        for r in P.map(fix, sys.argv[2:]): print('%s changed area mean %.0f%% max %.0f%%' % (r[0], r[1]*100, r[2]*100), flush=True)

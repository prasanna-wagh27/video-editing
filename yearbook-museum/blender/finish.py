"""EXR (every 2nd frame) -> smooth 30 fps clip: rebuilt in-between frames, distance haze, soft bloom, natural colour, 1080x1920. finish.py <shot> <exr dir> <out.mp4>"""
import sys, os, json, subprocess, numpy as np, cv2
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))+p for p in ('/..', '/../../tarun-udyojak/reels/jcb-hisab/blender')]
import shots, grade as G, PyOpenColorIO as ocio
shot, d, out = sys.argv[1:4]; a, b = shots.cuts()[shot]; n = round(b*30)-round(a*30); info = json.load(open(f"{os.environ['YB']}/info/{shot}.json")); TW, TH = 1080, 1920
dv = ocio.DisplayViewTransform(src='Linear Rec.709', display='sRGB', view='Khronos PBR Neutral'); CPU = G.view() if shot[:2] == 'w_' else G.cfg.getProcessor(dv).getDefaultCPUProcessor(); EXP = 2**.25 if shot[:2] == 'w_' else 1.0; lin = lambda h: np.array([(lambda c: c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2], 16)/255) for i in (1, 3, 5)], np.float32)
R = np.random.default_rng(1); GR = [cv2.GaussianBlur(R.normal(0, 1, (TH, TW)).astype(np.float32), (0, 0), .7) for _ in range(6)]; yy, xx = np.mgrid[0:TH, 0:TW].astype(np.float32); VG = (1-.13*np.clip((((xx/TW-.5)*1.25)**2+((yy/TH-.5)*1.05)**2)*2.1-.12, 0, 1))[..., None]
def rd(k):
    c, v, z = G.read(f'{d}/{shot}_{k:04d}.exr'); c = c.copy()
    if info.get('fog'):
        col, z0, L, mx = info['fog']; f = mx*(1-np.exp(-np.clip(z-z0, 0, None)/L)); f = np.where(z > 5e4, 0, f); H = len(z); 
        sky = (z > 5e4).astype(np.float32); g = np.linspace(-.2, 1, H)[:, None]; f = np.where(sky > 0, 0, f); c = c*(1-f[..., None])+lin(col)*f[..., None]
    return c, v, z
def fin(c, f):
    c = np.maximum(c, 0)*EXP; h, w = c.shape[:2]; s = cv2.resize(np.clip(c-.95, 0, 10), (w//2, h//2), interpolation=cv2.INTER_AREA); bl = sum(cv2.GaussianBlur(s, (0, 0), g)*k for g, k in ((3, .10), (9, .07), (28, .04))); c = c+cv2.resize(bl, (w, h)); o = np.ascontiguousarray(c, np.float32); CPU.applyRGB(o); o = cv2.resize(np.clip(o, 0, 1), (TW, TH), interpolation=cv2.INTER_LANCZOS4)
    o = o+(o-cv2.GaussianBlur(o, (0, 0), 1.6))*.35; o = o*VG+GR[f % 6][..., None]*.012; return (np.clip(o, 0, 1)*255+.5).astype(np.uint8)
if out.endswith('.png'): cv2.imwrite(out, fin(rd(int(sys.argv[4]))[0] if int(sys.argv[4]) % 2 else G.mid(rd(int(sys.argv[4])-1), rd(int(sys.argv[4])+1)), 0)[..., ::-1]); sys.exit()
ff = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{TW}x{TH}','-r','30','-i','-','-c:v','libx264','-crf','10','-preset','fast','-pix_fmt','yuv420p',out], stdin=subprocess.PIPE); C = {}
def get(k):
    if k not in C: [C.pop(q) for q in list(C) if q < k-2]; C[k] = rd(k)
    return C[k]
for i in range(n+10): k = i+1; ff.stdin.write(fin(get(k)[0] if k % 2 else G.mid(get(k-1), get(k+1)), i).tobytes())   # 10 spare frames for the dissolve into the next shot
ff.stdin.close(); ff.wait(); print(shot, n, 'ok')

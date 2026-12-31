"""every rendered frame (EXR) -> graded 1080x1920 clip: shared finish from jcb-hisab/blender/grade.py plus richer, brighter colour for this reel.
usage: SHOTS=shots.json python3 grade_full.py <shot> <exr_dir> <out.mp4> [frame out.png]"""
import sys, os, subprocess, numpy as np, OpenImageIO as oiio
H = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('SHOTS', H+'/shots.json'); A = sys.argv[1:]; sys.path.insert(0, H+'/../../jcb-hisab/blender'); import grade as G
shot, d, out = A[:3]; a, b = G.CUTS.get(shot, (0, 3)); n = round(b*30)-round(a*30); G.EXPO = {shot: dict(s11=.30, s36=.45).get(shot, .16)}
def read(k): i = oiio.ImageInput.open(f'{d}/{shot}_{k:04d}.exr'); s = i.spec(); x = i.read_image(0, 0, 0, 3, oiio.FLOAT).reshape(s.height, s.width, 3); i.close(); return x
def finish(x, k):
    l = x @ np.array([.2126,.7152,.0722], np.float32); x = np.maximum(l[..., None]+(x-l[..., None])*1.22, 0)            # colour before the film curve, so sunlit paint stays yellow
    o = G.finish((x*.84).astype(np.float32), shot, k).astype(np.float32)/255; M = o.max(-1, keepdims=True); m = o.min(-1, keepdims=True); st = lambda e0, e1, v: (lambda t: t*t*(3-2*t))(np.clip((v-e0)/(e1-e0), 0, 1))
    w = st(.62, .90, M)*st(.10, .32, M-m)*(o[..., :1] >= o[..., 2:3]+.05); h = np.clip((o[..., 1:2]-o[..., 2:3])/(M-m+1e-4), 0, 1); o = M-(M-o)*(1+.50*w)                    # the film curve turns sunlit yellow into peach and red into salmon: give the paint its colour back
    o[..., 1:2] += .15*w*np.clip(1-abs(h-.55)/.45, 0, 1); o = np.clip(o, 0, 1); return ((o**.90)*255+.5).astype(np.uint8)
if len(A) > 3: import cv2; cv2.imwrite(out, finish(read(int(A[3])), 0)[..., ::-1]); sys.exit()
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{G.TW}x{G.TH}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '10', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for i in range(n): ff.stdin.write(finish(read(i+1), i).tobytes())
ff.stdin.close(); ff.wait(); print(shot, n, 'frames ->', out)

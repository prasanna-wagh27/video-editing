"""every rendered frame (EXR) -> graded 1080x1920 clip. Brighter and more saturated than the older reels' look, light vignette.
usage: SHOTS=shots.json python3 grade_full.py <shot> <exr_dir> <out.mp4> [frame out.png]"""
import sys, os, subprocess, numpy as np, cv2, OpenImageIO as oiio
H = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('SHOTS', H+'/shots.json'); sys.path.append(H+'/../../jcb-hisab/blender'); import grade as G
LK = os.environ.get('LOOK', 'AgX - High Contrast'); CPU = G.view(LK); SAT = 1.20; EX = {}
VG = (1-.10*np.clip((((G.xx/G.TW-.5)*1.25)**2+((G.yy/G.TH-.5)*1.05)**2)*2.1-.15, 0, 1))[..., None]
def rd(p): i = oiio.ImageInput.open(p); s = i.spec(); x = i.read_image(0, 0, 0, 3, oiio.FLOAT).reshape(s.height, s.width, 3); i.close(); return x
def look(c, shot, f):
    c = np.maximum(c, 0)*2**(.42+EX.get(shot, 0)); h, w = c.shape[:2]; s = cv2.resize(np.clip(c-1.3, 0, 12), (w//2, h//2), interpolation=cv2.INTER_AREA); b = sum(cv2.GaussianBlur(s, (0, 0), g*w/720)*k for g, k in ((3, .10), (10, .07), (32, .045))); c = c+cv2.resize(b, (w, h), interpolation=cv2.INTER_LINEAR)
    o = np.ascontiguousarray(c, np.float32); CPU.applyRGB(o); o = cv2.resize(np.clip(o, 0, 1), (G.TW, G.TH), interpolation=cv2.INTER_LANCZOS4); o = o+(o-cv2.GaussianBlur(o, (0, 0), 1.5))*.60; o = o+(o-cv2.GaussianBlur(o, (0, 0), 16))*.10; l = o.mean(-1, keepdims=True); o = l+(o-l)*SAT
    o = np.clip((o-.030)/.970, 0, 1); o = o+(o*o*(3-2*o)-o)*.22; o = o*VG+G.GR[f % 6][..., None]*.007*(1.1-np.clip(l, 0, 1)); return (np.clip(o, 0, 1)*255+.5).astype(np.uint8)
if __name__ == '__main__':
    A = sys.argv[1:]; shot, d, out = A[:3]; a, b = G.CUTS[shot]; n = round(b*30)-round(a*30); P = lambda k: f'{d}/{shot}_{k:04d}.exr'
    if len(A) > 3: cv2.imwrite(out, look(rd(P(int(A[3]))), shot, 0)[..., ::-1]); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{G.TW}x{G.TH}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '10', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(n): ff.stdin.write(look(rd(P(i+1)), shot, i).tobytes())
    ff.stdin.close(); ff.wait(); print(shot, n, 'frames ->', out)

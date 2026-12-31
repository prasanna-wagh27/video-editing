"""every rendered frame (EXR) -> graded 1080x1920 clip: the shared look from jcb-hisab/blender/grade.py without its motion-vector in-betweens, plus a small exposure lift for phones.
usage: SHOTS=shots.json python3 grade_full.py <shot> <exr_dir> <out.mp4> [frame out.png]"""
import sys, os, subprocess, numpy as np, OpenImageIO as oiio
H = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('SHOTS', H+'/shots.json'); A = sys.argv[1:]; sys.path.insert(0, H+'/../../jcb-hisab/blender'); import grade as G
shot, d, out = A[:3]; a, b = G.CUTS[shot]; n = round(b*30)-round(a*30); G.EXPO = {shot: dict(s02=.18, s04=.2, s10=.15, s11=.12, s12=.15, s13=.18, s14=.15, s16=.2, s18=.2, s27=.2, s33=.2, s36=.05, s37=.05, s40=.12, s42=.2).get(shot, .30)}
def read(k): i = oiio.ImageInput.open(f'{d}/{shot}_{k:04d}.exr'); s = i.spec(); x = i.read_image(0, 0, 0, 3, oiio.FLOAT).reshape(s.height, s.width, 3); i.close(); return x
if len(A) > 3: import cv2; cv2.imwrite(out, G.finish(read(int(A[3])), shot, 0)[..., ::-1]); sys.exit()
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{G.TW}x{G.TH}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '10', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for i in range(n): ff.stdin.write(G.finish(read(i+1), shot, i).tobytes())
ff.stdin.close(); ff.wait(); print(shot, n, 'frames ->', out)

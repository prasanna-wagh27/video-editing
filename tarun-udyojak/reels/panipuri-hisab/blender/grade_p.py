"""EXR frames -> graded 1080x1920 clip: bright, saturated look of godva's grade_full.
usage: python3 grade_p.py <shot> <exr_dir> <out.mp4> | ... test <out.png> <frame index>"""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); os.environ['SHOTS'] = H+'/shots.json'; sys.path.append(H+'/../../godva-amruttulya/blender')
import subprocess, cv2; import grade_full as GF; from grade_full import rd, G; import numpy as np, PyOpenColorIO as ocio
VW = os.environ.get('VW', 'Khronos PBR Neutral'); EXP = float(os.environ.get('EXP', '-.15')); SAT = float(os.environ.get('SAT', '1.12')); EX = G.EXPO
CPU = ocio.DisplayViewTransform(src='Linear Rec.709', display='sRGB', view=VW); CPU = G.cfg.getProcessor(CPU).getDefaultCPUProcessor()
def look(c, shot, f):
    """hue-true tone curve (Khronos Neutral keeps bright colours saturated; AgX turned them pastel), bloom, sharpen, S-curve"""
    c = np.nan_to_num(np.clip(c, 0, 200))*2**(EXP+EX.get(shot, 0)); h, w = c.shape[:2]; s = cv2.resize(np.clip(c-1.2, 0, 8), (w//2, h//2), interpolation=cv2.INTER_AREA); b = sum(cv2.GaussianBlur(s, (0, 0), g*w/720)*k for g, k in ((3, .12), (10, .08), (32, .05))); c = c+cv2.resize(b, (w, h), interpolation=cv2.INTER_LINEAR)
    o = np.ascontiguousarray(c, np.float32); CPU.applyRGB(o); o = cv2.resize(np.clip(o, 0, 1), (G.TW, G.TH), interpolation=cv2.INTER_LANCZOS4); o = o+(o-cv2.GaussianBlur(o, (0, 0), 1.5))*.55; o = o+(o-cv2.GaussianBlur(o, (0, 0), 16))*.10
    o = np.clip(o, 0, 1); o = o+(o*o*(3-2*o)-o)*.35; l = (o@np.array([.3, .59, .11], np.float32))[..., None]; o = l+(o-l)*SAT
    if shot in G.RAIN: A_, f0 = G.RAIN[shot]; f > f0 and (o := G.rain(np.clip(o, 0, 1), f, A_*min(1, (f-f0)/8)).astype(np.float32)) is None
    o = o*GF.VG+G.GR[f % 6][..., None]*.006*(1.1-np.clip(l, 0, 1)); return (np.clip(o, 0, 1)*255+.5).astype(np.uint8)
if __name__ == '__main__':
    A = sys.argv[1:]; shot, d, out = A[:3]; a, b = G.CUTS[shot]; n = round(b*30)-round(a*30); P = lambda k: f'{d}/{shot}_{k:04d}.exr'
    fr = lambda i: rd(P(i+1))
    if out == 'test': i = int(A[4]); cv2.imwrite(A[3], look(fr(i), shot, i)[..., ::-1]); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{G.TW}x{G.TH}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '10', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(n): ff.stdin.write(look(fr(i), shot, i).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; print(shot, n, 'frames ->', out)

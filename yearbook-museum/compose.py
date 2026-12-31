"""clips -> one film: dissolves with a gentle zoom, place names, then the song. compose.py <out.mp4> [height]"""
import sys, os, subprocess, numpy as np, cv2
import shots; from PIL import Image, ImageDraw, ImageFont
Y = os.environ['YB']; out = sys.argv[1]; W, H = 1080, 1920; C = shots._cuts(); N = [n for n, _ in shots.L]; F0 = {n: round(C[n][0]*30) for n in N}; TOT = round(shots.END*30); HERE = os.path.dirname(os.path.abspath(__file__))
TXT = {'w_garden': ('February', None), 'w_snow': ('Manali', 'Himachal'), 'w_golden': ('Golden Temple', 'Amritsar'), 'w_temple': ('Ganpatipule', None), 'w_kayak': ('Konkan', None), 'w_wheel': ('Random moments', 'the best ones')}
def label(a, b):
    im = Image.new('L', (W, 420), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(HERE+'/fonts/GreatVibes.ttf', 150); d.text((W/2, 170), a, 255, f, anchor='mm')
    if b: d.text((W/2, 312), b, 255, ImageFont.truetype(HERE+'/fonts/Cormorant-600.ttf', 70), anchor='mm')
    a = np.asarray(im, np.float32)/255; return a, np.clip(cv2.GaussianBlur(a, (0, 0), 16)*1.3, 0, .55)
LB = {k: label(*v) for k, v in TXT.items()}
class Clip:
    def __init__(s, n): s.c = cv2.VideoCapture(f'{Y}/clips3d/{n}.mp4'); s.i = -1; s.f = None
    def at(s, k):
        while s.i < k:
            ok, f = s.c.read()
            if not ok: s.i = k; break
            s.f = f; s.i += 1
        return s.f.astype(np.float32)
def zoom(f, k):
    if abs(k-1) < 1e-3: return f
    M = np.float32([[k, 0, W/2*(1-k)], [0, k, H/2*(1-k)]]); return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
e = lambda x: x*x*(3-2*x); ff = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-movflags','+faststart',out], stdin=subprocess.PIPE)
prev = None
for j, n in enumerate(N):
    if not os.path.exists(f'{Y}/clips3d/{n}.mp4'): raise SystemExit('missing '+n)
    c = Clip(n); L = (F0[N[j+1]] if j+1 < len(N) else TOT)-F0[n]; into = j and N[j-1][:2] == 'p_'; D = 9 if into else 8 if j and (N[j-1], n) in (('doors','glide'),('w_wheel','w_daisies'),('w_kayak','w_dance')) else 4 if j else 0
    for i in range(L):
        f = c.at(i)
        if i < D:
            t = e((i+1)/(D+1)); p = prev[0].at(prev[1]+i)
            if into: p = zoom(p, 1+.28*t); f = zoom(f, 1+.14*(1-t)); g = 14*np.sin(np.pi*t)
            else: g = 0
            f = p*(1-t)+f*t+g
        if n in LB:
            a, s = LB[n]; q = i/30; v = float(e(np.clip((q-.25)/.5, 0, 1))*e(np.clip((L/30-q-.05)/.35, 0, 1))); y = 1290; R = f[y:y+420]; snow = n == 'w_snow'; R = R*(1-s[..., None]*v*(.9 if snow else .8))+(230*s[..., None]*v*.9 if snow else 0); f[y:y+420] = R*(1-a[..., None]*v)+np.array([84, 42, 20] if snow else [214, 240, 255], np.float32)*a[..., None]*v   # dark letters on snow
        k = F0[n]+i; b = min(1, (k+1)/12)*min(1, (TOT-k)/24); ff.stdin.write((np.clip(f*b, 0, 255)+.5).clip(0, 255).astype(np.uint8).tobytes())
    prev = (c, L)
ff.stdin.close(); ff.wait(); print('frames', TOT)

"""stills + subtitle overlay on one sheet. usage: checksheet.py <stills dir> <out.jpg> <fracs> <cols> shots..."""
import sys, os, json, subprocess, glob, cv2, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); S, out, fr, n = sys.argv[1], sys.argv[2], [float(x[1:]) for x in sys.argv[3].split(',')], int(sys.argv[4]); C = json.load(open(H+'/shots.json'))['cuts']; J = [(s, i, C[s][0]+(C[s][1]-C[s][0])*f) for s in sys.argv[5:] for i, f in enumerate(fr)]
od = S+'/ov'; subprocess.run(['node', H+'/../overlay/render.cjs', od, 'test', ','.join('%.3f' % t for _, _, t in J)], check=True); L = []
for s, i, t in J:
    im = cv2.imread(f'{S}/{s}_{i}.png'); im = np.zeros((640,360,3), np.uint8) if im is None else cv2.resize(im, (360,640), interpolation=cv2.INTER_CUBIC); v = cv2.resize(cv2.imread(f'{od}/f_{int(float('%.3f' % t)*30+.5):05d}.png', -1), (360,640), interpolation=cv2.INTER_AREA).astype(float); k = v[..., 3:]/255; im = (im*(1-k)+v[..., :3]*k).astype(np.uint8); cv2.putText(im, f'{s}.{i}', (6,632), 0, .6, (0,255,255), 2); L.append(im)
while len(L) % n: L.append(L[0]*0)
cv2.imwrite(out, np.vstack([np.hstack(L[i:i+n]) for i in range(0, len(L), n)]))

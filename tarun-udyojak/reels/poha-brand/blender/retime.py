"""stretch finished clips to a new cut list without re-rendering: optical-flow in-betweens, nearest real frame wherever the flow is not trustworthy.
usage: python3 retime.py <shot> <old_shots.json> <in_clips> <out_clips> [frames]   (new cuts: shots.json next to this file)"""
import sys, os, json, subprocess, numpy as np, cv2
cv2.setNumThreads(1); s, old, I, O = sys.argv[1:5]; H = os.path.dirname(os.path.abspath(__file__)); W_, H_ = 1080, 1920; os.makedirs(O, exist_ok=True)
nf = lambda c: round(c[1]*30)-round(c[0]*30); n0 = nf(json.load(open(old))['cuts'][s]); n1 = nf(json.load(open(H+'/shots.json'))['cuts'][s])
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{I}/{s}.mp4', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True).stdout; V = np.frombuffer(raw, np.uint8).reshape(-1, H_, W_, 3); assert len(V) == n0, (len(V), n0)
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); y, x = np.mgrid[0:H_, 0:W_].astype(np.float32); g = lambda f: cv2.cvtColor(cv2.resize(f, (W_//2, H_//2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); up = lambda f: cv2.resize(f, (W_, H_))*2
R = lambda a, fx, fy: cv2.remap(a, fx, fy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def between(A, B, u):
    a, b = g(A), g(B); f = up(dis.calc(a, b, None)); r = up(dis.calc(b, a, None))
    P, Q = R(A, x-u*f[..., 0], y-u*f[..., 1]).astype(np.float32), R(B, x-(1-u)*r[..., 0], y-(1-u)*r[..., 1]).astype(np.float32)
    rb = cv2.remap(r, x+f[..., 0], y+f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); e = np.linalg.norm(f+rb, axis=-1) > 1.5+.08*np.linalg.norm(f, axis=-1); d = np.abs(P-Q).max(-1) > 34
    m = cv2.dilate((e & d).astype(np.uint8), np.ones((15, 15), np.uint8)); bad = m.mean(); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 5)[..., None]
    if bad > .10: return (A if u < .5 else B), bad          # too much of the picture moves too fast: show a real frame
    N = (A if u < .5 else B).astype(np.float32); o = (P*(1-u)+Q*u)*(1-m)+N*m; return np.clip(o+.5, 0, 255).astype(np.uint8), bad
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W_}x{H_}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-threads', '1', '-crf', '10', '-preset', 'fast', '-pix_fmt', 'yuv420p', f'{O}/_{s}.mp4'], stdin=subprocess.PIPE); real = 0
for i in range(n1):
    p = min(i*(n0-1)/(n1-1), n0-1); k = int(p); u = p-k
    if u < .06 or k+1 >= n0: o = V[k]
    elif u > .94: o = V[k+1]
    else: o, b = between(V[k], V[k+1], u); real += b > .10
    ff.stdin.write(o.tobytes())
ff.stdin.close(); ff.wait(); os.replace(f'{O}/_{s}.mp4', f'{O}/{s}.mp4'); print(s, n0, '->', n1, 'real frames shown for fast motion:', real, flush=True)

"""VO + ElevenLabs beds/music (audio/*.mp3) + synthesized hits (scripts/sfx_mix.py LIB) -> public/mix.wav. usage (from outgrid-reels/): python3 reels/olakhiche-kaam/sound.py"""
import sys, os, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D+'/../../scripts'); import sfx_mix as X
SR = 48000; N = round(57.6*SR); db = lambda g: 10**(g/20)
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: np.sqrt(np.mean(x**2))+1e-9
vo = np.zeros((N, 2)); v = load(D+'/public/vo.mp3', 1); vo[:len(v)] = v[:N]; ref = rms(v[np.abs(v) > .02])
def hp(x, f): return signal.sosfiltfilt(signal.butter(2, f, 'high', fs=SR, output='sos'), x, axis=0)
def lp(x, f): return signal.sosfiltfilt(signal.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0)
bed = np.zeros((N, 2)); hit = np.zeros((N, 2))
def put(x, a, b, g, off=0, fi=.15, fo=.25):
    """bed segment a..b at g dB relative to the speech level"""
    n = int((b-a)*SR); y = x[int(off*SR):int(off*SR)+n].copy(); n = len(y); y *= ref/rms(y)*db(g); e = np.minimum(1, np.arange(n)/(fi*SR))*np.minimum(1, (n-np.arange(n))/(fo*SR)); i = int(a*SR); y = y[:N-i]; bed[i:i+len(y)] += y*e[:len(y), None]
A = {k: load(f'{D}/audio/{k}.mp3') for k in ('music',)}
def site(d, seed=0):
    """building-site bed: soft wind + distant hammer taps (synthesized)"""
    r = np.random.default_rng(seed); n = int(d*SR); w = lp(r.normal(0, 1, n), 420); w /= np.abs(w).max(); t = 0.2; x = w*.35
    while t < d-.3:
        for k in range(int(r.integers(2, 5))):
            i = int((t+k*.42)*SR); q = np.arange(int(.12*SR))/SR; h = (np.sin(2*PI*r.uniform(1500, 1750)*q)*np.exp(-q/.018)+.5*r.normal(0, 1, len(q))*np.exp(-q/.006))*r.uniform(.4, .8)
            if i+len(h) < n: x[i:i+len(h)] += h
        t += r.uniform(1.8, 2.8)
    x = lp(x, 3800); return np.stack([x, np.roll(x, 300)*.85], 1)
PI = np.pi; put(site(8.6, 1), 14.87, 23.3, -21); put(hp(site(3, 2)*0+lp(np.random.default_rng(5).normal(0, 1, (3*SR, 2)), 300), 60), 36.4, 39.4, -30)
k_ = .22; bed = np.where(np.abs(bed) > k_*.6, np.sign(bed)*(k_*.6+k_*.4*np.tanh((np.abs(bed)-k_*.6)/(k_*.4))), bed)   # tame the popper / box-drop peaks
# music: level ridden so that the whole piece sits evenly, ~19 dB under the voice, 3 dB lower while words are spoken
def onset(x):
    e = np.abs(x.mean(1)); h = 480; e = e[:len(e)//h*h].reshape(-1, h).mean(1); return np.maximum(0, np.diff(np.log(e+1e-4)))
M = A['music']; cut = 42.60; off = len(M)/SR-57.6; best = max(np.arange(-.6, .6, .01), key=lambda d: float(np.dot(onset(M[int((cut-4)*SR):int((cut+4)*SR)]), onset(M[int((cut-4+off+d)*SR):int((cut-4+off+d)*SR)+int((cut+4)*SR)-int((cut-4)*SR)]))))
print('music splice shift', round(best, 2)); b = M[int((cut-.2+off+best)*SR):]; m = np.zeros((N, 2)); q = int((cut-.2)*SR); f = int(.4*SR); u = np.linspace(0, 1, f)[:, None]; m[:q+f] = M[:q+f]; m[q:q+f] *= np.cos(u*PI/2); b[:f] *= np.sin(u*PI/2); b = b[:N-q]; m[q:q+len(b)] += b   # verse, then the last section from the lesson on, beat aligned
m = np.pad(m, ((0, N-len(m)), (0, 0))); e = signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)); e = np.sqrt(np.maximum(e, 1e-8)); m = m*(np.clip(.05/e, .3, 3.0))[:, None]; m *= ref/rms(m)*db(-18)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); duck = 1-.32*np.clip(sp/(ref*.45), 0, 1); m *= duck[:, None]; m *= np.minimum(1, (N-np.arange(N))/(1.6*SR))[:, None]
C = [(1.23,'pop',-10),(2.36,'whoosh',-7),(4.60,'swish',-7),(4.80,'swish',-7),(5.00,'swish',-7),(5.44,'boom',-7),(5.90,'whoosh',-8),(7.99,'pop',-9),(9.45,'swish',-7),(11.02,'thud',-9),(11.35,'pop_lo',-8),(12.08,'swish',-7),(14.09,'tick',-6),(14.35,'tick',-9),(14.87,'whoosh',-8),(17.25,'swish',-7),(17.95,'pop',-10),(20.97,'whoosh',-8),(22.62,'thud',-4),(22.85,'thud',-5),(23.20,'swish',-7),(24.73,'boom',-9),(25.62,'swish',-7),(26.10,'swish',-8),(26.35,'tick',-6),(27.83,'swish',-8),(29.20,'pop_lo',-9),(30.65,'swish',-7),(32.24,'whoosh',-9),(34.85,'swish',-7),(35.44,'error',-10),(36.45,'boom',-9),(38.20,'whoosh',-7),(38.72,'thud',-1),(38.90,'thud',-8),(39.45,'swish',-7),(39.88,'thud',-2),(39.98,'tick',0),(40.48,'swish',-7),(42.0,'glass',-3),(42.0,'thud',-6),(42.58,'whoosh',-7),(45.07,'swish',-7),(46.58,'pop',-6),(47.40,'pop',-6),(48.84,'pop_hi',-6),(49.45,'thud',-8),(49.61,'thud',-8),(50.38,'whoosh',-8),(50.66,'pop',-8),(51.62,'swish',-8),(52.1,'swish',-8),(52.77,'stamp',0),(53.60,'whoosh',-7),(54.45,'sparkle',-10),(55.5,'ding',-13)]
C += [(15.25+i*.34, 'thud', -7) for i in range(3)] + [(21.50+i*.10, 'thud', -6) for i in range(4)] + [(23.72+i*.21, 'thud', -5) for i in range(6)] + [(29.10+i*.17, 'thud', -8) for i in range(3)]
def glass():
    r = np.random.default_rng(9); y = np.zeros(int(.9*SR)); q = np.arange(len(y))/SR; y += r.normal(0, 1, len(y))*np.exp(-q/.03)*.8
    for k in range(26):
        t = abs(r.normal(0, .12)); i = int(t*SR); f_ = r.uniform(2800, 7800); z = np.arange(len(y)-i)/SR; y[i:] += np.sin(2*np.pi*f_*z)*np.exp(-z/r.uniform(.02, .12))*r.uniform(.1, .4)
    return X.norm(signal.sosfilt(signal.butter(2, 1200, 'high', fs=SR, output='sos'), y), .8)
X.LIB['glass'] = glass
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
for t, n, g in C:
    x = X.LIB[n](); i = int(t*SR); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)), 1), 'dB rms, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

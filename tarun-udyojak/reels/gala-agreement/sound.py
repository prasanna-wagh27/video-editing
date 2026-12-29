"""VO + beds/music already in the repo from earlier reels + synthesized effects -> public/mix.wav (nothing new was generated for this reel).
usage (from a brand folder: outgrid/ or tarun-udyojak/): python3 reels/gala-agreement/sound.py"""
import sys, os, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); RL = D+'/..'; sys.path.insert(0, D+'/../../scripts'); import sfx_mix as X
SR = 48000; N = round(62.6*SR); db = lambda g: 10**(g/20); rg = np.random.default_rng(11)
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: np.sqrt(np.mean(x**2))+1e-9
vo = np.zeros((N, 2)); v = load(D+'/public/vo.mp3', 1); vo[:len(v)] = v[:N]; ref = rms(v[np.abs(v) > .02])
def flt(x, f, k): return signal.sosfiltfilt(signal.butter(2, f, k, fs=SR, output='sos'), x, axis=0)
bed = np.zeros((N, 2)); hit = np.zeros((N, 2))
def put(x, a, b, g, off=0, fi=.15, fo=.25):
    """bed segment a..b at g dB relative to the speech level"""
    n = int((b-a)*SR); y = x[int(off*SR):int(off*SR)+n].copy(); n = len(y); y *= ref/rms(y)*db(g); e = np.minimum(1, np.arange(n)/(fi*SR))*np.minimum(1, (n-np.arange(n))/(fo*SR)); i = int(a*SR); y = y[:N-i]; bed[i:i+len(y)] += y*e[:len(y), None]
# ---- synthesized: water, neon, pen, paper
def plunk():
    n = int(.42*SR); t = np.arange(n)/SR; f0 = rg.uniform(210, 330); y = np.sin(2*np.pi*np.cumsum(f0*(1+1.5*np.clip(t-.03, 0, .16)/.16))/SR)*np.exp(-t/.075)*np.clip(t/.012, 0, 1); s = flt(rg.normal(size=n), [900, 5200], 'band')*np.exp(-t/.055)*np.clip(t/.004, 0, 1); b = np.zeros(n)
    for _ in range(4): i = int(rg.uniform(.10, .32)*SR); m = min(n-i, int(.05*SR)); q = np.arange(m)/SR; b[i:i+m] += .30*np.sin(2*np.pi*rg.uniform(600, 1300)*q*(1+4*q))*np.exp(-q/.012)
    return X.norm(y*.9+s*1.1+b, .7)
def buzz(d=.30):
    n = int(d*SR); t = np.arange(n)/SR; y = signal.square(2*np.pi*100*t)*.5+signal.sawtooth(2*np.pi*200*t)*.4; y = flt(y, [300, 4200], 'band'); g = np.ones(n); [g.__setitem__(slice(int(a*SR), int(b*SR)), .05) for a, b in ((.05, .08), (.11, .16))]; return X.norm(y*g*np.minimum(1, (n-np.arange(n))/(.10*SR)), .4)
def scribble(d):
    n = int(d*SR); t = np.arange(n)/SR; y = flt(rg.normal(size=n), [2200, 7500], 'band'); k = np.interp(t, np.linspace(0, d, int(d*22)+2), rg.uniform(.15, 1, int(d*22)+2)); return X.norm(y*k*np.minimum(1, np.minimum(t, d-t)/.02), .4)
def crumple(d=.5):
    n = int(d*SR); y = np.zeros(n)
    for _ in range(70): i = int(rg.beta(1.6, 2.2)*(n-900)); m = int(rg.uniform(200, 900)); y[i:i+m] += rg.normal(size=m)*np.exp(-np.arange(m)/(m*.25))*rg.uniform(.2, 1)
    return X.norm(flt(y, [900, 8000], 'band'), .6)
LIB = dict(X.LIB, plunk=plunk, buzz=buzz, crumple=crumple); 
A = {k: load(f'{RL}/{p}') for k, p in dict(cafe='boring-business/audio/cafe.mp3', tempo='boring-business/audio/tempo.mp3', cheer='boring-business/audio/cheer.mp3', clap='jcb-hisab/audio/clap.mp3', music='bhau-kamavar/audio/music.mp3').items()}
cf = flt(A['cafe'], 90, 'high'); put(cf, 16.0, 18.2, -29, 1); put(cf, 25.98, 31.46, -17, 4); put(flt(A['cafe'], 700, 'low'), 42.58, 43.54, -24, 14, .05, .05); put(cf, 43.54, 48.45, -20, 11); put(flt(A['cafe'], 700, 'low'), 59.2, 62.2, -28, 2, .4, 1.2)
put(flt(A['tempo'], 60, 'high'), 8.4, 10.5, -17, 1.2, .5, .4); put(flt(A['tempo'], 500, 'low'), 37.6, 40.15, -25, 5, .3, .3)
put(A['cheer'], 46.75, 48.45, -19, 0, .02, .4); put(A['clap'], 46.2, 48.45, -20, .2, .2, .3)
k_ = .22; bed = np.where(np.abs(bed) > k_*.6, np.sign(bed)*(k_*.6+k_*.4*np.tanh((np.abs(bed)-k_*.6)/(k_*.4))), bed)
# music: level ridden so the piece sits evenly under the voice; it stops for a beat before "खरा धक्का"
m = A['music'][:N].copy(); m = np.pad(m, ((0, N-len(m)), (0, 0))); e = signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)); e = np.sqrt(np.maximum(e, 1e-8)); m = m*(np.clip(.05/e, .3, 3.0))[:, None]; m *= ref/rms(m)*db(-18)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); duck = 1-.32*np.clip(sp/(ref*.45), 0, 1); m *= duck[:, None]; m *= np.minimum(1, (N-np.arange(N))/(1.6*SR))[:, None]; T = np.arange(N)/SR; m *= np.interp(T, [39.95, 40.18, 40.56, 41.1], [1, .06, .06, 1])[:, None]
C = [(2.24,'whoosh',-9),(4.88,'whoosh',-8),(7.90,'whoosh',-7),(10.46,'swish',-7),(11.88,'buzz',-9),(12.06,'ding',-13),(12.98,'whoosh',-8),(16.00,'swish',-9),(18.18,'swish',-6),(21.80,'whoosh',-9),(22.24,'pop',-8),(23.60,'pop',-8),(24.68,'stamp',-1),(25.98,'whoosh',-8),(29.38,'swish',-9),(31.46,'whoosh',-9),(32.24,'stamp',-5),(32.26,'boom',-13),(32.90,'swish',-7),(34.62,'pop_lo',-6),(34.64,'boom',-10),(35.36,'whoosh',-10),(37.54,'whoosh',-8),(40.52,'buzz',-8),(40.56,'boom',-4),(42.56,'whoosh',-8),(43.52,'swish',-8),(45.70,'whoosh',-8),(46.95,'sparkle',-12),(48.46,'whoosh',-9),(50.36,'thud',-2),(50.38,'tick',-4),(51.02,'swish',-6),(52.96,'stamp',-1),(53.12,'ding',-11),(54.34,'whoosh',-9),(55.36,'crumple',-4),(55.62,'thud',-3),(55.70,'boom',-9),(55.96,'swish',-9),(56.32,'thud',-5),(57.72,'swish',-6),(58.54,'thud',-3),(59.16,'whoosh',-9),(60.2,'sparkle',-13)]
C += [(t, 'plunk', g) for t, g in zip((5.00,5.16,5.44,5.60,5.80,5.98,6.24,6.42,6.64,6.80,7.07,7.18), (-3,-7,-2,-6,-5,-6,-4,-6,-5,-6,-2,-5))]
C += [(13.32+i*.055, 'tick', -10) for i in range(9)] + [(t, 'thud', g) for t, g in ((14.28,-3),(14.50,-7),(14.62,-8),(14.76,-7),(14.90,-6),(15.05,-8),(15.16,-8),(15.26,-9))] + [(15.30+i*.07, 'tick', -6) for i in range(4)] + [(15.62, 'sparkle', -11)]
C += [(33.40+i*.07, 'thud', -13) for i in range(5)] + [(34.24+i*.075, 'thud', -9) for i in range(5)] + [(49.44+i*.075, 'thud', -12) for i in range(9)]
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
def add(x, t, g): i = int(t*SR); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
for t, n, g in C: add(LIB[n](), t, g)
for a, b in ((19.10,19.62),(20.92,21.36),(52.24,52.62),(53.40,53.80)): add(scribble(b-a), a, -8)
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)), 1), 'dB rms, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
sq = lambda x, a, b: 20*np.log10(rms(x[int(a*SR):int(b*SR)])/ref)
print('hits+bed vs speech level, dB, loudest 0.25 s windows:', sorted(((round(sq(hit+bed, t, t+.25), 1), round(t, 2)) for t in np.arange(0, 62.2, .25)), reverse=True)[:8])
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

"""VO + music + synthesized milk / glass / farm sounds + hits (scripts/sfx_mix.py LIB) -> public/mix.wav. usage (from a brand folder: outgrid/ or tarun-udyojak/): python3 reels/taja-dairy/sound.py
audio/music.mp3 (60 s) is the boring-business track, extended with one beat-matched splice (45.20 s -> 8.68 s). A longer track is used as it is."""
import sys, os, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D+'/../../scripts'); import sfx_mix as X
SR = 48000; N = round(97.5*SR); db = lambda g: 10**(g/20); rng = np.random.default_rng(7)
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: np.sqrt(np.mean(x**2))+1e-9
vo = np.zeros((N, 2)); v = load(D+'/public/vo.mp3', 1)[:N]; vo[:len(v)] = v; ref = rms(v[np.abs(v) > .02])
def flt(x, lo, hi, o=2): return signal.sosfiltfilt(signal.butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
# ---- synthesized sounds, all peak-normalised ----
norm = lambda x: x/np.abs(x).max()
def bubble(f, d, up=.35):   # an air bubble closing under the surface: short decaying sine that rises
    t = np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(f*t+f*up*t*t/(2*d)))*np.exp(-t*5/d)*np.minimum(1, t/.0015)
def drip(f=720): x = np.zeros(int(.35*SR)); b = bubble(f, .13, .9); x[:len(b)] += b; c = bubble(f*1.7, .06, .6)*.35; x[1900:1900+len(c)] += c; return norm(x)
def splash(d=1.6, body=1.0, seed=1):
    r = np.random.default_rng(seed); n = int(d*SR); t = np.arange(n)/SR; w = r.standard_normal(n)
    x = flt(w, 180, 900)*np.exp(-t*7)*1.5*body+flt(w, 900, 5200)*np.exp(-t*5.5)*.9+flt(w, 3500, 11000)*np.minimum(1, t/.05)*np.exp(-t*4)*.35
    x *= np.minimum(1, t/.006)
    for _ in range(int(70*d)):
        i = int(min(.93, r.exponential(.28))*n); b = bubble(r.uniform(350, 2100), r.uniform(.025, .08), r.uniform(.2, .9))*r.uniform(.04, .22)*np.exp(-i/n*1.5); x[i:i+len(b)] += b[:n-i]
    return norm(x*np.minimum(1, (n-np.arange(n))/(.2*SR)))
def clink(f=2350, d=.5):    # glass bottle touched: a few inharmonic partials, damped by the milk
    t = np.arange(int(d*SR))/SR; return norm(sum(a*np.sin(2*np.pi*f*k*t+p)*np.exp(-t*q) for k, a, q, p in ((1,1,15,0),(1.58,.6,21,1),(2.32,.45,30,2),(3.41,.25,44,.5),(.41,.35,34,1.2))))
def shutter():
    n = int(.22*SR); x = np.zeros(n)
    for a, g in ((0, 1.), (.085, .8)): i = int(a*SR); m = int(.03*SR); x[i:i+m] += flt(rng.standard_normal(m+400), 1500, 7000)[200:200+m]*np.exp(-np.arange(m)/(.005*SR))*g
    return norm(x)
def laser(d=.3): t = np.arange(int(d*SR))/SR; return norm((signal.sawtooth(2*np.pi*(900+500*t/d)*t)*.4+np.sin(2*np.pi*3100*t))*np.minimum(1, t/.02)*np.minimum(1, (d-t)/.04))
def birds(d, seed=3):       # soft morning chirps over a little air
    r = np.random.default_rng(seed); n = int(d*SR); x = flt(r.standard_normal(n), 300, 2500)*.010; T = r.uniform(.1, .5)
    while T < d-.7:
        f0 = r.uniform(2700, 4600); g = r.uniform(.25, 1)
        for k in range(r.integers(2, 6)):
            m = int(r.uniform(.05, .10)*SR); t = np.arange(m)/m; f = f0*(1+.22*np.sin(np.pi*t*r.uniform(.8, 1.6))); i = int(T*SR)
            if i+m < n: x[i:i+m] += np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t)**2*g*.5
            T += r.uniform(.09, .16)
        T += r.uniform(.25, .9)
    return x/np.abs(x).max()
M = dict(drip=drip, drip_hi=lambda: drip(1050), splash=splash, burst=lambda: splash(1.2, 1.7, 5), plop=lambda: splash(.7, .6, 9), clink=clink, clink_b=lambda: clink(2780), clink_c=lambda: clink(2080), shutter=shutter, laser=laser)
hit = np.zeros((N, 2)); bed = np.zeros((N, 2))
for a, b in ((0, 2.35), (4.72, 6.2), (6.22, 9.7), (13.2, 17.3), (71.7, 72.8), (92.7, 97.4)):   # outdoors on the farm / at the wall
    y = birds(b-a, int(a*10)+3); n = len(y); e = np.minimum(1, np.arange(n)/(.2*SR))*np.minimum(1, (n-np.arange(n))/(.3*SR)); i = int(a*SR); y = (y*e)[:N-i]*ref*db(-7); d_ = 500; bed[i:i+len(y), 0] += y; bed[i+d_:i+len(y), 1] += y[:len(y)-d_]
# ---- music ----
m = load(D+'/audio/music.mp3')
if len(m) < 80*SR:
    a, b, w = int(45.20*SR), int(8.68*SR), int(.06*SR); f = np.sin(np.linspace(0, np.pi/2, 2*w))[:, None]; m = np.concatenate([m[:a-w], m[a-w:a+w]*f[::-1]+m[b-w:b+w]*f, m[b+w:]])
m = m[:N]; m = np.pad(m, ((0, N-len(m)), (0, 0))); e = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m = m*(np.clip(.05/e, .3, 3.0))[:, None]; m *= ref/rms(m)*db(-18)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); m *= (1-.32*np.clip(sp/(ref*.45), 0, 1))[:, None]; m *= np.minimum(1, (N-np.arange(N))/(1.2*SR))[:, None]
# ---- cues: time, sound, dB ----
C = [(0,'boom',-9),(2.30,'whoosh',-9),(2.75,'swish',-13),(4.68,'swish',-9),(5.14,'thud',-6),(6.20,'whoosh',-9),(7.60,'swish',-9),(9.66,'whoosh',-8),(11.17,'whoosh',-9),(11.95,'pop',-11),(17.28,'whoosh',-10),(19.88,'whoosh',-9),(21.75,'stamp',-7),(22.78,'whoosh',-9),(24.3,'swish',-12),(25.72,'swish',-9),(27.57,'whoosh',-9),(29.42,'swish',-9),(32.6,'pop_lo',-9),(33.78,'whoosh',-9),(34.77,'thud',-8),(36.33,'swish',-9),(37.28,'swish',-9),(38.23,'whoosh',-8),(38.98,'ding',-13),(42.57,'swish',-9),(42.31,'pop',-11),(44.52,'whoosh',-9),(47.1,'ding',-11),(47.32,'stamp',-7),(47.87,'swish',-9),(49.97,'swish',-9),(51.52,'whoosh',-9),(52.28,'stamp',-6),(52.95,'whoosh',-9),(53.35,'pop',-10),(55.5,'swish',-9),(57.2,'thud',-9),(58.12,'thud',-9),(58.28,'pop_hi',-9),(58.77,'whoosh',-8),(60.1,'pop',-11),(61.67,'swish',-9),(64.57,'whoosh',-9),(66.95,'stamp',-7),(68.57,'whoosh',-9),(71.1,'cash',-9),(71.67,'whoosh',-9),(72.77,'swish',-10),(72.95,'stamp',-8),(73.55,'stamp',-8),(74.22,'swish',-10),(75.07,'swish',-10),(75.6,'pop',-9),(77.57,'whoosh',-8),(78.72,'pop_lo',-9),(80.12,'whoosh',-9),(81.54,'ding',-12),(82.97,'whoosh',-9),(83.65,'thud',-6),(85.17,'swish',-9),(89.47,'whoosh',-9),(91.35,'tick',-5),(91.75,'tick',-5),(92.68,'whoosh',-9),(93.8,'ding',-11)]
C += [(12.40+i*.17, 'thud', -8) for i in range(3)] + [(26.02+i*.24, 'tick', -6) for i in range(6)] + [(31.95+i*.17, 'swish', -13) for i in range(9)] + [(54.45+i*.028*2, 'tick', -11) for i in range(15)] + [(65.0+i*.35, 'tick', -5) for i in range(4)] + [(67.2+i*.12, 'swish', -14) for i in range(5)] + [(70.30+i*.16, 'thud', -8) for i in range(5)] + [(t+.05, 'swish', -10) for t in (85.55,86.35,87.15,88.35)] + [(50.35, 'pop_hi', -9), (50.75, 'pop_hi', -9), (51.15, 'pop_hi', -9)]
base = ref/rms(X.whoosh())*db(-14)
def add(x, t, g, w=.25): i = int(t*SR); x = x[:N-i]*g; p = rng.uniform(-w, w); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
for t, n, g in C: add(X.LIB[n](), t, base*db(g+3))
C2 = [(.02,'splash',-1),(1.15,'drip',-10),(1.5,'drip_hi',-11),(1.85,'drip',-13),(5.12,'burst',-1),(5.8,'drip',-12),(15.85,'drip',0),(15.88,'plop',-7),(18.2,'clink',-14),(25.2,'clink_b',-12),(28.0,'clink',-14),(28.45,'clink_b',-15),(28.9,'clink_c',-14),(31.0,'clink_c',-15),(35.67,'plop',-9),(41.05,'laser',-15),(41.75,'laser',-15),(43.0,'clink',-14),(43.5,'clink_b',-15),(45.85,'plop',-10),(46.68,'drip',-9),(49.45,'shutter',-3),(62.0,'clink',-12),(74.5,'clink_b',-13),(74.75,'clink',-13),(94.9,'clink_c',-13)]
for t, n, g in C2: add(M[n](), t, ref*db(g+6), .15)
mix = vo+bed+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)), 1), 'dB rms, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

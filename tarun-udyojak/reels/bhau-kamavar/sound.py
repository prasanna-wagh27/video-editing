"""VO + ElevenLabs beds/music (audio/*.mp3) + synthesized hits (scripts/sfx_mix.py LIB) -> public/mix.wav. usage (from a brand folder: outgrid/ or tarun-udyojak/): python3 reels/bhau-kamavar/sound.py"""
import sys, os, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D+'/../../scripts'); import sfx_mix as X
SR = 48000; N = round(58.0*SR); db = lambda g: 10**(g/20)
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: np.sqrt(np.mean(x**2))+1e-9
vo = np.zeros((N, 2)); v = load(D+'/public/vo.mp3', 1); vo[:len(v)] = v[:N]; ref = rms(v[np.abs(v) > .02])
def hp(x, f): return signal.sosfiltfilt(signal.butter(2, f, 'high', fs=SR, output='sos'), x, axis=0)
def lp(x, f): return signal.sosfiltfilt(signal.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0)
bed = np.zeros((N, 2)); hit = np.zeros((N, 2))
def put(x, a, b, g, off=0, fi=.15, fo=.25):
    """bed segment a..b at g dB relative to the speech level"""
    n = int((b-a)*SR); y = x[int(off*SR):int(off*SR)+n].copy(); n = len(y); y *= ref/rms(y)*db(g); e = np.minimum(1, np.arange(n)/(fi*SR))*np.minimum(1, (n-np.arange(n))/(fo*SR)); i = int(a*SR); y = y[:N-i]; bed[i:i+len(y)] += y*e[:len(y), None]
A = {k: load(f'{D}/audio/{k}.mp3') for k in ('shop', 'argue', 'glass', 'sack', 'music')}
sh = hp(A['shop'], 90); put(sh, 2.30, 7.60, -23, 0); put(sh, 18.80, 24.80, -21, 5); put(sh, 29.95, 37.90, -21, 12); put(sh, 39.90, 42.40, -25, 20); put(sh, 42.35, 45.10, -23, 2); put(sh, 53.80, 57.6, -27, 8, .4, 1.4)
put(hp(A['argue'], 120), 24.75, 27.60, -14, 3, .12, .3)
k_ = .22; bed = np.where(np.abs(bed) > k_*.6, np.sign(bed)*(k_*.6+k_*.4*np.tanh((np.abs(bed)-k_*.6)/(k_*.4))), bed)   # tame the popper / box-drop peaks
# music: level ridden so that the whole piece sits evenly, ~19 dB under the voice, 3 dB lower while words are spoken
m = A['music'][:N]; m = np.pad(m, ((0, N-len(m)), (0, 0))); e = signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)); e = np.sqrt(np.maximum(e, 1e-8)); m = m*(np.clip(.05/e, .3, 3.0))[:, None]; m *= ref/rms(m)*db(-18)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); duck = 1-.32*np.clip(sp/(ref*.45), 0, 1); m *= duck[:, None]; m *= np.minimum(1, (N-np.arange(N))/(1.6*SR))[:, None]
C = [(2.36,'whoosh',-8),(4.85,'swish',-7),(7.57,'whoosh',-9),(9.87,'swish',-8),(11.95,'whoosh',-8),(12.10,'swish',-7),(12.95,'thud',-5),(13.91,'stamp',-3),(14.52,'whoosh',-8),(17.18,'swish',-7),(18.82,'whoosh',-8),(21.75,'swish',-11),(23.30,'pop',-8),(24.06,'thud',-6),(24.10,'tick',-3),(24.77,'boom',-9),(27.45,'whoosh',-9),(29.97,'whoosh',-7),(32.52,'swish',-7),(35.92,'swish',-9),(38.02,'swish',-6),(38.38,'swish',-6),(39.93,'whoosh',-10),(42.38,'whoosh',-8),(45.08,'swish',-7),(45.98,'pop',-9),(47.20,'swish',-7),(47.46,'thud',-6),(49.18,'swish',-7),(49.36,'thud',-6),(49.40,'boom',-9),(49.86,'pop_lo',-8),(50.45,'whoosh',-9),(53.84,'whoosh',-9),(55.0,'sparkle',-11)]
C += [(14.97+1.72*(i/22)**.8, 'tick', -9) for i in range(23)]                                                         # the clock races past nine
C += [(17.50+i*.32, 'stamp', -6) for i in range(3)] + [(23.52+i*.12, 'pop_hi', -13) for i in range(3)]               # leave stamps, dots in the bubble
C += [(39.22+i*.26, k, g) for i in range(2) for k, g in (('thud', -6), ('tick', -7))] + [(46.02+i*.11, 'thud', -11) for i in range(6)]
C += [(t, k, g) for t in (51.84, 52.26, 52.90) for k, g in (('thud', -3), ('tick', -6))]
def one(x, t, g, off, n): i = int(t*SR); y = x[int(off*SR):int((off+n)*SR)].copy(); y *= np.minimum(1, (len(y)-np.arange(len(y)))/(.12*SR))[:, None]; y *= db(g)/np.abs(y).max(); y = y[:N-i]; hit[i:i+len(y)] += y
for i in range(8): one(A['sack'], 30.35+i*.25, -9-(i % 3), .50, .38)
one(A['glass'], 28.06, -10, 1.90, .60); one(A['glass'], 28.70, -8, 2.72, 1.25)
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
for t, n, g in C:
    x = X.LIB[n](); i = int(t*SR); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)), 1), 'dB rms, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

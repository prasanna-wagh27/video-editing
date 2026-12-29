"""VO + ElevenLabs beds/music (audio/*.mp3) + synthesized hits (scripts/sfx_mix.py LIB) -> public/mix.wav. usage (from a brand folder: outgrid/ or tarun-udyojak/): python3 reels/jcb-hisab/sound.py"""
import sys, os, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D+'/../../scripts'); import sfx_mix as X
SR = 48000; N = round(67.7*SR); db = lambda g: 10**(g/20)
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: np.sqrt(np.mean(x**2))+1e-9
vo = np.zeros((N, 2)); v = load(D+'/public/vo.mp3', 1); vo[:len(v)] = v[:N]; ref = rms(v[np.abs(v) > .02])
def hp(x, f): return signal.sosfiltfilt(signal.butter(2, f, 'high', fs=SR, output='sos'), x, axis=0)
def lp(x, f): return signal.sosfiltfilt(signal.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0)
bed = np.zeros((N, 2)); hit = np.zeros((N, 2))
def put(x, a, b, g, off=0, fi=.15, fo=.25):
    """bed segment a..b at g dB relative to the speech level"""
    n = int((b-a)*SR); y = x[int(off*SR):int(off*SR)+n].copy(); n = len(y); y *= ref/rms(y)*db(g); e = np.minimum(1, np.arange(n)/(fi*SR))*np.minimum(1, (n-np.arange(n))/(fo*SR)); i = int(a*SR); y = y[:N-i]; bed[i:i+len(y)] += y*e[:len(y), None]
A = {k: load(f'{D}/audio/{k}.mp3') for k in ('engine', 'rain', 'clap', 'pump', 'music')}
eng = hp(A['engine'], 60)
put(eng, 0, 3.4, -15, 8, .02); put(lp(eng, 900), 3.2, 6.2, -26, 3); put(eng, 10.2, 15.35, -18, 9.5); put(eng, 18.1, 20.85, -14, 14, .5); put(lp(eng, 700), 31.0, 34.6, -28, 2); put(eng, 54.9, 58.5, -19, 5); put(lp(eng, 800), 58.35, 61.1, -18, 12); put(lp(eng, 1500), 61.0, 67.7, -25, 4, .2, 1.5)
put(A['clap'], 15.2, 18.4, -16, .4); put(hp(A['pump'], 90), 20.75, 23.7, -20, 1.5); put(A['rain'], 45.05, 52.75, -15, 8, .3, .5)
# music: level ridden so that the whole piece sits evenly, ~19 dB under the voice, 3 dB lower while words are spoken
m = A['music'][:N]; m = np.pad(m, ((0, N-len(m)), (0, 0))); e = signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)); e = np.sqrt(np.maximum(e, 1e-8)); m = m*(np.clip(.05/e, .3, 3.0))[:, None]; m *= ref/rms(m)*db(-18)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); duck = 1-.32*np.clip(sp/(ref*.45), 0, 1); m *= duck[:, None]; m *= np.minimum(1, (N-np.arange(N))/(1.6*SR))[:, None]
C = [(1.42,'tick',-8),(3.28,'whoosh',-6),(4.87,'pop_lo',-8),(6.15,'whoosh',-7),(7.56,'cash',-9),(10.24,'whoosh',-6),(14.35,'ding',-11),(15.25,'whoosh',-8),(17.3,'sparkle',-11),(18.16,'boom',-9),(19.67,'thud',-6),(20.78,'swish',-5),(22.5,'coin',-10),(23.66,'whoosh',-7),(25.1,'coin',-10),(26.03,'swish',-6),(26.97,'tick',-6),(29.24,'cash',-10),(31.1,'whoosh',-7),(33.62,'coin',-9),(34.58,'swish',-6),(35.28,'stamp',-3),(35.99,'coin',-10),(37.2,'whoosh',-7),(39.38,'boom',-4),(40.78,'swish',-6),(41.15,'type',-9),(43.9,'thud',-3),(45.14,'boom',-6),(46.6,'tick',-8),(46.9,'tick',-8),(47.2,'tick',-6),(48.66,'whoosh',-8),(50.34,'boom',-5),(52.67,'whoosh',-6),(53.35,'stamp',0),(53.6,'sparkle',-10),(55.02,'whoosh',-7),(56.64,'cash',-6),(58.4,'swish',-6),(60.02,'boom',-7),(61.04,'whoosh',-8),(62.66,'pop',-9),(65.3,'pop_hi',-8),(66.1,'sparkle',-11)]
C += [(29.33+i*.103, 'thud', -13) for i in range(12)] + [(38.3+i*.12, 'pop_lo', -18) for i in range(18)] + [(41.4+i*.147, 'swish', -14) for i in range(11)]
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
for t, n, g in C:
    x = X.LIB[n](); i = int(t*SR); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)), 1), 'dB rms, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

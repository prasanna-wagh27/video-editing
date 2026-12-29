"""VO + ElevenLabs beds/music (audio/*.mp3) + synthesized hits (scripts/sfx_mix.py LIB) -> public/mix.wav. usage (from a brand folder: outgrid/ or tarun-udyojak/): python3 reels/prasanna-bus/sound.py"""
import sys, os, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D+'/../../scripts'); import sfx_mix as X
SR = 48000; N = round(97.4*SR); db = lambda g: 10**(g/20)
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: np.sqrt(np.mean(x**2))+1e-9
vo = np.zeros((N, 2)); v = load(D+'/public/vo.mp3', 1); vo[:len(v)] = v[:N]; ref = rms(v[np.abs(v) > .02])
def hp(x, f): return signal.sosfiltfilt(signal.butter(2, f, 'high', fs=SR, output='sos'), x, axis=0)
def lp(x, f): return signal.sosfiltfilt(signal.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0)
bed = np.zeros((N, 2)); hit = np.zeros((N, 2))
def put(x, a, b, g, off=0, fi=.15, fo=.25):
    """bed segment a..b at g dB relative to the speech level"""
    n = int((b-a)*SR); y = x[int(off*SR):int(off*SR)+n].copy(); n = len(y); y *= ref/rms(y)*db(g); e = np.minimum(1, np.arange(n)/(fi*SR))*np.minimum(1, (n-np.arange(n))/(fo*SR)); i = int(a*SR); y = y[:N-i]; bed[i:i+len(y)] += y*e[:len(y), None]
A = {k: load(f'{D}/audio/{k}.mp3') for k in ('pass', 'cabin', 'toll', 'pump', 'music')}
P_, CB, TL = hp(A['pass'], 45), hp(A['cabin'], 45), hp(A['toll'], 45)
put(P_, 0, .85, -19, 1.72, .02, .2); put(P_, .15, 3.0, -9, 5.35, .25, .5); put(CB, 1.2, 4.6, -20, 3, .4, .3)          # horn, fly-by, road
put(CB, 4.50, 6.55, -16, 8, .1, .2); put(hp(A['pump'], 80), 33.8, 37.25, -17, 1.0, .2, .3); put(TL, 37.3, 38.95, -20, 8.5, .1, .2); put(TL, 38.85, 41.2, -15, 10.9, .1, .3)
put(CB, 16.0, 16.01, -60, 0) if False else None; put(P_, 63.45, 65.0, -13, 5.5, .15, .5); put(CB, 85.55, 88.3, -16, 14, .1, .25); put(CB, 94.0, 97.3, -19, 20, .3, 1.4); put(P_, 94.0, 96.4, -17, 6.6, .1, 1.2)
k_ = .22; bed = np.where(np.abs(bed) > k_*.6, np.sign(bed)*(k_*.6+k_*.4*np.tanh((np.abs(bed)-k_*.6)/(k_*.4))), bed)   # tame the popper / box-drop peaks
# music: level ridden so that the whole piece sits evenly, ~19 dB under the voice, 3 dB lower while words are spoken
m = A['music'][:N]; m = np.pad(m, ((0, N-len(m)), (0, 0))); e = signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)); e = np.sqrt(np.maximum(e, 1e-8)); m = m*(np.clip(.05/e, .3, 3.0))[:, None]; m *= ref/rms(m)*db(-18)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); duck = 1-.32*np.clip(sp/(ref*.45), 0, 1); m *= duck[:, None]; m *= np.minimum(1, (N-np.arange(N))/(1.6*SR))[:, None]
C = [(.0,'boom',-7),(1.12,'whoosh',-7),(2.18,'whoosh',-9),(3.75,'pop',-9),(4.54,'whoosh',-8),(5.05,'thud',-7),(6.47,'whoosh',-9),(9.41,'swish',-7),(10.90,'whoosh',-8),(12.17,'pop',-9),(15.91,'swish',-7),(20.72,'whoosh',-9),(22.55,'swish',-8),(23.97,'swish',-8),(26.23,'swish',-7),(29.52,'pop',-7),(30.4,'boom',-10),(31.22,'whoosh',-8),(32.2,'pop',-9),(33.38,'thud',-4),(33.40,'boom',-9),(33.77,'whoosh',-8),(36.6,'pop',-9),(37.27,'whoosh',-8),(39.78,'pop',-9),(41.14,'whoosh',-8),(43.29,'pop',-9),(44.37,'whoosh',-8),(46.40,'pop',-9),(47.50,'swish',-7),(47.62,'swish',-7),(48.45,'swish',-7),(48.4,'stamp',-4),(49.3,'stamp',-4),(50.09,'whoosh',-8),(51.70,'thud',-7),(53.17,'swish',-8),(55.04,'boom',-7),(55.68,'whoosh',-8),(60.38,'swish',-8),(62.08,'thud',-4),(62.12,'boom',-9),(63.55,'whoosh',-6),(64.87,'swish',-8),(67.91,'swish',-8),(69.8,'thud',-4),(69.84,'boom',-8),(70.60,'whoosh',-8),(72.7,'thud',-7),(74.31,'whoosh',-8),(75.62,'stamp',-2),(76.4,'pop',-8),(77.87,'swish',-7),(80.6,'pop',-8),(81.95,'whoosh',-8),(85.57,'whoosh',-8),(86.32,'boom',-9),(88.22,'swish',-8),(89.95,'whoosh',-9),(94.03,'whoosh',-8),(94.55,'pop',-10)]
C += [(16.25+i*.16, 'thud', -9) for i in range(4)] + [(18.0+i*.15, 'thud', -11) for i in range(8)] + [(22.62+i*.108, 'tick', -8) for i in range(10)] + [(24.08+i*.126, 'pop_hi', -14) for i in range(12)]
C += [(26.35+i*.06, 'swish', -14) for i in range(6)] + [(28.35+i*.2, 'thud', -11) for i in range(8)] + [(53.35+i*.10, 'thud', -8) for i in range(14)] + [(79.5+i*.15, 'thud', -10) for i in range(9)]
C += [(34.6+2.0*(i/26), 'tick', -12) for i in range(26)] + [(t+k*.04, 'swish', -8+k*0) for t in (56.0,56.7,57.4,58.05,58.7,59.35) for k in (0,)] + [(t+.45, 'thud', -7) for t in (56.0,56.7,57.4,58.05,58.7,59.35)]
C += [(66.2+i*.26, k, g) for i in range(5) for k, g in (('pop_hi', -8), ('tick', -6))] + [(7.2+i*.27, 'swish', -13) for i in range(7)] + [(68.2+i*.2, 'swish', -13) for i in range(7)] + [(71.1+i*.27, 'swish', -13) for i in range(9)] + [(74.55+i*.16, 'tick', -5) for i in range(5)]
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
for t, n, g in C:
    x = X.LIB[n](); i = int(t*SR); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)), 1), 'dB rms, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

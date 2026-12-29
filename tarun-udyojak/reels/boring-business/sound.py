"""VO + ElevenLabs beds/music (audio/*.mp3) + synthesized hits (scripts/sfx_mix.py LIB) -> public/mix.wav. usage (from a brand folder: outgrid/ or tarun-udyojak/): python3 reels/boring-business/sound.py"""
import sys, os, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D+'/../../scripts'); import sfx_mix as X
SR = 48000; N = round(57.3*SR); db = lambda g: 10**(g/20)
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: np.sqrt(np.mean(x**2))+1e-9
vo = np.zeros((N, 2)); v = load(D+'/public/vo.mp3', 1); vo[:len(v)] = v[:N]; ref = rms(v[np.abs(v) > .02])
def hp(x, f): return signal.sosfiltfilt(signal.butter(2, f, 'high', fs=SR, output='sos'), x, axis=0)
def lp(x, f): return signal.sosfiltfilt(signal.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0)
bed = np.zeros((N, 2)); hit = np.zeros((N, 2))
def put(x, a, b, g, off=0, fi=.15, fo=.25):
    """bed segment a..b at g dB relative to the speech level"""
    n = int((b-a)*SR); y = x[int(off*SR):int(off*SR)+n].copy(); n = len(y); y *= ref/rms(y)*db(g); e = np.minimum(1, np.arange(n)/(fi*SR))*np.minimum(1, (n-np.arange(n))/(fo*SR)); i = int(a*SR); y = y[:N-i]; bed[i:i+len(y)] += y*e[:len(y), None]
A = {k: load(f'{D}/audio/{k}.mp3') for k in ('cafe', 'cheer', 'laugh', 'tempo', 'music')}
put(hp(A['cafe'], 90), 7.5, 10.35, -17, 2); put(hp(A['cafe'], 200), 10.2, 11.9, -25, 12); put(A['laugh'], 1.0, 2.75, -25, 4.6, .3)
put(A['cheer'], 14.3, 16.6, -14, 0, .01); put(A['cheer'], 2.62, 4.95, -27, 4.4); put(hp(A['tempo'], 60), 20.0, 23.55, -17, 8.6); put(A['laugh'], 26.4, 29.15, -13, 3.2, .1)
put(hp(A['cafe'], 150), 37.5, 41.35, -30, 8); put(hp(A['tempo'], 60), 51.85, 55.2, -22, 1.2, .3, 1.2)
k_ = .22; bed = np.where(np.abs(bed) > k_*.6, np.sign(bed)*(k_*.6+k_*.4*np.tanh((np.abs(bed)-k_*.6)/(k_*.4))), bed)   # tame the popper / box-drop peaks
# music: level ridden so that the whole piece sits evenly, ~19 dB under the voice, 3 dB lower while words are spoken
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/audio/music.mp3', '-af', 'atempo=0.945', '/tmp/_bb_music.wav'], check=True); m = load('/tmp/_bb_music.wav')[:N]; os.remove('/tmp/_bb_music.wav')   # stretched so the last note lands on the end card
m = np.pad(m, ((0, N-len(m)), (0, 0))); e = signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)); e = np.sqrt(np.maximum(e, 1e-8)); m = m*(np.clip(.05/e, .3, 3.0))[:, None]; m *= ref/rms(m)*db(-18)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); duck = 1-.32*np.clip(sp/(ref*.45), 0, 1); m *= duck[:, None]; m *= np.minimum(1, (N-np.arange(N))/(1.6*SR))[:, None]
C = [(.95,'pop',-10),(2.62,'whoosh',-7),(3.25,'pop',-9),(4.90,'swish',-6),(7.57,'whoosh',-7),(9.38,'sparkle',-10),(10.20,'swish',-6),(11.82,'whoosh',-7),(14.30,'boom',-10),(16.48,'whoosh',-8),(18.33,'thud',-6),(20.04,'swish',-6),(23.45,'swish',-7),(24.92,'pop_lo',-8),(26.47,'whoosh',-8),(29.03,'whoosh',-7),(30.9,'ding',-10),(31.33,'boom',-6),(33.60,'swish',-6),(37.48,'whoosh',-7),(41.32,'swish',-6),(44.6,'cash',-9),(45.30,'whoosh',-7),(48.18,'cash',-7),(48.62,'boom',-8),(49.79,'whoosh',-8),(50.83,'glitch' if 'glitch' in X.LIB else 'tick',-10),(51.1,'boom',-7),(51.87,'whoosh',-7),(52.2,'pop',-11),(54.5,'cash',-9),(55.4,'sparkle',-11)]
C += [(7.95+i*.075, 'thud', -15) for i in range(12)] + [(8.1+i*.3, 'tick', -8) for i in range(3)]            # bundles on the cafe table, lamps
C += [(12.2+i*.186, 'pop_hi', -17) for i in range(11)] + [(12.55, 'swish', -10), (13.5, 'swish', -10)]           # hearts, feed scroll
C += [(29.36+1.42*((i/16)**.86), 'swish', -11) for i in range(17)]                                                  # calendar sheets
C += [(t+.05+i*.075, 'thud', -13) for t, n in ((33.80, 9), (34.80, 9), (35.90, 5)) for i in range(n)] + [(36.80+i*.10, 'thud', -5) for i in range(3)] + [(37.03+i*.09, 'tick', -2) for i in range(3)]
C += [(40.16+i*.2, 'tick', -5) for i in range(4)] + [(41.85+i*.235, 'stamp', -6) for i in range(6)] + [(43.62+i*.066, 'pop_lo', -17) for i in range(18)]
C += [(45.75+i*.16, 'pop_hi', -14) for i in range(9)] + [(48.18+i*.055, 'thud', -15) for i in range(12)]
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
for t, n, g in C:
    x = X.LIB[n](); i = int(t*SR); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)), 1), 'dB rms, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

"""voice + quiet ducked music + soft natural sounds -> public/mix.wav (-14 LUFS). Few effects: none closer than 17 dB to the voice, no buzzers or risers."""
import os, sys, subprocess, json, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); TU = D+'/../../../tarun-udyojak'; sys.path.insert(0, TU+'/scripts')
import sfx_mix as X
J = json.load(open(D+'/blender/shots.json')); CU, END = J['cuts'], J['dur']; SR = 48000; N = round(END*SR); rg = np.random.default_rng(5); db = lambda g: 10**(g/20); c = lambda k: CU['s'+k][0]; e_ = lambda k: CU['s'+k][1]
def w(txt, a=0): return next(q[1] for q in J['words'] if q[0].startswith(txt) and q[1] >= a)
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: np.sqrt(np.mean(x**2))+1e-9; flt = lambda x, f, k: signal.sosfiltfilt(signal.butter(2, f, k, fs=SR, output='sos'), x, axis=0); st = lambda y: np.repeat(y[:, None], 2, 1)
v = load(D+'/public/vo.mp3', 1); vo = np.zeros((N, 2)); n = min(N, len(v)); vo[:n] = v[:n]; ref = rms(v[np.abs(v) > .02]); fx = np.zeros((N, 2)); T = np.arange(N)/SR
def put(x, a, b, g, fi=.35, fo=.5):
    a = max(0, a); y = x[:int((b-a)*SR)].copy(); m = len(y); y *= ref/rms(y)*db(g); q = np.minimum(1, np.arange(m)/(fi*SR))*np.minimum(1, (m-np.arange(m))/(fo*SR)); i = int(a*SR); y = y[:N-i]; fx[i:i+len(y)] += y*q[:len(y), None]
noise = lambda d: rg.normal(size=(int(d*SR), 2))
def sea(d, f=.16, hi=900): t = np.arange(int(d*SR))/SR; return flt(noise(d), [70, hi], 'band')*(.60+.40*np.sin(2*np.pi*f*t+1.0))[:, None]
def rocks(d):
    y = np.zeros((int(d*SR)+40000, 2))
    for _ in range(int(55*d)): m = int(rg.uniform(.05, .2)*SR); i = int(rg.uniform(0, d*SR)); y[i:i+m] += rg.normal(size=(m, 2))*np.exp(-np.arange(m)/(m/6))[:, None]*rg.uniform(.15, 1)**2
    return flt(y[:int(d*SR)], [90, 1100], 'band')
def boom(d=1.5):      # a far cannon: soft low thump and a rolling tail
    t = np.arange(int(d*SR))/SR; return st(np.sin(2*np.pi*(62*t-14*t**2))*np.exp(-t*6))+flt(noise(d), [50, 420], 'band')*np.exp(-t*3.6)[:, None]*.9
def splash(d=1.5): t = np.arange(int(d*SR))/SR; return flt(noise(d), [250, 2600], 'band')*(np.minimum(1, t/.12)*np.exp(-np.maximum(0, t-.12)*2.6))[:, None]
def crickets(d): t = np.arange(int(d*SR))/SR; return st(np.sin(2*np.pi*3300*t)*np.clip(np.sin(2*np.pi*23*t), 0, 1)*np.clip(np.sin(2*np.pi*1.3*t)+.3, 0, 1))
def creak(d=.8): t = np.arange(int(d*SR))/SR; return st(signal.sosfiltfilt(signal.butter(2, [220, 900], 'band', fs=SR, output='sos'), signal.sawtooth(2*np.pi*np.cumsum(34+14*np.sin(2*np.pi*.9*t))/SR)))*np.sin(np.pi*t/d)[:, None]
put(sea(END), 0, END, -27, .25, .8)                                              # the sea is there all the time
put(rocks(1.6), w('पाण्यातूनच')-.1, w('पाण्यातूनच')+1.5, -22, .15, .5)              # wall rises
put(rocks(1.6), w('भिंत')-.9, w('भिंत')+.6, -22, .2, .5)
put(splash(), c('07')+.35, c('07')+1.85, -21, .05, .5)
for t in (w('हल्ला'), w('हल्ला')+.36): put(boom(), t, t+1.5, -21, .004, .6)
put(rocks(1.4), w('भिंतीतून')+.05, w('भिंतीतून')+1.2, -22, .1, .4); put(splash(), w('भिंतीतून')+.45, w('भिंतीतून')+1.95, -23, .05, .5); put(rocks(1.4), c('10')+.2, c('10')+1.4, -23, .2, .4)
for t in (w('तोफ')-.05, w('तोफ')+.45): put(boom(), t, t+1.5, -20, .004, .6)
put(boom(1.8), w('गोळा')-.05, w('गोळा')+1.6, -19, .004, .6)
q = w('फोडून')-.10; put(boom(2.0), q, q+1.9, -18.5, .004, .8); put(rocks(1.2), q+.1, q+1.2, -22, .05, .5)
for t in (w('शत्रू', c('21'))+.45, w('शत्रू', c('21'))+.73): put(boom(1.1), t, t+1.1, -22, .004, .5)
put(creak(), w('गुप्त')-.1, w('गुप्त')+.7, -25, .1, .2)
put(crickets(e_('31')-c('31')), c('31'), e_('31'), -31, .25, .3)
q = w('एक', c('33'))+.2; put(boom(.9), q, q+.9, -20, .004, .4)                         # the big cannon lands
put(splash(2.4), c('35')+.02, c('35')+2.0, -20, .1, .9); put(splash(2.2), c('35')+.95, e_('35')+.1, -21, .2, .7)
for k in ('08', '17', '26', '30', '36'): q = np.asarray(X.LIB['whoosh'](), float); q = st(q) if q.ndim == 1 else q; put(q, c(k)-.12, c(k)-.12+len(q)/SR, -22, .05, .1)
fx = flt(fx, 4200, 'low')
m = load(TU+'/reels/prasanna-bus/audio/music.mp3')[:N]; m = np.vstack([m, np.zeros((N-len(m), 2))]); en = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m *= np.clip(.05/en, .3, 3)[:, None]; m *= ref/rms(m)*db(-19)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); duck = np.clip(sp/(ref*.45), 0, 1); m *= (1-.35*duck)[:, None]; m *= np.interp(T, [0, .12, END-1.0, END], [0, 1, 1, 0])[:, None]
lv = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, 5, 'low', fs=SR, output='sos'), (fx**2).mean(1)), 1e-12)); fx *= np.minimum(1, ref*db(-17.5)/lv)[:, None]*(1-.3*duck)[:, None]
mix = vo+fx+m; k = lambda x, a, z: 20*np.log10(rms(x[int(a*SR):int(z*SR)])/ref)
print('music vs speech', round(20*np.log10(rms(m)/ref), 1), 'dB; loudest effect 0.25 s', round(max(float(k(fx, t, t+.25)) for t in np.arange(0, END-.3, .25)), 1), 'dB')
X.write(D+'/public/r.wav', mix*.5); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/r.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/r.wav')

"""voice + quiet ducked music + a few soft natural sounds -> public/mix.wav (-14 LUFS). The owner wants few effects: only where water, rock or rain is on screen, none closer than 18 dB to the voice, no pops, buzzers or risers."""
import os, sys, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); TU = D+'/../../../tarun-udyojak/reels'; sys.path.insert(0, D+'/../../scripts'); sys.path.insert(0, D)
import sfx_mix as X
from timing import tm, cuts, END, VOE
SR = 48000; N = round(END*SR); db = lambda g: 10**(g/20); rg = np.random.default_rng(5); c = lambda k: cuts['s%02d' % k][0]; e_ = lambda k: cuts['s%02d' % k][1]
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: np.sqrt(np.mean(x**2))+1e-9; flt = lambda x, f, k: signal.sosfiltfilt(signal.butter(2, f, k, fs=SR, output='sos'), x, axis=0); st = lambda y: np.repeat(y[:, None], 2, 1)
v = load(D+'/public/vo.wav', 1); vo = np.zeros((N, 2)); n = min(N, len(v)); vo[:n] = v[:n]; ref = rms(v[np.abs(v) > .02]); fx = np.zeros((N, 2)); T = np.arange(N)/SR
def put(x, a, b, g, fi=.35, fo=.5):
    y = x[:int((b-a)*SR)].copy(); m = len(y); y *= ref/rms(y)*db(g); q = np.minimum(1, np.arange(m)/(fi*SR))*np.minimum(1, (m-np.arange(m))/(fo*SR)); i = int(a*SR); y = y[:N-i]; fx[i:i+len(y)] += y*q[:len(y), None]
noise = lambda d: rg.normal(size=int(d*SR))
def grains(d, k, f, tau):
    y = np.zeros(int(d*SR)+20000)
    for _ in range(k): m = int(rg.uniform(*tau)*SR*6); i = int(rg.uniform(0, d*SR)); y[i:i+m] += rg.normal(size=m)*np.exp(-np.arange(m)/(m/6))*rg.uniform(.15, 1)**2
    return st(flt(y[:int(d*SR)], f, 'band'))
air = lambda d: st(flt(noise(d), [90, 700], 'band')); rocks = lambda d: grains(d, int(60*d), [90, 1400], (.008, .035)); drops = lambda d: grains(d, int(160*d), [500, 3000], (.004, .014)); rain = load(TU+'/jcb-hisab/audio/rain.mp3')
water = lambda d: .8*st(flt(noise(d), [120, 900], 'band'))+.5*st(flt(noise(d), [900, 2600], 'band'))*np.repeat((1+.3*np.sin(np.arange(int(d*SR))/SR*2.1))[:, None], 2, 1)
nz_ = lambda *k: [c(x) for x in k]
put(rain, c(1), e_(4), -19, .05, .6); put(rain, c(5), e_(6), -23, .3, .5)                     # the night on the dam
put(rain, c(8), e_(8), -24); put(rain[int(20*SR):], c(14), e_(15), -20, .4, .6)                  # 23 days of rain
put(rocks(e_(17)-c(17)), c(17), e_(17), -24); put(water(e_(18)-c(18)), c(18), e_(18), -22)       # soil sinks, water digs
put(rocks(e_(20)-c(20)), c(20), e_(20), -24, .1)                                                 # sand castle
put(rain[int(40*SR):], c(22), e_(22), -25, .4, .8)
put(rocks(1.8)+water(1.8), c(25), c(25)+1.8, -19, .15, .6); put(water(e_(26)-c(25)), c(25), e_(26), -19, .3, .6)   # the breach
put(water(e_(31)-c(29)), c(29), e_(31), -20, .5, .4); put(rocks(e_(31)-c(31)), c(31), e_(31), -20, .2, .6)          # over the stone wall, then through it
put(water(e_(34)-c(32)), c(32), e_(34), -21, .4, .8); put(rocks(1.0), c(39)+.45, c(39)+1.45, -24, .05, .4)
for t in (c(7), c(16), c(27), c(35), c(38)): w = X.LIB['whoosh'](); w = st(np.asarray(w, float)); put(w, max(0, t-.12), max(0, t-.12)+len(w)/SR, -21, .05, .1)
fx = flt(fx, 4200, 'low')
# the music stops when the dam breaks (the twist) and starts again softly at Khadakwasla
g0, g1 = c(25), c(27); m = load(TU+'/prasanna-bus/audio/music.mp3'); q = np.zeros((N, 2)); i = int(g1*SR); q[:i] = m[:i]; r = m[:N-i]; q[i:i+len(r)] = r; m = q
en = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m *= np.clip(.05/en, .3, 3)[:, None]; m *= ref/rms(m)*db(-19); sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); duck = np.clip(sp/(ref*.45), 0, 1); m *= (1-.35*duck)[:, None]
m *= np.interp(T, [0, .12, g0-.5, g0-.02, g1, g1+.9, END-.35, END], [0, 1, 1, 0, 0, 1, 1, 0])[:, None]
lv = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, 5, 'low', fs=SR, output='sos'), (fx**2).mean(1)), 1e-12)); fx *= np.minimum(1, ref*db(-18)/lv)[:, None]*(1-.35*duck)[:, None]
mix = vo+fx+m; k = lambda x, a, z: 20*np.log10(rms(x[int(a*SR):int(z*SR)])/ref)
print('music vs speech', round(20*np.log10(rms(m)/ref), 1), 'dB; loudest effect 0.25 s', round(max(float(k(fx, t, t+.25)) for t in np.arange(0, END-.3, .25)), 1), 'dB')
X.write(D+'/public/r.wav', mix*.5); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/r.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/r.wav')

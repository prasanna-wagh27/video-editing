"""voice + quiet ducked music + a few soft natural sounds -> public/mix.wav (-14 LUFS). The owner wants few effects: none closer than 18 dB to the voice, no pops, buzzers or risers."""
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
sea = lambda d: st(flt(noise(d), [70, 900], 'band')*(.62+.38*np.sin(2*np.pi*.16*np.arange(int(d*SR))/SR+1.0)))
bub = lambda d: grains(d, int(30*d), [120, 900], (.02, .06))
def hum(d): t = np.arange(int(d*SR))/SR; return st(sum(np.sin(2*np.pi*f*t+f)*g for f, g in ((55, 1), (82.5, .6), (110, .5), (165, .2)))*(1+.15*np.sin(2*np.pi*1.1*t)))+flt(rg.normal(size=(int(d*SR), 2)), [90, 500], 'band')*1.2
def thud(d=.6): t = np.arange(int(d*SR))/SR; return st(np.sin(2*np.pi*(70*t-22*t**2))*np.exp(-t*9))
put(sea(c(4)), 0, c(4), -24, .2, .5)                                                            # open sea
put(bub(e_(5)-c(4)), c(4), e_(5), -23)                                                          # below the surface
for j in range(4): put(thud(), c(8)+.02+j*.5, c(8)+.62+j*.5, -20, .005, .2)                     # pile hammer
put(hum(e_(10)-c(9)), c(9), e_(10), -23, .5, .5)                                                # drill rig
put(sea(e_(16)-c(11)), c(11), e_(16), -25, .6, .6)                                              # ship lane
put(sea(e_(26)-c(26)), c(26), e_(26), -22, .4, .4)                                              # waves on steel
put(thud(1.1)+flt(rg.normal(size=(int(1.1*SR), 2)), [35, 160], 'band')*.6, c(27), c(27)+1.1, -20, .05, .4)   # quake
put(sea(e_(30)-c(30)), c(30), e_(30), -24, .5, .5); put(sea(e_(37)-c(36)), c(36), e_(37), -24, .6, .6)
for t in (c(4), c(11), c(18), c(26), c(31), c(36)): w = X.LIB['whoosh'](); w = st(np.asarray(w, float)); put(w, max(0, t-.12), max(0, t-.12)+len(w)/SR, -21, .05, .1)
fx = flt(fx, 4200, 'low')
# music restarts softly where the night and salt-water part begins, so the 98 s bed never has to be cut in mid-phrase
g1 = c(18); m = load(TU+'/prasanna-bus/audio/music.mp3'); q = np.zeros((N, 2)); i = int(g1*SR); q[:i] = m[:i]; r = m[:N-i]; q[i:i+len(r)] = r; m = q
en = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m *= np.clip(.05/en, .3, 3)[:, None]; m *= ref/rms(m)*db(-19); sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); duck = np.clip(sp/(ref*.45), 0, 1); m *= (1-.35*duck)[:, None]
m *= np.interp(T, [0, .12, g1-.7, g1-.05, g1, g1+.8, END-.25, END], [0, 1, 1, 0, 0, 1, 1, 0])[:, None]
lv = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, 5, 'low', fs=SR, output='sos'), (fx**2).mean(1)), 1e-12)); fx *= np.minimum(1, ref*db(-18)/lv)[:, None]*(1-.35*duck)[:, None]
mix = vo+fx+m; k = lambda x, a, z: 20*np.log10(rms(x[int(a*SR):int(z*SR)])/ref)
print('music vs speech', round(20*np.log10(rms(m)/ref), 1), 'dB; loudest effect 0.25 s', round(max(float(k(fx, t, t+.25)) for t in np.arange(0, END-.3, .25)), 1), 'dB')
X.write(D+'/public/r.wav', mix*.5); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/r.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/r.wav')

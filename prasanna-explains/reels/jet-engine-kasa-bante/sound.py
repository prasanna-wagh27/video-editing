"""voice + quiet ducked music + a few soft natural sounds -> public/mix.wav (-14 LUFS). The owner wants few effects: six in all, none closer than 18 dB to the voice, no pops, buzzers or risers."""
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
air = lambda d: st(flt(noise(d), [90, 700], 'band'))
def chop(d, f0=11.0, f1=None):
    """rotor: soft low thumps, blade passes per second f0 -> f1"""
    n = int(d*SR); f = np.linspace(f0, f1 or f0, n); ph = np.cumsum(f)/SR % 1; return st(flt(noise(d)[:n], [55, 420], 'band')*(.18+np.exp(-ph*5.5)))
def clicks(d, f): y = np.zeros(int(d*SR)); [y.__setitem__(slice(i, i+400), rg.normal(size=len(y[i:i+400]))*np.exp(-np.arange(len(y[i:i+400]))/70)) for i in range(0, len(y), int(SR/f))]; return st(flt(y, [900, 3800], 'band'))
fire = lambda d: st(flt(noise(d), [70, 520], 'band')*(.55+.45*np.abs(flt(noise(d), 9, 'low'))/.01/3))
def hum(d, f0=140, f1=None): n = int(d*SR); f = np.linspace(f0, f1 or f0, n); ph = np.cumsum(f)/SR; return st(flt(noise(d)[:n], [120, 900], 'band')*.8+.10*np.sin(2*PI*ph)+.05*np.sin(4.02*PI*ph))
PI = np.pi
put(fire(e_(4)-c(3)+.3), c(3)-.3, e_(4), -23, .15, .5); put(fire(e_(6)-c(5)), c(5), e_(6), -23)                     # the burning pipe
put(hum(e_(8)-c(8)-1.2, 60, 170), c(8)+1.2, e_(8), -23, .5, .4); put(hum(e_(12)-c(11), 120, 230), c(11), e_(12), -23)  # wheels pull air
put(fire(e_(18)-tm(5,'आग')), tm(5,'आग'), e_(18), -22, .08, .4); put(hum(e_(23)-c(21), 150, 210), c(21), e_(23), -23)
put(fire(e_(28)-c(25)), c(25), e_(28), -24, .4, .5); put(air(e_(34)-c(31)), c(31), e_(34), -22, .4, .5)
put(fire(e_(36)-tm(8,'अजून')), tm(8,'अजून'), e_(36), -21, .3, .5); put(fire(e_(38)-c(37)), c(37), e_(38), -21, .2, .2)
put(hum(e_(45)-c(41), 80, 120), c(41), e_(45), -24, .5, .5); put(air(e_(47)-c(46)), c(46), e_(47), -21, .3, .5)
for t in (c(8), c(19), c(25), c(39), c(46)): w = X.LIB['whoosh'](); w = st(np.asarray(w, float)); put(w, max(0, t-.12), max(0, t-.12)+len(w)/SR, -21, .05, .1)
fx = flt(fx, 4200, 'low')
# music restarts softly at "but wait a minute", so the 98 s bed never has to be cut in mid-phrase
g1 = c(25); m = load(TU+'/prasanna-bus/audio/music.mp3'); q = np.zeros((N, 2)); i = int(g1*SR); q[:i] = m[:i]; r = m[:N-i]; q[i:i+len(r)] = r; m = q
en = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m *= np.clip(.05/en, .3, 3)[:, None]; m *= ref/rms(m)*db(-19); sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); duck = np.clip(sp/(ref*.45), 0, 1); m *= (1-.35*duck)[:, None]
m *= np.interp(T, [0, .12, g1-.7, g1-.05, g1, g1+.8, END-.25, END], [0, 1, 1, 0, 0, 1, 1, 0])[:, None]
lv = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, 5, 'low', fs=SR, output='sos'), (fx**2).mean(1)), 1e-12)); fx *= np.minimum(1, ref*db(-18)/lv)[:, None]*(1-.35*duck)[:, None]
mix = vo+fx+m; k = lambda x, a, z: 20*np.log10(rms(x[int(a*SR):int(z*SR)])/ref)
print('music vs speech', round(20*np.log10(rms(m)/ref), 1), 'dB; loudest effect 0.25 s', round(max(float(k(fx, t, t+.25)) for t in np.arange(0, END-.3, .25)), 1), 'dB')
X.write(D+'/public/r.wav', mix*.5); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/r.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/r.wav')

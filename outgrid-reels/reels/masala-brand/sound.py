"""VO + music (../boring-business/audio/music.mp3, extended) + beds and hits synthesized here / in scripts/sfx_mix.py -> public/mix.wav. No generated sound effects. usage (from outgrid-reels/): python3 reels/masala-brand/sound.py"""
import sys, os, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D+'/../../scripts'); import sfx_mix as X
SR = 48000; N = round(71.4*SR); db = lambda g: 10**(g/20)
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: np.sqrt(np.mean(x**2))+1e-9
vo = np.zeros((N, 2)); v = load(D+'/public/vo.mp3', 1); vo[:len(v)] = v[:N]; ref = rms(v[np.abs(v) > .02])
def hp(x, f): return signal.sosfiltfilt(signal.butter(2, f, 'high', fs=SR, output='sos'), x, axis=0)
def lp(x, f): return signal.sosfiltfilt(signal.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0)
bed = np.zeros((N, 2)); hit = np.zeros((N, 2))
def put(x, a, b, g, off=0, fi=.15, fo=.25):
    """bed segment a..b at g dB relative to the speech level"""
    n = int((b-a)*SR); y = x[int(off*SR):int(off*SR)+n].copy(); n = len(y); y *= ref/rms(y)*db(g); e = np.minimum(1, np.arange(n)/(fi*SR))*np.minimum(1, (n-np.arange(n))/(fo*SR)); i = int(a*SR); y = y[:N-i]; bed[i:i+len(y)] += y*e[:len(y), None]
A = {'music': load(D+'/../boring-business/audio/music.mp3')}
PI = np.pi
def st(x, d=300): return np.stack([x, np.roll(x, d)*.9], 1)
def hum(d, seed=0):
    """machine hall: motor hum with harmonics, belt rattle, air noise"""
    r = np.random.default_rng(seed); n = int(d*SR); q = np.arange(n)/SR; x = sum(np.sin(2*PI*f*q+r.uniform(0, 6))*a*(1+.12*np.sin(2*PI*r.uniform(.5, 2)*q)) for f, a in ((49, .5), (98, .6), (147, .3), (196, .22), (294, .12), (441, .06))); w = r.normal(0, 1, n); x += lp(hp(w, 300), 1600)*.35
    for t in np.arange(.1, d-.05, .24): i = int((t+r.uniform(0, .02))*SR); k = np.arange(int(.05*SR))/SR; k = k[:n-i]; x[i:i+len(k)] += np.sin(2*PI*r.uniform(700, 900)*k)*np.exp(-k/.010)*.5
    return st(x)
def night(d, seed=0):
    """crickets and a little wind"""
    r = np.random.default_rng(seed); n = int(d*SR); q = np.arange(n)/SR; x = lp(r.normal(0, 1, n), 260)*.25; x /= np.abs(x).max()*3
    for f, rate, ph in ((4150, 15, 0), (4480, 17, 1.3), (3900, 13, 2.2)): x += np.sin(2*PI*f*q)*np.clip(np.sin(2*PI*rate*q+ph), 0, 1)**2*(np.sin(2*PI*(.55+.1*ph)*q+ph) > -.1)*.16
    return st(x, 700)
def market(d, seed=0):
    """street murmur: many overlapping voice-band syllables plus soft traffic"""
    r = np.random.default_rng(seed); n = int(d*SR); x = lp(r.normal(0, 1, n), 220); x /= np.abs(x).max()*2.2
    for v in range(14):
        f0 = r.uniform(95, 230); t = r.uniform(0, .3)
        while t < d-.3:
            L = r.uniform(.09, .22); k = np.arange(int(L*SR))/SR; i = int(t*SR); k = k[:n-i]; fm = r.uniform(350, 900); y = sum(np.sin(2*PI*f0*h*k*(1+.02*np.sin(2*PI*3*k)))*np.exp(-((f0*h-fm)/300)**2) for h in range(1, 9)); x[i:i+len(k)] += y*np.sin(PI*k/L)**1.5*.055*r.uniform(.4, 1); t += L+r.choice([.02, .04, .5, .9], p=[.45, .3, .15, .1])
    return st(x, 900)
put(hum(3.9, 1), 2.05, 5.9, -30); put(hum(1.5, 2), 11.97, 13.35, -29); put(night(4.2, 3), 13.35, 17.40, -24); put(hum(3.6, 4), 17.38, 20.87, -21); put(night(2.3, 5), 20.87, 23.05, -26); put(hum(3.5, 6), 25.95, 29.3, -30); put(hum(2, 7), 32.55, 34.45, -21)
put(market(3.2, 8), 35.90, 38.95, -20); put(market(2.2, 9), 38.90, 41.0, -25); put(market(4, 10), 42.65, 46.5, -22); put(hum(2, 11), 55.5, 57.5, -20); put(lp(np.random.default_rng(5).normal(0, 1, (4*SR, 2)), 300), 57.55, 61.3, -27); put(hum(1.8, 12), 61.32, 63.0, -17); put(hp(np.random.default_rng(6).normal(0, 1, (2*SR, 2)), 2500), 61.40, 63.0, -26); put(market(2.4, 13), 63.0, 65.2, -24); put(market(4.2, 14), 67.3, 71.4, -23, fo=1.2)
k_ = .22; bed = np.where(np.abs(bed) > k_*.6, np.sign(bed)*(k_*.6+k_*.4*np.tanh((np.abs(bed)-k_*.6)/(k_*.4))), bed)   # tame the popper / box-drop peaks
# music: level ridden so that the whole piece sits evenly, ~19 dB under the voice, 3 dB lower while words are spoken
def onset(x):
    e = np.abs(x.mean(1)); h = 480; e = e[:len(e)//h*h].reshape(-1, h).mean(1); return np.maximum(0, np.diff(np.log(e+1e-4)))
M = A['music']; cut = 46.55; off = len(M)/SR-71.4; best = max(np.arange(-.6, .6, .01), key=lambda d: float(np.dot(onset(M[int((cut-4)*SR):int((cut+4)*SR)]), onset(M[int((cut-4+off+d)*SR):int((cut-4+off+d)*SR)+int((cut+4)*SR)-int((cut-4)*SR)]))))
print('music splice shift', round(best, 2)); b = M[int((cut-.2+off+best)*SR):]; m = np.zeros((N, 2)); q = int((cut-.2)*SR); f = int(.4*SR); u = np.linspace(0, 1, f)[:, None]; m[:q+f] = M[:q+f]; m[q:q+f] *= np.cos(u*PI/2); b[:f] *= np.sin(u*PI/2); b = b[:N-q]; m[q:q+len(b)] += b   # verse, then the last section from the lesson on, beat aligned
m = np.pad(m, ((0, N-len(m)), (0, 0))); e = signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)); e = np.sqrt(np.maximum(e, 1e-8)); m = m*(np.clip(.05/e, .3, 3.0))[:, None]; m *= ref/rms(m)*db(-18)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); duck = 1-.32*np.clip(sp/(ref*.45), 0, 1); m *= duck[:, None]; m *= db(9*np.clip((np.arange(N)/SR-68.3)/.8, 0, 1))[:, None]; m *= np.minimum(1, (N-np.arange(N))/(1.6*SR))[:, None]   # music comes up under the end card
C = [(.16,'pop',-10),(1.20,'stamp',1),(2.05,'whoosh',-7),(3.64,'swish',-5),(4.75,'swish',-8),(6.87,'swish',-5),(7.32,'stamp',2),(7.36,'boom',-10),(7.95,'whoosh',-8),(8.75,'pop',-10),(9.62,'thud',-5),(9.79,'thud',-8),(9.96,'thud',-8),(10.78,'swish',-8),(11.28,'pop',-6),(11.97,'swish',-8),(12.22,'pop',-8),(12.42,'pop',-8),(12.62,'pop_hi',-8),(13.35,'whoosh',-9),(16.12,'pop_lo',-9),(17.38,'swish',-8),(18.90,'pop',-10),(19.65,'whoosh',-7),(20.38,'boom',-7),(20.87,'swish',-10),(23.05,'swish',-8),(25.18,'tear',0),(25.42,'stamp',-1),(25.95,'whoosh',-8),(27.66,'pop',-10),(29.35,'swish',-8),(30.10,'thud',-2),(32.55,'swish',-8),(34.40,'swish',-9),(35.90,'whoosh',-8),(36.30,'pop',-11),(38.90,'swish',-9),(40.00,'pop_lo',-8),(40.32,'slide',-3),(40.97,'swish',-9),(41.72,'stamp',-1),(42.65,'swish',-9),(42.80,'pop',-6),(43.26,'pop',-6),(43.62,'pop_hi',-6),(44.37,'swish',-9),(46.50,'whoosh',-9),(47.56,'pop',-9),(50.10,'swish',-8),(52.58,'whoosh',-7),(53.24,'pop',-10),(54.75,'swish',-8),(55.72,'boom',-8),(57.55,'whoosh',-9),(58.36,'pop_lo',-7),(58.84,'pop_lo',-7),(59.32,'pop_lo',-7),(59.62,'pop_lo',-7),(59.95,'shutter',0),(60.62,'thud',2),(60.68,'stamp',-3),(61.32,'swish',-9),(63.00,'swish',-8),(63.30,'thud',-9),(63.52,'thud',-9),(63.74,'thud',-9),(65.25,'swish',-8),(66.80,'slide',0),(67.30,'whoosh',-7),(67.46,'sparkle',-11),(69.3,'ding',-13)]
C += [(a_, 'page', -2) for a_ in (46.94,47.34,47.88,48.38,48.84)] + [(t+.10, 'stamp', -4) for t in (50.30,50.66,51.02,51.36,51.70,52.06)] + [(53.18+i*.28, 'thud', 1) for i in range(3)] + [(55.62+i*.058*3, 'page', -8) for i in range(10)] + [(34.62+i*.125, 'crinkle', -7) for i in range(9)] + [(31.42+i*.15, 'pop_hi', -10) for i in range(5)] + [(19.70+i*.10, 'crinkle', -9) for i in range(10)] + [(66.98+i*.06, 'tick', -5) for i in range(5)] + [(36.02+i*.533, 'step', -9) for i in range(6)]
C.sort()
RN = np.random.default_rng(21)
def nz(d): return RN.normal(0, 1, int(d*SR))
def env_(n, a, d): q = np.arange(n)/SR; return np.minimum(1, q/a)*np.exp(-np.maximum(0, q-a)/d)
def tear():
    x = hp(nz(.42), 900); q = np.arange(len(x))/SR; g = np.repeat(RN.uniform(.25, 1, len(x)//160+1), 160)[:len(x)]; return X.norm(lp(x*g*np.minimum(1, q/.03)*np.clip((.40-q)/.12, 0, 1), 9000), .7)
def page(): x = lp(hp(nz(.20), 700), 6500); q = np.arange(len(x))/SR; return X.norm(x*np.sin(np.pi*np.clip(q/.18, 0, 1))**2*(1+.6*np.sin(2*np.pi*42*q)), .55)
def crinkle():
    x = np.zeros(int(.16*SR))
    for _ in range(16): i = int(abs(RN.normal(.03, .035))*SR) % (len(x)-600); k = np.arange(400)/SR; x[i:i+400] += np.sin(2*np.pi*RN.uniform(2200, 6500)*k)*np.exp(-k/.0016)*RN.uniform(.2, 1)
    return X.norm(x+hp(nz(.16), 3000)*env_(len(x), .004, .025)*.25, .5)
def slide_(): x = lp(hp(nz(.34), 250), 2600); q = np.arange(len(x))/SR; return X.norm(x*np.sin(np.pi*np.clip(q/.33, 0, 1))**1.4, .55)
def step(): x = lp(nz(.12), 500)*env_(int(.12*SR), .003, .022)*2+hp(nz(.12), 1500)*env_(int(.12*SR), .004, .012)*.25; return X.norm(x, .5)
def shutter():
    n = int(.72*SR); x = np.zeros(n); t = 0
    while t < .64: i = int(t*SR); k = np.arange(min(1500, n-i))/SR; x[i:i+len(k)] += (np.sin(2*np.pi*RN.uniform(420, 520)*k)+.6*np.sin(2*np.pi*RN.uniform(1250, 1500)*k)+.5*RN.normal(0, 1, len(k)))*np.exp(-k/.012)*(.5+t); t += .034-.018*t
    return X.norm(x+lp(nz(.72), 900)*np.linspace(.3, 1, n)*.6, .85)
X.LIB.update(tear=tear, page=page, crinkle=crinkle, slide=slide_, step=step, shutter=shutter)
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
for t, n, g in C:
    x = X.LIB[n](); i = int(t*SR); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)), 1), 'dB rms, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

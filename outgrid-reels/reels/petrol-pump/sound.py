"""VO + music (../boring-business/audio/music.mp3, extended) + beds and hits synthesized here / in scripts/sfx_mix.py -> public/mix.wav. No generated sound effects. usage (from outgrid-reels/): python3 reels/petrol-pump/sound.py"""
import sys, os, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D+'/../../scripts'); import sfx_mix as X
SR = 48000; N = round(102.0*SR); db = lambda g: 10**(g/20)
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
def road_(d, seed=0, cars=((.3, 1), (1.1, -1))):
    """traffic: soft tyre roar plus vehicles that swell, pass and drop in pitch. cars = (time of passing, direction)"""
    r = np.random.default_rng(seed); n = int(d*SR); q = np.arange(n)/SR; o = lp(r.normal(0, 1, (n, 2)), 380); o /= np.abs(o).max()*4
    for t0, di in cars:
        f0 = r.uniform(62, 95); u = (q-t0)/r.uniform(.28, .42); e = 1/(1+u**2); ph = np.cumsum(f0*(1.10-.20/(1+np.exp(-u*2.2))))/SR; x = sum(np.sin(2*PI*ph*h+h)*a for h, a in ((1, .6), (2, .8), (3, .45), (4, .3), (6, .18))); x = x*.35+lp(hp(r.normal(0, 1, n), 250), 1800)*.55; pan = .5+.42*di*np.tanh(u*.8); o += (x*e*.55)[:, None]*np.stack([1-pan, pan], 1)
    return o
def pumpm(d, seed=0):
    """fuel dispenser: motor whirr and pulsing vane pump"""
    r = np.random.default_rng(seed); n = int(d*SR); q = np.arange(n)/SR; x = sum(np.sin(2*PI*f*q+r.uniform(0, 6))*a for f, a in ((100, .6), (200, .4), (300, .25), (587, .10))); x *= 1+.25*np.sin(2*PI*11.5*q); return st(x+lp(hp(r.normal(0, 1, n), 500), 2600)*.30)
def pourl(d, seed=0):
    """liquid running into a glass: bubbles whose pitch climbs as it fills"""
    r = np.random.default_rng(seed); n = int(d*SR); x = lp(hp(r.normal(0, 1, n), 700), 4200)*.18
    for t in np.sort(r.uniform(0, d-.05, int(d*95))): i = int(t*SR); k = np.arange(int(.035*SR))/SR; k = k[:n-i]; f = (420+900*t/d)*r.uniform(.8, 1.5); x[i:i+len(k)] += np.sin(2*PI*f*k*(1+6*k))*np.exp(-k/.008)*r.uniform(.2, .8)
    return st(x)
def diesel(d, seed=0):
    r = np.random.default_rng(seed); n = int(d*SR); q = np.arange(n)/SR; x = sum(np.sin(2*PI*25*h*q+h*h)*a for h, a in ((1, .5), (2, .9), (3, .5), (4, .5), (6, .3), (9, .15))); x *= .75+.25*np.sign(np.sin(2*PI*12.5*q)); return st(x+lp(r.normal(0, 1, n), 900)*.5)
def wind(d, seed=0): r = np.random.default_rng(seed); n = int(d*SR); q = np.arange(n)/SR; x = lp(r.normal(0, 1, (n, 2)), 420); return x*(.5+.5*np.sin(2*PI*.33*q+1)**2)[:, None]
put(road_(3.7, 1, ((.55, 1), (1.35, 1), (2.8, -1))), 0, 3.6, -15, fi=.02); put(pumpm(1.75, 2), 1.80, 3.55, -19); put(night(2.8, 3), 3.5, 6.25, -27); put(wind(2.4, 4), 6.2, 8.5, -24); put(road_(3, 5, ((2.2, 1),)), 8.5, 11.45, -24)
put(road_(2.7, 6, ((.5, 1), (1.2, -1), (2.0, 1))), 11.42, 14.05, -16); put(pourl(1.2, 7), 14.0, 15.15, -17); put(pourl(1.3, 8), 15.38, 16.65, -17); put(market(3.1, 9), 20.72, 23.79, -17); put(pourl(1.35, 10), 30.98, 32.32, -16); put(pumpm(2.3, 11), 30.9, 33.2, -25); put(pourl(1.35, 12), 33.40, 34.74, -16); put(pumpm(2, 13), 33.3, 35.3, -25); put(road_(2.3, 14, ((.6, 1), (1.4, -1))), 35.3, 37.55, -18)
put(market(4.3, 15), 41.5, 45.8, -27); put(night(4, 16), 45.8, 49.8, -23); put(diesel(2.75, 17), 47.06, 49.8, -15, fi=.06); put(road_(3.2, 18, ((1.6, 1),)), 49.8, 52.95, -27); put(wind(5, 19), 64.9, 69.8, -30); put(wind(5.5, 20), 69.86, 75.3, -17); put(road_(2.8, 21, ((.3, 1), (.8, -1), (1.4, 1), (1.9, -1), (2.4, 1))), 83.6, 86.36, -13); put(pumpm(1.7, 22), 86.34, 88.0, -23); put(road_(3.8, 23, ((.9, 1), (2.6, -1))), 86.3, 90.05, -20); put(night(1.8, 24), 90.07, 91.85, -26); put(pumpm(1.75, 25), 91.8, 93.55, -18); put(night(8.4, 26), 93.5, 101.9, -27, fo=1.0); put(road_(3.6, 27, ((1.5, 1),)), 98.4, 102.0, -21, fo=1.0)
k_ = .22; bed = np.where(np.abs(bed) > k_*.6, np.sign(bed)*(k_*.6+k_*.4*np.tanh((np.abs(bed)-k_*.6)/(k_*.4))), bed)   # tame the popper / box-drop peaks
# music: level ridden so that the whole piece sits evenly, ~19 dB under the voice, 3 dB lower while words are spoken
def onset(x):
    e = np.abs(x.mean(1)); h = 480; e = e[:len(e)//h*h].reshape(-1, h).mean(1); return np.maximum(0, np.diff(np.log(e+1e-4)))
M = A['music']; cut = 49.77; off = len(M)/SR-102.0; best = max(np.arange(-.6, .6, .01), key=lambda d: float(np.dot(onset(M[int((cut-4)*SR):int((cut+4)*SR)]), onset(M[int((cut-4+off+d)*SR):int((cut-4+off+d)*SR)+int((cut+4)*SR)-int((cut-4)*SR)]))))
print('music splice shift', round(best, 2)); b = M[int((cut-.2+off+best)*SR):]; m = np.zeros((N, 2)); q = int((cut-.2)*SR); f = int(.4*SR); u = np.linspace(0, 1, f)[:, None]; m[:q+f] = M[:q+f]; m[q:q+f] *= np.cos(u*PI/2); b[:f] *= np.sin(u*PI/2); b = b[:N-q]; m[q:q+len(b)] += b   # the 60 s track joined to itself once, beat aligned
m = np.pad(m, ((0, N-len(m)), (0, 0))); e = signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)); e = np.sqrt(np.maximum(e, 1e-8)); m = m*(np.clip(.05/e, .3, 3.0))[:, None]; m *= ref/rms(m)*db(-18)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); duck = 1-.32*np.clip(sp/(ref*.45), 0, 1); m *= duck[:, None]; m *= db(9*np.clip((np.arange(N)/SR-99.3)/.8, 0, 1))[:, None]; m *= np.minimum(1, (N-np.arange(N))/(1.6*SR))[:, None]   # music comes up under the end card
CU = [1.84, 3.56, 6.2, 8.49, 11.42, 14.01, 17.33, 20.72, 23.79, 25.45, 28.33, 30.85, 33.27, 35.34, 37.53, 39.65, 41.49, 45.8, 47.06, 49.77, 52.98, 57.14, 61.51, 64.86, 67.73, 69.86, 71.99, 75.31, 78.49, 82.28, 83.64, 86.34, 88.01, 90.07, 91.83, 93.53, 95.06, 98.41]
C = [(t, 'whoosh' if i % 4 == 1 else 'swish', -9) for i, t in enumerate(CU)] + [(1.86,'ding',-12),(4.74,'pop',-10),(8.90,'thud',-9),(9.55,'thud',-3),(9.95,'boom',-4),(9.97,'thud',2),(10.75,'thud',0),(12.60,'pop_hi',-10),(15.10,'pop',-9),(16.62,'pop',-9),(19.51,'boom',-8),(22.13,'sparkle',-13),(24.27,'pop_lo',-7),(24.40,'whoosh',-3),(29.57,'pop',-9),(38.50,'ding',-13),(40.27,'pop_lo',-9),(44.09,'pop_lo',-7),(48.35,'pop_lo',-7),(51.61,'pop_lo',-7),(55.60,'ding',-14),(58.60,'boom',0),(58.61,'thud',4),(60.75,'thud',2),(60.76,'boom',-6),(62.23,'pop_lo',-8),(67.73,'pop',-9),(70.54,'pop_lo',-9),(74.05,'boom',-9),(75.75,'pop_lo',-8),(80.62,'pop_lo',-8),(82.60,'slide',-2),(82.76,'sparkle',-11),(85.10,'pop_hi',-9),(88.01,'ding',-10),(91.25,'pop_lo',-9),(92.30,'pop',-9),(93.69,'pop',-11),(96.0,'pop',-11),(98.46,'sparkle',-12),(99.5,'ding',-14)]
C += [(.30+i*.085, 'tick', -8) for i in range(18)] + [(2.0+i*.075, 'tick', -7) for i in range(17)] + [(1.84+.22+i*.12, 'thud', -6) for i in range(10)] + [(20.72-3.39+.25+k*.072, 'page', -9) for k in range(25)] + [(24.40+k*.05, 'page', -10) for k in range(16)] + [(25.45+.44+i*.066*2, 'page', -9) for i in range(17)] + [(t, 'coin', -2) for t in (32.05,32.17,32.29,32.41,32.60,34.49,34.60,34.71)] + [(37.58+i*.10, 'thud', -6) for i in range(11)] + [(39.72+i*.30, 'slide', -9) for i in range(3)] + [(53.52+i*.24, 'thud', -5) for i in range(5)] + [(62.57+i*.26, 'thud', -4) for i in range(3)] + [(75.56+i*.09, 'page', -5) for i in range(7)] + [(79.78+i*.30, 'page', -1) for i in range(5)] + [(88.03+i*.045, 'thud', -8) for i in range(10)] + [(88.55+i*.09, 'thud', -5) for i in range(4)] + [(91.9+i*.07, 'tick', -8) for i in range(21)] + [(6.3+i*.533, 'step', -10) for i in range(4)] + [(50.4,'coin',-14),(51.0,'tick',-4),(51.2,'tick',-4),(21.0,'clap',-6)]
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
def coin():
    n = int(.42*SR); q = np.arange(n)/SR; x = np.zeros(n)
    for t0, g in ((0, 1), (.055, .55), (.095, .35), (.125, .2)): k = np.maximum(0, q-t0); x += g*(q >= t0)*sum(np.sin(2*np.pi*f*k)*np.exp(-k/d)*a for f, d, a in ((3150, .09, .6), (4870, .07, .5), (7420, .045, .35), (9900, .03, .2)))
    return X.norm(x, .5)
def clap():
    n = int(2.6*SR); x = np.zeros(n)
    for _ in range(70): i = int(RN.uniform(0, 2.45)*SR); k = np.arange(int(.045*SR))/SR; k = k[:n-i]; x[i:i+len(k)] += lp(hp(RN.normal(0, 1, len(k)), 700), 3800)*np.exp(-k/.009)*RN.uniform(.3, 1)
    q = np.arange(n)/SR; return X.norm(x*np.minimum(1, q/.3)*np.clip((2.6-q)/.6, 0, 1), .6)
X.LIB.update(coin=coin, clap=clap, tear=tear, page=page, crinkle=crinkle, slide=slide_, step=step, shutter=shutter)
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
for t, n, g in C:
    x = X.LIB[n](); i = int(t*SR); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)), 1), 'dB rms, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

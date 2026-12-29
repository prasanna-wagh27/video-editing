"""VO + beds/music already in the repo from earlier reels + synthesized effects -> public/mix.wav (nothing new was generated for this reel).
usage (from a brand folder: outgrid/ or tarun-udyojak/): python3 reels/hyva-hisab/sound.py"""
import sys, os, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); RL = D+'/..'; sys.path.insert(0, D+'/../../scripts'); import sfx_mix as X
SR = 48000; N = round(100.0*SR); db = lambda g: 10**(g/20); rg = np.random.default_rng(11)
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: np.sqrt(np.mean(x**2))+1e-9
vo = np.zeros((N, 2)); v = load(D+'/public/vo.mp3', 1); vo[:len(v)] = v[:N]; ref = rms(v[np.abs(v) > .02])
def flt(x, f, k): return signal.sosfiltfilt(signal.butter(2, f, k, fs=SR, output='sos'), x, axis=0)
bed = np.zeros((N, 2)); hit = np.zeros((N, 2))
def put(x, a, b, g, off=0, fi=.15, fo=.25):
    """bed segment a..b at g dB relative to the speech level"""
    n = int((b-a)*SR); y = x[int(off*SR):int(off*SR)+n].copy(); n = len(y); y *= ref/rms(y)*db(g); e = np.minimum(1, np.arange(n)/(fi*SR))*np.minimum(1, (n-np.arange(n))/(fo*SR)); i = int(a*SR); y = y[:N-i]; bed[i:i+len(y)] += y*e[:len(y), None]
# ---- synthesized: diesel truck, stones, chain, note flutter
def truck(d, rpm=lambda u: 900+0*u, load=1.0):
    """six-cylinder diesel: firing pulses at rpm/20 Hz with uneven cylinders, exhaust body, injector clatter, induction noise. rpm = function of 0..1"""
    n = int(d*SR); t = np.arange(n)/SR; r = rpm(t/d)*(1+.012*np.interp(t, np.linspace(0, d, int(d*9)+2), rg.normal(size=int(d*9)+2))); ph = np.cumsum(r/20)/SR; cyl = np.array([1, .82, .93, .74, 1.02, .88])[np.floor(ph).astype(int) % 6]; f = ph % 1
    y = cyl*np.exp(-f*7)*np.sin(2*np.pi*f*1.6)+.55*np.sin(2*np.pi*ph)+.32*np.sin(np.pi*ph+.6)+.22*np.sin(4*np.pi*ph+.3); y = flt(y, 420, 'low'); ns = rg.normal(size=n); cl = flt(ns, [1400, 4200], 'band')*np.exp(-f*16)*cyl; air = flt(rg.normal(size=n), [180, 1300], 'band'); y = X.norm(np.tanh(1.7*X.norm(y, 1)), .9)+.55*load*X.norm(cl, .5)+.30*load*X.norm(air, .45)
    rv = np.zeros(n)
    for dl, g in ((.013, .4), (.029, .28), (.047, .18)): q = int(dl*SR); rv[q:] += g*y[:-q]
    y = flt(y+rv, 45, 'high'); w = int(.004*SR); return np.stack([y, np.roll(y, w)*.9+.1*y], 1)
def road(d):
    n = int(d*SR); y = flt(rg.normal(size=n), [90, 900], 'band')*(1+.35*np.interp(np.arange(n), np.linspace(0, n, int(d*14)+2), rg.normal(size=int(d*14)+2))); return np.stack([y, np.roll(y, 190)], 1)
def stonesnd(d, dens=260, f=(500, 5200), body=.5):
    """many small impacts of random size plus the rumble of the sliding mass"""
    n = int(d*SR); y = np.zeros((n, 2)); K = int(d*dens)
    for _ in range(K):
        i = int(rg.uniform(0, n-2600)); m = int(rg.uniform(300, 2400)); q = np.arange(m)/SR; f0 = np.exp(rg.uniform(np.log(f[0]), np.log(f[1]))); h = (np.sin(2*np.pi*f0*q)*.6+rg.normal(size=m)*.5)*np.exp(-q*f0/22)*rg.uniform(.1, 1)**2; p = rg.uniform(.25, .75); y[i:i+m] += h[:, None]*[1-p, p]
    b = flt(rg.normal(size=n), [60, 420], 'band'); return X.norm(y, 1)+body*X.norm(b, .8)[:, None]
def paperflow(d):
    n = int(d*SR); y = np.zeros(n)
    for _ in range(int(d*34)): i = int(rg.uniform(0, n-4200)); m = int(rg.uniform(900, 4000)); q = np.arange(m)/m; y[i:i+m] += rg.normal(size=m)*np.sin(np.pi*q)**2*(1+.8*np.sin(2*np.pi*q*rg.uniform(3, 7)))*rg.uniform(.2, 1)
    y = flt(y, [1300, 7500], 'band'); return np.stack([y, np.roll(y, 300)], 1)
def clank():
    n = int(.5*SR); t = np.arange(n)/SR; y = np.zeros(n)
    for f0, a, d in ((1130, 1, .07), (1890, .8, .05), (2740, .6, .045), (4100, .45, .03), (620, .5, .06)): y += a*np.sin(2*np.pi*f0*rg.uniform(.94, 1.06)*t+rg.uniform(0, 6))*np.exp(-t/d)
    return X.norm(y+.4*flt(rg.normal(size=n), [2000, 9000], 'band')*np.exp(-t/.008), .55)
def chainrun(d=.55, k=16):
    n = int((d+.4)*SR); y = np.zeros(n)
    for i in np.sort(rg.uniform(0, d, k)): c = clank()*rg.uniform(.25, 1); j = int(i*SR); m = min(n-j, len(c)); y[j:j+m] += c[:m]
    return X.norm(y, .7)
def horn(d=.55):
    n = int(d*SR); t = np.arange(n)/SR; y = sum(signal.sawtooth(2*np.pi*f*t+p) for f, p in ((311, 0), (392, 1.1), (466, 2.0))); y = flt(np.tanh(flt(y, [280, 3200], 'band')*.8), 2600, 'low'); return X.norm(y*np.minimum(1, t/.03)*np.minimum(1, (d-t)/.09), .4)
def rattle():
    n = int(.9*SR); y = np.zeros(n)
    for i, g in ((0, 1), (.07, .5), (.13, .35), (.24, .5), (.31, .2)): c = clank(); j = int(i*SR); m = min(n-j, len(c)); y[j:j+m] += g*c[:m]
    return X.norm(y+.6*np.pad(boomy(), (0, max(0, n-len(boomy()))))[:n], .7)
def boomy(): return X.LIB['boom']()
LIB = dict(X.LIB, clank=clank, chainrun=chainrun, horn=horn, rattle=rattle)
A = {k: load(f'{RL}/{p}') for k, p in dict(cheer='boring-business/audio/cheer.mp3', clap='jcb-hisab/audio/clap.mp3', pump='jcb-hisab/audio/pump.mp3', rain='jcb-hisab/audio/rain.mp3', music='bhau-kamavar/audio/music.mp3').items()}
# truck beds: approach, passes, idle, tipping (engine revs up while the ram pushes)
put(truck(3.9, lambda u: 1150+380*u), 0, 3.6, -15, 0, .05, .5); put(road(3.6), 0, 3.4, -21, 0, .3, .4); put(truck(3.6, lambda u: 620+0*u, .6), 3.3, 6.6, -27, 0, .4, .4)
put(truck(3.2, lambda u: 620+0*u, .6), 11.0, 14.1, -25, 0, .2, .3); put(stonesnd(2.4, 420), 13.95, 16.15, -15, 0, .12, .25); put(truck(2.2, lambda u: 640+0*u, .6), 14.0, 16.1, -25)
put(truck(3.6, lambda u: 1450-120*u), 16.0, 19.4, -15, 0, .9, .6); put(road(3.6), 16.0, 19.4, -20, 0, .9, .6)
put(truck(3.5, lambda u: 900+650*np.clip(u*2.2, 0, 1)-500*np.clip((u-.72)*4, 0, 1)), 19.25, 22.5, -17); put(stonesnd(2.7, 520, (260, 3600), .9), 19.95, 22.5, -13, 0, .35, .4)
put(A['cheer'], 28.3, 30.3, -16, 0, .1, .4); put(A['clap'], 27.5, 30.25, -19, .2, .2, .3)
put(truck(5.2, lambda u: 1250+350*u), 30.1, 35.05, -16, 0, .25, .3); put(road(5.0), 30.1, 35.05, -19, 0, .25, .3); put(paperflow(2.4), 30.5, 32.75, -17, 0, .2, .3)
put(A['pump'], 35.05, 38.35, -17, .3, .15, .3); put(truck(3.6, lambda u: 620+0*u, .6), 45.4, 48.9, -28, 0, .3, .4)
put(A['rain'], 60.55, 68.35, -15, 1, .35, .5); put(paperflow(3.0), 65.1, 68.0, -19, 0, .3, .5)
put(truck(4.0, lambda u: 1150+260*u), 76.1, 80.0, -16, 0, .4, .3); put(road(4.0), 76.1, 79.95, -21, 0, .4, .3)
put(truck(4.9, lambda u: 900+650*np.clip(u*2.6, 0, 1)-550*np.clip((u-.55)*4, 0, 1)), 79.8, 84.5, -18); put(paperflow(3.8), 80.8, 84.4, -13, 0, .4, .4); put(A['cheer'], 82.4, 84.5, -24, 0, .4, .4)
put(truck(1.8, lambda u: 640+0*u, .6), 84.45, 86.2, -25); put(truck(4.8, lambda u: 1350+100*u), 91.7, 96.3, -16, 0, 1.2, .8); put(road(4.8), 91.7, 96.3, -20, 0, 1.2, .8); put(truck(3.8, lambda u: 620+0*u, .6), 96.2, 99.8, -29, 0, .4, 1.4)
k_ = .22; bed = np.where(np.abs(bed) > k_*.6, np.sign(bed)*(k_*.6+k_*.4*np.tanh((np.abs(bed)-k_*.6)/(k_*.4))), bed)
# music: level ridden so the piece sits evenly under the voice; it drops out for a beat before the instalment and in the rain
m = A['music'].copy(); x_ = int(2.5*SR); f_ = np.linspace(0, 1, x_)[:, None]; m2 = np.zeros((N, 2)); L_ = len(m); m2[:min(N, L_)] = m[:N]
if L_ < N: m2[L_-x_:L_] = m[-x_:]*np.sqrt(1-f_)+m[int(4*SR):int(4*SR)+x_]*np.sqrt(f_); r_ = N-L_; m2[L_:] = m[int(4*SR)+x_:int(4*SR)+x_+r_]
m = m2; e = signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)); e = np.sqrt(np.maximum(e, 1e-8)); m = m*(np.clip(.05/e, .3, 3.0))[:, None]; m *= ref/rms(m)*db(-18)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); duck = 1-.32*np.clip(sp/(ref*.45), 0, 1); m *= duck[:, None]; m *= np.minimum(1, (N-np.arange(N))/(1.6*SR))[:, None]; T = np.arange(N)/SR; m *= np.interp(T, [54.2, 54.45, 54.95, 55.6, 60.5, 60.9, 68.0, 68.6], [1, .08, .08, 1, 1, .55, .55, 1])[:, None]
C = [(3.22,'whoosh',-8),(6.38,'whoosh',-9),(8.42,'pop',-6),(10.30,'pop_lo',-5),(10.98,'whoosh',-8),(11.3,'sparkle',-11),(12.9,'horn',-13),(14.03,'swish',-9),(16.0,'whoosh',-10),(19.28,'whoosh',-9),(22.42,'swish',-8),(24.40,'ding',-12),(24.53,'swish',-9),(25.0,'pop',-8),(26.62,'cash',-10),(27.33,'whoosh',-8),(29.68,'sparkle',-12),(30.13,'whoosh',-8),(32.78,'swish',-10),(34.98,'whoosh',-9),(37.5,'ding',-13),(38.43,'whoosh',-9),(38.62,'pop',-7),(38.95,'clank',-10),(39.74,'pop',-7),(40.70,'pop_lo',-6),(41.54,'thud',-5),(42.70,'swish',-8),(42.90,'tick',-6),(43.82,'pop',-7),(45.40,'whoosh',-9),(48.02,'pop_lo',-8),(48.83,'swish',-9),(48.90,'swish',-7),(49.78,'swish',-7),(50.50,'swish',-7),(51.70,'thud',-5),(52.46,'whoosh',-9),(52.90,'chainrun',-4),(53.12,'chainrun',-6),(53.50,'rattle',-2),(54.70,'boom',-4),(56.28,'swish',-9),(58.55,'swish',-9),(59.05,'pop',-7),(60.66,'whoosh',-9),(63.60,'whoosh',-10),(66.16,'boom',-9),(68.22,'whoosh',-9),(71.02,'stamp',-4),(71.06,'ding',-11),(72.88,'whoosh',-9),(74.42,'chainrun',-4),(74.44,'boom',-9),(75.05,'rattle',-4),(75.24,'sparkle',-11),(76.12,'whoosh',-10),(79.83,'swish',-10),(81.52,'cash',-12),(84.46,'whoosh',-9),(86.12,'swish',-8),(87.75,'ding',-12),(88.26,'swish',-9),(88.86,'stamp',-3),(90.24,'stamp',-4),(91.70,'whoosh',-10),(93.6,'horn',-15),(96.22,'whoosh',-9),(96.62,'sparkle',-13)]
C += [(7.36+i*.05, 'thud', -13) for i in range(0, 20, 2)] + [(9.30+i*.054, 'thud', -12) for i in range(20)] + [(22.70+i*.062, 'tick', -8) for i in range(25)] + [(25.20+i*.22, 'thud', -6) for i in range(6)] + [(56.42+i*.19, 'swish', -10) for i in range(9)] + [(69.15+i*.062, 'tick', -8) for i in range(20)] + [(86.36+i*.115, 'pop', -12) for i in range(12)]
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
def add(x, t, g): i = int(t*SR); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
for t, n, g in C: add(LIB[n](), t, g)
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)), 1), 'dB rms, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
sq = lambda x, a, b: 20*np.log10(rms(x[int(a*SR):int(b*SR)])/ref)
print('hits+bed vs speech level, dB, loudest 0.25 s windows:', sorted(((round(sq(hit+bed, t, t+.25), 1), round(t, 2)) for t in np.arange(0, 99.6, .25)), reverse=True)[:8])
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

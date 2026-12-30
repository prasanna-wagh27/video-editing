"""VO + music already in the repo + synthesized effects placed on the word/cut times -> public/mix.wav. run: python3 sound.py"""
import sys, os, json, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); RL = D+'/..'; sys.path.insert(0, D+'/../../scripts'); import sfx_mix as X
SJ = json.load(open(D+'/blender/shots.json')); CUT = SJ['cuts']; WD = SJ['words']; DUR = SJ['dur']; SR = 48000; N = round(DUR*SR); db = lambda g: 10**(g/20); rg = np.random.default_rng(5)
c = lambda s: CUT[s][0]
def w(s, t, end=False): r = [x for x in WD if x[3] == s and x[0].strip("',.-").startswith(t)][0]; return r[2 if end else 1]
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: np.sqrt(np.mean(x**2))+1e-9
flt = lambda x, f, k: signal.sosfiltfilt(signal.butter(2, f, k, fs=SR, output='sos'), x, axis=0)
v = load(D+'/public/vo.wav', 1); vo = np.zeros((N, 2)); vo[:min(N, len(v))] = v[:N]; ref = rms(v[np.abs(v) > .02])
bed = np.zeros((N, 2)); hit = np.zeros((N, 2))
def put(x, a, b, g, off=0, fi=.08, fo=.12):
    n = int((b-a)*SR); y = x[int(off*SR):int(off*SR)+n].copy(); n = len(y); y *= ref/rms(y)*db(g); e = np.minimum(1, np.arange(n)/(fi*SR))*np.minimum(1, (n-np.arange(n))/(fo*SR)); i = int(a*SR); y = y[:N-i]; bed[i:i+len(y)] += y*e[:len(y), None]
def grains(d, n, f, tau=(.002, .009)):   # sizzle, falling flakes
    L = int(d*SR); y = np.zeros(L)
    for _ in range(n): i = int(rg.uniform(0, L-900)); m = int(rg.uniform(200, 880)); y[i:i+m] += rg.normal(size=m)*np.exp(-np.arange(m)/(rg.uniform(*tau)*SR))*rg.uniform(.15, 1)**2
    return np.repeat(flt(y, f, 'band')[:, None], 2, 1)
sizz = lambda d: grains(d, int(420*d), [2500, 11000])+.10*np.repeat(flt(rg.normal(size=int(d*SR)), [3500, 9000], 'band')[:, None], 2, 1)
def scribble(d):
    n = int(d*SR); t = np.arange(n)/SR; y = flt(rg.normal(size=n), [2200, 7500], 'band'); k = np.interp(t, np.linspace(0, d, int(d*22)+2), rg.uniform(.15, 1, int(d*22)+2)); return X.norm(y*k*np.minimum(1, np.minimum(t, d-t)/.02), .4)
def shot(): return X.norm(np.concatenate([X.tick(), np.zeros(1500), X.tick()]), .6)   # camera
def clunk(): t = np.arange(int(.3*SR))/SR; return X.norm(np.sin(2*np.pi*2100*t)*np.exp(-t/.05)+.8*np.sin(2*np.pi*3320*t)*np.exp(-t/.035)+.5*rg.normal(size=len(t))*np.exp(-t/.006), .5)
LIB = dict(X.LIB, shot=shot, clunk=clunk)
cafe = load(RL+'/boring-business/audio/cafe.mp3'); cafe = flt(cafe, 90, 'high')
put(grains(1.0, 1100, [700, 6000]), .22, 1.2, -13, fo=.4)
hiss = lambda d: np.repeat(flt(rg.normal(size=int(d*SR)), [2600, 9500], 'band')[:, None], 2, 1)
bub = lambda d: grains(d, int(26*d), [250, 1100], (.010, .018))
for s, x, o, g in (('s05', 'ब्रँड', 1.5, -15), ('s08', 'स्टीमरमधून', 1.7, -16), ('s13', 'मोमोज', 1.2, -17), ('s14', 'कारण', 2.2, -18), ('s18', 'गव्हाचे', 1.7, -18), ('s23', 'ट्विस्ट', .9, -17), ('s25', 'नाही', 1.6, -17)): put(hiss(o), w(s, x), min(w(s, x)+o, CUT[s][1]+.1), g, fi=.15, fo=.5)
put(sizz(CUT['s19'][1]-c('s19')), c('s19'), CUT['s19'][1], -11); put(sizz(CUT['s20'][1]-c('s20')), c('s20'), CUT['s20'][1], -15); put(bub(CUT['s13'][1]-c('s13')), c('s13'), CUT['s13'][1], -14)
put(cafe, c('s02'), CUT['s02'][1], -21, 2); put(cafe, c('s12'), CUT['s12'][1], -21, 6); put(cafe, c('s28'), CUT['s29'][1], -22, 11); put(cafe, c('s34'), CUT['s34'][1], -23, 20); put(cafe, c('s44'), DUR, -21, 14, .3, 1.2)
# music: evened out, ducked under the voice, stops dead for the twist and again before the big number
m = load(RL+'/bhau-kamavar/audio/music.mp3'); m = np.concatenate([m, m])[:N].copy(); e = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m *= np.clip(.05/e, .3, 3.0)[:, None]; m *= ref/rms(m)*db(-16)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); m *= (1-.35*np.clip(sp/(ref*.45), 0, 1))[:, None]; T = np.arange(N)/SR; a21 = c('s23'); a1 = w('s36', '१')
m *= np.interp(T, [a21-.10, a21, c('s24')-.12, c('s24')+.05], [1, .05, .05, 1])[:, None]; m *= np.interp(T, [a1-.45, a1-.30, a1-.02, a1+.02], [1, .08, .08, 1.15])[:, None]; m *= np.interp(T, [SJ['words'][-1][2], SJ['words'][-1][2]+.25], [1, 1.5])[:, None]*np.minimum(1, (N-np.arange(N))/(1.0*SR))[:, None]
# one move per cut, one accent per event
sw, wh = 'swish', 'whoosh'
C = [(c('s%02d' % k)-.10, n, g) for k, n, g in [(2,wh,-6),(3,sw,-7),(4,wh,-7),(5,sw,-7),(6,wh,-7),(7,sw,-9),(8,wh,-8),(9,sw,-7),(10,wh,-6),(11,sw,-8),(12,wh,-7),(13,sw,-8),(14,sw,-8),(15,wh,-8),(16,sw,-7),(17,wh,-7),(18,sw,-8),(19,sw,-8),(20,sw,-8),(21,wh,-7),(22,sw,-8),(24,wh,-7),(25,sw,-9),(26,wh,-7),(27,sw,-9),(28,wh,-7),(29,sw,-7),(30,wh,-7),(31,wh,-7),(32,sw,-7),(33,wh,-7),(34,sw,-7),(35,wh,-6),(37,sw,-7),(38,wh,-6),(39,sw,-7),(40,wh,-6),(41,sw,-7),(42,sw,-8),(43,wh,-7),(44,wh,-6)]]
rep = lambda t, n, g, k, d: [(t+i*d, n, g) for i in range(k)]
# hook: the dive, the lock, the slam
C += [(0, 'boom', -5), (.20, 'thud', -1), (.24, 'pop_lo', -3), (.30, sw, -4), (c('s02')+.05, 'clunk', -5), (w('s02','गाड्यांवर'), 'clunk', -4), (w('s02','अडकलेत')-.03, 'thud', -1), (w('s02','अडकलेत'), 'clunk', -3)]
t = c('s03')+.40; C += [(t-.25, wh, -4), (t, 'thud', -1), (t+.02, 'boom', -5), (t+.10, 'clunk', -8), (w('s03','फूटमध्ये'), 'sparkle', -11)]
C += rep(c('s04')+.12, 'thud', -8, 6, .16)+[(w('s04','दीड'), 'cash', -5), (w('s04','दीड')+.03, 'thud', -4)]+rep(w('s04','दीड')+.1, 'coin', -13, 6, .08)
t = w('s05','ब्रँड'); C += [(t, 'pop_lo', -5), (t+.05, sw, -5), (w('s05','उभा')+.10, 'thud', -3), (w('s05','उभा')+.25, 'sparkle', -9)]
C += [(c('s06')+.25, 'thud', -4), (w('s06','वाफ')-.05, 'thud', -2), (w('s06','वाफ')+.05, 'sparkle', -11)]+rep(w('s07','अक्षरावर'), 'tick', -8, 12, .035)+[(w('s07','मात्रा')+.16+i*.08, 'pop', -4) for i in range(3)]+[(w('s07','मात्रा')+.4, 'sparkle', -9)]
C += [(c('s08')+.10, 'pop_lo', -8), (w('s08','वाफ'), 'pop', -6)]+[(x+.12, 'pop_lo', -6) for x in np.linspace(c('s09')+.05, w('s09','लक्षात')+.05, 5)]
t = w('s10','नाही'); C += [(t-.2, wh, -5), (t, 'thud', -1), (t+.02, 'boom', -5), (w('s11','काचेचा')-.10, 'thud', -1), (w('s11','काचेचा')-.08, 'boom', -7), (w('s11','काचेचा')+.1, 'sparkle', -11)]
C += [(w('s12','कॉलेज')+.05, 'thud', -5), (w('s12','आयटी')+.05, 'thud', -4), (c('s13')+.2, 'pop_lo', -7), (w('s13','स्टीम'), 'clunk', -10), (w('s14','गरमागरम')-.05, 'clunk', -11), (w('s14','बनताना'), 'pop', -7), (w('s15','विकली')-.05, 'stamp', -2), (w('s15','विकली')+.06, 'cash', -8)]+rep(c('s15')+.1, 'coin', -14, 7, .09)
C += rep(c('s16')+.12, 'pop', -11, 18, .06)+[(w('s16','नाही')-.30, wh, -2), (w('s17','तीनच')-.05, 'stamp', -3)]+[(c('s17')+.12+i*.14, 'pop_lo', -7) for i in range(3)]+[(w('s17','पक्क्या'), 'sparkle', -11), (w('s18','स्टीम'), 'pop', -8)]
C += [(c('s20')+.10+i*.09, 'pop_lo', -7) for i in range(5)]+[(c('s20')+.46, 'thud', -5)]+[(c('s21')+.12+i*.16+.02, 'pop_lo', -5) for i in range(3)]+[(x+.28, 'pop_lo', -3) for x in (c('s22')+.02, w('s22','भाजलेल्या'), w('s22','पुदिन्याची')-.10)]
t = w('s23','ट्विस्ट'); C += [(a21-.02, 'boom', -3), (t+.05, 'thud', -4), (t+.05, 'boom', -7), (t+.15, 'sparkle', -9)]
C += [(c('s24')+.52, 'thud', -5), (w('s25','मैदा'), 'pop_lo', -4), (w('s25','नाही')-.03, 'stamp', -2), (w('s25','वाफ'), 'sparkle', -9), (w('s26','डबीवर'), 'pop_lo', -6), (w('s26','लिहिलेलं'), 'stamp', -2), (c('s27')+.12, 'thud', -5)]+[(w('s27','जपून')+i*.12, 'pop', -5) for i in range(3)]+[(w('s27','खा')-.03, 'thud', -3)]
C += [(c('s28')+.12, 'pop_lo', -7), (w('s28','ऑफिसवाले')-.05, 'pop_lo', -7), (w('s29','काढून')-.05, 'shot', -1), (w('s29','स्टोरी'), 'pop', -5)]+rep(w('s29','स्टोरी')+.08, 'pop', -12, 6, .09)+rep(c('s30')+.25, 'pop', -11, 10, .10)+[(w('s30','फ्रीमध्ये')-.05, 'stamp', -1), (w('s30','फ्रीमध्ये')+.05, 'sparkle', -9)]
C += [(c('s31')+.5, 'thud', -7)]+[(x, 'stamp', -5) for x in np.linspace(c('s32')+.12, w('s32','आठवी')-.05, 7)]+[(w('s32','फ्री'), 'ding', -4), (w('s32','फ्री')+.05, 'sparkle', -8)]+[(c('s33')+.42, 'thud', -5), (w('s33','कॉम्बो'), 'pop_lo', -4), (w('s33','कॉम्बो')+.1, 'sparkle', -11)]+[(x, 'pop_lo', -7) for x in np.linspace(w('s34','चव')+.1, w('s34','तिथेच')+.05, 7)]
C += [(w('s35','८०'), 'tick', -3), (w('s35','६०'), 'tick', -3), (w('s36','४,८००'), 'thud', -3), (w('s36','४,८००')+.03, 'cash', -9), (a1, 'boom', -1), (a1+.02, 'cash', -4)]+[(w('s37', k)+j*.07+.1, 'thud', -5-j) for k in ('भाडं','सामान','पॅकिंग','हेल्परचा') for j in range(3)]
C += [(w('s38','नाही')-.1, 'thud', -1), (w('s38','नाही')-.08, 'boom', -7), (w('s39','परत'), 'ding', -8), (w('s39','कस्टमरचा'), 'ding', -8), (w('s40','ब्रँड')-.05, 'thud', -2), (w('s40','प्लॅन'), 'sparkle', -11), (c('s41')+.12, 'pop_lo', -6), (w('s41','८०'), 'pop_lo', -7), (w('s41','काउंटर')+.1, 'thud', -4), (c('s42')+.14, 'pop_lo', -6), (w('s42','पहिल्या')+.12, 'thud', -5)]+rep(c('s42')+.3, 'coin', -14, 6, .08)
C += [(w('s43','बायोमधल्या')+.1, 'pop', -4), (w('s43','लिंकवर')+.1, 'ding', -6), (w('s44','चेक'), 'pop', -7), (w('s44','फॉलो'), 'pop_lo', -5), (SJ['words'][-1][2]+.30, 'thud', -3), (SJ['words'][-1][2]+.34, 'sparkle', -8)]
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
def add(x, t, g): i = max(0, int(t*SR)); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
for t, n, g in C: add(LIB[n](), t, g)
def printer(a, b, g): 
    for q in np.arange(a, b, .055): add(X.tick(), q, g+rg.uniform(-2, 1))
printer(c('s35')+.05, c('s35')+.7, -13); printer(w('s35','दिवसाला'), w('s35','दिवसाला', True), -14); printer(w('s36','महिन्याचा'), a1-.35, -13); add(scribble(.9), c('s11')+.05, -7); add(scribble(.7), w('s24','भन्नाट'), -7)
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)/ref), 1), 'dB vs speech, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
sq = lambda x, a, b: 20*np.log10(rms(x[int(a*SR):int(b*SR)])/ref); q = hit+bed+m
print('non-voice vs speech, loudest 0.25 s:', sorted(((round(float(sq(q, t, t+.25)), 1), round(float(t), 2)) for t in np.arange(0, DUR-.3, .25)), reverse=True)[:10])
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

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
put(grains(1.2, 1300, [1200, 9000]), w('s01','वडापावचा')-.05, w('s01','वडापावचा')+1.1, -14, fo=.5); put(cafe, c('s02'), CUT['s02'][1], -21, 2); put(sizz(CUT['s12'][1]-c('s10')), c('s10'), CUT['s12'][1], -12); put(cafe, c('s08'), CUT['s09'][1], -23, 6); put(sizz(CUT['s17'][1]-c('s16')), c('s16'), CUT['s17'][1], -19); put(cafe, c('s25'), CUT['s26'][1], -22, 11); put(cafe, c('s29'), CUT['s34'][1], -23, 20); put(cafe, c('s38'), DUR, -21, 14, .3, 1.2)
# music: evened out, ducked under the voice, stops dead for the twist and again before the big number
m = load(RL+'/bhau-kamavar/audio/music.mp3'); m = np.concatenate([m, m])[:N].copy(); e = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m *= np.clip(.05/e, .3, 3.0)[:, None]; m *= ref/rms(m)*db(-16)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); m *= (1-.35*np.clip(sp/(ref*.45), 0, 1))[:, None]; T = np.arange(N)/SR; a21 = c('s20'); a1 = w('s36', '१')
m *= np.interp(T, [a21-.10, a21, c('s21')-.12, c('s21')+.05], [1, .05, .05, 1])[:, None]; m *= np.interp(T, [a1-.45, a1-.30, a1-.02, a1+.02], [1, .08, .08, 1.15])[:, None]; m *= np.interp(T, [SJ['words'][-1][2], SJ['words'][-1][2]+.25], [1, 1.5])[:, None]*np.minimum(1, (N-np.arange(N))/(1.0*SR))[:, None]
# one move per cut, one accent per event
sw, wh = 'swish', 'whoosh'
C = [(c('s%02d' % k)-.10, n, g) for k, n, g in ((2,wh,-6),(3,sw,-7),(4,wh,-7),(5,sw,-7),(6,sw,-8),(7,wh,-8),(8,sw,-7),(9,wh,-7),(10,sw,-8),(11,sw,-8),(12,sw,-8),(13,wh,-7),(14,sw,-7),(15,wh,-7),(16,wh,-6),(17,sw,-7),(18,wh,-7),(19,sw,-7),(21,wh,-7),(22,sw,-8),(23,wh,-8),(24,sw,-8),(25,sw,-7),(26,sw,-7),(27,wh,-6),(28,wh,-6),(29,sw,-7),(30,sw,-8),(31,sw,-8),(32,wh,-7),(33,sw,-7),(34,sw,-7),(35,wh,-6),(37,sw,-7),(38,wh,-6))]
t = w('s01','वडापावचा'); C += [(0, 'boom', -5), (t-.05, 'thud', -1), (t+.30, 'pop_lo', -3), (w('s01','ब्रँड'), 'sparkle', -11)]
t = w('s02','स्पर्धा')+.12; C += [(c('s02')-.10+i*.05, 'pop', -10) for i in range(5)]+[(t+.24+i*.055, 'thud', -4+.5*i) for i in range(5)]+[(t+.30+i*.11, 'clunk', -10) for i in range(3)]+[(w('s02','नाही'), 'stamp', -3)]
C += [(w('s03','नाही')+.02, 'pop_lo', -7), (w('s04','ताजं'), 'pop', -6), (w('s04','स्वच्छता')-.03, 'pop', -6), (w('s04','स्वच्छता')+.2, 'sparkle', -9), (w('s04','झिरो')-.03, 'pop_lo', -4)]
t = w('s05','चटका'); a = c('s05')+.16; C += [(x, 'thud', -3) for x in (a, (a+t)/2, t)]+[(t+.12, 'clunk', -8), (t+.24, 'thud', -5)]
t = w('s06','हिरवी'); C += [(w('s06','काना'), 'ding', -10), (t-.14, sw, -5), (t+.10, 'pop_lo', -3), (t+.14, 'sparkle', -9), (w('s07','वाचताच')+.05, 'pop_lo', -6)]
t = w('s08','नाही')-.05; C += [(t-.2, wh, -5), (t, 'thud', 0), (t+.02, 'boom', -5)]
t = w('s09','काचेचा')-.10; C += [(t, 'thud', -1), (t+.02, 'boom', -7)]+[(w('s09','ओपन')-.12+i*.12, 'clunk', -8) for i in range(3)]
t = w('s10','मोठा'); C += [(t, 'thud', -2), (t+.02, 'clunk', -7), (t+.18, 'clunk', -11)]; C += [(w('s12','डोळ्यासमोर')-.05, 'pop_lo', -7), (w('s13','जास्त')+.10, 'pop', -4), (w('s13','जास्त')+.16, 'cash', -8)]+[(x+.2, 'coin', -14) for x in np.linspace(w('s13','जास्त')-.05, CUT['s13'][1]-.35, 8)]
t = w('s14','नाही')-.16; C += [(c('s14')+.15+i*(w('s14','वीस')+.25-c('s14'))/20, 'pop', -11) for i in range(20)]+[(t-.1, wh, -2), (t+.08, 'thud', -3)]
C += [(w('s15','तीनच')-.05, 'stamp', -3), (c('s16')+.24, 'pop_lo', -5), (c('s17')+.05, 'sparkle', -10), (c('s18')+.36, 'thud', -5), (w('s18','तीन')-.08, 'pop_lo', -5), (w('s18','तीन')+.1, 'sparkle', -11)]+[(c('s19')+.17+i*.22, 'ding', -13) for i in range(6)]
t = w('s20','ट्विस्ट'); C += [(a21-.02, 'boom', -3), (t+.05, 'stamp', -3), (t+.05, 'boom', -5), (t+.15, 'sparkle', -9), (w('s21','तिखटाचा')+.02, 'stamp', 0)]
C += [(c('s22')+.10, 'stamp', -1), (w('s22','झणझणीत')+.02, 'stamp', 0), (w('s22','रडवणारा')+.02, 'stamp', -2), (w('s22','रडवणारा')+.04, 'boom', -7)]+[(x+.07*k, 'pop', -8) for x, n in ((c('s22')+.15, 1), (w('s22','झणझणीत')+.07, 2), (w('s22','रडवणारा')+.07, 3)) for k in range(n)]
C += [(c('s23')+.22, 'thud', -4), (w('s24','आजचं'), 'stamp', -3), (w('s25','तिखट')+.05, 'pop_lo', -3), (w('s25','तिखट')+.12, sw, -4), (w('s26','काढून')+.02, 'shot', -1), (w('s26','स्टोरी'), 'pop', -5), (w('s27','फ्रीमध्ये')-.02, 'stamp', -1), (w('s27','फ्रीमध्ये')+.05, 'sparkle', -9)]+[(w('s26','स्टोरी')+.07+i*.09, 'pop', -12) for i in range(6)]+[(w('s27','मार्केटिंग')-.15+i*.13, 'pop', -11) for i in range(12) if w('s27','मार्केटिंग')-.15+i*.13 < CUT['s27'][1]-.2]
C += [(c('s28')+.05, 'ding', -9)]+[(x, 'pop', -6) for x in np.linspace(w('s29','सगळ्या'), w('s29','ग्रुपवर')+.15, 5)]+[(x, 'tick', -7) for x in np.linspace(c('s30')+.1, w('s30','साडेतीन'), 9)]+[(w('s30','साडेतीन')+.12, 'ding', -6), (w('s31','मेसेज')-.12, sw, -5), (w('s31','मेसेज')-.05, 'ding', -7)]+[(w('s31','मेसेज')+.04+i*.1, 'pop', -7) for i in range(3)]
C += [(c('s32')+.05+i*.16, 'pop', -7) for i in range(3)]+[(w('s32','सव्वाचार')+.1, 'ding', -6), (CUT['s32'][1]-.35, wh, -4), (w('s33','थेट')-.28, 'clunk', -5), (w('s33','थेट')+.02, 'clunk', -8), (w('s33','गेटवर')-.05, 'thud', -3), (w('s33','गेटवर')+.15, 'pop_lo', -5), (w('s34','लोक')-.28, wh, -7)]+[(x, 'thud', -5) for x in np.linspace(w('s34','लोक'), w('s34','तिथूनच')+.10, 5)]
C += [(w('s35','२५'), 'tick', -3), (w('s35','१५०'), 'tick', -3), (w('s36','रोजचे'), 'thud', -3), (w('s36','रोजचे')+.03, 'cash', -9), (a1, 'boom', -1), (a1+.02, 'cash', -4)]+[(w('s37', k)+j*.07+.1, 'thud', -5-j) for k in ('भाडं','तेल','स्टाफचा') for j in range(3)]+[(w('s38','खेळ'), 'sparkle', -12), (SJ['words'][-1][2]+.30, 'thud', -3), (SJ['words'][-1][2]+.34, 'sparkle', -8)]
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
def add(x, t, g): i = max(0, int(t*SR)); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
for t, n, g in C: add(LIB[n](), t, g)
def printer(a, b, g): 
    for q in np.arange(a, b, .055): add(X.tick(), q, g+rg.uniform(-2, 1))
printer(c('s35')+.05, c('s35')+.7, -13); printer(w('s35','दिवसाला'), w('s35','दिवसाला', True), -14); printer(w('s36','महिन्याचा'), a1-.35, -13); add(scribble(.9), c('s09')+.05, -6)
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)/ref), 1), 'dB vs speech, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
sq = lambda x, a, b: 20*np.log10(rms(x[int(a*SR):int(b*SR)])/ref); q = hit+bed+m
print('non-voice vs speech, loudest 0.25 s:', sorted(((round(float(sq(q, t, t+.25)), 1), round(float(t), 2)) for t in np.arange(0, DUR-.3, .25)), reverse=True)[:10])
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

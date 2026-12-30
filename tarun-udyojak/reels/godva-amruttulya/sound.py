"""VO + music already in the repo + synthesized effects placed on the word/cut times -> public/mix.wav. run: python3 sound.py"""
import sys, os, json, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); RL = D+'/..'; sys.path.insert(0, D+'/../../scripts'); import sfx_mix as X
SJ = json.load(open(D+'/blender/shots.json')); CUT = SJ['cuts']; WD = SJ['words']; DUR = SJ['dur']; NV = os.environ.get('NOVO'); MIX = D+('/public/mix_novo.wav' if NV else '/public/mix.wav'); SR = 48000
if NV: DUR = 105.4; WD = SJ['words'] = [x for x in WD if x[3] != 's45']   # client version without the last voice line
N = round(DUR*SR); db = lambda g: 10**(g/20); rg = np.random.default_rng(5)
c = lambda s: CUT[s][0]
def w(s, t, end=False): r = [x for x in WD if x[3] == s and x[0].strip("',.-‘’").startswith(t)][0]; return r[2 if end else 1]
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: np.sqrt(np.mean(x**2))+1e-9
flt = lambda x, f, k: signal.sosfiltfilt(signal.butter(2, f, k, fs=SR, output='sos'), x, axis=0)
v = load(D+'/public/vo.wav', 1); vo = np.zeros((N, 2)); vo[:min(N, len(v))] = v[:N]
if NV: k = int(101.90*SR); vo[k-960:k] *= np.linspace(1, 0, 960)[:, None]; vo[k:] = 0
ref = rms(v[np.abs(v) > .02])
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
def clink(): t = np.arange(int(.5*SR))/SR; return X.norm(sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/d) for f, a, d in ((2350,1,.12),(3910,.7,.08),(5480,.4,.05),(7200,.25,.03))), .45)   # cup on saucer
def bellh(): return X.norm(X.bell(1760, 1.6)+.5*X.bell(2637, 1.6), .6)
def splash_(): n = int(.8*SR); t = np.arange(n)/SR; y = flt(rg.normal(size=n), [500, 5200], 'band')*np.minimum(1, t/.012)*np.exp(-t/.16); return X.norm(y+.5*blub(.8)[:n, 0], .6)
def blub(d, r=26):
    """liquid: many short rising sine drops"""
    L = int(d*SR); y = np.zeros(L+SR)
    for _ in range(int(d*r)): i = int(rg.uniform(0, L)); m = int(rg.uniform(.02, .07)*SR); t = np.arange(m)/SR; f = rg.uniform(380, 1300); y[i:i+m] += np.sin(2*np.pi*(f*t+f*3.5*t*t))*np.sin(np.pi*np.arange(m)/m)**2*rg.uniform(.2, 1)
    return np.repeat(y[:L, None], 2, 1)
pour = lambda d: blub(d, 70)+.22*np.repeat(flt(rg.normal(size=int(d*SR)), [700, 4500], 'band')[:, None], 2, 1)
boil = lambda d: blub(d, 90)+.10*sizz(d)
LIB = dict(X.LIB, shot=shot, clunk=clunk, clink=clink, bell=bellh, splash=splash_)
E_ = lambda s: CUT[s][1]
cafe = load(RL+'/boring-business/audio/cafe.mp3'); cafe = flt(cafe, 90, 'high')
put(cafe, 0, E_('s02'), -24, 2); put(boil(E_('s04')-c('s04')), c('s04'), E_('s04'), -15); put(cafe, c('s05'), E_('s05'), -22, 6); put(cafe, c('s10'), E_('s11'), -22, 9)
a, b = w('s17', 'अर्धा')-.1, E_('s17'); put(pour(b-a), a, b, -11); a, b = w('s18', 'अर्धा')-.1, E_('s18'); put(pour(b-a), a, b, -11); a, b = w('s19', '१६०')-.5, w('s19', 'प्रीमिक्स'); put(grains(b-a, int(1500*(b-a)), [1800, 9000]), a, b, -14)
put(boil(E_('s20')-c('s20')), c('s20'), E_('s20'), -9); put(pour(E_('s21')-c('s21')-.35), c('s21')+.05, E_('s21')-.3, -14); put(cafe, c('s25'), E_('s27'), -22, 11); put(cafe, c('s36'), E_('s40'), -21, 14); put(cafe, c('s45'), DUR, -20, 3, .3, 1.2)
# music: evened out, ducked under the voice, stops dead for the twist and again before the big number
m = load(RL+'/bhau-kamavar/audio/music.mp3'); m = np.concatenate([m, m])[:N].copy(); e = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m *= np.clip(.05/e, .3, 3.0)[:, None]; m *= ref/rms(m)*db(-16)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); m *= (1-.35*np.clip(sp/(ref*.45), 0, 1))[:, None]; T = np.arange(N)/SR; a21 = c('s12'); a1 = w('s31', '१')
m *= np.interp(T, [a21-.10, a21, c('s13')-.12, c('s13')+.05], [1, .05, .05, 1])[:, None]; m *= np.interp(T, [a1-.45, a1-.30, a1-.02, a1+.02], [1, .08, .08, 1.15])[:, None]; m *= np.interp(T, [SJ['words'][-1][2], SJ['words'][-1][2]+.25], [1, 1.5])[:, None]*np.minimum(1, (N-np.arange(N))/(1.0*SR))[:, None]
# one move per cut, one accent per event
sw, wh = 'swish', 'whoosh'
C = [(c('s%02d' % k)-.10, wh if k in (3,5,11,15,19,28,31,36,40,45) else sw, -7) for k in range(2, 46) if k not in (12, 20, 35)]
C += [(.28, 'splash', 2), (.30, 'boom', -7), (w('s01','१५'), 'pop_lo', -5), (.9, 'clink', -10), (w('s02','मस्का'), 'thud', -1), (w('s02','मस्का')+.05, 'pop_lo', -5)]
t = w('s03','१'); C += [(t-.04, 'thud', 0), (t, 'boom', -5), (t+.05, 'cash', -7), (w('s03','येईल'), 'pop_lo', -4)]+[(t+.1+.06*i, 'coin', -14) for i in range(8)]
C += [(x, 'tick', -6) for x in np.linspace(w('s04','चला'), w('s04','हिशोब')+.35, 11)]+[(w('s04','बनवता')-.1+i*.24, 'splash', -9) for i in range(3)]
C += [(x, 'clunk', -11) for x in np.linspace(w('s05','स्वतःचं'), w('s05','सुरू')+.3, 9)]+[(w('s05','सुरू')+.38, 'sparkle', -9)]
t = w('s06','नाही')-.02; C += [(t, 'stamp', 1), (t, 'boom', -6), (t+.24, 'shot', -5)]+[(t+.22+i*.03, 'tick', -9) for i in range(9)]
C += [(x, 'thud', -4) for x in np.linspace(c('s07')+.05, w('s07','करेन')+.10, 6)]+[(w('s07','उद्या')+.1+i*.075, 'pop', -8) for i in range(7)]+[(c('s08')+.05, 'pop_lo', -5)]+[(w('s08','फ्रँचायझी')-.05+i*.085, 'pop', -7) for i in range(7)]
t = w('s09','गोडवा'); C += [(t-.02, 'thud', -1), (t+.14, 'thud', -1), (t+.30, 'thud', 0), (t+.32, 'boom', -6), (w('s09','अमृततुल्य')-.02, 'stamp', -2), (w('s09','अमृततुल्य')+.1, 'sparkle', -9)]
C += [(w('s10', k), 'thud', -3) for k in ('कॉलेज','हॉस्पिटल','ऑफिसजवळ')]; t = w('s11','आकर्षक')+.18; C += [(t, 'thud', 1), (t+.02, 'boom', -3), (t+.05, 'clunk', -8)]
C += [(c('s12')-.02, 'boom', -4), (w('s12','अडचण')-.04, 'boom', 0), (w('s12','अडचण')-.04, 'pop_lo', -3), (w('s13','बदलला')+.15, 'pop_lo', -4), (w('s13','चव')+.22, 'error', -8)]+[(w('s14','ग्राहक')+.1*i, 'pop', -8) for i in range(9)]
t = w('s15','मनःशांती')-.06; C += [(t, 'thud', 0), (t, 'boom', -4), (t+.08, 'sparkle', -6), (w('s15','पुण्याच्या'), 'pop_lo', -6), (c('s16')+.15, 'thud', -4), (c('s16')+.27, 'thud', -4), (w('s16','प्रीमिक्स')+.05, 'thud', -1), (w('s16','प्रीमिक्स')+.1, 'sparkle', -9)]
C += [(w('s17','अर्धा')+.05, 'pop', -7), (w('s17','३८'), 'cash', -6), (w('s18','अर्धा')+.05, 'pop', -7), (w('s19','२६०'), 'pop_lo', -4), (w('s19','प्रीमिक्स')+.0, 'ding', -8), (w('s19','४१'), 'cash', -5)]
C += [(x, 'clink', -13) for x in np.linspace(c('s21')+.05, w('s21','चहा')+.05, 10)]+[(w('s21','१०'), 'pop_lo', -3), (w('s22','दूध'), 'pop', -5), (w('s22','प्रीमिक्सचा'), 'pop', -5), (w('s22','७')-.05, 'stamp', 1), (w('s22','७'), 'boom', -6), (w('s23','१५')-.12, sw, -4), (w('s23','१५')+.05, 'cash', -4)]
C += [(max(w('s24','इतर')-.05, c('s24')+.30)+.25+i*.07, 'coin', -9) for i in range(8)]+[(w('s24','७'), 'coin', -5), (w('s24','शिल्लक'), 'ding', -5), (w('s25','एक')-.05, 'bell', 1), (w('s25','एक')+.08, 'pop_lo', -5), (c('s26')+.05, 'pop_lo', -5)]
t = w('s27','महत्त्वाचा')-.05; C += [(t-.14, sw, -3), (t, 'thud', 1), (t, 'boom', -5)]+[(t+.1+i*.06, 'coin', -10) for i in range(9)]
C += [(w('s28','२००')-.35+i*.045, 'clink', -15) for i in range(14)]+[(w('s28','३,०००')-.05, 'thud', 0), (w('s28','३,०००'), 'cash', -4)]+[(w('s29','५०')-.05+i*.055, 'pop', -13) for i in range(14)]+[(w('s29','२०'), 'pop_lo', -5), (w('s29','१,०००')-.05, 'thud', 0), (w('s29','१,०००'), 'cash', -4)]
t = w('s30','३०'); C += [(w('s30','४,०००')-.05, 'thud', 0), (w('s30','४,०००'), 'cash', -5)]+[(x, 'tick', -7) for x in np.linspace(t+.1, w('s30','संभाव्य')+.3, 15)]
C += [(a1-.05, 'boom', 0), (a1-.05, 'thud', 1), (a1, 'cash', -2)]+[(a1+.1+i*.07, 'coin', -11) for i in range(10)]+[(x, 'swish', -5) for x in np.linspace(w('s32','सर्व'), w('s32','वजा')+.15, 4)]+[(x+.02, 'thud', -7) for x in np.linspace(w('s32','सर्व'), w('s32','वजा')+.15, 4)]
C += [(c('s33')+.22+i*.10, 'thud', -7) for i in range(4)]+[(w('s33','निव्वळ'), 'sparkle', -5), (w('s33','निव्वळ'), 'ding', -7)]+[(x, 'stamp', -5) for x in np.linspace(c('s34')+.10, E_('s34')-.35, 4)]+[(c('s35')+.0, sw, -8), (c('s35')+.38, 'clink', -5), (w('s35','नाद'), 'pop_lo', -5)]
C += [(w('s37','चल'), 'pop_lo', -5), (w('s38','उद्या')+.10, sw, -2), (c('s39')+.05, 'pop_lo', -5), (w('s39','गोडव्यावर'), 'clink', -4), (w('s39','गोडव्यावर')+.12, 'sparkle', -9), (w('s40','ब्रँड')-.05, 'boom', -3), (w('s40','ब्रँड')-.05, 'sparkle', -4)]
C += [(w('s41','स्वतःच्या'), 'pop_lo', -6)]+[(w('s42', k), 'thud', -3) for k in ('ट्रेनिंग','बॅनर्स')]+[(w('s42','मार्गदर्शन')-.25, 'thud', -3), (w('s42','मार्गदर्शन'), 'sparkle', -9), (c('s43')+.45, 'pop_lo', -3), (w('s43','व्हॉट्सॲप'), 'ding', -4), (w('s44','चहा')-.05, 'tick', -2), (w('s44','चहा')+.03, 'tick', -2)]+[(w('s44','चहा')+.1+i*.07, 'pop', -6) for i in range(3)]+[(SJ['words'][-1][2]+.30, 'thud', -3), (SJ['words'][-1][2]+.34, 'sparkle', -7)]
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
def add(x, t, g): i = max(0, int(t*SR)); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
for t, n, g in C: add(LIB[n](), t, g)
def printer(a, b, g): 
    for q in np.arange(a, b, .055): add(X.tick(), q, g+rg.uniform(-2, 1))
add(scribble(.8), w('s11','फक्त')-.05, -6); add(scribble(.8), w('s41','स्वतःच्या')-.1, -9)
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)/ref), 1), 'dB vs speech, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
sq = lambda x, a, b: 20*np.log10(rms(x[int(a*SR):int(b*SR)])/ref); q = hit+bed+m
print('non-voice vs speech, loudest 0.25 s:', sorted(((round(float(sq(q, t, t+.25)), 1), round(float(t), 2)) for t in np.arange(0, DUR-.3, .25)), reverse=True)[:10])
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', MIX], check=True); os.remove(D+'/public/mix_raw.wav')

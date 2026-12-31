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
def pourn(d): n = int(d*SR); t = np.arange(n)/SR; k = np.interp(t, np.linspace(0, d, int(d*16)+2), rg.uniform(.35, 1, int(d*16)+2)); return np.repeat((flt(rg.normal(size=n), [500, 3200], 'band')*k+.6*flt(rg.normal(size=n), [180, 620], 'band')*k[::-1])[:, None], 2, 1)
def crunch(d): return grains(d, int(260*d), [900, 7000], (.004, .016))
Q = lambda s: CUT[s][1]; end = lambda s: Q(s)
def pr(s, a, b, g=-13): put(pourn(b-a), a, b, g, fo=.2)
t = w('s01','ब्रँड')-.05; pr('s01', t, Q('s01'), -11); put(crunch(.7), w('s01','मिसळचा')-.05, w('s01','मिसळचा')+.6, -11, fi=.004, fo=.4); put(crunch(.6), w('s05','कुरकुरीत'), w('s05','कुरकुरीत')+.55, -9, fi=.004, fo=.3); put(crunch(.45), w('s34','कुरकुरीत'), w('s34','कुरकुरीत')+.42, -11, fi=.004, fo=.25)
pr('s13', w('s13','समोरच'), Q('s13')); pr('s23', w('s23','तर्री')-.05, w('s23','ग्लासमध्ये')+.2, -12); put(sizz(Q('s14')-c('s14')), c('s14'), Q('s14'), -15)
for a_, b_, g_, o_ in (('s02','s02',-22,2),('s10','s12',-23,6),('s15','s15',-23,9),('s26','s27',-22,11),('s29','s35',-23,20)): put(cafe, c(a_), Q(b_), g_, o_)
put(cafe, c('s39'), DUR, -21, 14, .3, 1.2)
# music: evened out, ducked under the voice, stops dead for the twist and again before the big number
m = load(RL+'/bhau-kamavar/audio/music.mp3'); m = np.concatenate([m, m])[:N].copy(); e = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m *= np.clip(.05/e, .3, 3.0)[:, None]; m *= ref/rms(m)*db(-16)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); m *= (1-.35*np.clip(sp/(ref*.45), 0, 1))[:, None]; T = np.arange(N)/SR; a21 = c('s22'); a1 = w('s37', '१')
m *= np.interp(T, [a21-.10, a21, c('s23')-.12, c('s23')+.05], [1, .05, .05, 1])[:, None]; m *= np.interp(T, [a1-.45, a1-.30, a1-.02, a1+.02], [1, .08, .08, 1.15])[:, None]; m *= np.interp(T, [SJ['words'][-1][2], SJ['words'][-1][2]+.25], [1, 1.5])[:, None]*np.minimum(1, (N-np.arange(N))/(1.0*SR))[:, None]
# one move per cut, one accent per event
sw, wh = 'swish', 'whoosh'
big = (2,4,10,13,16,22,29,33,39,40,46); C = [(c('s%02d' % k)-.10, wh if k in big else sw, -6 if k in big else -8) for k in range(2, 47) if k not in (18, 19, 20, 37)]
t = w('s01','मिसळचा'); C += [(0, 'boom', -6), (t-.05, 'thud', -2)]
C += [(w('s02','किलोमीटर')+.1, 'pop_lo', -5), (w('s03','जड')-.03, 'thud', 1), (w('s03','जड')-.02, 'boom', -4), (w('s03','जड')+.02, 'clunk', -6), (w('s03','अजिबात')+.10, 'stamp', -2), (c('s04')+.05, 'pop_lo', -4), (w('s04','स्वच्छ')-.03, 'sparkle', -8)]+[(x, 'pop', -11) for x in np.linspace(w('s04','रोजचा'), w('s04','उभा'), 6)]
t = w('s06','ठसका'); a = c('s06')+.25; C += [(x, 'thud', -2) for x in (a, (a+t)/2+.05, t+.05)]+[(t+.06, 'boom', -7), (w('s07','ठ')-.02, 'pop', -7), (w('s07','वाफाळत्या')-.03, 'pop_lo', -3), (w('s07','वाफाळत्या')+.05, 'clunk', -8), (w('s08','हिरवी')-.12, sw, -5), (w('s08','हिरवी')+.08, 'pop_lo', -3), (w('s08','हिरवी')+.12, 'sparkle', -9)]+[(w('s09','ऐकताच')+.12+i*.17, 'pop', -13) for i in range(8)]
t = w('s10','गावठी')+.42; C += [(t-.2, wh, -5), (t, 'thud', 0), (t+.02, 'boom', -5)]
t = w('s11','काचेचा')-.10; C += [(t, 'thud', -1), (t+.02, 'boom', -7)]+[(w('s11','ओपन')-.12+i*.12, 'clunk', -8) for i in range(3)]+[(w('s12', k)-.02, 'pop_lo', -5) for k in ('ऑफिस','कॉलेजजवळ')]
C += [(w('s14','ताजी')-.1, 'clunk', -10)]+[(x, 'coin', -13) for x in np.linspace(c('s15')+.2, Q('s15')-.1, 9)]
t = w('s16','नाही')-.16; C += [(c('s16')+.12+i*(t-.35-c('s16'))/20, 'pop', -11) for i in range(20)]+[(t-.1, wh, -2), (t+.08, 'thud', -3)]
t = w('s17','तीनच'); C += [(t-.05, 'stamp', -2)]+[(t+.16+i*.12, 'pop', -8) for i in range(3)]+[(c(k)+.12, 'thud', -3) for k in ('s18','s19','s20')]+[(w('s20','झणझणीत'), 'sparkle', -9), (w('s20','झणझणीत'), wh, -8)]+[(c('s21')+.17+i*.20, 'ding', -14) for i in range(8)]
t = w('s22','ट्विस्ट'); C += [(a21-.02, 'boom', -3), (t+.04, 'thud', 0), (t+.05, 'clunk', -4), (t+.06, 'boom', -4), (t+.16, 'sparkle', -9)]
C += [(w('s23','ग्लासमध्ये')+.2, 'clunk', -11), (w('s24','टॅग')-.24, sw, -5), (w('s24','टॅग')-.02, 'pop_lo', -3), (w('s25','कोल्हापुरी'), 'stamp', -6)]
t = w('s26','भांडा')-.02; C += [(t, 'clunk', 2), (t+.015, 'ding', -5), (t+.03, 'thud', -4), (t+.1, 'sparkle', -9)]
C += [(w('s27','काढून')+.02, 'shot', -1), (w('s27','स्टोरी'), 'pop', -5)]+[(w('s27','स्टोरी')+.07+i*.09, 'pop', -12) for i in range(5)]+[(w('s28','फ्रीमध्ये')-.02, 'stamp', -1), (w('s28','फ्रीमध्ये')+.05, 'sparkle', -9)]+[(w('s28','मार्केटिंग')-.15+i*.12, 'pop', -11) for i in range(9)]
C += [(c('s29')+.05, 'ding', -9), (w('s30','लॉयल्टी')-.05, 'thud', -1)]+[(x, 'stamp', -6) for x in np.linspace(w('s31','सात')-.03, w('s31','खा')+.12, 7)]+[(w('s31','आठवी')+.07, 'thud', -1), (w('s31','आठवी')+.10, 'sparkle', -5), (w('s31','आठवी')+.12, 'ding', -6)]
C += [(w('s32','रविवारी')-.03, 'pop', -6), (w('s32','फॅमिली')-.35, sw, -5), (w('s32','फॅमिली')-.12, 'pop_lo', -4), (w('s33','प्री')-.03, 'ding', -6), (w('s33','थेट')-.1, wh, -5), (w('s33','घरी'), 'pop_lo', -4)]+[(w('s33','घरी')+.12+i*.08, 'pop', -9) for i in range(3)]
C += [(w('s34','गरम')+.03, 'thud', -3), (w('s34','गरम')+.40, 'clunk', -7), (w('s34','कुरकुरीत')+.02, 'thud', -5)]+[(w('s34','वेगळं')+i*.12, 'ding', -11) for i in range(2)]+[(x, 'thud', -6) for x in np.linspace(w('s35','रोज')-.05, w('s35','आणि')+.15, 6)]+[(w('s35','रविवारी'), 'thud', -1), (w('s35','रविवारी')+.05, 'sparkle', -10)]
C += [(w('s36','८०'), 'tick', -3), (w('s36','६५'), 'tick', -3), (w('s37','रोजचे'), 'thud', -3), (w('s37','५,२००')+.03, 'cash', -9), (a1, 'boom', -1), (a1+.02, 'cash', -4)]+[(w('s38', k)+j*.07+.1, 'thud', -6-j) for k in ('भाडं','फरसाण','मसाले','स्टाफचा') for j in range(3)]
t = w('s39','नाही')-.12; C += [(c('s39')+i*.045, 'pop', -14) for i in range(12)]+[(t, wh, -1), (t+.1, 'clunk', -8), (t+.2, 'thud', -7)]+[(c('s40')+.10+i*.16, 'pop_lo', -9) for i in range(5)]
C += [(w('s41','ब्रँड')-.05, 'thud', -1), (w('s42','मेनू'), 'pop_lo', -6), (w('s42','काउंटर')-.05, 'pop_lo', -3), (w('s42','काउंटर')+.1, 'sparkle', -9), (c('s43'), 'pop_lo', -6), (w('s43','पहिल्या')-.15, sw, -5), (w('s44','बायोमध्ये'), 'pop', -6), (w('s44','चेक')-.03, 'tick', 0), (w('s44','चेक')-.01, 'ding', -7)]+[(x, 'pop', -7) for x in np.linspace(c('s45')-.05, w('s45','आयडियाज'), 7)]
C += [(w('s46','फॉलो')+.05, 'stamp', -2), (w('s46','फॉलो')+.10, 'sparkle', -6), (SJ['words'][-1][2]+.30, 'thud', -3), (SJ['words'][-1][2]+.34, 'sparkle', -8)]
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
def add(x, t, g): i = max(0, int(t*SR)); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
for t, n, g in C: add(LIB[n](), t, g)
def printer(a, b, g): 
    for q in np.arange(a, b, .055): add(X.tick(), q, g+rg.uniform(-2, 1))
printer(c('s36')+.05, c('s36')+.6, -13); printer(w('s36','दिवसाला'), w('s36','दिवसाला', True), -14); printer(w('s37','महिन्याचा'), a1-.35, -13); add(scribble(.9), c('s11')+.05, -6)
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)/ref), 1), 'dB vs speech, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
sq = lambda x, a, b: 20*np.log10(rms(x[int(a*SR):int(b*SR)])/ref); q = hit+bed+m
print('non-voice vs speech, loudest 0.25 s:', sorted(((round(float(sq(q, t, t+.25)), 1), round(float(t), 2)) for t in np.arange(0, DUR-.3, .25)), reverse=True)[:10])
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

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
def shutter(d=w('s12','रिकामा')-w('s12','दुपारचा')+.12):   # roller shutter: metal ratchet
    y = np.zeros(int(d*SR)+4000)
    for q in np.arange(0, d, .034): i = int(q*SR); m = 1600; y[i:i+m] += flt(rg.normal(size=m), [700, 5200], 'band')*np.exp(-np.arange(m)/260)*rg.uniform(.6, 1)
    return X.norm(y, .6)
def shot(): return X.norm(np.concatenate([X.tick(), np.zeros(1500), X.tick()]), .6)   # camera
def clunk(): t = np.arange(int(.3*SR))/SR; return X.norm(np.sin(2*np.pi*2100*t)*np.exp(-t/.05)+.8*np.sin(2*np.pi*3320*t)*np.exp(-t/.035)+.5*rg.normal(size=len(t))*np.exp(-t/.006), .5)
LIB = dict(X.LIB, shot=shot, clunk=clunk, shutter=shutter)
cafe = load(RL+'/boring-business/audio/cafe.mp3'); cafe = flt(cafe, 90, 'high')
put(grains(1.5, 1500, [1200, 9000]), 0, 1.35, -14, fo=.5); put(cafe, c('s07'), CUT['s07'][1], -22, 2); put(cafe, c('s09')+1.2, CUT['s11'][1], -23, 6); put(sizz(CUT['s14'][1]-c('s13')), c('s13'), CUT['s14'][1], -13); put(cafe, c('s15'), CUT['s15'][1], -21, 11); put(cafe, c('s35'), DUR, -21, 14, .3, 1.2)
# music: evened out, ducked under the voice, stops dead for the twist and again before the big number
m = load(RL+'/bhau-kamavar/audio/music.mp3'); m = np.concatenate([m, m])[:N].copy(); e = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m *= np.clip(.05/e, .3, 3.0)[:, None]; m *= ref/rms(m)*db(-16)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); m *= (1-.35*np.clip(sp/(ref*.45), 0, 1))[:, None]; T = np.arange(N)/SR; a21 = c('s21'); a1 = w('s33', '१')
m *= np.interp(T, [a21-.10, a21, w('s22', 'प्रत्येक')-.12, w('s22', 'प्रत्येक')+.05], [1, .05, .05, 1])[:, None]; m *= np.interp(T, [a1-.45, a1-.30, a1-.02, a1+.02], [1, .08, .08, 1.15])[:, None]; m *= np.interp(T, [SJ['words'][-1][2], SJ['words'][-1][2]+.25], [1, 1.5])[:, None]*np.minimum(1, (N-np.arange(N))/(1.0*SR))[:, None]
# one move per cut, one accent per event
C = [(c(k)-.10, n, g) for k, n, g in (('s02','swish',-6),('s03','whoosh',-7),('s04','swish',-7),('s05','whoosh',-7),('s06','swish',-8),('s07','whoosh',-8),('s08','whoosh',-6),('s09','swish',-7),('s10','whoosh',-8),('s11','swish',-8),('s12','swish',-8),('s13','whoosh',-8),('s15','swish',-7),('s16','whoosh',-6),('s17','swish',-7),('s18','swish',-7),('s19','swish',-7),('s20','whoosh',-8),('s23','swish',-8),('s24','swish',-8),('s25','whoosh',-8),('s26','whoosh',-7),('s27','whoosh',-6),('s28','swish',-8),('s29','swish',-8),('s30','swish',-8),('s31','whoosh',-8),('s32','whoosh',-6),('s34','swish',-7),('s35','whoosh',-6))]
C += [(0, 'boom', -5), (w('s01','पोह्यांचा')-.12, 'whoosh', -5), (w('s01','पोह्यांचा')+.02, 'pop_lo', -4), (w('s01','ब्रँड'), 'sparkle', -11), (w('s02','नाही'), 'stamp', -2), (c('s03')+.12, 'pop', -6), (c('s03')+.30, 'pop_lo', -7), (w('s04','६०'), 'thud', -3), (w('s04','गरमागरम')+.1, 'pop', -8), (w('s06','सूर्य'), 'sparkle', -10), (w('s08','नाही')-.14, 'thud', -1), (w('s08','नाही')+.02, 'boom', -6), (w('s09','छोटा'), 'thud', -1), (w('s10','आयटी'), 'pop', -6), (w('s10','कॉलेज'), 'pop', -6), (w('s10','बस'), 'pop', -6), (w('s11','अकरा'), 'ding', -9)]
C += [(c('s05')+.24+i*(w('s05','पहाट')+.06-c('s05')-.24)/2, 'thud', -4+i) for i in range(3)]+[(w('s04','६०')+.25+i*.16, 'tick', -8) for i in range(9)]+[(w('s11','साडेसहा')+i*.075, 'tick', -8) for i in range(12)]
C += [(w('s12','दुपारचा')-.1, 'shutter', -4), (w('s12','रिकामा')+.05, 'clunk', -5), (w('s15','जास्त'), 'cash', -9), (c('s16')+.28, 'pop', -6), (c('s16')+.55, 'clunk', -8), (c('s16')+.85, 'pop', -6), (w('s17','कप'), 'thud', -5), (w('s18','हेवी'), 'clunk', -4), (w('s18','हेवी')+.02, 'thud', -3), (w('s19','तरी'), 'sparkle', -12), (c('s20')+.25, 'pop', -7), (w('s20','त्याच्या'), 'pop', -7), (w('s20','वेळेनुसार')+.12, 'pop', -7), (w('s20','सोय'), 'ding', -9)]
C += [(a21-.02, 'boom', -1), (w('s21','ट्विस्ट'), 'whoosh', -5), (w('s21','ट्विस्ट')+.1, 'sparkle', -9), (w('s24','चहा'), 'ding', -10), (w('s25','काढून')+.02, 'shot', -1), (w('s25','स्टोरी'), 'pop', -6), (w('s25','स्टोरी')+.2, 'pop', -8), (w('s26','फ्रीमध्ये')-.02, 'stamp', -1), (w('s26','फ्रीमध्ये')+.05, 'sparkle', -9), (c('s27')+.60, 'thud', -3), (w('s28','५००'), 'pop_lo', -4), (w('s28','५००')+.05, 'coin', -10), (w('s29','पास')+.12, 'ding', -5), (w('s29','१०'), 'tick', -4), (w('s29','पोहे'), 'thud', -5), (w('s30','नाही')-.02, 'thud', -2), (w('s30','नाही')+.18, 'clunk', -8)]
t0, t1 = w('s28','२०')-.12, w('s28','पोहे', True); C += [(t0+i*(t1-t0)/20, 'pop', -11) for i in range(20)]; C += [(t, 'pop', -7) for t in np.linspace(w('s31','भरलेले'), w('s31','येणारच')+.05, 6)]
C += [(CUT['s26'][0]+.12+i*.05, 'pop', -13) for i in range(10)]+[(w('s32','३०')+.0, 'tick', -4), (w('s32','१२०'), 'tick', -4), (w('s33','३,६००'), 'thud', -3), (w('s33','३,६००')+.03, 'cash', -9), (a1, 'boom', -1), (a1+.02, 'cash', -4)]+[(w('s34', k)+j*.07, 'thud', -5-j) for k in ('भाडं','सामान','पगार') for j in range(3)]+[(w('s35','खेळ'), 'sparkle', -12), (SJ['words'][-1][2]+.30, 'thud', -3), (SJ['words'][-1][2]+.34, 'sparkle', -8), (SJ['words'][-1][2]+.62, 'pop', -4)]
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
def add(x, t, g): i = max(0, int(t*SR)); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
for t, n, g in C: add(LIB[n](), t, g)
def printer(a, b, g): 
    for q in np.arange(a, b, .055): add(X.tick(), q, g+rg.uniform(-2, 1))
printer(c('s32')+.1, w('s32','हिशोब', True), -13); printer(w('s32','सकाळच्या'), w('s32','तासांत', True), -14); printer(w('s33','महिन्याचा'), a1-.35, -13); add(scribble(.9), w('s22','भन्नाट'), -6); add(scribble(.6), w('s09','८०'), -6); add(scribble(.5), c('s09')+.05, -8)
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)/ref), 1), 'dB vs speech, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
sq = lambda x, a, b: 20*np.log10(rms(x[int(a*SR):int(b*SR)])/ref); q = hit+bed+m
print('non-voice vs speech, loudest 0.25 s:', sorted(((round(float(sq(q, t, t+.25)), 1), round(float(t), 2)) for t in np.arange(0, DUR-.3, .25)), reverse=True)[:10])
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

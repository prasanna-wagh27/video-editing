"""VO + music already in the repo + synthesized effects placed on the word/cut times -> public/mix.wav. run: python3 sound.py"""
import sys, os, json, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); RL = D+'/..'; sys.path.insert(0, D+'/../../scripts'); import sfx_mix as X
SJ = json.load(open(D+'/blender/shots.json')); CUT = SJ['cuts']; WD = SJ['words']; DUR = SJ['dur']; SR = 48000; N = round(DUR*SR); db = lambda g: 10**(g/20); rg = np.random.default_rng(5)
c = lambda s: CUT[s][0]
def w(s, t, end=False): r = [x for x in WD if x[3] == s and x[0].strip("',.-!?").startswith(t)][0]; return r[2 if end else 1]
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
def pool(d):
    """water lapping in a pool: slow swells of soft noise with small gurgles"""
    n = int(d*SR); T_ = np.arange(n)/SR; y = np.zeros((n, 2))
    for ch in (0, 1): e = np.interp(T_, np.linspace(0, d, max(3, int(d*3.2))), rg.uniform(.15, 1, max(3, int(d*3.2)))); y[:, ch] = flt(rg.normal(size=n), [260, 1500], 'band')*e**1.6
    for _ in range(int(d*7)):
        i = int(rg.uniform(0, max(1, n-5000))); m_ = min(n-i, int(rg.uniform(1500, 4500))); tt = np.arange(m_)/SR; f = rg.uniform(380, 950); y[i:i+m_] += (np.sin(2*np.pi*(f*tt+f*2.2*tt**2))*np.sin(np.pi*np.arange(m_)/m_)**2*rg.uniform(.02, .09))[:, None]
    return y
def birds(d):
    n = int(d*SR); y = np.zeros((n, 2))
    for _ in range(int(d*1.1)+1):
        t0, f, p = rg.uniform(0, max(.1, d-.6)), rg.uniform(2700, 4600), rg.uniform(.2, .8)
        for q in range(rg.integers(2, 5)): i = int((t0+q*.13)*SR); m_ = min(int(.085*SR), n-i); tt = np.arange(max(0, m_))/SR; s_ = np.sin(2*np.pi*(f*tt+900*np.sin(2*np.pi*13*tt)/80))*np.sin(np.pi*np.arange(len(tt))/max(1, m_))**2; y[i:i+m_, 0] += s_*p; y[i:i+m_, 1] += s_*(1-p)
    return y
def engine(d, up=True): n = int(d*SR); T_ = np.arange(n)/SR; f = 74+(10*T_ if up else -14*T_); ph = np.cumsum(f)/SR; y = sum(np.sin(2*np.pi*ph*k_+k_)/k_ for k_ in (1, 2, 3, 4, 6))+.5*flt(rg.normal(size=n), [90, 900], 'band'); return np.repeat(y[:, None], 2, 1)
def hum(d): n = int(d*SR); T_ = np.arange(n)/SR; return np.repeat((np.sin(2*np.pi*100*T_)+.5*np.sin(2*np.pi*200*T_)+2.2*flt(rg.normal(size=n), [300, 2600], 'band'))[:, None], 2, 1)
def splash(): n = int(.75*SR); T_ = np.arange(n)/SR; return X.norm(flt(rg.normal(size=n), [500, 7000], 'band')*np.minimum(1, T_/.012)*np.exp(-T_/.16)+.5*np.sin(2*np.pi*(190*T_-90*T_**2))*np.exp(-T_/.09), .55)
def blow(): n = int(.8*SR); T_ = np.arange(n)/SR; return X.norm(flt(rg.normal(size=n), [250, 1800], 'band')*np.sin(np.pi*np.minimum(1, T_/.8))**1.4, .5)
LIB.update(splash=splash, blow=blow); E_ = lambda s: CUT[s][1]
crowd = flt(load(RL+'/boring-business/audio/cafe.mp3'), 90, 'high')
cheer = flt(load(RL+'/boring-business/audio/cheer.mp3'), 90, 'high')
for a, b in (('s01','s04'),('s08','s14'),('s19','s25'),('s33','s37')): d = E_(b)-c(a); put(pool(d), c(a), E_(b), -22, fi=.2, fo=.3); put(birds(d), c(a), E_(b), -25, fi=.2, fo=.3)
put(pool(E_('s01')), 0, E_('s01'), -17); put(pool(1.2), c('s23'), E_('s23'), -14); put(cheer, c('s09'), E_('s09'), -13, .3); put(crowd, c('s12'), E_('s12'), -15, 9); put(cheer, w('s20','वा'), E_('s20'), -15, .5)
put(engine(E_('s15')-c('s15')), c('s15'), c('s15')+1.0, -17, fo=.5); put(hum(E_('s18')-c('s18')), c('s18'), E_('s18'), -20); put(engine(E_('s24')-c('s24')), c('s24'), E_('s24'), -17); put(pool(DUR-c('s37')), c('s37'), DUR, -22, fi=.2, fo=1.2)
# music: evened out, ducked under the voice, stops dead for the twist and again before the big number
m = load(RL+'/bhau-kamavar/audio/music.mp3'); m = np.concatenate([m, m])[:N].copy(); e = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m *= np.clip(.05/e, .3, 3.0)[:, None]; m *= ref/rms(m)*db(-16)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); m *= (1-.35*np.clip(sp/(ref*.45), 0, 1))[:, None]; T = np.arange(N)/SR; a1 = w('s28', '₹१८'); a2 = w('s31', 'नफा')
stop = lambda p, g: np.interp(T, *zip(*p))[:, None]
m *= stop([(c('s10')-.05,1),(c('s10'),.05),(w('s10','खरं')-.02,.05),(w('s10','खरं')+.1,1)], 0)          # the cheering stops dead: "but the truth is different"
m *= stop([(a1-.55,1),(a1-.40,.06),(a1-.03,.06),(a1+.02,1.12)], 0); m *= stop([(a2-.05,1),(a2,.05),(c('s32')-.05,.05),(c('s32')+.05,1)], 0)
m *= np.interp(T, [SJ['words'][-1][2], SJ['words'][-1][2]+.25], [1, 1.5])[:, None]*np.minimum(1, (N-np.arange(N))/(1.0*SR))[:, None]
# one move per cut, one accent per event
sw, wh = 'swish', 'whoosh'; U = lambda a, b, n: np.linspace(a, b, n)
C = [(c('s%02d' % k)-.10, (sw, wh)[k in (2,4,6,7,9,12,15,17,20,24,26,28,32,35,36,38)], -7) for k in range(2, 39) if k != 10]
C += [(0, 'boom', -5), (.02, 'splash', -6), (w('s01','₹१')-.02, 'cash', -4), (w('s01','पूल'), 'splash', -9)]
C += [(x, 'pop', -11) for x in U(w('s02','पैसे')-.1, E_('s02')-.15, 9)]+[(c('s03')+.12, 'thud', -5), (w('s03','खरा'), 'thud', -6), (w('s03','हिशोब'), 'tick', -4)]
C += [(c('s04')+.18+i*.13, 'thud', -5) for i in range(4)]+[(w('s04','स्वतःचे'), 'pop_lo', -6), (w('s04','₹५०'), 'cash', -5)]
t = w('s05','कर्ज')+.05; C += [(t, 'thud', 0), (t+.02, 'boom', -4), (t+.04, 'clunk', -8)]
t0 = c('s06')+.10; st = (w('s06','३')+.35-t0)/5; C += [(t0+i*st+.18, 'thud', -2+.3*i) for i in range(5)]+[(t0+4*st+.20, 'boom', -7)]+[(w('s06','पूल')-.1+i*.09, 'pop', -8) for i in range(5)]+[(w('s06','पूल')+.25, 'splash', -8)]
C += [(w('s07','₹१५'), 'cash', -2), (w('s07','₹१५')+.05, 'sparkle', -9)]+[(x, 'tick', -7) for x in U(c('s08')+.12, w('s08','३०')+.22, 22)]+[(w('s08','३०')+.24, 'ding', -5)]
C += [(w('s09','महिन्याला')-.1, 'cash', -4), (w('s09','साडेचार'), 'sparkle', -7)]+[(x, 'coin', -13) for x in U(w('s09','महिन्याला'), E_('s09')-.1, 9)]
t = w('s10','खरं'); C += [(t, 'boom', -2), (t, 'stamp', -5)]+[(t+.028*i, 'tick', -10) for i in range(0, 30, 2)]
t1, t2 = w('s11','सोमवार'), w('s11','गुरुवार'); C += [(t1+.05+(t2-t1+.15)*i/3, 'thud', -5) for i in range(4)]+[(w('s11','रिकामाच'), 'blow', -5)]
C += [(c('s12')+.05, 'splash', -2), (w('s12','वीकेंड'), 'sparkle', -6), (w('s12','वीकेंड'), 'pop_lo', -4), (w('s12','सुट्ट्यांना'), 'splash', -5)]
C += [(x, 'pop', -8) for x in U(w('s13','महिन्याला')-.1, w('s13','१२')+.18, 12)]+[(w('s13','१२')+.2, 'ding', -5)]+[(x, 'thud', -9) for x in U(w('s14','रात्रींचे'), w('s14','₹१')+.3, 18)]+[(w('s14','₹१')-.02, 'cash', -2)]
C += [(c('s15')+.75, 'thud', -7), (c('s15')+.88, 'thud', -7), (w('s15','खर्च'), 'stamp', -2), (c('s16')+.1, 'pop_lo', -6), (w('s16','१५'), 'stamp', -5), (w('s16','₹२७'), wh, -3), (w('s16','₹२७')+.05, 'cash', -6)]
C += [(w('s17','साफसफाई'), 'thud', -4), (w('s17','साफसफाई')+.05, 'splash', -9), (w('s17','लॉन्ड्री'), 'thud', -4), (w('s18','लाईट'), 'thud', -4), (w('s18','₹१५'), 'stamp', -4)]+[(x, 'tick', -10) for x in U(c('s18')+.1, w('s18','लाईट')-.1, 6)]
C += [(c('s19')+.12+i*.07, sw, -8) for i in range(4)]+[(w('s19','₹१')-.02, 'cash', -4), (w('s20','वा'), 'splash', -2), (w('s20','वा')+.05, 'sparkle', -9)]+[(x, 'stamp', -3) for x in U(w('s21','फिक्स'), w('s21','चुकत')+.12, 4)]
C += [(w('s22','₹२५')+i*.06, 'thud', -7) for i in range(5)]+[(w('s22','₹२५'), 'cash', -7), (w('s23','केमिकल'), 'splash', -4), (w('s24','₹१८'), 'cash', -6), (c('s25')+.16, 'thud', -5), (w('s25','वायफाय'), 'ding', -8), (w('s25','किरकोळ'), 'thud', -4), (w('s25','किरकोळ')+.05, 'clunk', -7), (w('s25','किरकोळ')+.2, 'clunk', -9), (w('s25','₹१२'), 'cash', -7)]
t = w('s26','₹६५')-.02; C += [(t-.2, wh, -3), (t, 'thud', 2), (t+.01, 'boom', 0), (t+.03, 'clunk', -5)]+[(x, 'tick', -4) for x in U(c('s27')+.12, w('s27','व्हिला')+.05, 7)]
C += [(w('s28','फक्त')+.02, 'thud', -6), (w('s28','फक्त')+.12, 'thud', -6), (a1, 'boom', -2), (a1, 'stamp', -4)]+[(c('s29')+.08, 'thud', -7)]+[(w('s29','परीक्षांच्या')+i*.1, 'thud', -5) for i in range(3)]+[(w('s30','बुकिंग')+.05+.085*i, 'pop_lo', -6) for i in range(6)]
C += [(a2+.10, 'blow', 0), (a2+.18, 'clunk', -8), (w('s32','₹५१'), 'boom', -2), (w('s32','₹५१'), 'stamp', -3)]+[(x, sw, -12) for x in U(w('s32','खिशातून'), w('s32','भरावे')+.3, 9)]
C += [(w('s33','कर्ज')+.06, 'stamp', 1), (w('s33','कर्ज')+.08, 'boom', -6), (w('s33','फिटलं'), 'sparkle', -6), (c('s34')+.08, 'pop_lo', -6)]+[(x, 'ding', -7) for x in U(w('s34','डायरेक्ट'), w('s34','यायला')+.2, 4)]
C += [(x, 'thud', -8) for x in U(c('s35')+.2, w('s35','₹१')+.15, 11)]+[(w('s35','₹१')-.02, 'cash', -1), (w('s35','₹१')+.03, 'sparkle', -6)]+[(x, 'thud', -5) for x in U(w('s36','जमिनीची'), w('s36','वाढते'), 4)]+[(w('s36','वाढते')+.1, 'sparkle', -8)]
C += [(w('s37','लूकचा'), 'pop_lo', -7)]+[(x, 'pop', -8) for x in U(w('s38','वर्षभर'), w('s38','बुकिंगचा')+.25, 12)]+[(WD[-1][2]+.30, 'thud', -3), (WD[-1][2]+.34, 'sparkle', -7)]
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
def add(x, t, g): i = max(0, int(t*SR)); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
for t, n, g in C: add(LIB[n](), t, g)
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)/ref), 1), 'dB vs speech, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
sq = lambda x, a, b: 20*np.log10(rms(x[int(a*SR):int(b*SR)])/ref); q = hit+bed+m
print('non-voice vs speech, loudest 0.25 s:', sorted(((round(float(sq(q, t, t+.25)), 1), round(float(t), 2)) for t in np.arange(0, DUR-.3, .25)), reverse=True)[:10])
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

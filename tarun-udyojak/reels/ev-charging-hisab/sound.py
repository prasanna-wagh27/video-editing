"""VO + music and beds already in the repo + synthesized effects on the word/cut times -> public/mix.wav (-14 LUFS). run: python3 sound.py"""
import sys, os, json, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); RL = D+'/..'; sys.path.insert(0, D+'/../../scripts'); import sfx_mix as X
SJ = json.load(open(D+'/blender/shots.json')); CUT = SJ['cuts']; DUR = SJ['dur']; SR = 48000; N = round(DUR*SR); db = lambda g: 10**(g/20); rg = np.random.default_rng(5); c = lambda s: CUT[s][0]
def w(s, t, end=False): r = [x for x in SJ['words'] if x[3] == s and t in x[0]][0]; return r[2 if end else 1]
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: np.sqrt(np.mean(x**2))+1e-9
flt = lambda x, f, k: signal.sosfiltfilt(signal.butter(2, f, k, fs=SR, output='sos'), x, axis=0)
v = load(D+'/audio/vo.mp3', 1); vo = np.zeros((N, 2)); vo[:min(N, len(v))] = v[:N]; ref = rms(v[np.abs(v) > .02]); bed = np.zeros((N, 2)); hit = np.zeros((N, 2))
def put(x, a, b, g, off=0, fi=.10, fo=.15):
    n = int((b-a)*SR); x = np.concatenate([x]*max(1, int(np.ceil((off*SR+n)/len(x))))); y = x[int(off*SR):int(off*SR)+n].copy(); n = len(y); y *= ref/rms(y)*db(g); e = np.minimum(1, np.arange(n)/(fi*SR))*np.minimum(1, (n-np.arange(n))/(fo*SR)); i = max(0, int(a*SR)); y = y[:N-i]; bed[i:i+len(y)] += y*e[:len(y), None]
def grains(d, n, f, tau=(.002, .009)):
    L = int(d*SR); y = np.zeros(L)
    for _ in range(n): i = int(rg.uniform(0, L-900)); m = int(rg.uniform(200, 880)); y[i:i+m] += rg.normal(size=m)*np.exp(-np.arange(m)/(rg.uniform(*tau)*SR))*rg.uniform(.15, 1)**2
    return np.repeat(flt(y, f, 'band')[:, None], 2, 1)
def bubbles(d, n):
    """boiling pot / water: short rising sines"""
    L = int(d*SR); y = np.zeros(L)
    for _ in range(n): m = int(rg.uniform(.03, .09)*SR); i = int(rg.uniform(0, max(1, L-m))); t = np.arange(m)/SR; f = rg.uniform(280, 900); y[i:i+m] += (np.sin(2*np.pi*(f*t+f*4*t*t))*np.exp(-t/.022)*rg.uniform(.2, 1))[:L-i]
    return np.repeat(y[:, None], 2, 1)
crunch = lambda: X.norm(grains(.22, 60, [900, 8000], (.002, .012))[:, 0], .6)
plop = lambda: X.norm(bubbles(.16, 7)[:, 0], .6)
paper = lambda: X.norm(grains(.20, 90, [1800, 9000], (.001, .006))[:, 0], .5)
LIB = dict(X.LIB, crunch=crunch, plop=plop, paper=paper)
cafe = flt(load(RL+'/boring-business/audio/cafe.mp3'), 90, 'high'); tempo = load(RL+'/boring-business/audio/tempo.mp3')
def road(d, seed=1):
    """far highway: low rush with cars passing"""
    r = np.random.default_rng(seed); L = int(d*SR); t = np.arange(L)/SR; y = flt(r.normal(size=(L, 2)), [90, 900], 'band'); e = np.full(L, .35)
    for _ in range(int(d/2.2)+1): e += r.uniform(.4, 1)*np.exp(-((t-r.uniform(0, d))/r.uniform(.35, .7))**2)
    return y*e[:, None]
def hum(d, f=100):
    """charger: transformer hum and fan"""
    t = np.arange(int(d*SR))/SR; y = sum(np.sin(2*np.pi*f*k*t)/k**1.2 for k in (1, 2, 3, 5)); return np.repeat((y+flt(rg.normal(size=len(t)), [500, 2500], 'band')*.8)[:, None], 2, 1)
def drive(d): L = int(d*SR); t = np.arange(L)/SR; f = 420+40*np.sin(t*2); return flt(rg.normal(size=(L, 2)), [120, 1400], 'band')+.05*np.sin(2*np.pi*np.cumsum(f)/SR)[:, None]
R_ = road(DUR, 4)
def bg(a, b, g=-19): put(R_, c(a), CUT[b][1], g, c(a))
bg('s01','s07'); bg('s09','s18'); bg('s21','s23',-20); bg('s27','s34',-19); bg('s35','s36',-20); bg('s38','s39',-20)
[put(hum(CUT[s][1]-c(s)), c(s), CUT[s][1], g) for s, g in (('s08',-19),('s10',-20),('s15',-15),('s19',-15),('s29',-17))]; put(drive(CUT['s24'][1]-c('s24')), c('s24'), CUT['s24'][1], -11); put(cafe, c('s33'), CUT['s33'][1], -13, 5); put(cafe, c('s35'), CUT['s35'][1], -13, 8); put(tempo, c('s34'), CUT['s34'][1], -15)
m = load(RL+'/bhau-kamavar/audio/music.mp3'); m = np.concatenate([m]*(N//len(m)+1))[:N].copy(); e = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m *= np.clip(.05/e, .3, 3.0)[:, None]; m *= ref/rms(m)*db(-16)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); dk = np.clip(sp/(ref*.45), 0, 1); m *= (1-.35*dk)[:, None]; T = np.arange(N)/SR
for a, b in ((w('s10','वीस')-.35, w('s10','वीस')-.02), (c('s19')-.05, w('s19','खरा')), (w('s23','एक')-.25, w('s23','एक')-.02)): m *= np.interp(T, [a-.08, a, b, b+.06], [1, .08, .08, 1])[:, None]
last = SJ['words'][-1][2]; m *= np.interp(T, [last, last+.3, DUR-.7, DUR], [1, 1.7, 1.7, 0])[:, None]
ks = list(CUT); ls = lambda a, b, n: np.linspace(a, b, n); E_ = lambda s: CUT[s][1]
C = [(CUT[k][0]-.10, 'swish', -15) for i, k in enumerate(ks) if i and i % 2 == 0]                       # quiet air on every second cut
C += [(w(s, q)-.02, 'thud', g) for s, q, g in (('s08','नऊ',-7),('s10','वीस',-5),('s11','पहिला',-5),('s12','साठ',-7),('s13','आठ',-5),('s14','कनेक्शन',-8),('s15','ट्रान्सफॉर्मर',-8),('s16','शेडचा',-8),('s17','पंधरा',-3),('s18','जागेचा',-6),('s19','खरा',-3),('s21','एकोणतीस',-5),('s23','एक',-3),('s27','दोन',-6),('s29','मेंटेनन्स',-8),('s30','जागेचं',-8),('s31','दमछाक',-5),('s32','कमावतायत',-6),('s35','चहा',-7),('s36','रिकामा',-6),('s37','पाच',-3),('s40','घरीच',-7))]
C += [(w('s17','पंधरा'), 'boom', -10), (w('s23','एक'), 'boom', -11), (w('s19','खरा'), 'boom', -10), (0, 'boom', -10)]
C += [(c('s05')+.05, 'click', -7), (w('s05','अडकवून'), 'click', -6), (w('s05','अडकवून')+.03, 'coin', -14), (w('s06','भारी'), 'ding', -13), (c('s09')+.3, 'click', -12), (E_('s12')-.18, 'thud', -5)]
C += [(c('s17')-.2+i*.052, 'paper', -15) for i in range(24)]+[(w('s17','पंधरा')+.05, 'cash', -11), (w('s13','आठ')+.05, 'cash', -13), (c('s20')+.05, 'paper', -9)]
C += [(c('s14')+.1, 'click', -9), (c('s29')+.05, 'click', -9), (c('s29')+.3, 'click', -11), (c('s28')+.15, 'click', -10), (w('s28','कमिशन'), 'ding', -13), (c('s30')+.08, 'paper', -10)]+[(c('s31')+.05+.13*i, 'paper', -10) for i in range(5)]
C += [(t+.03, 'paper', -7) for t in ls(c('s37')+.30, w('s37','सहा')+.02, 5)]+[(w('s39','चार्जर'), 'click', -4), (w('s39','चार्जर')+.12, 'ding', -12), (E_('s40')-2.6, 'ding', -11)]
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
def add(x, t, g): i = max(0, int(t*SR)); x = x[:max(0, N-i)]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
for t, n, g in C: add(LIB[n](), t, g)
mix = vo+bed*(1-.25*dk)[:, None]+hit+m; q = hit+bed+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)/ref), 1), 'dB vs speech, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
sq = lambda x, a, b: 20*np.log10(rms(x[int(a*SR):int(b*SR)])/ref); print('non-voice vs speech, loudest 0.25 s:', sorted(((round(float(sq(q, t, t+.25)), 1), round(float(t), 2)) for t in np.arange(0, DUR-3, .25)), reverse=True)[:10])
X.write(D+'/public/mix_raw.wav', mix*.5); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

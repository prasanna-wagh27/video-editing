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
cafe = flt(load(RL+'/boring-business/audio/cafe.mp3'), 90, 'high'); tempo = load(RL+'/boring-business/audio/tempo.mp3'); shop = load(RL+'/bhau-kamavar/audio/shop.mp3')
def hum(d): t = np.arange(int(d*SR))/SR; y = sum(np.sin(2*np.pi*f*t+k)*g for k, (f, g) in enumerate(((50, .5), (100, 1), (150, .35), (200, .25))))*(1+.1*np.sin(2*np.pi*.7*t))+flt(rg.normal(size=len(t)), [200, 1200], 'band')*.7; return np.repeat(y[:, None], 2, 1)
for s_, e_, x, g, o in (('h3','h3',tempo,-17,0),('b7','b7',cafe,-15,2),('c1','c2',cafe,-18,9),('c4','c4',None,-15,0),('d1','d1',cafe,-13,5),('d5','d5',cafe,-14,14),('f4','f4',None,-13,0),('f6','f6',cafe,-16,20),('g3','g3',shop,-18,2),('j2','j2',cafe,-16,3),('l1','l2',cafe,-13,8),('n3','n3',cafe,-15,16)): a_, b_ = CUT[s_][0], CUT[e_][1]; put(hum(b_-a_+.1) if x is None else x, a_, b_, g, o)
put(tempo, c('l2'), CUT['l2'][1], -15, 1)
m = load(RL+'/bhau-kamavar/audio/music.mp3'); m = np.concatenate([m]*(N//len(m)+1))[:N].copy(); e = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m *= np.clip(.05/e, .3, 3.0)[:, None]; m *= ref/rms(m)*db(-16)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); dk = np.clip(sp/(ref*.45), 0, 1); m *= (1-.35*dk)[:, None]; T = np.arange(N)/SR
for a, b in ((c('e1')-.05, w('e1','गंमत')), (w('g5','एक')-.35, w('g5','एक')-.02), (c('j2')-.05, CUT['j2'][1]-.2), (w('m3','शहाण्णव')-.35, w('m3','शहाण्णव')-.02)): m *= np.interp(T, [a-.08, a, b, b+.06], [1, .08, .08, 1])[:, None]
last = SJ['words'][-1][2]; m *= np.interp(T, [last, last+.3, DUR-.7, DUR], [1, 1.7, 1.7, 0])[:, None]
ks = list(CUT); ls = lambda a, b, n: np.linspace(a, b, n); E_ = lambda s: CUT[s][1]
C = [(CUT[k][0]-.10, 'swish', -15) for i, k in enumerate(ks) if i and i % 2 == 0]                       # quiet air on every second cut
C += [(w(s, q)-.02, 'thud', g) for s, q, g in (('h1','पंधरा',-7),('h2','पंधरा',-3),('h4','नाही',-5),('b1','पन्नास',-7),('b2','बंदी',-4),('b9','अडीच',-3),('c6','पन्नास',-6),('c8','तीन',-3),('d2','दीड',-7),('d4','पंचेचाळीस',-4),('e3','दहा',-7),('e5','साडेचार',-5),('f2','एक',-6),('f5','एक',-6),('f8','तेरा',-5),('f9','एक',-6),('f10','पंचवीस',-7),('g1','तीन',-5),('g5','एक',-2),('i1','तीन',-7),('i4','पावणेदोन',-5),('k1','लायसन्सची',-7),('k5','वाढू',-6),('l1','लोकेशन',-6),('l3','चार',-6),('l4','एक',-4),('l6','बारा',-6),('l7','चार',-6),('l8','आठ',-4),('m2','चौदा',-6),('m3','शहाण्णव',-2))]
C += [(0, 'boom', -10)]+[(w(s, q), 'boom', -11) for s, q in (('h2','पंधरा'),('b9','अडीच'),('c8','तीन'),('g5','एक'),('m3','शहाण्णव'))]
C += [(w(s, q)+.05, 'cash', g) for s, q, g in (('b9','अडीच',-12),('d4','पंचेचाळीस',-12),('e5','साडेचार',-14),('l4','एक',-12),('l8','आठ',-12),('m3','शहाण्णव',-10),('i4','पावणेदोन',-13))]
C += [(c('h1')+i*.06, 'paper', -14) for i in range(12)]+[(c('b8')-.1+i*.10, 'paper', -14) for i in range(11)]+[(c('d2')+i*.11, 'paper', -13) for i in range(9)]+[(t, 'paper', -15) for t in ls(c('d6')+.05, E_('d6')-.1, int((E_('d6')-c('d6'))/.075))]
C += [(t, 'click', -14) for t in ls(c('d3')+.02, w('d3','दिवसांत')+.2, 16)]+[(w('b4','मंजुरीने')+.12, 'thud', -3), (w('b6','हस्तांतरित')+.1, 'paper', -7), (c('b2')+.10, 'coin', -11), (c('k2')+.08, 'coin', -13), (c('c8')+.10, 'coin', -12), (c('c7')+.10, 'ding', -15)]
C += [(c('c5')-.1+i*.07, 'coin', -19) for i in range(22)]+[(t, 'coin', -17) for t in ls(c('e1')+.1, E_('e1')-.2, 4)]+[(t, 'tick', -9) for t in ls(c('f4')+.05, E_('f4')-.1, 9)]+[(t, 'tick', -10) for t in ls(c('b1')+.05, E_('b1')-.1, 7)]
C += [(w(s, q)+.06*i, 'paper', -11) for s, q, n in (('f2','एक',2),('f5','एक',2),('f9','एक',2),('f10','पंचवीस',5),('l7','चार',8)) for i in range(n)]+[(w('e4','विक्रीमधून')-.1+.07*i, 'paper', -13) for i in range(10)]
C += [(t, 'paper', -13) for t in ls(c('k5')+.1, w('k5','वाढू')+.2, 12)]+[(t, 'paper', -13) for t in ls(c('k3')+.1, w('k3','मागणी')+.2, 8)]+[(w('l3','चार')-.15+.08*i, 'paper', -11) for i in range(5)]+[(c('f3')+.05, 'paper', -10), (c('f7')+.05, 'paper', -11), (c('i2')+.05, 'paper', -11), (c('g1')+.05, 'paper', -11), (c('i3')+.15, 'coin', -15)]
C += [(E_('n3')-2.3, 'ding', -12)]
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
def add(x, t, g): i = max(0, int(t*SR)); x = x[:max(0, N-i)]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
for t, n, g in C: add(LIB[n](), t, g)
mix = vo+bed*(1-.25*dk)[:, None]+hit+m; q = hit+bed+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)/ref), 1), 'dB vs speech, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
sq = lambda x, a, b: 20*np.log10(rms(x[int(a*SR):int(b*SR)])/ref); print('non-voice vs speech, loudest 0.25 s:', sorted(((round(float(sq(q, t, t+.25)), 1), round(float(t), 2)) for t in np.arange(0, DUR-3, .25)), reverse=True)[:10])
X.write(D+'/public/mix_raw.wav', mix*.5); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

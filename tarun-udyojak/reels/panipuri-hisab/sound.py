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
cafe = flt(load(RL+'/boring-business/audio/cafe.mp3'), 90, 'high'); rain = load(RL+'/jcb-hisab/audio/rain.mp3'); clap = load(RL+'/jcb-hisab/audio/clap.mp3'); tempo = load(RL+'/boring-business/audio/tempo.mp3'); shop = load(RL+'/bhau-kamavar/audio/shop.mp3')
put(cafe, 0, c('s05'), -17); put(cafe, c('s07'), c('s08'), -13, 5); put(shop, c('s13'), c('s14'), -17); put(bubbles(2.0, 90), c('s14'), c('s15'), -16); put(bubbles(.8, 40), c('s15'), c('s16'), -13); put(cafe, c('s21'), c('s23'), -20, 3); put(tempo, w('s23','मंडईची')-.2, c('s24'), -15); put(cafe, c('s27'), c('s28'), -14, 8)
put(rain, w('s28','पाऊस')-.7, c('s33'), -12, 0, .35, .25); put(clap, c('s33'), c('s34'), -17); put(cafe, c('s36'), c('s37'), -15, 11); put(rain, c('s41'), w('s41','उभं')+.1, -15, 3)
m = load(RL+'/bhau-kamavar/audio/music.mp3'); m = np.concatenate([m]*(N//len(m)+1))[:N].copy(); e = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m *= np.clip(.05/e, .3, 3.0)[:, None]; m *= ref/rms(m)*db(-16)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); dk = np.clip(sp/(ref*.45), 0, 1); m *= (1-.35*dk)[:, None]; T = np.arange(N)/SR
for a, b in ((c('s11')-.05, w('s11','फक्त')), (w('s26','पन्नास')-.35, w('s26','पन्नास')-.02), (c('s39')-.1, w('s39','सांगा'))): m *= np.interp(T, [a-.08, a, b, b+.06], [1, .08, .08, 1])[:, None]
last = SJ['words'][-1][2]; m *= np.interp(T, [last, last+.3, DUR-.7, DUR], [1, 1.7, 1.7, 0])[:, None]
ks = list(CUT); ls = lambda a, b, n: np.linspace(a, b, n); E_ = lambda s: CUT[s][1]
C = [(CUT[k][0]-.10, 'swish', -15) for i, k in enumerate(ks) if i and i % 2 == 0]                       # quiet air on every second cut
C += [(w(s, q)-.02, 'thud', g) for s, q, g in (('s04','पाच',-8),('s08','सहा',-6),('s10','दीड',-4),('s19','बारा',-7),('s20','साठ',-4),('s21','अठरा',-6),('s22','पंधरा',-6),('s24','सात',-6),('s26','पन्नास',-3),('s32','तीस',-6),('s33','लाखो',-6),('s38','चौदा',-7),('s40','चाळीस',-6),('s41','पन्नास',-3))]
C += [(w('s10','दीड'), 'boom', -11), (w('s26','पन्नास'), 'boom', -10), (0, 'boom', -10), (w('s01','सात'), 'ding', -10)]
C += [(t, 'tick', -8) for t in ls(.05, E_('s01')-.1, 4)]+[(t, 'tick', -8) for t in ls(w('s11','पाच'), w('s11','दहाच'), 9)]+[(w('s11','दहाच')+.1, 'ding', -11)]+[(t, 'tick', -10) for t in ls(c('s25')+.1, w('s25','राबून'), 14)]+[(t, 'tick', -8) for t in ls(c('s28')+.05, w('s28','वाजता'), 4)]
C += [(w('s03','डिग्री')+.16, 'thud', -8), (w('s03','डिग्री')+.17, 'coin', -18)]
C += [(c('s04')+i*.11, 'paper', -14) for i in range(17)]+[(t, 'click', -14) for t in ls(c('s09')+.05, w('s09','दिवस'), 25)]+[(t, 'coin', -19) for t in ls(c('s07'), w('s07','लोक'), 14)]
C += [(c('s10')-.2+i*.055, 'paper', -15) for i in range(15)]+[(w('s10','दीड')+.05, 'cash', -12), (w('s26','पन्नास')+.05, 'cash', -11), (w('s08','सहा')+.05, 'cash', -14)]
C += [(c('s15')+.2+k*.13, 'plop', -9) for k in range(4)]+[(c('s16')-.02+i*.055, 'crunch', -17) for i in range(16)]+[(t, 'paper', -13) for t in ls(w('s17','प्रत्येक')-.1, E_('s17')-.15, 11)]
C += [(w('s19', q), 'click', -11) for q in ('पुरी','रगडा','मसाले','गॅस','द्रोण')]+[(w('s20','साठ')+.05*i, 'paper', -13) for i in range(6)]+[(w('s24','सात')+.1, 'paper', -10), (w('s21','भाडं'), 'click', -11), (w('s22','पगार'), 'paper', -11), (w('s23','वाया')+.05, 'crunch', -9)]
C += [(w('s26','हातात')+.05+i*.1, 'paper', -11) for i in range(5)]+[(w('s31','भाडं'), 'paper', -10), (w('s31','पगार'), 'paper', -10)]+[(c('s34')+.1+i*.33, 'crunch', -14) for i in range(7)]+[(c('s39')+.1, 'crunch', -11)]
C += [(E_('s41')-3.0, 'ding', -12)]
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
def add(x, t, g): i = max(0, int(t*SR)); x = x[:max(0, N-i)]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
for t, n, g in C: add(LIB[n](), t, g)
mix = vo+bed*(1-.25*dk)[:, None]+hit+m; q = hit+bed+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)/ref), 1), 'dB vs speech, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
sq = lambda x, a, b: 20*np.log10(rms(x[int(a*SR):int(b*SR)])/ref); print('non-voice vs speech, loudest 0.25 s:', sorted(((round(float(sq(q, t, t+.25)), 1), round(float(t), 2)) for t in np.arange(0, DUR-3, .25)), reverse=True)[:10])
X.write(D+'/public/mix_raw.wav', mix*.5); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

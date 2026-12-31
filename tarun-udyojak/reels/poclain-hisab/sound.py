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
v = load(D+'/public/vo.mp3', 1); vo = np.zeros((N, 2)); vo[:min(N, len(v))] = v[:N]; ref = rms(v[np.abs(v) > .02])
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
def diesel(d, rev=None):
    """excavator: diesel knock, track and pump rumble, hydraulic whine that follows the load"""
    n = int(d*SR); T_ = np.arange(n)/SR; L_ = np.interp(T_, np.linspace(0, d, max(4, int(d*2.5))), rg.uniform(.35, 1, max(4, int(d*2.5)))) if rev is None else np.interp(T_, *rev); f = 58+16*L_; ph = np.cumsum(f)/SR; y = sum(np.sin(2*np.pi*ph*q+q)/q**.8 for q in (1, 2, 3, 4, 6))*(.75+.25*np.sin(2*np.pi*ph/2)); y += .7*flt(rg.normal(size=n), [80, 700], 'band')*2+.10*L_*np.sin(2*np.pi*np.cumsum(620+260*L_)/SR); return np.repeat(y[:, None], 2, 1)
def hum(d): n = int(d*SR); T_ = np.arange(n)/SR; return np.repeat((np.sin(2*np.pi*100*T_)+.5*np.sin(2*np.pi*200*T_)+2.2*flt(rg.normal(size=n), [300, 2600], 'band'))[:, None], 2, 1)
def splash(): n = int(.75*SR); T_ = np.arange(n)/SR; return X.norm(flt(rg.normal(size=n), [500, 7000], 'band')*np.minimum(1, T_/.012)*np.exp(-T_/.16)+.5*np.sin(2*np.pi*(190*T_-90*T_**2))*np.exp(-T_/.09), .55)
def blow(): n = int(.8*SR); T_ = np.arange(n)/SR; return X.norm(flt(rg.normal(size=n), [250, 1800], 'band')*np.sin(np.pi*np.minimum(1, T_/.8))**1.4, .5)
LIB.update(splash=splash, blow=blow); E_ = lambda s: CUT[s][1]
def pour(): return X.norm(grains(1.0, 900, [150, 2600], (.004, .02))[:, 0]*np.interp(np.arange(SR)/SR, [0,.06,.4,1], [0,1,.7,0]), .55)
def scrape(): n = int(.7*SR); T_ = np.arange(n)/SR; return X.norm(flt(rg.normal(size=n), [900, 5200], 'band')*np.sin(np.pi*T_/.7)*(.55+.45*np.sin(2*np.pi*31*T_)), .5)
def hiss(): n = int(1.0*SR); T_ = np.arange(n)/SR; return X.norm(flt(rg.normal(size=n), [1800, 11000], 'band')*np.minimum(1, T_/.01)*np.exp(-T_/.45), .5)
def ring_(): n = int(.55*SR); T_ = np.arange(n)/SR; return X.norm((np.sin(2*np.pi*1320*T_)+.7*np.sin(2*np.pi*1660*T_))*(np.sin(2*np.pi*22*T_) > -.2)*np.minimum(1, np.minimum(T_, .55-T_)/.02), .42)
def clap(): n = int(.22*SR); T_ = np.arange(n)/SR; return X.norm(flt(rg.normal(size=n), [700, 6000], 'band')*np.exp(-T_/.018)+.6*np.sin(2*np.pi*430*T_)*np.exp(-T_/.03), .8)
LIB.update(pour=pour, scrape=scrape, hiss=hiss, ring_=ring_, clap=clap, write=lambda: scribble(.9))
cheer = flt(load(RL+'/boring-business/audio/cheer.mp3'), 90, 'high')
for a, b, g in (('s01','s01',-13),('s04','s04',-19),('s15','s15',-24),('s17','s17',-14),('s19','s19',-13),('s30','s30',-18),('s31','s31',-14),('s32','s32',-20),('s35','s35',-17)): put(diesel(E_(b)-c(a)), c(a), E_(b), g, fi=.08, fo=.15)
t_ = w('s20','हायड्रॉलिक')-c('s20'); put(diesel(E_('s20')-c('s20'), ([0,t_,t_+.12,E_('s20')-c('s20')], [.6,1,.1,0])), c('s20'), E_('s20'), -13, fo=.4)
for a, b in (('s02','s14'),('s21','s29'),('s33','s35')): put(birds(E_(b)-c(a)), c(a), E_(b), -27, fi=.2, fo=.3)
put(cheer, c('s05')+.9, E_('s05'), -15, .3, fi=.1); put(cheer, c('s30'), E_('s30'), -14, .3); put(pool(E_('s23')-c('s23')), c('s23'), E_('s23'), -15)
# music: evened out, ducked under the voice, stops dead for the twist and again before the big number
m = load(RL+'/bhau-kamavar/audio/music.mp3'); m = np.concatenate([m, m])[:N].copy(); e = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m *= np.clip(.05/e, .3, 3.0)[:, None]; m *= ref/rms(m)*db(-16)
sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); m *= (1-.35*np.clip(sp/(ref*.45), 0, 1))[:, None]; T = np.arange(N)/SR
stop = lambda p, g: np.interp(T, *zip(*p))[:, None]
m *= stop([(c('s11')-.05,1),(c('s11'),.10),(w('s11','सिनेमा')+.08,.10),(w('s11','सिनेमा')+.14,1.1)], 0)      # quiet until the clapperboard claps
t = w('s20','हायड्रॉलिक')+.05; m *= stop([(t-.03,1),(t+.02,.05),(c('s21')-.02,.05),(c('s21')+.06,1)], 0); a1 = w('s29','दीड'); m *= stop([(c('s29')-.05,1),(c('s29')+.05,.08),(a1-.02,.08),(a1+.03,1.1)], 0)
m *= np.interp(T, [SJ['words'][-1][2], SJ['words'][-1][2]+.25], [1, 1.5])[:, None]*np.minimum(1, (N-np.arange(N))/(1.0*SR))[:, None]
# one move per cut, one accent per event
sw, wh = 'swish', 'whoosh'; U = lambda a, b, n: np.linspace(a, b, n)
C = [(c('s%02d' % k)-.10, (sw, wh)[k in (3,5,8,13,16,17,19,22,27,31,34,36)], -7) for k in range(2, 37) if k != 20]
C += [(0, 'boom', -5), (c('s01')+1.0, 'pour', -1), (c('s01')+1.12, 'thud', -5), (w('s01','पोकलेन'), 'pop_lo', -9)]
C += [(x, 'thud', -9) for x in U(c('s02')+.10, w('s02','लाख')+.05, 20)]+[(w('s02','दोन')+.05, 'cash', -2), (w('s02','रुपये'), 'pop', -7), (w('s03','समोरच्याचं')-.03, 'pop_lo', -5), (w('s03','समोरच्याचं'), 'ding', -8), (w('s04','ओळखीतल्या')-.1, 'pop_lo', -6)]
t = w('s05','पोकलेन')-.05; C += [(t-.35, wh, -4), (t, 'thud', 2), (t+.01, 'boom', -1), (t+.05, 'clunk', -7), (t+.10, 'pour', -8), (w('s05','घेतली'), 'sparkle', -6)]
C += [(w('s06','लॉगबुकवर')+.15, 'write', -3), (w('s07','बिल')+.0, 'swish', -6), (w('s07','बिल')+.40, 'stamp', 0), (w('s08','पगार'), 'thud', -4), (w('s08','ऑईल'), 'thud', -4), (w('s08','ऑईल')+.28, 'thud', -5), (w('s09','साठ'), 'stamp', -5)]+[(w('s09','वजा')-.12+i*.045, sw, -10) for i in range(6)]
C += [(x, 'thud', -10) for x in U(c('s10')+.10, w('s10','एक')+.1, 14)]+[(w('s10','एक')+.02, 'cash', -3), (w('s10','उरत'), 'pop', -7), (w('s11','सिनेमा')+.12, 'clap', 3), (w('s11','सिनेमा')+.13, 'boom', -5)]
C += [(w('s12','तारीख')+.10, 'thud', -5), (w('s12','कॉन्ट्रॅक्टरचा')-.05, 'pop_lo', -6), (w('s12','फोन'), 'ring_', -5), (w('s13','पास')+.12, 'stamp', 1), (w('s13','पास')+.14, 'boom', -7), (w('s14','दोन्ही'), 'swish', -6), (w('s14','दोन्ही')+.40, 'stamp', -1)]
C += [(w('s15','तारखेला')-.12, 'thud', -5), (w('s15','पगार'), 'pop_lo', -4), (w('s16','दुसऱ्या')-.02, 'thud', -3)]+[(x, 'tick', -10) for x in U(c('s16')+.2, E_('s16')-.1, 4)]+[(w('s17','ट्रेलरला'), 'clunk', -8)]
C += [(w('s18','वीस'), 'cash', -3), (w('s18','वीस')-.05, 'thud', -5), (w('s18','हजार'), 'thud', -5), (w('s18','मोजावे')+.1, wh, -5)]+[(c('s19')+.35, 'scrape', -1), (c('s19')+.95, 'scrape', -1), (c('s19')+.5, 'clunk', -6), (c('s19')+1.2, 'pour', -5), (c('s19')+1.5, 'scrape', -3)]
t = w('s20','हायड्रॉलिक')+.05; C += [(t, 'boom', -2), (t, 'thud', -2), (t+.02, 'hiss', -4), (t+.04, 'clunk', -5), (t+.35, 'splash', -6)]
C += [(w('s21','दीड')+.02, 'stamp', -1), (w('s21','दीड')+.03, 'boom', -7)]+[(x, 'thud', -5) for x in U(w('s22','पाच')-.10, w('s22','दिवस')+.12, 5)]+[(w('s22','बंद')+.1, 'boom', -3), (w('s22','बंद')+.1, 'stamp', -2), (w('s23','बुडालं')-.05, 'splash', 0)]
C += [(w('s24','खर्च'), 'stamp', -5)]+[(x, sw, -12) for x in U(c('s24')+.12, w('s24','गेला')+.2, 9)]+[(w('s25','वही')+.05, wh, -5), (w('s25','वही')+.42, 'thud', -6)]+[(x, 'thud', -11) for x in U(c('s26')+.08, w('s26','लाखांचं')+.2, 24)]+[(w('s26','दहा')+.05, 'cash', -2), (w('s26','बिल'), 'pop', -7)]
C += [(w('s27','चार'), 'pop_lo', -6), (w('s27','लाख')+.25, 'clunk', 0), (w('s27','लाख')+.25, 'thud', -2), (w('s27','अडकले')-.02, 'clunk', -1), (w('s27','अडकले'), 'boom', -8)]+[(w('s28',k)+i*.07, sw, -10) for k, n_ in (('पगार',6),('ट्रेलर',2),('रिपेअर',5)) for i in range(n_)]+[(w('s28','पगार')+.3, 'thud', -6), (w('s28','ट्रेलर')+.25, 'thud', -7), (w('s28','रिपेअर')+.3, 'thud', -6), (w('s28','सगळं'), 'stamp', -4)]
C += [(a1, 'boom', -2), (a1, 'stamp', -4), (w('s30','चांगले'), 'cash', -3), (w('s30','पैसे'), 'sparkle', -6), (c('s31')+.15, 'boom', -8), (w('s31','मोठ्या'), 'pop_lo', -7)]+[(x, 'tick', -6) for x in U(w('s32','वर्षभर')-.05, w('s32','चालतं')+.15, 12)]+[(w('s32','पेमेंट'), 'cash', -3), (w('s32','अडकत'), 'ding', -7)]
C += [(x, 'tick', -7) for x in U(c('s33')+.2, w('s33','अर्धा')-.1, 5)]+[(w('s33','अर्धा'), 'stamp', -3), (w('s34','पैसे'), 'thud', -5), (w('s34','वसूल')-.05, 'pop_lo', -6), (w('s35','भाडं')+.05, 'pop_lo', -3), (w('s35','भाडं')+.08, 'ding', -8), (w('s36','पेमेंट')+.07, 'pop_lo', -5), (w('s36','वेळेत')+.16, 'pop_lo', -5), (WD[-1][2]+.30, 'thud', -3), (WD[-1][2]+.34, 'sparkle', -7)]
base = ref/rms(X.whoosh())*db(-14); rng = np.random.default_rng(3)
def add(x, t, g): i = max(0, int(t*SR)); x = x[:N-i]*base*db(g+3); p = rng.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
for t, n, g in C: add(LIB[n](), t, g)
mix = vo+bed*(1-.25*np.clip(sp/(ref*.45), 0, 1))[:, None]+hit+m
for k, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(k, round(20*np.log10(rms(x)/ref), 1), 'dB vs speech, peak', round(20*np.log10(np.abs(x).max()+1e-9), 1))
sq = lambda x, a, b: 20*np.log10(rms(x[int(a*SR):int(b*SR)])/ref); q = hit+bed+m
print('non-voice vs speech, loudest 0.25 s:', sorted(((round(float(sq(q, t, t+.25)), 1), round(float(t), 2)) for t in np.arange(0, DUR-.3, .25)), reverse=True)[:10])
X.write(D+'/public/mix_raw.wav', mix*.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/mix_raw.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/mix_raw.wav')

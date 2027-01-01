"""one caption at a time: subtitles with coloured key words; the concept name replaces the subtitle while it is on screen -> data.js"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/..')
from timing import tm, cuts, cap, END
KK = lambda t, s, *L: (t-.05, cuts[s][1]-.03, [['यालाच म्हणतात', 'e am']]+[[w, c, .30+.24*i] for i, (w, c) in enumerate(L)])
K = [KK(tm(6,'यालाच'), 's21', ('Piping', ''), ('Failure', 'rd')), KK(tm(12,'यालाच'), 's39', ('Cascading', 's'), ('Failure', 'rd'))]
HI = dict(am='जवान पानशेत धरणावर धरण सांडवा आवरण बोगद्याभोवती पेठा वाडे डेक्कन जिमखाना खडकवासला दगडाचं ब्याऐंशी चार तास दगडी पहाटेपर्यंत दुव्याने किल्ल्याला', sk='पाणी पाण्याच्या पाऊस तेवीस सतराशे ऐंशी मिलिमीटर पावसात पावसाळ्यात पाण्याखाली', rd='कोसळली कोसळलं फुटायला घाई अपूर्ण नव्हती खचली पोखरत छिद्र कोसळतो तुटलं घुसलं तीन मीटर कमकुवत नाही', gr='वाचले जीव सुरक्षेचे नियम गोखलेनगर लोकमान्यनगरसारख्या नवं कमेंटमध्ये हजारो')
col = {w: c for c, v in HI.items() for w in v.split()}
def paint(t): return ' '.join(f'<i class={col[w.strip(",.?—!")]}>{w}</i>' if w.strip(',.?—!') in col else w for w in t.split())
KS = [(k[0], k[1]) for k in K]
CAP = [[a, min([e]+[k for k, _ in KS if a < k < e]), paint(t)] for a, e, t in cap if not any(k0-.1 <= a < k1 for k0, k1 in KS)]
WM = [[cuts[s][0], 'lr'[i % 2]] for i, s in enumerate(('s01','s05','s07','s09','s14','s16','s22','s24','s27','s32','s35','s38','s40'))]
CR = [cuts['s38'][0], cuts['s38'][1]]; CB = [tm(13,'तुमच्या')+.5, END]
open(H+'/data.js', 'w').write('const KW=%s,CAP=%s,WM=%s,CR=%s,CB=%s,END_=%s;' % (json.dumps(K, ensure_ascii=False), json.dumps(CAP, ensure_ascii=False), json.dumps(WM), CR, CB, END))

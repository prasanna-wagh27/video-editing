"""one caption at a time: subtitles with coloured key words; the concept name replaces the subtitle while it is on screen -> data.js"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/..')
from timing import tm, cuts, cap, END
e_ = lambda k: cuts['s%02d' % k][1]-.03; A = ['यालाच म्हणतात', 'e am']
K = [(tm(13,'यालाच')-.05, e_(48), [A, ['Interlinked', 'm', .45], ['Water Grid', 'am', .95]])]
HI = dict(am='२०१६ ट्रेनने सहा एकाच २५ कोटींहून २० कोटींच्या कोटी हजार ३,०९५ १५ २०१९ २२ सात २०२९ वीज', sk='पाणी पाईपने पाईप्सच्या पाईपलाईन जायकवाडी माजलगाव मांजरा तेरणा मनार उजनी दुहेरी SCADA जलशुद्धीकरण कृष्णा-भीमा', gr='सकारात्मक मजबूत भूकंपरोधक स्मार्ट गावपातळीवर पाणलोट काठोकाठ', rd='असमान कोरडं बाष्पीभवन गळतीतच भूकंपप्रवण प्रश्न रिकाम्या प्रचंड दुष्काळ नाही')
col = {w: c for c, v in HI.items() for w in v.split()}
def paint(t): return ' '.join(f'<i class={col[w.strip(",.?—!")]}>{w}</i>' if w.strip(',.?—!') in col else w for w in t.split())
KS = [(k[0], k[1]) for k in K]
CAP = [[a, min([e]+[k for k, _ in KS if a < k < e]), paint(t)] for a, e, t in cap if not any(k0-.1 <= a < k1 for k0, k1 in KS)]
# watermark positions change at section starts (y of the line, side); always clear of subtitle, signs and the bottom 400 px
WM = [[0, 'l']]+[[cuts[k][0], d] for k, d in (('s05','r'),('s12','l'),('s17','r'),('s24','l'),('s33','r'),('s38','l'),('s42','r'),('s49','l'))]
CR = [[*cuts[k], 'नकाशा: Sentinel-2 cloudless © EOX'+(' · पाईपचा मार्ग प्रातिनिधिक' if k in ('s13','s26','s45','s47','s48') else '')] for k in 's05 s06 s13 s20 s24 s25 s26 s30 s38 s45 s47 s48'.split()]
EC = cuts['s51'][0]+.12
open(H+'/data.js', 'w').write('const KW=%s,CAP=%s,WM=%s,END_=%s,CR=%s,EC=%s;' % (json.dumps(K, ensure_ascii=False), json.dumps(CAP, ensure_ascii=False), json.dumps(WM), END, json.dumps(CR, ensure_ascii=False), EC))
if __name__ == '__main__': [print(*c) for c in CAP]

"""one caption at a time: subtitles with coloured key words; the concept name replaces the subtitle while it is on screen -> data.js"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/..')
from timing import tm, cuts, cap, END
KK = lambda t, s, *L: (t-.05, cuts[s][1]-.03, [['यालाच म्हणतात', 'e am'] if s != 's22' else ['म्हणजेच', 'e am']]+[[w, c, .26+.24*i] for i, (w, c) in enumerate(L)])
K = [KK(tm(3,'यालाच'), 's12', ('Gravity', ''), ('Dam', 'am')), KK(tm(5,'यालाच'), 's19', ('Grout', ''), ('Curtain', 'am')), KK(tm(5,'म्हणजेच'), 's22', ('Drainage', 'm'), ('Gallery', 'am')), KK(tm(7,'यालाच'), 's30', ('Spillway', 'am')), KK(tm(9,'यालाच'), 's38', ('Stilling', ''), ('Basin', 'am'))]
HI = dict(am='धरण धरणाच्या वजन त्रिकोणासारखी दरवाजे अडथळे वळणदार बोगदे पातळ रुंद छिद्रं सिमेंट कालवे वीज टर्बाईन', sk='पाणी पाण्याचा तलाव झिरपायला भेगांमधून धार पिण्याचं', rd='महापूर कोलमडून निसटू खड्डा कोसळू हातोड्यासारखं कोरून ढकलली ढकलतं ओसंडून दाब', gr='सुरक्षितपणे वाचला मोडतो शांत नियंत्रणात')
col = {w: c for c, v in HI.items() for w in v.split()}
def paint(t): return ' '.join(f'<i class={col[w.strip(",.?—!")]}>{w}</i>' if w.strip(',.?—!') in col else w for w in t.split())
KS = [(k[0], k[1]) for k in K]
CAP = [[a, min([e]+[k for k, _ in KS if a < k < e]), paint(t)] for a, e, t in cap if not any(k0-.1 <= a < k1 for k0, k1 in KS)]
# watermark positions change at section starts (y of the line, side); always clear of subtitle, signs and the bottom 400 px
WM = [[cuts[k][0], 'lr'[i % 2]] for i, k in enumerate(('s01','s08','s13','s17','s23','s27','s31','s35','s39'))]
open(H+'/data.js', 'w').write('const KW=%s,CAP=%s,WM=%s,END_=%s;' % (json.dumps(K, ensure_ascii=False), json.dumps(CAP, ensure_ascii=False), json.dumps(WM), END))
if __name__ == '__main__': [print(*c) for c in CAP]

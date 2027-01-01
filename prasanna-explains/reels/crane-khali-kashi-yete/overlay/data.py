"""one caption at a time: subtitles with coloured key words; the concept name replaces the subtitle while it is on screen -> data.js"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/..')
from timing import tm, cuts, cap, END
K = []
HI = dict(am='पन्नास क्रेनने क्रेन क्रेनही शाफ्टमध्ये शाफ्टमधून हायड्रॉलिक जॅक उंच कामगार चार कमेंटमध्ये', gr='लॉक शक्कल स्वतःच गायब हातानेच बिनधास्त ग्राउंड', rd='अडकते अडकली नाही वजन', sk='हलकी लिफ्टमध्ये लिफ्टच्या सर्व्हिस रस्त्यावर')
col = {w: c for c, v in HI.items() for w in v.split()}
def paint(t): return ' '.join(f'<i class={col[w.strip(",.?—!")]}>{w}</i>' if w.strip(',.?—!') in col else w for w in t.split())
KS = [(k[0], k[1]) for k in K]
CAP = [[a, min([e]+[k for k, _ in KS if a < k < e]), paint(t)] for a, e, t in cap if not any(k0-.1 <= a < k1 for k0, k1 in KS)]
# watermark positions change at section starts (y of the line, side); always clear of subtitle, signs and the bottom 400 px
WM = [[0, 'l']]+[[cuts[k][0], d] for k, d in (('s04','r'),('s11','l'),('s13','r'),('s17','l'),('s21','r'),('s24','l'),('s27','r'),('s32','l'))]
CR = []; EC = cuts['s35'][0]+.06
open(H+'/data.js', 'w').write('const KW=%s,CAP=%s,WM=%s,END_=%s,CR=%s,EC=%s;' % (json.dumps(K, ensure_ascii=False), json.dumps(CAP, ensure_ascii=False), json.dumps(WM), END, json.dumps(CR, ensure_ascii=False), EC))
if __name__ == '__main__': [print(*c) for c in CAP]

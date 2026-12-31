"""one caption at a time: subtitles with coloured key words; the concept name replaces the subtitle while it is on screen -> data.js"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/..')
from timing import tm, cuts, cap, END
e_ = lambda k: cuts['s%02d' % k][1]-.03; A = ['यालाच म्हणतात', 'e am']
K = [(tm(2,'यालाच')-.05, e_(10), [A, ['Reverse', 'm', .42], ['Circulation', 'm', .72], ['Drilling', 'am', 1.15]]),
     (tm(3,'orthotropic')-.35, e_(17), [['भारतात पहिल्यांदाच', 'e am'], ['Orthotropic', 'm', .30], ['Steel Deck', 'am', .75]]),
     (tm(4,'यालाच')-.05, e_(24), [A, ['Noise &amp; Vision', 'm', .42], ['Barriers', 'am', 1.0]]),
     (tm(6,'यालाच')-.05, e_(35), [A, ['Open Road', 'm', .42], ['Tolling', 'am', .9]])]
HI = dict(am='सरळ बावीस किलोमीटरचा शंभरच्या काळ्या दगडापर्यंत यंत्रं JNPT १८० मीटरचं फुटबॉल स्टीलच्या सहा किलोमीटरच्या भिंती BARC BARC— गंजरोधक ६.५ शंभर वर्षं सेन्सर्स कॅमेरे वीस मिनिटांवर अटल सेतू— आपोआप फक्त रस्त्यावर', sk='समुद्राखाली समुद्रावर समुद्र पाण्याखालून पाण्यातले', rd='मऊ चिखल चिखलातच खचेल गोची— पळून आदळतील वाकून पडेल फोटो घाबरतील गोंधळतील गंजून भूकंप रांगेत अडकलात', gr='फ्लेमिंगो शांतपणे टिकेल')
col = {w: c for c, v in HI.items() for w in v.split()}
def paint(t): return ' '.join(f'<i class={col[w.strip(",.?—!")]}>{w}</i>' if w.strip(',.?—!') in col else w for w in t.split())
KS = [(k[0], k[1]) for k in K]
CAP = [[a, min([e]+[k for k, _ in KS if a < k < e]), paint(t)] for a, e, t in cap if not any(k0-.1 <= a < k1 for k0, k1 in KS)]
# watermark positions change at section starts (y of the line, side); always clear of subtitle, signs and the bottom 400 px
WM = [[0, 'l'], [cuts['s04'][0], 'r'], [cuts['s11'][0], 'l'], [cuts['s18'][0], 'r'], [cuts['s26'][0], 'l'], [cuts['s31'][0], 'r'], [cuts['s36'][0], 'l']]
open(H+'/data.js', 'w').write('const KW=%s,CAP=%s,WM=%s,END_=%s;' % (json.dumps(K, ensure_ascii=False), json.dumps(CAP, ensure_ascii=False), json.dumps(WM), END))
if __name__ == '__main__': [print(*c) for c in CAP]

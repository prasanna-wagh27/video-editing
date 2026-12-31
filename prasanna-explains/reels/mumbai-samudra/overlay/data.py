"""one caption at a time: light words, extra-bold coloured key words; the concept name replaces the subtitle while it is on screen -> data.js"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/..')
from timing import tm, cuts, cap, END
c0 = lambda k: cuts['s%02d' % k][0]; c1 = lambda k: cuts['s%02d' % k][1]-.03
K = [(tm(5,'द')-.10, tm(5,'दर')-.12, [['वरळी आणि महालक्ष्मीच्या मधली खिंड', 'e'], ['The Great', 'm', .08], ['Breach', 'sk', .28]])]
HI = dict(am='जमीनच बेटं सात सातही मरीन ड्राईव्हवर ड्राईव्ह महालक्ष्मी-वरळीच्या हुंड्यात दहा पौंड नैसर्गिक बंदर जोडावी १६६१ १६६८ १७८२ १७८४ १८०३ १८३८ १८४५ दगडी भिंत भिंतीने कॉजवे हॉर्नबी वेलार्ड लाखो टन दगड डोंगर डोंगरही कुठून एक नरिमन पॉइंट बशीसारखा २४० माणसाने कोट्यवधी जोडली जुनी जागा', sk='समुद्राच्या समुद्रात लाटा खाड्या भरती भरतीला समुद्र समुद्राचं समुद्रालाच ओहोटीला खाडी पाणी', rd='नव्हती दलदल गायब पाण्याखाली घुसायचा विरोध खिंड अडथळा उडवले दारूगोळ्याने धक्कादायक फोडले खाली हिंदमाता मुसळधार उंच नाही उलटा घुसेल साचतं बुडते', gr='कोरडी नवी जमीन पूर्ण अडवलं भारी')
col = {w: c for c, v in HI.items() for w in v.split()}; SKIP = {'एक मोठी खिंड', 'डोक्यात एकच'}
def paint(t):
    O = []
    for w in t.split():
        q = w.strip(',.?—!'); O.append(f'<i class={col[q]}>{w}</i>' if q in col and not (q == 'एक' and 'झाली' not in t) and not (q == 'जमीन' and 'नव्हती' in t) else w)
    return ' '.join(O)
KS = [(k[0], k[1]) for k in K]; CAP = [[a, min([e]+[k for k, _ in KS if a < k < e]), paint(t)] for a, e, t in cap if not any(k0-.1 <= a < k1 for k0, k1 in KS)]
WM = [[0, 'l'], [c0(5), 'r'], [c0(9), 'l'], [c0(14), 'r'], [c0(19), 'l'], [c0(23), 'r'], [c0(27), 'l'], [c0(32), 'r'], [c0(39), 'l'], [c0(44), 'r'], [c0(49), 'l']]
open(H+'/data.js', 'w').write('const KW=%s,CAP=%s,WM=%s,END_=%s;' % (json.dumps(K, ensure_ascii=False), json.dumps(CAP, ensure_ascii=False), json.dumps(WM), END))
if __name__ == '__main__': [print(*c) for c in CAP]

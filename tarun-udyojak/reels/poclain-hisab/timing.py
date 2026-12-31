"""script -> shots.json (cuts) + captions.json (word times).
Without a voiceover the word times are estimated from syllable counts. With public/words.json ([[word, start, end]...] measured on the real VO) those are used instead, and everything downstream follows.
usage: python3 timing.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
# one line per shot; '/' = subtitle block break, *word* = big keyword (one per block at most, may span two words with _)
S = """s01 हायवेच्या साईटवर / एक *पोकलेन* लावली,
s02 की महिन्याला थेट / *दोन_लाख_रुपये* / भाडं मिळतं —
s03 तेही *डिझेल* / समोरच्याचं!
s04 माझ्या एका / ओळखीतल्या मित्राने
s05 हेच *गणित* बघून / *पोकलेन* घेतली.
s06 पहिल्याच महिन्यात / कॉन्ट्रॅक्टरने लॉगबुकवर / *सही* केली —
s07 *दोन_लाखांचं* / बिल तयार!
s08 ऑपरेटरचा *पगार* आणि / ऑईल-ग्रीसचे
s09 *साठ_हजार* / वजा केले,
s10 तरी कागदावर थेट / *एक_लाख* / *चाळीस_हजार* / उरत होते.
s11 पण *खरा_सिनेमा* / तिसऱ्या महिन्यात / सुरू झाला.
s12 *तारीख* आली, आणि / कॉन्ट्रॅक्टरचा *फोन* आला —
s13 'मेन बिल अजून / *पास* झालेलं *नाही,*
s14 पुढच्या महिन्यात / *दोन्ही_एकत्र* देतो.'
s15 इकडे ऑपरेटरला / एक तारखेला / *पगार_रोख* हवा,
s16 नाहीतर तो / *दुसऱ्या_साईटवर* / जाणार.
s17 त्यात साईट बदलली, / म्हणून मशीन न्यायला / *ट्रेलरला*
s18 *वीस_हजार* रोख / मोजावे लागले.
s19 अन् त्याच आठवड्यात / *काळ्या_दगडात* / काम करताना
s20 *हायड्रॉलिक_पंप* / गेला.
s21 मेकॅनिकने थेट / *दीड_लाखाचं* बिल / हातात ठेवलं.
s22 मशीन पाच दिवस / *बंद* —
s23 भाडंही *बुडालं* आणि
s24 रिपेअरचा खर्च / *खिशातून* गेला.
s25 पाच महिन्यांनी त्याने / *वही* उघडली, तेव्हा
s26 कागदावर / *दहा_लाखांचं* / बिल होतं...
s27 पण *चार_लाख* अजून / कॉन्ट्रॅक्टरकडे / *अडकले* होते,
s28 आणि पगार, ट्रेलर, / रिपेअर *सगळं_जाऊन*
s29 हातात *दीड_लाखसुद्धा* / उरले नव्हते.
s30 आजही पोकलेनवर / *चांगले_पैसे* / कमवणारे आहेत —
s31 पण त्यांची मशीन थेट / *मोठ्या_कंपनीच्या* / साईटवर असते,
s32 जिथे *वर्षभर* काम चालतं / आणि *पेमेंट* अडकत नाही.
s33 बाकी छोट्या साईटवर / *अर्धा_वेळ* / मशीन चालवण्यात नाही,
s34 तर स्वतःचेच / *पैसे_वसूल* / करण्यात जातो.
s35 तुमच्या भागात पोकलेनचं / महिन्याचं *भाडं* / किती चालू आहे —
s36 आणि *पेमेंट* / *वेळेत* मिळतं का? / कमेंटमध्ये सांगा."""
SAY = {}; END = 2.8
PACE = .76   # estimate scaled to Rutik's measured rate in gala-agreement (2.8 words/s) read about 1.15x faster
def ak(w): return max(1, len(re.findall(r'[\u0904-\u0914\u0915-\u0939\u0958-\u095f]', w))-len(re.findall('्', w))*.7)
shots, W, B = [], [], []     # words: text, big?, shot, block
for ln in S.split('\n'):
    k, t = ln.split(' ', 1); shots.append(k)
    for bl in t.split(' / '):
        big = False
        for tok in bl.split():
            if tok == '—': W[-1]['dash'] = 1; continue
            st, en = tok.startswith('*'), tok.endswith('*')
            for w in tok.strip('*').split('_'): W.append(dict(t=w, k=int(st), s=k, b=len(B)))
        B.append(k)
scr = ' '.join(open(H+'/script.txt').read().replace('—', ' ').split()); assert ' '.join(w['t'] for w in W) == scr, 'script mismatch: '+' '.join(w['t'] for w in W)[:80]
vo = H+'/public/words.json'
if os.path.exists(vo):
    V = json.load(open(vo)); assert len(V) == len(W), (len(V), len(W))
    for w, v in zip(W, V): w['a'], w['e'] = v[1], v[2]
else:
    t = .05
    for i, w in enumerate(W):
        d = PACE*max(.13, .118*ak(SAY.get(w['t'].strip("',.-!?"), w['t']))+.035); w['a'] = t; w['e'] = t+d; t += d+PACE*(.13 if w['t'][-1] == ',' else .15 if w.get('dash') else .24 if w['t'][-1] in ".'" and w['t'].endswith(('.', ".'")) else 0)
first = {}
for w in W: first.setdefault(w['s'], w['a'])
fr = lambda x: round(x*30)/30
cuts = [0.0]+[fr(first[k]-.07) for k in shots[1:]]; end = fr(W[-1]['e']+END); C = {k: [cuts[i], cuts[i+1] if i+1 < len(shots) else end] for i, k in enumerate(shots)}
json.dump(dict(cuts=C, expo={}, rain={}, vig=.07, words=[[w['t'], round(w['a'], 3), round(w['e'], 3), w['s']] for w in W], dur=end, est=not os.path.exists(vo)), open(H+'/blender/shots.json', 'w'), ensure_ascii=False)
bl = []
for i in range(len(B)):
    ws = [w for w in W if w['b'] == i]; bl.append(dict(s=B[i], a=ws[0]['a'], e=ws[-1]['e'], w=[[w['t'].strip("'"), w['a'], w['k']] for w in ws]))
json.dump(bl, open(H+'/captions.json', 'w'), ensure_ascii=False)
print(f'{len(W)} words, {len(B)} blocks, {len(shots)} shots, {end:.2f} s', 'ESTIMATED' if not os.path.exists(vo) else 'from VO'); print(' '.join(f'{k}:{b-a:.2f}' for k, (a, b) in C.items()))

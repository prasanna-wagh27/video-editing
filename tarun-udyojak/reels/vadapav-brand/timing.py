"""script -> shots.json (cuts) + captions.json (word times).
Without a voiceover the word times are estimated from syllable counts. With public/words.json ([[word, start, end]...] measured on the real VO) those are used instead, and everything downstream follows.
usage: python3 timing.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
# one line per shot; '/' = subtitle block break, *word* = big keyword (one per block at most, may span two words with _)
S = """s01 जर मला *वडापावचा_ब्रँड* / बनवायचा असेल,
s02 तर मी रस्त्यावरच्या / *१५_रुपयांच्या* गाड्यांशी / अजिबात स्पर्धा / करणार *नाही.*
s03 मी फक्त / वडापाव *नाही,*
s04 तर ताजं *तेल,* / *स्वच्छता* आणि / *झिरो_ॲसिडिटी* विकेन.
s05 सगळ्यात आधी *नाव* - / *'चटका'.*
s06 आणि लोगोमधला / शेवटचा *काना* म्हणजे / *हिरवी_मिरची.*
s07 *नाव* छोटं, / आणि वाचताच / *तोंडाला_पाणी* सुटणारं.
s08 आता *जागा* - / मोठं हॉटेल *नाही,*
s09 फक्त *१००* स्क्वेअर फूटचा / काचेचा *ओपन_काउंटर.*
s10 कढईच्या बरोबर मागे / एक *मोठा_बोर्ड* असेल -
s11 'तेल *आजच* बदललं आहे'.
s12 कारण जो *विश्वास* / डोळ्यासमोर *दिसतो,*
s13 त्यासाठी लोक *जास्त_पैसे* / द्यायलाही तयार असतात.
s14 आता *प्रॉडक्ट* - / वीस आयटमचा / *गोंधळ* नाही,
s15 फक्त *तीनच* गोष्टी.
s16 *क्लासिक* वडापाव,
s17 *गार्लिक-बटर* वडापाव,
s18 आणि ऑफिसवाल्यांसाठी / तीन पीसचा / *डेस्क_बॉक्स.*
s19 काम *सोपं* आणि / चव कायम *सारखी.*
s20 आता खरा *ट्विस्ट,* / नीट ऐका -
s21 प्रत्येक वडापावच्या / *बटर_पेपरवर* / *तिखटाचा_स्टॅम्प* असेल -
s22 *'सौम्य',* / *'झणझणीत'* आणि / *'रडवणारा'.*
s23 आणि *पिशवीवर* / एक ओळ लिहिलेली असेल -
s24 'तेल कालचं नाही, / *आजचं* आहे'.
s25 ऑफिसमधले मित्र / 'कोणी सगळ्यात / *तिखट* खाल्लं' म्हणून
s26 स्वतः *फोटो* काढून / *स्टोरी* टाकतील,
s27 आणि माझं *मार्केटिंग* / एकदम *फ्रीमध्ये.*
s28 मग *रिपीट_कस्टमरची* / आयडिया -
s29 जवळच्या सगळ्या / *ऑफिस_ग्रुपवर*
s30 रोज दुपारी / *साडेतीन* वाजता
s31 एक *व्हॉट्सॲप* / मेसेज जाईल.
s32 *ऑर्डर* आली की / बरोबर *सव्वाचार* वाजता
s33 *गरमागरम_बॉक्स* / थेट ऑफिसच्या *गेटवर.*
s34 एकदा *चव* लागली की / लोक रोज *संध्याकाळी* / तिथूनच मागवणार.
s35 आता *हिशोब* - / सरासरी *२५_रुपयांचा* वडापाव, / दिवसाला फक्त *१५०_पीस.*
s36 म्हणजे रोजचे *३,७५०* रुपये / आणि महिन्याचा साधारण / *१_लाख_१२_हजारांचा* सेल.
s37 *भाडं,* / *तेल-सामान* आणि / *स्टाफचा_खर्च* / यातूनच निघेल.
s38 त्यामुळे खरा *खेळ* / रोजच्या / *ऑफिस_ऑर्डर्सचा* आहे."""
SAY = {'१५': 'पंधरा', '१००': 'शंभर', '२५': 'पंचवीस', '१५०': 'एकशे पन्नास', '३,७५०': 'तीन हजार सातशे पन्नास', '१': 'एक', '१२': 'बारा'}; END = 2.8
PACE = .76   # estimate scaled to Rutik's measured rate in gala-agreement (2.8 words/s) read about 1.15x faster
def ak(w): return max(1, len(re.findall(r'[\u0904-\u0914\u0915-\u0939\u0958-\u095f]', w))-len(re.findall('्', w))*.7)
shots, W, B = [], [], []     # words: text, big?, shot, block
for ln in S.split('\n'):
    k, t = ln.split(' ', 1); shots.append(k)
    for bl in t.split(' / '):
        big = False
        for tok in bl.split():
            if tok == '-': W[-1]['dash'] = 1; continue
            st, en = tok.startswith('*'), tok.endswith('*')
            for w in tok.strip('*').split('_'): W.append(dict(t=w, k=int(st), s=k, b=len(B)))
        B.append(k)
scr = ' '.join(x for x in open(H+'/script.txt').read().split() if x != '-'); assert ' '.join(w['t'] for w in W) == scr, 'script mismatch: '+' '.join(w['t'] for w in W)[:80]
vo = H+'/public/words.json'
if os.path.exists(vo):
    V = json.load(open(vo)); assert len(V) == len(W), (len(V), len(W))
    for w, v in zip(W, V): w['a'], w['e'] = v[1], v[2]
else:
    t = .05
    for i, w in enumerate(W):
        d = PACE*max(.13, .118*ak(SAY.get(w['t'].strip("',.-"), w['t']))+.035); w['a'] = t; w['e'] = t+d; t += d+PACE*(.13 if w['t'][-1] == ',' else .15 if w.get('dash') else .24 if w['t'][-1] in ".'" and w['t'].endswith(('.', ".'")) else 0)
first = {}
for w in W: first.setdefault(w['s'], w['a'])
fr = lambda x: round(x*30)/30
cuts = [0.0]+[fr(first[k]-.07) for k in shots[1:]]; end = fr(W[-1]['e']+END); C = {k: [cuts[i], cuts[i+1] if i+1 < len(shots) else end] for i, k in enumerate(shots)}
json.dump(dict(cuts=C, expo={}, rain={}, words=[[w['t'], round(w['a'], 3), round(w['e'], 3), w['s']] for w in W], dur=end, est=not os.path.exists(vo)), open(H+'/blender/shots.json', 'w'), ensure_ascii=False)
bl = []
for i in range(len(B)):
    ws = [w for w in W if w['b'] == i]; bl.append(dict(s=B[i], a=ws[0]['a'], e=ws[-1]['e'], w=[[w['t'].strip("'"), w['a'], w['k']] for w in ws]))
json.dump(bl, open(H+'/captions.json', 'w'), ensure_ascii=False)
print(f'{len(W)} words, {len(B)} blocks, {len(shots)} shots, {end:.2f} s', 'ESTIMATED' if not os.path.exists(vo) else 'from VO'); print(' '.join(f'{k}:{b-a:.2f}' for k, (a, b) in C.items()))

"""script -> shots.json (cuts) + captions.json (word times).
Without a voiceover the word times are estimated from syllable counts. With public/words.json ([[word, start, end]...] measured on the real VO) those are used instead, and everything downstream follows.
usage: python3 timing.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
# one line per shot; '/' = subtitle block break, *word* = big keyword (one per block at most, may span two words with _)
S = """s01 *मोमोजच्या* / धंद्यात लोक
s02 अजूनही / *जुन्या_गाड्यांवर* / अडकलेत -
s03 पण फक्त *८०* / स्क्वेअर फूटमध्ये
s04 महिन्याला जवळपास / *दीड_लाखांचा*
s05 *ब्रँड* कसा / उभा करायचा, / ते *ऐका.*
s06 सगळ्यात आधी *नाव* - / *'वाफ'.*
s07 आणि लोगोमध्ये / अक्षरावरची / *मात्रा* म्हणजे
s08 स्टीमरमधून / निघणारी *गरम_वाफ.*
s09 *नाव* छोटं, / लोगो लगेच / *लक्षात* राहणारा.
s10 आता *जागा* - / मोठं कॅफे *नाही,*
s11 फक्त *८०* स्क्वेअर फूटचा / स्वच्छ / *काचेचा_काउंटर.*
s12 *कॉलेज* किंवा / *आयटी_पार्कजवळ.*
s13 मोमोज *समोरच* / स्टीम होतील,
s14 कारण जी गोष्ट / समोर *गरमागरम* / बनताना दिसते,
s15 तीच जास्त / *विकली* जाते.
s16 आता *प्रॉडक्ट* - / वीस आयटमचा / *गोंधळ* नाही,
s17 फक्त *तीनच* / पक्क्या गोष्टी.
s18 *गव्हाचे* पातळ कव्हरचे / *स्टीम_मोमोज,*
s19 *पनीर_तंदुरी* / मोमोज
s20 आणि *कुरकुरीत* / मोमोज.
s21 सोबत तीन / *खास_चटण्या* -
s22 तिखट *लाल,* / भाजलेल्या *शेंगदाण्याची* / आणि *पुदिन्याची.*
s23 आता खरा *ट्विस्ट,* / नीट ऐका -
s24 प्रत्येक *बॉक्सवर* / एक *भन्नाट_ओळ* / प्रिंट असेल -
s25 'मैदा *नाही,* / फक्त *वाफ* आणि *चव'.*
s26 आणि *चटणीच्या_डबीवर* / लिहिलेलं असेल -
s27 'ही चटणी / *जपून_खा'.*
s28 *कॉलेजची_पोरं* / आणि ऑफिसवाले
s29 स्वतः *फोटो* काढून / *स्टोरी* टाकतील,
s30 आणि माझं *मार्केटिंग* / एकदम *फ्रीमध्ये.*
s31 मग *रिपीटसाठी* / साधं *कार्ड* -
s32 *सात_प्लेट* खा, / आठवी प्लेट / *फ्री.*
s33 सोबत ऑफिस ग्रुपसाठी / संध्याकाळचा / *कॉम्बो_बॉक्स.*
s34 एकदा *चव* लागली की / कस्टमर रोज *संध्याकाळी* / तिथेच येणार.
s35 आता *हिशोब* - / सरासरी / *८०_रुपयांची* प्लेट, / आणि दिवसाला फक्त / *६०_प्लेट.*
s36 म्हणजे रोजचे *४,८००* रुपये / आणि महिन्याचा साधारण / *१_लाख_४४_हजारांचा* सेल.
s37 *भाडं,* / *सामान,* / *पॅकिंग* आणि / एका *हेल्परचा_पगार* / यातूनच निघेल.
s38 खरा *खेळ* / मोठ्या दुकानाचा *नाही,*
s39 तर रोज संध्याकाळी / *परत_येणाऱ्या* / कस्टमरचा आहे.
s40 मी याचा पूर्ण / *ब्रँड_प्लॅन* बनवलाय -
s41 *मेनू,* / ८० स्क्वेअर फूटचा / *काउंटर_डिझाइन,*
s42 *लॉयल्टी_कार्ड* आणि / पहिल्या महिन्याचा *खर्च.*
s43 हा प्लॅन तुम्हाला थेट / माझ्या *बायोमधल्या_लिंकवर* / मिळेल.
s44 तिथे जाऊन *चेक* करा, / आणि अशाच आयडियाजसाठी / *फॉलो* करा."""
SAY = {'८०': 'ऐंशी', '६०': 'साठ', '४,८००': 'चार हजार आठशे', '१': 'एक', '४४': 'चव्वेचाळीस'}; END = 2.8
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

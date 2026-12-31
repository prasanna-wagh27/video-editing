"""script -> shots.json (cuts) + captions.json (word times).
Without a voiceover the word times are estimated from syllable counts. With public/words.json ([[word, start, end]...] measured on the real VO) those are used instead, and everything downstream follows.
usage: python3 timing.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
# one line per shot; '/' = subtitle block break, *word* = big keyword (one per block at most, may span two words with _)
S = """s01 जर मला *मिसळचा_ब्रँड* / बनवायचा असेल,
s02 तर मी लोकांना / रविवारी *वीस_किलोमीटर* / लांब जाऊन,
s03 *पोट_जड* करणारी / *तेलकट* मिसळ / अजिबात विकणार *नाही.*
s04 मी असा *स्वच्छ,* / *रोजचा* मिसळ काउंटर / उभा करेन,
s05 जिथे / *शेवटच्या_घासापर्यंत* / फरसाण *कुरकुरीत* राहील.
s06 सगळ्यात आधी *नाव* - / *'ठसका'.*
s07 आणि लोगोमधला *'ठ'* / म्हणजे वाफाळत्या / *तर्रीची_वाटी,*
s08 अन् वरून एक / *हिरवी_मिरची.*
s09 *नाव* छोटं, / आणि ऐकताच / *तोंडाला_पाणी* सुटणारं.
s10 आता *जागा* - / मोठं *गावठी_हॉटेल* नाही,
s11 फक्त *१००* स्क्वेअर फूटचा / काचेचा *ओपन_काउंटर,*
s12 *ऑफिस* किंवा / *कॉलेजजवळ.*
s13 मिसळ हातात देताना / *समोरच* गरमागरम / *रस्सा* ओतला जाईल.
s14 कारण जी गोष्ट / समोर *ताजी* बनताना / दिसते,
s15 तीच *जास्त* / विकली जाते.
s16 आता *प्रॉडक्ट* - / वीस आयटमचा / *गोंधळ* नाही,
s17 फक्त *तीनच* / मूडनुसार मिसळ.
s18 *पुणेरी* / सौम्य,
s19 नाशिकचा / *काळा_मसाला,*
s20 आणि *कोल्हापुरी* / झणझणीत.
s21 काम *सोपं* आणि / चव कायम *सारखी.*
s22 आता खरा *ट्विस्ट,* / नीट ऐका -
s23 *एक्स्ट्रा_तर्री* एका / छोट्या स्टीलच्या / *ग्लासमध्ये* दिली जाईल,
s24 आणि त्यावर / *टॅग* असेल -
s25 'पुणेरी की / कोल्हापुरी?
s26 आधी घोट घ्या, / मग *भांडा!'.*
s27 मित्र स्वतः *फोटो* काढून / एकमेकांना *टॅग* करत / *स्टोरी* टाकतील,
s28 आणि माझं *मार्केटिंग* / एकदम *फ्रीमध्ये.*
s29 मग *रिपीट_कस्टमरची* / आयडिया -
s30 साधं / *लॉयल्टी_कार्ड,*
s31 *सात* मिसळ खा, / *आठवी_फ्री.*
s32 आणि रविवारी / चार जणांचा / *फॅमिली_पॅक*
s33 *व्हॉट्सॲप* / प्री-ऑर्डरने / थेट *घरी* -
s34 *गरम* रस्सा आणि / *कुरकुरीत* फरसाण / *वेगळं* पॅक करून.
s35 एकदा *चव* लागली की / लोक *रोज* आणि / दर *रविवारी* / तिथूनच मागवणार.
s36 आता *हिशोब* - / सरासरी *८०_रुपयांची* प्लेट, / आणि दिवसाला फक्त / *६५_प्लेट्स.*
s37 म्हणजे रोजचे *५,२००* रुपये / आणि महिन्याचा साधारण / *१_लाख_५६_हजारांचा* सेल.
s38 *भाडं,* / *फरसाण-पाव,* / *मसाले* आणि / *स्टाफचा_खर्च* / यातूनच निघेल.
s39 त्यामुळे खरा खेळ / फक्त रविवारच्या / *गर्दीचा* नाही,
s40 तर *रोज* परत येणाऱ्या / *कस्टमरचा* आहे.
s41 मी याचा पूर्ण / *ब्रँड_प्लॅन* बनवलाय -
s42 *मेनू,* / १०० स्क्वेअर फूटचा / *काउंटर_डिझाइन,*
s43 *लॉयल्टी_कार्ड* आणि / पहिल्या महिन्याचा / *खर्च.*
s44 याची लिंक *बायोमध्ये* / दिली आहे, / तिथून आत्ताच / *चेक* करा.
s45 आणि असेच भारी / *बिझनेस_आयडियाज* / हवे असतील,
s46 तर *फॉलो* करायला / विसरू *नका.*"""
SAY = {'१००': 'शंभर', '८०': 'ऐंशी', '६५': 'पासष्ट', '५,२००': 'पाच हजार दोनशे', '१': 'एक', '५६': 'छप्पन्न', "भांडा!": 'भांडा'}; END = 2.8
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

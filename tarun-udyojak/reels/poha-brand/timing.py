"""script -> shots.json (cuts) + captions.json (word times).
Without a voiceover the word times are estimated from syllable counts. With public/words.json ([[word, start, end]...] measured on the real VO) those are used instead, and everything downstream follows.
usage: python3 timing.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
# one line per shot; '/' = subtitle block break, *word* = big keyword (one per block at most, may span two words with _)
S = """s01 जर मला *पोह्यांचा_ब्रँड* / बनवायचा असेल,
s02 तर मी रस्त्यावरची *साधी_गाडी* / अजिबात टाकणार *नाही.*
s03 मी अशी *जागा* बनवेन जिथे
s04 ऑफिसवाले आणि / कॉलेजची मुलं / *६०_सेकंदांत* गरमागरम नाश्ता / करून निघतील.
s05 सगळ्यात आधी *नाव* - / *'पहाट'.*
s06 आणि लोगोमध्ये / उगवणारा *सूर्य* म्हणजे / वाफाळत्या *पोह्यांची* वाटी.
s07 *नाव* छोटं, / *लोगो* लगेच / लक्षात राहणारा.
s08 आता *जागा* - / मोठं हॉटेल *नाही,*
s09 फक्त *८०* स्क्वेअर फूटचा / छोटा *काउंटर.*
s10 *आयटी_पार्क,* / *कॉलेज* किंवा / *बस_स्टॉपजवळ.*
s11 वेळ फक्त सकाळी / *साडेसहा* ते / *अकरा.*
s12 *एकच_शिफ्ट,* / दुपारचा *रिकामा* वेळ नाही.
s13 पोहे *समोरच* / गरमागरम बनतील,
s14 कारण जी गोष्ट / समोर बनताना *दिसते,*
s15 तीच *जास्त* विकली जाते.
s16 आता *प्रॉडक्ट* - / मी पोहे लोकांच्या / *घाईनुसार* विकेन.
s17 ऑफिसला पळणाऱ्यांसाठी / *कप_पोहे,*
s18 हॉस्टेलवाल्यांसाठी / *हेवी_डबा,*
s19 आणि रविवारचे स्पेशल / *तरी_पोहे.*
s20 कस्टमरला फक्त पोहे नाही, / त्याच्या *वेळेनुसार* / सोय मिळेल.
s21 आता खरा *ट्विस्ट,* / नीट ऐका -
s22 प्रत्येक पेपर बाऊलच्या / *आतल्या_बाजूला* / एक *भन्नाट_वाक्य* लिहिलेलं असेल.
s23 *अर्धे* पोहे संपले की / ते *दिसेल* -
s24 'बॉसचा *कॉल* येण्याआधी / *चहा* पण घेऊन जा'.
s25 आता कस्टमर स्वतः / *फोटो* काढून / *स्टोरी* टाकेल,
s26 आणि माझं *मार्केटिंग* / एकदम *फ्रीमध्ये.*
s27 मग *klino.in* चा / लॉयल्टी पास -
s28 *५००_रुपयांचा* मंथली पास, / त्यात *२०_प्लेट* पोहे.
s29 आला की फक्त / *पास* दाखवायचा, / *१०_सेकंदांत* पोहे हातात -
s30 *यूपीआय* स्कॅन करत / थांबायचीही गरज *नाही.*
s31 *पैसे* आधीच भरलेले असल्यामुळे / कस्टमर *रोज_परत* येणारच.
s32 आता *हिशोब* - / *३०_रुपयांची* प्लेट, / सकाळच्या चार तासांत / फक्त *१२०_प्लेट.*
s33 म्हणजे रोजचे *३,६००* रुपये / आणि महिन्याचा साधारण / *१_लाख_८_हजारांचा* सेल.
s34 *भाडं,* / *सामान* आणि / एका हेल्परचा *पगार* / यातूनच निघेल.
s35 त्यामुळे खरा *खेळ* / रोज *परत_येणाऱ्या* / कस्टमरचा आहे."""
SAY = {'६०': 'साठ', '८०': 'ऐंशी', '५००': 'पाचशे', '२०': 'वीस', '१०': 'दहा', '३०': 'तीस', '१२०': 'एकशे वीस', '३,६००': 'तीन हजार सहाशे', '१': 'एक', '८': 'आठ', 'klino.in': 'क्लिनो डॉट इन'}; END = 2.8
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

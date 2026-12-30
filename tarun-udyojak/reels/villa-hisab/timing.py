"""script -> shots.json (cuts) + captions.json (word times).
Without a voiceover the word times are estimated from syllable counts. With public/words.json ([[word, start, end]...] measured on the real VO) those are used instead, and everything downstream follows.
usage: python3 timing.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
# one line per shot; '/' = subtitle block break, *word* = big keyword (one per block at most, may span two words with _)
S = """s01 मुळशीत / *₹१_कोटीचा* / पूल व्हिला बांधला,
s02 तर महिन्याला किती / *पैसे* उरतात?
s03 एका मिनिटात / *खरा_हिशोब* बघा.
s04 समजा, अमितने स्वतःचे / *₹५०_लाख*
s05 आणि बँकेचं / *₹५०_लाख* / *कर्ज* काढून
s06 ₹१ कोटींचा भारी / *३-बीएचके* / पूल व्हिला बांधला.
s07 एका रात्रीचं भाडं / *₹१५,०००!*
s08 लोक लगेच / *गुणिले_३०* करतात
s09 आणि म्हणतात, / अमित महिन्याला / *साडेचार_लाख* कमावतोय!
s10 पण *खरं_चित्र* / वेगळं असतं.
s11 सोमवार ते गुरुवार / व्हिला जवळपास / *रिकामाच* असतो.
s12 बुकिंग फक्त / *वीकेंड* आणि सुट्ट्यांना,
s13 म्हणजे महिन्याला / सरासरी फक्त / *१२_रात्री.*
s14 १२ रात्रींचे / महिन्याची कमाई झाली / *₹१_लाख_८०_हजार.*
s15 पण गेस्ट येताच / *खर्च* सुरू होतो.
s16 बुकिंग ॲप्स आणि एजंटचं / *१५_टक्के* कमिशन / *₹२७,०००.*
s17 प्रत्येक बुकिंगनंतर / *साफसफाई,* / *लॉन्ड्री*
s18 आणि गेस्टचं / एसी *लाईट_बिल* / *₹१५,०००.*
s19 म्हणजे हातात उरले / *₹१_लाख_३८_हजार.*
s20 आता व्हिला रिकामा असो / वा भरलेला,
s21 *फिक्स_खर्च* / चुकत नाहीत.
s22 केअरटेकरचा पगार / *₹२५,०००.*
s23 स्विमिंग पूलचं / *केमिकल*
s24 आणि गार्डनचा मेंटेनन्स / *₹१८,०००.*
s25 इतर लाईट बिल, / वायफाय आणि किरकोळ दुरुस्ती / *₹१२,०००.*
s26 आणि मग येतो / बँकेचा *हप्ता,* / *₹६५,०००!*
s27 सगळं वजा करून / *₹१_कोटींचा* व्हिला बांधलेल्या / अमितच्या हातात
s28 उरतात फक्त / *₹१८,०००.*
s29 आणि *उन्हाळ्यात* / किंवा *परीक्षांच्या* काळात
s30 बुकिंग *६_रात्रींवर* / आलं, तर?
s31 *नफा* सोडा,
s32 खिशातून *₹५१,०००* / भरावे लागतात!
s33 पण एकदा / *कर्ज_फिटलं*
s34 आणि स्वतःच्या *इंस्टाग्रामवरून* / *डायरेक्ट_बुकिंग* / यायला लागली,
s35 की हाच व्हिला / महिन्याला सहज / *₹१_लाखाच्या_वर* देतो.
s36 आणि *जमिनीची* किंमत / वाढते ती वेगळीच.
s37 खेळ व्हिलाच्या / *लूकचा* नाही,
s38 वर्षभर होणाऱ्या / *बुकिंगचा* आहे."""
NUMS = {'₹१': 'एक', '₹५०': 'पन्नास', '३-बीएचके': 'तीन बीएचके', '₹१५,०००': 'पंधरा हजार रुपये', '३०': 'तीस', '१२': 'बारा', '८०': 'ऐंशी', '१५': 'पंधरा', '₹२७,०००': 'सत्तावीस हजार रुपये', '३८': 'अडतीस', '₹२५,०००': 'पंचवीस हजार रुपये', '₹१८,०००': 'अठरा हजार रुपये', '₹१२,०००': 'बारा हजार रुपये', '₹६५,०००': 'पासष्ट हजार रुपये', '६': 'सहा', '₹५१,०००': 'एकावन्न हजार रुपये'}
SAY = {**NUMS, 'कोटीचा': 'कोटी रुपयांचा', 'कोटींचा': 'कोटी रुपयांचा', 'लाखाच्या': 'लाख रुपयांच्या', 'हजार': 'हजार रुपये'}; END = 2.8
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

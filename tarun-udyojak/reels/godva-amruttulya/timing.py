"""script -> shots.json (cuts) + captions.json (word times).
Without a voiceover the word times are estimated from syllable counts. With public/words.json ([[word, start, end]...] measured on the real VO) those are used instead, and everything downstream follows.
usage: python3 timing.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
# one line per shot; '/' = subtitle block break, *word* = big keyword (one per block at most, may span two words with _)
S = """s01 फक्त *१५_रुपयांचा* / गुळाचा *चहा*
s02 आणि *बन_मस्का* विकून
s03 महिन्याला / *१_लाख_२०_हजार* / रुपयांची विक्री / करता *येईल_का?*
s04 चला, चहा / *बनवता_बनवता* / *हिशोब* करूया!
s05 जर मला आज / स्वतःचं *अमृततुल्य* / सुरू करायचं असेल,
s06 तर मी कोणाचीही / *फ्रँचायझी* घेणार / *नाही!*
s07 उलट असा *ब्रँड* / उभा करेन की / *उद्या* लोक मला / विचारतील…
s08 दादा, तुमची / *फ्रँचायझी* / मिळेल का?
s09 नाव ठेवेन / *‘गोडवा* / *अमृततुल्य’*
s10 आणि *कॉलेज,* / *हॉस्पिटल* किंवा / *ऑफिसजवळ*
s11 फक्त *१००* / स्क्वेअर फुटांचा / आकर्षक *काउंटर* बनवेन.
s12 चहाच्या व्यवसायात / सगळ्यात मोठी *अडचण* / कोणती माहितीये?
s13 *कारागीर* बदलला / की *चव_बदलते*
s14 आणि चव बदलली / की *ग्राहक* / *दुकान_बदलतो!*
s15 त्यामुळे मी वापरेन / पुण्याच्या / *मनःशांती_चायबारचं*
s16 गुळाच्या चहाचं / *प्रीमिक्स.*
s17 हे घेतलं / *अर्धा_लिटर_दूध* – / *३८_रुपये!*
s18 त्यात टाकलं / *अर्धा_लिटर_पाणी.*
s19 आणि किलोला / *२६०_रुपये* प्रमाणे / *१६०_ग्रॅम* प्रीमिक्स – / *४१_रुपये* / *६०_पैसे!*
s20 व्यवस्थित / *उकळलं* की
s21 तयार साधारण / *१०_कप* चहा!
s22 एका कपाचा / दूध आणि प्रीमिक्सचा / खर्च फक्त / *७_रुपये_९६_पैसे*
s23 आणि विक्री किंमत / *१५_रुपये!*
s24 म्हणजे इतर खर्चांपूर्वी / जवळपास *७_रुपये* / *शिल्लक!*
s25 प्रत्येक ग्राहकाला मी / *एक_प्रश्न* / नक्की विचारेन…
s26 दादा, चहासोबत / गरमागरम / *बन_मस्का* / देऊ का?
s27 हा एक प्रश्न किती / *महत्त्वाचा* आहे बघा!
s28 दिवसाला / *२००_कप* चहा म्हणजे / *३,०००_रुपये.*
s29 त्यातल्या / *५०_ग्राहकांनी* / २० रुपयांचा / *बन_मस्का* घेतला / तर आणखी / *१,०००_रुपये!*
s30 म्हणजे दिवसाचे / *४,०००* आणि / *३०_दिवसांची* / संभाव्य विक्री…
s31 तब्बल / *१_लाख_२०_हजार* / रुपये!
s32 यातून *सर्व_खर्च* / वजा केल्यानंतर
s33 उरेल तो / *निव्वळ_नफा!*
s34 प्रत्येक कपावर / माझी *टॅगलाइन* / असेल…
s35 ‘चहा *गुळाचा,* / नाद *रोजचा!’*
s36 पण माझं / *खरं_यश* कधी / असेल माहितीये?
s37 आज दोन मित्र / म्हणतात, / ‘चल रे, *चहा* / प्यायला जाऊ!’
s38 उद्या तेच मित्र / म्हणाले पाहिजेत…
s39 ‘चल रे, / *गोडव्यावर* भेटू!’
s40 तेव्हा समजायचं / आपला *ब्रँड* / तयार झालाय!
s41 तुम्हालाही / *स्वतःच्या_नावाने* / व्यवसाय सुरू / करायचाय?
s42 मनःशांती / चायबारकडून मिळवा / *ट्रेनिंग,* / *बॅनर्स* आणि / संपूर्ण *मार्गदर्शन.*
s43 *सॅम्पलसाठी* / स्क्रीनवरच्या नंबरवर / *व्हॉट्सॲप* करा
s44 किंवा कमेंटमध्ये / *‘चहा’* लिहा.
s45 अशाच भन्नाट / *बिझनेस_आयडियांसाठी* / फॉलो करा / *तरुण_उद्योजक!*"""
SAY = {'१५': 'पंधरा', '१': 'एक', '२०': 'वीस', '१००': 'शंभर', '३८': 'अडतीस', '२६०': 'दोनशे साठ', '१६०': 'एकशे साठ', '४१': 'एक्केचाळीस', '६०': 'साठ', '१०': 'दहा', '७': 'सात', '९६': 'शहाण्णव', '२००': 'दोनशे', '३,०००': 'तीन हजार', '५०': 'पन्नास', '१,०००': 'एक हजार', '४,०००': 'चार हजार', '३०': 'तीस'}; END = 3.0
PACE = .76   # estimate scaled to Rutik's measured rate in gala-agreement (2.8 words/s) read about 1.15x faster
def ak(w): return max(1, len(re.findall(r'[\u0904-\u0914\u0915-\u0939\u0958-\u095f]', w))-len(re.findall('्', w))*.7)
shots, W, B = [], [], []     # words: text, big?, shot, block
for ln in S.split('\n'):
    k, t = ln.split(' ', 1); shots.append(k)
    for bl in t.split(' / '):
        big = False
        for tok in bl.split():
            if tok == '–': W[-1]['dash'] = 1; continue
            st, en = tok.startswith('*'), tok.endswith('*')
            for w in tok.strip('*').split('_'): W.append(dict(t=w, k=int(st), s=k, b=len(B)))
        B.append(k)
scr = ' '.join(x for x in open(H+'/script.txt').read().split() if x != '–'); assert ' '.join(w['t'] for w in W) == scr, 'script mismatch: '+' '.join(w['t'] for w in W)[:80]
vo = H+'/public/words.json'
if os.path.exists(vo):
    V = json.load(open(vo)); assert len(V) == len(W), (len(V), len(W))
    for w, v in zip(W, V): w['a'], w['e'] = v[1], v[2]
else:
    t = .05
    for i, w in enumerate(W):
        d = PACE*max(.13, .118*ak(SAY.get(w['t'].strip("‘’',.!?…–"), w['t']))+.035); w['a'] = t; w['e'] = t+d; t += d+PACE*(.13 if w['t'][-1] == ',' else .15 if w.get('dash') else .24 if w['t'][-1] in '.!?…' else 0)
first = {}
for w in W: first.setdefault(w['s'], w['a'])
fr = lambda x: round(x*30)/30
cuts = [0.0]+[fr(first[k]-.07) for k in shots[1:]]; end = fr(W[-1]['e']+END); C = {k: [cuts[i], cuts[i+1] if i+1 < len(shots) else end] for i, k in enumerate(shots)}
json.dump(dict(cuts=C, expo={}, rain={}, words=[[w['t'], round(w['a'], 3), round(w['e'], 3), w['s']] for w in W], dur=end, est=not os.path.exists(vo)), open(H+'/blender/shots.json', 'w'), ensure_ascii=False)
bl = []
for i in range(len(B)):
    ws = [w for w in W if w['b'] == i]; bl.append(dict(s=B[i], a=ws[0]['a'], e=ws[-1]['e'], w=[[w['t'].strip("‘’'"), w['a'], w['k']] for w in ws]))
json.dump(bl, open(H+'/captions.json', 'w'), ensure_ascii=False)
print(f'{len(W)} words, {len(B)} blocks, {len(shots)} shots, {end:.2f} s', 'ESTIMATED' if not os.path.exists(vo) else 'from VO'); print(' '.join(f'{k}:{b-a:.2f}' for k, (a, b) in C.items()))

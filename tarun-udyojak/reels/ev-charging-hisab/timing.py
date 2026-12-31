"""script -> blender/shots.json (cuts) + captions.json (word times), from public/words.json measured on audio/vo.mp3.
one line per shot; '/' = subtitle block break, *word* = big keyword (may span words with _). usage: python3 timing.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
S = """s01 "लायसन्स *नाही,* / *दहा_लाखात*
s02 *EV_चार्जिंग* स्टेशन टाका
s03 आणि *बसून_कमवा"*
s04 सध्या ही / *जाहिरात* बघून
s05 अनेक जण पैसे / *अडकवून* बसतायत.
s06 कागदावर हे गणित / *भारी* वाटतं.
s07 महाराष्ट्रात / चार्जिंग स्टेशनला / *वीज* साधारण
s08 *नऊ_ते_दहा* रुपये / युनिटने मिळते,
s09 आणि पब्लिक / *फास्ट_चार्जरवर* / तीच वीज
s10 *वीस_ते_पंचवीस* / रुपयांनी विकली जाते.
s11 पण काम सुरू केलं, / की *पहिला_धक्का* बसतो.
s12 *साठ_किलोवॅटचा* / फक्त चार्जरच
s13 *आठ_ते_पंधरा* / लाखांना येतो,
s14 आणि त्यात / नवीन *कनेक्शन,*
s15 *ट्रान्सफॉर्मर*
s16 आणि *शेडचा* / खर्च जोडला,
s17 तर एकूण बजेट थेट / *पंधरा_ते_पंचवीस* / लाखांवर जातं
s18 तेही *जागेचा* खर्च / सोडून.
s19 आणि *खरा_धक्का* / स्टेशन सुरू / झाल्यावर बसतो.
s20 एका ताज्या / *रिपोर्टनुसार,*
s21 देशात *एकोणतीस* / *हजारांहून* जास्त / चार्जिंग स्टेशन्स / उभी राहिली आहेत
s22 पण त्यांचा / *प्रत्यक्ष* वापर
s23 फक्त *एक_ते_पाच* / *टक्केच* होतोय.
s24 कारण बहुतेक लोक / आपली गाडी
s25 रात्री *घरी*
s26 किंवा *ऑफिसमध्येच* / चार्ज करतात.
s27 त्यामुळे दिवसातून / *दोन-तीनच* गाड्या / आल्या,
s28 तर त्यातून / App चं *कमिशन,*
s29 *मेंटेनन्स*
s30 आणि जागेचं *भाडं*
s31 काढतानाच / *दमछाक* होते.
s32 आज या धंद्यात / फक्त तेच लोक / *कमावतायत,*
s33 ज्यांचं आधीच हायवेवर / चालतं *हॉटेल*
s34 किंवा *पेट्रोल_पंप* आहे
s35 जिथे चार्जिंगसोबत / *चहा-नाश्त्याचा* / धंदा चालतो.
s36 फक्त चार्जिंगच्या / भरवशावर / *रिकामा_प्लॉट* घेतला,
s37 तर स्वतःचेच पैसे / परत निघायला / *पाच-सहा_वर्षं* / लागतात.
s38 तुमच्याकडे / *EV_गाडी* असेल,
s39 तर तुम्ही महिन्यातून / *किती_वेळा* / *पब्लिक_चार्जर* / वापरता
s40 की *घरीच* चार्ज करता? / कमेंटमध्ये सांगा."""
END = 2.6; SAY = {'EV': 'ईव्ही', 'App': 'ॲप'}
shots, W, B = [], [], []
for ln in S.split('\n'):
    k, t = ln.split(' ', 1); shots.append(k)
    for bl in t.split(' / '):
        for tok in bl.split():
            for w in tok.strip('*').split('_') if tok[-1] == '*' else tok.lstrip('*').split('_'): W.append(dict(t=w, k=int(tok[0] == '*'), s=k, b=len(B)))
        B.append(k)
nz = lambda s: re.sub(r'[\s.,!?"—“”]', '', s); assert nz(' '.join(w['t'] for w in W)) == nz(open(H+'/script.txt').read()), 'script mismatch'
if __name__ == '__main__':
    V = json.load(open(H+'/public/words.json')); assert len(V) == len(W)
    for w, v in zip(W, V): w['a'], w['e'] = v[1], v[2]
    first = {}
    for w in W: first.setdefault(w['s'], w['a'])
    fr = lambda x: round(x*30)/30
    cuts = [0.0]+[fr(first[k]-.07) for k in shots[1:]]; end = fr(W[-1]['e']+END); C = {k: [cuts[i], cuts[i+1] if i+1 < len(shots) else end] for i, k in enumerate(shots)}
    _o = json.load(open(H+'/blender/shots.json')) if os.path.exists(H+'/blender/shots.json') else {}; json.dump(dict(_o, cuts=C, words=[[w['t'], round(w['a'], 3), round(w['e'], 3), w['s']] for w in W], dur=end), open(H+'/blender/shots.json', 'w'), ensure_ascii=False)
    bl = []
    for i in range(len(B)): ws = [w for w in W if w['b'] == i]; bl.append(dict(s=B[i], a=ws[0]['a'], e=ws[-1]['e'], w=[[w['t'], w['a'], w['k']] for w in ws]))
    json.dump(bl, open(H+'/captions.json', 'w'), ensure_ascii=False)
    print(len(W), 'words', len(shots), 'shots', end, 's'); print(' '.join(f'{k}:{b-a:.2f}' for k, (a, b) in C.items()))

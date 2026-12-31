"""script -> blender/shots.json (cuts) + captions.json (word times), from public/words.json measured on audio/vo.mp3.
one line per shot; '/' = subtitle block break, *word* = big keyword (may span words with _). usage: python3 timing.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
S = """s01 संध्याकाळी / *सात* वाजता
s01b चौकातल्या *पाणीपुरीवाल्याकडे* बघून
s02 सगळ्यांचा एकच / *डायलॉग* ठरलेला असतो
s03 उगाच *डिग्री* / घेतली यार,
s04 हा तर रोज / *पाच-सहा_हजार* / सहज छापतोय!
s05 वरवर बघितलं तर / *हिशोब* सोपाच वाटतो.
s06 *तीस_रुपयांची* प्लेट,
s07 पाच तासांत / *दोनशे_लोक*
s08 म्हणजे रोजचे / *सहा_हजार.*
s09 महिन्याचे / *पंचवीस_दिवस* पकडले,
s10 तर *दीड_लाखाचा* गल्ला!
s11 पण आपण त्याला / फक्त संध्याकाळी / *पाच_ते_दहाच* बघतो.
s12 गाडी लागण्याच्या / *आठ_तास* आधी,
s13 सकाळी *सात* वाजता तो / *मंडईत*
s13b *पुदिना,* कोथिंबीर / आणि कांद्यासाठी / फिरत असतो.
s14 दुपारी उन्हात बसून / *रगडा* शिजवतोय,
s15 *पाणी* बनवतोय,
s16 *पुऱ्या* मोजून भरतोय.
s17 अन् गल्ल्यात आलेला / प्रत्येक *रुपया* / त्याचा *नसतो.*
s18 तुम्ही जी *तीस* रुपयांची / प्लेट खाता,
s19 त्यातले *बारा_रुपये* / थेट पुरी, रगडा, मसाले, / गॅस आणि द्रोणातच / जातात.
s20 म्हणजे दीड लाखातले / *साठ_हजार* / कच्च्या मालातच उडाले.
s21 त्यानंतर चौकातल्या / जागेचं *भाडं* आणि / लाईट-पाणी *अठरा_हजार.*
s22 हाताखाली ठेवलेल्या / पोराचा *पगार* / *पंधरा_हजार.*
s23 आणि उरून *वाया* जाणारा माल / व मंडईची ने-आण
s24 महिन्याला *सात_हजार* / खाऊन जाते.
s25 दिवसाचे *चौदा_तास* / उभं राहून, / उन्हा-धुळीत *राबून*
s26 त्याच्या हातात उरतात / *पन्नास_हजार* रुपये.
s27 तेही *सिझन* चांगला / असेल तेव्हा!
s28 एकदा का संध्याकाळी / सहा वाजता / *पाऊस* आला ना,
s29 की रगड्याचं पातेलं / तसंच *भरून* राहतं.
s30 धंदा *अर्ध्यावर* येतो,
s31 पण *भाडं* आणि *पगार* / थांबत *नाहीत*
s32 अशा महिन्यात / *तीस_हजार* उरणंही / *मुश्किल* होतं.
s33 हो, पाणीपुरीतून / *लाखो* कमावणारे / नक्कीच आहेत
s34 पण ते एका गाडीवर / पुऱ्या भरत / बसत *नाहीत.*
s35 ते एका *किचनमधून* / *चार_गाड्या* चालवतात,
s36 किंवा लग्न-पार्ट्यांच्या / *मोठ्या_ऑर्डर्स* घेतात.
s37 एकट्या गाडीवर / हा *बिझनेस* नाही,
s38 तर स्वतःलाच दिलेली / *चौदा_तासांची* / कष्टाची *नोकरी* असते.
s39 आता *तुम्हीच* सांगा
s40 ऑफिसमधला / *चाळीस_हजारांचा* / पगार बरा,
s41 का उन्हापावसात / उभं राहून / *पन्नास_हजारांची* / स्वतःची *गाडी?*"""
END = 2.6; SAY = {}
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

"""script -> blender/shots.json (cuts) + captions.json (word times), from public/words.json measured on audio/vo.mp3.
one line per shot; '/' = subtitle block break, *word* = big keyword (may span words with _). usage: python3 timing.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
S = """s01 शत्रूपासून वाचायला / तुम्ही थेट
s02 *समुद्राच्या_मधोमध* / एका *खडकावर* / जाऊन बसता.
s03 झाला तुमचा *किल्ला.*
s04 पण शत्रू *होड्या* घेऊन / तिथपर्यंत येऊ शकतो.
s05 म्हणून तुम्ही खडकाभोवती / थेट *पाण्यातूनच*
s06 *चाळीस_फूट* उंच / दगडी *भिंत* उभी करता.
s07 बाहेर *पाय_ठेवायलाही* / जागा सोडत नाही.
s08 पण शत्रूची *जहाजं* / *चारही_बाजूंनी* फिरून / हल्ला करू शकतात.
s09 म्हणून तुम्ही भिंतीतून / *बाहेर_आलेले*
s10 *एकोणीस* गोल / *टॉवर्स* बांधता.
s11 इथून प्रत्येक *अँगलने* / *तोफ* मारता येते.
s12 यांनाच म्हणतात / *बुरूज.*
s13 आता तुम्ही आत-बाहेर / करणार *कसे?*
s14 भिंतीला *दरवाजा* ठेवला,
s15 तर शत्रू *लांबूनच* / *तोफेचा_गोळा* मारून
s16 तो *फोडून* टाकेल.
s17 म्हणून तुम्ही मुख्य दरवाजा / दोन मोठ्या *बुरुजांच्या_मध्ये* / असा *लपवता,*
s18 की अगदी *चाळीस_फूट* / जवळ येईपर्यंत तो / *दिसतच_नाही.*
s19 दुरून बघितलं तर / फक्त *सरळ_भिंत* दिसते.
s20 आणि हे *उगाच* / नाही केलंय.
s21 *दार* दिसलंच नाही, / तर शत्रू गोळा / मारणार *कुठे?*
s22 आता शत्रू आत / येऊ *शकत_नाही.*
s23 तो बाहेरच *थांबतो,*
s24 तुमचं *पाणी* संपण्याची / वाट बघत.
s25 कारण आजूबाजूला सगळा / *खारा_समुद्र* आहे.
s26 म्हणून तुम्ही किल्ल्याच्या / आतच *गोड्या_पाण्याचे*
s27 *दोन_मोठे_तलाव* / बांधून ठेवता.
s28 थेट *खाऱ्या* समुद्राच्या / मधोमध.
s29 आणि समजा कधी खरंच / *अडकलातच,* तर?
s30 म्हणून तुम्ही *मागच्या_बाजूला* / थेट समुद्राकडे उघडणारा
s30b एक *गुप्त_दरवाजा* ठेवता,
s31 *रात्रीच्या_अंधारात* / होडीतून *निसटायला.*
s32 याला म्हणतात / *चोर_दरवाजा.*
s33 आता फक्त ॲड करा / एक मोठी *तोफ,*
s34 दारावर पंजात *हत्ती* / पकडलेल्या *वाघाचं* शिल्प,
s35 आणि पायऱ्यांवर सतत / *आदळणाऱ्या* / समुद्राच्या *लाटा.*
s36 *अभिनंदन.*
s37 तुम्ही आत्ताच बांधलाय / *मुरुड-जंजिरा* किल्ला."""
END = 3.0; SAY = {}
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

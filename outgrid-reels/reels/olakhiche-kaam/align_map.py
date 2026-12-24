"""Word times with the phrase->pause mapping given by hand (see jcb-hisab/align_map.py). Run from outgrid-reels/. Writes captions.json"""
import sys, json, subprocess
sys.path.insert(0, 'scripts'); from align_whisper import *
R = 'reels/olakhiche-kaam'
SEG = [(0,.93,"ओळखीचेच आहेत,"),(1.23,2.01,"देतील पैसे..."),(2.48,5.75,"हे एक वाक्य एका कॉन्ट्रॅक्टरला दीड लाखाला पडलं."),(6.03,7.82,"त्याला एका मित्राच्या नातेवाईकाचं"),(7.99,9.35,"३ लाखांचं काम मिळालं."),(9.61,12.0,"जवळचा माणूस म्हणून त्याने ना ॲडव्हान्स घेतला,"),(12.19,14.75,"ना नेमकं काय काम करायचं हे लिहून घेतलं."),(15.0,17.09,"सगळं तोंडी ठरवून काम सुरू झालं."),(17.37,20.82,"पण काम अर्धं झाल्यावर समोरच्याच्या मागण्या वाढायला लागल्या."),(21.13,21.91,"हे पण करून द्या,"),(22.18,23.03,"ते पण थोडं वाढवा"),(23.33,25.49,"करत काम जवळपास दुप्पट झालं."),(25.77,27.75,"काम संपल्यावर जेव्हा त्याने बिल दिलं,"),(27.95,28.66,"तेव्हा क्लायंट"),(28.86,30.49,"थेट अर्धेच पैसे देतो म्हणाला."),(30.81,32.07,"वरून त्यालाच उलटं बोलला,"),(32.4,34.68,"ओळखीचे असून तुम्ही इतके पैसे घेताय का?"),(35.04,38.06,"लिखित काहीच नसल्यामुळे त्याला काहीच बोलता आलं नाही."),(38.35,39.34,"मेहनत वाया गेली,"),(39.57,40.4,"पैसे अडकले"),(40.59,42.43,"आणि मित्राशी संबंध पण बिघडले."),(42.73,44.94,"बिझनेसमध्ये कोणी कितीही ओळखीचं असो,"),(45.22,46.41,"काम सुरू करण्याआधी"),(46.58,48.38,"ॲडव्हान्स आणि कामाची यादी"),(48.54,50.26,"निदान व्हॉट्सॲपवर तरी लिहून ठेवा."),(50.5,51.95,"कारण तोंडी शब्द नाही,"),(52.13,53.5,"तर पक्का व्यवहारच"),(53.69,55.23,"तुमचे पैसे आणि नाती"),(55.42,56.34,"दोन्ही वाचवतो.")]
if __name__ == '__main__':
    x = np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',R+'/public/vo.mp3','-ac','1','-ar','16000','-f','s16le','-']), np.int16).astype(np.float32)/32768
    model = WhisperModel(MODEL, device='cpu', compute_type='int8'); tok = Tokenizer(model.hf_tokenizer, True, task='transcribe', language='mr')
    if 'check' in sys.argv:
        s, _ = model.transcribe(x, language='mr', beam_size=1, vad_filter=False)
        for q in s: print(round(q.start, 2), round(q.end, 2), q.text)
        sys.exit()
    out = []
    for a, b, s in SEG:
        ws = s.split(); st, _ = align_group(model, tok, x, a, b, [w.strip("'") for w in ws], {}); st[0] = a
        for i in range(1, len(st)): st[i] = min(max(st[i], st[i-1]+.1), b-.12)
        out.append({'a': a, 'b': b, 'w': [[w, round(t, 2)] for w, t in zip(ws, st)]}); print(' '.join(f'{w}@{t:.2f}' for w, t in zip(ws, st)), flush=True)
    json.dump(out, open(R+'/captions.json', 'w'), ensure_ascii=False, indent=0)

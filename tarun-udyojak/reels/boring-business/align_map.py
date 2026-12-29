"""Word times with the phrase->pause mapping given by hand (see jcb-hisab/align_map.py). Run from the brand folder (outgrid/ or tarun-udyojak/). Writes captions.json"""
import sys, json, subprocess
sys.path.insert(0, 'scripts'); from align_whisper import *
R = 'reels/boring-business'
SEG = [(0,2.45,"कॉलेजमधल्या पाच मित्रांनी बिझनेस सुरू केला."),(2.79,4.79,"चौघांनी 'कूल' वाटणारे धंदे निवडले,"),(5.01,7.38,"आणि एकाने एकदम 'बोरिंग' काम."),(7.74,10.08,"कोणी लाखो रुपये लावून भारी कॅफे काढला,"),(10.34,11.66,"तर कोणी कपड्यांचा ब्रँड."),(11.97,16.30,"इंस्टाग्रामवर त्यांचे फोटो, रील्स आणि ओपनिंगची जोरदार हवा होती."),(16.67,19.89,"पण पाचव्या मित्राने साधा बॉक्स सप्लायचा धंदा सुरू केला."),(20.19,23.30,"लोकल फॅक्टरी आणि दुकानांना पॅकिंगचे बॉक्स द्यायचं काम."),(23.60,26.33,"ना भारी ऑफिस, ना इंस्टाग्रामवर दाखवायला काही."),(26.62,28.87,"सुरुवातीला बाकीचे मित्र त्याला चिडवायचे पण."),(29.19,31.17,"पण दीड वर्षातच सगळं बदललं."),(31.49,37.37,"कॅफे आणि कपड्यांच्या ब्रँडवाल्यांचे पैसे भाडं, जाहिराती आणि पडून राहिलेल्या मालातच अडकले."),(37.60,41.20,"आणि ज्याचा धंदा बोरिंग वाटायचा, त्याचे आता फिक्स ग्राहक आहेत."),(41.44,45.15,"दर महिन्याला रिपीट ऑर्डर्स येतात आणि हातात चांगला पैसा राहतो."),(45.45,47.81,"बिझनेस लोकांना सांगायला भारी वाटावा म्हणून नाही,"),(48.10,49.64,"तर पैसे कमवायला करायचा असतो."),(49.93,51.74,"कारण इंस्टाग्रामवर चमकणारे नाही,"),(52.01,55.59,"तर बोरिंग दिसणारे धंदेच शांतपणे खरा पैसा बनवतात.")]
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

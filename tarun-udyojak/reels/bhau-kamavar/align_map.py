"""Word times with the phrase->pause mapping given by hand (see jcb-hisab/align_map.py). Run from the brand folder (outgrid/ or tarun-udyojak/). Writes captions.json"""
import sys, json, subprocess
sys.path.insert(0, 'scripts'); from align_whisper import *
R = 'reels/bhau-kamavar'
SEG = [(0, 0.96, 'आपलाच भाऊ आहे,'), (1.34, 2.16, 'घे रे कामावर...'), (2.55, 7.45, 'या एका वाक्यामुळे एका बिझनेसवाल्याचे दोन सगळ्यात चांगले लोक काम सोडून गेले.'), (7.77, 9.73, 'त्याचा एक चुलत भाऊ घरीच बसला होता.'), (10.04, 14.41, 'घरच्यांचं मन मोडायला नको म्हणून त्याने भावाला फिक्स पगारावर कामावर घेतलं.'), (14.65, 17.04, 'दोन-तीन महिन्यांतच भाऊ उशिरा यायला लागला,'), (17.33, 18.67, 'मध्येच सुट्ट्या मारायला लागला.'), (18.98, 21.04, 'कामापेक्षा फोनवरच जास्त असायचा.'), (21.34, 22.91, 'मालकाला हे सगळं दिसत होतं,'), (23.16, 24.62, 'पण तो काही बोलू शकत नव्हता.'), (24.92, 29.84, 'कामावरून काढलं तर घरात भांडणं होतील, नाती बिघडतील याची त्याला भीती होती.'), (30.12, 32.39, 'पण याचा फटका बाकीच्या स्टाफवर बसला.'), (32.67, 37.75, 'जे दोन लोक रोज वेळेत येऊन मन लावून काम करायचे, त्यांना हे अजिबात पटलं नाही.'), (37.99, 39.81, 'शेवटी त्या दोघांनीच काम सोडलं.'), (40.07, 42.3, 'जो काम करत नव्हता तो तिथेच राहिला,'), (42.51, 44.94, 'आणि ज्यांच्यावर धंदा चालायचा ते निघून गेले.'), (45.23, 47.86, 'नातेवाईकाला मदत करायची असेल तर वेगळी करा,'), (48.11, 50.33, 'पण फक्त नात्यामुळे कामावर ठेवू नका.'), (50.58, 53.75, 'कारण कामाच्या ठिकाणी नियम सगळ्यांना सारखे नसतील,'), (53.95, 55.98, 'तर चांगला स्टाफ कधीच टिकत नाही.')]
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

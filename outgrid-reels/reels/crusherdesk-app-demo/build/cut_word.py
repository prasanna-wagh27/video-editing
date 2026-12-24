import wave,numpy as np,sys
from faster_whisper import WhisperModel
w=wave.open('/tmp/claude-0/s/673930719739/scratchpad/vo.wav');x=np.frombuffer(w.readframes(-1),np.int16).astype(np.float32)/32768
R=48000
def cut(a,b,f=0.012):
    n=int(f*R);tpl=x[int(a*R)-n:int(a*R)]
    # slide b within +-6ms for best waveform match
    best=max(range(int((b-.006)*R),int((b+.006)*R),4),key=lambda j:np.dot(tpl,x[j-n:j])/(np.linalg.norm(x[j-n:j])+1e-6))
    r=np.linspace(0,1,n);y=np.concatenate([x[:int(a*R)-n],tpl*(1-r)+x[best-n:best]*r,x[best:]]);return y,best/R-a
if len(sys.argv)>1:
    y,d=cut(float(sys.argv[1]),float(sys.argv[2]));o=wave.open(sys.argv[3],'w');o.setnchannels(1);o.setsampwidth(2);o.setframerate(R);o.writeframes((y*32767).astype(np.int16).tobytes());print(d);sys.exit()
import scipy.signal as s
m=WhisperModel('../../.cache/whisper-small-ct2',device='cpu',compute_type='int8')
for a,b in [(105.29,105.29),(105.28,105.50),(105.28,105.53),(105.28,105.56),(105.27,105.58)]:
    y,d=(x,0) if a==b else cut(a,b)
    seg=s.resample_poly(y[int(102.2*R):int(108.3*R)],1,3).astype(np.float32)
    r=list(m.transcribe(seg,language='mr',beam_size=5,condition_on_previous_text=False)[0])
    print(a,b,round(d,3),' '.join(q.text for q in r),[round(q.avg_logprob,2) for q in r])

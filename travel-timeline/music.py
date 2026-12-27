"""cut 'Inspired' (120 BPM) to the edit: soft filtered intro, lift at 11.0 s, natural last chord at 43.0 s"""
import subprocess,numpy as np
from scipy.signal import butter,sosfilt
sr=44100; T=45.5
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','mus/Inspired.mp3','-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
def bt(near): # refine a beat onset: strongest low-band rise within 60 ms
    y=sosfilt(butter(4,180,'low',fs=sr,output='sos'),x[:,0]); w=int(.01*sr); c=[]
    for d in range(-int(.06*sr),int(.06*sr),44):
        i=int(near*sr)+d; c.append((np.sqrt((y[i:i+2*w]**2).mean())-np.sqrt((y[i-w:i]**2).mean()),i))
    return max(c)[1]/sr
ph=np.median([(bt(k)-k) for k in np.arange(80,112,2.)]); print('beat offset',ph)
out=np.zeros((int(T*sr),2)); 
a=int((69+ph)*sr); n=int(43.0*sr); body=x[a:a+n+2205].copy()
# intro: low-pass opens 300 Hz -> full over the title
N=int(3.0*sr); intro=np.zeros((N,2)); H=2048; win=np.hanning(H)[:,None]
for i in range(0,N,H//2):
    s=body[i:i+H]; f=300*(60**((i/N)**1.6)); F=np.fft.rfft(s*win,axis=0); fr=np.fft.rfftfreq(H,1/sr); F*=(1/np.sqrt(1+(fr/f)**6))[:,None]; y=np.fft.irfft(F,H,axis=0); e=min(N,i+H); intro[i:e]+=y[:e-i]
g=np.linspace(.0,1,int(.4*sr)); intro[:len(g)]*=g[:,None]; intro*=np.linspace(.75,.95,N)[:,None]
xf=441; body[:N-xf]=intro[:N-xf]; r=np.linspace(0,1,xf)[:,None]; body[N-xf:N]=intro[N-xf:]*(1-r)+body[N-xf:N]*r
out[:n]=body[:n]
e=int((272+ph)*sr); tail=x[e:e+len(out)-n]; out[n:n+len(tail)]+=tail
k=2205; f=np.linspace(1,0,k)[:,None]; out[n:n+k]+=body[n:n+k]*f*.6
fo=int(.8*sr); out[-fo:]*=np.linspace(1,0,fo)[:,None]
import wave
p=(np.clip(out/np.abs(out).max()*.95,-1,1)*32767).astype('<i2'); w=wave.open('mus/cut.wav','wb'); w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(p.tobytes());w.close()
m=out.mean(1); print(' '.join('%.0f'%(300*np.sqrt((m[i:i+sr]**2).mean())) for i in range(0,len(m),sr)))
